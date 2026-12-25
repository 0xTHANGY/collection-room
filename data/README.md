# Subcollections

The parent in `catalog.json` owns the room placement, hotspot, cards and main detail photo.
Its optional `subcollection` path is `data/subcollections/<parent-id>.json`. The detail
dialog fetches this file on demand. Individual slots do not increase the room, Atlas or
main catalog counts.

## Adding the basket

`toys-118` already points to a JSON file containing `null`. While it is pending, its
detail has no collection button. Replace that file with a completed inventory and add
the referenced WebPs under `assets/subcollections/toys-118/`. No frontend edits or
new room items are needed. Use the usual site cache token refresh for releases.
Run `python3 tools/check_all.py --only subcollections` to verify it.

## Document

- `id` matches the parent's stable catalog ID.
- `views` maps short IDs to photos of the collection. Each object has a same-site WebP
  `src`, pixel `width` and `height`, and a `label` object with at least `en` and `zh-Hans`.
  Optional `zh-Hant`, `ja` and `ko` labels fall back to English. Set `detail` to `true`
  to also offer the unmarked photo from the parent detail dialog.
- `slots` lists every visible position in locator numbering order. Each object has a
  unique stable `slot_id`, a `view` ID, coordinates `x` and `y` (percentages of that
  exported photo measured from its top left), and the original `confidence`.
  `unmatched` and `uncertain` share the unresolved filter. `verified`, `likely` and
  `occluded` have separate filters. The number on the map is the one-based list index.
- Optional `door`, `row` and `zone` strings generate filters. Use `upper-door` or
  `lower-door`, `top` or `row1` etc., and a zone such as `left` or `middle-right`.
  Additional placement fields are `position` (positive integer) and `depth` (front or back).
  `notes` carries the catalog observation separately from product metadata.
- Verified and likely matches require `name_en` or `name_zh`, the exact listing
  `source_url`, and a local `image` WebP from the downloaded product photo, up to
  800 px on its longer edge. Reuse a path for identical downloads. Include both
  names when sourced. Optional fields are `brand` (including maker), `series_or_set`,
  `series_or_category`, `category`, `item_code` (string) and `year` (four digits).
  Omit unknown fields. Unresolved and occluded slots have no product fields.

## Locator provenance

The display case uses centers of the catalog's individual evidence crops. The pin
coordinates refer to the 2850 × 3600 rectified inner board. The refrigerator uses the
first photo named by each source record, mapped through the crop and perspective
transform for that view. U124 covers the upper door and the top of the lower door,
U051 the main lower panel, and U140 and U015 three additional close-up positions.
The cap-shaped badge at the far left of the upper door has no slot or marker.
Pin-box entries remain independent. Repeated figures and individual set pieces
retain their own slots even where they share one product photo.
