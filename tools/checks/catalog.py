"""Catalog invariants and owner-approved snapshots."""
from collections import Counter
from math import isfinite
import json
import re
import subprocess
import sys

from .common import ROOT, json_file, result, site_path

BASELINES = ROOT / "tools/checks/baseline"
STORY_FIELD = re.compile(r"stor(?:y|ies)|anecdote|backstory", re.I)
ROUTE_ID = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]*")
RECORD_NUMBER = re.compile(r"(?!000)[0-9]{3}")
STORY_PLACEHOLDER = "故事待补充"
NEW_TOYS = frozenset(f"toys-{number:03d}" for number in range(29, 34))
SHELF_TOYS = frozenset(f"toys-{number:03d}" for number in range(34, 45))
BATCH_DISPLAY = {
    "toys-b": frozenset(f"toys-{number:03d}" for number in (45, 46, 47, 48, 49, 50, 51, 52, 61, 71, 73, 75)),
    "toys-c": frozenset(f"toys-{number:03d}" for number in (55, 57, 58, 59, 60, 62, 63, 64, 69, 70, 76, 77)),
    "toys-d": frozenset(f"toys-{number:03d}" for number in (53, 54, 56, 65, 66, 67, 68, 72, 74, 78, 79, 80, 81)),
    "toys-e": frozenset(f"toys-{number:03d}" for number in range(82, 95)),
    "toys-f": frozenset(f"toys-{number:03d}" for number in range(95, 105)),
    "toys-g": frozenset(f"toys-{number:03d}" for number in range(105, 113)),
    "posters-b": frozenset(f"poster-{number:03d}" for number in range(14, 24)),
    "posters-c": frozenset(f"poster-{number:03d}" for number in range(24, 27)),
    "accessories-c": frozenset({"accessory-001"}),
}
BATCH_ITEMS = frozenset.union(*BATCH_DISPLAY.values())
CANDLEHOLDER_ID = "toys-097"
CANDLEHOLDER_ZONE = "objects-b"
DECEMBER_ADDITIONS = {
    "toys-113": "objects-d", "toys-114": "objects-d",
    "toys-115": "toys-b", "toys-116": "objects-d",
    "toys-117": "objects-d", "toys-118": "toys-b",
    "batch2-388": "hats-b", "batch2-389": "hats-c", "poster-027": "posters-b",
    "poster-028": "posters-b", "toys-119": "objects-b",
    **{f"poster-{number:03d}": "posters-c" for number in range(29, 38)},
}
REVIEWED_CUTOUTS = BATCH_ITEMS | {CANDLEHOLDER_ID} | set(DECEMBER_ADDITIONS)
MAIN_ROOM_ITEMS = frozenset({"poster-018", "poster-019"})

# The original batch assignments above still describe the historical diff baseline.
GALLERY_ZONES = {
    "toys-a": ("toys", (1, 2, 3, 4, 12, 13, 14, 15, 16, 17, 23, 25, 27, 28,
                        31, 34, 35, 36, 37, 38, 39, 40, 41)),
    "toys-b": ("toys", (18, 19, 42, 43, 44, 55, 59, 62, 63, 64, 66, 67, 70,
                        77, 82, 83, 90, 91, 108, 109, 110, 112)),
    "posters-b": ("poster", (14, 15, 16, 17, 20, 21, 22, 23, 24, 25)),
    "objects-a": ("toys", (45, 46, 47, 49, 50, 51, 52, 71, 95, 96, 98, 99, 101, 102, 103)),
    "objects-b": ("toys", (21, 48, 60, 61, 73, 74, 75, 76, 86, 87, 88, 97, 100)),
    "objects-c": ("toys", (53, 54, 56, 72, 78, 79, 80, 84, 85, 92, 93, 94, 104, 105, 106, 107)),
    "objects-d": ("toys", (5, 6, 7, 8, 9, 10, 11, 20, 22, 29, 30, 32, 33, 57, 65,
                           68, 69, 81, 89, 111)),
    "rugs-a": ("poster", (26,)),
}
GALLERY_DISPLAY = {f"{prefix}-{number:03d}": zone
                   for zone, (prefix, numbers) in GALLERY_ZONES.items() for number in numbers}
