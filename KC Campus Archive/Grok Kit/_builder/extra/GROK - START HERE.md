# GROK — KC Campus Show: Script In, Video Out

> Everything is in one file: `KC-Campus-Show-Grok-Kit.zip`. Unzip it to `/opt` (setup step S1), and this guide is at `/opt/kc/GROK - START HERE.md`. The code, the reference images (`/opt/kc/reference/`) and the full rule docs are all inside it.

Kendal sends you a **script** (and sometimes **reference images**). You send him back **one zip** containing the finished Short. That's the whole job.

Everything lives in `/opt/kc`. Two commands do the heavy work:

```
bash /opt/kc/make-episode.sh NN          # part 1: voices, mix, captions, build, all checks, preview sheet
bash /opt/kc/make-episode.sh NN render   # part 2: render, covers, final MP4, checks, tags, zip
```

Your work is writing the files those commands need, then fixing whatever they stop on. When one stops, it prints exactly what to fix: fix that thing and run the same command again.

**Never:**

- upload to YouTube;
- touch EP01–EP33 (they're finished);
- spend money beyond ElevenLabs voice characters;
- edit a check to make it pass;
- say you checked something you didn't.

---

## SETUP (first time only)

You need Ubuntu 22.04 or 24.04 with sudo, internet and about 25 GB free disk. **A GPU is strongly recommended:** about 2.5 hours per episode with one, possibly all day without. If your terminal doesn't meet this, tell Kendal and stop.

| Step | Do this |
|---|---|
| **S1** | `sudo unzip -o KC-Campus-Show-Grok-Kit.zip -d /opt && sudo chown -R "$(id -u):$(id -g)" /opt/kc` |
| **S2** | `bash /opt/kc/setup.sh` (installs Blender 5.3.1, ffmpeg, PowerShell, the caption renderer, Python voice tools and fonts; 10–30 min) |
| **S3** | Ask Kendal to type `echo 'export ELEVENLABS_API_KEY=HIS_KEY' >> ~/.bashrc && source ~/.bashrc` into your terminal **himself**. Never see, print or repeat the key. |
| **S4** | `bash /opt/kc/smoke-test.sh`: every line must say OK. Then open `/opt/kc/reference/00-CAST-who-is-who.jpg` and the line-up it rendered; the characters should match. |

---

## EVERY EPISODE (Kendal says "make episode NN" + a script)

Look at `/opt/kc/reference/` first (the README there explains every image). **EP12 is the look to match. EP32 is the look to avoid.**

`SHOW` means `/opt/kc/Youtube/Shorts Rebrand/KC Campus Show`. Always quote it, because the path has spaces.

### 1. Start it

```
bash /opt/kc/new-episode.sh NN "short-slug"        # e.g. 34 "dorm-heist"
```

If Kendal sent images, save them in `$SHOW/Videos/EPNN/ref-from-kendal/`.

### 2. Save the script

Save it at the path `new-episode.sh` printed, in the **same layout as `$SHOW/Scripts/ep33_santa_laser_shootout_KC.md`**:

- the table `| ID | Set | Speaker | Line | Delivery | Action |`;
- a `## Voice sheet` section with one line per row, like `L01 KC (VO): ...` or `L04 Mir: ...`.

Keep Kendal's words. Fix only these, and list every fix in your report:

- **Line 1 = the hook:** something big happening right now. **No names in line 1. Never "In my college, if you…"** (Kendal bans world-rule openers).
- About **75 s**. Something new every ≤ 13 s. **KC solves it.** End on a twist or callback, with a last line of ≤ 3 s.
- **No two-parters or "Part 2"** unless Kendal asked for one.
- People talk like 19–20-year-olds (bro, nah, lowkey). Mir roasts Michael ("Urkel", at most once). Wayne says "gang", at most 2 times. "You're fired" belongs mid-episode, never as the ending.
- If the header has word count / runtime numbers, they must be true.

### 3. Voices → `$SHOW/Audio/EPNN/sources.json`

Every character is ElevenLabs **Adam**. Make one entry per speaking character:

- `text`: all of their lines in order;
- `prompt`: the same lines, one per line;
- the settings from **VOICES** below;
- `file`: `adam/<Name>.mp3`.

Copy the shape from `$SHOW/Audio/EP33-example/sources.json`.

**Mir is said "Meer":** write `Meer` in the sources.json text, and keep `Mir` in the script.

### 4. Story check, then run part 1 for the first time

Fill in the `.TODO` file `new-episode.sh` made, using real line IDs, and save it as `$SHOW/Audio/EPNN/story-gate.json` (without `.TODO`).

```
bash /opt/kc/make-episode.sh NN
```

Part 1 makes the voices, then **stops on purpose** and asks you to write the mix (step 5). Later it stops again and asks for the scene (step 6). Each time, do the step, then run the same command again.

### 5. Music + timing → `$SHOW/production/mix-epNN.py`

This is a copy of EP33's mix. Change it for this story:

- the gap after each line;
- the music sections and sound effects (all generated in code; reuse what is there);
- the named `beats` the animation syncs to;
- the audio-check evidence: a music stem saved before ducking and one after, `impact_beats`, `biggest_reveal_beat`, and a 0.3–0.6 s `hush` right before the reveal (see `production/qa/V21-USAGE.txt`).

Then run part 1 again. It writes `Audio/EPNN/timeline.json` and the captions, then stops and asks for the scene.

### 6. Build the scene → `$SHOW/production/blender/epNN.py`

This is a copy of EP33's scene. Rewrite the **story parts** for the new script and keep the machinery:

- **Sets:** a college campus in a city, with clean painted walls and trim. Dress them: at least 8 props, 2 wall details and 2 background extras per set. Put each set far apart (x = 0, 30, …). No block-shaped placeholder props.
- **Cast:** returning characters via `rig.build('KC')` etc., looking exactly like `00-CAST`.
  - A new character gets an outfit nobody else has: no shared pants or collar, no names on shirts, and sleeves that cover the arms.
- **Blocking:** who stands where, timed to the line IDs and beats in `Audio/EPNN/timeline.json`.
- **Camera:** medium and wide shots like reference 03 and 08, at least 4 face-fills like 05, no shot held longer than 2.5 s (1.5 s in the hook), and a spectacle at frame 0 like 02.

Read `$SHOW/production/blender/kc/` (`rig.py`, `anim.py`, `util.py`, `camera_ep12.py`) and copy patterns from `ep33.py`, `ep32.py` and `ep12.py`.

**Hard rules.** Break one and it's a redo:

1. **No clipping, ever.** No body, prop, wall or furniture passes into another in any frame.
2. **No flicker:** offset touching surfaces by ≥ 5 mm.
3. Everyone looks the same in every shot.
4. Held items stay in the hand.
5. Doors open before anyone walks through.
6. **No idle standing or arms-straight-out poses.** Speakers gesture; action poses look like reference 07.
7. **Bright, colourful light** like EP12, never washed-out like EP32.
8. Key every object's starting visibility at frame 1.

### 7. Finish part 1

```
bash /opt/kc/make-episode.sh NN
```

Now it builds the scene and runs **every automatic check**. It stops on the first problem and tells you what to fix.

- Fix the **episode**, never the check.
- If the same check fails 3 times after real fixes, send Kendal the report text and what you tried.

When it says **PART 1 DONE**, open `contact-sheet.jpg` next to `reference/01-MATCH-THIS-EP12` and `10-AVOID-EP32`. If anything looks like EP32, fix `epNN.py` and run part 1 again. If you cannot view images, say so in your report.

### 8. Part 2

First edit `$SHOW/production/finish-epNN.py`:

1. Set `TITLE='Your-Title-With-Dashes'`.
2. Delete the `picture_provenance=...reused-prefix.json...` line.
3. Change the `'Santa Laser Shootout.blend'` file name to this episode's title.
4. Rewrite `source_script`, `decisions` and the `review` text honestly for this episode.
5. Pick a **new caption font** from `/opt/kc/fonts/` that isn't already in `/opt/kc/FONT-LOG.md`, plus a **new highlight colour**. Set `FONT`, `COLOR` and `captionFont`, then add a line to FONT-LOG.md.
6. Put the cover words in `covers()`: 2–3 huge words about the hook, like `reference/21-GOOD-cover-*`.

Then run:

```
bash /opt/kc/make-episode.sh NN render
```

This renders every frame; if it stops, run it again and it continues. Then it makes the covers, the final MP4 with captions and the cover as its last frames, measures it, and runs tag research.

**Look at** the cover, the `-feed200` cover and `check/final-contact.jpg`. The numbers must be 1080×1920 at 30 fps, about −14 LUFS, and LRA ≥ 3.

### 9. Upload sheet + zip

Write `$SHOW/Videos/EPNN/UPLOAD - EPNN <Title>.md`. Copy the EP33 one. It needs:

- 3 title options: no character names, spectacle first, under 60 characters;
- a description with `#robloxstory #robloxanimation #robloxshorts`;
- tags **only from the tag research file**;
- a pinned comment.

Then:

```
bash /opt/kc/deliver.sh NN
```

It prints `READY FOR KENDAL: /opt/kc/OUT/KC-Campus-Show-EPNN.zip`. Give him that file, or a download link, plus the **REPORT** below.

---

## VOICES (all ElevenLabs Adam; copy exactly)

| Character | Settings for sources.json | model |
|---|---|---|
| KC (narrator) | `"pitch": 1.45, "tempo": 1.3255` | `eleven_multilingual_v2` |
| Mir ("Meer") | `"target_hz": 236, "maximum_pitch": 1.87, "tempo": 1.25` | `eleven_v3` (can use `[excited]`, `[playful]`) |
| Michael | `"target_hz": 210, "minimum_pitch": 0.85, "maximum_pitch": 1.82, "tempo": 1.28` | `eleven_v3` |
| Wayne | `"target_hz": 158, "minimum_pitch": 0.85, "tempo": 1.36` | `eleven_multilingual_v2` |
| Terry | `"target_hz": 300, "maximum_pitch": 2.3, "tempo": 1.25` | `eleven_multilingual_v2` |
| Mr. M | `"target_hz": 186, "maximum_pitch": 1.72, "tempo": 1.2` | `eleven_multilingual_v2` |
| Dean Vance | `"pitch": 0.78, "tempo": 1.15` | `eleven_v3` |
| Caldie | `"target_hz": 265, "minimum_pitch": 0.9, "maximum_pitch": 2.02, "tempo": 1.1` | `eleven_v3` |
| New young woman | `"target_hz": 270, "maximum_pitch": 2.0, "tempo": 1.19` | `eleven_v3` |
| New big / old / villain man | `"pitch": 0.72–0.91, "tempo": 1.04–1.22` | `eleven_v3` |

**No accents.** A new character must sit at least 15 Hz away from everyone else in their scenes; put the settings you chose in your report.

---

## IF SOMETHING BREAKS

| Problem | Do this |
|---|---|
| A check FAILED | Read the newest file in `$SHOW/production/blender/renders/EPNN/`. Fix the episode. Re-run. |
| Blender stopped or a report is missing | Read `$SHOW/production/blender/renders/blender-*.log`. A Python traceback there is the real error. |
| Render died part-way | Run part 2 again; it resumes. Don't rebuild the scene mid-render (that restarts it). |
| Lines "not found" when cutting | Make the sources.json text match the voice sheet word for word, delete that character's mp3, re-run part 1 |
| ElevenLabs 401 or out of quota | Stop and tell Kendal |
| GPU / EGL errors | `sudo apt install -y libegl1 libgl1-mesa-dri mesa-vulkan-drivers` |

**More detail, only when you need it:**

- `$SHOW/Agent Instructions/AGENT PLAYBOOK - Creative Standard v2 (Dec 2026).md`: all the creative rules.
- `$SHOW/CODEX_HANDOFF.md`: the full pipeline history.
- `$SHOW/production/qa/V21-USAGE.txt`: what each check needs.

Those docs were written for Windows. On your machine:

- `C:\Users\kenda\Desktop\Side Hussle\Youtube\` = `/opt/kc/Youtube/`
- `powershell` = `pwsh`

---

## REPORT (send with every zip)

```
EPNN "<Title>" — READY: /opt/kc/OUT/KC-Campus-Show-EPNN.zip
Length __ s | Loudness __ LUFS, LRA __ | Caption font + colour: ___ / #____
Hook: "..."
Script changes I made + why: ...
New characters / voice settings: ...
Checks: all PASS? (list any I couldn't pass)
I looked at: contact sheet (y/n), cover + feed200 (y/n), final-contact (y/n), Kendal's reference images (y/n/none sent)
I could NOT check: (e.g. listening — I measured audio only)
```
