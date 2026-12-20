# CODEX HANDOFF — KC Campus Show (you now make the episodes end to end)

> **Dec 8, 2026: also read `CODEX - Creative Standard v2 (Dec 2026).md` in this folder before the next episode.** It adds the new hook, pacing, length and look rules and four check scripts to build. Where it covers the same thing as this file (e.g. hook lines, runtime), it is newer and wins. Kendal's latest message still wins over both.

> **Dec 10, 2026: future episodes EP34 onward use `production/complete-epNN.ps1` and `production/episode-qa.example.json`.** Read `production/qa/V21-USAGE.txt` and its metadata contract before building. The v2.1 gates stop on missing evidence or FAIL; audio-only fixes use `-Stage Encode`. EP32, EP33 and existing deliverables stay untouched. Calibration is partial: see `production/qa/v21-calibration-report.txt` for the EP12/EP32 measurements and the reference requirements that cannot all pass together. Do not claim full calibration or waive a failed gate.

> **Dec 10, 2026 (Claude): Caldie's hair fixed** in `production/blender/kc/acting_ep18.py` (Kendal asked). The old flattened cap let a ring of scalp and the head's pale top edge show; it is now a full cap + back piece with raised braid rows, and slightly thicker braids. It applies to every future build that uses `build_cast()`. Finished episodes are untouched.

Current agent handoff, November 22, 2026. Read [the shared production guide](<Agent Instructions/SEND-TO-ALL-FOUR-AGENTS.md>), [file locations and new episode setup](<Agent Instructions/FILE-PATHS-AND-NEW-EPISODES.md>), and the matching role prompt before using the historical procedure below. The shared guide records EP12/EP13, current voice manifests, actual command entry points, episode-specific script assumptions, and current timing and delivery preferences. Use available connectors and scoped execution permissions when evaluating the older setup section.

Written by Claude on 2026-11-14 after EP01-EP03 were finished. From EP04 on, **Codex makes each episode**:
script polish → voices → mix → captions → Blender build → checks → render → assembly → cover → upload package.
Kendal (the owner) approves and uploads. Gemini still pitches/writes the first draft of each script.

Read this whole file before starting. EP03 illustrates the original pipeline: `Scripts/ep03_the_fire_drill_KC.md`,
`production/mix-ep03.py`, `production/blender/ep03.py`, `production/blender/kc/sets_ep03.py`, `Videos/EP03/`.

---------------------------------------------------------------------------------------------------------------
## 0. Before you start (one-time setup Kendal must do)

1. **Run Codex with full access** in this folder (`codex --sandbox danger-full-access` or approve it when asked).
   The default workspace-write sandbox **cannot launch Blender** (it's a Microsoft Store app reached through a
   launcher alias) and can't reach the ElevenLabs API, and both are required.
2. **ElevenLabs key:** set a *user* environment variable `ELEVENLABS_API_KEY` (elevenlabs.io → profile → API keys;
   his Creator plan, ~161k characters/month; an episode uses ~1.5k). Without it, Kendal can make the takes on the
   ElevenLabs site himself (voice **Adam**) and drop them in `Audio/EPNN/adam/<Name>.mp3`.
3. **Free RAM:** close Roblox Studio and other heavy apps before rendering. Headless Blender crashes every few
   hundred frames on low RAM; the render loop below resumes automatically.

---------------------------------------------------------------------------------------------------------------
## 1. Deliverables per episode (all of these, every time)

In `Videos/EPNN/`:
- `KC-Campus-Show-EPNN-<Title-With-Dashes>.mp4`: 1080×1920, 30 fps, -14 LUFS, captions burned in,
  **the cover as the last 8 frames** (custom Shorts thumbnails are YPP-only).
- Starting with EP11, deliver one video export, the upload master with its cover tail.
- `cover/Short-cover.png` + `Short-cover-feed200.png` + at least one `alt-cover-*.png`.
- `EPNN <Title> - tag research.md` (real research, never invented tags).
- `UPLOAD - EPNN <Title>.md`: copy the format of `Videos/EP03/UPLOAD - EP03 The Fire Drill.md` (3 titles, description +
  3 hashtags, tags + where they came from, pinned comment, cover notes, caption font/colour).
