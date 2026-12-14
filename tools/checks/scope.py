"""Diff boundaries, static asset references and cache tokens."""
from copy import deepcopy
from html.parser import HTMLParser
import re
from urllib.parse import urlsplit
from urllib.request import HTTPError, Request, urlopen

from .catalog import (BATCH_DISPLAY, BATCH_ITEMS, CANDLEHOLDER_ZONE,
                      GALLERY_DISPLAY, MAIN_ROOM_ITEMS,
                      NEW_TOYS, SHELF_TOYS, variants)
from .common import (
    ASSET_SUFFIXES, BASE, CACHE_FILES, DETAIL_DIR, ROOT, Context, git, json_from_git,
    looks_like_asset, result, site_path, walk_strings,
)

ASSET_V = re.compile(r"(\b(?:const|let|var)\s+ASSET_V\s*=\s*['\"])([^'\"]+)(['\"])")
URL_VERSION = re.compile(r"([?&]v=)([a-zA-Z0-9._~%+-]+)")
CSS_REF = re.compile(
    r"""url\(\s*(['"]?)([^)'"]+?)\1\s*\)|@import\s+(['"])([^'"]+)\3""", re.I)
JS_STRING = re.compile(r"""(['"`])((?:\\.|(?!\1)[^\\\n])*)\1""")
OWNER_SOURCE = "data/source/owner-items-20261207b.json"
RECORDS_SPINE_FIX = "349c4ce"
MAIN_ROOM_REVIEW = "e798378"
GALLERY_REVIEW = "e9f66f4e1a18c99cf2ff0445d5ef56c8110c9b3a"
OBJECTS_SCALE_BASE = "bed7ec8"
RECT_FIELDS = ("left", "top", "width", "height")
RECUT_ITEM = "toys-092"
RECUT_RECT = dict(zip(RECT_FIELDS, (38.66849, 8.12719, 8.86764, 19.21656)))
PHASE_ONE_RECUT = "84a5eab"
PHASE_TWO_ROOM_RECTS = {
    "poster-017": ("posters-b", (77.13056, 12.90465, 12.52557, 27.70633)),
    "shoes-n001": ("shoes-a", (53.41402, 49.21875, 16.41414, 11.42578125)),
    "shoes-n037": ("shoes-b", (7.46415, 17.48046875, 15.80087, 14.2578125)),
    "toys-029": ("objects-d", (32.38981, 32.71484, 9.63725, 19.72656)),
    "toys-030": ("objects-d", (44.87796, 46.826175, 2.83686, 5.615235)),
    "toys-068": ("objects-d", (58.41917, 72.38952, 10.59461, 14.42688)),
    "toys-080": ("objects-c", (62.91766, 65.229488, 4.83262, 12.504882)),
    "toys-091": ("toys-b", (36.60729, 63.98953, 7.13014, 13.74484)),
}
PHASE_TWO_ARTIFACTS = {
    "reports/cutout-audit-refined.json", "reports/cutout-audit-refined.md",
    "reports/recutout-skipped.json",
    *(f"screens/recut/recut-sheet-{index:02d}.jpg" for index in range(1, 6)),
}
RECUT_REPORTS = {
    "reports/phase1.md",
    "reports/cutout-audit.json",
    "reports/cutout-audit.md",
    "reports/recutout-sources.json",
    "screens/sample-toys-092.jpg",
}
OBJECTS_SCALE_RECTS = {
    "toys-046": ("objects-a", (14.38825375, 38.01269, 11.7080625, 14.42871)),
    "toys-061": ("objects-b", (31.6773984, 38.1667604, 10.6262832, 14.2746396)),
    "toys-074": ("objects-b", (20.2853692, 63.1132772, 6.6753916, 14.6210928)),
    "toys-075": ("objects-b", (62.7226776, 41.0948916, 9.7117048, 11.3465084)),
    "toys-076": ("objects-b", (77.91533875, 38.715785, 9.1810125, 13.725615)),
    "toys-087": ("objects-b", (38.1785502, 63.8828084, 7.6747896, 13.8515616)),
    "toys-056": ("objects-c", (24.09317015, 13.2998056, 9.0847697, 14.0439444)),
    "toys-079": ("objects-c", (48.47851625, 65.229488, 5.9348575, 12.504882)),
    "toys-080": ("objects-c", (62.5023035, 65.229488, 5.663333, 12.504882)),
    "toys-011": ("objects-d", (9.8, 44.531247, 12.304683, 7.910163)),
    "toys-020": ("objects-d", (23.354683, 44.1162105, 8.4765625, 8.3251895)),
    "toys-022": ("objects-d", (11.10026, 62.3932335, 14.416451, 24.4231765)),
    "toys-029": ("objects-d", (33.0812455, 32.71484, 8.25438, 19.72656)),
    "toys-030": ("objects-d", (45.0397375, 46.826175, 2.513295, 5.615235)),
    "toys-033": ("objects-d", (62.73284688, 37.5, 7.64732, 14.94141)),
    "toys-057": ("objects-d", (28.9408102, 64.6707805, 17.369127, 22.1456295)),
    "toys-065": ("objects-d", (49.7340364, 72.38952, 6.5295, 14.42688)),
    "toys-068": ("objects-d", (59.6876356, 72.38952, 8.05768, 14.42688)),
    "toys-069": ("objects-d", (74.88016688, 38.3974556, 11.2319625, 14.0439444)),
    "toys-081": ("objects-d", (71.1694148, 73.34155, 6.34815, 13.47485)),
    "toys-111": ("objects-d", (80.941664, 63.5832645, 11.058336, 23.2331355)),
}
MAIN_ROOM_ASSETS = {f"assets/zones/main-room-a-{size}.webp"
                    for size in ("640", "1024", "1600", "cover-960")}
