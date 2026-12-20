# EP36 environment upgrade

The environment code is in place. The Blender build could not start in this workspace. Its bounded invocation returned exit 127 because `blender` was unavailable on PATH. The Windows launcher documented in the repo was also inaccessible. The new scene, guard result, and visual comparisons are pending.

| Set | Environment additions |
| --- | --- |
| Corridor | Teal and coral wall finishes, residence-life signs and framed campus prints, labeled packing boxes and carry-on, and a dim furnished-room backdrop behind the drywall opening. |
| Lobby | Plum and amber wall finishes, move-out directory and Miller Hall plaque, key-return supplies, a trolley and luggage at the perimeter, a settee on the reverse wall, and a distant cloud layer beyond the ceiling opening. |
| Exit hall | Cobalt and sky-blue wall finishes with lime accents, shuttle directory and campus prints, pickup luggage and boxes, and a trolley along the reverse wall. |
| All three | Checker-tile floors, inlaid borders and monogrammed rugs, recessed millwork, ceiling tracks and vents, sconces, window trim and plants, and campus street detail. Each set gets two sconce washes and a cool window rim. The new geometry uses the existing décor registration and guard. Survivors are tagged as non-solid décor. |

## Verification

- **Build attempted.** No new build log or blend was generated. The existing [ep36.blend](../../production/blender/ep36.blend) has SHA-256 prefix `9c370f3c3b3b`. [ep36.py](../../production/blender/ep36.py) had the same SHA-256 prefix `72f37f1fdccd` before and after editing.
- **Environment guard pending.** The [existing guard report](../../production/blender/renders/EP36/env_guard.txt) records zero structural issues for the prior scene. The cast-path and sightline result for this pass requires a fresh build. Shots, clipping, idle, look, dressing, and foot-plant checks were not run. Python execution was also unavailable for a standalone compile.
- **Baseline opened.** I reviewed all 46 source images from [the EP36 review folder](../../production/blender/renders/EP36/review/) in contact sheets, including all 16 requested frames. I opened `f0407.jpg`, `f0577.jpg`, `f0672.jpg`, and `f1310.jpg` individually in [stills](../../production/blender/renders/EP36/stills/) and `f1563.jpg`, `f1658.jpg`, and `f1759.jpg` individually in [review](../../production/blender/renders/EP36/review/). I also opened [checks-pass](../../Videos/EP36/check/ep36-checks-pass-stills.jpg), [weak-shots](../../Videos/EP36/check/ep36-weak-shots-fixed.jpg), [sample v3](../../Videos/EP36/check/ep36-sample-5s-v3-stills.jpg), the [EP12 reference](../../kit/reference/01-MATCH-THIS-EP12-whole-episode.jpg), and [EP35 v5 frames 1031](../../handoff/preview-v5/ep35-v5-f1031.png), [1049](../../handoff/preview-v5/ep35-v5-f1049.png), and [1115](../../handoff/preview-v5/ep35-v5-f1115.png). The baseline shows plain flooring in the wide lobby opener and exit chase, a bare coral wall around the corridor opening, and sparse side-wall detail behind the exit close-up.
- **Matched render pending.** Existing review images are the baseline. After stills are unavailable for frames `1 112 199 296 407 577 672 779 894 1057 1170 1310 1444 1563 1658 1759`.

## Pass 2

The requested `ep36-environment-pass2.md` was absent from `renders-local/codex`. This pass used the [original brief](ep36-environment-brief.md), the fresh [Pass 1 stills](../../production/blender/renders/EP36/stills/), and the EP12 and EP35 v5 references. I reviewed Pass 1 frames `0001 0112 0199 0296 0407 0577 0672 0779 0894 1057 1170 1310 1444 1563 1658 1759` in contact sheets and opened `f0407.jpg` and `f1563.jpg` individually. The wide lobby opener and exit chase still had large stretches of checkerboard, the corridor around the drywall break had broad blank coral surfaces, and the exit reverse angle had a long bare blue wall.

