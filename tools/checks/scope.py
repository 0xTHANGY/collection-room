"""Diff boundaries, static asset references and cache tokens."""
from collections import Counter
from html.parser import HTMLParser
import re
from urllib.parse import urlsplit
from urllib.request import HTTPError, Request, urlopen

from .catalog import DECEMBER_ADDITIONS
from .common import (
    ASSET_SUFFIXES, CACHE_FILES, DETAIL_DIR, ROOT, changed_paths, git, json_from_git, json_file,
    looks_like_asset, result, site_path, walk_strings,
)

ASSET_V = re.compile(r"(\b(?:const|let|var)\s+ASSET_V\s*=\s*['\"])([^'\"]+)(['\"])")
URL_VERSION = re.compile(r"([?&]v=)([a-zA-Z0-9._~%+-]+)")
CSS_REF = re.compile(
    r"""url\(\s*(['"]?)([^)'"]+?)\1\s*\)|@import\s+(['"])([^'"]+)\3""", re.I)
JS_STRING = re.compile(r"""(['"`])((?:\\.|(?!\1)[^\\\n])*)\1""")
OWNER_SOURCE = "data/source/owner-items-20261207b.json"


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
    for name in ("index.html", "app.js", "styles.css", "subcollections.js", "subcollections.css"):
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
    for path in (ROOT / "data").glob("*.json"):
        name = path.relative_to(ROOT)
        data = json_file(path)
        for key, value in walk_strings(data):
            field = re.sub(r"\[\d+\]", "", key.rsplit(".", 1)[-1])
            is_asset = field in asset_keys and not (path.name == "outfit-tags.json" and field == "layer")
            if value and (is_asset or looks_like_asset(value)):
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


# The Atlas changes preceded this import but are not yet on live-port.
ATLAS_BASE = "2009827a3c48749fd7e76dc02041ae2ce2bd0e5f"

# The four displays share existing shelves. Limit their geometry exceptions to
# the neighbors on each affected row, preserving the order of all existing IDs.
DISPLAY_NEIGHBORS = {
    "toys-115": (42, 43, 44, 59, 62, 63, 64, 55),
    "toys-116": (5, 6, 7),
    "toys-117": (9, 10, 89),
    "toys-118": (18, 19, 90, 91, 108, 109, 112),
    "toys-119": (74, 87, 88, 21),
}


def stable_catalog(data, added):
    """Exclude only imported rows, their membership/counts and neighbor geometry."""
    rooms = {DECEMBER_ADDITIONS[iid] for iid in added if iid not in DISPLAY_NEIGHBORS}
    neighbors = {f"toys-{n:03d}" for iid in added for n in DISPLAY_NEIGHBORS.get(iid, ())}
    counts = Counter(row["category"] for row in data["items"] if row["id"] in added)
    items = []
    for row in data["items"]:
        if row["id"] in added:
            continue
        item = {k: v for k, v in row.items() if k != "detail_images"}
        if item.get("subcollection") == f"data/subcollections/{row['id']}.json":
            del item["subcollection"]
        if item["zone"] in rooms or item["id"] in neighbors:
            for field in ("layer", "hotspot"):
                item[field] = {k: v for k, v in row[field].items()
                               if k not in {"left", "top", "width", "height", "rect"}}
        items.append(item)
    return {
        **data, "items": items,
        "categories": [{**c, "count": c["count"] - counts[c["id"]]} for c in data["categories"]],
        "zones": [{**z, "items": [i for i in z["items"] if i not in added]} for z in data["zones"]],
    }


def add_poster_room(data):
    """Expect a copy of B's layout descriptors and only the two obsolete zone redirects gone."""
    zones = data["zones"].copy()
    index = next(i for i, zone in enumerate(zones) if zone["id"] == "posters-b")
    room = zones[index]

    def variant(image):
        return {**image, "src": image["src"].replace("posters-b-", "posters-c-")}

    zones.insert(index + 1, {
        **room, "id": "posters-c", "letter": "c", "items": [],
        "images": [variant(image) for image in room["images"]],
        "cover": variant(room["cover"]),
    })
    redirects = data["redirects"].copy()
    for route in ("posters/c", "posters/posters-c"):
        if redirects.get(route) == "#/posters/b":
            del redirects[route]
    return {**data, "zones": zones, "redirects": redirects}


def frontend_without_collections(source):
    """Allow only the dialog markup, its stylesheet, script and two detail hooks."""
    source = only_cache_tokens(source)
    source = re.sub(r"<!-- Subcollections -->\n.*?<!-- /Subcollections -->\n", "", source, flags=re.S)
    for line in ('<script src="subcollections.js?v=<VERSION>" defer></script>',
                 '<link rel="stylesheet" href="subcollections.css?v=<VERSION>">',
                 '  subcollections.attach(item);', '  subcollections.close();'):
        source = source.replace(line + "\n", "")
    return source


