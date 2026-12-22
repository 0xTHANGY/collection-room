#!/usr/bin/env python3
"""Generate the Atlas palette from visible card pixels only."""
import argparse
import colorsys
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data/color-sort.json"


def metrics(item):
    src = next((v["src"] for v in item["card_images"] if v["src"].endswith("-400.webp")), item["image"])
    if not src:
        if item["category"] != "records":
            raise ValueError(f"No image for {item['id']}")
        return None
    with Image.open(ROOT / src) as image:
        rgba = np.asarray(image.convert("RGBA"))
    visible = rgba[:, :, 3] >= 128
    pixels = rgba[visible, :3].astype(np.int32)
    if not len(pixels):
        raise ValueError(f"Empty cutout for {item['id']}")

    # Account for transparent margins on square exports. Bound scaling by
    # the furthest visible edge so neighboring items never overlap.
    y, x = np.nonzero(visible)
    height, width = visible.shape
    extent = max(width - 2 * min(x.min(), width - x.max() - 1),
                 height - 2 * min(y.min(), height - y.max() - 1)) / max(width, height)
    padding = min(4, int((1 / extent - 1) * 20))

    # Find the densest RGB neighborhood, then refine its center to include
    # nearby shades split across bin edges without averaging in printed motifs.
    pixels = pixels[::max(1, len(pixels) // 12000)]
    bins = pixels // 24
    index = bins @ np.array([121, 11, 1])
    center = np.array(np.unravel_index(np.bincount(index).argmax(), (11,)*3)) * 24 + 12
    for _ in range(3):
        delta = pixels - center
        center = np.rint(pixels[(delta * delta).sum(axis=1) <= 46**2].mean(axis=0)).astype(int)
    r, g, b = center.tolist()
    hue, saturation, value = colorsys.rgb_to_hsv(r, g, b)
    h = round(hue * 360, 2) % 360
    light = round((max(r, g, b) + min(r, g, b)) / 5.1, 2)
    neutral = saturation * value < max(13, value * .115) or value < 34
    # Measure each pixel before aggregating. Trim the tails to suppress
    # highlights, cast shadows and small contrasting logos or soles.
    rgb = pixels / 255
    linear = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
    y = (linear * [.2126, .7152, .0722]).sum(axis=1)
    levels = np.where(y > .008856, 116 * np.cbrt(y) - 16, 903.3 * y)
    low, high = np.percentile(levels, [15, 85])
    luminance = levels.clip(low, high).mean()

    # A broad white or cream panel can be the defining color even when
    # contrasting sleeves or shoe trim occupy half the silhouette. Require
    # both a pale dominant shade and substantial coverage by pale pixels.
    if light >= 78 and saturation < .20:
        pale = (levels >= 80) & (np.ptp(pixels, axis=1) <= 42)
        weight = np.clip((pale.mean() - .33) * 5, 0, .65)
        if weight:
            luminance += weight * (levels[pale].mean() - luminance)

    # Keep whites and charcoal in brightness order. Between them, sweep
    # from warm to cool hues in narrow bands, brightest in each hue first.
    if luminance >= 78 and saturation < .18:
        key = 100 - luminance
    elif luminance < 22:
        key = 1300 - luminance
    else:
        band = int((100 - luminance) // 9)
        hue_group = 12 if neutral else int(((h + 15) % 360) // 30)
        key = 100 + band * 100 + hue_group * 7 + (100 - luminance) / 2
    return dict(lstar=round(luminance, 2), padding=padding, h=h, s=round(saturation, 3), l=light, neutral=neutral, key=round(key, 3))


def build():
    items = json.loads((ROOT / "data/catalog.json").read_text())["items"]
    data = {item["id"]: metrics(item) for item in items}
    if len(data) != len(items):
        raise ValueError("Duplicate catalog ID")
    return json.dumps(data, separators=(",", ":"), allow_nan=False) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = build()
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text() != output:
            raise SystemExit("Stale or missing data/color-sort.json")
    else:
        OUTPUT.write_text(output)
    print(f"{len(json.loads(output))} Atlas entries")
