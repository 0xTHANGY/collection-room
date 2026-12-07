#!/usr/bin/env python3
"""Build the Featured album from the catalog and its owner-photo provenance."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAP = 24
OWNER_BATCH = "owner photo 2026-12-07"


def main():
    catalog = json.loads((ROOT / "data/catalog.json").read_text())
    with (ROOT / "data/source/featured-provenance.csv").open(newline="") as source:
        owner_ids = {
            row["id"] for row in csv.DictReader(source)
            if row["status"] == "REAL" and row["source"].startswith(OWNER_BATCH)
        }

    selected = []
    for item in reversed(catalog["items"]):
        item_id = item["id"]
        if item_id == "cr-010" or item_id not in owner_ids:
            continue
        images = item.get("detail_images") or []
        widths = {
            image["width"] for image in images
            if image["src"].startswith("assets/items/detail/")
            and image["src"].endswith(".webp")
            and (ROOT / image["src"]).is_file()
        }
        if {400, 800} <= widths:
            selected.append(item_id)
        if len(selected) == CAP:
            break

    (ROOT / "data/featured.json").write_text(json.dumps(selected, indent=2) + "\n")
    print(f"Selected {len(selected)} photos from {len(owner_ids)} audited owner-photo IDs")


if __name__ == "__main__":
    main()
