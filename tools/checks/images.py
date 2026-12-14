"""Decoded image, responsive variants and metadata checks."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import PurePosixPath
import re
from urllib.parse import quote, urljoin
from urllib.request import urlopen

from PIL import Image

from .catalog import REVIEWED_CUTOUTS, SHELF_TOYS, variants
from .common import DETAIL_DIR, ROOT, result, site_path

PNG_HEADER = b"\x89PNG\r\n\x1a\n"
MARKERS = re.compile(
    rb"\b(?:c2pa|jumbf?|openai|dall[ ._-]*e?|midjourney|stable[ _-]*diffusion|"
    rb"firefly|trainedalgorithmicmedia)\b", re.I)
WEBP_PIXELS = {b"VP8 ", b"VP8L", b"VP8X", b"ALPH", b"ANIM", b"ANMF"}
TRANSPARENT_DETAILS = {
    "poster-017", "poster-026", "toys-068", "toys-071", "toys-075", "toys-080",
    "toys-081", "toys-085", "toys-087", "toys-091", "toys-092", "toys-093", "toys-101",
}
RECORD_PHOTOS = ("card_images", "disc_images", "back_images")


def check_decoded(url, expected_size=None, modes=None):
    path = site_path(url)
    if not path or PurePosixPath(path).suffix.lower() != ".webp":
        return "expected a same-site .webp"
    try:
        with Image.open(ROOT / path) as image:
            image.load()
            if image.format != "WEBP":
                return f"decoded as {image.format}, expected WEBP"
            if expected_size is not None and image.size != expected_size:
                return f"decoded size {image.size}, declared {expected_size}"
            if modes and image.mode not in modes:
                return f"decoded mode {image.mode}, expected {' or '.join(modes)}"
            if getattr(image, "is_animated", False):
                return "expected a single static frame"
    except (OSError, ValueError) as exc:
        return f"cannot decode ({exc})"
    return None


def get_status(origin, url):
    request_url = urljoin(origin, quote(url, safe="/?=&%+"))
    try:
        with urlopen(request_url, timeout=10) as response:
            if response.status != 200 or response.geturl() != request_url:
                return f"HTTP {response.status} at {response.geturl()}"
            response.read()
    except OSError as exc:
        return str(exc)
    return None


def detail_images(ctx):
    urls = {}
    problems = []
    count = 0
    for item in ctx.catalog["items"]:
        if "detail_images" not in item:
            continue
        count += 1
        entries = item["detail_images"]
        iid = item["id"]
        if not variants(entries):
            problems.append(f"{iid}: invalid detail image descriptors")
            continue
        sizes = Counter((entry["width"], entry["height"]) for entry in entries)
        if sizes != {(800, 800): 1, (400, 400): 1}:
            problems.append(f"{iid}: expected exactly one 800×800 and one 400×400 detail")
        for entry in entries:
            url = entry["src"]
            path = site_path(url)
            if not path or not path.startswith(DETAIL_DIR) or not path.endswith(".webp"):
                problems.append(f"{iid}: detail outside {DETAIL_DIR} or .webp convention ({url})")
                continue
            urls.setdefault(url, set()).add(iid)
            modes = ("RGBA",) if iid in TRANSPARENT_DETAILS else ("RGB",)
            issue = check_decoded(url, (entry["width"], entry["height"]), modes)
            if issue:
                problems.append(f"{iid}/{url}: {issue}")
    with ThreadPoolExecutor(max_workers=12) as pool:
        for url, issue in zip(urls, pool.map(lambda url: get_status(ctx.origin, url), urls)):
            if issue:
                problems.append(f"{','.join(sorted(urls[url]))}/{url}: {issue}")
    return result(f"{count} items with details; {len(urls)} URLs fetched and decoded", problems)


def orphan_details(ctx):
    used = {site_path(entry["src"]) for item in ctx.catalog["items"]
            for entry in item.get("detail_images", []) if isinstance(entry, dict) and "src" in entry}
    files = {p.relative_to(ROOT).as_posix() for p in (ROOT / DETAIL_DIR).rglob("*")
             if p.is_file()}
    return result(f"{len(files)} files under {DETAIL_DIR}", sorted(files - used))


def card_images(ctx):
    problems = []
    count = 0
    for item in ctx.catalog["items"]:
        iid = item["id"]
        if item["category"] == "records":
            for key in RECORD_PHOTOS:
                entries = item.get(key)
                if not variants(entries):
                    problems.append(f"{iid}.{key}: invalid Records image descriptors")
                    continue
                if entries and (sorted(entry["width"] for entry in entries) != [400, 800] or
                                key == "card_images" and any(e["width"] != e["height"] for e in entries)):
                    problems.append(f"{iid}.{key}: expected 400px and 800px wide variants, square for covers")
                for entry in entries:
                    count += 1
                    issue = check_decoded(entry["src"], (entry["width"], entry["height"]), ("RGB",))
                    if issue:
                        problems.append(f"{iid}/{entry['src']}: {issue}")
            continue
        entries = item.get("card_images")
        if not entries and not item.get("image"):
            continue  # The app supports an explicitly unavailable photo.
        if not variants(entries) or len(entries) != 2:
            problems.append(f"{iid}: expected two card WebP variants")
            continue
        widths = sorted(max(e["width"], e["height"]) for e in entries)
        # A smaller source is never upscaled to 600, and the companion is
        # reduced to two thirds of the larger variant (rounded).
        if widths[1] > 600 or abs(widths[0] - widths[1] * 2 / 3) > 1:
            problems.append(f"{iid}: unexpected card long edges {widths}; expected 400/600 or a scaled-down pair")
        for entry in entries:
            count += 1
            issue = check_decoded(entry["src"], (entry["width"], entry["height"]), ("RGBA",))
            if issue:
                problems.append(f"{iid}/{entry['src']}: {issue}")
    return result(f"{count} decoded card and Records WebP variants", problems)


def layer_images(ctx):
    problems = []
    count = 0
    for item in [*ctx.catalog["items"], *ctx.hub]:
        if not item.get("layer"):
            continue
        count += 1
        url = item["layer"].get("image")
        # Rectangular objects can use an opaque WebP. Suspended/lifted cutouts
        # use an alpha channel, as do the hub sprites.
        cutout = (item in ctx.hub or item["id"] in (SHELF_TOYS | REVIEWED_CUTOUTS)
                  or item["layer"].get("motion") in {"hang", "lift"})
        modes = ("RGBA",) if cutout else ("RGB", "RGBA")
        issue = check_decoded(url, modes=modes)
        if issue:
            problems.append(f"{item['id']}/{url}: {issue}")
        if not issue and item["id"] in REVIEWED_CUTOUTS:
            with Image.open(ROOT / site_path(url)) as image:
                if image.getchannel("A").getextrema() != (0, 255):
                    problems.append(f"{item['id']}/{url}: expected clear background and opaque subject pixels")
    return result(f"{count} decoded layer WebPs; alpha required for moving and reviewed cutouts", problems)


def riff_metadata(data):
    found = set()
    end = int.from_bytes(data[4:8], "little") + 8
    offset = 12
    if end < offset or end > len(data):
        return {"malformed RIFF size"}
    while offset + 8 <= end:
        tag = data[offset:offset + 4]
        size = int.from_bytes(data[offset + 4:offset + 8], "little")
        start = offset + 8
        offset = start + size + (size & 1)
        if offset > end:
            return found | {"malformed RIFF chunk"}
        if tag in {b"EXIF", b"XMP ", b"JUMB", b"C2PA"} or tag.lower() in {b"jumb", b"c2pa"}:
            found.add(f"WebP {tag.decode().strip()} chunk")
        if tag not in WEBP_PIXELS:
            found.update(match[0].decode().lower() for match in MARKERS.finditer(data[start:start + size]))
    if offset != end:
        found.add("malformed RIFF trailer")
    found.update(match[0].decode().lower() for match in MARKERS.finditer(data[end:]))
    return found


def png_metadata(data):
    found = set()
    offset = len(PNG_HEADER)
    while offset + 12 <= len(data):
        size = int.from_bytes(data[offset:offset + 4], "big")
        tag = data[offset + 4:offset + 8]
        start = offset + 8
        offset = start + size + 4
        if offset > len(data):
            return found | {"malformed PNG chunk"}
        if tag in {b"tEXt", b"iTXt", b"zTXt", b"caBX", b"jumb", b"c2pa"}:
            found.add(f"PNG {tag.decode()} chunk")
        if tag != b"IDAT":
            found.update(match[0].decode().lower() for match in MARKERS.finditer(data[start:start + size]))
        if tag == b"IEND":
            found.update(match[0].decode().lower() for match in MARKERS.finditer(data[offset:]))
            return found
    return found | {"missing PNG IEND"}


def metadata_flags(path):
    data = path.read_bytes()
    found = set()
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        found = riff_metadata(data)
    elif data.startswith(PNG_HEADER):
        found = png_metadata(data)
    with Image.open(path) as image:
        if any(key in image.info for key in ("xmp", "XML:com.adobe.xmp")):
            found.add("XMP")
        software = str(image.getexif().get(305, "")).encode()
        if MARKERS.search(software):
            found.add(f"EXIF Software {software.decode()!r}")
        for segment, payload in getattr(image, "applist", []):
            if segment == "APP11" and payload.startswith(b"JP"):
                found.add("JPEG JUMBF/APP11")
            found.update(match[0].decode().lower() for match in MARKERS.finditer(payload))
        if image.info.get("icc_profile"):
            found.add("ICC profile")
    return found


def image_paths(ctx, group):
    if group == "detail":
        referenced = {site_path(e.get("src")) for item in ctx.catalog["items"]
                      for e in item.get("detail_images", []) if isinstance(e, dict)}
        return referenced | {p.relative_to(ROOT).as_posix() for p in (ROOT / DETAIL_DIR).rglob("*")
                             if p.is_file() and p.suffix.lower() in {".webp", ".png", ".jpg", ".jpeg", ".avif"}}
    items = [*ctx.catalog["items"], *ctx.hub]
    if group == "card":
        return ({site_path(item.get("image")) for item in items} |
                {site_path(entry.get("src")) for item in items
                 for field in (RECORD_PHOTOS if item.get("category") == "records" else ("card_images",))
                 for entry in item.get(field, []) if isinstance(entry, dict)})
    return {site_path((i.get("layer") or {}).get("image")) for i in items}


def metadata_group(ctx, group):
    paths = sorted(image_paths(ctx, group) - {None})
    problems = []
    flagged = 0
    for path in paths:
        try:
            flags = metadata_flags(ROOT / path)
        except (OSError, ValueError, SyntaxError) as exc:
            problems.append(f"{path}: cannot inspect ({exc})")
            continue
        if flags:
            flagged += 1
            problems.append(f"{path}: {', '.join(sorted(flags))}")
    return result(f"{group}: {len(paths)} file(s), {flagged} flagged, {len(problems) - flagged} unreadable", problems)


def no_ai_metadata(ctx):
    return metadata_group(ctx, "detail")


def card_metadata(ctx):
    return metadata_group(ctx, "card")


def layer_metadata(ctx):
    return metadata_group(ctx, "layer")


def zone_images(ctx):
    problems = []
    count = 0
    for zone in ctx.catalog["zones"]:
        entries = zone.get("images", [])
        if zone.get("cover"):
            entries = [*entries, zone["cover"]]
        for entry in entries:
            count += 1
            uri = entry["src"]
            issue = check_decoded(uri, (entry["width"], entry["height"]), ("RGB",))
            if not issue:
                flags = metadata_flags(ROOT / site_path(uri))
                if flags:
                    issue = ", ".join(sorted(flags))
            if issue:
                problems.append(f"{zone['id']}/{uri}: {issue}")
    return result(f"{count} zone and cover WebPs decoded and checked for metadata", problems)