| Set | Pass 2 changes |
| --- | --- |
| Corridor | Glazed teal and coral walls, a residence-wing sign and packing placards, inlaid aisle motifs, and shallow packing storage. The dorm prints, trim, and bookshelf now sit on the hall-facing side of the dark room backdrop behind the drywall break. |
| Lobby | Plum and amber walls, a brass-trimmed mail cabinet, a shallow key-return station, a campus map, and a floor medallion centered in the wide opener's approach. A distant cloud bank adds depth beyond the ceiling opening. |
| Exit hall | Cobalt and sky-blue walls, lime shuttle chevrons, a shuttle map, marked bays, a tag station, and a broad mural along the reverse-angle wall. A shuttle pavilion sits across the street beyond the windows. |
| All three | Terrazzo joints and flecks, pilasters and inlaid rails, mural panels, ceiling light bezels and perimeter trim, richer window casing, and four practical lights per set. Window views gain a curb, crosswalk, street trees, pavilion, and clock tower. Added set dressing uses the existing non-solid décor and guard path. |

Both environment modules received a manual syntax review. A Python compiler was unavailable in this shell. Claude's Pass 1 [blend](../../production/blender/ep36.blend) has SHA-256 prefix `a108704e6fda` and its [guard report](../../production/blender/renders/EP36/env_guard.txt) records `STRUCT ISSUES: 0`. [ep36.py](../../production/blender/ep36.py) retained SHA-256 prefix `72f37f1fdccd` during this pass.

Pass 2 build, guard, shots, clipping, idle, look, dressing, foot-plant, and matched stills await Claude's build. The new dressing's visibility and clearance are unverified until that run.

## Pass 3

I opened both contact sheets and all 16 full-size Pass 2 stills. The lobby checkerboard was pale lilac in `f0001`, `f0112`, `f0894`, `f1057`, `f1170`, and `f1310`. The exit floor was pale blue in `f1563` and `f1658`, and the corridor floor appeared pink in `f1759`. The window views in `f0001`, `f0112`, and `f0894` showed the moving truck across the lower panes. I also opened the EP12 reference sheet and EP35 v5 frames 1031, 1049, and 1115. [Pass 2 stills and contact sheets](pass2/)

| Set | Pass 3 changes |
| --- | --- |
| Corridor | Warm staggered oak planks with lengthwise grain, walnut borders, a teal runner with wayfinding arrows, and a donation poster and leaflet shelf on the return side. |
| Lobby | Deep plum and warm cream terrazzo, a plum-and-wine runner, and deeper colors on the existing Miller Hall rug and MH medallion. Added a key return poster beside the blue door, a cart return board between the back-wall doors, and a leaflet shelf on the left wall. |
| Exit hall | Navy and mustard terrazzo and a red shuttle runner with spaced arrows. Added compact pickup and shuttle posters and a leaflet shelf along the wall seen to the right in the reverse angle. The mural, shuttle map, and corkboard stay in place. |
| All three | Lower floor roughness and less prominent terrazzo flecks. New flat floor marks sit at or below 1 cm. Short pennant and emissive bulb strings and paper lanterns run along the side walls, outside the central ceiling openings. The window view gets a more saturated blue sky, pitched pavilion roofs, a second line of rooftops and trees, and a darker finish on the existing truck. The wall additions use small, muted panels near face height. |

Both environment modules passed an in-memory compile with standalone Python 3.11. A layout check with simulated geometry confirmed non-solid decor registration, the 1 cm limit for the new floor finishes and runners, and side-perimeter placement above 2.4 m for the new hanging pieces in all three sets. [env_ep36.py](../../production/blender/kc/env_ep36.py) · [env_ep36_plus.py](../../production/blender/kc/env_ep36_plus.py)

Blender was not run. The existing `ep36.blend` and `ep36.py` retained SHA-256 prefixes `544826ea052f` and `72f37f1fdccd`. The Pass 2 guard records `STRUCT ISSUES: 0`. The Pass 3 build and guard, shots, clipping, idle, look, dressing, foot-plant, and matched stills are pending. The new floor contrast, face and caption readability, and sightlines through the ceiling openings still need visual verification. [Pass 2 guard report](pass2/env_guard.txt)