CANDLEHOLDER_SHELF_ITEMS = {"toys-048", "toys-086", "toys-097", "toys-100"}
TOYS_COVER = "assets/zones/toys-a-cover-640.webp"
BATCH_EXISTING_ZONE = "accessories-c"
BATCH_COVER_ZONES = {"toys": "toys-f", "posters": "posters-c", "accessories": BATCH_EXISTING_ZONE}
DETAIL_NUMBER = "  $('detail-id').textContent = `${item.id} / ${item.number}`;"
TOYS_ROOM_TOTAL = """  const toysRoom = item.zone === 'toys-a' ? catalog?.zones.find(zone => zone.id === item.zone) : null;
  const detailNumber = toysRoom ? String(toysRoom.items.length).padStart(3, '0') : item.number;
  $('detail-id').textContent = `${item.id} / ${detailNumber}`;"""
TOYS_GLOW = """#zone-view[data-category="toys"] .layer-wrap.is-glow {
  filter: drop-shadow(0 0 7px #fff4dfa6) drop-shadow(0 0 16px #fff4df8c);
}
"""


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.references = []
        self.csp = []
        self.inline = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta" and attrs.get("http-equiv", "").lower() == "content-security-policy":
            self.csp.append(attrs.get("content", ""))
        if ((tag == "script" and not attrs.get("src")) or tag == "style" or
                any(key == "style" or key.startswith("on") for key in attrs)):
            self.inline.append(f"index.html:{self.getpos()[0]} ({tag})")
        for key in ("src", "href", "poster", "data"):
            value = attrs.get(key)
            if value and not value.startswith("#") and (key != "data" or tag == "object"):
                self.references.append(value)
        for key in ("srcset", "imagesrcset"):
            value = attrs.get(key)
            if value:
                self.references.extend(part.split()[0] for part in value.split(",") if part.strip())


def frontend_references():
    for name in ("index.html", "app.js", "styles.css"):
        source = (ROOT / name).read_text()
        if name.endswith(".html"):
            yield from ((name, value) for value in Page(source).references)
        elif name.endswith(".css"):
            for match in CSS_REF.finditer(re.sub(r"/\*.*?\*/", "", source, flags=re.S)):
                value = match[2] or match[4]
                if not value.startswith(("data:", "#")):
                    yield name, value
        else:
            for match in JS_STRING.finditer(source):
                value = match[2]
                if "${" not in value and looks_like_asset(value):
                    yield name, value


