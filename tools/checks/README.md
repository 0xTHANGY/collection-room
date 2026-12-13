# Collection Room checks

Run `python3 tools/check_all.py` for the fast checks or add `--slow` to check the Records shelf and item modals in Chromium. The suite needs Python 3.10+, Pillow and, for the browser checks, Playwright with Chromium. The existing shoe-support verifier also needs its existing NumPy and OpenCV dependencies. Checks start and stop their own loopback server when needed. It shares the runtime-only preview handler and verifies HTTP 404 for GET and HEAD requests to `data/source/owner-items-20261207b.json`. Use `--port PORT` to choose its port, `--list` for check names, and `--only NAME` to run a single check.

## Catalog and snapshots

Records in `records-a` use `records-NNN` IDs matching their nonzero item numbers. They require the common names and placement fields and the Records metadata fields `title`, `artist`, `year`, `label` and `format`, which may be empty strings. `brand` and `type` are optional for Records. Each record requires a story, nullable `image` and `cover_image` fields, a null `hotspot`, and `card_images`, `disc_images` and `back_images` arrays, which may be empty. Populated image arrays use the Records importer's 400px and 800px WebPs, and the cover pair is square. The modal check verifies the existing photo placeholder for records without a cover.

The five additions to `toys-a` require a brand, type and story. Within that batch, `toys-032` may use `故事待补充` for its story and `toys-033` may use `待补充` or `Unknown` for its brand. The story check counts the exact `故事待补充` sentinel explicitly and compares every field, including placeholders, against the snapshot. Blank stories still fail.

Use `python3 tools/check_all.py --update-baseline` **only with owner approval**. It replaces the ID and story snapshots using the working catalog and original hub data. The snapshots began at `cc239d2` and now include the 24 Records entries and `toys-029` through `toys-044`. Review and commit the snapshot diff alongside the approved change.

The eleven shelf toys (`toys-034` through `toys-044`) require a visible resting
cutout with alpha, both item-specific detail photos and a hotspot. The overlap
check compares their full hotspot rectangles against all neighboring hotspots,
including those with polygon clips.

## Diff checks

Diff checks default to the merge base of HEAD and `a963496`. This is the shared base for the toy photo review and Records shelf fix, with the five new toy entries already present. `1eb8ecb` is the live deployment reference. Use `--base REF` to compare with that commit or another starting point. The checks include staged, unstaged and untracked changes.

When a detail asset changes, `detail-diff` permits detail WebPs, edits to item `detail_images`, and cache-token edits in `app.js` and `index.html`. It also accepts the five reviewed `toys-a` entries when comparing with a base that predates them, including their zone membership and category count. Their card image fields can point to the matching `400` and `600` WebPs in `assets/items/v2/`. The mixed diff allows `.surgeignore`, the preview README, check tooling, the exact Records stylesheet from `349c4ce`, and the unchanged owner source JSON from `a963496` if it was absent at the comparison base. The eleven shelf toys may also add matching card and layer WebPs, refresh the Toys A cover, and apply the Toys warm-white glow. The Toys A modal may display the room total. Existing item metadata and unrelated frontend edits remain checked against the comparison base.

Both favicon URLs use the shared `cache_version` stamp along with the stylesheet and script.

## December 13 photo imports

The five photo batches add display items in Toys B–G, Posters B–C and Accessories C.
The catalog check requires assigned zone membership, a resting layer with
alpha, both detail sizes and a hotspot for each reviewed ID. The overlap check
uses full rectangles for these additions, including clipped neighbors. The diff
allows the new room plates and covers, each item's matched image assets, and
the corresponding membership, cover pointers and count changes. Unverified
brands use the existing modal placeholder. Stories awaiting owner input use
the existing story sentinel and remain covered by the baseline.

The Main Room review at `e798378` adds the four room WebPs and the featured lobby card. For older diff bases, the checker verifies the reviewed catalog relocation and frontend edits before comparing the rest of the diff with the existing rules. The two relocated IDs and their source stories retain their existing baseline entries. The browser check expects the English placeholder in their detail cards.

The Objects and Rugs migration at `e9f66f4` is the detail-diff review checkpoint for
descendant checkouts. The detail scope rules apply to changes after the checkpoint
when the selected diff base predates it. The cache check still uses the selected
diff base. Catalog schema checks pin the approved gallery assignments, and the ID
and story snapshots still cover all original items.