GALLERY_DISPLAY["toys-058"] = "rugs-a"


def record_fields(value, prefix=""):
    if isinstance(value, dict):
        for key, child in value.items():
            field = f"{prefix}.{key}" if prefix else key
            if STORY_FIELD.search(key):
                yield field, child
            else:
                yield from record_fields(child, field)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from record_fields(child, f"{prefix}[{index}]")


def story_fields(items):
    return {item["id"]: fields for item in items
            if (fields := dict(record_fields(item)))}


def snapshots(catalog):
    return {
        "item_ids.json": sorted(item["id"] for item in catalog["items"]),
        "stories.json": {"catalog": story_fields(catalog["items"])},
    }


def write_baselines(catalog):
    BASELINES.mkdir(parents=True, exist_ok=True)
    for name, data in snapshots(catalog).items():
        (BASELINES / name).write_text(
            json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


def id_stability(ctx):
    ids = Counter(item["id"] for item in ctx.catalog["items"])
    baseline = json_file(BASELINES / "item_ids.json")
    redirects = ctx.catalog.get("redirects", {})
    problems = [f"{iid}: {count} entries" for iid, count in ids.items() if count > 1]
    for iid in baseline:
        if iid in ids:
            continue
        target = redirects.get(f"item/{iid}", "")
        destination = target.removeprefix("#/").removeprefix("item/") if isinstance(target, str) else ""
        if re.fullmatch(r"records-\d{3}", iid):
            problems.append(f"{iid}: baseline records ID must stay fixed")
        elif not isinstance(target, str) or not re.match(r"^(?:#/)?item/", target) or destination not in ids:
            problems.append(f"{iid}: missing baseline ID with no working item redirect")
    records = sum(bool(re.fullmatch(r"records-\d{3}", iid)) for iid in baseline)
    return result(f"{len(baseline)} baseline IDs; {len(ids)} current IDs; {records} fixed records IDs", problems)


def blank_story(value):
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, list):
        return any(map(blank_story, value))
    if isinstance(value, dict):
        return any(map(blank_story, value.values()))
    return False


def stories(ctx):
    baseline = json_file(BASELINES / "stories.json")
    current = snapshots(ctx.catalog)["stories.json"]
    problems = []
    placeholders = 0
    # The former hub sprites no longer exist. Main Room is a catalog zone.
    group = "catalog"
    original = baseline[group]
    items = ctx.catalog["items"]
    for item in items:
        iid = item["id"]
        fields = dict(record_fields(item))
        for key, value in fields.items():
            where = f"{group}/{iid}.{key}"
            if key == "story" and value == STORY_PLACEHOLDER:
                placeholders += 1
            elif blank_story(value):
                problems.append(f"{where}: blank story text")
            if key not in original.get(iid, {}):
                problems.append(f"{where}: added a story field")
            elif value != original[iid][key]:
                problems.append(f"{where}: changed baseline story")
        for key in original.get(iid, {}).keys() - fields.keys():
            problems.append(f"{group}/{iid}.{key}: removed baseline story field")
    # A legitimately removed item may still resolve via an ID redirect. Its former
    # story is retained in the snapshot so reintroducing it cannot change the text.
    count = sum(len(fields) for group in current.values() for fields in group.values())
    return result(f"{count} story-like fields compared with owner-approved snapshots; "
                  f"{placeholders} explicit placeholders", problems)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def integer(value):
    return type(value) is int


def number(value):
    return type(value) in (int, float) and isfinite(value)


def coordinate(value):
    return number(value) and 0 <= value <= 100


def rect(value):
    return isinstance(value, dict) and all(coordinate(value.get(k)) for k in
        ("left", "top", "width", "height")) and value["width"] > 0 and value["height"] > 0


def polygon(value):
    return isinstance(value, list) and len(value) >= 3 and all(
        isinstance(point, list) and len(point) == 2 and all(map(coordinate, point))
        for point in value)


def variant(value):
    return (isinstance(value, dict) and text(value.get("src"))
            and all(integer(value.get(key)) and value[key] > 0 for key in ("width", "height")))


def variants(value):
    return isinstance(value, list) and all(map(variant, value))


def route_id(value):
    return text(value) and bool(ROUTE_ID.fullmatch(value))


