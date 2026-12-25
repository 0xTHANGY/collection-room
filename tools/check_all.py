#!/usr/bin/env python3
"""Run the Collection Room checks from a checkout, without changing site files."""
import argparse
from contextlib import nullcontext
import subprocess
import sys

from checks import browser, catalog, cutouts, images, scope, shoes, standalone
from checks.common import BASE, Context, Result, git, local_server, result
from checks.verified import verified_metadata

CHECKS = {
    "detail_images": (images.detail_images, "http"),
    "detail-diff": (scope.detail_diff, ""),
    "verified_metadata": (verified_metadata, ""),
    "id_stability": (catalog.id_stability, ""),
    "missing_files": (scope.missing_files, ""),
    "cache_version": (scope.cache_version, ""),
    "shoe_supports": (shoes.shoe_supports, ""),
    "no_ai_metadata": (images.no_ai_metadata, ""),
    "card_metadata": (images.card_metadata, ""),
    "layer_metadata": (images.layer_metadata, ""),
    "stories": (catalog.stories, ""),
    "catalog_schema": (catalog.catalog_schema, ""),
    "standalone": (standalone.standalone, ""),
    "zone_references": (catalog.zone_references, ""),
    "placement_geometry": (catalog.placement_geometry, ""),
    "hotspot_overlap": (catalog.hotspot_overlap, ""),
    "card_images": (images.card_images, ""),
    "layer_images": (images.layer_images, ""),
    "cutout_quality": (cutouts.cutout_quality, ""),
    "zone_images": (images.zone_images, ""),
    "orphan_details": (images.orphan_details, ""),
    "csp": (scope.csp, ""),
    "private_source": (scope.private_source, "http"),
    "color_sort": (catalog.color_sort, ""),
    "atlas": (browser.atlas, "slow"),
    "record_spines": (browser.record_spines, "slow"),
    "standalone_zones": (browser.standalone_zones, "slow"),
    "modals": (browser.modals, "slow"),
}
MAX_OFFENDERS = 8


def one_line(value):
    return " ".join(str(value).split())


def print_result(name, outcome):
    line = f"{outcome.status} {name} — {one_line(outcome.reason)}"
    if outcome.problems:
        examples = " | ".join(one_line(p)[:220] for p in outcome.problems[:MAX_OFFENDERS])
        line += f"; {len(outcome.problems)} finding(s): {examples}"
        if len(outcome.problems) > MAX_OFFENDERS:
            line += f" | +{len(outcome.problems) - MAX_OFFENDERS} more"
    print(line, flush=True)


def run(selected, base, origin, slow):
    failures = 0
    ctx = Context(base, origin)
    for name in selected:
        check, mode = CHECKS[name]
        if mode == "slow" and not slow:
            outcome = Result("opt in with --slow", skipped=True)
        else:
            try:
                outcome = check(ctx)
            except Exception as exc:
                outcome = result("could not complete check", [f"{type(exc).__name__}: {exc}"])
        print_result(name, outcome)
        failures += outcome.status == "FAIL"
    return int(failures > 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", metavar="REF", help=f"diff reference (default: merge-base with {BASE})")
    parser.add_argument("--slow", action="store_true", help="also check the Atlas, Records shelf, standalone zones and item modals in Chromium")
    parser.add_argument("--port", type=int, default=0, help="start the local test server on this port (default: free port)")
    parser.add_argument("--only", choices=CHECKS, metavar="NAME", help="run just one named check")
    parser.add_argument("--list", action="store_true", help="list check names")
    parser.add_argument("--update-baseline", action="store_true",
                        help="OWNER APPROVAL REQUIRED: snapshot IDs and stories from the working catalog")
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error("--port must be between 0 and 65535")
    if args.list:
        for name in CHECKS:
            print(name)
        return 0
    if args.update_baseline:
        ctx = Context(None)
        catalog.write_baselines(ctx.catalog)
        print("Updated tools/checks/baseline/item_ids.json and stories.json.")
        return 0
    try:
        if args.base:
            base = git("rev-parse", "--verify", "--end-of-options", args.base + "^{commit}").decode().strip()
        else:
            base = git("merge-base", "HEAD", BASE).decode().strip()
    except subprocess.CalledProcessError:
        parser.error("could not resolve the diff base")
    selected = [args.only] if args.only else list(CHECKS)
    needs_server = any(CHECKS[name][1] == "http" or
                       (CHECKS[name][1] == "slow" and args.slow) for name in selected)
    server = local_server(args.port) if needs_server else nullcontext()
    try:
        with server as origin:
            return run(selected, base, origin, args.slow)
    except OSError as exc:
        print(f"Could not start the local check server ({exc})", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
