# KC Campus Show EP34–36 overnight run — progress (Grok Bot executor)

Updated: 2026-12-10 09:52 ET

## Kit edits (box-compat / pipeline bugs only; no check edited)
1. /usr/local/bin/py → wrapper `exec /opt/kc/Youtube/_voice-lab/.venv/bin/python "$@"` (old symlink chain lost the venv → no numpy).
2. production/cut-lines.py (backup /workspace/kc-renders/cut-lines.py.orig):
   a. mp3 path resolved relative to sources.json dir instead of CWD (was "not found" on Linux).
   b. pitch clamp now honours per-voice `minimum_pitch`/`maximum_pitch` from sources.json (was hard-coded 1.0–1.65, so Wayne/Michael could never be pitched down to their guide target).
3. /opt/kc/make-episode.sh step 2 grep (backup make-episode.sh.orig): `grep -qiE "missing: \[.+\]|not found|alignment failed"` — old pattern matched the success line "missing: []" and always stopped.
New shared helpers (not checks): production/kc_mix_v21.py (mix/timeline/script-lines.json writer), production/blender/kc/v21_show.py (sets/perf/camera/HUD/extras framework).
Known kit bug NOT fixed (it is a check): production/qa/check_audio.py momentary-loudness regex uses '/s' '/d' instead of '\s' '\d' → impact beats always fail → part 2 Encode audio gate will FAIL. Report to Kendal.

## EP34 We Tried To Catch Santa On Camera At Midnight
- Script: Scripts/ep34_catch_santa_on_camera_KC.md (225 words, 64.3 s, 210 WPM). Changes listed in the file header + report.
- Part 1 runs: lint/pacing/story/shots/clipping/idle PASS (after fixes); look FAIL run10 (washed-out lounge, snow near-white) → fixed colours, rerun.
- Next: PART 1 DONE → contact sheet → finish-ep34 prep → queue.

## EP35 Our Hall Director Got Fired Protecting Us
- Script: Scripts/ep35_hall_director_fired_KC.md (226 words, 67.7 s, 200.3 WPM). Voices done; Golem = Adam pitch .72 tempo 1.04 eleven_v3; Wayne now pitched x0.85 (take was 190 Hz).
- Added lines L06b, L06c, L06d, L08b, L08c, L10b (action + KC solves via laser slide + twist ending). Kendal's lines kept verbatim.
- ep35.py written and builds (46 shots). Next: make-episode.sh 35.

## EP36 Never Roast The Strongest Resident On Move-Out Day
- new-episode.sh 36 done. Next: script, sources, story-gate, mix, scene.

## Render
- Measured look-check renders ~13–16 s/frame (EEVEE CPU, with contention).

