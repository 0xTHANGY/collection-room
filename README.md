# Collection Room

A static website for browsing a personal collection. Run `python3 -m http.server 8000 --bind 127.0.0.1` and open http://127.0.0.1:8000/.

- Use the owner's originals for item photos and keep those files intact. Preserve readable labels, materials and identifying details. Ask for a better photo when the supplied one cannot support a faithful edit.
- Use only names and brands supported by the source. Leave uncertain brands unknown and leave the owner's stories as supplied.
- Review placement and cutouts in the room. Retain characteristic supports such as hangers and pegs, and use the painting fallback when a clean cutout would require guessing at hidden details.

Run `python3 tools/check_all.py` before committing. Add `--slow` to open every item modal in Chromium.