def data_references(ctx):
    # Recognize URL-bearing keys even for extensionless or malformed references.
    asset_keys = {"src", "image", "url", "href", "background", "cover", "poster",
                  "path", "layer", "images", "card_images", "detail_images"}
    for name, data in (("data/catalog.json", ctx.catalog), ("data/items.json", ctx.hub)):
        for key, value in walk_strings(data):
            field = re.sub(r"\[\d+\]", "", key.rsplit(".", 1)[-1])
            if value and (field in asset_keys or looks_like_asset(value)):
                yield f"{name}:{key}", value


def missing_files(ctx):
    refs = list(frontend_references()) + list(data_references(ctx))
    problems = []
    for owner, url in refs:
        path = site_path(url)
        if not path or not (ROOT / path).resolve().is_relative_to(ROOT):
            problems.append(f"{owner}: expected a same-site relative path, got {url!r}")
        elif not (ROOT / path).is_file():
            problems.append(f"{owner}: {path}")
    return result(f"{len(refs)} static and catalog references checked", sorted(set(problems)))


def csp(ctx):
    page = Page((ROOT / "index.html").read_text())
    problems = list(page.inline)
    if page.csp != ["default-src 'self'"]:
        problems.append("index.html: expected default-src 'self' as the only CSP directive")
    return result("same-origin CSP and no inline script/style", problems)


def private_source(ctx):
    problems = []
    for method in ("GET", "HEAD"):
        request = Request(ctx.origin + OWNER_SOURCE, method=method)
        try:
            with urlopen(request, timeout=10) as response:
                status = response.status
        except HTTPError as exc:
            status = exc.code
            exc.close()
        if status != 404:
            problems.append(f"{method} /{OWNER_SOURCE}: expected HTTP 404, got {status}")
    return result(f"GET and HEAD /{OWNER_SOURCE} checked for HTTP 404", problems)


def only_cache_tokens(text):
    text = ASSET_V.sub(r"\1<VERSION>\3", text)
    return URL_VERSION.sub(r"\1<VERSION>", text)


POSTERS_GLOW_SELECTOR = '#zone-view[data-category="posters"] .layer-wrap.is-glow'
RECTIFIED_POSTERS = {
    "posters-a": frozenset(range(1, 14)),
    "posters-b": frozenset({14, 15, 16, 17, 20, 21, 22, 23, 24, 25}),
    "posters-c": frozenset({24, 25}),
}
POSTER_WALL_ASSETS = {
    f"assets/zones/posters-a-{size}.webp" for size in (640, 1024, 1600)
} | {f"assets/zones/posters-{zone}-cover-640.webp" for zone in "abc"}


def is_rectified_poster(item):
    iid = item["id"]
    if re.fullmatch(r"poster-\d{3}", iid) is None:
        return False
    number = int(iid[-3:])
    return item.get("category") == "posters" and number in RECTIFIED_POSTERS.get(item.get("zone"), ())


def reviewed_card_paths(item, gallery_reviewed):
    iid = item["id"]
    zone = item.get("zone")
    if iid in BATCH_ITEMS:
        assigned = iid in BATCH_DISPLAY.get(zone, ()) or (zone == "main-room-a" and iid in MAIN_ROOM_ITEMS)
        if gallery_reviewed and iid in GALLERY_DISPLAY:
            assigned = zone == GALLERY_DISPLAY[iid]
        if not assigned:
            return set()
    elif not is_rectified_poster(item) and (
            iid not in (NEW_TOYS | SHELF_TOYS) or item.get("category") != "toys" or zone != "toys-a"):
        return set()
    expected = {f"assets/items/v2/{iid}-{size}.webp" for size in (400, 600)}
    entries = item.get("card_images")
    if (variants(entries) and len(entries) == 2 and
            {site_path(entry["src"]) for entry in entries} == expected and site_path(item.get("image")) in expected):
        return expected
    return set()


def item_without_photos(item, include_cards):
    photo_fields = {"detail_images", "image", "card_images"} if include_cards else {"detail_images"}
    normalized = {key: value for key, value in item.items() if key not in photo_fields}
    if include_cards and is_rectified_poster(item):
        normalized.pop("hotspot", None)
        geometry = {"left", "top", "width", "height", "rect"}
        normalized["layer"] = {key: value for key, value in item["layer"].items() if key not in geometry}
    return normalized