Do **not** upload anything. Never re-edit a finished episode (EP01-EP03 are locked): "only moving forward".

---------------------------------------------------------------------------------------------------------------
## 2. Kendal's rules (every one of these came from his feedback; breaking one = redo)

**Current quality reference:** Kendal approved EP12, *The Snow Day*, as the standard for the rest of the series.
Use its finished master and `Videos/EP12/check/final-master-contact.jpg` to match the cast, voices, campus
detail, line-end cuts, action choreography, visible exits, prop contacts, captions, and mix. The Blender
build is `production/blender/ep12.py` and the render and delivery workflow is `production/complete-ep12.ps1`.
**Use a smooth, grain-free finish for EP08 and future episodes, including covers.** Check flat walls, skin,
and transparent edges at export size.
The EP06 assembly smooths render noise before the captions are composited.

**Story + voice**
- KC narrates in his normal first-person storytelling (present-tense VO lines between the dialogue). **No "in my
  world" talk.** Open on a hook line (the payoff teased), end on a snap-back button line.
- Everyone talks like **19-20-year-olds**: contractions, slang (bro, finna, nah, ayy, lowkey, say less). Never formal
  ("Class B housing violation"). He said: "we talk like we're old" — never again.
- **Mir is the jokester** (roasts Michael: "Relax, Urkel", "Back up, Urkel!"). **Wayne says "gang" a lot.**
  Michael is the rules/legal guy ("that's like a five thousand dollar fine") and always has his code book.
- Voices: **every character is ElevenLabs Adam. Give each RA a distinct high pitch.** **No accents.**
  Copy returning characters’ models, pitch settings, and tempos from the previous approved episode.
  KC = pitch ×1.45, tempo ×1.3255. Others via `target_hz` (median pitch): Mir 236 / tempo 1.25 (use model
  `eleven_v3` with `[excited]`/`[playful]` tags; his v2 takes came out flat), Michael 205 / 1.28, Wayne 158 / 1.36,
  Dean Vance 168 / 1.15, Toby ~250, Terry/Mr. M: pick so each is distinct (see `Audio/EP0x/sources.json`).
  Check the processed voices against each other and adjust an episode's pitch shift if two RAs land at the same pitch.

**Look**
- **Oakridge State is a college campus in a city.** Dress exterior backgrounds with campus buildings, trees,
  and paths, and let neighboring streets, storefronts, and the skyline show where the geography calls for them.
- Classic Roblox R6 bodies, cylinder heads with drawn face decals, clothes **painted on** the parts (no shells), sleeves
  cover the arms. Match the prior episodes (`production/blender/renders/lineup_ep03.png`).
