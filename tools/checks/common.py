"""Shared repository and check result helpers."""
from contextlib import contextmanager
from dataclasses import dataclass
from functools import cached_property, partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
from threading import Thread
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
BASE = "cc239d2"
DETAIL_DIR = "assets/items/detail/"
CACHE_FILES = ("app.js", "index.html")
ASSET_SUFFIXES = {
    ".avif", ".css", ".gif", ".htm", ".html", ".ico", ".jpeg", ".jpg", ".js",
    ".json", ".mjs", ".mp4", ".ogg", ".png", ".svg", ".ttf", ".wav",
    ".webm", ".webp", ".woff", ".woff2",
}


@dataclass
class Result:
    reason: str
    problems: tuple = ()
    skipped: bool = False

    @property
    def status(self):
        return "SKIP" if self.skipped else "FAIL" if self.problems else "PASS"


def result(reason, problems):
    return Result(reason, tuple(problems))


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def changed_paths(base):
    """Include staged, unstaged and untracked files, and both sides of moves."""
    data = git("diff", "--no-renames", "--name-only", "-z", base, "--")
    data += git("ls-files", "--others", "--exclude-standard", "-z")
    return sorted(set(data.decode(errors="surrogateescape").strip("\0").split("\0")) - {""})


def json_file(path):
    return json.loads(path.read_text(encoding="utf-8"))


def json_from_git(ref, path):
    return json.loads(git("show", f"{ref}:{path}"))


class Context:
    def __init__(self, base, origin=None):
        self.base = base
        self.origin = origin

    @cached_property
    def catalog(self):
        return json_file(ROOT / "data/catalog.json")

    @cached_property
    def hub(self):
        return json_file(ROOT / "data/items.json")

    @cached_property
    def changes(self):
        return changed_paths(self.base)


def site_path(value):
    """Return the decoded relative path of a same-site URL, or None."""
    if not isinstance(value, str) or not value or value.startswith(("/", "\\")):
        return None
    try:
        url = urlsplit(value)
    except ValueError:
        return None
    path = unquote(url.path)
    if (url.scheme or url.netloc or not path or path.startswith("/") or
            any(char in path for char in (":", "\\", "\0")) or ".." in path.split("/")):
        return None
    return PurePosixPath(path).as_posix()


def walk_strings(value, location=""):
    if isinstance(value, dict):
        for key, child in value.items():
            yield from walk_strings(child, f"{location}.{key}" if location else key)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from walk_strings(child, f"{location}[{index}]")
    elif isinstance(value, str):
        yield location, value


def looks_like_asset(value):
    try:
        path = urlsplit(value).path
    except ValueError:
        return False
    if path.startswith(("assets/", "data/")):
        return True
    return (PurePosixPath(path).suffix.lower() in ASSET_SUFFIXES
            and not re.search(r"[\s<>]", path))


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@contextmanager
def local_server(port):
    handler = partial(QuietHandler, directory=ROOT)
    with ThreadingHTTPServer(("127.0.0.1", port), handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/"
        finally:
            server.shutdown()
            thread.join()