def without_allowed_catalog_changes(catalog, card_ids, added_ids):
    return {
        **catalog,
        "items": [item_without_photos(item, item["id"] in card_ids) for item in catalog["items"]
                  if item["id"] not in added_ids],
        "zones": [{**zone, "items": [iid for iid in zone["items"] if iid not in added_ids]}
                  if zone["id"] == "toys-a" else zone for zone in catalog["zones"]],
        "categories": [{**category, "count": category["count"] - len(added_ids)}
                       if category["id"] == "toys" else category for category in catalog["categories"]],
    }


def without_main_room_move(catalog):
    """Verify the reviewed relocation, then restore the old layout for older diff rules."""
    prior = json_from_git(MAIN_ROOM_REVIEW + "^", "data/catalog.json")
    reviewed = json_from_git(MAIN_ROOM_REVIEW, "data/catalog.json")
    normalized = {**catalog}
    for section in ("categories", "zones", "items"):
        original_rows = {row["id"]: row for row in prior[section]}
        updates = {row["id"]: row for row in reviewed[section] if row != original_rows.get(row["id"])}
        current_rows = {row["id"]: row for row in catalog[section]}
        for iid, approved in updates.items():
            current = current_rows.get(iid, {})
            # Item detail photos retain their existing diff allowance.
            if section == "items":
                if item_without_photos(current, False) != item_without_photos(approved, False):
                    return None
                current_rows[iid] = item_without_photos(original_rows[iid], False)
                if "detail_images" in current:
                    current_rows[iid]["detail_images"] = current["detail_images"]
            elif current != approved:
                return None
            elif iid in original_rows:
                current_rows[iid] = original_rows[iid]
            else:
                del current_rows[iid]
        normalized[section] = list(current_rows.values())
    redirects = dict(catalog["redirects"])
    for alias in reviewed["redirects"].keys() - prior["redirects"].keys():
        if redirects.pop(alias, None) != reviewed["redirects"][alias]:
            return None
    return {**normalized, "redirects": redirects}


def prior_frontend_if_reviewed(path, current):
    """Keep historical comparisons intact when the Main Room frontend matches its review."""
    approved = git("show", f"{MAIN_ROOM_REVIEW}:{path}").decode()
    if only_cache_tokens(current) == only_cache_tokens(approved):
        return git("show", f"{MAIN_ROOM_REVIEW}^:{path}").decode()
    return current


def catalog_change_allowed(before, after, card_ids):
    if any(zone["id"] == "main-room-a" for zone in after["zones"]) and not any(
            zone["id"] == "main-room-a" for zone in before["zones"]):
        after = without_main_room_move(after)
        if after is None:
            return False
    existing = {item["id"] for item in before["items"]}
    batch_ids = {item["id"] for item in after["items"] if item["id"] in BATCH_ITEMS - existing}
    if batch_ids:
        after = without_batch_additions(before, after, batch_ids, existing)
        if after is None:
            return False
    # The reviewed Objects B merge changes only the horizontal shelf positions
    # relative to the gallery baseline.
    old_items = {item["id"]: item for item in before["items"]}
    normalized = []
    for item in after["items"]:
        iid = item["id"]
        if iid in CANDLEHOLDER_SHELF_ITEMS and item.get("zone") == CANDLEHOLDER_ZONE and iid in existing:
            old = old_items[iid]
            layer = item["layer"]
            item = {**item,
                    "layer": {**layer, "left": old["layer"]["left"],
                              "rect": {**layer["rect"], "left": old["layer"]["rect"]["left"]}},
                    "hotspot": {**item["hotspot"], "left": old["hotspot"]["left"]}}
        normalized.append(item)
    after = {**after, "items": normalized}
    added = [item for item in after["items"] if item["id"] not in existing]
    added_ids = {item["id"] for item in added}
    if added:
        if not added_ids <= (NEW_TOYS | SHELF_TOYS):
            return False
        reviewed = json_from_git(BASE, "data/catalog.json")
        approved = [item_without_photos(item, True) for item in reviewed["items"] if item["id"] in added_ids]
        if [item_without_photos(item, True) for item in added if item["id"] in NEW_TOYS] != approved:
            return False
        members = next(zone["items"] for zone in after["zones"] if zone["id"] == "toys-a")
        if [iid for iid in members if iid in added_ids] != [item["id"] for item in added]:
            return False
    return (without_allowed_catalog_changes(before, card_ids, set()) ==
            without_allowed_catalog_changes(after, card_ids, added_ids))