def required_fields(row, required, label):
    return [f"{label}.{key}: missing or invalid" for key, validate in required.items()
            if key not in row or not validate(row[key])]


def record_schema(row, label):
    required = dict.fromkeys(("title", "artist", "year", "label", "format"),
                             lambda value: value == "" or text(value))
    required.update({
        "story": text,
        "image": lambda value: value is None or bool(site_path(value)),
        "cover_image": lambda value: value is None or bool(site_path(value)),
        "hotspot": lambda value: value is None,
        "card_images": variants, "disc_images": variants, "back_images": variants,
    })
    problems = required_fields(row, required, label)
    if row.get("category") != "records" or row.get("zone") != "records-a":
        problems.append(f"{label}: Records items must belong to records-a")
    number = row.get("number")
    if not isinstance(number, str) or not RECORD_NUMBER.fullmatch(number) or row.get("id") != f"records-{number}":
        problems.append(f"{label}.id: expected records-NNN matching a nonzero item number")
    if not problems:
        cover_paths = {entry["src"] for entry in row["card_images"]} or {None}
        if row["image"] != row["cover_image"] or row["cover_image"] not in cover_paths:
            problems.append(f"{label}.cover_image: must match image and a cover variant, or be null with no variants")
    return problems


def item_schema(row, label):
    iid = row.get("id")
    is_record = (row.get("category") == "records" or row.get("zone") == "records-a"
                 or isinstance(iid, str) and iid.startswith("records-"))
    is_new_toy = isinstance(iid, str) and iid in (NEW_TOYS | SHELF_TOYS)
    is_toy = is_new_toy or row.get("category") == "toys"
    problems = record_schema(row, label) if is_record else []
    if not is_record or "brand" in row:
        brand = row.get("brand")
        if not text(brand):
            problems.append(f"{label}.brand: missing or invalid")
        elif (brand.strip() == "待补充" or (is_toy and brand.strip() == "Unknown")) and not (
                (iid == "toys-033" and row.get("zone") == "objects-d" and brand in ("待补充", "Unknown"))
                or (iid in BATCH_ITEMS and brand == "Unknown")
                # The marks on individual figures do not identify the display case.
                or (iid == "toys-115" and row.get("zone") == "toys-b" and brand == "Unknown")):
            problems.append(f"{label}.brand: unapproved placeholder")
    if (not is_record or "type" in row) and not text(row.get("type")):
        problems.append(f"{label}.type: missing or invalid")
    story = row.get("story")
    if not is_record and (is_new_toy or "story" in row) and not text(story):
        problems.append(f"{label}.story: expected nonblank text or {STORY_PLACEHOLDER}")
    if text(story) and story.strip() == STORY_PLACEHOLDER and (
            story != STORY_PLACEHOLDER or (is_new_toy and iid != "toys-032")):
        problems.append(f"{label}.story: unapproved placeholder")
    if is_new_toy:
        expected_zone = GALLERY_DISPLAY.get(iid, "toys-a")
        if (row.get("zone") != expected_zone or row.get("category") != expected_zone.rsplit("-", 1)[0]
                or row.get("number") != iid.removeprefix("toys-")):
            problems.append(f"{label}: expected {expected_zone} and a number matching the item ID")
    if iid in BATCH_ITEMS:
        zone = row.get("zone")
        expected_zone = "main-room-a" if iid in MAIN_ROOM_ITEMS else GALLERY_DISPLAY.get(iid)
        assigned = zone == expected_zone if expected_zone else iid in BATCH_DISPLAY.get(zone, ())
        if not assigned or row.get("number") != iid.rsplit("-", 1)[1]:
            problems.append(f"{label}: expected assigned display zone and item number")
        if not text(story):
            problems.append(f"{label}: missing story or explicit story placeholder")
    if iid == CANDLEHOLDER_ID and (
            row.get("category") != "objects" or row.get("zone") != CANDLEHOLDER_ZONE
            or row.get("number") != iid.removeprefix("toys-")):
        problems.append(f"{label}: expected {CANDLEHOLDER_ZONE} and a number matching the item ID")
    if iid in DECEMBER_ADDITIONS:
        if row.get("zone") != DECEMBER_ADDITIONS[iid] or row.get("number") != iid.split("-")[1]:
            problems.append(f"{label}: expected {DECEMBER_ADDITIONS[iid]} and matching item number")
    if iid in SHELF_TOYS or iid in REVIEWED_CUTOUTS:
        layer = row.get("layer") or {}
        motion = "hang" if DECEMBER_ADDITIONS.get(iid, "").startswith("hats-") else "rest"
        if (not rect(row.get("hotspot")) or not rect(layer)
                or layer.get("image") != f"assets/zones/layers/{iid}.webp"
                or layer.get("motion") != motion or layer.get("fallback") is not False):
            problems.append(f"{label}: expected a visible cutout with motion={motion} and a hotspot")
        details = row.get("detail_images")
        if not variants(details) or {entry["src"] for entry in details} != {
                f"assets/items/detail/{iid}-{size}.webp" for size in (400, 800)}:
            problems.append(f"{label}: expected both item-specific detail photos")
    for key in ("visual", "notes"):
        if key in row:
            problems.append(f"{label}.{key}: source-only field")
    return problems


