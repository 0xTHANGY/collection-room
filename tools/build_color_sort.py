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
    # Descend the hue wheel from blue through green and warm hues to purple.
    # Blend lightness into each hue band to group pale colors before deep ones.
    if neutral:
        key = 500 - light
    else:
        key = (252 - h) % 360 + (100 - light) * .26
    return dict(padding=padding, h=h, s=round(saturation, 3), l=light, neutral=neutral, key=round(key, 3))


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
