"""Count catalog research coverage and missing detail pairs, independently of story text."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
DATA = Path(__file__).resolve().parent / "backfill"
START = "2e21013"
FIELDS = ("brand", "officialName", "series", "year", "size")


def url(value):
    try:
        parsed = urlsplit(value)
        return (parsed.scheme in ("http", "https") and bool(parsed.hostname)
                and not any(c.isspace() for c in value))
    except (TypeError, ValueError, AttributeError):
        return False


def items(before=False):
    path = "data/catalog.json"
    raw = (subprocess.check_output(["git", "show", f"{START}:{path}"], cwd=ROOT)
           if before else (ROOT / path).read_bytes())
    rows = json.loads(raw)["items"]
    by_id = {row["id"]: row for row in rows}
    if len(rows) != len(by_id):
        raise ValueError("Duplicate catalog ID")
    return by_id


def unique_keys(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError(f"Duplicate key in research.json: {name!r}")
        result[name] = value
    return result


def research():
    return json.loads((DATA / "research.json").read_text(encoding="utf-8"),
                      object_pairs_hook=unique_keys)


def present(value):
    return str(value or "").strip().casefold() not in ("", "unknown", "待补充", "n/a", "tbd")


def coverage(row, entry):
    # Historical enrichment is observable, its provenance generally isn't.
    historical = any(present(row.get(k)) for k in FIELDS[1:])
    cited = {s["url"] for s in entry.get("sources", []) if url(s.get("url"))}
    verified = (entry.get("status") == "verified" and
                any(present(entry.get(k)) and cited.intersection(entry["evidence"][k])
                    for k in FIELDS))
    sourced = verified or any(url(row.get(k)) for k in ("source", "source_url", "url"))
    return historical or verified, sourced, verified


def summarize(rows, entries):
    researched, sourced, verified = (sum(flags) for flags in zip(*(
        coverage(row, entries.get(iid, {})) for iid, row in rows.items())))
    missing = Counter(row["category"] for row in rows.values() if not row.get("detail_images"))
    return dict(items=len(rows), researched=researched, unresearched=len(rows)-researched,
                sourced=sourced, unsourced=len(rows)-sourced, verified_web=verified,
                with_details=len(rows)-missing.total(), missing_details=missing.total(),
                missing_by_category=dict(sorted(missing.items())))


def pending(rows, entries):
    result = {}
    for iid, row in rows.items():
        if row["category"] == "records":
            continue
        researched, sourced, _ = coverage(row, entries.get(iid, {}))
        tasks = {"research": researched, "source": sourced, "photo": row.get("detail_images")}
        if not all(tasks.values()):
            result[iid] = [task for task, done in tasks.items() if not done]
    return result


def audit(before=False, backlog=False):
    rows = items(before)
    entries = {} if before else research()
    scope = {i: r for i, r in rows.items() if r["category"] != "records"}
    result = {"all": summarize(rows, entries), "non_records": summarize(scope, entries),
              "sidecar": dict(Counter(e["status"] for e in entries.values()))}
    if backlog:
        result["pending"] = pending(scope, entries)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", action="store_true", help=f"read {START} without sidecar")
    parser.add_argument("--backlog", action="store_true", help="also list pending tasks by non-record ID")
    args = parser.parse_args()
    print(json.dumps(audit(args.before, args.backlog), ensure_ascii=False, indent=2))
