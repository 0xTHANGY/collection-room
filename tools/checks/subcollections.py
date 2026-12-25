"""Check on-demand catalogs independently of the original research directories."""
from collections import Counter
from hashlib import sha256
import re
from urllib.parse import urlsplit

from PIL import Image

from .catalog import coordinate, integer, route_id, text, variant
from .common import ROOT, json_file, result
from .images import check_decoded, get_status, metadata_flags

# Preserve original confidence terms and distinguish repeated placements from downloads.
INVENTORIES = {
    "toys-115": (dict(verified=92, likely=27, uncertain=10, occluded=7), 112),
    "toys-116": (dict(verified=46, likely=5, unmatched=71), 46),
    "toys-117": (dict(verified=46, likely=20, unmatched=90), 35),
}
PRODUCT_FIELDS = {"name_en", "name_zh", "brand", "category", "series_or_category",
                  "series_or_set", "item_code", "source_url", "image", "year"}
LOCATION_FIELDS = {"door", "row", "zone", "depth", "position", "view", "x", "y"}
SLOT_FIELDS = PRODUCT_FIELDS | LOCATION_FIELDS | {"slot_id", "confidence", "notes"}


def fridge_errors(views, slots):
    for key in ("strip", "lower"):
        if not views.get(key, {}).get("detail"):
            yield f"missing lower door detail {key}"
    expected = {f"mag-{n:03}": "upper-door" if n <= 50 else "lower-door" for n in range(1, 157)}
    if {s["slot_id"]: s.get("door") for s in slots} != expected:
        yield "expected mag-001…050 on the upper door and mag-051…156 on the lower door"
    for slot in slots:
        if (slot["view"] == "upper") != (slot.get("door") == "upper-door"):
            yield f"{slot['slot_id']}: wrong door on locator"
        # U124 excludes the cap at (315,706) ± (79,86), before cropping the
        # upper locator at (205,146) to (2700,2620). The pin box is unrelated.
        if slot["view"] == "upper" and 1 <= slot["x"] <= 8 and 19 <= slot["y"] <= 27:
            yield f"{slot['slot_id']}: marker on excluded badge"
        if re.search(r"military|army (?:cap|badge)|cap.shaped badge|军徽|軍徽", str(slot), re.I):
            yield f"{slot['slot_id']}: excluded military badge"


def slot_errors(slot, views):
    if not route_id(slot.get("slot_id")) or slot.get("view") not in views:
        yield "invalid slot_id or view"
    if not all(coordinate(slot.get(k)) for k in ("x", "y")):
        yield "expected x,y percentages"
    for key, value in slot.items():
        if key not in SLOT_FIELDS:
            yield f"unexpected field {key}"
        elif key == "position":
            if not integer(value) or value < 1:
                yield "invalid position"
        elif key == "year":
            if not (integer(value) or text(value)) or not re.fullmatch(r"[0-9]{4}", str(value)):
                yield "invalid year"
        elif key not in {"x", "y"} and not text(value):
            yield f"empty or invalid {key}"
    confidence = slot.get("confidence")
    if confidence in ("verified", "likely"):
        url = urlsplit(slot.get("source_url", ""))
        if url.scheme not in ("https", "http") or not url.hostname or url.username:
            yield "missing or invalid source URL"
        if not slot.get("image") or not (slot.get("name_en") or slot.get("name_zh")):
            yield "match requires a name and product photo"
    elif confidence in ("uncertain", "unmatched", "occluded"):
        if PRODUCT_FIELDS.intersection(slot):
            yield "unresolved slot carries product data"
    else:
        yield "invalid confidence"


def subcollections(ctx):
    problems = []
    parents = {i["id"]: i["subcollection"] for i in ctx.catalog["items"] if "subcollection" in i}
    documents = {p.stem for p in (ROOT / "data/subcollections").glob("*.json")}
    for iid in (documents ^ parents.keys()) | ((INVENTORIES.keys() | {"toys-118"}) - parents.keys()):
        problems.append(f"{iid}: missing parent link or data file")
    assets, products = {}, set()
    count = 0
    for iid, path in parents.items():
        if path != f"data/subcollections/{iid}.json" or get_status(ctx.origin, path):
            problems.append(f"{iid}: invalid or unavailable catalog path")
            continue
        data = json_file(ROOT / path)
        if data is None and iid == "toys-118":
            continue  # Reserved while the basket inventory is pending.
        if not isinstance(data, dict) or data.get("id") != iid or data.keys() != {"id", "slots", "views"}:
            problems.append(f"{iid}: invalid document or parent ID")
            continue
        slots, views = data["slots"], data["views"]
        if not isinstance(views, dict) or not views or not isinstance(slots, list) or not slots:
            problems.append(f"{iid}: expected views and slots")
            continue
        count += len(slots)
        for key, view in views.items():
            if (not route_id(key) or not variant(view) or not isinstance(view.get("label"), dict)
                    or not all(text(view["label"].get(k)) for k in ("en", "zh-Hans"))
                    or type(view.get("detail", False)) is not bool):
                problems.append(f"{iid}/{key}: invalid locator")
                continue
            assets[view["src"]] = (view["width"], view["height"])
        ids, used, photos = set(), set(), set()
        for i, slot in enumerate(slots):
            errors = list(slot_errors(slot, views)) if isinstance(slot, dict) else ["expected slot object"]
            if errors:
                problems.extend(f"{iid}[{i}]: {error}" for error in errors)
                continue
            ids.add(slot["slot_id"])
            used.add(slot["view"])
            if "image" in slot:
                photos.add(slot["image"])
        if len(ids) != len(slots) or used != views.keys():
            problems.append(f"{iid}: repeated or invalid slots or unused locator")
            continue
        if iid in INVENTORIES:
            expected, distinct = INVENTORIES[iid]
            if Counter(s["confidence"] for s in slots) != expected or len(photos) != distinct:
                problems.append(f"{iid}: changed confidence totals or distinct photos")
        if iid == "toys-117":
            problems.extend(fridge_errors(views, slots))
        products.update(photos)
    assets.update(dict.fromkeys(products))
    actual = {p.relative_to(ROOT).as_posix() for p in (ROOT / "assets/subcollections").rglob("*") if p.is_file()}
    problems.extend(f"{path}: unreferenced or missing" for path in actual ^ assets.keys())
    hashes = set()
    for path in actual & assets.keys():
        issue = check_decoded(path, assets[path])
        if issue or metadata_flags(ROOT / path):
            problems.append(f"{path}: {issue or 'unexpected metadata'}")
            continue
        if path in products:
            with Image.open(ROOT / path) as im:
                if max(im.size) > 800:
                    problems.append(f"{path}: oversized product image")
            digest = sha256((ROOT / path).read_bytes()).digest()
            if digest in hashes:
                problems.append(f"{path}: duplicate product file")
            hashes.add(digest)
    return result(f"{count} slots, {len(products)} product images, {len(assets) - len(products)} locators", problems)
