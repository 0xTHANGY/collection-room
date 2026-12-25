# Collection Room checks

Run `python3 tools/check_all.py` for the fast checks or add `--slow` to check Atlas, the Records shelf and item modals in Chromium. The suite needs Python 3.10+, Pillow and, for the browser checks, Playwright with Chromium. The existing shoe-support verifier also needs its existing NumPy and OpenCV dependencies. Checks start and stop their own loopback server when needed. It shares the runtime-only preview handler and verifies HTTP 404 for GET and HEAD requests to `data/source/owner-items-20261207b.json`. Use `--port PORT` to choose its port, `--list` for check names, and `--only NAME` to run a single check.

## Catalog and snapshots

Records in `records-a` use `records-NNN` IDs matching their nonzero item numbers. They require the common names and placement fields and the Records metadata fields `title`, `artist`, `year`, `label` and `format`, which may be empty strings. `brand` and `type` are optional for Records. Each record requires a story, nullable `image` and `cover_image` fields, a null `hotspot`, and `card_images`, `disc_images` and `back_images` arrays, which may be empty. Populated image arrays use the Records importer's 400px and 800px WebPs, and the cover pair is square. The modal check verifies the existing photo placeholder for records without a cover.

The five additions to `toys-a` require a brand, type and story. Within that batch, `toys-032` may use `故事待补充` for its story and `toys-033` may use `待补充` or `Unknown` for its brand. The story check counts the exact `故事待补充` sentinel explicitly and compares every field, including placeholders, against the snapshot. Blank stories still fail.

Use `python3 tools/check_all.py --update-baseline` **only with owner approval**. It replaces the ID and story snapshots using the working catalog. The snapshots began at `cc239d2` and now include the 24 Records entries and `toys-029` through `toys-044`. Review and commit the snapshot diff alongside the approved change.

The eleven shelf toys (`toys-034` through `toys-044`) require a visible resting
cutout with alpha, both item-specific detail photos and a hotspot. The overlap
check compares their full hotspot rectangles against all neighboring hotspots,
including those with polygon clips.

## Diff checks

Diff checks default to the merge base of HEAD and `live-port`. Use `--base REF` to compare directly with a specified commit. Both modes include staged, unstaged and untracked changes.

When a detail asset changes, `detail-diff` permits detail WebPs, item `detail_images`, cache-token edits in `app.js` and `index.html`, and check tooling under `tools/checks/` or `tools/check_all.py`. The cache check expects a common version for the favicons, stylesheet, scripts and ASSET_V.

The December 22 import builds on Atlas commit `2009827`. When the diff includes these additions and the selected base predates Atlas, the detail check uses that commit to separate the import from earlier frontend work. It permits the five new entries, their cards and layers, counts, room membership, placement changes in the four rooms, covers, hat rails, two cap tags and regenerated colors. Existing item metadata, clips, other tags and the order of existing entries remain protected.

Batch A adds `poster-028` in B and `poster-029` through `poster-035` in C. The check expects C to use B's empty wall at each resolution and the same layout descriptors. It allows the two zone redirects to B to be removed and B's shadow selectors to include C. The older item redirects remain protected.

Batch B adds four whole displays. The ID and story snapshots include one entry per display. The case and basket share `toys-b` and the pin box and magnet door share `objects-d`. The import allows geometry changes for the shelf neighbors listed in `DISPLAY_NEIGHBORS`. The case (`toys-115`) uses `Unknown` because markings on the figures do not identify the case maker.

## Cutouts

Run `python3 tools/check_all.py --only cutout_quality` to check the five December additions, `poster-028` through `poster-035` and `toys-115` through `toys-118`. It decodes both cards and the layer for each item. It checks for one connected subject at alpha thresholds 1 and 128, compares edge brightness to nearby opaque pixels, and verifies alpha bounds, hook contact, shelf and floor contact, and solid rectangular coverage for posters and the pin box. Check the composites visually as well. A background remnant close in color to the subject can pass the brightness test.

The live catalog includes the Main Room. Its two items participate in the same story, image, hotspot and geometry checks as all other catalog items. The historical hub entries in the story snapshot belong to retired sprites.

## Atlas

Run `python3 tools/build_color_sort.py` to rebuild the palette with Pillow and NumPy. Use `python3 tools/build_color_sort.py --check` for a read-only comparison. The fast `color_sort` check validates ID coverage, metrics and sort keys without decoding images again.

Each entry stores hue in degrees, HSV saturation, HSL lightness as a percentage, neutral classification, a numeric ascending sort key and a padding adjustment in 5% steps. Only pixels with alpha of at least 128 contribute. Records without photos use null entries and keep catalog order.

Run `python3 tools/check_all.py --slow --only atlas` to check the localized gallery, image decoding, ordering, desktop and mobile grids, filters and modal history in Chromium.

## Subcollections and December 25 additions

The `subcollections` check verifies parent links, local images, confidence counts, source link formats, the two lower-door detail views and the excluded badge area on the upper door. The browser check `--slow --only collection_locators` tests all numbered markers at desktop and mobile widths. See [the data schema](../../data/README.md).

The new cutouts are `poster-036` and `poster-037` in Posters C and `toys-119` in Objects B. The diff check allows the subcollection dialog block, two item hooks, new JS and CSS, linked data and assets, plus the shelf positions listed for `toys-119`.