- **Every character looks identical in every shot.** Never change an outfit between shots. Terry has black sleeves +
  red headband (so he's never mistaken for Mir); everyone except KC wears a truly different fit.
- KC: solid **black eyes**, gold chain hanging in an even U.
- **No clipping, ever.** Nobody passes into anybody or anything (walls, furniture, door slabs, props), in any frame.
- **No flashing/flickering surfaces.** (EP02's window flickered because its glass was flush with the wall:
  z-fighting. Always offset coplanar planes ≥ 5 mm.)
- **Doors open before anyone walks through them** (and close only after everyone is clear of the slab's swing arc).
- Use planted steps and eased turns. Keep the camera on an exit until the actor has walked clear of the frame.
- EP12 uses the spoken WAV ends as hard cuts. Use 1.5–2.5 second camera beats within longer lines. Move to the next blocking mark on the cut and save visible walking for dialogue, an entrance or exit that matters, or a physical gag.
- EP26 correction (December 7, 2026): Kendal flagged excessive idle standing/silence and object clipping. Never pad a runtime target with inactive holds. Check every frame for body, prop, furniture, floor and cast intersections; center spacing alone is insufficient. EP26 also includes his requested golem fight.
- **Held items stay in the hand until put down.** Never vanish, never two copies on screen. To hand off an object,
  keep separate copies (wall copy, hand copy, flying copy) and swap visibility on the exact contact frame.
- Camera: medium/wide like the Gneef Roblox references, never jammed against a body. Real, clean painted sets with trim.

**Captions + cover**
- 1-3 word pop-up captions with the sliding highlight box, centred at 62% height, none shorter than 0.45 s.
- **New font + new highlight colour every episode**, heavy even-stroke fonts only (EP03 tried Elephant: thin serifs
  vanished on bright walls). Used so far on this channel: Berlin Sans FB Demi (EP01, #9D2BFF), Bernard MT Condensed
  (EP02, #39D353), Cooper Black (EP03, #FF6A00). Also avoid Plot Combo's fonts if you can.
- Cover = "WOW" vibe: one huge lit subject + 2-3 huge words in the centre band, no flat white. Check the 200 px feed crop.

---------------------------------------------------------------------------------------------------------------
## 3. Folder map

```
KC Campus Show/
  GEMINI_HANDOFF.md        show bible + script format Gemini follows (cast, tone, rules)
  Scripts/RECURRING_CAST.md  cast notes
  Scripts/epNN_<slug>_KC.md  the FINAL script (table + "## Voice sheet" + sound + titles/cover)
  Audio/EPNN/              adam/*.mp3 raw takes, sources.json, L##_<Who>[_VO].wav lines, EPNN-mix.wav,
                           timeline.json (line times + beats), word-times.json, captions-timings.tsv, captions.srt
  production/              tts-elevenlabs.py, cut-lines.py, mix-epNN.py, captions-ep.py, assemble-ep.py
  production/blender/      run-blender.ps1, epNN.py (episode build), kc/ library, checkers, render scripts,
                           frames_epNN/ (rendered PNGs), renders/ (logs, stills, sheets, reports)
  Videos/EPNN/             deliverables
```

`production/blender/kc/` library:
- `util.py`: `box/cyl/sphere/plane/empty/coll`, `mat`, `emit_mat`, `fabric`.
- `rig.py`: `CAST` dict (KC, Mir, Michael, Wayne, Toby, Terry, MrM, Dean) and `build(name)`, which returns an actor.
  `a["Root"|"Torso"|"Head"|"ArmR"|"ArmL"|"LegR"|"LegL"]` and `a.hand("R")` (parent held props to it). New cast
  member = new CAST entry + a face style in `make_faces.py` + a line-up render (`lineup_ep03.py` pattern) checked first.
- `anim.py`:
  - Movement and poses: `t2f`, `key`, `POSES`, `pose`, `pose_to`, `place`, `walk`, `glide`, `turn`, `face_toward`, `door`, `hide`.
  - Material and light keys: `value_key`, `light_key`.
  - Faces: `Faces` (expressions + lipsync from the wavs + blinks).
  - Camera: `Camera.shot(f0, f1, pos, tgt, lens, ..., subject=, ots=)` and `Camera.shake`.
- Set and prop modules:
  - Sets: `sets.py` (+ `floor_mat`, `paint`, `area`, `point`, `world_and_render`) and `sets_ep02.py` / `sets_ep03.py` (examples).
  - Props: `props.py`, `props_ep02.py`, `props_ep03.py`.
  - Tags: every solid mesh gets `obj["solid"]=True`; glows, particles and floors get `obj["noclip"]=True`.

---------------------------------------------------------------------------------------------------------------
## 4. The pipeline (exact commands; `VPY` = the voice-lab python)

```
VPY = "C:\Users\kenda\Desktop\Side Hussle\Youtube\_voice-lab\.venv\Scripts\python.exe"   (numpy, soundfile, aligner)
py  = system Python 3.13 (Pillow; used for assembly, covers, tag research)
ffmpeg = C:/Users/kenda/AppData/Local/Programs/Stremio/ffmpeg.exe
```

**Step 1: Script.** Take Gemini's draft (Kendal gives you the path). Rework it into `Scripts/epNN_<slug>_KC.md`
following EP03's file exactly: KC hook VO, KC VO beats, slang pass, Mir roast, Wayne "gang", button line. Keep
the supplied dialogue and let the runtime follow the performances and action. The `## Voice sheet` lines must be `L01 KC (VO): ...` / `L04 Mir: ...` (two-word names
like `Dean Vance:` are fine). Show Kendal the script before voicing if anything big changed.

**Step 2: Voices.** Write `Audio/EPNN/sources.json` (one entry per character: all their lines joined, in order, plus
`file`, `pitch`/`target_hz`, `tempo`; copy EP03's). Then:
```
py production/tts-elevenlabs.py "Audio/EPNN/sources.json"            # raw Adam takes -> Audio/EPNN/adam/*.mp3
VPY production/cut-lines.py "Scripts/epNN_..._KC.md" "Audio/EPNN" "Audio/EPNN/sources.json"   # -> L##_*.wav
```
cut-lines reports any line it couldn't find; regenerate that character's take if so. Listen-check a couple.

**Step 3: Mix.** Copy `production/mix-ep03.py` → `mix-epNN.py`:
- Change `AUD`, the output name (**`EPNN-mix.wav`**; EP03's copy once wrote EP02-mix.wav by mistake), and `AFTER` (per-line extra gaps).
- Change the music sections and SFX for this story. All of it is synthesized with numpy; reuse the instruments and SFX already in the file.
- Change `beats` (named moments the animation syncs to).

Run `VPY production/mix-epNN.py`. It writes the mix + `timeline.json`.

**Step 4: Captions.** Add the episode to the `SCRIPT` map in `production/captions-ep.py`, then
`VPY production/captions-ep.py EPNN` → word-times.json, captions-timings.tsv, captions.srt.

**Step 5: Props (big new ones).** Write them in `kc/props_epNN.py` (same conventions as `props_ep03.py`: root
empty at floor centre, front faces -Y, moving parts as separate pivot children, names start with the prop name, no
readable text/logos). Render a test sheet (`props_ep03_sheet.py` pattern) and look at it.

**Step 6: Sets.** Write `kc/sets_epNN.py` (see `sets_ep03.py`). Put each set far apart (e.g. x=0 and x=30) so
off-screen sets can be hidden. Openings ≥ 1.6 m wide (R6 bodies are ~1.2 m wide with arms). No windows unless
needed, and if so, offset the view plane in front of the wall.

**Step 7: Build + animate.** Copy `production/blender/ep03.py` → `epNN.py`. Block every character position on paper
first (meters, front = -Y at yaw 0, `face_toward` gives yaw). Then:
```
cd production/blender
powershell -ExecutionPolicy Bypass -File run-blender.ps1 -Script epNN.py -TimeoutMin 20     # -> epNN.blend, log renders/epNN_build.log
```

**Step 8: Gates. Loop until all pass.**
```
powershell -ExecutionPolicy Bypass -File run-blender.ps1 -Blend epNN.blend -Script check_shots.py      # renders/shots_report.txt -> "0 shot(s) need fixing"
powershell -ExecutionPolicy Bypass -File run-blender.ps1 -Blend epNN.blend -Script check_clipping.py -Args "1"   # renders/clipping_report.txt -> "CLEAN: no intersections"
powershell -ExecutionPolicy Bypass -File run-blender.ps1 -Blend epNN.blend -Script render_stills.py -Args "f1,f2,..."   # renders/stills_epNN/
```
Then build a contact sheet of ~25 stills (one per shot) with Pillow and **look at it**. The checkers passed EP03
while the sheet still showed:
- cameras jammed against a body;
- a wide shot staring into an open door;
- the laptop and boss invisible;
- a weak framing.

Fix those and re-check. Use `check_clipping.py -Args "4"` while iterating and `"1"` (every frame) before the render.
Review continuous clips of walks, handoffs, and stunts at playback speed before locking the animation. Check foot
plants, the outgoing and incoming prop positions, and whether a character's motion carries across a doorway cut.

**Step 9: Render.** Resumable; retry loop because Blender crashes on low RAM (~4 s/frame at 720p, ~2-2.5 h):
```
for ($i=1; $i -le 40; $i++) { $n=@(Get-ChildItem frames_epNN -Filter f*.png -EA SilentlyContinue).Count; if ($n -ge <END>) {break}
  powershell -ExecutionPolicy Bypass -File run-blender.ps1 -Blend epNN.blend -Script render_frames.py -TimeoutMin 400 | Out-Null }
```
(see `renders/render_ep03_loop.ps1`). Check no frame is missing or truncated afterward.

**Step 10: Cover.**
1. Write `cover_epNN.py` (`cover_ep03.py` pattern: pose the hero moment at one frame, render 2 raw 1080×1920 angles to `renders/`).
2. Copy the raws into `Videos/EPNN/cover/raw-*.png`.
3. Composite the text:
   ```
   py "../Claude-Remake-Kit/Episodes/06-phone-predicts-future/production/make-cover.py" raw.png Short-cover.png "LINE ONE|LINE TWO" 0.69 "#HEX" gx gy "#GLOWHEX"
   ```
   (Run from `Shorts Rebrand/`, or use the full path.)
4. Check the `-feed200` crop. The subject must not be blocked by a character (EP03's first two cover tries were).

**Step 11: Assemble.**
1. Add the episode to `STYLE` (font path + colour) and `name` in `production/assemble-ep.py`.
2. For EP11 onward, assemble with `--upload-only`. Deliver the captioned MP4 with its cover tail and `render-report.json`.
3. Verify:
   - pull ~10 frames with ffmpeg into `Videos/EPNN/check/` and look at the captions at full res;
   - loudness: `ffmpeg -i ... -af ebur128 -f null -` should land at about -14 LUFS;
   - the last frame is the cover.

**Step 12: Tags + upload md.**
```
py "../Claude-Remake-Kit/Episodes/06-phone-predicts-future/production/tag-research.py" --name "EPNN <Title>" --out "Videos/EPNN" "roblox story" "<topic>" "<topic 2>" "college dorm roblox story" "roblox story funny"
```
Pick tags only from that file (autocomplete + ranking Shorts' tags). Series hashtags: `#robloxstory #robloxanimation
#robloxshorts` unless research finds better measured reach. Then write the UPLOAD md.

---------------------------------------------------------------------------------------------------------------
## 5. Blender gotchas (learned the hard way on EP01-EP03)

- **Visibility (`hide()`) keys are CONSTANT. An object's first key decides its state from frame 1.** If its first key is
  "hidden" at frame 900, it is hidden from frame 1. Always key the starting state at frame 1 for every hidden/shown
  object, and do the same for material Value nodes (e.g. EP03's laptop `Melt` showed the melt from frame 1).
- Camera shot end keys sit at `f1-1` (already handled in `Camera.shot`); shots must be listed in time order.
- Walks/turns need hold keys (handled in `walk`/`turn`) or characters drift between keys. Use `pose_to` (hold then
  ease) rather than raw `pose` for gestures.
- A torso lean (+X rotation) cancels part of an arm raise (absolute arm angle = arm + torso), so forward-arm poses
  while leaning go lower than you think. Check with the clipping audit.
- Two people walking the same path must be staggered ≥ 25 frames; route through a waypoint in the middle of a door.
- Walking down stairs: put feet on the line through the step nosings + offset, small leg swing (see `zf()` in ep03.py).
- Door slab: hinge at the slab's left edge; positive angle swings toward local +Y. Work out the world direction from
  the root rotation and check the swing arc is empty.
- Hide off-screen sets per shot range (`vis()` at the bottom of ep03.py) for render speed; never include objects whose
  visibility you key elsewhere (EP03 excludes the wall extinguisher).
- Elevated wide shots (camera z ≈ 2.3-2.7) clear foreground heads; vertical mediums need ~1.3 m at 20-24 mm.
- Fast render preset (already in ep03.py): no raytracing, no fast GI, 6 samples, one shadow-casting area light.
- `bpy` 5.x layered actions: fcurves are reached through layers/strips/channelbags (`anim.fcurves()` helper).

---------------------------------------------------------------------------------------------------------------
## 6. Working with Kendal

- He is brief and casual. When he says "make episode N" he means the **whole package** above.
- Ask before anything that costs money beyond ElevenLabs characters (vidIQ credits, paid generators), and before
  changing a locked look/voice choice.
- Keep usage lean: reuse ep03.py, mix-ep03.py and the kc/ library. Don't rebuild what exists.
- Report honestly: what passed, what you couldn't verify (e.g. you didn't listen to the audio), what's left.
- After each episode, add any new rule he gives to section 2 of this file so the next episode inherits it.
