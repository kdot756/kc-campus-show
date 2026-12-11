# CODEX — Creative Standard v2 (Dec 8, 2026)

**Read this after `CODEX_HANDOFF.md`.** That file still holds the pipeline, folder map, commands and every rule of Kendal's (no clipping, held items, doors, outfits, captions, the EP26 no-idle correction, never upload). This file adds:

1. The **new creative rules**, from a channel audit plus a study of the niche's top Shorts.
2. **Four check scripts** to build once, so the rules are measured instead of eyeballed.
3. **How every episode from now on** must pass those checks.

Full reasoning and data: `Channel Audit + Gameplan - Dec 2026.md` (same folder). The agent team gets the same rules in `Agent Instructions/AGENT PLAYBOOK - Creative Standard v2 (Dec 2026).md`. Rule numbers below match that playbook, so Codex, the agents and Kendal all use the same numbers.

Kendal's latest message always wins. If he asks for something that breaks a rule here, do what he asks and note it in the render report.

---

## 0. What the show is (don't lose this)
KC Campus Show is an **episodic sitcom with a recurring cast**, inspired by **Regular Show**. Each episode follows the same shape:
1. a boring RA duty;
2. a lazy shortcut;
3. supernatural chaos that escalates;
4. the Dean threatens their jobs;
5. an over-the-top climax;
6. a quick button.

These rules make that show easier for strangers to get into. They don't turn it into an anthology:
- **Cast:** keep every character's look, voice and core trait consistent. Names only stay out of line 1.
- **Every episode stands alone.** Callbacks are fine if they're funny cold.
- **The ending:** a ≤ 3 s button after the climax (twist, callback or loop). Never a generic tag, and never the same closer as the last episode.
- **The Dean's "You're fired"** threat belongs mid-episode as stakes, not as the default last line.
- **Take Regular Show's structure and energy only.** Never copy its characters, catchphrases, designs or plots.

## 1. Why (short)
- Campus episodes stall at ~1,000 views. 98% of viewers are new, so cast names in line 1 mean nothing to them.
- Only 66% choose to keep watching (target 75%). Average % viewed is 47% (target 70%).
- 1:06–1:10 episodes keep 66% watched; 1:15–1:31 keep 41%; 2:00+ keep 34%.
- The niche's long hits (Gneef, 2:30–2:57, 6–22M views) work only because they run 260–290 words a minute with a new beat every ~10–13 s. Recent KC episodes run 185–215 WPM. EP26's script is planned at ~159 (225 words / 85 s).
- The breakouts showed the monster huge in frame 1. The niche's one flop in the sample was its dark, murky video.

## 2. The rules Codex enforces

| # | Rule | Pass condition | Checked by |
|---|---|---|---|
| 1 | Spectacle in frame 1 | Frame 1 renders the episode's spectacle filling ≥ 1/3 of the frame | `frame0.png` + Kendal/visual check |
| 2 | No names in line 1 | L01 text contains no cast name (list in §3.1) | `lint_script.py` |
| 3 | L01 doesn't start with "Never" | Case-insensitive | `lint_script.py` |
| 4 | No world-rule openers (Kendal: keep the show different from the overcrowded "In my world" series) | L01–L02 match none of the banned patterns | `lint_script.py` |
| 6 | No cast names before 0:05 | Checked against `timeline.json` | `check_pacing.py` |
| 7 | Runtime ≤ 75 s | Program seconds ≤ 75, unless Kendal set a target or Rule 8's ≥ 250 WPM passes | `check_pacing.py` |
| 8 | Speech density | Measured WPM ≥ 200 (≤ 75 s) / ≥ 250 (> 75 s) | `check_pacing.py` |
| 9 | Beat gap ≤ 13 s | Beat markers in `timeline.json` | `check_pacing.py` |
| 10a | No dead air | No gap > 18 frames between lines, except script rows marked `S##` SILENT BEAT | `check_pacing.py` |
| 10b | No idle standing | No visible character still > 30 frames | `check_idle.py` |
| 11 | Re-hook 0:25–0:35 | A beat marker named `REHOOK` in range | `check_pacing.py` |
| 17 | Loop ending | The last program frame's camera matches frame 1's camera | `check_look.py` |
| 19 | Bright light | Each shot's sample frame mean luma ≥ 0.30 | `check_look.py` |
| 20 | Faces | ≥ 4 face-fill shots (ECU preset, held ≥ 18 frames) | `check_look.py` |
| 21 | Stakes label | An object named `STAKES_LABEL*` visible in B1 and changing ≥ 2 times | `check_look.py` |

