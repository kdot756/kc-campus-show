# Brief 6: "100x the environment" for EP35, EP34, EP36 (Kendal 2026-12-11 08:12)

B = /opt/kc/Youtube/Shorts Rebrand/KC Campus Show/production/blender   (cd here)
D = /workspace/kc-renders/diag/ksc6   (your notes, logs, test scripts, CLAUDE_REPORT6.md)
STILLS = /workspace/kc-renders/stills/env

Read $B/../../CLAUDE.md (show guide), kc/vivid.py, and ep35.py / ep34.py / ep36.py (set builders: vault_set, office_set,
boardroom_set, richer_sets in ep35; roof/lounge/quad sets in ep34; ep36 sets()) before you write anything.

## Goal
A massive environment upgrade for all three episodes. Keep the Kendal-approved v5 cameras, staging, animation and captions
exactly as they are. Make the sets dense, layered and vivid, with real depth, and keep them Roblox-styled (chunky, bevelled, saturated):
- sky: gradient plus volumetric-looking puffy cloud clusters; distant skyline layers (2–3 depth layers, hazier with distance);
- varied buildings: windows (some glowing), signage, awnings, rooftop details (AC units, water tanks, antennas);
- multiple tree types, bushes, grass patches, flowers;
- street furniture: lampposts, benches, trash cans, bike racks, fences, mailboxes, parked cars, sidewalks with curbs, road markings;
- set-specific props: EP35 vault (shelving, safe-deposit boxes, pipes, hazard stripes, crates, warning signs, ceiling lights),
  office/boardroom (posters, plants, filing cabinets, shelves, wall clock, water cooler), dorm/hallway details in EP36, EP34 roof/lounge/quad;
- lighting: sun + fill + rim, warm practicals (lamps, sconces), window glow, light fog / atmospheric depth (e.g. world volume
  scatter at low density, or layered haze cards) so foreground and background separate;
- richer materials: colour variation between instances, subtle roughness and bevel, no flat single-colour slabs;
- seasonal: EP34 is Christmas at midnight: snow on roofs, ground and ledges, string lights, wreaths, a decorated tree, glowing windows.

## Files you may edit
- kc/vivid.py (extend it with reusable builders; keep existing function signatures working, since EP34/EP36 call them);
- new files kc/env_ep35.py, kc/env_ep34.py, kc/env_ep36.py (per-episode dressing), called from each epNN.py with one or two lines;
- ep35.py (now; you own it);
- ep34.py and ep36.py ONLY after the file $D/GO_34_36 exists. Another Claude (brief 5) is editing ep34.py, ep36.py and
  kc/v21_show.py right now. Do all EP35 work first. When EP35 is finished, check for $D/GO_34_36 and, if it is missing, wait for it
  in foreground `sleep 480` steps (re-check after each one). Before you edit ep34.py or ep36.py, back them up to $D/bak/ as *.pre-claude6.
NEVER edit: kc/v21_show.py, kc/v21_show_v5.py (a frozen copy EP35 imports so its motion stays exactly as approved), kc/rig.py, kc/anim.py,
kc/camera_ep12.py, any check_*.py / qa_*.py / v21_core.py, review_*.py, run-blender.ps1, make-episode.sh, complete-epNN.ps1,
CLAUDE.md, .claude/, deliver/, or any ep01–ep33 file. Never edit a check to make it pass.

## Hard rules for the dressing
1. Cameras, character positions, motion, timing, captions and the stakes HUD do not change. Only add or replace set/environment
   geometry, materials, world and lights. (Only exception: item E below.)
2. Nothing may sit in a v5 camera sightline: no geometry between any camera and its subject(s), no foreground clutter in
   front of faces, and keep the area above the caption band (faces sit above roughly 56–68% from the top) clean. Put density in the
   background, at the frame edges behind the actors, and outside windows.
3. Characters must not clip props: keep decor off character paths (decor gets `noclip` only if it is truly out of reach; anything
   near actors must be placed so check_clipping is CLEAN without tags doing the work).
4. Render cost: measure s/frame before and after on the same frames at the final settings (review_ep35.py `stills` renders at 100%).
   Target: after ≤ 1.6× before. If it is more, simplify (instancing, lower segs, fewer lights, emission instead of lights, fog cards instead of a volume)
   and report the numbers honestly.
5. Blender: always `cd $B && timeout 9m nice -n 10 blender -b ... --gpu-backend opengl ...`, in the FOREGROUND. Never start background
   jobs or `&`/nohup: they get killed. A build takes about 2 min; split long checks into ≤9 min pieces if needed.
