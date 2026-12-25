"""Validate the independently photographed items and their legacy routes."""
from hashlib import sha256
import json
import re
from urllib.parse import urlsplit

from PIL import Image

from .common import ROOT, json_file, result

LEGACY = "sub" + "collections"
RETIRED = dict(zip((f"toys-{n}" for n in range(115, 119)),
                   ("#/toys/h", "#/objects/e", "#/magnets/a", "#/toys/n")))
LABELS = {"zh-Hans": "磁贴", "zh-Hant": "磁貼", "en": "Magnets", "ja": "マグネット", "ko": "자석"}
INSIGNIA = {f"pin-{n:03d}" for n in (18, 19, 20, 21, 32, 65, 79, 85, 90, 99, 105, 106, 107)}


def digest(item):
    """Bind source photo, translations and delivered assets to the reviewed slot."""
    paths = [item["layer"]["image"]] + [v["src"] for v in item["detail_images"] + item["card_images"]]
    evidence = {key: item.get(key) for key in (
        "id", "product", "category", "zone", "name", "display_name", "names", "descriptions", "brand", "series", "year")}
    evidence["assets"] = {p: sha256((ROOT / p).read_bytes()).hexdigest() for p in paths}
    return sha256(json.dumps(evidence, sort_keys=True).encode()).hexdigest()


def standalone(ctx):
    problems = []
    catalog = ctx.catalog
    categories = {c["id"]: c for c in catalog["categories"]}
    magnets = categories.get("magnets", {})
    if (magnets.get("labels") != LABELS or magnets.get("label_en") != LABELS["en"]
            or magnets.get("label") != LABELS["zh-Hans"] or magnets.get("cover_zone") != "magnets-a"):
        problems.append("wrong Magnets labels or cover")
    for path in [LEGACY + ".js", LEGACY + ".css", "data/" + LEGACY, "assets/" + LEGACY]:
        if (ROOT / path).exists():
            problems.append(f"obsolete file or directory {path}")
    for name in ("app.js", "styles.css", "index.html", "lang-init.js", "data/catalog.json", "data/featured.json"):
        text = (ROOT / name).read_text().lower()
        if any(token in text for token in (LEGACY[:-1], "collection-dialog", "slot-map", "collection-actions")):
            problems.append(f"{name}: obsolete display references")
    public = json.dumps({k: v for k, v in catalog.items() if k != "redirects"})
    public += (ROOT / "data/color-sort.json").read_text() + (ROOT / "data/featured.json").read_text()
    for iid, destination in RETIRED.items():
        if iid in public or any((ROOT / "assets").rglob(f"{iid}*.webp")):
            problems.append(f"{iid}: retired item or photo still present")
        for prefix in ("", "item/"):
            if catalog["redirects"].get(prefix + iid) != destination:
                problems.append(f"{prefix}{iid}: broken redirect")

    approved = json_file(ROOT / "tools/checks/baseline/products.json")
    photos = {i["id"]: i for i in catalog["items"] if "product" in i}
    if photos.keys() != approved.keys():
        problems.append(f"unreviewed or missing products {sorted(photos.keys() ^ approved.keys())}")
    if not INSIGNIA <= photos.keys():
        problems.append("missing military insignia from Objects")
    slots = set()
    for item in catalog["items"]:
        iid = item["id"]
        if item["category"] == "magnets" and (
                iid not in approved or not iid.startswith("magnet-")
                or re.search(r"cap badge|military badge|帽徽", str(item["names"]), re.I)):
            problems.append(f"{iid}: unapproved fridge item or excluded cap badge")
        if iid not in photos:
            continue
        product = item["product"]
        slot = product["slot_id"]
        category = "magnets" if slot.startswith("mag-") else "objects" if slot.startswith("pin-") else "toys"
        if slot in slots or item["category"] != category:
            problems.append(f"{iid}: duplicated slot or wrong category")
        slots.add(slot)
        if product["confidence"] not in ("likely", "verified") or not re.fullmatch("[0-9a-f]{64}", product["sha256"]):
            problems.append(f"{iid}: invalid evidence")
        evidence_links = {"source_url", "image_url"} | ({"photo_page", "series_source_url"} & product.keys())
        for key in evidence_links:
            url = urlsplit(product[key])
            if not url.hostname or url.scheme not in ("http", "https"):
                problems.append(f"{iid}: invalid {key}")
        for key in ("names", "descriptions"):
            if item[key].keys() != LABELS.keys() or not all(s.strip() for s in item[key].values()):
                problems.append(f"{iid}: missing translation in {key}")
        layer = item["layer"]
        if (item["hotspot"] != layer["rect"] or any(layer[k] != v for k, v in layer["rect"].items())
                or layer["fallback"] or len(item["detail_images"]) != 2 or len(item["card_images"]) != 2
                or item["image"] != item["card_images"][0]["src"]):
            problems.append(f"{iid}: wrong hotspot or incomplete photo variants")
        try:
            if digest(item) != approved.get(iid):
                problems.append(f"{iid}: source, metadata or photos differ from review")
            with Image.open(ROOT / layer["image"]) as image:
                if image.mode != "RGBA" or image.getextrema()[3] != (0, 255):
                    problems.append(f"{iid}: missing cutout alpha or empty layer")
        except OSError as exc:
            problems.append(f"{iid}: {exc}")
    return result(f"{len(slots)} reviewed product photos and placements, 5 languages, 4 retired displays", problems)
