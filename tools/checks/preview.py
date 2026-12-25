"""Serve Collection Room runtime files on loopback for local preview."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
RUNTIME_FILES = {
    "subcollections.js", "subcollections.css",
    "index.html", "app.js", "styles.css", "favicon.ico", "favicon.svg",
    "data/catalog.json", "data/featured.json", "lang-init.js", "data/outfit-tags.json", "data/color-sort.json",
}


class PreviewHandler(SimpleHTTPRequestHandler):
    def send_head(self):
        path = Path(self.translate_path(self.path)).resolve()
        if path == ROOT:
            path = (ROOT / "index.html").resolve()
        if path.is_relative_to(ROOT):
            relative = path.relative_to(ROOT).as_posix()
            public_asset = (relative.startswith("assets/") and path.suffix == ".webp"
                            and not relative.startswith("assets/records/src/"))
            public_catalog = path.parent == ROOT / "data/subcollections" and path.suffix == ".json"
            if path.is_file() and (relative in RUNTIME_FILES or public_asset or public_catalog):
                return super().send_head()
        self.send_error(404)
        return None


if __name__ == "__main__":
    from functools import partial

    handler = partial(PreviewHandler, directory=ROOT)
    with ThreadingHTTPServer(("127.0.0.1", 8000), handler) as server:
        print("Collection Room preview at http://127.0.0.1:8000/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
