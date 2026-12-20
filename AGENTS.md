# AGENTS.md: KC Campus Show - how to make an episode at the APPROVED EP35-v5 quality bar

(Tool-neutral standard for any AI coding/agent tool: Codex, Claude, Gemini, Grok, ChatGPT agents. `CLAUDE.md` has the same content for Claude Code. If the two ever differ, the newer file wins and Kendal's latest message beats both.)

Read `CODEX_QUALITY_MEMORY.md` for Kendal's later EP38+ decisions and the visual review of the five most recent completed episodes. Its later user decisions supersede older HUD and sample instructions below.

Kendal's channel is @kcstorymode. Series: KC Campus Show (Roblox-style Blender YouTube Shorts). Kendal approved the EP35 v5 sample as THE standard ("PERFECT", Dec 11 2026); every new
episode must match it. For a step-by-step checklist read `.claude/skills/kc-episode/SKILL.md` (plain markdown; any agent can follow it).
Paths: `SHOW="/opt/kc/Youtube/Shorts Rebrand/KC Campus Show"` (quote it, it has spaces), `P=$SHOW/production`, `B=$SHOW/production/blender`.
Work/preview dir on the box: `/workspace/kc-renders/` (see `PROGRESS.md` there). Kit docs: `/opt/kc/GROK - START HERE.md` (the full pipeline).
Only the kit's `py` (wrapper for `/opt/kc/Youtube/_voice-lab/.venv/bin/python`) has numpy/scipy. `blender` (5.3.1) and `pwsh` are on PATH.

## APPROVED STANDARD (Dec 11 2026): EP35 v5
Kendal called the v5 sample "PERFECT". It is the bar every episode is judged against.
- Reference video: `/workspace/kc-renders/preview/ep35-sample-5s-v5.mp4` (540x960, 5 s, frames 990-1139; strip `preview/ep35-sample-5s-v5-strip.jpg`).
  Stills (open them!): `/workspace/kc-renders/preview/ep35-v5-f{1012,1024,1031,1041,1049,1062,1070,1115,1130}.png`. Rendered from the 07:27 ET build of `ep35.blend`.
- What v5 got right (copy it): faces stay ABOVE the caption band; no foreground arms/pillars blocking the action; high-angle whole-body shots on stunt beats from hand-placed
  fixed lenses (`ep35.py` SHOTS L06b / L06c); several kids visibly reacting in the duck; kids visibly chased by the Golem; foot plant < 1 cm (kids <= 0.7 cm, Golem 1.0 cm; `diag/ksc3/CLAUDE_REPORT3.md`);
  shots check PASS and clipping CLEAN on that build (idle/look/dressing were not recorded for it).
- RULE: any new episode must match v5 before a full render. Make the 5 s sample of its hardest action, compare its stills with the v5 stills below, and only send it to Kendal when it is as good.
  A full render needs both a matching sample AND Kendal's OK on that sample.
### v5 camera/staging checklist (run on every stunt/action shot, with real stills)
1. Caption band: the lower-middle band is about 56-68% from the top of the frame (caption box is 1080x480 overlaid at y~950 of 1920). The Golem/threat face and every speaking face stay ABOVE it; kids/feet can sit below.
2. No two consecutive identical presets (`Coverage` raises). Plan the whole line's preset order first; a flip moves the problem to the next shot, so re-run shots + dressing after any plan change.
3. Stunt beats use FIXED hand-placed lenses: `fixed=((x,y,z),(tx,ty,tz)[,focal_mm])` in the SHOTS tuple. v5 examples: L06b 1 = ECU preset, 24mm from (-4.6,-1.3,3.4)->(-3.9,3.4,1.2); L06b 2 = WIDE, 20mm high from (-5.0,-4.4,3.6); L06c 2 = WIDE, 24mm high from (1.5,-9.6,4.6).
   Prototype lenses on a copy of the blend with a mock caption band, render a still, look, then commit.
4. Move CHARACTERS, not set pieces: pillars/solids stay put (moving one broke clipping). Re-stage a kid's flinch/stop spot instead (v5 moved Mir's stop to (-4.0,-.4) and flinch to (-4.0,-.8)); re-run clipping after any staging change.
5. Whole bodies on action: wide/tracking/high-angle, the obstacle (pillar) only a sliver at the frame edge, never a shoulder/arm in the foreground, never the camera inside geometry.
6. No empty-floor halves: do not leave half the frame as bare checker floor; put kids, set dressing or the threat in it.
7. Reactions: several extras/kids visibly duck and flinch together; the chased kids run toward/away from camera so the chase reads.
8. Verify in this order: shots check PASS -> clipping CLEAN (private copy) -> foot-plant measurement -> 5 s sample -> open the stills and describe only what you saw.