def without_batch_additions(before, after, added_ids, existing_ids):
    if added_ids != BATCH_ITEMS - existing_ids:
        return None
    old_categories = {category["id"]: category for category in before["categories"]}
    normalized_zones = []
    counts = {}
    for zone in after["zones"]:
        zid, category = zone["id"], zone["category"]
        expected_members = BATCH_DISPLAY.get(zid, frozenset()) - existing_ids
        if not expected_members:
            normalized_zones.append(zone)
            continue
        members = [iid for iid in zone["items"] if iid in added_ids]
        if category != zid.rsplit("-", 1)[0] or set(members) != expected_members:
            return None
        counts[category] = counts.get(category, 0) + len(members)
        remaining = [iid for iid in zone["items"] if iid not in added_ids]
        if zid == BATCH_EXISTING_ZONE:
            normalized_zones.append({**zone, "items": remaining})
        elif remaining or zone != {
            "id": zid, "category": category, "letter": zid[-1],
            "images": [{"src": f"assets/zones/{zid}-{label}.webp", "width": width, "height": height}
                       for label, width, height in ((1600, 1536, 1024), (1024, 1024, 683), (640, 640, 427))],
            "cover": {"src": f"assets/zones/{zid}-cover-640.webp", "width": 640, "height": 427},
            "natural_size": [1536, 1024], "aspect": 1.5, "has_layout": True, "items": members,
        }:
            return None

    normalized_categories = []
    for category in after["categories"]:
        cid = category["id"]
        if cid in counts:
            if category["cover_zone"] != BATCH_COVER_ZONES[cid]:
                return None
            category = {**category, "cover_zone": old_categories[cid]["cover_zone"],
                        "count": category["count"] - counts[cid]}
        normalized_categories.append(category)
    return {**after, "zones": normalized_zones, "categories": normalized_categories,
            "items": [item for item in after["items"] if item["id"] not in added_ids]}


def reviewed_objects_scale(before, after):
    """Restore the exact reviewed rectangles when comparing with older catalog trees."""
    base_items = {item["id"]: item for item in before["items"]}
    original = {item["id"]: item for item in json_from_git(OBJECTS_SCALE_BASE, "data/catalog.json")["items"]}
    normalized = []
    matched = set()
    for item in after["items"]:
        iid = item["id"]
        if iid in OBJECTS_SCALE_RECTS and iid in base_items:
            zone, coords = OBJECTS_SCALE_RECTS[iid]
            old = original[iid]
            rect = dict(zip(RECT_FIELDS, coords))
            layer = item["layer"]
            if (item.get("zone") == old["zone"] == zone and
                    item.get("category") == old["category"] == "objects" and
                    item.get("hotspot") == layer.get("rect") == rect and
                    all(layer.get(key) == value for key, value in rect.items())):
                matched.add(iid)
                item = {**item, "hotspot": old["hotspot"],
                        "layer": {**layer, **{key: old["layer"][key] for key in RECT_FIELDS},
                                  "rect": old["layer"]["rect"]}}
        normalized.append(item)
    covers = {
        f"assets/zones/{zone}-cover-640.webp"
        for zone in {zone for zone, _ in OBJECTS_SCALE_RECTS.values()}
        if all(iid in matched for iid, (zid, _) in OBJECTS_SCALE_RECTS.items() if zid == zone)
    }
    return {**after, "items": normalized}, covers

RELEASE_ROOM_ASSETS = {"assets/zones/layers/toys-058.webp"} | {
    f"assets/zones/{zone}-cover-640.webp" for zone in ("objects-a", "objects-d", "rugs-a")
}
RELEASE_FLOOR_LEFT = {
    "toys-022": 11.10026,
    "toys-057": 26.34573,
    "toys-065": 44.51483,
    "toys-068": 56.34742,
    "toys-081": 69.70818,
    "toys-111": 81.35942,
}
RELEASE_ITEM_RECTS = {
    "toys-058": (36.5, 89.3, 27, 8.77499),
    "toys-071": (48.42967, 35.38976, 16.21094, 17.05164),
}


