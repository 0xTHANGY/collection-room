"""Validate local review evidence, catalog changes, and detail assets offline."""
from collections import defaultdict
import csv
from datetime import date
import hashlib
from io import StringIO
import json
import re
import sys

from PIL import Image
from backfill_audit import DATA, FIELDS, ROOT, items, present, research, url

sys.path.insert(0, str(ROOT / "tools"))
from checks.images import TRANSPARENT_DETAILS
from checks.common import json_from_git
from checks.verified import STANDALONE, approved_changes, verify


def csv_copy(entries):
    buf = StringIO()
    columns = ["id", "status", *FIELDS, "sources", "evidence", "notes", "detail_image"]
    writer = csv.DictWriter(buf, columns, lineterminator="\n")
    writer.writeheader()
    for iid in sorted(entries):
        writer.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list))
                         else v for k, v in entries[iid].items()})
    return buf.getvalue()


def variants(iid):
    return [dict(src=f"assets/items/detail/{iid}-{n}.webp", width=n, height=n)
            for n in (800, 400)]


def check():
    entries, rows, base = research(), items(), items(True)
    changes = approved_changes()
    catalog = json.loads((ROOT / "data/catalog.json").read_text(encoding="utf-8"))
    problems = list(verify(catalog, entries).problems)
    photos = set()
    hashes = defaultdict(set)
    seen = set()
    standalone = json_from_git(STANDALONE, "data/catalog.json")
    reviewed = {r["id"]: r for r in standalone["items"]}
    if rows.keys() != reviewed.keys():
        problems.append("Catalog IDs changed")
    for iid, row in base.items():
        if (row["category"] != "records" and not row.get("detail_images")
                and iid not in entries):
            problems.append(f"{iid}: missing review for original photo gap")
    for iid, entry in entries.items():
        def error(message):
            problems.append(f"{iid}: {message}")

        if iid not in base or entry.get("id") != iid:
            error("unknown or inconsistent ID")
        status = entry.get("status")
        if status not in ("verified", "probable", "unresolved"):
            error("invalid status")
        if not entry.get("notes", "").strip():
            error("missing visual review notes")
        urls = set()
        for source in entry["sources"]:
            if not url(source["url"]) or not source["title"].strip():
                error("invalid citation")
            if "review_image_url" in source and not url(source["review_image_url"]):
                error("invalid visual reference")
            if any(not url(ref) for ref in source.get("additional_image_urls", [])):
                error("invalid alternate product view")
            date.fromisoformat(source["accessed"])
            urls.add(source["url"])
        evidence = entry["evidence"]
        if not isinstance(evidence, dict):
            error("invalid evidence")
            continue
        fields = {k for k in FIELDS if entry[k]}
        if fields != evidence.keys() or bool(fields) != (status == "verified"):
            error("only verified entries can contain fields, each with explicit evidence")
        for field, refs in evidence.items():
            if (not isinstance(refs, list) or not refs or not set(refs) <= urls
                    or not present(entry[field])):
                error(f"missing or invalid evidence for {field}")
        photo = entry["detail_image"]
        if (status == "verified" and photo is None and not any(
                s.get("review_image_url") for s in entry["sources"])):
            error("verified metadata requires a visual reference")
        if photo is not None:
            photos.add(iid)
            if (status != "verified" or photo["source_page"] not in urls
                    or not url(photo["source_url"]) or not re.fullmatch("[a-f0-9]{64}", photo["sha256"])
                    or photo["local_files"] != [v["src"] for v in variants(iid)]):
                error("invalid original or local file references")
            hashes["original", photo["sha256"]].add(iid)
            hashes["source URL", photo["source_url"]].add(iid)

    for iid, row in rows.items():
        old = reviewed[iid]
        expected = {**old, **changes.get(iid, {})}
        if iid in photos:
            if old.get("detail_images") or old["category"] == "records":
                problems.append(f"{iid}: outside photo backlog")
            expected["detail_images"] = variants(iid)
        if row != expected:
            problems.append(f"{iid}: unexpected catalog changes or missing provenance")
        details = row.get("detail_images", [])
        if not details:
            continue
        # Some standalone copies share the exact approved photo pair.
        pair = old["detail_images"] if iid not in base else variants(iid)
        if details != pair:
            problems.append(f"{iid}: invalid paths or dimensions")
            continue
        for v in details:
            path = ROOT / v["src"]
            seen.add(path)
            if not path.is_file():
                problems.append(f"{path}: missing detail")
                continue
            with Image.open(path) as im:
                im.load()
                mode = "RGBA" if iid in TRANSPARENT_DETAILS else "RGB"
                if (im.format != "WEBP" or im.size != (v["width"], v["height"])
                        or im.mode != mode or im.n_frames != 1):
                    problems.append(f"{path}: invalid static WebP")
                hashes["pixels", hashlib.sha256(im.tobytes()).hexdigest()].add(iid)
            if iid in photos:
                recorded = entries[iid]["detail_image"]["local_sha256"]
                if recorded[v["src"]] != hashlib.sha256(path.read_bytes()).hexdigest():
                    problems.append(f"{iid}: file hash differs from review")
    for (kind, digest), ids in hashes.items():
        if len(ids) > 1 and ids & photos:
            problems.append(f"duplicate {kind} {digest} for {sorted(ids)}")
    for path in (ROOT / "assets/items/detail").rglob("*"):
        if path.is_file() and path not in seen:
            problems.append(f"{path}: orphan detail")
    if csv_copy(entries) != (DATA / "research.csv").read_text(encoding="utf-8"):
        problems.append("research.csv does not match research.json")
    if problems:
        sys.exit("\n".join(problems))
    print(f"PASS {len(entries)} reviews, {len(photos)} new pairs, {len(seen)} detail files")


if __name__ == "__main__":
    check()
