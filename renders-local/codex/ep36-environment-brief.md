# Codex brief: EP36 environment upgrade (Claude = lead, Codex = worker)

Repo: C:\Users\kenda\Desktop\Side Hussle\Youtube\Shorts Rebrand\KC Campus Show\kc-campus-show
Work dir: production\blender. Episode scene script: ep36.py. Environment module: kc\env_ep36.py (673 lines; called from ep36.py line ~545 as env_ep36.build(scene, cov.shots, END, report)).
Kendal (the owner) wants the EP36 backgrounds clearly richer: "enhance that environment". Approved bar: EP35 v5 look, and kit\reference\01-MATCH-THIS-EP12-whole-episode.jpg (vivid, layered, saturated; avoid kit\reference\10-AVOID-*).

## Sets (X offsets): corridor x~0 (AX), lobby x~40 (BXX), exit hall x~80 (CX)
Current look (open these): Videos\EP36\check\ep36-checks-pass-stills.jpg, ep36-weak-shots-fixed.jpg, ep36-sample-5s-v3-stills.jpg,
per-shot stills production\blender\renders\EP36\review\*.jpg. Weak spots: plain flat pastel walls, big bare floor areas, little depth behind characters, lobby/exit read empty compared with EP12.

## Owner's latest word: "100x"
Kendal wants the environment enhanced 100x, not a light touch. Go big: every visible wall, floor, ceiling and window in every shot should be dense with
saturated, readable detail and depth (layered foreground-edge/midground/background dressing, lit practicals, colored rim light, a vivid town through windows),
while still keeping faces readable, action paths clear and no clutter covering characters.

## What to do
- Add depth and detail in kc\env_ep36.py only: wall art, bulletin boards, signage, trim/wainscot variety, wall lamps/sconces, plants, move-out props (boxes, carts, bags) ALONG THE WALLS, windows showing a vivid town/sky (see kc\vivid.py usage), floor rugs/decals, ceiling details, colored rim/practical lights (3-4 lights per set max extra). Saturated colors, readable.
- Every new piece is decor: o['noclip']=True, tagged with the existing grp()/tag roles (dressing | wall_detail | wall_surface).
- Keep action paths and character spots clear. The existing env guard (guard() in env_ep36.py) writes renders\EP36\env_guard.txt: it must report 0 struct issues and no props in cast paths.

## Hard rules (break none)
1. Edit ONLY production\blender\kc\env_ep36.py (you may add a new helper file kc\env_ep36_plus.py imported by it). Do NOT edit ep36.py, any check_*.py / qa\* / review_*.py, kc\rig.py, kc\anim.py, kc\camera_ep12.py, kc\v21_show.py, kc\vivid.py, make-episode.sh, run-blender.ps1, anything EP01-EP35, CLAUDE.md, .claude\.
2. Do NOT move or resize existing walls/solids (pillars, doors, carts that characters interact with). Move the camera never (cameras are Claude's job). Add, don't relocate.
3. No uploads, no network, no downloads/installs, no git commit/push. No secrets.
4. Blender: one process at a time, always with a timeout, foreground. Build:
   cd production\blender ; blender -b --factory-startup --gpu-backend opengl -P ep36.py   (takes ~5-10 min, writes ep36.blend + renders\EP36\build.log)
   Stills from the built file: blender -b ep36.blend --gpu-backend opengl -P review_ep36.py -- stills 1 112 199 296 407 577 672 779 894 1057 1170 1310 1444 1563 1658 1759
   -> renders\EP36\stills\fNNNN.jpg. LOOK at the stills before and after; iterate.
5. Report honestly: list what you added per set, the build hash (sha256 of ep36.blend, first 12 chars), env_guard result, and the still paths you actually opened. Do not claim checks you did not run.

## Done when
Before/after stills of the same frames show visibly richer, more saturated, deeper backgrounds in all three sets, env_guard clean, ep36.py unchanged, build succeeds. Leave a short report at
renders-local\codex\ep36-environment-report.md (in the repo)