def with_reviewed_release_layout(before, after):
    """Apply only the reviewed title, rug relocation and placement fields to the baseline."""
    updated = deepcopy(before)
    categories = {row["id"]: row for row in updated["categories"]}
    zones = {row["id"]: row for row in updated["zones"]}
    if not {"objects-d", "rugs-a"} <= zones.keys():
        return before
    if categories["main-room"]["label"] == "Main Room":
        categories["main-room"]["label"] = "主房间"
    moved = "toys-058" in zones["objects-d"]["items"]
    if moved:
        categories["objects"]["count"] -= 1
        categories["rugs"]["count"] += 1
        zones["objects-d"]["items"].remove("toys-058")
        zones["rugs-a"]["items"].append("toys-058")
        for alias in ("objects/d/toys-058", "objects/objects-d/toys-058"):
            updated["redirects"][alias] = "#/item/toys-058"

    current = {row["id"]: row for row in after["items"]}
    for item in updated["items"]:
        iid = item["id"]
        if iid == "toys-058" and moved:
            item.update(category="rugs", zone="rugs-a")
        if iid not in current:
            continue
        if iid in RELEASE_FLOOR_LEFT:
            rect = {"left": RELEASE_FLOOR_LEFT[iid]}
        elif iid in RELEASE_ITEM_RECTS:
            rect = dict(zip(RECT_FIELDS, RELEASE_ITEM_RECTS[iid]))
        else:
            continue
        placement = current[iid]
        layer = placement["layer"]
        if (placement.get("zone") == item["zone"] and
                all(layer.get(key) == layer["rect"].get(key) ==
                    placement["hotspot"].get(key) == value for key, value in rect.items())):
            item["hotspot"].update(rect)
            item["layer"].update(rect)
            item["layer"]["rect"].update(rect)
    return updated


def with_reviewed_main_room_title(before):
    return (before
            .replace("id === 'objects' || id === 'rugs'",
                     "id === 'main-room' || id === 'objects' || id === 'rugs'")
            .replace("view.lang = isMainRoom ? 'en' : document.documentElement.lang;",
                     "view.lang = document.documentElement.lang;")
            .replace("        a.lang = 'en';\n", "")
            .replace("title.textContent = c.label_en;", "title.textContent = bilingualLabel(c);"))


def normalize_phase_two_recuts(catalog):
    """Restore only the approved geometry before running historical scope checks."""
    original = {item["id"]: item for item in
                json_from_git(PHASE_ONE_RECUT, "data/catalog.json")["items"]
                if item["id"] in PHASE_TWO_ROOM_RECTS}
    items = []
    assets = set()
    for item in catalog["items"]:
        iid = item["id"]
        if iid in original:
            zone, coordinates = PHASE_TWO_ROOM_RECTS[iid]
            expected = dict(zip(RECT_FIELDS, coordinates))
            layer = item["layer"]
            path = original[iid]["layer"]["image"]
            if (item["zone"] == zone and layer["image"] == path
                    and layer["rect"] == item["hotspot"] == expected
                    and all(layer.get(key) == value for key, value in expected.items())):
                old_layer = original[iid]["layer"]
                item = {**item, "hotspot": original[iid]["hotspot"],
                        "layer": {**layer, **old_layer["rect"], "rect": old_layer["rect"]}}
                assets.add(path)
        items.append(item)
    return {**catalog, "items": items}, assets


