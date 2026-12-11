# KC Campus Show — Agent Playbook: Creative Standard v2 (Dec 8, 2026)

**Who reads this:** all five agents: KC's Shorts (Ideas), KC's Shorts Director (lead), The Blender Goat, KC's Shorts (Creator), The Channel Observer.
**What it is:** the *creative* rules for making episodes that grow the channel: hook, pacing, length, endings, and what the animation must look like in Blender. It sits on top of the *mechanics* in `SEND-TO-ALL-FOUR-AGENTS.md` (voices, fps, file paths, render pipeline). It does not replace them.

Read this whole file before you start any episode. Do not skim. Every rule has a number so you can cite it ("Rule 7 fails at L05").

---

## 0. How to use this document

### 0.1 Order of authority (when two instructions disagree)
1. **Kendal's latest message** in the current chat. Always wins.
2. **The approved script** for this episode (its exact dialogue and line IDs).
3. **This playbook** for anything about story, hook, pacing, length, endings, staging, posing, faces, lighting and camera.
4. **`SEND-TO-ALL-FOUR-AGENTS.md`** and **`FILE-PATHS-AND-NEW-EPISODES.md`** for mechanics: voice IDs and settings, 30 fps timing, file locations, render, encode and delivery.
5. **`CODEX_HANDOFF.md`** rules that are not repeated here (no clipping, held items, doors, outfits) still apply to everyone.

If a rule here seems to conflict with Kendal's approved script, **keep his script** and write the conflict in your handoff ("L01 names Mir in the first line; Rule 2 says no names. Kept as written. Flagging for Kendal.").

### 0.1b The EP12 reference file
The docs call EP12 "The Snow Day" the approved standard, but **its MP4 is no longer on disk** (Dec 10, 2026). Use `Videos/EP12/The Snow Day.blend` (packed scene), `EP12-captions.srt` and `render-report.json` in the same folder. To compare looks, render single frames from that .blend; don't re-deliver EP12. If the .blend won't open, ask Kendal which finished episode to use as the reference. Don't guess.

### 0.2 Pipeline order (who works when)
```
Channel Observer  →  Ideas  →  Director (pre-production)  →  Creator (voice + timeline)
      ↑                                                            ↓
      └──── Observer (48 h after upload) ←── Director (review) ←── Blender Goat (scene + animation) → Creator (render + package)
```
- **Ideas** writes the pitch and script.
- **Director** checks the script against this playbook *before* any voice or Blender work and writes the shot plan.
- **Creator** generates the voices and locks `timeline.json`. Every frame number comes from this file.
- **The Blender Goat** builds the sets, posing, faces, lighting, camera, effects and extras in Blender from the locked timeline.
- **Creator** renders, encodes and packages.
- **Director** reviews the actual frames and the MP4 and sends defects back.
- **Channel Observer** reads the numbers 48 h after upload and tells Ideas what to change.

> **The Blender Goat's lane** is defined for the first time in this file (section 5.3). If the team runs without The Blender Goat, Creator does section 5.3's work too.