def catalog_schema(ctx):
    problems = []
    sections = {
        "categories": {"id": route_id, "label": text, "label_en": text, "order": integer,
                       "cover_zone": lambda v: v is None or route_id(v),
                       "count": lambda v: integer(v) and v >= 0},
        "zones": {"id": route_id, "category": route_id, "letter": route_id,
                  "images": variants, "has_layout": lambda v: type(v) is bool,
                  "items": lambda v: isinstance(v, list) and all(map(route_id, v))},
        "items": {"id": route_id, "category": route_id, "zone": route_id,
                  "number": lambda v: text(v) and bool(re.fullmatch(r"[0-9]{3}", v)),
                  "name": text, "display_name": text},
    }
    if not text(ctx.catalog.get("version")):
        problems.append("version: required string")
    if not isinstance(ctx.catalog.get("redirects", {}), dict):
        problems.append("redirects: expected an object")
    for section, required in sections.items():
        rows = ctx.catalog.get(section)
        if not isinstance(rows, list):
            problems.append(f"{section}: expected an array")
            continue
        for index, row in enumerate(rows):
            if not isinstance(row, dict):
                problems.append(f"{section}[{index}]: expected an object")
                continue
            label = f"{section}/{row.get('id', index)}"
            problems.extend(required_fields(row, required, label))
            if section == "items":
                problems.extend(item_schema(row, label))
            if section == "zones":
                if row.get("cover") is not None and not variant(row["cover"]):
                    problems.append(f"{label}.cover: invalid image descriptor")
                if row.get("images"):
                    size = row.get("natural_size")
                    if (not isinstance(size, list) or len(size) != 2
                            or any(not integer(v) or v <= 0 for v in size)):
                        problems.append(f"{label}.natural_size: invalid dimensions")
                    if not number(row.get("aspect")) or row["aspect"] <= 0:
                        problems.append(f"{label}.aspect: expected a positive ratio")
    return result("required catalog sections, fields and descriptor types", problems)


def zone_references(ctx):
    problems = []
    catalog = ctx.catalog
    zones = {row["id"]: row for row in catalog["zones"]}
    items = {row["id"]: row for row in catalog["items"]}
    categories = {row["id"]: row for row in catalog["categories"]}
    counts = Counter(item["category"] for item in items.values())
    for section in ("categories", "zones"):
        for iid, count in Counter(i["id"] for i in catalog[section]).items():
            if count > 1:
                problems.append(f"{section}/{iid}: {count} entries")
    for iid, category in categories.items():
        cover = category.get("cover_zone")
        if cover and (cover not in zones or zones[cover]["category"] != iid):
            problems.append(f"{iid}: invalid cover zone {cover}")
        if counts[iid] != category["count"]:
            problems.append(f"{iid}: count is {category['count']}, expected {counts[iid]}")
    for zid, zone in zones.items():
        if zone["category"] not in categories:
            problems.append(f"{zid}: unknown category {zone['category']}")
        for iid, count in Counter(zone["items"]).items():
            if iid not in items or items[iid]["zone"] != zid or count != 1:
                problems.append(f"{zid}/{iid}: missing, misplaced or repeated member")
    for iid, item in items.items():
        zone = zones.get(item["zone"])
        if not zone or iid not in zone["items"] or item["category"] != zone["category"]:
            problems.append(f"{iid}: inconsistent membership in {item['zone']}")
    return result(f"{len(zones)} zones, {len(categories)} categories and {len(items)} item memberships", problems)