def detail_diff(ctx):
    # The room migration is a reviewed feature diff. Future mixed detail edits
    # compare against that immutable tree, including staged and untracked files.
    gallery_reviewed = git("merge-base", "HEAD", GALLERY_REVIEW).decode().strip() == GALLERY_REVIEW
    if gallery_reviewed and git("merge-base", ctx.base, GALLERY_REVIEW).decode().strip() == ctx.base:
        ctx = Context(GALLERY_REVIEW, ctx.origin)
    changed = ctx.changes
    if not any(path.startswith(DETAIL_DIR) for path in changed):
        return result(f"no detail asset changed vs {ctx.base[:7]}", [])
    cards = {item["id"]: paths for item in ctx.catalog["items"] if (paths := reviewed_card_paths(item, gallery_reviewed))}
    card_paths = set().union(*cards.values())
    poster_assets = {f"assets/zones/layers/{item['id']}.webp" for item in ctx.catalog["items"]
                     if item["id"] in cards and is_rectified_poster(item)}
    if poster_assets:
        poster_assets.update(POSTER_WALL_ASSETS)
    shelf_assets = {f"assets/zones/layers/{iid}.webp" for iid in SHELF_TOYS if iid in cards}
    if shelf_assets:
        shelf_assets.add(TOYS_COVER)
    batch_assets = {f"assets/zones/layers/{iid}.webp" for iid in BATCH_ITEMS & cards.keys()}
    if batch_assets:
        batch_assets.update(f"assets/zones/{zid}-cover-640.webp" for zid in BATCH_DISPLAY)
        batch_assets.update(f"assets/zones/{zid}-{width}.webp"
                            for zid in BATCH_DISPLAY if zid != BATCH_EXISTING_ZONE for width in (640, 1024, 1600))
    base_catalog = json_from_git(ctx.base, "data/catalog.json")
    before_shelf = {item["id"]: item["layer"]["left"] for item in base_catalog["items"]
                    if item["id"] in CANDLEHOLDER_SHELF_ITEMS and item["zone"] == CANDLEHOLDER_ZONE}
    after_shelf = {item["id"]: item["layer"]["left"] for item in ctx.catalog["items"]
                   if item["id"] in CANDLEHOLDER_SHELF_ITEMS and item["zone"] == CANDLEHOLDER_ZONE}
    compare_catalog, phase_two_assets = normalize_phase_two_recuts(ctx.catalog)
    scale_covers = set()
    if git("merge-base", ctx.base, OBJECTS_SCALE_BASE).decode().strip() == ctx.base:
        compare_catalog, scale_covers = reviewed_objects_scale(base_catalog, compare_catalog)
    companion_assets = card_paths | shelf_assets | batch_assets | poster_assets | scale_covers | phase_two_assets
    if before_shelf.keys() == after_shelf.keys() and before_shelf != after_shelf:
        companion_assets.add(f"assets/zones/{CANDLEHOLDER_ZONE}-cover-640.webp")
    if gallery_reviewed:
        companion_assets |= RELEASE_ROOM_ASSETS
        base_catalog = with_reviewed_release_layout(base_catalog, compare_catalog)
    recut = next((item for item in compare_catalog["items"] if item["id"] == RECUT_ITEM), {})
    recut_layer = recut.get("layer", {})
    recut_reviewed = (
        recut.get("zone") == "objects-c"
        and recut_layer.get("image") == f"assets/zones/layers/{RECUT_ITEM}.webp"
        and recut.get("hotspot") == recut_layer.get("rect") == RECUT_RECT
        and all(recut_layer.get(key) == value for key, value in RECUT_RECT.items())
    )
    if recut_reviewed:
        companion_assets.add(recut_layer["image"])
        # Compare every other field on the recut item against the existing baseline.
        base_catalog = deepcopy(base_catalog)
        original = next(item for item in base_catalog["items"] if item["id"] == RECUT_ITEM)
        original["layer"].update(RECUT_RECT, rect=RECUT_RECT)
        original["hotspot"] = RECUT_RECT
    audit_artifacts = RECUT_REPORTS | PHASE_TWO_ARTIFACTS | {"screens/before/home.jpg"} | {
        f"screens/before/{zone['id']}.jpg" for zone in base_catalog["zones"]
    } | {f"screens/audit/sheet-{index:02d}.jpg" for index in range(1, 29)}
    predates_main_room = not any(zone["id"] == "main-room-a" for zone in base_catalog["zones"])
    problems = []
    for path in changed:
        if path.startswith(DETAIL_DIR) and path.endswith(".webp"):
            continue
        if path in MAIN_ROOM_ASSETS and (ROOT / path).is_file() and (
                (ROOT / path).read_bytes() == git("show", f"{MAIN_ROOM_REVIEW}:{path}")):
            continue
        if path in companion_assets and (ROOT / path).is_file():
            continue
        if recut_reviewed and path in audit_artifacts and (ROOT / path).is_file():
            continue
        if path in {".surgeignore", "README.md", "tools/check_all.py"} or path.startswith("tools/checks/"):
            continue
        if path == "data/catalog.json":
            if not catalog_change_allowed(base_catalog, compare_catalog, cards.keys()):
                problems.append(f"{path}: edits outside detail photos and reviewed catalog additions")
        elif path in CACHE_FILES:
            before = git("show", f"{ctx.base}:{path}").decode()
            current = (ROOT / path).read_text() if (ROOT / path).is_file() else ""
            if predates_main_room:
                current = prior_frontend_if_reviewed(path, current)
            if path == "app.js" and "toys-044" in cards and DETAIL_NUMBER in before:
                before = before.replace(DETAIL_NUMBER, TOYS_ROOM_TOTAL, 1)
            accepted = {only_cache_tokens(before)}
            if path == "app.js" and gallery_reviewed:
                accepted.add(only_cache_tokens(with_reviewed_main_room_title(before)))
            if only_cache_tokens(current) not in accepted:
                problems.append(f"{path}: edits outside cache tokens and the reviewed frontend changes")
        elif path in {"styles.css", OWNER_SOURCE}:
            reviewed_ref = BASE
            if path == "styles.css":
                reviewed_ref = GALLERY_REVIEW if gallery_reviewed else RECORDS_SPINE_FIX
            current = (ROOT / path).read_bytes() if (ROOT / path).is_file() else None
            expected = git("show", f"{reviewed_ref}:{path}")
            if path == "styles.css" and current and not gallery_reviewed:
                current = prior_frontend_if_reviewed(path, current.decode()).encode()
            if path == "styles.css" and current and shelf_assets and not gallery_reviewed:
                if poster_assets:
                    current = current.replace(f",\n{POSTERS_GLOW_SELECTOR}".encode(), b"", 1)
                current = current.replace(TOYS_GLOW.encode(), b"", 1)
            accepted = {expected}
            if path == "styles.css" and gallery_reviewed:
                accepted.add(expected.replace(
                    b"font-size: clamp(32px, 4vw, 60px); }",
                    b"font-size: clamp(32px, 3.4vw, 52px); text-wrap: balance; }",
                ) + b'\n#zone-view[data-category="rugs"] [data-layer-item-id="toys-058"]:not(.is-glow) {\n'
                    b'  filter: drop-shadow(1px 1px 2px #32271a42);\n}\n')
            if current not in accepted:
                problems.append(f"{path}: differs from the reviewed file at {reviewed_ref}")
        else:
            problems.append(path)
    return result("detail WebPs and reviewed companion changes", problems)


