# KC Campus Show: production repo (EP34, EP35, EP36)

Private working copy of Kendal's **KC Campus Show** YouTube Shorts production (@kcstorymode).
Pipeline: Roblox-style characters -> Blender -> captioned 1080x1920 30 fps Short (60-68 s).

It exists so Kendal (or Claude Code) can pick up the work if the supervising agent runs out of usage.
The repo root **is** the show folder (`SHOW`). On the original Linux box that folder was
`/opt/kc/Youtube/Shorts Rebrand/KC Campus Show`.

Episodes in scope:
- **EP34** "We Tried To Catch Santa On Camera At Midnight"
- **EP35** "Our Hall Director Got Fired Protecting Us"
- **EP36** "Never Roast The Strongest Resident On Move-Out Day"

## Claude's memory (read this first)
- `CLAUDE.md` is the standing rulebook: hard rules, the approved quality bar, the 8-point camera/staging checklist and known pitfalls.
- `.claude/skills/kc-episode/` is the step-by-step episode skill (`SKILL.md`, `epNN_template.py`, sample helpers).
- Both load automatically when you run `claude` **from this repo root**. `AGENTS.md` is the same standard for Codex, and `GEMINI.md` points to it.
- Chat AIs without file access: give them `handoff/deliver/KC-Campus-Show-AI-Agent-Standard.md` (or the PDF) plus its starter prompt.
- Latest progress log: `handoff/PROGRESS.md`. Claude task briefs and reports: `handoff/diag/`.

## Current status (snapshot of Dec 11 2026, about 8:30 AM ET)
- **EP35 v5 is the APPROVED standard.** Kendal called the v5 sample "PERFECT" at 7:56 AM ET on Dec 11.
  Reference stills: `handoff/deliver/KC-v5-reference-stills/` and `handoff/preview-v5/` (all 9 v5 stills plus the strip).
- **Environment upgrade in progress.** At 8:12 AM ET Kendal asked to "100x the environment" in all three episodes before the final renders.
  Claude Code (brief `handoff/diag/ksc6/brief6.md`) is upgrading EP35 first; EP34/EP36 follow.
  Approval is by **stills (pictures) only**, not videos.
- **Final renders are on hold** until the environment upgrade is done and Kendal OKs the new-environment stills.
  Planned order: EP35, then EP34, then EP36.
- EP35 note: the last Validate run passed shots and clipping but `check_idle` FAILED ("idle: KC 76-106"). This was already in v5.
  EP35 motion was frozen by pointing `ep35.py` at `kc/v21_show_v5.py`.
- Final renders will run on Kendal's Windows laptop (his choice, Dec 11).

## Layout
| Path | What |
|---|---|
| `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.claude/` | Agent memory and rules |
| `production/blender/ep34.py`, `ep35.py`, `ep36.py` | Scene/animation scripts for the three episodes |
| `production/blender/ep3[456].blend` | Built scenes (Git LFS) |
| `production/blender/kc/` | Shared helpers (`v21_show.py`, `v21_show_v5.py`, `vivid.py`, `rig.py`, ...) |
| `production/blender/check_*.py`, `review_ep3[456].py` | Checks, stills and frame rendering |
| `production/blender/tex/` | Face/prop textures used when building |
| `production/{mix,captions,finish}-ep3[456].py`, `kc_mix_v21.py`, `kc_sfx_plus.py` | Audio mix, captions, covers/master, synthesized SFX |
| `production/complete-epNN.ps1`, `blender/run-blender.ps1` | Validate/encode supervisor and Blender launcher (Windows + Linux) |
| `Audio/EP3[456]/` | Voices (locked lines), mixes, music, caption timings, timeline (LFS for wav/mp3) |
| `Scripts/` | Episode scripts (voice sheets) |
| `Videos/EP3[456]/` | Upload/tag notes and covers only. Rendered MP4s are not in the repo |
| `handoff/` | PROGRESS.md, Claude briefs/reports, AI Agent Standard, Production Guide, v5 stills |
| `kit/` | Files that lived outside the show folder on the box: `fonts/`, `make-episode.sh`, `new-episode.sh`, `tools/caption-frames.py`, `voice-lab/voice-script.py`, `reference/` |

Not included: rendered videos (`*.mp4`), rendered frame folders (`production/blender/frames_*`),
render stills/logs in `production/blender/renders/` (only the small pipeline marker files are kept),
`__pycache__`, `*.blend1`, Claude `*.jsonl` logs, and the voice-lab Python venv (2.3 GB).

## Rendering locally on Windows
Install: **Blender 5.x** (the box used 5.3.1), **Python 3.12+** with `numpy scipy soundfile pillow`, **ffmpeg**,
**PowerShell 7** (`pwsh`) for the `.ps1` supervisors, and **Git LFS** (`git lfs install` before cloning, so the
`.blend`, audio and image files come down as real files, not pointers).

The laptop is a Surface Laptop 7 (ARM, 16 GB) that overheats on long renders. Render in batches and let it cool.
Frame batches resume: already-written frames are skipped.

