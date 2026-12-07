#!/usr/bin/env python3
"""Update the Records room from data/records.csv and optional owner photos."""
import csv
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data/records.csv"
CATALOG_PATH = ROOT / "data/catalog.json"
ASSETS = ROOT / "assets/records"
FIELDS = ("id", "title", "artist", "year", "label", "format", "story")
PHOTO_TYPES = ("cover", "disc", "back")
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def read_rows():
    with CSV_PATH.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError(f"CSV header must be {','.join(FIELDS)}")
        rows = []
        seen = set()
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"CSV line {reader.line_num}: wrong number of fields")
            row = {key: value.strip() for key, value in row.items()}
            record_id = row["id"]
            if not re.fullmatch(r"records-(?!000)\d{3}", record_id, flags=re.ASCII):
                raise ValueError(f"CSV line {reader.line_num}: invalid ID {record_id!r}")
            if record_id in seen:
                raise ValueError(f"CSV line {reader.line_num}: duplicate ID {record_id}")
            seen.add(record_id)
            rows.append(row)
    if not rows:
        raise ValueError("Provide at least one record")
    return rows


def sources():
    directory = ASSETS / "src"
    photos = {}
    if directory.is_dir():
        for path in directory.iterdir():
            if not path.is_file() or path.suffix.lower() not in EXTENSIONS:
                continue
            if path.stem in photos:
                raise ValueError(f"Multiple source photos named {path.stem}")
            photos[path.stem] = path
    return photos


def derivatives(path, staged, *, square):
    if not path:
        return []
    from PIL import Image, ImageOps

    variants = []
    with Image.open(path) as original:
        image = ImageOps.exif_transpose(original).convert("RGB")
        for width in (400, 800):
            if square:
                sized = ImageOps.fit(image, (width, width), Image.Resampling.LANCZOS)
            else:
                height = max(1, round(image.height * width / image.width))
                sized = image.resize((width, height), Image.Resampling.LANCZOS)
            name = f"{path.stem}-{width}.webp"
            clean = Image.new("RGB", sized.size)
            clean.paste(sized)
            clean.save(staged / name, "WEBP", quality=85)
            variants.append({"src": f"assets/records/{name}", "width": width, "height": sized.height})
    return variants


def import_records():
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    rows = read_rows()
    photos = sources()
    with TemporaryDirectory(prefix=".records-import-", dir=ROOT) as temporary:
        staged = Path(temporary)
        items = []
        for row in rows:
            record_id = row["id"]
            number = record_id.removeprefix("records-")
            name = row["title"] or f"唱片 {int(number):02d} · 照片待补充"
            images = {
                kind: derivatives(photos.get(f"{record_id}-{kind}"), staged, square=kind == "cover")
                for kind in PHOTO_TYPES
            }
            cover = images["cover"][-1]["src"] if images["cover"] else None
            items.append({
                **row, "number": number, "name": name, "display_name": name,
                "category": "records", "zone": "records-a",
                "story": row["story"] or "故事待补充",
                "image": cover, "cover_image": cover, "hotspot": None,
                "card_images": images["cover"], "disc_images": images["disc"],
                "back_images": images["back"],
            })

        categories = [entry for entry in catalog["categories"] if entry["id"] != "records"]
        catalog["categories"] = categories + [{
            "id": "records", "label": "唱片", "label_en": "Records",
            "order": max((entry["order"] for entry in categories), default=-1) + 1,
            "cover_zone": "records-a", "count": len(items),
        }]
        zones = [entry for entry in catalog["zones"] if entry["id"] != "records-a"]
        catalog["zones"] = zones + [{
            "id": "records-a", "category": "records", "letter": "a",
            "layout": "record-wall", "images": [], "cover": None,
            "natural_size": None, "aspect": None, "has_layout": False,
            "items": [item["id"] for item in items],
        }]
        catalog["items"] = [item for item in catalog["items"] if item["category"] != "records"] + items
        output = staged / "catalog.json"
        output.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
        for image in staged.glob("*.webp"):
            image.replace(ASSETS / image.name)
        output.replace(CATALOG_PATH)
    print(f"Imported {len(items)} records")


if __name__ == "__main__":
    import_records()
