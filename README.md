# Collection Room

A static website for browsing a personal collection. Run `python3 -m tools.checks.preview` from the repository root and open http://127.0.0.1:8000/. The preview serves runtime files and keeps the source data in `data/source/` out of reach.

- Use the owner's originals for item photos and keep those files intact. Preserve readable labels, materials and identifying details. Ask for a better photo when the supplied one cannot support a faithful edit.
- Use only names and brands supported by the source. Leave uncertain brands unknown and leave the owner's stories as supplied.
- Review placement and cutouts in the room. Retain characteristic supports such as hangers and pegs, and use the painting fallback when a clean cutout would require guessing at hidden details.

Run `python3 tools/check_all.py` before committing. Add `--slow` to open every item modal in Chromium.

The image for `toys-071` is an AI-regenerated image of the owner’s bowl.

## Magazine refresh

Open `#/featured` for the owner-photo album and `#/overview` for room previews.
Featured cards open at `#/item/<id>`. Browser Back returns to the album and
Forward reopens the card. The room overview uses the existing category covers
or room backgrounds, with a text link for any room without imagery.

Run `python3 tools/build_featured.py` to regenerate `data/featured.json`.
The builder uses the committed `data/source/featured-provenance.csv`, an extract
of the owner batch and the explicit exclusion from the detail audit. Eligibility
requires audit status `REAL`, a source starting with `owner photo 2026-12-07`,
and existing 400px and 800px detail WebPs. The builder explicitly excludes
`cr-010`. Catalog order reversed is the newest-first proxy within the batch.
The album shows the first 24 eligible items and uses only their detail photos.

## Records room

Open `#/records` or `#/records/a`. Add, remove or reorder rows in
`data/records.csv` to set the slots and their order. Keep each record's
`records-001` style ID stable for shared item links. Fill in title, artist,
year, label, format and story as available. An empty title uses the numbered
placeholder, and an empty story displays 故事待补充.

Drop photos into `assets/records/src/` using the
[naming guide](assets/records/README.md), then run
`python3 tools/records_import.py` from the repository root. Pillow is needed
when importing photos. Run the importer again after rebuilding the main
catalog with `tools/build_v2.py`. Bump the site cache stamp in `app.js` and
`index.html` when publishing updates.