def detail_diff(ctx):
    if not any(path.startswith(DETAIL_DIR) for path in ctx.changes):
        return result(f"no detail asset changed vs {ctx.base[:7]}", [])

    base, paths = ctx.base, ctx.changes
    old = json_from_git(base, "data/catalog.json")
    current = {i["id"] for i in ctx.catalog["items"]}
    added = (DECEMBER_ADDITIONS.keys() & current) - {i["id"] for i in old["items"]}
    allowed = set()
    caps = {iid for iid in added if DECEMBER_ADDITIONS[iid].startswith("hats-")}
    if added:
        if git("merge-base", base, ATLAS_BASE).decode().strip() == base:
            base = ATLAS_BASE
            paths = changed_paths(base)
            old = json_from_git(base, "data/catalog.json")
        allowed.add("data/color-sort.json")  # color_sort checks exact regeneration
        for iid in added:
            room = DECEMBER_ADDITIONS[iid]
            allowed.add(f"assets/zones/{room}-cover-640.webp")
            allowed.add(f"assets/zones/layers/{iid}.webp")
            allowed.update(f"assets/items/v2/{iid}-{n}.webp" for n in (400, 600))
            if iid in caps:
                allowed.update(f"assets/zones/{room}-{n}.webp" for n in (640, 1024, 1600))

    problems = []
    new_wall = (any(DECEMBER_ADDITIONS[iid] == "posters-c" for iid in added)
                and not any(z["id"] == "posters-c" for z in old["zones"]))
    if new_wall:
        old = add_poster_room(old)
        for size in (640, 1024, 1600):
            path = f"assets/zones/posters-c-{size}.webp"
            source = ROOT / f"assets/zones/posters-b-{size}.webp"
            if (ROOT / path).read_bytes() != source.read_bytes():
                problems.append(f"{path}: expected the empty wall from posters-b")
            allowed.add(path)
    # Subcollection JSON and WebPs are checked for membership, schema and orphans separately.
    allowed.update({"data/README.md", "subcollections.js", "subcollections.css"})
    for path in paths:
        if re.fullmatch(r"(?:data/subcollections/[\w-]+\.json|assets/subcollections/[\w-]+/[\w-]+\.webp)", path):
            continue
        if path in allowed or (path.startswith(DETAIL_DIR) and path.endswith(".webp")):
            continue
        if path == "data/catalog.json":
            # Normalize the new counts only on the side containing the additions.
            if stable_catalog(old, added) == stable_catalog(ctx.catalog, added):
                continue
        if path == "data/outfit-tags.json" and caps:
            tags = json_file(ROOT / path)
            if (all(tags.get(i, {}).get("layer") == "帽" for i in caps)
                    and {k: v for k, v in tags.items() if k not in caps} == json_from_git(base, path)):
                continue
        if path == "styles.css" and new_wall:
            # Only extend B's two existing shadow selectors to C.
            before = git("show", f"{base}:{path}").decode()
            selector = '[data-zone-id="posters-b"]'
            expected = before.replace(selector, selector + ', [data-zone-id="posters-c"]')
            if (ROOT / path).read_text() == expected:
                continue
        if path in CACHE_FILES and (ROOT / path).is_file():
            before = git("show", f"{base}:{path}").decode()
            if frontend_without_collections(before) == frontend_without_collections((ROOT / path).read_text()):
                continue
        if path.startswith("tools/checks/") or path == "tools/check_all.py":
            continue
        problems.append(path)
    return result(f"detail assets, approved additions and cache tokens vs {base[:7]}", problems)


def asset_version(source):
    versions = ASSET_V.findall(source)
    return versions[0][1] if len(versions) == 1 else None


def cache_version(ctx):
    current = asset_version((ROOT / "app.js").read_text())
    problems = []
    if not current:
        problems.append("app.js: expected one ASSET_V assignment")
    for name in ("index.html", "app.js", "styles.css", "subcollections.js", "subcollections.css", "favicon.svg"):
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
              or p.startswith("assets/") or (p.startswith("data/") and p.endswith(".json"))
              or ("/" not in p and urlsplit(p).path and
                  any(p.endswith(suffix) for suffix in ASSET_SUFFIXES))]
    before = asset_version(git("show", f"{ctx.base}:app.js").decode())
    if current == before and served:
        problems.extend(f"{path}: changed with ASSET_V still {current}" for path in served)
    return result(f"ASSET_V={current}; {len(served)} served file(s) changed vs base", sorted(set(problems)))
