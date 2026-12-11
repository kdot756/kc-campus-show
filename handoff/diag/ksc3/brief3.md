# Brief 3: finish round 3 (foot slide, EP34/EP36 wiring, EP34 camera + placement test)

B = /opt/kc/Youtube/Shorts Rebrand/KC Campus Show/production/blender. All HARD RULES from brief1.md and the extra rules in brief2.md still apply (only kc/v21_show.py, kc/vivid.py, ep34.py, ep35.py, ep36.py + files under /workspace/kc-renders/diag/ksc3/; never edit checks or EP01–EP33 or shared camera_ep12/anim/rig; backups to /workspace/kc-renders/diag/ksc3/bak/<name>.pre-claude3; Blender only `timeout 20m nice -n 10 blender -b ... --gpu-backend opengl`, foreground, one at a time; no env printing; no network).
Context: your brief2 session (round 3) stopped at its usage limit after building EP35 (clipping CLEAN). The supervisor then added (see diffs vs bak/*.pre-v4): Shots.add(dist=) + per-shot options as a 4th SHOTS tuple element in ep35, a near-lens set-piece ray test in Shots.ok, shoulder points in Shots.occluder, new L06b shot plan, Shots.add(fixed=(pos,target)) hand-placed lenses (L06b 1+2, L06c 1+2 in ep35 SHOTS; optional 3rd element = focal length; camera_ep12 forbids two consecutive same presets, which is why L06b 1 is the ECU preset). Keep all of those; don't change the fixed lenses (moving the left vault pillar was tried and clipped the Golem f1-141 / KC f748-881, so the pillars stay put).

## 1. Foot slide (all episodes, in Perf)
Measured on the real ep35.blend with /workspace/kc-renders/diag/ksc3/measure_dbg.py (prints SLIP f side metres for planted-frame slips > 2 cm):
Michael f1065–1134: spikes ONLY at f1066 (0.154 m) and f1067 (0.086 m) — the sprint starts right after the duck with a ~115° yaw change (duck yaw 155 -> heading ~40) while the stance foot is planted, so the root pivot drags the foot — and f1134 (0.053 m, segment end). Target: < 1 cm per planted frame, no spikes. Fix generally: when a locomotion segment starts with a big heading change, pivot on the planted foot (rotate the root about the stance foot's ground point) or do the turn during the first swing phase (no foot planted), and keep the stance foot pinned across segment boundaries/ends. Verify with measure_dbg.py for Michael, Mir, KC, Wayne over f1065–1134 and for the Golem stomp over f907–1001, and print all results.

## 2. Wire round 3 into EP34 and EP36 (same as ep35 does — read ep35.py main() for the exact calls)
perf.panic / focus heads, V.camera_fx(panic=<chase/panic line ids>, extra_shakes, footfalls), V.IMPACTS, V.hitstop(<big hits>), V.squash, V.action_fx(heavy=<Gary/SantaFig? Hulk>), V.fx_finalize, V.danger_faces(... skip Gary/SantaFig/Golem/Hulk/Officer), V.pop_light(<set centres>). Pick impact beats from each episode's B dict (EP36: IMPACT_GROW, IMPACT_WALL, IMPACT_UPPERCUT, IMPACT_FRIDGE, COLLAR_SNAP, IMPACT_REGROW; EP34: IMPACT_TACKLE, IMPACT_MISFIRE, IMPACT_BOOST, IMPACT_GRAB, REVEAL_FLASH). Keep Gary's face (eyes 2, mouth 8). EP34 is a snowy NIGHT street: keep it night but readable and vivid (rim lights help). EP36 action beats must be wide/tracking with whole bodies (the grow, the smash, the wall, "WHO'S NEXT", the fridge throw, the alley-oop, the collar snap, the chase).
Also apply the ep35 inwin fix (contiguous windows merge) to EP34.

## 3. EP34 placement test
EP34's extras placement was hard won (see /workspace/kc-renders/PROGRESS.md around 20:00–23:30 Dec 10). After step 2, run EP34's placement test: read ep34.py for the KC_PLACE_TEST env flag, run `KC_PLACE_TEST=1 timeout 40m nice -n 10 blender -b --factory-startup --gpu-backend opengl -P ep34.py > /workspace/kc-renders/diag/ksc3/ep34-placetest-c3.log 2>&1` (check the exact flag usage in the code first) and report the PLACETEST line. If it fails, first try reverting only the EP34 inwin change and re-run once; report both results.

## 4. Builds + clipping (only at the end)
Build ep36 and ep34 (normal, no test flag) and run the clipping check on each exactly as the pipeline does (`timeout 20m nice -n 10 blender -b epNN.blend --gpu-backend opengl -P check_clipping.py -- 1`, read renders/clipping_report.txt). Fix EPISODE motion/placement until CLEAN (max 3 tries each). Rebuild ep35 last (so ep35.blend is current) and confirm its clipping is still CLEAN.

## 5. Report
Write /workspace/kc-renders/diag/ksc3/CLAUDE_REPORT3.md: what changed (file/function), foot-slide numbers before/after, EP34 placement result, clipping results per episode, anything not done. Don't claim to have seen images you didn't open.

## Notes from supervisor (05:30)
EP35 as of build v4k passes check_shots_future and clipping is CLEAN; keep it that way (rebuild ep35 + run both at the end). Do not render video. Do not start any final renders (HOLD).