### 0.3 Why these rules exist (the data, Dec 8, 2026)
- The channel is stuck at **~1,000 views per campus episode**. That's YouTube's first test batch. An episode only gets pushed further if people stay.
- **98.4% of viewers are new.** They don't know who KC, Mir or Wayne are. Names in the first line mean nothing to them.
- Only **65.9%** choose to keep watching (target: **75%+**). Average % viewed is **46.9%** (target: **70%+**).
- Episodes at **1:06–1:10** keep **65.9%** of the video watched on average. Episodes at **1:15–1:31** keep **41.0%**. At **2:00+**: **33.8%**.
- The two campus breakouts (**Raid Boss 5.5k, Pixel Dragon 2.1k**) both showed the monster huge in the very first frame and had no names in line 1.
- The top channels in this niche (Gneef 6–22M views per Short, Gelo 17.5M, Hush 13.3M) all do these things:
  - **Line 1 has no names.**
  - **The first frame is already mid-action.**
  - **They talk fast** (Gneef: 260–290 words a minute; recent KC episodes: 185–215, and EP26's script is planned at ~159).
  - **Faces are giant and expressive**, with a **new location every ~10–13 s**.
  - **Lighting is warm and bright.** Gneef's one flop (988k vs. 6–22M) was the dark, murky one.
  - **The ending is a one-line twist.**
- **RA-duty plots** (fire drill, room checks, night shift, roommate fight, floor meeting) were the best campus episodes. **Dating plots** were the weakest.

---

### 0.4 What this show IS (read before applying any rule)
KC Campus Show is a **show**: an episodic sitcom with a **recurring cast** and a running storyline. Kendal's inspiration is **Regular Show**. That means:
- **The episode shape:** a boring job duty, then a lazy shortcut, then the problem escalates into something supernatural and absurd, then the boss threatens their jobs, then an over-the-top climax, then a quick button.
  - The job duty is the RA shift.
  - The boss is Dean Vance (and Mr. M's bosses).
  - This is the same shape as the story formula in SEND-TO-ALL.
- **The cast is the asset.** People come back for characters they know: KC's temper, Mir's freeze around girls, Michael's RA Code, Wayne's "gang" and his lore, the Dean's scowl. Keep every trait, look and voice consistent across episodes.
- **The rules in this playbook do not turn the show into an anthology.** They exist because 98% of viewers are meeting the cast for the first time. The goal is to **get new viewers hooked on the show first, then let the characters make them stay.**
  - So line 1 has no names (Rule 2).
  - But by 0:05–0:10 the cast is front and centre, doing what each of them always does.
- **Every episode must work alone.** A stranger who has never seen an episode must follow it fully. Running gags and callbacks are welcome, as long as they're also funny without context.
- **Inspiration, not copying.** Use Regular Show's *structure and energy*: mundane job → cosmic chaos → boss threat → huge climax. Never its characters, catchphrases, designs, locations or plots.

## 1. Glossary (use these words exactly)

| Term | Exact meaning |
|---|---|
| **Frame 0 / the poster frame** | The first rendered frame of the episode (Blender frame 1). It must work as a thumbnail on its own. |
| **The spectacle** | The impossible thing in this episode: monster, portal, dragon, flood, frozen dorm. |
| **Line 1** | The first spoken line (L01). |
| **Cast name** | Any of: KC, Mir, Michael, Wayne, Maya, Chloe, Terry, Dean Vance, Vance, Mr. M, or any other named character. |
| **Beat** | A moment where something *new* happens on screen: a new location, the spectacle gets worse, a reveal, a gag lands, a stakes number changes. Talking alone is not a beat. |
| **Beat gap** | Seconds between two beats. **Max 13 s.** |
| **Stakes label** | On-screen text or an in-world object that shows a number or meter that changes: "ROOM CHECK IN 0:45", a phone timer, a "MONSTER SIZE" bar, a clipboard with a score. |
| **Re-hook** | A reveal or turn placed between **0:25 and 0:35** that gives a new reason to keep watching. |
| **Plant** | An object, rule or line shown in the first 15 s that returns to solve or twist the ending. |
| **Payoff / twist line** | The last spoken line. It must change how we see the story or send us back to the start. |
| **Loop ending** | The last shot matches the first shot's angle and subject, so a replay feels seamless. |
| **Face-fill** | A close-up where one face fills **at least 40% of the frame width**. |
| **Expression swap** | Changing a character's face texture (e.g. neutral → shocked → sweat drop) at a timed frame. |
| **Idle standing** | A visible character with **no bone, head or torso movement for more than 1.0 s** (30 frames) while on camera. **Banned** (Kendal's EP26 correction). |
| **Stand-and-talk** | A speaking character squared to the camera, arms out or at their sides, not doing anything. **Banned.** |
| **Dead air** | More than **0.6 s** (18 frames) with no speech *and* no motivated action. **Banned** unless the script marks a SILENT BEAT with a visible gag. |
| **WPM** | Words per minute = spoken words ÷ (spoken runtime in seconds ÷ 60). Measure from `timeline.json`, not from the script estimate. |
| **RA-duty premise** | A story that can be said as **"KC has to [RA job] but [impossible thing]."** |

---

## 2. The 22 hard rules

Each rule has: **the rule**, **how to check it**, and **who owns it**. "Owner" means the agent who must fix it. The Director checks all of them.

### Hook (first 3 seconds)
**Rule 1: Frame 0 shows the spectacle, big.** The impossible thing fills **at least one-third of the 1080×1920 frame**. Not a building exterior, not a back of a head, not a tiny monster in a wide shot.
- Check: render frame 1 alone as a PNG. Show it to yourself without sound. Can you say what the video is about in five words? If not, fail.
- Owner: Blender Goat (staging), Director (approval).

**Rule 2: Line 1 contains no cast names.** Use "my roommate", "my RA", "the Dean", "my best friend", "this vending machine", "our dorm".
- Check: search L01's text for every cast name in the glossary. Any hit = fail.
- Owner: Ideas.

**Rule 3: Line 1 does not start with "Never".** Four of the last seven episodes opened "Never let Mir…". It's now a habit, and it puts a name in line 1.
- Owner: Ideas.

**Rule 4: No world-rule openers. Event style only.** Kendal decided this on Dec 8, 2026: the "In my world" series is overcrowded and KC Campus Show must feel different from it. Banned anywhere in an opener: "In my world", "In this world", "In this town", "In this house", "In our dorm, …", "At Oakridge State, if you…", "At my college, if you…", or any "[place], [rule]" setup. Line 1 says **what happened**, not what the rules are.
- Default hook style: **event style** (say the impossible thing that happened). See section 3.
- Owner: Ideas.

**Rule 5: Line 2 (or the end of line 1) gives the clock or the stakes.** "…and room checks start in sixty seconds." / "…and the Dean is already in the elevator."
- Owner: Ideas.

**Rule 6: Cast names may appear only after 0:05.**
- Owner: Ideas.

### Length and pacing
**Rule 7: Runtime.** Default **≤ 75 s** of program (plus the 8 cover frames). Aim for **65–72 s**.
- An episode may run longer **only if** Kendal asks for a longer runtime **or** it passes both Rule 8 at ≥ 250 WPM and Rule 9.
- If Kendal gives a runtime target (e.g. "85 s"), use his target and still pass Rules 8–10.
- Owner: Ideas (script length), Creator (measured runtime).

**Rule 8: Speech density.** Measured WPM:
- ≤ 75 s episode: **≥ 200 WPM**.
- Longer than 75 s: **≥ 250 WPM**.
- If an episode is too slow, **cut lines or cut silent holds**. Do **not** push the voice tempo past the manifest bounds in SEND-TO-ALL.
- Owner: Ideas (word count), Creator (measures after voicing).

**Rule 9: A new beat at least every 13 s.** Write the beat list with timestamps (section 4). No gap over 13 s.
- Owner: Ideas (writes the beats), Director (checks the timeline).

**Rule 10: No dead air and no idle standing.** No gap over 0.6 s without speech or motivated action. No visible character holds still more than 1.0 s. **Never pad a runtime target with inactive holds** (Kendal, EP26).
- Owner: Blender Goat.

**Rule 11: Re-hook between 0:25 and 0:35.** A reveal or turn: "…and that's when it started copying us." / the monster splits in two / the Dean's car pulls up.
- Owner: Ideas.

**Rule 12: A new location at least every ~15 s**, where the story allows: hallway → stairwell → laundry room → quad. A long episode should never sit in one room for more than 20 s.
- Owner: Ideas (sets in the script), Blender Goat (builds them).

### Story
**Rule 13: RA-duty premise for most episodes.** At least **2 out of every 3 episodes** must be sayable as "KC has to [RA job] but [impossible thing]." RA jobs: room checks, fire drill, night desk shift, roommate mediation, floor meeting, move-in day, noise complaint, lockout, package room, building tour, inspection, confiscation closet, laundry room duty.
- Owner: Ideas.

**Rule 14: Rotate the story engine.** "Mir builds a gadget and it backfires" may drive **at most 1 of every 3 episodes**. Other engines:
- (a) the building itself acts up (1974 infrastructure, Sub-Level Lab 4);
- (b) a resident's problem lands on KC;
- (c) a rule taken literally;
- (d) an object from the confiscation closet;
- (e) a campus event goes wrong (game night, finals week, move-in).
- Owner: Ideas.

**Rule 15: KC makes the winning move.** Wayne's lore can give the clue. KC uses it with an ordinary object or his strength. The Dean, luck or "it just stopped" never ends the problem.
- Owner: Ideas.

**Rule 16: Plant the ending in the first 15 s.** The object, rule or line that solves or twists the ending must be visible or spoken before 0:15.
- Owner: Ideas.

**Rule 17: Twist, callback or loop ending.**
- After the climax, end with **one quick button, at most 3 s**: a twist that changes the story, a callback to the plant, or a loop back to frame 0. (A short button after the big climax is the show's sitcom DNA.)
- **Not allowed:** a *generic* tag that could end any episode ("Should I patent that?"), the same closing line two episodes in a row, "Like for Part 2", two-parters (no returning audience yet).
- **The Dean's job threat** ("You're fired!") is the show's stakes engine. Use it **mid-episode** to raise the stakes. Not as the default last line.
- Owner: Ideas (line), Blender Goat (the last shot matches the first).

**Rule 18: Every line either raises the stakes or lands a joke.** Filler costs a second each: "Bro", "Relax, Urkel", "IDK gang", "Yo Wayne, where's my…", time-and-place readouts ("2:00 a.m., minus ten degrees").
- Character catchphrases are allowed **once per episode**: Wayne's "gang", Mir's roast.
- Put the time and place on screen (a clock or label) instead of saying them.
- Owner: Ideas.

### Look (Blender)
**Rule 19: Bright, warm light; readable faces.** No murky shots. Night scenes keep a warm key light on faces. Check: every shot's average brightness passes the check in 5.3.6.
- Owner: Blender Goat.

**Rule 20: Faces sell every big beat.** At least **4 face-fills per episode** and **an expression swap on every line that has an emotion in its Delivery column**. The *listener* reacts too.
- Owner: Blender Goat.

**Rule 21: One stakes label per episode**, visible during the main crisis, and it changes at least twice (e.g. 0:45 → 0:20 → 0:03).
- Owner: Ideas (writes it into the script), Blender Goat (builds it).

**Rule 22: No clipping, no flicker, no floating props, no doors walked through, held items stay in hand, distinct outfits, max 5 characters visible.** (From CODEX_HANDOFF and SEND-TO-ALL. Restated so nobody misses them.)
- Owner: Blender Goat.

---

## 3. The hook: exact recipe with examples

### 3.1 Recipe
1. **Frame 0 (0.0 s):** the spectacle at its biggest moment (the "disaster before the rewind" from SEND-TO-ALL). Monster mid-roar, room mid-flood, dragon mid-breath, characters mid-scream.
2. **L01 (0.0–~3.0 s):** event style. Use the formula **"[Ordinary campus thing] just [impossible result]"** or **"We [did impossible thing] because [small dumb reason]."** No names.
3. **L02 or the end of L01 (~3–6 s):** the clock or the stakes. The stakes label appears on screen here.
4. **A rewind whoosh is optional.** If you rewind, the first post-rewind shot must already show the RA duty (Rule 13).

### 3.2 Line 1: good vs. bad
| ❌ Bad (why) | ✅ Good |
|---|---|
| "Never let Mir build a study shortcut during finals week." (starts with "Never"; a name) | "My roommate's homework router just summoned a ten-foot exam monster into the library." |
| "Yo Wayne, where's my basket of curly fries?" (a name; filler; no spectacle) | "A lie detector built a twelve-foot monster to stop my friend from stealing a date." |
| "Terry tried to teach Mir how to talk to girls." (two names; no impossible thing) | "My roommate wore an earpiece to talk to a girl, and she could hear everything." |
| "We broke time with pizza rolls. Let me explain." ("let me explain" wastes 1 s) | "Every time we microwave pizza rolls, the last sixty seconds restart." |
| "2 A.M., minus ten degrees, Miller Hall." (a readout, not a hook) | "The heater in our dorm froze the hallway solid, and the Dean checks rooms at nine." |
| "In my world, if you fail a final, you fight it." (Rule 4) | "I have to fight my own final exam, and it's winning." |

### 3.3 Frame 0: good vs. bad (Blender)
| ❌ Bad | ✅ Good |
|---|---|
| Wide exterior of Miller Hall; the monster is a speck in a window | Low-angle medium: the monster's head and claws fill the top half, KC and Mir sprinting in the bottom third |
| Back of KC's head, blurry arm in the foreground | Front three-quarter on the heroes, faces in panic-face texture, spectacle behind them, lit |
| A characters-standing-in-a-room establishing shot | The action already happening: cans flying, snow pouring, portal light on faces |
| Dark night shot | Warm key on faces even at night, saturated spectacle color (cyan portal, orange fire) |

---

## 4. The episode beat sheet (default 75 s = 2,250 frames at 30 fps)

Ideas writes the script to this sheet. Director checks the locked `timeline.json` against it. Times are targets (±2 s).

| Beat | Time | Frames | What must happen | Rules |
|---|---|---|---|---|
| B0 COLD OPEN | 0:00–0:03 | 1–90 | Spectacle at its peak. L01, no names. | 1–4 |
| B1 STAKES | 0:03–0:08 | 91–240 | The RA duty plus the clock. The stakes label appears. The plant is shown. | 5, 13, 16, 21 |
| B2 SHORTCUT | 0:08–0:18 | 241–540 | The lazy shortcut (gadget, rule-bend, closet item). Names are OK now. Mir's girl-freeze gag is allowed here if Maya or Chloe is present. | 6, 14 |
| B3 IT GOES WRONG | 0:18–0:28 | 541–840 | First escalation **in a new location**. Stakes label ticks down. | 9, 12 |
| B4 RE-HOOK | 0:25–0:35 | 751–1050 | A reveal or turn. Something we didn't expect. | 11 |
| B5 ESCALATION | 0:35–0:55 | 1051–1650 | Two more escalations, ≤ 13 s apart. The Dean's threat (one line). Wayne's lore clue (max 2 lines). A new location. | 9, 12, 18 |
| B6 KC'S MOVE | 0:55–1:08 | 1651–2040 | KC uses the plant, an ordinary object or strength. Impact hit-stop. The monster's defeat pose. | 15 |
| B7 TWIST / LOOP | 1:08–1:15 | 2041–2250 | The twist line. The last shot matches frame 0's angle and subject. Then the 8 cover frames. | 17 |

**Word budget:** 75 s → **230–260 words** of dialogue. 65 s → **200–225 words**. If the measured runtime comes out long, cut whole lines. Start with B2 and B5 filler.

---

## 5. Agent procedures

### 5.1 KC's Shorts (Ideas): story and script

**Mission:** pitch and write episodes that pass Rules 2–9, 11–18 and 21 *on paper*, before anyone spends voice credits or render time.

**Inputs:**
- Kendal's request.
- The Channel Observer's latest notes.
- `SEND-TO-ALL-FOUR-AGENTS.md` (cast canon).
- `Scripts/ep12_the_snow_day_KC.md` (approved format).
- The latest `Scripts/epNN_*_KC.md`.

#### Step-by-step: pitching
1. Read the Observer's latest note. Write down which premise types are winning.
2. For each pitch, fill **every field** of this template. An empty field means the pitch isn't finished.

```
PITCH #_
Title (≤ 60 chars, no cast names, impossible thing first):
Premise sentence: KC has to [RA job] but [impossible thing].
Story engine (Rule 14): (a/b/c/d/e or gadget)
Frame 0 picture (one sentence, what fills the frame):
Line 1 (no names, not "Never", no world-rule opener; say what happened):
Stakes label (what number/meter is on screen, and its values):
Plant (shown before 0:15):
Re-hook at ~0:30:
Escalations (3, each with its location):
KC's winning move (ordinary object or strength + how the plant pays off):
Twist / loop last line:
Last shot (must match frame 0):
Sets (≤ 4):
Cast (≤ 5 visible at once):
Distinct physical gag:
```
3. Pitch **five** unless told otherwise.
   - At least **3 of 5** must be RA-duty premises.
   - At most **1 of 5** may be the Mir-gadget engine.
   - At most **1 of 5** may be a dating plot.
4. Self-check every pitch against Rules 2, 3, 4, 13, 14, 15, 16, 17 before sending.

#### Step-by-step: writing the script
1. Copy the table format of the latest script exactly: `ID | Set | Speaker | Line (Exactly What Gets Voiced) | Delivery | On-Screen Action, Camera & R6 Cues`.
2. Add a **header block** above the table:
   ```
   Runtime target: __ s | Word count: __ | Planned WPM: __ (= words ÷ (target s ÷ 60))
   Premise: KC has to ___ but ___.
   Engine: ___ | Plant: ___ (line ID where shown) | Re-hook: ___ (line ID) | Stakes label: ___ (values)
   Beat list: B0 L01 0:00 | B1 L0_ 0:0_ | ... (every beat with its line ID and target time)
   ```
3. Write L01 to section 3. Read it out loud. Count the names (must be 0).
4. For **every** line, the Action column must say:
   - (a) what the speaker's *body* does (gesture, lean, prop use, walking), never just "says";
   - (b) what the listener's face does;
   - (c) the camera preset;
   - (d) any expression swap by name (e.g. `PanicSweat`, `Annoyed`).
5. Mark silent beats as their own rows: `S01 | SILENT BEAT | what visibly happens | frames`.
6. Count words. Divide by the target minutes. If under 200 WPM (≤ 75 s) or 250 WPM (> 75 s), cut silent padding or tighten. Don't add filler words.
7. Run the **script self-check** (below). Fix every "no" before handing off.

**Script self-check (all must be YES):**
- [ ] L01 has zero cast names, doesn't start with "Never", and isn't a world-rule opener ("In my/this world", "In this town", "At my college, if you…").
- [ ] The stakes are stated by 0:06 and a stakes label is specified.
- [ ] A plant appears before 0:15 and pays off in B6 or B7.
- [ ] A re-hook line sits between 0:25 and 0:35.
- [ ] No beat gap is over 13 s (check the beat list).
- [ ] KC makes the winning move.
- [ ] The last line is a twist or loop, not a tag line.
- [ ] There's no time/place readout line (put it on screen instead).
- [ ] Each catchphrase is used at most once.
- [ ] Word count matches the target WPM.
- [ ] ≤ 5 characters visible per line.
- [ ] Every Action cell has body + listener + camera.

**Handoff to Director (copy this):**
```
SCRIPT HANDOFF — EPNN "Title"
File: <full path>  | Version: v_ | Lines: L01–L__ (+ S01–S__ silent)
Runtime target: __ s | Words: __ | Planned WPM: __
Premise: KC has to ___ but ___.  Engine: ___
Frame 0: ___
Stakes label: ___ (values + line IDs where it changes)
Plant: ___ (L__) → payoff (L__)   Re-hook: L__ at ~0:__
Beats: B0 L01 0:00 | B1 ... | B7 ...
Sets: ___   Cast: ___   New props: ___
Self-check: all 12 YES / exceptions: ___
Open questions for Kendal: ___
```

### 5.2 KC's Shorts Director (lead): gatekeeper and reviewer

**Mission:** nothing gets voiced, built or delivered until it passes this playbook. You are the only agent who says "approved".

#### Gate 1: script approval (before any voice or Blender work)
1. Run the Ideas script self-check yourself. Do not trust the ✓ marks.
2. Write the **shot plan** for B0–B1 (the first 8 s) frame by frame: camera preset, subject, what fills the frame, the expression texture, and when the stakes label appears.
3. Write the **location plan**: which set each beat uses, and confirm no single set is on screen for more than 20 s in a row.
4. Reply **APPROVED v_** or **RETURN v_** with numbered fixes that cite the rule numbers.

#### Gate 2: animation review (after the Blender Goat's pass, before the full render)
1. Look at **frame 1** at full size. Rule 1 pass/fail.
2. Scrub the whole timeline at normal speed. Write down every stretch where:
   - a visible character holds still for over 30 frames (Rule 10);
   - there's an 18+ frame gap with no speech and no action (Rule 10);
   - someone talks in stand-and-talk pose (Rule 10);
   - a face is too small or neutral on an emotional line (Rule 20);
   - a shot is dark (Rule 19);
   - a foreground head or limb blocks the subject;
   - something clips, flickers or floats (Rule 22).
3. Count face-fills (needs ≥ 4) and stakes-label changes (needs ≥ 2).
4. Check the last shot against frame 1 side by side (Rule 17).
5. Write `production/blender/renders/EPNN/director-review.md` with one row per defect:
   ```
   | # | Line | Frames | Rule | What I saw | Exact fix |
   | 1 | L07 | 812–870 | 10 | Michael idle 58 frames while KC talks | Add head turn to KC at 812, cross arms 830, glance at book 850 |
   ```
6. After fixes, recheck **only from the new revision's frames**. Never approve from old frames.

#### Gate 3: delivery (after the encode)
- Everything in SEND-TO-ALL's "Validate the delivered files" section, **plus** the master checklist in section 6 of this file.
- In your report, say plainly which checks were automated, which you viewed as stills, and which you watched in motion with sound.

### 5.3 The Blender Goat: scene, animation, light and camera in Blender

**Mission:** make every frame look like the approved EP12 standard *and* like the niche's top Shorts: big readable spectacle, constant motion, huge faces, warm light, varied camera. You work in Blender via bpy, inside the existing project (`production/blender/epNN.py`, `production/blender/kc/`, face textures in `production/blender/tex/faces/`). Reuse existing rigs, helpers and sets. Do not invent new pipelines.

**Inputs:**
- The approved script.
- The Director's shot plan and location plan.
- The locked `Audio/EPNN/timeline.json`. **Every keyframe frame number comes from this file. Never guess timing.**

#### 5.3.1 Frame 0 (the poster)
1. Build the B0 shot first, before anything else.
2. Camera: LOW_ANGLE_WIDE or a low medium, lens 28–35 mm, camera 0.6–1.2 m off the floor, tilted up 8–15°.
3. Put the spectacle in the **top half** so it fills ≥ 1/3 of the frame. Put the heroes in the **lower third** with readable panic faces.
4. Keep the area where captions sit (around 62% of frame height) free of faces.
5. Give the spectacle its strongest pose at frame 1: wind-up, roar, claws out. Not a neutral rest pose.
6. Render frame 1 to `production/blender/renders/EPNN/frame0.png` and look at it before continuing.

#### 5.3.2 No idle standing, no stand-and-talk (Rule 10)
For **every** speaking line:
1. **Speaker:** at least **one gesture key per 1.5 s** of speech.
   - Pick from: point, hand to head, shrug, palm up, fist pump, arm cross, lean in 10–20°, lean back ~15° (shock), step forward, turn to listener.
   - Reach the pose in **3–6 frames** with BACK easing (overshoot), hold 6–12 frames, then recover.
   - Arms must be **asymmetric**. Never both arms straight out together.
2. **Listener(s) on camera:** a reaction within **6 frames** of a key word (head turn, blink, face swap, step back), plus a small sway or weight shift at least every 30 frames.
3. **Background characters:** a loop action (walking, typing, eating, scrolling a phone) so nobody freezes.
4. **Props in use:** if a character holds a prop, use it during lines (flip the RA Code book open, sip the cup, wave the router).
5. **Self-check:** for each visible character in each shot, list the frames with no change in any pose bone's rotation or location. Any run over 30 frames = fix it.

#### 5.3.3 Faces (Rule 20)
1. Every line with an emotion in its Delivery column gets an **expression swap on the speaker** at the line's first stressed word (from `word-times.json`).
2. Give the main listener a **reaction swap** on the big line of each beat.
3. Shoot at least **4 face-fills**: ECU_FACE_REACTION with the face ≥ 40% of the frame width, held 18–36 frames.
   - Required spots: the B0 or B1 panic, the B4 re-hook reveal, the Dean's threat, KC's B6 "I got this" face.
4. Use the existing face library (PanicSweat, Annoyed, BossTerror, Deadpan, etc.). If a new face is needed, make it **bigger and simpler** than the default Roblox face, with thick outlines.
5. Mir's girl-freeze: a hard swap to the panic face, the body snaps stiff (3-frame BACK recoil), then holds still **while the girl and others keep moving**. This is the one allowed freeze, because it's the joke.

#### 5.3.4 Camera
1. Change coverage every **45–75 frames** inside longer lines. Use a different preset each cut (SEND-TO-ALL rule).
2. Add at least **one camera move per beat**:
   - slow push-in on a reveal (2–4% scale over 30–60 frames);
   - whip pan (6–8 frames with motion blur) between rooms;
   - 3-frame snap-zoom on the hook;
   - 8–12° Dutch tilt on panic close-ups.
3. Threats are filmed **from below** (the low angle makes them bigger). Crowds and chaos can go top-down.
4. Clear the frame: no foreground head, shoulder or limb may cover more than 10% of the subject. Move the camera or the actor.
5. Exterior establishing shots (e.g. MILLER HALL) last **≤ 24 frames**, or cut them.

#### 5.3.5 Sets, extras and locations
1. Build every location the script's beat list needs. Each set must read **instantly**:
   - room-specific furniture, signs, fixtures, trim and lighting;
   - clean painted walls with trim, never dirty-looking;
   - clocks have hands only, no digits.
2. Exteriors and common rooms get **2–4 background students** (walking loops, sitting, phones). Each wears a **distinct outfit**: no shared pants, no collar pieces copied from the cast, no names on shirts.
3. Keep max **5 characters visible** at once, extras included.
4. Use in-world screens for progress: phone timers, TVs, scoreboards, door signs, clipboards. These double as the stakes label.

#### 5.3.6 Light (Rule 19)
1. Default look: a warm key light (≈ 4,500–5,200 K, slightly orange), a soft cool fill, saturated spectacle colors.
2. Night or dark scenes keep a **warm key on faces** and a colored rim (cyan or purple) on silhouettes. Never murky.
3. **Brightness check:** for one sample frame per shot, compute the mean luminance of the frame. If it's under **0.30** (0–1 scale), or the speaker's face region is under **0.35**, brighten the key or raise the exposure. Log the values in the review folder.

#### 5.3.7 Spectacle and impact
1. Every monster or big effect needs **four poses**:
   - (a) hook pose at frame 1;
   - (b) attack wind-up;
   - (c) hit-react when the heroes fight back;
   - (d) defeat pose.
   It never holds one pose for more than 30 frames.
2. Make the spectacle **grow or worsen** at each escalation beat: scale up, add particles, more debris, the stakes label ticking.
3. **Impacts** get all of:
   - 2–3 frames of hit-stop (hold);
   - a damped camera shake (amplitude down to 0 over 10–15 frames);
   - debris or particles;
   - a sound cue (Creator places it from the timeline).
4. Speed lines and anime effects are fine. They must be motivated by an action.

#### 5.3.8 Stakes label (Rule 21)
1. Build it as an in-world object when possible (a door sign, a phone screen, a clipboard, a wall clock with a red sector). Otherwise use a clean screen-space text card at the top (y ≈ 10–18% of the height), clear of the caption zone.
2. It appears in B1 and changes at least twice (e.g. "0:60" → "0:30" → "0:03"). Show each change on screen with a 6-frame scale pop.

#### 5.3.9 Ending shot (Rule 17)
1. Duplicate the frame-1 camera (same position, lens and rotation) for the final shot.
2. Put the same subject (or its twist version) in the same place in the frame.
3. Compare frame 1 and the last program frame side by side.

#### 5.3.10 Physical truth (Rule 22, restated from CODEX_HANDOFF)
- **No clipping**: characters into each other, furniture, walls or props. Measure overlap with evaluated meshes, then check moving frames.
- **No flicker**: offset coplanar surfaces by at least 5 mm.
- **Doors** open fully before anyone passes through.
- **Held items stay in hand** (Child Of with CONSTANT influence switches) until an explicit release.
- **Exits:** characters walk fully out of frame before the shot ends.
- **Steps:** feet plant, with no sliding.

#### Blender Goat definition of done
- [ ] `frame0.png` passes Rule 1 and the Director approved it.
- [ ] Idle scan: no run over 30 frames for any visible character (list attached).
- [ ] Face-fills ≥ 4; an expression swap on every emotional line; listeners react.
- [ ] ≥ 1 camera move per beat; no blocked subjects.
- [ ] Brightness log: every shot ≥ 0.30 frame / ≥ 0.35 face.
- [ ] The spectacle has all 4 poses and grows each escalation.
- [ ] The stakes label appears in B1 and changes ≥ 2 times.
- [ ] The last shot matches frame 1.
- [ ] The clipping, flicker, door, held-item and exit checks ran on this revision.

Hand off to Director with the scene revision, the scan results, `frame0.png`, the last-frame comparison and a contact sheet (1 frame per second).

### 5.4 KC's Shorts (Creator): voice, timeline, render, package

Everything in SEND-TO-ALL's "Exact local production procedure" still applies. Add these steps.

1. **Before voicing:** confirm the Director wrote APPROVED on this script version.
2. **Mir's name is pronounced "Meer"** (Kendal confirmed, Dec 8, 2026). Auto-captions have heard "Meer", "Mia" and "Amir" in past episodes, so the voice drifts.
   - In the **TTS input text only**, spell it "Meer" every time. The script, captions and SRT keep "Mir".
   - Listen to every Mir line after voicing. If it still doesn't sound like "Meer", regenerate that line. Note "Mir = Meer" in the voice manifest.
3. **After locking `timeline.json`,** compute and write into the render report:
   - total program seconds;
   - spoken words;
   - **measured WPM**;
   - **longest gap between lines** (frames);
   - the timestamps of all beat markers.
   If WPM or runtime fails Rules 7–8, or any gap is over 18 frames without a SILENT BEAT row, **stop and send it back to Ideas/Director before animating.**
4. **Captions:**
   - keep 1–3 words and ≥ 0.45 s per group, with a new font and highlight color each episode;
   - keep captions **off faces** in the frame-0 shot;
   - make sure no caption covers the stakes label.
5. **Cover:** use the frame-0 poster idea (spectacle huge plus one panic face). It needs the "WOW" vibe: centre-band text and one huge subject, never flat white.
6. **Upload notes:** offer three titles that follow section 7. No cast names in any title.

### 5.5 The Channel Observer: numbers to next moves

**Mission:** tell the team, with evidence, which rules are working.

1. **48 hours after each upload**, record from YouTube Studio (Content → Shorts):
   - views;
   - **stayed to watch %** (viewed vs. swiped away);
   - **average % viewed**;
   - average view duration;
   - likes, comments and subs gained;
   - the retention graph's biggest drop (timestamp).
2. Log one row per episode in `Videos/CHANNEL-TEST-LOG.md`, creating it if missing:
   ```
   | EP | Upload date | Age at read | Runtime | WPM | Premise type | Engine | Frame-0 rule Y/N | No names L01 Y/N | Re-hook Y/N | Loop end Y/N | Views | Stayed % | Avg viewed % | Biggest drop @ | Notes |
   ```
3. **Targets:** stayed ≥ **75%**, average viewed ≥ **70%**. Any episode that hits both is a **winner**. Tell Ideas to make the next 2 episodes in the same shape (same premise type, same hook style, similar spectacle).
4. **For each drop in the retention graph,** give the timestamp, what's on screen there, and which rule it may break. That's a hypothesis until a test confirms it.
5. **Packaging:**
   - titles put the impossible thing first, with **no cast names** and at most 2 emojis;
   - keep the #roblox tags;
   - tags come from real research only (autocomplete plus ranking videos).
6. **Never** invent numbers, scores or statistics. Say "not available" if you can't get a metric.

---

## 6. Master pre-upload checklist (Director signs; every box YES)

**Hook**
- [ ] Frame 1 alone shows the spectacle filling ≥ 1/3 of the frame (Rule 1)
- [ ] L01 has 0 cast names, doesn't start with "Never", and isn't a world-rule opener (Rules 2–4)
- [ ] Stakes or clock stated by 0:06, and the stakes label is visible (Rules 5, 21)

**Pacing**
- [ ] Runtime ≤ 75 s, or longer with Kendal's request or ≥ 250 WPM (Rule 7): ___ s
- [ ] Measured WPM ≥ 200 (≤ 75 s) / ≥ 250 (> 75 s) (Rule 8): ___ WPM
- [ ] No beat gap over 13 s (Rule 9): longest ___ s
- [ ] No dead air over 18 frames; no character idle over 30 frames (Rule 10)
- [ ] Re-hook between 0:25–0:35 (Rule 11): at ___
- [ ] No set on screen over 20 s in a row (Rule 12)

**Story**
- [ ] Sayable as "KC has to ___ but ___" (Rule 13), or it's the allowed 1-in-3 exception
- [ ] Engine is not the gadget engine twice in a row (Rule 14)
- [ ] KC makes the winning move (Rule 15)
- [ ] Plant before 0:15 pays off (Rule 16)
- [ ] Twist or loop last line; last shot matches frame 1 (Rule 17)
- [ ] No filler lines; catchphrases ≤ 1 each (Rule 18)

**Look**
- [ ] Brightness log passes (Rule 19)
- [ ] ≥ 4 face-fills; swaps on emotional lines; listeners react (Rule 20)
- [ ] Stakes label changes ≥ 2 times (Rule 21)
- [ ] No clipping, flicker, floating props or door walk-throughs; held items stay; distinct outfits; ≤ 5 visible (Rule 22)
- [ ] No foreground blocking; exteriors ≤ 24 frames

**v2.1 additions (Dec 10, after the EP32 review; new episodes only)**
- [ ] **Not washed out:** every shot has real contrast and color (warm key 3–4× the fill, cast shadows, colored rim, walls not all cream). Codex's `check_look` measures it.
- [ ] **No camera held longer than 75 frames** in dialogue. The hook shot is ≤ 60 frames. No shot reused except the loop-ending shot.
- [ ] **The hook moves:** the spectacle hits ≥ 3 poses in the first 3 s, and its effect is dense (a real blizzard, not a few dots).
- [ ] **The stakes label is readable on a phone:** ≥ 4.5% of frame height, white/yellow on a dark plate, shows a **number that changes**, and never reports something before it happens.
- [ ] **No arms-out talking:** no speaker holds both arms raised symmetrically for more than 12 frames.
- [ ] **No filler:** "Yo Wayne, where's my…", "Relax, Urkel", "Let me explain" are out. "Urkel" at most once, "gang" at most twice.
- [ ] **The story finishes in this episode:** a climax plus KC's winning move. No "to be continued" unless Kendal asked for a two-parter.
- [ ] **The sound has punch:** loudness range ≥ 3 LU; music ducks ≥ 6 dB under lines; impacts are ≥ 3 LU louder than the second before; one short hush before the big reveal.
- [ ] **Sets are dressed:** ≥ 8 props and ≥ 2 wall details per interior, ≥ 2 extras in common rooms and exteriors, and real-detail vehicles and buildings (no block placeholders).
- [ ] **The script header's word count and runtime are measured, not guessed.**

**Package** (from SEND-TO-ALL)
- [ ] 1080×1920, 30 fps, H.264/AAC, −14 LUFS / −1.5 dBTP measured
- [ ] Captions 1–3 words, ≥ 0.45 s, new font and color, off faces at the hook, not over the stakes label
- [ ] 8 cover frames at the end; main and alternate covers; SRT matches
- [ ] Upload notes: 3 titles without cast names, description, 3 hashtags, researched tags
- [ ] Packed .blend matches the delivered revision

---

## 7. Titles (Ideas drafts, Observer finalizes)
- **Formula:** "My [Roommate / RA / Best Friend / Dorm] [impossible thing]" or "We [impossible thing] Before [RA deadline]".
- **No cast names.** "My Best Friend…" and "My Roommate…" titles did 23–27k. "Mir Drank…" did 1k.
- ≤ 60 characters, ≤ 2 emojis, keep the #roblox tags.
- ✅ "My Roommate's Robot Vacuum Ate Our Dorm Before Room Checks"
- ❌ "Mir's Vacuum Goes Crazy 😂😂😂 (Part 1)"

---

## 8. Banned list (instant RETURN)
- Cast names in L01; L01 starting with "Never"; any world-rule opener ("In my/this world", "In this town", "At my college, if you…"); "Let me explain".
- Time-and-place readout lines ("2:00 a.m., Miller Hall").
- Arms-out stand-and-talk; any character idle over 30 frames; dead air over 18 frames; silent holds used to reach a runtime.
- Frame 1 showing a building exterior, the back of a head, or a tiny spectacle.
- Dark, murky shots.
- Endings: generic "Should I patent that?"-style tags, the same closer as the last episode, a button longer than 3 s after the climax, "Like for Part 2", two-parters.
- Changing a recurring character's look, voice or core trait without Kendal's OK. Copying anything specific from Regular Show (characters, catchphrases, designs, plots).
- The Dean, luck or "it just stopped" solving the problem.
- Cast names in titles.
- Clipping, flicker, floating props, walking through closed doors, items vanishing from hands.
- (Added Dec 10 after EP32) Flat, washed-out "preview render" lighting. A frozen hook shot. A tiny or status-only stakes label. Episodes that stop at the halfway point. A flat mix with no impact. Placeholder block cars and buildings. Script headers with guessed numbers.

---

## 9. Worked example (pattern to copy, not a real approved script)

**Premise:** KC has to finish room checks in 60 seconds, but a robot vacuum is eating the dorm.
**Engine:** (d) confiscation closet item. **Stakes label:** a door sign, "ROOM CHECK IN 0:60" → 0:30 → 0:03.
**Plant:** Wayne's 1974 maintenance clipboard on the wall (shown at 0:05).

| ID | Speaker | Line | Action / Camera (Blender) |
|---|---|---|---|
| L01 | KC (VO) | "This robot vacuum just ate a whole couch, and room checks start in sixty seconds." | **Frame 1:** LOW_ANGLE_WIDE, 32 mm, cam 0.8 m. A huge vacuum (rescaled 3×) in the top half, a couch half-sucked in, cushions flying. KC and Michael in the lower third with PanicSweat faces, leaning back 15°. A 3-frame snap-zoom at 0. |
| L02 | Michael | "The Dean is already on the second floor." | OTS_DIALOGUE. Michael flips open the RA Code book (prop in use) and points at the door sign. Stakes label pops in: "ROOM CHECK IN 0:60". KC whips his head toward the door (6-frame turn), Annoyed swap. The clipboard is visible on the wall behind (the plant). |
| S01 | SILENT BEAT | — | 20 frames: the vacuum swallows a desk lamp. Hit-stop 2 frames, damped shake 12 frames. Mir, in the background, slowly backs out of frame. |
| … | | | B2: Mir admits he took it out of the confiscation closet. B3: it chases them into the laundry room (new set). B4 at 0:30: it spits out a *second* vacuum. |
| L(B6) | KC | "Gang, 1974 vacuums have a reverse switch." → *(Wayne's clue line)* → KC kicks the switch | B6: KC sprints, plants, and kicks the switch (impact hit-stop + shake). Everything blasts back out and lands neatly. Stakes label: "0:03". |
| L(last) | KC (VO) | "Room passed. The Dean's clipboard didn't." | **Last shot:** same camera as frame 1. The vacuum now has the Dean's clipboard half-sucked in, the same pose as the couch at frame 1. Loop. |

---

## 10. Decisions from Kendal (Dec 8, 2026)
1. **World-rule openers: BANNED** (Kendal, Dec 8). He wants the show different from the overcrowded "In my world" series. Event style only. See Rule 4.
2. **Mir = "Meer"** (Kendal, Dec 8). See 5.4 step 2.
3. **Still open: a short wordless skit test** (30–40 s, top banner "POV: your RA does room checks 💀"). The niche's skit channels get 40–78M with this. Make one only if he asks.