6. Never print, echo or inspect environment variables or keys. No web access. No uploads. No spending.

## EP35 steps
A. Back up ep35.py and kc/vivid.py to $D/bak/*.pre-claude6 (if they are not already there).
B. BEFORE stills + cost: from the frozen approved blend /workspace/kc-renders/diag/sample35v5/ep35-v5.blend (read-only: never save it),
   render 5–6 key frames covering the vault, office and boardroom, including 1031, 1049 and 1110, at 100% with review_ep35.py's `stills`
   mode, or with your own script using the same render settings (do not change engine/samples). Time each one. Save copies as
   $STILLS/ep35-before-fNNNN.jpg.
C. Build the upgrade (kc/vivid.py + kc/env_ep35.py + hook in ep35.py). Rebuild: `timeout 9m nice -n 10 blender -b --factory-startup --gpu-backend opengl -P ep35.py`.
D. Checks on the new ep35.blend, all must pass, run them separately in the foreground:
   - shots: `blender -b ep35.blend --gpu-backend opengl -P check_shots_future.py` → renders/EP35/shots_report.txt ends PASS;
   - clipping: use the private copy: `blender -b $B/ep35.blend --gpu-backend opengl -P /workspace/kc-renders/diag/ksc3/clipcheck/check_clipping.py -- 1`
     → report in /workspace/kc-renders/diag/ksc3/clipcheck/renders/clipping_report.txt must end `CLEAN: no intersections`;
   - idle, look, dressing: `blender -b ep35.blend --gpu-backend opengl -P check_idle.py -- --v21` (same for check_look.py --v21, check_dressing.py);
     reports go to renders/EP35/*_report.txt. look and dressing must PASS; for idle see E.
   - Motion unchanged: compare per-object world matrices of every actor rig object (names starting KC, Mir, Michael, Wayne, MrM, Dean, Golem, Extra)
     and every CAM_* camera at frames 1, 300, 700, 1031, 1049, 1070, 1400, 1818, 2031 between the new blend and ep35-v5.blend
     (a dump script: /workspace/kc-renders/diag/final35/dump2.py shows the method). They must be identical, except KC and CAM_WIDE_03 in L01 (item E).
E. Known gate failure that already exists in the approved v5 build: check_idle fails with "idle: KC 76-106" (KC is on screen in L01 3, CAM_WIDE_03,
   f71–106, and every body part moves just under 0.5°/frame, so the gate counts 31 still frames; the limit is 30). Fix it with the smallest
   staging change to KC alone during L01 (e.g. a short weight shift, a step toward the trophy, or an excited arm pump during f71–106), without changing any
   other actor, camera or timing. Careful: the hook segment's smooth(t) drives Golem's yaw→yaw1 over the whole L01 segment, so do not split
   the shared segment in a way that changes the other actors. Do not edit check_idle or qa_v21. Note that a pose-dict override replaces the idle arm sway;
   kind='lookup', point=True was tried and still failed (the sin(w*3) arm is too slow).
F. AFTER stills: same frames from the new ep35.blend, timed → $STILLS/ep35-after-fNNNN.jpg. Make a side-by-side per frame
   (before|after, ffmpeg hstack, scaled to 1080 tall) → $STILLS/ep35-pair-fNNNN.jpg.
G. Look at every after still yourself (Read the jpg). Write down honestly what still looks weak: empty areas, clutter near faces, mushy fog,
   anything blocking a face or sitting over the caption band.

## EP34 / EP36 steps (after $D/GO_34_36 exists)
Same as C, D (minus E) and G for each, with 4–6 key-shot stills each → $STILLS/ep34-after-fNNNN.jpg, ep36-after-fNNNN.jpg
(use review_ep34.py / review_ep36.py `stills` mode or the same settings), plus 2 "before" stills each, rendered from their current blend BEFORE you rebuild
(copy the blend to $D/ first and render the before from the copy). Builds: `timeout 9m nice -n 10 blender -b --factory-startup --gpu-backend opengl -P ep34.py`
(EP34 builds can be slow; if one does not fit in 9 min, say so and stop the EP34 part rather than backgrounding it). Checks: shots + private clipping copy (the clipcheck
report path is shared, so read it immediately after each run). EP34's set must keep its placement working: if the build logs "WARN no clean camera" lines,
list them; do not hide them.

## Report
Write $D/CLAUDE_REPORT6.md: files changed (with a short list of what was added per set), s/frame before/after per episode (with frame numbers),
every check result with its report path and last line, the motion-unchanged comparison result, the idle fix, every still path, and an honest weak-spot list.
Do not claim anything you did not run or see.
