# The Magnetic Dead

One assembled set, `magnet-118-set`, occupies the lower right of Magnets C. All ten former entries enlarged parts of the same photograph. No independent sharp example was present.

| Zone | Merged IDs | Count before → after |
| --- | --- | --- |
| C | magnet-118, magnet-119, magnet-120, magnet-121, magnet-122, magnet-123, magnet-124 | 16 → 10 |
| D | magnet-125, magnet-126, magnet-127 | 16 → 13 |
| Magnets | | 66 → 57 |
| Catalog | | 1,105 → 1,096 |

The [NeatoShop listing](https://www.neatoshop.com/product/The-Magnetic-Dead-3D-Zombie-Magnets) identifies the ten-piece set. Its [600 × 400 JPEG](https://static.neatoshop.com/images/product/10/3010/The-Magnetic-Dead-3D-Zombie-Magnets_12412-l.jpg?v=12412) matches all ten archived sources, SHA-256 `8b6de1567034db0329b7e56ecebe4c3db2793770357f8c0de82cfd4ee4a93454`.

The listing is retired. No higher-resolution original was available there. The cutout combines the existing masks on the original photo in its original pose. The 400 and 800 px detail canvases preserve the roughly 310 px tall figure at native size with white margins. True HD would require a larger original.

All ten former IDs redirect to the set. Search uses the catalog’s five localized names and descriptions. Both covers and the Atlas palette were rebuilt. All 50 former part assets were unreferenced and removed.

## Verification

- `python3 tools/check_all.py --slow` passed 27/27 with no failures or skips, including 1,096 dialogs. The HTTP worker pool was capped at two for this run.
- Local Chromium Playwright passed at 1440×900 and 390×844. Checked C and D, the zone hotspot and detail photo, one search result, the 57-item Magnets Atlas filter, opening the set from the Atlas, and all ten legacy item URLs. Zero console errors, page errors or broken images.
- Previews are [desktop zone](desktop-zone.png), [desktop detail](desktop-detail.png), [mobile zone](mobile-zone.png) and [mobile detail](mobile-detail.png). They are kept here because the requested uploads folder is outside the allowed worktree.
