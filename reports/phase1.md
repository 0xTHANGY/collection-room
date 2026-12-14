# Phase 1

- Baseline at `70e3a24` passed all 22 checks in `python3 tools/check_all.py --slow`, including all 831 item modal routes and the responsive Records shelf checks. This environment exposes Python as `python3`.
- Captured the home page and all 67 catalog zones at 1440 × 900 using Playwright and a local Python HTTP server. Routes follow `#/<category>/<letter>`. The 68 JPEGs in `screens/before/` use quality 85.
- The cutout audit records the original assets. Contact sheets show room and detail images over dark checker and magenta.
- The sample keeps the center and bottom of the toys-092 shelf placement fixed to five decimal places. The room WebP is 443 × 640 with two pixels of transparent trim padding. The detail variants retain their 800 × 800 and 400 × 400 canvases with transparent margins.
- Playwright verified that the updated room layer renders at its native aspect ratio and that clicking the toys-092 hotspot loads the 800 px detail WebP.
- The detail validator now requires RGBA for toys-092, following the existing transparent-detail convention for toys-071. The scope check recognizes the exact toys-092 rectangle, room WebP, and Phase 1 artifacts.
- Final run of `python3 tools/check_all.py --slow` passed all 22 checks, including 831 item modals across 67 zones.