## HARD RULES (never break; Kendal's words win over this file)
1. NEVER upload to YouTube. Nothing is posted anywhere; you only produce files.
2. NEVER touch EP01-EP33 (finished, locked). Only EP34+ files. `new-episode.sh` refuses < 34.
3. NEVER spend money beyond ElevenLabs voice characters. No ElevenLabs sound effects (needs Kendal's yes), no paid APIs, no downloads/installs.
4. NEVER see, print, echo or use `ELEVENLABS_API_KEY` (or `GEMINI_API_KEY`). Never run `env`, `printenv`, `set`, never read `.env`/rc files.
   Start your agent process with those keys unset (e.g. `env -u ELEVENLABS_API_KEY -u GEMINI_API_KEY <your-agent-cli> ...`). So you cannot make voices; the voice step
   (make-episode step 1) is run by Kendal/the supervisor. Voices already made are never paid for twice. If a 401/quota error shows, stop and tell Kendal.
5. NEVER edit a check to make it pass (`check_*.py`, `qa/*`, `qa_v21.py`, `v21_core.py`, thresholds). Fix the EPISODE (staging, camera, motion).
   The same check failing 3 times after real fixes: stop, save its report, tell Kendal what you tried.
6. NEVER say you checked something you did not run. Report each check as run/not run, with the report path. Do not claim you saw an image you did not open.
7. HOLD: no final full-quality render (`make-episode.sh NN render`, 1080x1920 frame batches) until the episode's 5 s sample matches the v5 standard AND Kendal approves that sample.
8. Laptop limit: Kendal's Surface Laptop 7 overheats/crashes on long renders (a Short takes it about a day). Render on the box, `nice -n 10`, never on the laptop.
9. Never print or repeat secrets; no network use in your own episode work (only what `make-episode.sh` itself does, e.g. tag research). Keep one Blender process at a time per job and always prefix `timeout 20m`
   (build 60m); other workers share the box and any agent usage limit.
10. Shared helpers (`kc/v21_show.py`, `kc/vivid.py`, `kc_mix_v21.py`, `kc_sfx_plus.py`) may be edited by others right now: copy to
    `/workspace/kc-renders/diag/<task>/bak/<name>.pre-<tag>` before editing, re-read before you edit, keep `python3 -m py_compile` clean.
    Do NOT edit shared `kc/rig.py`, `kc/anim.py`, `kc/camera_ep12.py`, `run-blender.ps1`, `make-episode.sh`, `complete-epNN.ps1`, `review_*`, or any ep01-ep33 file.
    Known kit bug, left unedited on purpose (Kendal was asked, no answer): the `/s` `/d` regex typo in `qa/check_audio.py` and `assemble-ep05.py` line 133.
    It makes the audio gate / verify step fail AFTER the MP4 is written; measure loudness by hand (ebur128) and report it. Do not "fix" it unasked.

## Quality bar (every episode; measure, don't assume)
- 1080x1920, 30 fps, 60-68 s (about 200+ WPM, a new beat <= 13 s, line 1 = spectacle hook with no cast names, KC solves it, <= 3 s final button, loop ending).
- More action than the older episodes: a stunt every few seconds, whole bodies visible on action beats.
- Captions: size 100 (`caption_size=100` in `finish-epNN.py`), Bungee-style bold font with a gold highlight box on the active word (EP35: Bungee `#FFB703`),
  always readable, never covering a face. The kit asks for a new font + colour per episode (log it in `/opt/kc/FONT-LOG.md`); ask Kendal if unsure.
- NO black box at the top. The stakes label is plain white text with a thick black outline, 1.5 s per change:
  `V.hud(scene, coll(...), cov.shots, HUD, B, END, hold=45, plate=False)` (45 frames per stakes state; the check needs >= 3 numeric states, visible in B1).
- Vivid, layered, saturated backgrounds, never washed-out: sky + clouds, houses, storefronts, trees, lampposts, fences, road, skyline
  (`kc/vivid.py`; `V.sky(scene, '2F80ED', '9AD0FF', .75)`; windows/picture windows onto a town; checker floors, wainscot, trim, pendant lamps, rim lights).
  Night episodes stay night but readable (rim lights). Compare with `/opt/kc/reference/01-MATCH-THIS-EP12-whole-episode.jpg`, avoid `10-AVOID-*`.
- Fluid full-body animation: `V.Perf(scene, fluid=True)`; legs follow distance travelled (NO foot slide: < 1 cm per planted frame), wind-up -> smear -> follow-through
  on swings, squash and stretch (`V.squash`), hit-stop (`V.hitstop(cast, impact_frames, 3)`), camera shake (`V.camera_fx` + `shakes`), dust/debris/spark FX (`V.action_fx`, `V.fx_finalize`).
- Faces: scared/danger faces on action beats (`V.react_faces`, `V.danger_faces(... panic=WINDOWS)`), extras that react/flinch. Everyone keeps moving (idle check: nothing still > 30 frames).
- Cameras: wide and tracking shots that show whole bodies on action; NO foreground clutter (pillars, a shoulder or arm filling the frame, a camera inside a pillar);
  speaker/subject face in frame and unblocked; caption zone (lower middle) not on a face. No shot > 2.5 s (hook shots <= 1.5 s), >= 4 face-fill ECUs.
- Kept Santa (Gary) face: in EP34 `faces.expr('Gary', ..., eyes=2, mouth=8)` and SantaFig eyes=2. Do not override it. Golem/Hulk/Officer faces are also fixed (`skip=` lists).
- Sound: synthesized only (`production/kc_sfx_plus.py`): whoosh before every swing/throw/slide, impact/crash on hits, stomp footsteps, riser/stinger on reveals, ambience beds, fx ducking `fx_duck=.6`, a 0.3-0.6 s hush before the biggest reveal.

## Pipeline, end to end
All steps are also driven by `bash /opt/kc/make-episode.sh NN` (part 1) / `... NN render` (part 2); it stops with a clear message at each human step. Re-run after each fix.
1. Start: `bash /opt/kc/new-episode.sh NN "slug"` copies EP33's files to `mix-epNN.py, captions-epNN.py, finish-epNN.py, blender/epNN.py, blender/review_epNN.py,
   check_epNN_shots.py, episode-qa-epNN.json`, makes `Audio/EPNN/`, `Videos/EPNN/`, `renders/EPNN/`, `story-gate.json.TODO`. Then replace the copied EP33 story in them. Better: start `epNN.py` from the template in the skill folder (derived from ep35.py).
2. Script: `$SHOW/Scripts/epNN_<slug>_KC.md` in the layout of `ep35_hall_director_fired_KC.md`: header (word count, seconds), table `| ID | Set | Speaker | Line | Delivery | Action |`,
   then `## Voice sheet` (`L01 KC (VO): ...`). Keep Kendal's words; list every change. IDs like L01, L06b, L08c are used everywhere (blocking, SHOTS, beats).
3. Voices: `Audio/EPNN/sources.json` (shape: `Audio/EP33-example/sources.json`; settings table in START HERE; Mir is written `Meer`). All ElevenLabs "Adam" takes.
   Done by make-episode step 1 (`py production/tts-elevenlabs.py`) and step 2 (`production/cut-lines.py`). `Audio/EPNN/story-gate.json` (real line IDs: climax, plant, payoff, `kc_solves`).
4. Mix + timeline: `production/mix-epNN.py` (model: `mix-ep35.py`): `K.script_rows`, `K.lock(rows, AUD, gaps)`, named `beats` dict (B0_HOOK, B1_STAKES, REHOOK 0:25-0:35, IMPACT_*, SMASH...),
   music `sections`, `fx` cues with `kc_sfx_plus` (X.whoosh/impact/crash/footstep/riser/hit/zap/door; X.bed ambience), then
   `K.write(EP, AUD, rows, waves, end, beats, sections, fx, reveal_beat=, impact_beats=[...], hush_line=, ambience=, fx_duck=.6)`.
   Run `py production/mix-epNN.py` -> `Audio/EPNN/timeline.json` (lines f0/f1/speaker/file, beats, end) + `EPNN-mix.wav`. Then `py production/captions-epNN.py` -> `captions-timings.tsv`, `captions.srt`.
   Beat gaps <= 13 s, no dead air > 18 frames between lines, 200+ WPM. Pacing/lint/story checks read these.
5. Scene `production/blender/epNN.py` (structure below). Build (writes `epNN.blend` + `renders/EPNN/build.log`, ~2-10 min):
   `cd "$B" && timeout 60m nice -n 10 blender -b --factory-startup --gpu-backend opengl -P epNN.py > /workspace/kc-renders/epNN-build.log 2>&1`
   Read build.log: it must show `extras gaps []` (exterior episodes) and no `WARN no clean camera`.
6. Stills check (LOOK at them; a passing check does not mean it looks right). Pick frames in each stunt/new set. Either:
   `cd "$B" && timeout 20m nice -n 10 blender -b epNN.blend --gpu-backend opengl -P review_epNN.py -- stills 1031 1049 1110` -> `renders/EPNN/stills/fNNNN.jpg`, or
   `review_epNN.py -- review` for one still per shot (`renders/EPNN/review/`). Use the Read tool on the images. Look for: pillar/shoulder in foreground, face off frame,
   caption on face, empty sets, washed-out colour, camera inside geometry, small unreadable wide shots.
7. Checks (each: `cd "$B" && timeout 20m nice -n 10 blender -b epNN.blend --gpu-backend opengl -P <script> [-- args] > log 2>&1`; read the report; fix the episode):
   - shots: `-P check_shots_future.py` -> `renders/EPNN/shots_report.txt`, must end `PASS`. Every shot: face in frame, unblocked, camera not inside solids.
   - clipping: `-P check_clipping.py -- 1` (every frame) -> `renders/clipping_report.txt` (shared path, it is overwritten by any other run!), must say `CLEAN: no intersections`.
     To avoid collisions copy the UNMODIFIED script to a private folder with a `renders/` subfolder and run it from there (done in `/workspace/kc-renders/diag/ksc3/clipcheck`).
   - idle `-P check_idle.py -- --v21`, look `-P check_look.py -- --v21` (bright, saturated, loop ending), dressing `-P check_dressing.py` (interiors: 8 props + 2 wall details per set; exteriors: 2 visible extra outfits per shot).
   - lint/pacing/story: `bash /opt/kc/make-episode.sh NN` runs all of them in order via `complete-epNN.ps1 -Stage Validate` and stops at the first failure. Report files in `renders/EPNN/`.
8. 5 s SAMPLE (for Kendal; at 540x960, 6 samples, preview only): choose 150 frames of the hardest action. Render with 3 parallel Blender procs on a COPY of the blend
   (`cp epNN.blend /workspace/kc-renders/diag/sampleNN/`) using `render.py` (sets `resolution_percentage=50`, `eevee.taa_render_samples=6`, loops `frame_set` + `render(write_still=True)`);
   `nice -n 10 timeout 60m blender -b <copy>.blend --gpu-backend opengl -P render.py -- 990 1040` etc. (~12-14 s/frame/proc). Then `assemble.sh F0` runs
   `caption-frames.py` (size 100) -> ffmpeg overlay + `Audio/EPNN/EPNN-mix.wav` (loudnorm I=-14) -> `/workspace/kc-renders/preview/epNN-sample-5s-vK.mp4`.
   Templates: `.claude/skills/kc-episode/sample-render.py`, `sample-assemble.sh` (derived from `/workspace/kc-renders/diag/sample35v4/`). Grab stills from the mp4 with ffmpeg and open them.
   Send Kendal the mp4 + stills + an honest list of what is still wrong. Version samples v1, v2... Wait for his OK.
9. After approval only: `bash /opt/kc/make-episode.sh NN render` (frame batches `review_epNN.py -- frames 1 END`, resumable; covers; `finish-epNN.py assemble`; encode + audio check;
   tag research). Before it, edit `finish-epNN.py`: `TITLE`, delete the picture_provenance line, `.blend` copy name, honest `source_script/decisions/review`, `FONT/COLOR`, cover words,
   `caption_size=100`. Expect ~12-14 s/frame on the box (EP35's 2031 frames were projected at ~8 h with one process, nice +10); do not rebuild the scene mid-render (the frame folder is keyed on the blend's sha256).
   Then `bash /opt/kc/deliver.sh NN` (zip in `/opt/kc/OUT/`). Look at cover, `-feed200` cover, `Videos/EPNN/check/final-contact.jpg`; want 1080x1920 30 fps, about -14 LUFS, LRA >= 3.
   Do not upload anywhere. Write `UPLOAD - EPNN <Title>.md` (3 title options, tags only from the tag research file).

## How an episode file works (`blender/epNN.py`; model: `ep35.py`, helpers in `kc/v21_show.py` imported as `V`)
- Header: `from kc import anim as A, rig`, `from kc import v21_show as V`, `from kc import vivid as VV`, `from kc.camera_ep12 import WIDE, ECU, TRACK, OTS`,
  `from ep12 import scene_audio`. `P = json.loads(Audio/EPNN/timeline.json)`, `END = P['end']`, `ROWS`, `B = P['beats']`, helper `at(line_id, t)` = frame at fraction t of a line, `nxt(line_id)`.
- Sets far apart on X (EP35: VX=0, OX=40, BX=80). One function per set that builds with `solid()/box()/cyl()/sphere()/color()/light()` and calls `tag(objs, set_id, role, prop_id)`
  (`role` = `dressing | wall_detail | wall_surface`). `solid` pieces clip-check; decor gets `o['noclip']=True`. `richer_sets()` adds panels/trim/skyline; `VV` adds the vivid town.
  Add 3-4 lights per set (key, fill, 1-2 coloured rims). Lamps/props stay OFF the action paths.
- Cast: `rig.CAST[...]`, `V.build_cast([...mains], EXTRAS)`, `V.handprop(actor, 'R', name, kind)`, `V.mark_actor`. A new character gets an outfit nobody else has. Extras need distinct outfits (`outfit=`).
- Blocking `blocking(cast)` returns segments `(f0, f1, set_id, {actor: move})`. Move kinds (Perf): stand lookup walk run sprint stomp stagger crouch duck dive prone sit sitslide jump land leap swing flinch
  (`kind, p0, p1, yaw, yaw1, pose={Part:(x,y,z)}, impact=, at=, up=, heavy=, h=, ground=`). Time segments to line IDs and beats. Give every actor motion in every segment.
- Perf: `perf = V.Perf(scene, fluid=True)`, `perf.panic = [(f0,f1)]` (scared acting + head turn to threat), loop `perf.run(cast[n], a, b, mv, speaking=..., seed=...)`, then `V.secondary`, `V.visibility`, `V.sample_heads`.
- Cameras: `shots = V.Shots(scene, cast, H, shakes=[(beat_frame, amplitude), ...])`, `shots.kscale = 1.6`. A `SHOTS = {line_id: [(STYLE, subject, listener_or_None[, opts])]}` plan; the loop
  splits each line into shots (cap 72 frames, 45 on L01), calls `shots.add(f0, f1, style, subject, ctx, listener, set_id, stunt=bool, prefer, dist, fixed)`.
  RULES: `camera_ep12.Coverage` raises "Two consecutive <preset> presets" so NEVER plan the same preset twice in a row (`Shots.add` auto-swaps ECU<->TRACK, WIDE->TRACK, OTS->ECU unless `fixed`);
  the shot's subject must be in a performance window (`inwin`); WIDE/TRACK on giants use scale automatically.
  Stunt beats: set `stunt=True` and, when the auto-search keeps failing, give a fixed hand-placed lens in `opts`: `fixed=((x,y,z), (tx,ty,tz)[, focal_mm])` (EP35 L06b/L06c). Test it with the shots check and a still.
- Effects: `effects(cast, c)` makes beacons/lasers/sparks/dust with `V.show_window(obj, [(f0,f1)], END)`; big impacts: `V.IMPACTS[:] = [...]`, `V.camera_fx(scene, cov, END, panic=(line ids), extra_shakes=[...], footfalls=perf.footfalls)`,
  `V.loop_to_opening(...)`, `V.hitstop(...)`, `V.squash(cast, perf)`, `V.action_fx(scene, coll, cast, perf, END, heavy=('Golem',))`, `V.fx_finalize(...)`, `V.pop_light(scene, [set centres])`.
- Extras: interior sets `V.place_extras(scene, cov.shots, cast, extras, SETS, H, END, None)`; exterior (EP34) `V.place_extras_framed(..., defer_verify=True)` then call `V.LAST_VERIFY()` AFTER `faces.finalize()` (see ep34.py ~468-486; `KC_PLACE_TEST=1` env flag = print extras gaps and exit without saving).
- Faces: `faces = A.Faces(...)`, `faces.expr(name, f0, f1, eyes=, mouth=)`, `faces.lipsync(name, wav, start)`, `V.react_faces`, `V.danger_faces`, `faces.finalize()`.
- End: `V.render_settings`, `V.sky`, `scene['qa_v21']=json(meta: spectacle_objects, sets, vehicles, buildings)`, `scene['episode']='EPNN'`, `scene['shots']=json(cov.shots)`, markers for `B`, `bpy.ops.file.pack_all()`, save `epNN.blend`.

## Lessons learned (from PROGRESS.md; all happened)
- Moving a pillar to clear a camera made the Golem/KC clip (clipping FAIL f1-141, f748-881). Pillars/solids stay put; move the CAMERA (fixed lens) instead. Re-run clipping after every motion/staging change, not after camera-only changes.
- Real motion blur is OFF: shutter 0.5 smeared faces and cost +7% per frame. Whoosh cards/smear frames give the blur look.
- The clipping report is a shared path: concurrent runs overwrite it. Use a private copy of the unmodified check.
- Auto camera search fails around pillars/crowds: shoulders (Michael's arm), another character's body, or a pillar filling 35-40% of frame. Use `fixed=` lenses, low angles with the obstacle at the edge, and always open the stills.
- A camera flip changes the next shot (no repeated preset) and can move extras problems elsewhere: re-run shots + dressing after every camera plan change.
- Dressing: extras must be seen at start/mid/end frames; the placer was fooled by guessed head heights, items placed before faces/props existed, extras behind extras, and the HUD plate. Fix: verify after `faces.finalize()`, 3 extras per shot (any 2 visible), screen-column gaps.
- Sets read washed-out when world sky strength is 1.0 with a pale horizon: use sky .75 (EP12 .55), warm key + coloured rims.
- Captions: the old Mono `caption-frames.exe` drew empty tofu boxes; the Pillow port `/opt/kc/Youtube/Reddit Stories/_scraper/caption-frames.py` is now used (old shim backup in `/workspace/kc-renders/diag/caption-frames.exe.bak-mono`). Check a real frame.
- The pipeline contact sheet only tiles the first 30 of 48 stills: review the rest separately. Golem close-ups (ECU on a huge actor) are an unreadable slab: use WIDE/TRACK.
- Do not over-claim: the v2 sample report overstated things (duck timing, faces, shake). Open the frames, then describe only what you saw. Shake, hit-stop and foot slide need a measurement or a frame, not an assumption.
- Foot slide (fixed Dec 11, `Perf._pin` in kc/v21_show.py): a planted foot stays put (root carries a small debt, paid back <= 7 mm/frame); turns pivot on the stance foot (hip twist <= 60 deg, the rest of a gait turn waits for the next step); the 2nd planted foot lifts if it would slide; `duck` hops 3 frames on the fold/unfold; a > 2 m root jump (set change) resets the spring. EP35 now measures <= 0.7 cm per planted frame (Golem 1.0 cm). Still open: EP34 KC/Mir/Michael f1323-1327 (11-16 cm), Gary f832/f995 (30-34 cm), EP36 Wayne f1-134/f598-810 (2-6 cm). Measure with `/workspace/kc-renders/diag/ksc3/measure_dbg.py` (built blend) or `pintest.py` (Perf-only sweep).
- `check_audio.py` regex typo makes part 2 stop after the MP4 is written; the queue ran steps 10-11 by hand. Check EP-level loudness manually: I about -14 LUFS, LRA >= 3.
- Agent usage limits are shared and capped (Claude Code: 5 h window): keep calls cheap and stop at a limit; do not retry in a loop. Do not render video inside an agent session; only builds, checks and stills.
- Two-parters are banned unless Kendal asks. Kendal's latest message wins over any file; ask the supervisor rather than guessing about money, uploads or EP01-EP33.
- v5 lessons: a first re-stage of Mir to (-4.6,-.6) clipped Michael (re-run clipping after every staging move). A shared Perf change made MrM spin ~165 deg at a set change and lose his face (shots FAIL f1818): re-run shots/clipping on every episode after a Perf edit.
  A headless one-shot agent run ends its turn while waiting on a backgrounded Blender job and the CLI kills the job (seen with `claude -p`): run Blender in the FOREGROUND with `timeout`.
  The EP34 extras `inwin` contiguous-window merge broke its placement test (3 gaps) and was reverted; do not carry an ep35 fix into EP34 without a placement test (`KC_PLACE_TEST=1`).
