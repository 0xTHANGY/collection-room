"""Diff boundaries, static asset references and cache tokens."""
from html.parser import HTMLParser
import json
import re
from urllib.parse import urlsplit

from .common import (
    ASSET_SUFFIXES, CACHE_FILES, DETAIL_DIR, ROOT, git, json_from_git,
    looks_like_asset, result, site_path, walk_strings,
)

ASSET_V = re.compile(r"(\b(?:const|let|var)\s+ASSET_V\s*=\s*['\"])([^'\"]+)(['\"])")
URL_VERSION = re.compile(r"([?&]v=)([a-zA-Z0-9._~%+-]+)")
CSS_REF = re.compile(
    r"""url\(\s*(['"]?)([^)'"]+?)\1\s*\)|@import\s+(['"])([^'"]+)\3""", re.I)
JS_STRING = re.compile(r"""(['"`])((?:\\.|(?!\1)[^\\\n])*)\1""")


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


def only_cache_tokens(text):
    text = ASSET_V.sub(r"\1<VERSION>\3", text)
    return URL_VERSION.sub(r"\1<VERSION>", text)


def without_details(catalog):
    catalog["items"] = [{k: v for k, v in item.items() if k != "detail_images"}
                        for item in catalog["items"]]
    return catalog


def detail_diff(ctx):
    changed = ctx.changes
    if not any(path.startswith(DETAIL_DIR) for path in changed):
        return result("no detail asset changed", [])
    problems = []
    for path in changed:
        if path.startswith(DETAIL_DIR):
            continue
        if path == "data/catalog.json":
            before = json_from_git(ctx.base, path)
            after = json.loads((ROOT / path).read_text()) if (ROOT / path).is_file() else None
            if after is None or without_details(before) != without_details(after):
                problems.append(f"{path}: fields outside item detail_images changed")
        elif path in CACHE_FILES:
            before = git("show", f"{ctx.base}:{path}").decode()
            if not (ROOT / path).is_file() or only_cache_tokens(before) != only_cache_tokens((ROOT / path).read_text()):
                problems.append(f"{path}: edits outside cache tokens")
        else:
            problems.append(path)
    return result("detail-only diff whitelist", problems)


def asset_version(source):
    versions = ASSET_V.findall(source)
    return versions[0][1] if len(versions) == 1 else None


def cache_version(ctx):
    current = asset_version((ROOT / "app.js").read_text())
    problems = []
    if not current:
        problems.append("app.js: expected one ASSET_V assignment")
    for name in ("index.html", "app.js", "styles.css", "favicon.svg"):
        for _, version in URL_VERSION.findall((ROOT / name).read_text()):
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
