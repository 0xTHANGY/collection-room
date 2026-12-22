"""Diff boundaries, static asset references and cache tokens."""
from html.parser import HTMLParser
import re
from urllib.parse import urlsplit
from urllib.request import HTTPError, Request, urlopen

from .common import (
    ASSET_SUFFIXES, CACHE_FILES, DETAIL_DIR, ROOT, git, json_from_git, json_file,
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


def detail_diff(ctx):
    # Historical batch exceptions are already part of live-port. No unrelated
    # changes are allowed alongside a detail import on this branch.
    if not any(path.startswith(DETAIL_DIR) for path in ctx.changes):
        return result(f"no detail asset changed vs {ctx.base[:7]}", [])

    def without_details(data):
        return {**data, "items": [{k: v for k, v in item.items() if k != "detail_images"}
                                  for item in data["items"]]}

    problems = []
    for path in ctx.changes:
        if path.startswith(DETAIL_DIR) and path.endswith(".webp"):
            continue
        if path == "data/catalog.json":
            if without_details(json_from_git(ctx.base, path)) == without_details(ctx.catalog):
                continue
        if path in CACHE_FILES and (ROOT / path).is_file():
            before = git("show", f"{ctx.base}:{path}").decode()
            if only_cache_tokens(before) == only_cache_tokens((ROOT / path).read_text()):
                continue
        if path.startswith("tools/checks/") or path == "tools/check_all.py":
            continue
        problems.append(path)
    return result("detail WebPs, detail_images and cache tokens only", problems)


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
              or p.startswith("assets/") or (p.startswith("data/") and p.endswith(".json"))
              or ("/" not in p and urlsplit(p).path and
                  any(p.endswith(suffix) for suffix in ASSET_SUFFIXES))]
    before = asset_version(git("show", f"{ctx.base}:app.js").decode())
    if current == before and served:
        problems.extend(f"{path}: changed with ASSET_V still {current}" for path in served)
    return result(f"ASSET_V={current}; {len(served)} served file(s) changed vs base", sorted(set(problems)))