Story rules (RA-duty premise, rotating engines, KC solves it, plant, twist ending, no filler) are in the playbook §2. Codex follows them when it writes or adapts a script. They aren't machine-checked.

## 3. Build these four checks once (then use them every episode)

Follow the existing patterns: plain Python for script/timeline checks (run with `VPY`), and Blender checks run through `run-blender.ps1` like `check_shots.py` / `check_clipping.py`. Every check:
- writes a report to `production/blender/renders/EPNN/` (or `Audio/EPNN/` for the script lint);
- prints one final line, `PASS` or `FAIL: n issue(s)`;
- returns exit code 0 or 1.
Don't change any existing checker's behavior.

### 3.1 `production/qa/lint_script.py <Scripts/epNN_..._KC.md>`
- Parse the script table (columns: ID, Set, Speaker, Line, Delivery, Action). The EP26 file uses one cell per line, so handle both that and pipe tables.
- **Cast names** (case-insensitive, whole word): `KC, Mir, Michael, Wayne, Maya, Chloe, Terry, Toby, Dean, Vance, Mr. M, MrM`. Also read `Scripts/RECURRING_CAST.md` and add any other names found there.
- **Fail** if:
  - the L01 line text has a cast name (Rule 2);
  - L01 starts with "never" (Rule 3);
  - L01 or L02 matches a world-rule opener (Rule 4): "in my world", "in this world", "in this town", "in this house", "in our dorm,", or the regex `^(at|in) (my|our|this) (college|school|dorm|campus)|^at oakridge( state)?,? if`.
