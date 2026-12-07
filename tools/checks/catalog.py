"""Catalog invariants and owner-approved snapshots."""
from collections import Counter
from math import isfinite
import json
import re

from .common import ROOT, json_file, result

BASELINES = ROOT / "tools/checks/baseline"
STORY_FIELD = re.compile(r"stor(?:y|ies)|anecdote|backstory", re.I)
ROUTE_ID = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]*")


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


def snapshots(catalog, hub):
    return {
        "item_ids.json": sorted(item["id"] for item in catalog["items"]),
        "stories.json": {"catalog": story_fields(catalog["items"]), "hub": story_fields(hub)},
    }


def write_baselines(catalog, hub):
    BASELINES.mkdir(parents=True, exist_ok=True)
    for name, data in snapshots(catalog, hub).items():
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
    current = snapshots(ctx.catalog, ctx.hub)["stories.json"]
    problems = []
    for group, original in baseline.items():
        items = ctx.catalog["items"] if group == "catalog" else ctx.hub
        for item in items:
            iid = item["id"]
            fields = dict(record_fields(item))
            for key, value in fields.items():
                where = f"{group}/{iid}.{key}"
                if blank_story(value):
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
    return result(f"{count} story-like fields compared with owner-approved snapshots", problems)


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
                  "name": text, "display_name": text, "brand": lambda v: isinstance(v, str),
                  "type": text},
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
            for key, validate in required.items():
                if key not in row or not validate(row[key]):
                    problems.append(f"{label}.{key}: missing or invalid")
            if section == "items":
                if "story" in row and not isinstance(row["story"], str):
                    problems.append(f"{label}.story: expected text")
                for key in ("visual", "notes"):
                    if key in row:
                        problems.append(f"{label}.{key}: source-only field")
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
    for item in [*ctx.catalog["items"], *ctx.hub]:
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
              for zone in ctx.catalog["zones"]] + [ctx.hub]
    pairs = 0
    problems = []
    for group in groups:
        rectangles = [(item["id"], item["hotspot"]) for item in group
                      if rect(item.get("hotspot")) and "clip" not in item["hotspot"]]
        for (aid, a), (bid, b) in combinations(rectangles, 2):
            pairs += 1
            overlap_x = min(a["left"] + a["width"], b["left"] + b["width"]) - max(a["left"], b["left"])
            overlap_y = min(a["top"] + a["height"], b["top"] + b["height"]) - max(a["top"], b["top"])
            if overlap_x > 0.01 and overlap_y > 0.01:
                problems.append(f"{aid}/{bid}: rectangular hotspots overlap")
    return result(f"{pairs} unclipped hotspot pairs compared", problems)