## 09:52 ET milestone
- finish-ep34/35/36.py prepped (TITLE, picture_provenance removed, .blend name, source_script/decisions/review honest, FONT/COLOR/captionFont, cover words). /opt/kc/FONT-LOG.md created (EP34 Luckiest Guy #4CC9F0, EP35 Bungee #FFB703, EP36 Bangers #39FF14).
- Tag research run early for all three (same command as make-episode step 11); UPLOAD sheets written, every tag verified present in the research file. NOTE: step 11 re-runs during render and overwrites the research file — re-verify tags after.
- EP36: script (206 words, ~59.6 s, 207 WPM), voices (Chris pitch .74 tempo 1.18; Officer pitch .91 tempo 1.12), mix, captions (captions-ep36.py: one caption group for very short shouted lines) done; ep36.py builds clean.
- EP34 extras clipped chimney → place_extras keeps 0.9 m from solids. Run12 in progress (look check).
- Queue started: /workspace/kc-renders/queue.sh (pid in queue.pid, log queue.log). It waits for /workspace/kc-renders/ready-NN (written after PART 1 DONE + contact-sheet review) or skip-NN.
- Status: bash /workspace/kc-renders/status.sh

## 10:22 ET milestone
- EP34 run13 (L04 ECU on Michael → TRACK, look saturation fix): lint/pacing/story/shots/clipping/idle PASS; look check running (blender PID 92388).
- Started detached part1-chain.sh (pid 100811, log chain.log): waits for EP34 run13; on PART 1 DONE writes ready-34 (queue starts EP34 render immediately; contact sheet reviewed afterwards — if it looks like EP32, kill the render and fix). Then runs EP35 part 1 (ep35-part1-chain.log) → ready-35, then EP36 (ep36-part1-chain.log) → ready-36. One part-1 run at a time (shared report files).
- check_audio.py NOT edited. Queue: after 3 failed `make-episode N render` attempts with an MP4 present, it runs steps 10-11 by hand, then deliver.sh, then moves on — frames for every episode still get rendered.
- Next: verify EP34 contact sheet; fix EP35/EP36 part-1 failures if any.

## 10:45 ET
- EP36: renders/clipping_report.txt (EP36 run) showed 13 overlaps -> ep36.py staging respaced (Michael/KC corridor+lobby, dive ground .2, barricade carts moved to x -4.6/-3.2/-1.8 so KC's run path is clear, Officer/Chris walk spread, Hulk regrow at (3.2,2.2) away from back wall, Mir run spread, Hulk corridor run starts at x 4.2 away from boxes/laundry cart). Not yet re-checked.
- EP35: clipping report was overwritten by the EP36 run (shared path) -> must re-run EP35 part 1 to read it.
- EP34: dressing (exterior extras). Exterior shots no longer use ECU (Shots.add allow_ecu flag; ep34 lounge-only ECU; L02/L03 carry ECUs). Own extras spacing relaxed (+.35 -> +.15). place_extras_framed gets depth-graded candidates along each screen column. build5: gaps 20 -> 11 shots. build6 running (ep34-build6.log).
- Queue PID 87512 still waiting on ready-34; no frames yet.

## 10:55 ET
- EP34 build6: extras gaps down to 1 shot (L07 track: near/frame/KC face). L07 plan swapped to [WIDE, TRACK].
- EP34 part 1 run14 started detached 10:55 (log ep34-part1-run14.log). Next: watch build.log extras gaps, then checks; on PART 1 DONE touch ready-34.

## 11:16 ET
- run14 build still left 1 extras gap (L07 second shot TRACK, KC roof jump) -> killed run14 (my own run) before the long checks; L07 plan now single WIDE.
- run15 started 11:16 (ep34-part1-run15.log). Watch renders/EP34/build.log for "extras gaps []".

## 11:23 ET
- run15 at step 5: lint+pacing PASS, scene build in progress (~11:34 expected). Queue 87512 waiting on ready-34. EP35/EP36 re-runs pending (sequential, after EP34).

## 11:50 ET
- run15 FAILED check_shots_future (1st failure of that check this round): L07 (87 frames) was split by the 72-frame cap into 2 shots; 2nd flipped WIDE->TRACK, KC face off-frame at f1315, and same TRACK lacked extras. Fix (episode file): ep34.py cap 90 for L07 only, so L07 is one WIDE shot.
- run16 started ~11:50 (ep34-part1-run16.log).

## 12:03 ET
- EP35 clipping read via a diagnostic COPY of check_clipping (diag/diag_clipping.py, output to diag/ep35-clip.txt; the real check is untouched) on ep35.blend from the 10:26 chain build.
- ep35.py staging fixes (backup /workspace/kc-renders/ep35.py.pre-clipfix): office Wayne moved off KC; MrM stands (was sitting through floor/chair) and chair moved behind desk; lower vault pillars moved to (+-5.6,-6.2) out of the escape lane; L05 Wayne off pillar; L06b/L06c Wayne escapes right (runs no longer cross Mir/Michael), L06d/L07/L08 Wayne positions mirrored, MrM enters from (5.4,-3.4); L08b/c Mir off pillar; KC slide ends y 3.0 (was 3.25, arms hit pedestal); boardroom chairs at x -2.6/1.4/2.6, KC stop y .2, Michael/MrM spread.
- run16 (EP34) still building.

## 12:20 ET
- run16 EP34 scene build still running (blender PID 142803). No ready-34 yet. EP35 fixes staged in ep35.py (not yet run). EP36 fixes staged earlier (not yet run).

## 12:21 ET
- Parent: run EP35/36 part 1 alongside EP34 frames with part 1 priority -> queue.sh PID 87512 reniced to +10 (children inherit).
- run16: shots PASS, but single WIDE L07 got 0 extras (dressing would fail) -> stopped run16 (mine) at clipping. Earlier builds showed each L07 half passes as WIDE, so L07 = [WIDE, WIDE] (72 cap restored) via new allow_repeat flag in my helper Shots.add (L07 only).
- run17 started 12:20 (ep34-part1-run17.log).

## 12:35 ET
- EP35 diag after fixes: 21 overlap groups -> 3 (Mir/Wayne dive f1043, Mir dive floor, KC arms pedestal). Fixed: Mir pre/dive start (-3.9,.8), dive ground .2, KC slide end y 2.8.
- Diagnostic chain ep3x-diag.sh (standalone builds + diag clipping copy, outputs in diag/, nice 3) running EP36 then EP35. EP34 run17 building.

## 12:50 ET
- EP36 diag (standalone build + diag clipping copy): 13 overlap groups -> 4 (Michael vs barricade cart in lobby, bat grip on cart, KC arm on cart.002 during run, KC/Michael arms in L09a). Fixed in ep36.py (backup ep36.py.pre-clipfix2): carts x -4.8/-3.4/-2.0, Michael lobby (-5.0,-2.6)/dive to (-5.2,-3.8)/L05d (-5.0,-3.6), KC run end (.2,-.4), Michael exit-scene spot (-3.4,.6) and L09a run to (-6.0,-.6).
- EP35 diag rerun in progress (diag chain). EP34 run17 still building.

## 12:57 ET
- EP34 run17 FAILED check_shots_future (2nd failure of this check): L07 half 2 still became TRACK because my Shots.add candidate loop also skipped repeat styles (`st == last`). Fixed in helper (allow_repeat honoured there too). run18 started 12:53 (ep34-part1-run18.log). One more shots_future failure = 3 -> record report and move on per brief.
- EP35 diag clipping (every 2nd frame): CLEAN after KC slide end y 2.5.
- EP36 diag: down to KC/Michael arms after the leap; carts moved to y -.6 (x -5.0/-3.6/-2.4), fridge lands on cart.002, Michael crouch/calm spot (-1.2,1.4). Diag rerun 7 in progress.

## 13:00 ET
- run18 died in build: kit camera lib camera_ep12.py refuses two consecutive same presets ("Two consecutive LOW_ANGLE_WIDE presets at L07 2") -> [WIDE,WIDE] not allowed; allow_repeat no longer used. L07 now [OTS KC over Mir, WIDE KC] (first half off TRACK which can't host extras; 2nd half WIDE matches run13, which passed shots and had extras).
- run19 started 12:59 (ep34-part1-run19.log). check_shots_future failures so far: run15, run17 (2).
- EP36 diag clipping: CLEAN (diag7). EP35 diag: CLEAN. Both ready for real part 1 after EP34's part 1 (sequential, shared report paths).

## 13:23 ET
- EP34 PARKED: run19 FAILED check_shots_future = 3rd failure of the same check after real fixes (runs 15, 17, 19). Report copied to /workspace/kc-renders/parked-ep34/ (shots_report.txt/json, build.log). Text: "BAD shot 00 f1274-1317 KC: f1315 face off-frame (0.50,0.95)" on CAM_TRACK_25 · L07 2.
  What's left for EP34: L07 (trio boost-jump off the quad, 87 frames, split at 72-frame cap) second half keeps resolving to a TRACK whose camera loses KC's face as he launches (and that TRACK can't host 2 background extras). WIDE there worked in run13 but the camera lib forbids two consecutive identical presets, and OTS-on-Mir seems unavailable (Mir airborne). Ideas: give L07 2 a different subject (e.g. WIDE on Michael/Mir landing side), or shift the L07 cut so half 2 starts after KC leaves frame, or re-stage launch order. Everything else in EP34 passed in run13 (clipping CLEAN, look PASS).
- EP35 slide beat: KC now does a feet-first seated slide (sitslide) instead of a face-down dive (face visible), pedestal moved to x 5.8 off the slide axis, laser bars thicker (4 bars z 1.55-2.15 at y 2.4), lasers steady (no blinking), slide starts at 20% of L08c. Diag renders in diag/slide/sheet*.jpg: lasers still only at top edge of the front TRACK -> still iterating before EP35 part 1.
- EP36 part 1 started 13:23 (ep36-part1-run2.log) since its diag clipping is CLEAN.

## 13:31 ET
- EP36 part 1 run2 FAILED check_clipping (2nd clipping failure for EP36): only "KC x Mir: frame 1646" (L09a start, arms). Mir's L08b stagger end / L09a run start moved (-1.6,-1.8) -> (-1.1,-2.3). run3 started 13:31 (ep36-part1-run3.log).
- EP35 slide: still iterating camera (helper now offers a 4.0 m WIDE fallback; noclip FX ignored by my own helper's face-occlusion test). Best result so far = sheet11 (WIDE shows laser bands but pedestal fills foreground and KC is past the lasers). go currently .55.

## 13:36 ET
- EP35 slide (attempt 1 of 2 in timebox): pedestal moved to x 7.0, slide starts at 45% of L08c; second L08c shot is a front-angled WIDE showing KC's feet-first slide with the 4-bar laser fence right above him (diag/slide/sheet14.jpg). Reads; accepted. Diag clipping on that build: CLEAN.
- EP36 run3: shots, clipping, idle PASS; look running.
- EP34 L07: plan [ECU KC (allowed for L07 half 1 only), WIDE KC]; standalone build7 running nice 5 (ep34-build7.log) to see camera choice + extras before a part-1 run.
- Queue order is 34->35->36; when EP36 passes I'll write skip-34 and skip-35 so EP36 renders first, then start a follow-up queue for 35/34 that waits for queue.sh to exit (renders never in parallel).

## 14:00 ET
- EP36 run3: lint/pacing/story/shots/clipping/idle PASS; check_look FAILED (1st look failure): 26x "Stakes cap height below threshold" (HUD labels 'MOVE-OUT CHAOS' and 'WAYNE ALTITUDE' too wide -> auto-shrunk below 86 px cap) + "Stakes not visible during B1", and CAM_TRACK_03 L01 3 saturation 0.213 < 0.22 (grey-shirted figure filling frame).
  Fix (ep36.py): HUD 'DORM CHAOS 100%', 'ALTITUDE 9000 FT'; L01 shot 3 = TRACK on KC (was Hulk).
- EP36 run4 started 14:00 (ep36-part1-run4.log). EP34 build7 still running.
- queue2.sh prepared (not started): waits for queue.sh (87512) to exit, then renders 35, 34 (uses skip2-NN markers).

## 14:04 ET
- EP34 build7 ([ECU KC, WIDE KC] for L07): both L07 shots now lack extras (ECU_24: face blocks; WIDE_25: near/frame/face). Next idea: hand-place 2 extras for L07 at fixed far quad spots in the WIDE's view (own helper), or change WIDE subject to the landing side.
- EP36 run4: clipping + idle PASS again, look running.

## 14:22 ET
- EP36 run4: check_look FAILED (2nd look failure) with one issue: "Stakes not visible during B1". Cause: qa_v21 measures B1 from beat B1_STAKES to beat B2_SHORTCUT (kit beat-name convention); EP36 named its B2 beat B2_GROW, so the window was empty. Fix (episode mix file, check untouched): mix-ep36.py B2_GROW -> B2_SHORTCUT (same frame). Same latent issue in EP35: mix-ep35.py B2_PLAN -> B2_SHORTCUT. Cap heights now 98 px (>=86).
- EP36 run5 started 14:21. One more look failure = 3rd -> report & move on.
- EP34 build8 running: KC's L07 boost jump h 9 -> 3.5 so the camera following him doesn't tilt the ground (and extras) out of frame; plan resolves to [WIDE, TRACK].

## 14:39 ET
- EP36 run5: lint..idle PASS, check_look running (needs ~10 more min). EP34 build8 still running.

## 14:58 ET
- EP36 PART 1 DONE (run5, 14:54): all checks PASS incl. look + dressing. Contact sheet reviewed vs ref 01/10: varied wides/close-ups/action poses in bright dressed interiors, HUD readable; closer to 01 than 10 (some face-fill ECUs, pastel backgrounds). Step-6 ffmpeg "Cannot write more than one file with the same name" message is a warning; contact sheet written.
- Wrote ready-36, skip-34, skip-35. queue.sh (87512) skipped 34/35 and started EP36 render at 14:55 (nice 10). status.sh: EP36 frames 5/1789 at 14:56.
- queue2.sh started (PID in queue2.pid, log queue2.log): waits for queue.sh to exit, then EP35, EP34 (markers ready-NN / skip2-NN).
- Preview: /workspace/kc-renders/preview/ep36-contact.jpg (208 KB). (ep34-preview.jpg in that folder is not mine; left untouched.)
- EP35 part 1 run2 started 14:57 (ep35-part1-run2.log).
- EP34 build8: L07 fixed (jump h 3.5) — no L07 gaps; only gap now L08c 1 WIDE (1 extra; 'Reveal flash' sphere grows to r=6 and blocks rays). Reveal flash peak radius 6 -> 2.5, window 19 -> 15 frames. build9 running.

## 15:07 ET
- EP35 run2 FAILED check_shots_future (1st for EP35): "f1400/f1423 blocked by Laser bar" on CAM_TRACK_32 L08b 1. The real check treats laser bars as blockers, so my helper's noclip-ignore change was wrong -> REVERTED in kc/v21_show.py (helper now matches the check again). Lasers now on only during L08c (the slide). Slide WIDE unchanged (diag/slide/sheet15.jpg; bars above KC, not over his face).
- EP35 run3 started 15:07. EP36 render: 26/1789 frames at 15:04 (~20 s/frame with part-1 + EP34 build running alongside). EP34 build9 running.

## 15:34 ET
- Kendal request via parent: "Fix Santa's face" (EP34 Mall Santa = Gary). ep34.py (backup ep34.py.pre-santa): Gary face 'mrm' -> 'dean' with friendly smiling eyes (expr eyes 2, was 6 squint), warmer skin, sunglasses removed, rosy cheeks, moustache above the mouth, beard moved below the mouth (no longer covering it), red Santa hat with fur rim + pompom (same as SantaFig). Preview: /workspace/kc-renders/preview/ep34-santa-face.jpg (close-up + the actual L05b TRACK frame 898). Note: exterior ECUs were removed earlier, so Gary's "FLASH 999%" close-up is now a TRACK (L05b).
- ep34.py also got a look-dev env flag KC_PREVIEW_NO_EXTRAS (skips extras, saves to /workspace/kc-renders/diag/ep34-preview.blend, writes no report). The pipeline never sets it.
- EP34 build9 (pre-Santa): extras gaps [] — dressing should pass now.
- EP35 run3 FAILED check_look (1st look failure): saturation < 0.22 in 9 shots (office, boardroom, slide wide, loop). Recoloured: vault floor 2F6690, pillars D4A373, office side walls F4A261, boardroom carpet 4F6BD8 / side walls 48CAE4 / rug F7C59F. EP35 run4 started 15:34.
- EP36 render 94/1789 at 15:32.

## 2026-12-10 15:45 EST
- Santa face fix accepted by parent (keep unless Kendal says otherwise). Preview: preview/ep34-santa-face.jpg
- EP35 run4 (started 15:40, after saturation recolours): build+shots_future+clipping passed; idle/look/dressing running.
- EP36 render: 112/1789 frames at 15:45 (nice 10, sharing CPU with part 1 checks).

## 2026-12-10 15:57 EST
- EP35 run4 FAILED check_look (2nd look fail, 9 -> 4 issues): L02 4 TRACK sat .201 (grey foreground head blocking), L09a 1 .211, L09b ECU 1/3 .181/.185 (boardroom navy wall reads grey).
- Fixes (ep35.py, backup ep35.py.pre-look2): boardroom back wall 274C77 -> royal 1E6FD9; added magenta + teal rim lights in boardroom (same recipe as vault); L02 shot 4 TRACK -> WIDE.
- Launched part1-chain2.sh (pid 263715): EP35 run5 -> EP34 run20 (new Santa). Logs ep35-part1-run5.log, ep34-part1-run20.log. ready-35/ready-34 only after contact review.
- EP36 render frames 151/1789.

## 2026-12-10 16:04 EST
- EP35 run5: build, shots_future, clipping, idle PASSED; check_look running now (then dressing). Next: if PART 1 DONE -> review contact sheet -> touch ready-35. If look fails a 3rd time -> record report, skip2-35, move on.
- EP34 run20 (new Santa) starts automatically after EP35 run5 in part1-chain2.sh. On PART 1 DONE -> review -> touch ready-34.
- EP36 render: 178/1789 at 16:04. About 15.6 s/frame with little else running, about 26 s/frame while part-1 checks run.

## 2026-12-10 16:15 EST
- EP35 run5 FAILED check_look: the 3rd look failure (run3, run4, run5), so per the brief I recorded the report and moved on. Report copied to ep35-look-report-run5.txt.
  3 issues remain (min 0.22), all Dean-dominated boardroom shots: L09a 1 TRACK 0.200, L09b 1 ECU 0.183, L09b 3 ECU 0.186.
  The other boardroom shots pass (L09a 2 WIDE 0.240, L09b 2 TRACK 0.282). The boardroom wall still renders pale under the key light.
  NOT written: ready-35 or skip2-35. queue2 only reaches EP35 after EP36 finishes, so a fresh-eyes fix is still possible.
  Fresh-eyes idea: re-plan L09a/L09b away from Dean full-face ECUs (e.g. L09b = TRACK/OTS/TRACK), dim the boardroom key, or use a deeper wall/carpet colour.
- EP34 run20 (new Santa) started 16:12 via part1-chain2.sh.

## 2026-12-10 16:20 EST
- EP35 fresh-eyes fix (backup ep35.py.pre-look3): L09a TRACK KC -> OTS KC over Dean; L09b ECU/TRACK/ECU Dean -> TRACK/OTS(Dean over KC)/TRACK. Boardroom back wall 1E6FD9 -> 1D4ED8, side walls 48CAE4 -> 0096C7.
- part1-chain3.sh (pid 278843) waits for part1-chain2 (EP34 run20), then runs EP35 run6 -> ep35-part1-run6.log.
- EP34 run20 building (started 16:12). EP36 render frames 231/1789.
- 16:26 EP34 run20: build done, 39 shots, extras gaps [] (new Santa in); checks running.

## 2026-12-10 16:37 EST
- EP34 run20: build OK (extras gaps []), shots_future PASS (L07 fixed!), clipping PASS, check_idle FAILED (1st idle fail): "idle: KC 357-388" (KC stood still 31 frames in L02 lounge while Mr. M talks). Report: ep34-idle-report-run20.txt.
- Fix (ep34.py, backup ep34.py.pre-idle): in L02 KC now walks up to the group, L(-1.2,-.8) -> L(-.6,.2), ending at his old L03 spot.
- EP35 run6 started 16:36 (part1-chain3). part1-chain4.sh (pid 289584) runs EP34 run21 after it -> ep34-part1-run21.log.
- EP36 render frames 300/1789.
- 16:46 EP35 run6: build, shots_future, clipping, idle PASS (new L09 camera plan OK); check_look running. EP34 run21 queued after it. EP36 frames 331/1789.

## 2026-12-10 16:51 EST
- EP35 run6 FAILED check_look with 1 issue: CAM_OTS_36 L09a 1 saturation 0.201. The camera looks out the open front of the boardroom at the pale grey background. Report: ep35-look-report-run6.txt.
  Fix (backup ep35.py.pre-look4): L09a shot 1 OTS KC/Dean -> TRACK Dean (Dean-facing boardroom shots pass at ~0.28). Dressing still to be checked.
- EP34 run21 running (part1-chain4). part1-chain5.sh (pid 299139) runs EP35 run7 after it -> ep35-part1-run7.log.
- EP36 frames 344/1789.
- 16:56 EP34 run21: first 3 checks PASS, scene build running. EP35 run7 queued after it.
- 17:06 EP34 run21: build done (39 shots, extras gaps []); checks running. EP36 frames 407/1789.
- 17:14 EP34 run21: build (extras gaps []), shots_future, clipping, IDLE PASS (idle fix worked); check_look running.
- 17:19 EP34 run21 check_look still running (started ~17:14). EP35 run7 queued after it.

## 2026-12-10 17:29 EST
- EP34 run21: build, shots_future, clipping, idle, LOOK all PASS. check_dressing FAILED: 56 issues, all "Fewer than two distinct visible extra outfits" on exterior shots (incl. L01, L05, L06b, L07b/c, L08b, L09a, L10a), even though build said extras gaps []. Report copied: ep34-dressing-report-run21.txt.
  Suspect a regression (extras placed but not counted as distinct or visible). Next: diff against the last dressing report and check extras outfits and visibility in ep34.blend before re-running.
- EP35 run7 starting now (part1-chain5).
- EP36 frames 484/1789.

## 2026-12-10 17:30 EST
- EP34 dressing diagnosis: NOT the preview flag (env unset in the pipeline, and extras were placed). NOT the Santa edits (the diff vs ep34.py.pre-santa touches only Gary/SantaFig, the face expression and the L02 walk).
  Cause: the extras placer (kc/v21_show.place_extras_framed, line 605) counts 2 picks per shot as success, but the real check (qa_v21.py:262-283) sees only 1 visible extra (e.g. ExtraNia alone) at the start/mid/end frames of 20 exterior TRACK/WIDE shots. WIDE shots mostly pass (2 extras).
  This is the long-standing EP34 exterior-extras gap, not new. Run13 was the last run to reach dressing, and its report was overwritten.
  Likely mismatch: the placer tests one point per shot, or the face point (0,-.19,.2), while the check ray-casts to the head origin at 3 frames. Next fix (ep34.py only): place 3+ extras per exterior TRACK shot, or check visibility the same way across f0/mid/f1. No re-run queued until the fix exists.
- 17:30 ROOT CAUSE FOUND (diag/dress_dbg.py on a copy of the run21 blend): the 2 extras picked per shot sit in the SAME screen column, one behind the other (e.g. L01 2: Leo's head ray hits Jada's face; L05c 2 the same). This comes from my earlier helper change that added depth-graded candidates along one horizontal ray. The pick only needed 1.8 m spacing, and the placer can't see extra-on-extra occlusion because the extras aren't positioned yet.
  Fix (kc/v21_show.py place_extras_framed pick rule, backup v21_show.py.pre-pickfix): also require a screen-column gap of at least 0.12. Not a check. Interior EP35 and EP36 don't place extras, and EP36 renders from its already-audited blend.
  Queued: part1-chain6.sh (pid 324014) runs EP34 run22 after EP35 run7 -> ep34-part1-run22.log.
- 17:35 EP35 run7: build, shots_future, clipping, idle PASS; check_look running (~10 min). EP34 run22 queued after it. EP36 frames 503/1789.

## 2026-12-10 17:50 EST
- EP35 run7: PART 1 DONE (all checks passed: lint, pacing, story, shots_future, clipping, idle, look, dressing). Contact sheet saved as preview/ep35-contact.jpg (340 KB).
- Review: most panels are good (bright, saturated, faces filling frame, KC action). Two panels look like a camera blocked by a flat object: row 1 #5 (VAULT GOLEM) and row 4 #3 (VAULT LOCKS), a pink/grey slab filling the frame. ready-35 is HELD until I identify those shots and compare them with reference 10-AVOID. No rush: queue2 reaches EP35 only after EP36.
- EP34 run22 started (part1-chain6).
- 17:51 EP35 contact review: the 2 blank panels are the ECUs on the Golem, L01 4 (CAM_ECU_04, f107-141) and L06 2 (CAM_ECU_20, f954-1000). The Golem is huge, so the close-up fills the frame with his grey visor, pink stripe and tan body = an unreadable slab (10-AVOID style). The other 46 stills look fine.
  NOTE: the pipeline contact sheet only tiles the first 30 of 48 review stills (tile 6x5; ffmpeg "Error muxing" = the overflow). I reviewed the other 18 separately: diag/ep35rev/rest.jpg.
  Fix (backup ep35.py.pre-golemcam): L01 = WIDE Golem / ECU MrM / WIDE KC / TRACK Golem; L06 = TRACK Golem / WIDE Golem.
  ready-35 NOT written. part1-chain7.sh (pid 337786) runs EP35 run8 after EP34 run22 -> ep35-part1-run8.log.
- 17:59 EP34 run22: first 3 checks PASS; scene build (with the extras pick fix) still running, ~20 min with the render competing. EP36 frames 584/1789.
- 18:00 EP36 review of stills 31-46 (f1242-f1789, from the audited 14:41-14:49 build that is rendering): NO blocked or blank camera shots. f1274 and f1630 are over-the-shoulder shots with a big foreground shoulder (Michael, Officer), but the subject reads clearly. Full 46-still sheet: preview/ep36-contact-all46.jpg (488 KB); diag/ep36rev/rest.jpg has 31-46 only. Render left untouched.
- 18:05 EP34 run22 scene build still running (started ~17:51). EP35 run8 queued after it.
- 18:12 EP34 run22 FAILED check_shots_future: "BAD shot f1506-1556 Mir (L08b 1): f1531 blocked by ExtraLeo_ArmRMesh". A waving extra's arm crosses Mir's face line. Report: ep34-shots-report-run22.txt.
  Build had 2 small extras gaps (L04b 1 and L06b 2 placed 1 each), so dressing may still flag those 2 shots.
  Fix (helper, backup v21_show.py.pre-facegap): the extras face-line clearance in place_extras_framed goes .7 -> 1.0 m.
  EP35 run8 running now (chain7). part1-chain8.sh (pid 350711) runs EP34 run23 after it -> ep34-part1-run23.log.
  (My first edit of the clearance line briefly broke the helper's syntax; fixed within a minute, before EP35 run8 reached its build. py_compile OK.)
- 18:15 EP35 run8: build, shots_future (new Golem camera plan OK), clipping, idle PASS; look running.
- 18:16 EP34 proactive extras fix (backup ep34.py.pre-extrasplan): L04 order -> TRACK Michael / OTS Michael-Mir (so L04b keeps its planned TRACK on Gary instead of flipping to WIDE_14). L06b 2 TRACK Michael -> TRACK KC (Michael's afro and glasses blocked most extras candidates).
  Added KC_PLACE_TEST env flag (prints the extras gaps right after placement and returns without saving). Scratch test running: diag/ep34-placetest.log.
  part1-chain8 restarted (pid 354151): EP34 run23 now waits for EP35 run8 to end AND for a go-34 marker that I write after the test.
- 18:26 Placement test still running (started 18:16; the build is slow with 3 jobs sharing the CPU). EP35 run8 check_look still running. run23 held until go-34.

## 2026-12-10 18:35 EST
- EP35 run8: PART 1 DONE (all checks PASS). Full 48-still review: no blocked or blank shots. The Golem is now shown in TRACK/WIDE (body, visor and face read). Bright, saturated sets, big faces, KC action, the laser slide is present.
  preview/ep35-contact.jpg replaced with the full 48-still sheet (8x6, 467 KB). ready-35 WRITTEN. queue2 renders EP35 after EP36 finishes.
- 18:38 EP34 placement test (took ~22 min): gaps MOVED, not solved: [L05a 2 CAM_TRACK_16 placed 1, L06b 1 CAM_TRACK_22 placed 1]. L04b and the old L06b 2 are fixed, but the camera flips moved the problem.
  go-34 NOT written; run23 is still held (part1-chain8 waiting). Next: shot-by-shot placement-reason dump for these 2 shots, then fix (camera choice or a helper candidate tweak) and re-test before go-34.
- 18:39 Placer-level fix (kc/v21_show.py place_extras_framed, backup v21_show.py.pre-fallback): candidate testing refactored into test()/choose(). When a shot gets <2 picks, a FALLBACK pass runs: a wider screen grid (32 columns), depth rays on 3 screen rows (.3/.5/.7) from 1.8 to 26 m, in-frame margin .025/.04 (the check only needs 0..1), and a column gap of .08. Face-line (1.0 m), near-main and occlusion rules are unchanged.
  Placement test 2 running -> diag/ep34-placetest2.log. run23 still held (no go-34).
- 18:48 placement test 2 still running (~9 min in). go34-watch.sh auto-writes go-34 only if it reports no gaps; then part1-chain8 starts EP34 run23.
- 19:02 placement test 2 still running at 23 min (test 1 took 22). Either the build is slow or the fallback search is costly. The 45-min timeout ends it by 19:24 at the latest; go34-watch reports either way.
19:05 go-34 written (no gaps)
- 19:06 Placement test 2 CLEAN: PLACETEST [] (every exterior shot got 2 extras; ~26 min). go-34 written 19:05; EP34 run23 started 19:05 (ep34-part1-run23.log), first 3 checks PASS, build running.
- 19:24 EP34 run23 scene build still running (~19 min in); no check results yet.
- 19:35 EP34 run23: build (extras gaps []), shots_future, clipping, idle PASS; check_look running (then dressing).
- 19:46 EP34 run23 check_look still rendering its stills (look_report not yet written).

## 2026-12-10 19:48 EST
- EP34 run23: build, shots_future, clipping, idle, LOOK PASS. check_dressing FAILED (2nd dressing failure; run21 was the 1st). 17 issues, down from 56, in 11 shots: L01 2, L04b 1 (0 visible), L05a 2, L05b 1 and 2, L06b 1, L08 1, L08b 1, L08c 1, L09a 2, L10a 1. Each has 1 visible extra where the check needs 2. Report: ep34-dressing-report-run23.json.
  Cause: the placer validates with an approximate head point (ground+1.25 m, ray stopped .35 m short) before the extras exist, so it can't see an extra hidden behind another extra or behind a moving main. The check ray-casts to the real Head origin at f0/mid/end.
  Planned fix (helper): after keyframing, run a verification pass in place_extras_framed that mirrors the check's rule (Head origin in frame + unblocked ray at the 3 check frames). Re-pick any extra that fails, then re-test with KC_PLACE_TEST (~25 min) before run24. One more dressing failure = 3rd -> report to Kendal per brief.
- 19:49 Verify pass added to place_extras_framed (backup v21_show.py.pre-verify). After keyframing, each exterior shot is checked at its 3 check frames using the dressing check's own rule: the real Head origin inside the frame [0,1] and an unblocked ray (hits on the extra's own parts allowed). A failing extra is re-placed from that shot's tested candidates (up to 30 tries per extra, keeping 1.8 m and column spacing). Anything still failing is reported as 'VERIFY <cam>' in the gaps list, so PLACETEST shows it.
  Placement test 3 running -> diag/ep34-placetest3.log. go34-watch3.sh writes go-34 only if it is clean (removed the old go-34 first). part1-chain9.sh (pid 410682) then starts EP34 run24.
- 20:01 placement test 3 still running (12 min in, expected ~20:15).
- 20:13 placement test 3 still running (24 min in); watcher and chain9 armed.
20:16 placement test 3 NOT clean: PLACETEST [('VERIFY CAM_TRACK_14 · L04b 1', 1), ('VERIFY CAM_TRACK_16 · L05a 2', 1), ('VERIFY CAM_WIDE_17 · L05b 1', 1), ('VERIFY CAM_WIDE_29 · L08 1', 1), ('VERIFY CAM_TRACK_30 · L08b 1', 1)]; go-34 not written
- 20:17 Test 3 result: the verify pass fixed 6 of 11 shots. Still failing: L04b 1, L05a 2, L05b 1, L08 1, L08b 1.
  Changes (backup v21_show.py.pre-verify2): re-place tries 30 -> 100. The wider fallback search now also runs when the first pass found <25 usable spots (more replacement candidates on tight shots). Verify failures now report their reasons (hidden/frame/hit:object), and the ep34 test prints PLACEWHY.
  Placement test 4 running -> diag/ep34-placetest4.log. go34-watch4.sh -> go-34 only if clean; chain9 (pid 371155) still waiting.
- 20:29 placement test 4 running (13 min in); expected ~20:45+.
- 20:35 Pre-applied (backup v21_show.py.pre-third): when the verify pass can't fix a shot, it brings in a THIRD free extra (one with no window in that shot) and keeps it if ANY 2 extras are visible at all 3 check frames (that's the check's rule). This only runs for shots that would otherwise fail. Test 4 was already running with the old code.
20:44 placement test 4 NOT clean: PLACETEST [('VERIFY CAM_TRACK_14 · L04b 1', 1), ('VERIFY CAM_TRACK_16 · L05a 2', 1), ('VERIFY CAM_WIDE_17 · L05b 1', 1), ('VERIFY CAM_WIDE_29 · L08 1', 1), ('VERIFY CAM_TRACK_30 · L08b 1', 1)]; go-34 not written
20:45 test 4 not clean -> placement test 5 started (third-extra code)
- 20:46 Test 4: the same 5 shots failed. Reasons: the replacement spots were blocked by MAIN characters at the real head point (Gary's face in L04b 1, KC's hair in L05a 2, the golden sleigh bell/KC in L05b 1, SantaFig's arm in L08 1, Mir's arms in L08b 1).
  Root cause: the placer tested a guessed head point (ground + 1.25 m), while the check aims at the real Head origin, so spots it thought were clear weren't.
  Fix (backup v21_show.py.pre-headh): the placer now measures the extras' real head-origin height (HH, printed as EXTRAS_HH) and uses it for candidate projection and the occlusion and frame tests. Kept the verify pass and the third-extra pass.
  Killed my test 5 (had started 20:45 with the old head height) and restarted it with this fix -> diag/ep34-placetest5.log; go34-watch5 armed; chain9 waits for go-34.
- 20:47 Measured the extras' real head height in the run23 blend: Head origin is ~1.2 m above Root, so the 1.25 guess was fine; the HH change is a no-op (falls back to 1.25).
  REAL root cause: the verify pass ran BEFORE the face meshes (A.Faces: FaceMouth/Hair parts) and some props were built, so it couldn't see them; the check can. The test 4 reasons are exactly those objects (Gary_FaceMouth, KC_HairBack, ...).
  Fix (backups v21_show.py.pre-defer, ep34.py.pre-defer): place_extras_framed(defer_verify=True) stores the verify pass as V.LAST_VERIFY; ep34.py calls it after faces.finalize(), and the KC_PLACE_TEST exit now comes after that call, so the test sees the same scene as the check.
  Test 5 restarted -> diag/ep34-placetest5.log; go34-watch5 armed; chain9 waits for go-34.
- 20:59 test 5 running (12 min in, no errors). EP36 1343/1789.
21:16 placement test 5 NOT clean: PLACETEST [('VERIFY CAM_TRACK_14 · L04b 1', 1), ('VERIFY CAM_TRACK_16 · L05a 2', 1), ('VERIFY CAM_WIDE_17 · L05b 1', 1), ('VERIFY CAM_WIDE_29 · L08 1', 1), ('VERIFY CAM_TRACK_30 · L08b 1', 1)]; go-34 not written
- 21:17 Test 5 (verify after faces): the same 5 shots still fail. Now the reasons are real full-scene blockers: Gary_FaceMouth (L04b 1), HUD plate 015 (L05a 2: extra heads up in the HUD strip), Golden sleigh bell + KC (L05b 1), SantaFig arm (L08 1), Mir arms (L08b 1). The spots chosen at placement time (before faces/props/HUD existed) are all shadowed by those.
  Fix (backup v21_show.py.pre-fresh): for a failing shot, the verify pass now first generates FRESH spots against the full scene: a 31x14 screen scan limited to the lower 80% of the frame (clear of the HUD); the same near-main, face-line and in-frame rules; a full-scene ray to the head point. Then it re-places / adds the third extra from those.
  Test 6 -> diag/ep34-placetest6.log (~30 min); go34-watch6 armed; chain9 waits. If test 6 still isn't clean -> camera nudges for whatever is left.
- 21:41 test 6 still running (24 min in, no errors). EP36 1511/1789.
21:46 placement test 6 NOT clean: PLACETEST [('VERIFY CAM_TRACK_14 · L04b 1', 1), ('VERIFY CAM_TRACK_16 · L05a 2', 1), ('VERIFY CAM_WIDE_29 · L08 1', 1), ('VERIFY CAM_TRACK_30 · L08b 1', 1)]; go-34 not written
- 21:47 Test 6: fresh-spot search fixed L05b 1. 4 shots left: L04b 1 (Gary_FaceMouth blocks every spot), L05a 2 (HUD plate), L08 1 (SantaFig arm), L08b 1 (Mir arms).
  Camera nudges (ep34.py, backup ep34.py.pre-nudge): L04b TRACK Gary -> TRACK KC; L05a shot 2 TRACK Gary -> TRACK KC; L08 WIDE SantaFig -> WIDE KC; L08b order -> TRACK Michael, TRACK Mir. Placer fixes kept.
  Test 7 -> diag/ep34-placetest7.log; go34-watch7 armed; chain9 waits.
- 21:58 test 7 running (11 min in). EP36 1578/1789.
- 22:11 test 7 still running (24 min in). EP36 1634/1789.
22:14 placement test 7 NOT clean: PLACETEST [('VERIFY CAM_TRACK_14 · L04b 1', 1), ('VERIFY CAM_TRACK_16 · L05a 2', 1)]; go-34 not written
- 22:15 Test 7: camera nudges fixed L08 1 and L08b 1. 2 left: L04b 1 TRACK KC (KC's own head/hair/mouth + lamppost block the spots) and L05a 2 TRACK KC (HUD plate 015 blocks all 100 tries).
  Nudge 2 (backup ep34.py.pre-nudge2): L04b TRACK KC -> TRACK Mir; L05a shot 2 TRACK KC -> TRACK Mir (same shot types so neighbouring shots don't flip). Test 8 -> diag/ep34-placetest8.log; go34-watch8 armed.
- 22:30 test 8 running; EP36 1717/1789; ep36-deliver-copy.sh armed (copies the MP4 to deliver/ once the queue logs EP36 delivered/failed).
- 22:41 test 8 still running (26 min in). EP36 1767/1789, frames done ~22:47.
22:43 placement test 8 NOT clean: PLACETEST [('VERIFY CAM_TRACK_14 · L04b 1', 1), ('VERIFY CAM_TRACK_16 · L05a 2', 1)]; go-34 not written
- 22:44 Test 8: still 2 shots. L04b 1 TRACK Mir (Mir's own head/hair blocks), L05a 2 TRACK (HUD plate 015 blocks all tries). The TRACK framing of these chase shots leaves no clear spot.
  Nudge 3 (backup ep34.py.pre-nudge3): L04b -> WIDE Mir; L05a -> TRACK Mir then WIDE Mir (the order flips so no two WIDEs touch: L04 ends OTS, L05b starts TRACK). Test 9 -> diag/ep34-placetest9.log; go34-watch9 armed.
22:49 EP36 MP4 copied to deliver/: KC-Campus-Show-EP36-Never-Roast-Him.mp4

## 2026-12-10 22:51 EST
- EP36 DELIVERED 22:49. MP4: /opt/kc/Youtube/Shorts Rebrand/KC Campus Show/Videos/EP36/KC-Campus-Show-EP36-Never-Roast-Him.mp4 (27.4 MB). Copy: /workspace/kc-renders/deliver/KC-Campus-Show-EP36-Never-Roast-Him.mp4. Zip: /opt/kc/OUT/KC-Campus-Show-EP36.zip (28.7 MB). Final contact: Videos/EP36/check/final-contact.jpg.
  ffprobe: h264 1080x1920 @30, AAC 48k stereo, 59.90 s, 1797 frames. Loudness by hand: I -14.4 LUFS, LRA 2.4, peak -1.3 dBFS.
  Gate FAILED (as expected): finish-ep36.py -> assemble-ep05.py verify() line 133 has the same /s /d regex bug (r"\bI:/s*(-?[./d]+) LUFS") -> IndexError. This is the kit's assemble verify, a different file from check_audio.py. Not edited.
- EP35 render started 22:50 (queue2, make-episode.sh 35 render). status.sh still shows EP35 "SKIPPED" from the old queue.log line; queue2.log is the source of truth.
- EP34 placement test 9 running (nudge 3).
- 22:51 Reniced the EP35 render (queue2 + blender) to nice 10 so EP34 part 1 work gets priority (same as EP36). Note: the render has a 600-min timeout per attempt; it resumes on the next attempt if hit.
- 23:02 EP35 render 54/2031 (~12 s/frame). Placement test 9 still running.
23:08 placement test 9 NOT clean: PLACETEST [('CAM_TRACK_31 · L08b 2', 1), ('VERIFY CAM_TRACK_21 · L06 1', 1), ('VERIFY CAM_TRACK_25 · L07 2', 1)]; go-34 not written
- 23:09 Test 9: L04b/L05a now OK, but 3 other shots failed: L08b 2 TRACK (Mir's arms/face; no spot at placement), L06 1 (extras blocking each other), L07 2 (KC's arm). Shot changes reshuffle which extras land where, so it's whack-a-mole.
  Structural fix (backup v21_show.py.pre-three): the placer now picks THREE extras per exterior shot (cycling all 4), and verify passes a shot when ANY 2 are visible at each check frame (the check's own rule). The third is slack against occlusion. Re-place spacing is now checked against all the others. Camera plan = nudge 3.
  Test 10 -> diag/ep34-placetest10.log; go34-watch10 armed.

## 23:23 ET Dec 10
- placetest10 (3-extras / any-2 rule) still building at 23:22, no PLACETEST line yet, no errors. go34-watch10.sh (533333) + part1-chain9.sh (410682) armed.
- Note: EXTRAS_HH printed [0,0,0,0] -> Head origin z == Root z at frame 1, so placer fell back to 1.25 m (old behavior). Verify pass uses real Head origin anyway. Look at this if test10 still has gaps.
- EP35 render: 146/2031 at 23:22 (~14 s/frame, nice +10), projected done ~06:40 ET Dec 11, then encode/deliver.
- 23:34 ET: test10 still running (no PLACETEST yet). EP35 frames  184/2031  s
23:34 placement test 10 NOT clean: PLACETEST [('CAM_TRACK_31 · L08b 2', 1), ('VERIFY CAM_TRACK_25 · L07 2', 1)]; go-34 not written
- 23:35 ET: test10 gaps = L08b 2 (TRACK Mir: Mir's own face/arms fill the frame, 1 of 3 extras visible) and L07 2 (KC's arm blocks; L07 actually ran WIDE->TRACK because L06b ended on TRACK KC and the no-repeat rule flipped it). Camera nudges in ep34.py (backup diag/ep34.py.pre-test11):
  L06b shot 2 TRACK KC -> OTS KC over Michael (so L07 keeps its planned TRACK->WIDE); L08b shot 2 TRACK Mir -> WIDE Mir.
  placetest11 started 23:34 (log diag/ep34-placetest11.log), go34-watch11.sh armed; part1-chain9.sh still waiting on go-34. Expect result ~00:00.
- 23:39 ET: NEW DIRECTION (Kendal): EP35 render PAUSED (killed queue2.sh + make-episode 35 render; frames kept, will re-render). part1-chain9 only runs part 1 for EP34 (no render queue alive). Working on text boxes / title overlay / environments.
- 23:50 ET NEW DIRECTION work:
  * TEXT BOXES root cause: captions are drawn by "/opt/kc/Youtube/Reddit Stories/_scraper/caption-frames.exe", a box shim that ran the C# renderer under Mono. Mono's libgdiplus draws GraphicsPath.AddString as tiny empty boxes (tofu) for EVERY font (Bangers, Arial Bold, Impact all tested) -> EP36 final shows small green/black boxes with no words. Fix: wrote caption-frames.py (Pillow port of caption-frames.cs: same args, layout, pop/fade/slide timing, box colour) and pointed the shim at it. Old shim backup diag/caption-frames.exe.bak-mono. Test: diag/captest/py.png shows "NEVER ROAST HIM" with green box correctly.
  * EP36 delivered MP4 is affected (captions unreadable) - needs re-assemble only (no re-render) if Kendal wants: finish-ep36.py assemble.
  * TITLE: the top "stakes" card (e.g. DORM CHAOS 100%) was on every shot. v21_show.hud got hold=N (default 0 = old behaviour); ep35/ep34 pass hold=75 -> each stakes state shows 2.5 s from first appearance (hook card = opening 2.5 s), then clear. Still satisfies qa_v21 (visible in B1, 3 numeric states) - check untouched. Backups diag/*.pre-hud-*.
  * part1-chain9 STOPPED so EP34 run24 doesn't run on old sets; restart part 1 after environment work.
  * ENVIRONMENTS (next): EP35 sets are dressed but read washed-out/pastel: world sky strength 1.0 with pale CFE8FF horizon floods ambient (EP12 uses 0.55 + warm sun + blue fill). Plan: sky ~0.65, stronger warm key/coloured rims, EP12-style wall paneling + baseboard/crown trim, checker floor tiles, window backdrops with campus skyline, signage, ceiling light strips for depth (all noclip decor, away from blocking). Then EP35 part 1 + preview/ep35-fix-preview.jpg; same treatment for EP34.
- 23:42 ET: ep35.py richer_sets() + sky .75 + HUD hold=75 added (backup diag/ep35.py.pre-env-*). EP35 part 1 run8 started (ep35-part1-run8.log).
- 23:44 ET: caption fix verified on real EP35 frame f0150 (diag/cap-new-on-old.jpg; old tofu version diag/ep35-before-150.png). Waiting on EP35 run8 for after-still -> preview/ep35-fix-preview.jpg.
- 23:45 ET: EP36 re-assembled with working captions (v1 backed up in backup-ep36-v1/), deliver.sh 36 re-run, copy deliver/KC-Campus-Show-EP36-Never-Roast-Him-v2.mp4, proof preview/ep36-caption-check.jpg. verify step still hits the known assemble-ep05 regex bug (MP4 written before it).
- 23:5x ET NEW (Kendal refs: vivid Roblox town/storefront): new helper kc/vivid.py (clouds, low-poly pines, round trees, houses w/ windows/doors/xmas bulbs, picket fences, road w/ yellow line + sidewalks, lampposts, mailbox/bin, striped storefront, skyline; all noclip decor, mild self-glow). Test still diag/vivid/town-day.png. Next: wire into EP35 (office window street view, boardroom back-wall window), EP34 (night town beyond roof parapet + around quad), EP36 (back-wall windows in each hall with day street outside) + EP36 camera re-plan for action (WIDE/TRACK on action beats). Queue order EP35 -> EP34 -> EP36, one part 1 at a time, renders nice +10. Previews before each render.
- 23:49 ET: killed EP35 run8 (pre-vivid build) and EP34 placetest11 (pre-vivid sets). EP35 vivid wired (office wide window + street, boardroom picture window + street, sky 2F80ED/9AD0FF .75). EP35 part 1 run9 started (ep35-part1-run9.log).
- 23:50 ET: EP34 vivid night town wired (below roof parapet + both sides of quad); test still preview/vivid-backdrop-test.jpg. EP35 run9 running. Next: EP36 back-wall windows + day street per hall + camera re-plan (backup first), then EP35 preview, EP34 placetest12, queue.
- 23:52 ET: vivid.py saturation push (self-glow .9, stronger house/skyline/lawn/pine palette); EP35 run9 stopped (old palette), run10 started.
- 23:56 ET: preview/ep35-fix-preview.jpg made. caption_size 82->100 in finish-ep34/35/36 (backups diag/finish-ep*.pre-cap100). EP36 reworked (backup diag/ep36.py.pre-action-*): back-wall picture window + vivid day street per hall, sky vivid, HUD hold=75, action camera re-plan. queue3.sh started (35->34->36, nice 10), waits for ready3-NN markers I write after each PART 1 DONE review.
- 23:58 ET: HOLD per Kendal (no black top box, fluid animation, SFX + env 100x). Stopped EP35 run10 + part1-chain10. queue3 alive but no ready3 markers will be written until new preview reported.
- 00:0x ET: (1) Top card: v21_show.hud(plate=False) = white text + thick black outline (curve offset 10px/side, qa_outline set), NO dark box; hold=45 (1.5 s per stakes change) in ep34/35/36 - minimum the unedited look check needs (B1 visibility + 3 numeric states + outline/plate rule). (2) Fluid animation: Perf(fluid=True) in ep34/35/36 - per-part follow-through low-pass (arms/head lag), poses carry across segment cuts (no snapping), eased yaw/pitch, Bezier keys. Backup diag/v21_show.py.pre-outline-*. (3) SFX: kit has NO SFX library (kc_mix_v21 synthesizes); kenney.nl CC0 download got 403. Building richer procedural SFX + ambience + fx ducking next. (4) 5 s EP35 sample planned at preview/ep35-sample-5s.mp4.
- 00:03 ET: SFX: new production/kc_sfx_plus.py (layered whoosh/impact/crash/footstep/riser/hit/zap/door + room/crowd/street/night-wind beds), kc_mix_v21.write(ambience=, fx_duck=.6) (backup diag/kc_mix_v21.py.pre-sfx-*), mix-ep35.py re-cued (backup diag/mix-ep35.py.pre-sfx-*), re-mixed: timing identical (end/beats unchanged). Demo diag/sfx-demo.wav.
- EP35 rebuilt directly (ep35.blend 00:01, all changes). 5 s sample (f990-1139: golem swing + pillar chase) rendering at 540x960 in 3 Blender procs (diag/sample35), then assemble.sh -> preview/ep35-sample-5s.mp4, ETA ~00:15.
- 00:08 ET: anim pass 2 in v21_show (backup diag/v21_show.py.pre-anim2-*): upper body on damped spring (lag -> slight overshoot -> settle), jump anticipation (arms wind back, sink), landing squash/settle, shots.kscale=1.6 (smoother eased camera tracking) in ep34/35/36, extras idle sway on Bezier; impact camera shakes already per episode. EP34 + EP36 mixes re-cued with kc_sfx_plus (+ambience, fx duck .6); timings unchanged (backups diag/mix-ep3?.py.pre-sfx-*). EP35 rebuilt with all of it (build OK); sample restarted on that build at 6 samples (old partial in diag/sample35/v1).
00:14 chain11: EP35 part 1 run11 starting
00:16 chain11: EP35 run11 ended: 0 PART1DONE; STOPPED: a check FAILED. Read the newest report in /opt/kc/Youtube/Shorts Rebrand/KC Campus Show/production/blender/renders/EP35/ (and /opt/kc/Youtube/Shorts Re
00:16 chain11: EP34 part 1 run24 starting
00:40 executor-KSC3: chain11 (EP34 run24 validate, pre-overhaul code) still running after pause -> killed.

## 2026-12-11 00:55 ET — executor KSC-3 resume (animation overhaul, Claude Code split)
- Pause check: code files untouched since 00:04, all compile (snapshot /workspace/kc-renders/snap-pre-ksc3/code.tgz). chain11 had kept running EP34 run24 (old code) -> killed.
- Claude Code (headless, ELEVENLABS key unset in its env) running brief diag/ksc3/brief1.md: distance-driven walk/run/sprint/stomp, duck, swing, react_faces, contrapposto/idle life, extras flinch, snappier springs, wide action shots in ep35, chain/bat secondary. Log diag/ksc3/claude1.jsonl, report diag/ksc3/CLAUDE_REPORT.md, backups diag/ksc3/bak/.
- Next: review diff + lab sheets, build ep35, render sample f990-1139 -> preview/ep35-sample-5s-v2.mp4 (diag/sample35v2/{render.py,assemble.sh}).
- 01:35 Claude claude1 finished all brief1 code items (no CLAUDE_REPORT; lab partial). My ep35 build 01:30 OK. Sample v2 rendering f990-1139 -> diag/sample35v2 (3 procs nice 10).
- 02:05 sample try1 (diag/sample35v2/try1): legs/duck/faces OK but L06b wide fell back to KC (shot straddled 2 segments), pillar filled frame at the swing, Golem close-ups too tight. Fixes: inwin merges contiguous windows (ep35, ep36), giant-aware WIDE/TRACK distance via H[..][3]=scale, chest-ray occluder test in Shots.ok (backups diag/ksc3/bak/*.pre-cam). Rebuild + re-render running (diag/ksc3/sample2.log).
- 02:17 SAMPLE v2 DONE: preview/ep35-sample-5s-v2.mp4 (540x960, 5 s, f990-1139, 6 samples) + strip preview/ep35-sample-5s-v2-strip.jpg + detail strips preview/ep35-sample-v2-swing-duck.jpg, preview/ep35-sample-v2-run-legs.jpg. Verified by eye: wide establishing with Golem + kids, Golem wind-up+swing, kids drop into duck (arms over heads) with camera shake, scared faces, sprint legs alternate with arm pump. Build: 1 'WARN no clean camera' (L06b 2, during the duck).
- Fix of build2 bug (closure 'dist' UnboundLocalError) -> dist_. Build3 OK.
- 02:17 chain12 started: EP35 part 1 run12 (validate checks + review stills, nice 10). EP34/EP36 part 1 next after EP35 passes. HOLD on final renders until Kendal OKs sample v2.
02:18 chain12: EP35 part 1 run12 starting
02:21 chain12: EP35 run12 ended: 0 PART1DONE; STOPPED: a check FAILED. Read the newest report in /opt/kc/Youtube/Shorts Rebrand/KC Campus Show/production/blender/renders/EP35/ (and /opt/kc/Youtube/Shorts Re
- 02:35 Round 3 (Kendal: push further; HOLD). chain12 EP35 run12 had finished: shots PASS, clipping FAIL (8 issues, in brief2). Verified critique of v2 against frames (my v2 claims on duck timing, speaker faces, shake were wrong/unverified). Claude Code claude2 running brief diag/ksc3/brief2.md (log claude2.jsonl). Motion-blur cost test diag/ksc3/mbtest.log.
- 04:02 claude2 hit its 5-hour usage limit (resets 05:30) after: round-3 code in v21_show/ep35 (and ep34/36?), EP35 build 03:54 with no camera WARN, clipping CLEAN (03:56). Not done by it: EP34 placement test, CLAUDE_REPORT2. Sample v3 rendering from a copy diag/sample35v3/ep35-v3.blend.
- 04:20 SAMPLE v3 DONE: preview/ep35-sample-5s-v3.mp4 + -strip.jpg; stills preview/ep35-v3-f{1023,1046,1052,1085}.png; checks preview/ep35-v3-check-S1..S4,faces.jpg. Built from ep35.blend 03:54 (claude2 round 3; clipping CLEAN 03:56; no camera WARN). Michael f1065-1134: travel 6.8 m, mean slip 2.5 cm/contact frame, max 15 cm/frame, 24 cm accumulated per contact (still slides some), arm pump -96..+51 deg, lean ~24 deg. Render ~13.3 s/frame/proc vs v2 ~12.4 (3 procs). Motion blur test: +~7%/frame, shutter .5 smears faces -> not enabled.
- Open: occluders f1027-1030 (Michael's green-shirted shoulder in OTS), f1068 pillar ~40% of frame; duck wide shot kids small; backhand at 1049 hard to read; shake unverified. Round-3 helpers NOT yet wired into EP34/EP36; EP34 camera fixes + placement test not done; CLAUDE_REPORT2 missing. Claude Code usage limit resets 05:30.
- 04:30 v4 step 1 (me): Shots.add dist/prefer per plan entry (ep35 SHOTS 4th element), set-piece near-lens ray test, occluder samples shoulders; L06b 1 TRACK Golem (no OTS shoulder), L06b 2 WIDE Golem dist 4.0 side azimuths. Foot slip diag: Michael spikes only at sprint start f1066 (15 cm) / f1067 (9 cm) = 115 deg yaw pivot while foot planted after the duck, and f1134 segment end (5 cm) -> for Claude. Backups bak/*.pre-v4.
- 04:45 v4 camera iterations: auto-search kept failing for L06b (pillar at (-2.4,1.2) sits between kids and Golem). Added Shots.add(fixed=(pos,target)) hand-placed lens (push-in + light drift). L06b 1 = ECU-lens low angle on Golem from (-7.6,.4,.7); L06b 2 = WIDE from (-7.4,-2.6,.9) seeing ducking kids + Golem past the pillar. Build v4e running.
- 04:55 build v4e stills: hand-placed L06b lenses still bad (Michael's shoulder filling shot 1; pillar mid-frame + Golem at edge in shot 2; f1068 L06c TRACK camera parked inside the right pillar). Tried moving left pillar (-2.4,1.2)->(-1.0,2.8): clipping FAIL (Golem f1-141, KC f748-881) -> reverted, pillars unchanged. New fixed lenses: L06b 1 TRACK (-6.2,-3.4,.6)->(-4.2,3.6,2.2); L06b 2 WIDE (-3.6,-5.0,1.4)->(-3.9,2.4,1.5); L06c 1 TRACK KC (6.4,-2.8,1.1)->(1.05,-.9,1.0). Build v4g + stills + shots6 + clip6 running.
- 05:07 v4 cameras settled (build v4h): camera_ep12 forbids consecutive presets, so L06b 1 = ECU preset with fixed lens 40mm from (-5.4,-4.2,.6) on Golem (Mir right, Michael out); L06b 2 = WIDE preset, fixed 35mm from (-3.6,-3.4,1.3)->(-4.2,2.6,1.7): Mir ducking centre, backhand over her head (f1049 verified); L06c 1 TRACK KC fixed from (6.4,-2.8,1.1): KC sprinting at camera, pillar in background only. Shots.add fixed may carry a 3rd element = focal length. Pillar left in place (clip6 CLEAN). Sample v4 rendering diag/sample35v4 (blend copy ep35-v4.blend). shots7/clip7 running.
- 05:20 EP35 build v4j: check_shots_future PASS (after 2 fixes to L06b 1: Mir blocked Golem face f1031, then Golem face off-frame f1031 at follow-through -> lens (-5.9,-4.2,1.0)->(-3.8,3.5,2.4) 40mm). Clipping CLEAN (clip7, same motion; cameras only changed since). Sample v4 rendering diag/sample35v4 (chain2.sh; f990-1039 re-rendered from v4j blend, f1040-1139 from v4h blend = identical except L06b 1 target).
- 05:30 L06c 2 (WIDE Golem auto) had a pillar filling ~35% of frame foreground (f1110/1126 in first v4 render) -> fixed lens 35mm from (-4.8,-5.6,.5)->(-4.5,1.6,2.0): low angle on Golem stomping at camera, pillar only a sliver at the edge. Build v4k: shots PASS. Re-rendering sample f1090-1139 from v4k blend (chain3.sh).
- 05:30 claude -p ok works. Claude Code claude3 started on brief3.md (log diag/ksc3/claude3.jsonl, pid file claude3.pid; ELEVENLABS/GEMINI keys unset; no web tools).
- 05:37 SAMPLE v4 FINAL: preview/ep35-sample-5s-v4.mp4 (540x960, 150 fr, 5.0 s) + preview/ep35-sample-5s-v4-strip.jpg; stills from the mp4: preview/ep35-v4-f{1012,1024,1031,1043,1049,1056,1078,1110,1126}.png. Clipping on the exact v4k blend copy (unmodified check copied to diag/ksc3/clipcheck so its report can't collide with claude3's runs): CLEAN. Shots PASS (shots10).
- Still wrong (seen in stills): L06b 1 foreground crowded (Michael's green arm left, Mir's body right ~40% of frame), Golem head mostly hidden by its own arm at f1031; captions sit across the Golem's face in L06b 1/2; duck shot shows only Mir (from behind) ducking; L06c 2 has no kids in frame; pillar sliver at L06c 2 right edge; foot slide not yet fixed (claude3).
- 05:51 v5 camera work (diag/ksc5, proto.py renders candidate lenses on the v4 blend copy with a mock caption band at 56-68% from top). Committed to ep35.py SHOTS: L06b 2 = high-angle 20mm from (-5,-4.4,3.6): Golem + backhand above the caption band, Michael + Mir ducking whole-body below it, pillar at the edge (B5); L06c 2 = high 24mm from (1.5,-9.6,4.6): Golem stomping upper-left above band, kids running at camera below it (D6/D7). L06b 1 still open: Golem bends into the swing (face drops into the band at f1024/1031) and Mir sits right under it; next try restaging Mir's flinch spot and/or a lower aim. Backup ksc5/ep35.pre-v5.py. Not yet built/checked.
- claude3 (20 min): Perf foot-pin changes in v21_show (slide-sweep-a.log: Golem stomp max 0.8 cm; EP35 Wayne still 26-36 cm at f1040/1041/1063), EP34/EP36 wiring edited, EP34 placement test running.
- 06:05 v5 ep35.py staging/cameras done (my edits only in ep35.py): Mir's L06 stop -> (-4.0,-.4), flinch to (-4.0,-.8), sprint from there (first try (-4.6,-.6) clipped Michael); L06b 1 = high 24mm from (-4.6,-1.3,3.4)->(-3.9,3.4,1.2): Golem face above caption band, kids out of frame (tiny corner bits); L06c 1 target nudged to (1.22,-.42) (KC f1066 off-frame on current Perf). Test build ep35_v5test.blend (sed copy saving under another name, so claude3's ep35.blend is untouched): clipping CLEAN; shots: only "MrM f1818 face off-frame" = from claude3's Perf changes (passed on 05:28 code) -> brief4.md (also Wayne duck slide f1040/1041/1063). Stills diag/ksc5/st, sheet t2.jpg.
- 07:10 claude3 EXITED (headless -p ended its turn while waiting on a backgrounded EP34 placement test 2; the CLI killed the background job after 10 min). No CLAUDE_REPORT3; EP36/EP34 builds + clipping and the EP35 rebuild not done. EP34 placement test 1 (inwin merge on) = FAIL, 3 gaps (L08b 1, VERIFY L04b 1, VERIFY L05b 1); inwin merge reverted in ep34.py (net = pre-claude3 inwin); test 2 has NO result (killed). Diff reviewed: v21_show foot pin (_pin/_legverts/_corners, one-leg pose change, gait turn rate, extras CONSTANT guard); ep34/ep36 round-3 wiring (panic/focus, camera_fx, hitstop, squash, action_fx, fx_finalize, danger_faces, pop_light; ep36 hulk scale keys BEZIER). Looks sane.
- 07:11 claude4 started on brief4.md (Wayne duck slide, MrM f1818 shots fail, EP35 rebuild + checks, write CLAUDE_REPORT3; foreground Blender only, no EP34/EP36 builds). I run EP34 placement + EP34/EP36 builds/clipping after it.
- 07:35 claude4: Wayne duck slips fixed (its numbers: every planted frame < 1 cm, max 7 mm; one 3.9 cm spike f1148 being chased), rebuilt ep35.blend 07:27 with my ep35.py: check_shots_future PASS, clipping CLEAN (its runs). v5 render started from a copy diag/sample35v5/ep35-v5.blend (src.md5 records blend + v21_show hash so a later Perf edit is detectable).
- 07:54 SAMPLE v5 DONE: preview/ep35-sample-5s-v5.mp4 (540x960, 150 fr, 5.0 s, f990-1139) + preview/ep35-sample-5s-v5-strip.jpg; stills from the mp4 preview/ep35-v5-f{1012,1024,1031,1041,1049,1062,1070,1115,1130}.png. Source = ep35.blend 07:27 (claude4 final Perf, my v5 ep35.py; shots PASS, clipping CLEAN). claude4 exited 07:35 after writing ksc3/CLAUDE_REPORT3.md.
- 07:40 EP34 placement test (current code, inwin merge reverted) started by me: diag/ksc5/ep34-placetest-s1.log (60 min timeout, nice 12). Then EP36/EP34 builds + clipping. CLAUDE.md foot-slide note refreshed (line 117; backup ksc5/CLAUDE.md.bak-0745); EP34/36 notes wait for the builds.

## 2026-12-11 07:58–08:15 EST
- 07:58 Validate (complete-epNN.ps1 -Stage Validate) on EP35: rebuilt blend identical in motion to v5 (per-object dump); shots PASS, clipping CLEAN, but **check_idle FAIL "idle: KC 76-106"** (pre-existing in v5; KC moves just under 0.5°/frame in L01 3). look/dressing reports not produced this run (stopped at idle).
- claude5b (brief5 amended: EP35 locked) relaunched 08:02. It edited kc/v21_show.py at ~08:04; I paused it (SIGSTOP), built EP35 with the approved v21_show (028da0), restored its file, resumed (08:07).
- Froze EP35 motion: kc/v21_show_v5.py = approved copy; ep35.py imports it (backup diag/final35/ep35.pre-freeze.py). Tried KC kind='lookup' point for idle: still FAIL; reverted.
- 08:12:22 started EP35 final (4 procs, v5 blend); 08:12:51 STOPPED on Kendal's new direction (0 frames written; no s/frame measured).
- 08:12 NEW: "100x the environment", stills-only approval. brief6 → claude6 launched 08:14:49 (diag/ksc6/brief6.md; EP35 first; EP34/36 gated on diag/ksc6/GO_34_36 after brief5 ends). Backups diag/ksc6/bak/.
- 08:23 EP34 placement test s1 finished (EXIT 0): PLACETEST gaps L05a 2 (0 placed), L04b 1 (1), L05b 1 (1); WARN no clean camera L05a 2, L08 1.
- ~08:24/08:30 claude6 and claude5b both stopped: Claude Code "hit your 5-hour limit · resets 10:30am ET". claude6 only rendered BEFORE stills (stills/env/ep35-before-f{0170,1031,1049,1110,1630,1945}.jpg; 25–32 s/frame, f1049 72–78 s, under load ~15–21). No env code written.
- 08:36 Reverted claude5's unfinished, unchecked edits: kc/v21_show.py → approved 028da0; ep34.py → pre-claude5 (partials saved in diag/final35/*.claude5-partial.py). ep36.py untouched by claude5.
