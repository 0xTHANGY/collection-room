"""Check decoded cutouts at delivery size and their contact with the room."""
import cv2
import numpy as np
from PIL import Image

from .catalog import DECEMBER_ADDITIONS
from .common import ROOT, result

# Coordinates on the 1536 x 1024 room plates. Hook centres match the row above.
HOOKS = {"batch2-388": (1384.30, 580.5), "batch2-389": (1352.81, 608.5)}
# Lowest visible point in each half of the cutout, in room coordinates.
# A magnet projects below the door on the right. The basket rests at an angle.
SUPPORT_Y = {
    "toys-113": (889, 889), "toys-114": (537, 537),
    "toys-115": (280, 280), "toys-116": (280, 280),
    "toys-117": (278, 280), "toys-118": (791, 796),
    "toys-119": (795, 795),
}
RECT_KEYS = ("left", "top", "width", "height")


def edge_counts(rgba):
    """Return detached counts at two thresholds and light/dark edge outliers."""
    alpha = rgba[:, :, 3]
    # Exclude the background label and one connected subject.
    detached = [cv2.connectedComponents(np.uint8(alpha >= t), connectivity=8)[0] - 2
                for t in (1, 128)]
    y = cv2.cvtColor(rgba, cv2.COLOR_RGBA2GRAY)
    solid = np.uint8(alpha == 255)
    kernel = np.ones((7, 7), np.uint8)
    upper = cv2.dilate(y * solid, kernel)
    lower = 255 - cv2.dilate((255 - y) * solid, kernel)
    # Allow a small WebP rounding margin around the local opaque range.
    partial = (alpha > 0) & (alpha < 255)
    value = y.astype(np.int16)
    light = partial & (value - upper > 12)
    dark = partial & (lower - value > 12)
    # A fully opaque white rim can evade the partial coverage test. Compare
    # bright boundary pixels to a core inset by one pixel wherever available.
    core = cv2.erode(solid, np.ones((3, 3), np.uint8))
    inner = cv2.dilate(y * core, np.ones((9, 9), np.uint8))
    rim = (alpha >= 128) & (core == 0) & (inner > 0)
    light |= rim & (value > 225) & (value - inner > 48)
    return (*detached, np.count_nonzero(light), np.count_nonzero(dark))


def contact_errors(item, zone, alpha):
    iid, layer = item["id"], item["layer"]
    box = {k: layer[k] for k in RECT_KEYS}
    if box != layer["rect"] or any(item["hotspot"][k] != box[k] for k in box):
        yield "layer, rect and hotspot disagree"
    w, h = zone["natural_size"]
    x, y, width, height = [box[k] * n / 100 for k, n in zip(RECT_KEYS, (w, h, w, h))]
    if x + width > w or y + height > h or abs(width - height * alpha.shape[1] / alpha.shape[0]) > 1:
        yield "layer is outside the room or stretched"
    px, py = layer["pivotX"], layer["pivotY"]
    if layer["pivot"] != {"x": px, "y": py}:
        yield "inconsistent motion pivot"
    if iid in HOOKS:
        tip = (x + width * px / 100, y + height * py / 100)
        if not np.allclose(tip, HOOKS[iid], atol=0.5, rtol=0) or py != 0:
            yield f"pivot {tip} misses the hook"
        if not 0 <= px < 100 or alpha[0, int(alpha.shape[1] * px / 100)] < 128:
            yield "cap misses its pivot"
        clip = item["hotspot"].get("clip")
        if not clip:
            yield "missing cap hotspot polygon"
        else:
            points = np.rint(np.array(clip) * alpha.shape[::-1] / 100).astype(np.int32)
            mask = cv2.fillPoly(np.zeros_like(alpha), [points], 255)
            if np.any((alpha >= 128) & (mask == 0)):
                yield "hotspot excludes visible cap pixels"
        # The bronze tip must also be present in every responsive background.
        for variant in zone["images"]:
            with Image.open(ROOT / variant["src"]) as plate:
                r, _, b = plate.getpixel((round(tip[0] * plate.width / w),
                                          round(tip[1] * plate.height / h)))
                if r - b < 20:
                    yield f"missing hook on {variant['src']}"
    elif iid in SUPPORT_Y:
        for half, support in zip(np.array_split(alpha, 2, axis=1), SUPPORT_Y[iid], strict=True):
            bottom = np.flatnonzero(half.max(axis=1) >= 128)
            if not len(bottom) or abs(y + height * (bottom[-1] + 1) / len(alpha) - support) > 1:
                yield "base misses shelf or floor"


def cutout_quality(ctx):
    items = {i["id"]: i for i in ctx.catalog["items"]}
    zones = {z["id"]: z for z in ctx.catalog["zones"]}
    problems = []
    checked = 0
    for iid, zid in DECEMBER_ADDITIONS.items():
        item = items[iid]
        layer = item["layer"]["image"]
        cards = [f"assets/items/v2/{iid}-{n}.webp" for n in (600, 400)]
        if item["image"] != cards[0] or {e["src"] for e in item["card_images"]} != set(cards):
            problems.append(f"{iid}: expected both item-specific cards")
        for path in [layer, *cards]:
            with Image.open(ROOT / path) as im:
                if im.mode != "RGBA":
                    problems.append(f"{path}: expected RGBA")
                    continue
                rgba = np.array(im)
                alpha = rgba[:, :, 3]
                bounds = im.getchannel("A").getbbox()
                checked += 1
                if not bounds or alpha.min() != 0 or np.mean(alpha >= 128) < .4:
                    problems.append(f"{path}: missing or insufficient alpha coverage")
                    continue
                x, y, x2, y2 = bounds
                pads = (x, y, im.width - x2, im.height - y2)
                if path == layer:
                    inset = 0 if iid in HOOKS else 2
                    if pads != (inset,) * 4:
                        problems.append(f"{path}: unexpected layer insets {pads}")
                    problems.extend(f"{iid}: {msg}" for msg in contact_errors(item, zones[zid], alpha))
                elif max(pads) > max(im.size) * .04:
                    problems.append(f"{path}: excessive card insets {pads}")
                if iid == "toys-116" and np.any(alpha[y:y2, x:x2] != 255):
                    problems.append(f"{path}: pin shadow box must be a solid rectangle")
                if iid.startswith("poster-"):
                    if np.any(alpha[y:y2, x:x2] != 255):
                        problems.append(f"{path}: poster must be a solid rectangle")
                    if path != layer:
                        inset = 20 if path == cards[0] else 13
                        if pads != (inset,) * 4:
                            problems.append(f"{path}: unexpected poster card insets {pads}")
                counts = edge_counts(rgba)
                if any(counts):
                    problems.append(f"{path}: detached at 1/128, light/dark fringe = {counts}")
    return result(f"{checked} cutouts checked for specks, fringe, alpha bounds and room contact", problems)
