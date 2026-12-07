# Collection Room

A static website for browsing a personal collection. Run `python3 -m http.server 8000 --bind 127.0.0.1` and open http://127.0.0.1:8000/.

- Use the owner's originals for item photos and keep those files intact. Preserve readable labels, materials and identifying details. Ask for a better photo when the supplied one cannot support a faithful edit.
- Use only names and brands supported by the source. Leave uncertain brands unknown and leave the owner's stories as supplied.
- Review placement and cutouts in the room. Retain characteristic supports such as hangers and pegs, and use the painting fallback when a clean cutout would require guessing at hidden details.

Run `python3 tools/check_all.py` before committing. Add `--slow` to open every item modal in Chromium.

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