def asset_version(source):
    versions = ASSET_V.findall(source)
    return versions[0][1] if len(versions) == 1 else None


def cache_version(ctx):
    current = asset_version((ROOT / "app.js").read_text())
    problems = []
    if not current:
        problems.append("app.js: expected one ASSET_V assignment")
    for name in ("index.html", "app.js", "styles.css", "favicon.svg"):
        source = (ROOT / name).read_text()
        for match in URL_VERSION.finditer(source):
            version = match[2]
            if version != current:
                problems.append(f"{name}: v={version}, expected {current}")
    for owner, url in data_references(ctx):
        for _, version in URL_VERSION.findall(url):
            if version != current:
                problems.append(f"{owner}: v={version}, expected {current}")
    refs = {site_path(url) for _, url in list(frontend_references()) + list(data_references(ctx))}
    served = [p for p in ctx.changes if p in refs or p in CACHE_FILES or p == "styles.css"
              or p.startswith("assets/") or p in {"data/catalog.json", "data/items.json"}
              or ("/" not in p and urlsplit(p).path and
                  any(p.endswith(suffix) for suffix in ASSET_SUFFIXES))]
    before = asset_version(git("show", f"{ctx.base}:app.js").decode())
    if current == before and served:
        problems.extend(f"{path}: changed with ASSET_V still {current}" for path in served)
    return result(f"ASSET_V={current}; {len(served)} served file(s) changed vs base", sorted(set(problems)))
