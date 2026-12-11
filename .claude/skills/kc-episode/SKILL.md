---
name: kc-episode
description: Step-by-step checklist for making a new KC Campus Show episode (EP34 and later, e.g. "make EP37 from this script") at the approved EP35-v5 quality bar - script, voices, mix, scene build, stills/shots/clipping checks, 5 s sample, and (only after Kendal approves) the final render. Use whenever asked to make, continue, fix or re-render a KC Campus Show episode.
---
# kc-episode: make episode N

Details, exact commands, the quality bar, the hard rules and the lessons learned are in `CLAUDE.md` at the KC Campus Show folder (auto-loaded). Read it first, then follow this list.
`SHOW="/opt/kc/Youtube/Shorts Rebrand/KC Campus Show"`, `B=$SHOW/production/blender`. Replace NN with the two-digit number (>= 34).

## Hard rules (repeat before you start; full list in CLAUDE.md)
Never upload to YouTube. Never touch EP01-EP33. No spending beyond ElevenLabs voice characters (no ElevenLabs sound effects). Never see/print/use ELEVENLABS_API_KEY
(run with keys unset; you cannot make voices, ask Kendal/the supervisor to run make-episode step 1). Never edit a check to pass it; never claim a check you did not run.
No final full-quality render until the episode's 5 s sample matches the approved EP35 v5 standard AND Kendal approves it. Render on the box (nice +10), not on his laptop. Do not edit existing files other workers are using without a backup.

## The standard to match (approved by Kendal, Dec 11 2026: "PERFECT")
Reference: `/workspace/kc-renders/preview/ep35-sample-5s-v5.mp4` and stills `/workspace/kc-renders/preview/ep35-v5-f*.png` (open at least f1031, f1049, f1115 before you start and again before you send your sample).
v5 camera/staging checklist (details in CLAUDE.md): threat/speaker faces above the caption band (about 56-68% from the top); no two consecutive presets; fixed hand-placed lenses on stunt beats
(`fixed=((x,y,z),(tx,ty,tz)[,focal])`, high-angle whole-body); move characters, never set pieces; no foreground arms/pillars; no empty-floor halves; several kids reacting and visibly chased; foot plant < 1 cm.

## Checklist
1. **Confirm inputs.** Kendal's script text (keep his words), reference images if any (`$SHOW/Videos/EPNN/ref-from-kendal/`). Target 60-68 s, more action than old episodes, no two-parter, KC solves it, hook in line 1 with no names.
2. **Start the files:** `bash /opt/kc/new-episode.sh NN "slug"`. Save the script as `$SHOW/Scripts/epNN_<slug>_KC.md` (layout of `ep35_hall_director_fired_KC.md`: table + `## Voice sheet`). List every script change.
3. **Voices:** write `Audio/EPNN/sources.json` + `story-gate.json`. Voices are made by `bash /opt/kc/make-episode.sh NN` (needs the key, which you do not have). Ask for it; do not retry on 401/quota.
4. **Mix + captions:** edit `production/mix-epNN.py` (model `mix-ep35.py`: beats, sections, SFX with `kc_sfx_plus` X.*, ambience, hush before the reveal, `fx_duck=.6`). Run `py production/mix-epNN.py`, then `py production/captions-epNN.py`.
   Check `Audio/EPNN/timeline.json`: runtime 60-68 s, beat gaps <= 13 s, REHOOK at 0:25-0:35.
5. **Scene:** `cp .claude/skills/kc-episode/epNN_template.py production/blender/epNN.py`, replace `@NN@`, then write sets (vivid town, layered backgrounds), cast, blocking (wide action, whole bodies, no foot slide),
   SHOTS plan (no repeated preset; fixed lenses on stunts), effects, HUD (`hold=45, plate=False`), faces, `qa_v21` meta. Look at `ep35.py` for the working examples.
6. **Build:** `cd "$B" && timeout 60m nice -n 10 blender -b --factory-startup --gpu-backend opengl -P epNN.py > /workspace/kc-renders/epNN-build.log 2>&1`. Read `renders/EPNN/build.log` and the log (no traceback, `extras gaps []`, no `WARN no clean camera`).
7. **Stills:** `blender -b epNN.blend --gpu-backend opengl -P review_epNN.py -- stills <frames>` (or `-- review`). Open the images. Fix pillars/shoulders in front, faces off frame, captions on faces, washed-out light.
8. **Checks (read each report; fix the episode, never the check):** shots (`check_shots_future.py`, must end PASS), clipping (`check_clipping.py -- 1`, CLEAN, run from a private copy), idle, look, dressing. Or `bash /opt/kc/make-episode.sh NN` to run lint, pacing, story and all of them in order.
   Same check failing 3 times: stop and report it. After any camera change re-run shots; after any motion/staging change re-run clipping.
9. **5 s sample** of the hardest action. It must match v5: put your stills next to the v5 stills and fix every difference you can see first. Render it: copy the blend, render 150 frames with `sample-render.py` (3 procs, nice), assemble with `sample-assemble.sh NN F0 vK`, extract stills with ffmpeg and open them.
   Report honestly what is still wrong, plus the foot-plant measurement. Send Kendal the mp4 + stills only when it matches v5. **STOP and wait for his OK.**
10. **After approval only:** edit `finish-epNN.py` (TITLE, FONT/COLOR, caption_size=100, cover words, honest report text), then `bash /opt/kc/make-episode.sh NN render` (resumable), look at the cover, feed200 cover and `check/final-contact.jpg`,
    loudness about -14 LUFS (measure by hand if the known regex typo stops the audio gate), `bash /opt/kc/deliver.sh NN`. Do not upload.
11. **Report** (REPORT block in `/opt/kc/GROK - START HERE.md`): length, loudness, font/colour, hook, script changes, checks run (with paths) vs not run, what you looked at, what you could not check.
    Append a dated entry to `/workspace/kc-renders/PROGRESS.md`.

## Files in this skill folder
- `epNN_template.py`: new scene file skeleton (derived from `ep35.py` structure; compiles; TODO markers).
- `sample-render.py`, `sample-assemble.sh`: 5 s preview helpers (derived from `/workspace/kc-renders/diag/sample35v4/`).
