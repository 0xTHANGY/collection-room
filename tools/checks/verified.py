"""Pin the owner-approved metadata delta and check provenance against the pre-write catalog."""
import hashlib
import json

from .backfill_audit import DATA, FIELDS, pending, present, research, url
from .common import ROOT, json_from_git, result

STANDALONE = "c9709a51a01d117b0feafd5eb77cf01446938b65"
PRE_WRITE = "764af902e336dd35712cb4d66b7ca7926dab7e81"
BASELINE = ROOT / "tools/checks/baseline/verified_metadata.json"
DIGEST = "e4c3038e81d193f13c377991e710a2838f3962f90d4985a23b37a92eb010dff2"


def approved_changes():
    raw = BASELINE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("verified metadata baseline differs from the reviewed delta")
    return json.loads(raw)


def apply_changes(catalog, changes):
    """Return a copy, updating only the enumerated fields on existing IDs."""
    return {**catalog, "items": [{**row, **changes.get(row["id"], {})}
                                 for row in catalog["items"]]}


def photo_changes():
    """Only the pairs added between the common ancestor and metadata review."""
    original = json_from_git("2e21013", "data/catalog.json")
    before = json_from_git(PRE_WRITE, "data/catalog.json")
    existing = {r["id"] for r in original["items"] if "detail_images" in r}
    pairs = {r["id"]: {"detail_images": r["detail_images"]} for r in before["items"]
             if "detail_images" in r and r["id"] not in existing}
    if len(pairs) != 31 or not same_json(apply_changes(original, pairs), before):
        raise ValueError("unexpected pre-review photo delta")
    return pairs


def same_json(left, right):
    # Python equality conflates booleans, integers and floats.
    return json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True)


def verify(catalog, entries):
    before = json_from_git(PRE_WRITE, "data/catalog.json")
    non_records = {r["id"] for r in before["items"] if r["category"] != "records"}
    problems = []
    if entries.keys() != non_records:
        problems.append("research IDs differ from non-record catalog IDs")
    rows = {r["id"]: r for r in catalog["items"]}
    if json.loads((DATA / "pending.json").read_text()) != pending(rows, entries):
        problems.append("stale pending.json")
    changes = approved_changes()
    supported = {}
    for row in before["items"]:
        iid = row["id"]
        entry = entries.get(iid, {})
        if entry.get("status") != "verified":
            continue
        refs = {s["url"] for s in entry["sources"]
                if url(s.get("url")) and s.get("title") and s.get("accessed")}
        for field in FIELDS:
            if not present(entry.get(field)):
                continue
            evidence = entry["evidence"].get(field)
            if not evidence or not set(evidence) <= refs:
                problems.append(f"{iid}.{field}: missing field evidence")
            # Existing values require explicit approval in the digest-pinned delta.
            elif not present(row.get(field)) or field in changes.get(iid, {}):
                supported.setdefault(iid, {})[field] = entry[field]
    problems.extend(f"{iid}: verified fills differ from approved baseline"
                    for iid in sorted(set(changes) | set(supported))
                    if not same_json(supported.get(iid), changes.get(iid)))
    standalone = json_from_git(STANDALONE, "data/catalog.json")
    pairs = photo_changes()
    ids = {row["id"] for row in standalone["items"]}
    if (changes.keys() | pairs.keys()) - ids:
        problems.append("missing approved backfill IDs")
    expected = apply_changes(apply_changes(standalone, pairs), changes)
    if not same_json(catalog, expected):
        problems.append(f"catalog differs from {STANDALONE[:7]} + approved photos and metadata")
        for old, new in zip(expected["items"], catalog["items"]):
            for key in old.keys() | new.keys():
                if key not in old or key not in new or old[key] != new[key]:
                    problems.append(f"{old['id']}.{key}: unexpected change")
    count = sum(map(len, changes.values()))
    return result(f"{count} evidenced fields on {len(changes)} items vs {PRE_WRITE[:7]}", problems)


def verified_metadata(ctx):
    return verify(ctx.catalog, research())