def placement_geometry(ctx):
    problems = []
    for item in ctx.catalog["items"]:
        iid = item["id"]
        hotspot = item.get("hotspot")
        if hotspot is not None and (
                not rect(hotspot) or ("clip" in hotspot and not polygon(hotspot["clip"]))):
            problems.append(f"{iid}: invalid hotspot geometry")
        layer = item.get("layer")
        if layer is not None and (
                not rect(layer) or not all(number(layer.get(k)) for k in ("pivotX", "pivotY"))
                or layer.get("motion") not in ("hang", "lift", "rest")):
            problems.append(f"{iid}: invalid layer geometry, pivot or motion")
    return result("finite percentage geometry, hotspot clips and layer pivots", problems)


def hotspot_overlap(ctx):
    from itertools import combinations

    items = {item["id"]: item for item in ctx.catalog["items"]}
    groups = [[items[iid] for iid in zone["items"] if iid in items]
              for zone in ctx.catalog["zones"]]
    pairs = 0
    problems = []
    for group in groups:
        rectangles = [(item["id"], item["hotspot"]) for item in group
                      if rect(item.get("hotspot"))]
        for (aid, a), (bid, b) in combinations(rectangles, 2):
            if not ({aid, bid} & (SHELF_TOYS | REVIEWED_CUTOUTS)) and ("clip" in a or "clip" in b):
                continue
            pairs += 1
            overlap_x = min(a["left"] + a["width"], b["left"] + b["width"]) - max(a["left"], b["left"])
            overlap_y = min(a["top"] + a["height"], b["top"] + b["height"]) - max(a["top"], b["top"])
            if overlap_x > 0.01 and overlap_y > 0.01:
                problems.append(f"{aid}/{bid}: rectangular hotspots overlap")
    return result(f"{pairs} hotspot pairs compared, including clipped neighbors of the reviewed additions", problems)


def color_sort(ctx):
    colors = json_file(ROOT / "data/color-sort.json")
    items = {i["id"]: i for i in ctx.catalog["items"]}
    problems = [f"ID mismatch: {iid}" for iid in colors.keys() ^ items.keys()]
    categories = {}
    for iid, item in items.items():
        row = colors.get(iid)
        if not item["image"] and not item["card_images"]:
            if row is not None or item["category"] != "records":
                problems.append(f"{iid}: unexpected missing photo or fabricated color")
            continue
        if not (isinstance(row, dict) and isinstance(row.get("neutral"), bool)
                and all(number(row.get(k)) for k in ("h", "s", "l", "lstar", "key"))
                and integer(row.get("padding")) and 0 <= row["padding"] <= 4
                and 0 <= row["lstar"] <= 100
                and 0 <= row["h"] < 360 and 0 <= row["s"] <= 1 and 0 <= row["l"] <= 100):
            problems.append(f"{iid}: invalid color metrics")
            continue
        categories.setdefault(item["category"], []).append(row)

    for category, rows in categories.items():
        levels = [r["lstar"] for r in sorted(rows, key=lambda r: r["key"])]
        expected = sorted(levels, reverse=True)
        # Small collections such as main-room have no white or black items.
        if levels[0] < min(70, expected[0] - 5):
            problems.append(f"{category}: missing light start")
        if levels[-1] > max(25, expected[-1] + 5):
            problems.append(f"{category}: missing dark end")
        if min(levels[:(len(rows) + 9) // 10]) < 25:
            problems.append(f"{category}: very dark item in first tenth")
        if any(abs(a - b) > 10 for a, b in zip(levels, expected)):
            problems.append(f"{category}: excessive lightness displacement")

    check = subprocess.run([sys.executable, str(ROOT / "tools/build_color_sort.py"), "--check"],
                           capture_output=True, text=True)
    if check.returncode:
        problems.append(check.stderr.strip() or "Atlas regeneration failed")
    return result(f"{len(colors)} Atlas entries checked against catalog", problems)