- **Warn** (don't fail) if:
  - a line matches a time/place readout pattern (`^\d{1,2}(:\d\d)?\s?(a\.?m|p\.?m)`);
  - a filler opener appears ("Bro,", "Yo ", "Let me explain", "Relax, Urkel");
  - "gang" appears more than once.
- **Report:**
  - the header fields (runtime target, word count);
  - spoken words counted by you;
  - planned WPM = words ÷ (target s ÷ 60), with a warning under 200 (or 250 if target > 75 s).
- **Output:** `Audio/EPNN/lint_script.txt`.

### 3.2 `production/qa/check_pacing.py <Audio/EPNN/timeline.json> <script.md>`
- Use the existing `timeline.json` (fps, lines with frame ranges, named beats, program end).
- **Measured WPM:** total spoken words ÷ (program seconds ÷ 60). Apply Rules 7 and 8.
- **Gaps:** for consecutive lines, gap = next.f0 − prev.f1. Fail any gap > 18 frames unless a silent-beat row (`S##`) or a named beat covers it (Rule 10a).
- **Beats:** read the named beat markers. Add markers in `mix-epNN.py` if the episode has none; use names `B0_HOOK, B1_STAKES, B2_SHORTCUT, B3_WRONG, REHOOK, B5_ESC1, B5_ESC2, B6_KCMOVE, B7_TWIST`. Fail if:
  - any gap between consecutive beats is > 13 s × fps (Rule 9);
  - `REHOOK` is missing or outside 0:25–0:35 (Rule 11).
- **Names before 0:05:** using `word-times.json` if present (else line starts), fail if a cast name is spoken before frame 1 + 150 (Rule 6).
- **Output:** `production/blender/renders/EPNN/pacing_report.txt`, with a table of lines, gaps and beats.

### 3.3 `production/blender/check_idle.py` (run in Blender on `epNN.blend`)
- For each character rig and each frame range where that character is inside the active camera's frustum, sample pose every frame. Use the evaluated world matrices of the head, chest/torso, both arms and the root.
- A character is "still" on a frame if every sampled transform changed less than **0.5° rotation and 2 mm translation** since the previous frame.
- **Fail** any still run > 30 frames while visible (Rule 10b).
- **Exception:** frames inside a beat named `MIR_FREEZE*` for Mir only. His freeze is the joke.
- **Report:** `renders/EPNN/idle_report.txt`, one row per run: `character | frames f0–f1 | length | line ID at that frame | camera`.
- Command (same style as the other checkers):
  ```
  powershell -ExecutionPolicy Bypass -File run-blender.ps1 -Blend epNN.blend -Script check_idle.py
  ```

### 3.4 `production/blender/check_look.py` (run in Blender on `epNN.blend`)
1. **Frame 0 poster:** render frame 1 at render settings to `renders/EPNN/frame0.png`. Print a reminder that this frame needs a human/visual check for Rule 1.
2. **Loop ending (Rule 17):**
   - compare the active camera at frame 1 and at the last program frame;
   - pass if the location differs < 0.25 m, the rotation < 5° and the lens < 3 mm;
   - also render the last frame to `renders/EPNN/lastframe.png` and save a side-by-side `loop_compare.png`.
3. **Brightness (Rule 19):**
   - for each camera marker range, render one mid-shot frame at 25% resolution;
   - compute the mean Rec.709 luma (0–1);
   - fail if under 0.30;
   - log every shot's value.
4. **Face-fills (Rule 20):**
   - count shots whose camera name or preset contains `ECU` and that last ≥ 18 frames;
   - fail if fewer than 4.
   (Optional, better: project the face plane's bounding box to the camera and require ≥ 40% of the frame width.)
5. **Stakes label (Rule 21):**
   - find objects named `STAKES_LABEL*`;
   - fail if none is visible in the B1 range;
   - fail if its text body / material / visible variant changes fewer than 2 times over the episode.
- **Output:** `renders/EPNN/look_report.txt` plus the PNGs.

### 3.5 Hook them into the episode run
In each new `complete-epNN.ps1` (copy the latest), run the checks **before the full render**, in this order:
1. `lint_script.py`, then `check_pacing.py`;
2. **stop if either FAILs**;
3. build;
4. `check_shots.py`, `check_clipping.py "1"`, `check_idle.py`, `check_look.py`;
5. **stop on any FAIL**;
6. render.
Put every report's last line into `render-report.json` under `"creative_checks"`.

### 3.6 v2.1 tightening (Dec 10, 2026, after Kendal's EP32 review). Applies from the NEXT episode on.
EP32 passed every check above, but the review still found:
- flat, washed-out lighting;
- a frozen 5.8 s hook shot;
- an unreadable stakes label;
- arms-out talking poses;
- banned filler lines;
- a story that stops at the halfway point;
- a flat mix;
- script-header numbers that didn't match the video.

The checks were too loose. Add these. **Do not re-edit EP32, EP33 or any finished episode** (CODEX_HANDOFF rule). These are for new episodes only.

**Calibrate first.** Run the new look and audio checks on the approved reference (it must PASS) and on EP32's MP4 (it should FAIL contrast, hook hold and stakes size). If the defaults below don't separate them, move the threshold between the two results and write the values you chose in the check's header comment.

**The EP12 MP4 is no longer on disk** (as of Dec 10, 2026 the oldest MP4 left is EP17). Use its packed scene instead:
- **Look checks:** open `Videos/EP12/The Snow Day.blend` and render **one mid-frame per camera marker** at final render settings into `production/blender/renders/calibration/EP12/`. Run the contrast/color, hook-motion and stakes measurements on those frames and on the .blend's animation data. Don't re-render or re-deliver EP12 itself.
- **Audio check:** mix the .blend's packed sound down to a WAV (`bpy.ops.sound.mixdown`, 48 kHz) and run `check_audio.py` on it.
- **Fallback:** if the .blend won't open or is missing its packed media, ask Kendal which finished episode he thinks looks and sounds best, and calibrate on that MP4. Never guess the reference.

#### A. `check_look.py` additions
1. **Contrast and color (Rule 19b, new).** For each shot's mid frame, compute:
   - RMS contrast = std-dev of Rec.709 luma;
   - mean HSV saturation;
   - the share of pixels with luma > 0.85.
   Fail if contrast < **0.15**, saturation < **0.22**, or more than **45%** of the pixels are near-white. This catches the flat cream "preview render" look.
   - Fix it in the scene, not in the encode: a warm key (~4,500–5,200 K) at 3–4× the fill, real cast shadows, a colored rim, Filmic/AgX "Medium High Contrast" (or higher), and wall colors that aren't all cream.
2. **Camera hold.**
   - No camera range inside dialogue longer than **75 frames**.
   - The hook shot (B0) max **60 frames**, then cut or move the camera.
   - The same camera + framing may be reused **once** per episode. That reuse is the loop-ending shot (Rule 17), and nothing else.
3. **Hook motion.** In frames 1–90, the spectacle's rig gets **≥ 3 distinct pose keys** (e.g. stomp, swing, roar), and its effect is dense: a blizzard means hundreds of flakes plus wind streaks across the lens, not a few dots. Fail if the spectacle's bones change less than 10° in total over frames 1–60.
4. **Stakes label readability.**
   - Text cap height ≥ **4.5% of frame height** (≥ 86 px at 1920).
   - White or yellow text, a dark plate at ≥ 80% opacity or a thick outline.
   - It must contain a **number that changes** (timer, count, $, %), not just a status word.
   - Its first change happens **at or after** the event it reports. It can't say "PORTAL OPEN" before the portal opens. Read the beat markers and fail if a label value appears before its beat.

#### B. `check_idle.py` addition: arms-out detector
Flag any speaking character, on camera, for more than **12 frames** in a row where:
- both upper arms are raised more than **45°** from the body;
- the left/right difference is under **15°**;
- the torso faces within 20° of the camera.
That's the banned stand-and-talk pose. A run that sits inside a scripted beat named `ARMS_UP_*` (cheering, surrender) is allowed.

#### C. `lint_script.py` hard fails (were warnings)
- **Banned filler:** `Yo Wayne, where`, `where's my`, `Let me explain`, `Relax, Urkel`.
- **"Urkel":** more than once.
- **"gang":** more than **2** times. If the episode's premise is a pun on it, Kendal must OK it in his request; record that in the report.
- **A time/place readout line.**
- **The header numbers must be computed, not guessed.** The lint counts words itself. Fail if the script header's word count or runtime is off by more than 10% from the count or from the measured `timeline.json` (EP32's header said 296 words / 72 s; the real video was 186 words / 52.5 s).

#### D. Story gate (written by Codex, checked by Kendal)
In `render-report.json`, add `"story_gate"` with:
- `climax_line_id`: the line where KC's move or the climax happens;
- `kc_solves`: true/false;
- `plant_line_id` → `payoff_line_id`;
- `two_parter_requested_by_kendal`: true/false.

**Fail** if `kc_solves` is false, there's no climax in this episode, or the story continues into the next episode without Kendal asking for a two-parter. EP32 stopped at "we're driving to the North Pole" and only EP33 finished the story.

#### E. Audio dynamics (new `production/qa/check_audio.py <mp4> <timeline.json>`)
Run it with `VPY` on the encoded MP4.
- Keep −14 LUFS / −1.5 dBTP.
- **Loudness range (LRA) ≥ 3 LU.** EP32 measured 0.9 LU, so every second was equally loud.
- **The music bed ducks ≥ 6 dB under every spoken line.**
- **Every named impact beat** (`IMPACT_*`, door kicks, grabs, the wish) peaks **≥ 3 LU momentary** above the 1 s before it.
- **One short hush per episode** (0.3–0.6 s, music dipped) right before the biggest reveal, so the reveal hits.
- Report the measured values.

#### F. Set dressing minimums
Every interior set gets **≥ 8 dressing props** and **≥ 2 wall details**: posters, boards, signs, trim, outlets, vents, a bulletin board. Use real wall colors, not all one cream. Every common-room or exterior shot shows **≥ 2 background extras** in distinct outfits. Vehicles and buildings need real detail (wheels with hubcaps, windows, lights, mirrors, doors, signage), never block placeholders. Add a `check_dressing.py` count, or list the counts per set in the render report.

#### Order in `complete-epNN.ps1`
1. `lint_script.py`;
2. `check_pacing.py`;
3. build;
4. `check_shots.py`, `check_clipping.py "1"`, `check_idle.py` (with the arms-out detector), `check_look.py` (with A1–A4), set-dressing counts;
5. stop on any FAIL;
6. render and encode;
7. `check_audio.py`;
8. stop on FAIL (fix the mix and re-encode only).

## 4. How to make each episode now (additions to CODEX_HANDOFF §4)

**Script step (before TTS).** If Kendal gave a script, keep his wording and line IDs, and run `lint_script.py`. If it fails, **don't rewrite his lines**. Send Kendal one short message listing the failing rule(s) and a suggested replacement L01, then continue with his version unless he changes it. If you write the script yourself, follow the playbook §4 beat sheet:

| Beat | Time | Must happen |
|---|---|---|
| B0 | 0:00–0:03 | Spectacle at its peak; L01 has no names |
| B1 | 0:03–0:08 | RA duty + clock; stakes label appears; plant shown |
| B2 | 0:08–0:18 | The shortcut |
| B3 | 0:18–0:28 | First escalation, new location |
| REHOOK | 0:25–0:35 | Reveal/turn |
| B5 | 0:35–0:55 | Two escalations, Dean threat, Wayne's clue |
| B6 | 0:55–1:08 | KC's move using the plant; impact |
| B7 | 1:08–1:15 | Twist line; last shot = first shot |

Word budget: 230–260 words for 75 s. Premise: "KC has to [RA job] but [impossible thing]" for at least 2 of every 3 episodes. Don't use the "Mir builds a gadget" engine twice in a row.

**Mix step.** Add the beat markers (§3.2 names) to `timeline.json` in `mix-epNN.py`. Run `check_pacing.py`. If WPM is low or a gap is long, cut silence and filler lines (with Kendal's OK for his own lines). Never speed the voices past the existing manifest values.

**Animation step.** On top of everything in CODEX_HANDOFF §5:
- **Build frame 1 first** as a poster:
  - low angle, 28–35 mm, the spectacle in the top half filling ≥ 1/3;
  - heroes in the lower third with panic faces;
  - captions zone (≈ 62% height) clear of faces.
- **Gestures:**
  - every speaking line gets a gesture key at least every 45 frames (3–6 frame BACK-eased reach, asymmetric arms, no arms-out stand-and-talk);
  - listeners react within 6 frames;
  - background characters loop an action.
- **Faces:**
  - an expression swap on every line with an emotion in its Delivery column;
  - ≥ 4 ECU face-fills (B0/B1 panic, re-hook reveal, Dean's threat, KC's move).
- **Camera:** at least one move per beat (push-in on reveals, 6–8 frame whip pans between rooms, 8–12° Dutch on panic). Threats are filmed from below. Exteriors ≤ 24 frames.
- **Light:** a warm key (~4,500–5,200 K) on faces even at night; no murky shots.
- **Spectacle:**
  - four poses: hook, wind-up, hit-react, defeat;
  - it grows each escalation;
  - impacts get a 2–3 frame hold, a damped shake and debris.
- **Stakes label:** an object named `STAKES_LABEL` (door sign, phone, clipboard or top text card clear of captions). It appears in B1 and changes ≥ 2 times with a 6-frame scale pop.
- **Ending:** the final shot reuses frame 1's camera, with the same subject placement.
- **Extras:** 2–4 background students in exteriors and common rooms, each in a distinct outfit (Kendal's rule). Never more than 5 visible.

**Captions.** Same rules as before (new font + color, 1–3 words, ≥ 0.45 s). Also keep captions off the hook shot's faces and off the stakes label.

**Cover.** Use the frame-1 poster idea (huge spectacle plus one panic face), with WOW centre-band text.

**Titles in UPLOAD md.** All three options put the impossible thing first, with **no cast names** and ≤ 2 emojis ("My Roommate's…", "We … Before Room Checks"). Keep the #roblox tags.

## 5. Kendal's decisions (Dec 8, 2026)
1. **Decided:** no world-rule openers at all, ever. Event-style hooks only (say what happened).
2. **Decided:** Mir is pronounced **"Meer"**. Spell it "Meer" in the TTS input text only (script, captions and SRT keep "Mir"). Listen to every Mir line and regenerate any that drift.

## 6. Done means
- [ ] All creative checks PASS, plus the existing `check_shots` and `check_clipping` (every frame). That includes the v2.1 additions in §3.6: contrast/color, camera hold, hook motion, stakes readability, arms-out, filler lint, story gate, audio dynamics and set dressing.
- [ ] You looked at `frame0.png` and `loop_compare.png`, and frame 1 shows the spectacle big.
- [ ] `render-report.json` contains the `creative_checks` lines and the measured runtime and WPM.
- [ ] Everything in CODEX_HANDOFF §1 deliverables.
- [ ] Say plainly in the report which checks were automated and what you viewed yourself.