Build, stills, checks (PowerShell; `cd` into the repo's `production\blender`):
```powershell
cd "<repo>\production\blender"
blender -b --factory-startup --gpu-backend opengl -P ep35.py            # build -> ep35.blend + renders/EP35/build.log
blender -b ep35.blend --gpu-backend opengl -P review_ep35.py -- stills 1031 1049 1115   # stills -> renders/EP35/stills/
blender -b ep35.blend --gpu-backend opengl -P review_ep35.py -- review  # review stills -> renders/EP35/review/
blender -b ep35.blend --gpu-backend opengl -P check_shots_future.py     # shots check (must end PASS)
Copy-Item ep35.blend ..\..\..\ep35-clipcheck.blend                      # clipping: run on a private copy
blender -b ..\..\..\ep35-clipcheck.blend --gpu-backend opengl -P check_clipping.py -- 1
```
Full-quality frame render, in batches (frames land in `production\blender\frames_epNN_<hash>\`):
```powershell
blender -b ep35.blend --gpu-backend opengl -P review_ep35.py -- frames 1 300
blender -b ep35.blend --gpu-backend opengl -P review_ep35.py -- frames 300 600
# ... continue to the episode end (Audio\EP35\timeline.json "end")
```
Or use the supervisor: `pwsh -File run-blender.ps1 -Blend ep35.blend -Script review_ep35.py -Args "frames 1 300"`.
On Windows it launches Blender through the Microsoft Store alias `blender-launcher.exe`.
Then covers and the captioned master:
```powershell
cd "<repo>"
python production\finish-ep35.py covers
pwsh -NoProfile -File production\complete-epNN.ps1 -Config production\episode-qa-ep35.json -Stage Encode
```
The Linux pipeline wrapper `kit/make-episode.sh NN render` does the same steps but is bash and uses `/opt/kc` paths.

### Absolute paths to change for your laptop
These scripts hard-code Linux box paths. Point them at this repo (forward slashes work in Python on Windows):
| File | Line / value | Change to |
|---|---|---|
| `production/finish-ep34.py` | `FONT='/opt/kc/fonts/LuckiestGuy-Regular.ttf'` | `<repo>/kit/fonts/LuckiestGuy-Regular.ttf` |
| `production/finish-ep35.py` | `FONT='/opt/kc/fonts/Bungee-Regular.ttf'` | `<repo>/kit/fonts/Bungee-Regular.ttf` |
| `production/finish-ep36.py` | `FONT='/opt/kc/fonts/Bangers-Regular.ttf'` | `<repo>/kit/fonts/Bangers-Regular.ttf` |
| `production/complete-epNN.ps1` | `$VoicePython='/opt/kc/Youtube/_voice-lab/.venv/bin/python'` | your Windows `python.exe` (the one with numpy/scipy/soundfile) |
| `production/cut-lines.py` | `LAB = Path(r"/opt/kc/Youtube/_voice-lab")` | `<repo>/kit/voice-lab` |
| `production/captions-ep3[456].py` | `LAB=ROOT.parent.parent/'_voice-lab'` | expects `voice-script.py` two folders above the repo. Copy `kit/voice-lab/voice-script.py` there, or change `LAB` to `ROOT/'kit/voice-lab'` |
| `.claude/skills/kc-episode/sample-assemble.sh` | `/opt/kc/fonts/...`, `/opt/kc/Youtube/Reddit Stories/_scraper/caption-frames.py` (now `kit/tools/caption-frames.py`), `/opt/kc/Youtube/Shorts Rebrand/KC Campus Show/Audio`, `/workspace/kc-renders/...` | repo `kit/` paths and a local output folder |
| `.claude/skills/kc-episode/sample-render.py` | `KC_SAMPLE_OUT` default `/workspace/kc-renders/diag/sample` | set `KC_SAMPLE_OUT` to a local folder |
| `production/blender/ep34.py` | preview branch saves to `/workspace/kc-renders/diag/ep34-preview.blend` (only when `KC_PREVIEW_NO_EXTRAS` is set) | a local folder, if you use that preview mode |
| `CLAUDE.md`, `.claude/skills/kc-episode/SKILL.md`, kit scripts | `SHOW="/opt/kc/..."`, `/opt/kc/make-episode.sh`, `/workspace/kc-renders/PROGRESS.md` | read as "the repo root", `kit/make-episode.sh`, `handoff/PROGRESS.md` |

Older EP01-EP33 scripts also contain `/opt/kc` paths. Leave them alone: EP01-EP33 are locked.
The `.blend` files use relative paths (`//tex/...` packed images, `//../../Audio/...` sounds), so they open fine anywhere.

Also note: `CLAUDE.md` rule 8 says to render on the box and never on the laptop. On Dec 11 Kendal said he is happy
to continue the renders on his own computer, so on the laptop that rule does not apply.
Captions are already generated for EP34-EP36 (`Audio/EPNN/captions-timings.tsv`), so the caption/voice steps only
need re-running if the voices or timing change.

## Voices (ElevenLabs)
- The voices for EP34-EP36 are already made and are in `Audio/EPNN/locked/`. Don't pay for them again.
- New voices need **your own** ElevenLabs key in the environment variable `ELEVENLABS_API_KEY`.
  Set it in your shell or Windows user environment. **Never commit it**, never paste it into a file in this repo, and never print it.
  `production/tts-elevenlabs.py` reads it from the environment.
- Run Claude Code with the keys unset, for example in Git Bash: `env -u ELEVENLABS_API_KEY -u GEMINI_API_KEY claude`.

## What Claude's cloud can and can't do
Claude Code on the web (claude.ai/code) can clone this private repo and edit code, scripts and docs, then commit.
It most likely **cannot run the Blender renders** (no Blender/GPU setup, and long jobs). Renders, builds and checks
that need Blender run on Kendal's laptop (or the original box).

## Rules that still apply
Never upload to YouTube. Never touch EP01-EP33. Never spend money beyond ElevenLabs voice characters.
Never edit a check to make it pass. Never claim a check you didn't run. Never commit secrets.
