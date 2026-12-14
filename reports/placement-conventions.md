# Room placement conventions

Measurements use the 1536 × 1024 room artwork, with the origin at its top left. I compared the catalog layers, transparent cutouts, bare room art, and saved 1440 × 900 screenshots.

| Room | Support or alignment | Horizontal spacing in the existing catalog |
| --- | --- | --- |
| Toys A and B | Shelf contacts at y = 280, 537, 796 px | Toys A uses 96, 90, and 93 px edge gaps by row. Toys B uses 27 and 36 px on the upper and middle shelves, and 27–49 px on the bottom shelf. |
| Posters A | Frames face the viewer and align visually with their individual wall shadows. Lower-row bottoms vary from y = 701 to 731 px. | The lower row has 46–47 px edge gaps. |
| Shoes A | Side profiles rest in individual cubbies at y = 325, 621, 918 px. | The occupied upper rows have 108–115 px between adjacent rectangles. |
| Objects A, B, C | Shelf contact lines at y = 280, 537, 796 px (27.34375%, 52.44141%, 77.73438%). | The wood spans approximately x = 149–1425 px. |
| Objects D | Shelf contact lines at y = 280 and 537 px. The floor meets the wall at approximately y = 889 px (86.81641%). | The upper shelves use the same wood span as A–C. |

Use straight-on views for labels, packaging and other objects with a clear front. A shallow elevated view works for vessels that need to show their opening, and a side or three-quarter view can show an object's depth or construction. Match the lowest substantial alpha edge to the support line. Space neighboring silhouettes by equal edge gaps within each row, keeping clear rectangles for click targets.

Preserve the catalog's relative display scale where dimensions are unavailable. For example, the paired drink jars in D share a 106 px height and the matching Only NY waste basket and pen holder are about 202 px and 58 px high. Recut geometry uses the source aspect ratio and is anchored to the previous display width or height. The existing scale is a visual reference, with no claim of physical calibration.

The middle shelf of Objects B was the Playwright sample. Its original 51–84 px gaps became approximately 65 px with the objects contacting y = 537 px. The sample capture is saved as `screens/sample-objects-b-middle.jpg`. The supplied before captures predate some earlier recuts, and the numeric changes use the immediate pre-phase catalog.

Final visible gaps by row in artwork pixels are A 30 / 46 / 30, B 234 / 67 / 158, C 72 / 114 / 134, and D 99 / 42 / 46. Every row has a positive gap, and the catalog hotspot overlap check passes.
