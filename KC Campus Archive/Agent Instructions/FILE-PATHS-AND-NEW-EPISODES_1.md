# File locations and creating a new episode

Updated for Kendal on November 22, 2026.

Use this file with SEND-TO-ALL-FOUR-AGENTS.md and your agent's numbered role prompt. It identifies the actual production files on Kendal's computer, explains which program writes each output, and shows how to start a new episode.

EP14 is used below as a naming example. Its title, script, and production work have not been created by this documentation update. Substitute the episode Kendal actually requests.

## Project root and path conventions

The main production project is located at this absolute path.

~~~text
C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show
~~~

For PowerShell commands, initialize these task-specific variables.

~~~powershell
$project = 'C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show'
$voicePython = 'C:/Users/kenda/Desktop/Side Hussle/Youtube/_voice-lab/.venv/Scripts/python.exe'
$systemPython = 'C:/Users/kenda/AppData/Local/Programs/Python/Python313/python.exe'
$ffmpeg = 'C:/Users/kenda/AppData/Local/Programs/Stremio/ffmpeg.exe'
$ffprobe = 'C:/Users/kenda/AppData/Local/Programs/Stremio/ffprobe.exe'
Set-Location -LiteralPath $project
~~~

All paths beginning Scripts/, Audio/, Videos/, production/, or Agent Instructions/ are relative to $project. Resolve them with Join-Path. Quote complete paths because several directory names contain spaces. Python's pathlib accepts the forward-slash Windows paths used here.

An agent on another machine needs a copy or mounted version of the project and access to the required tools. Record its replacement project root and update environment-specific tool paths. Preserve the directory relationships because Python modules resolve inputs from their own file locations.

## Where to find the approved videos, scenes, and scripts

These existing files are the first references to inspect.

| Purpose | Absolute path |
|---|---|
| Approved EP12 finished video | C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/Videos/EP12/KC-Campus-Show-EP12-The-Snow-Day.mp4 |
| Approved EP12 packed scene | C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/Videos/EP12/The Snow Day.blend |
| EP12 source build | C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/production/blender/ep12.py |
| EP12 production script | C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/Scripts/ep12_the_snow_day_KC.md |
| Latest EP13 finished video | C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/Videos/EP13/KC-Campus-Show-EP13-The-Sub-Level-Laundry-Portal.mp4 |
| EP13 delivered packed scene | C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/Videos/EP13/The Sub-Level Laundry Portal.blend |
| EP13 working scene | C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/production/blender/ep13.blend |
| EP13 source build | C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/production/blender/ep13.py |
| EP13 production script | C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/Scripts/ep13_the_sub_level_laundry_portal_KC.md |
| Actual returning voice parameters and exact transcripts | C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/Audio/EP13/sources.json |
| EP13 voice generation receipts | C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/Audio/EP13/voices.json |
| Frame timing and named action beats | C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/Audio/EP13/timeline.json |
| EP13 audit | C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/production/blender/renders/EP13/continuity.json |
| EP13 decoded final-video sample sheets | C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/production/blender/renders/EP13/master-readback-1.jpg, master-readback-2.jpg, and master-readback-3.jpg |
| EP13 upload file | C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/Videos/EP13/UPLOAD - EP13 The Sub-Level Laundry Portal.md |
| Current shared agent instructions | C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/Agent Instructions/SEND-TO-ALL-FOUR-AGENTS.md |
| Historical handoff and writer notes | C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/CODEX_HANDOFF.md and GEMINI_HANDOFF.md |
| Existing recurring cast notes | C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/Scripts/RECURRING_CAST.md |

In rows with several filenames, the first complete path supplies the directory for the remaining filenames. The current shared guide and actual episode assets resolve outdated cast or workflow entries in historical notes.

## Where the reusable Blender assets live

The library root is this directory.

~~~text
C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/production/blender/kc
~~~

| File or folder under production/blender/ | What to reuse |
|---|---|
| kc/rig.py | R6 mesh construction, returning cast definitions, hair, clothes, face materials, hand sockets. |
| kc/util.py | Geometry, collections, materials, and texture material helpers. |
| kc/anim.py | Keyframes, layered-action F-curves, poses, expressions, lipsync, cameras, and basic movement. |
| kc/acting_ep12.py | Snappy BACK-eased poses, contact helpers, evaluated transforms, and editable R6 armature creation. |
| kc/motion_ep09.py | Easing, root movement, prop motion, and motion utilities. |
| kc/walk_ep11.py | Planted R6 steps and continuous-route movement. |
| kc/acting_ep13.py | Latest cast color/wardrobe setup and an example of full contact-driven staging. |
| kc/sets.py | World, lighting, render defaults, and basic set materials. |
| kc/sets_ep09.py | City-campus and store examples when an episode needs that geography. |
| kc/sets_ep12.py | Snow Day campus/dorm setting. |
| kc/sets_ep13.py | Laundry room, corridor, washer door, intake valve, and utility-wall layout. |
| kc/props_ep13.py | Basket, detergent, wrench, clothing, and other laundry prop geometry. |
| kc/effects_ep12.py and kc/effects_ep13.py | Reusable effect construction and examples of script-driven visibility. |
| kc/camera_ep12.py and kc/camera_ep13.py | Coverage helpers and audio-aligned camera markers. |
| kc/render_ep09.py | Static scenery batching shared by later episodes. |
| kc/render_ep13.py | Episode-specific batching selection and cover composition. |
| tex/faces/ | Existing transparent face PNGs used by the rigs. |
| make_faces.py | Face texture generator and expression-index definitions. |

The full face-texture location is C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/production/blender/tex/faces/. Copy this folder together with the library when moving the source project. The packed delivery .blend includes its packed media.

Keep library imports intact when they intentionally reuse a helper from an older episode. The latest cast setup in acting_ep13.py applies changes over the base rig defaults. Preserve those locked cast settings when building new episodes.

## External tools and support files

These existing dependencies live outside the show folder.

| Dependency | Absolute path |
|---|---|
| Voice processing Python environment | C:/Users/kenda/Desktop/Side Hussle/Youtube/_voice-lab/.venv/Scripts/python.exe |
| Speech alignment support module | C:/Users/kenda/Desktop/Side Hussle/Youtube/_voice-lab/voice-script.py |
| General Python 3.13 interpreter | C:/Users/kenda/AppData/Local/Programs/Python/Python313/python.exe |
| FFmpeg | C:/Users/kenda/AppData/Local/Programs/Stremio/ffmpeg.exe |
| FFprobe | C:/Users/kenda/AppData/Local/Programs/Stremio/ffprobe.exe |
| Animated caption renderer | C:/Users/kenda/Desktop/Side Hussle/Youtube/Reddit Stories/_scraper/caption-frames.exe |
| Caption renderer source | C:/Users/kenda/Desktop/Side Hussle/Youtube/Reddit Stories/_scraper/caption-frames.cs |
| Blender Store launcher used by run-blender.ps1 | C:/Users/kenda/AppData/Local/Microsoft/WindowsApps/blender-launcher.exe |
| EP13 caption font | C:/Windows/Fonts/gadugib.ttf |
| EP12 caption font | C:/Windows/Fonts/LeelaUIb.ttf |
| Current cover font | C:/Windows/Fonts/impact.ttf |

The Blender wrapper is C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/production/blender/run-blender.ps1. Use the installed Blender runtime for bpy. The general Python interpreter handles filesystem work, while the voice environment supplies speech processing dependencies.

Keep service credentials in the runtime's secret mechanism. Generation receipts contain output metadata and IDs.

## Folder layout for every episode

Starting at $project, use the following naming pattern. EPNN means the upper-case episode ID, such as EP14. epNN means its lower-case code form, such as ep14. A script slug uses underscores. The MP4 title slug uses hyphens. The display title retains spaces.

~~~text
KC Campus Show/
  Scripts/
    epNN_title_in_underscores_KC.md
  Audio/
    EPNN/
      sources.json
      voices.json
      adam/
        KC.mp3
        Mir.mp3
        other-cast.mp3
      raw-cut/
      L01_KC_VO.wav
      L02_Mir.wav
      other-line-files.wav
      locked/
        L01_KC_VO.wav
        L02_Mir.wav
        other-locked-line-files.wav
      EPNN-mix.wav
      EPNN-bed.wav
      timeline.json
      word-times.json
      captions-timings.tsv
      captions.srt
  production/
    mix-epNN.py
    cover-epNN.py
    blender/
      epNN.py
      epNN.blend
      check_epNN.py
      kc/
        sets_epNN.py
        props_epNN.py
        acting_epNN.py
        effects_epNN.py
        camera_epNN.py
        render_epNN.py
      frames_epNN/
        f0001.jpg
        f0002.jpg
        additional-program-frames.jpg
      renders/
        EPNN/
          build.log
          continuity.json
          review/
          source-review/
          review-sheets-and-motion-checks
          supervisor.log
          frames.log
          cover.log
          review.log
  Videos/
    EPNN/
      KC-Campus-Show-EPNN-Title-With-Hyphens.mp4
      Title With Spaces.blend
      EPNN-captions.srt
      render-report.json
      UPLOAD - EPNN Title With Spaces.md
      EPNN Title With Spaces - tag research.md
      cover/
        raw-A.png
        raw-B.png
        Short-cover.png
        Short-cover-feed200.png
        alt-cover-title.png
        alt-cover-title-feed200.png
      cover-verify/
        tail-01.png
        additional-tail-checks.png
~~~

Only create the folders and review artifacts used by the actual episode. Several review images are produced by review-specific helper code, while build.log, continuity.json, and the supervisor logs have established writers. The generated working .blend belongs beside its build script. Copy the packed approved scene to Videos/EPNN/ at delivery.

## Creating a new episode's folders

Set the actual episode and title before executing the setup. This example uses EP14 and a placeholder title.

~~~powershell
$episode = 'EP14'
$episodeLower = $episode.ToLowerInvariant()
$scriptSlug = 'your_episode_title'
$displayTitle = 'Your Episode Title'
$videoSlug = 'Your-Episode-Title'

$relativeFolders = @(
    'Scripts'
    "Audio/$episode"
    "Audio/$episode/adam"
    "Audio/$episode/raw-cut"
    "Audio/$episode/locked"
    'production/blender/kc'
    "production/blender/frames_$episodeLower"
    "production/blender/renders/$episode"
    "production/blender/renders/$episode/review"
    "Videos/$episode"
    "Videos/$episode/cover"
)

foreach ($relativeFolder in $relativeFolders) {
    $folderPath = Join-Path $project $relativeFolder
    if (-not (Test-Path -LiteralPath $folderPath)) {
        New-Item -ItemType Directory -Path $folderPath | Out-Null
    }
}
~~~

A resume uses the existing episode folders. Inspect the current script, manifest, scene, timeline, checks, and render progress before continuing.

## Creating text, Markdown, JSON, and Python files

Use the coding tool's file editor or apply_patch to create a file at its exact intended path. Save text as UTF-8. Keep new episode code in production/ or production/blender/ according to the table below.

For a new text file from PowerShell, use the following pattern after filling $approvedContent with the required content.

~~~powershell
$scriptPath = Join-Path $project "Scripts/${episodeLower}_${scriptSlug}_KC.md"

if (Test-Path -LiteralPath $scriptPath) {
    Get-Content -LiteralPath $scriptPath
} else {
    [System.IO.File]::WriteAllText(
        $scriptPath,
        $approvedContent,
        [System.Text.UTF8Encoding]::new($false)
    )
}
~~~

$approvedContent must contain the actual approved script, including its shot table and matching Voice sheet. When the target already exists, read it and apply an intentional edit or resume from it.

For JSON, create a structured object and serialize it with Python json.dumps or PowerShell ConvertTo-Json. Validate it by parsing it again. Preserve numeric pitch and tempo values as numbers. Put voice configuration in sources.json, real generation metadata in voices.json, and generated timing in timeline.json.

Blender creates the .blend when epNN.py calls bpy.ops.wm.save_as_mainfile. FFmpeg assembly creates the final MP4. Those binary artifacts require their producing programs.

## Source files to create and what each contains

The following table gives full example destinations under the real project root. Substitute the approved script slug and episode.

| New file | How to create it and what to change |
|---|---|
| C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/Scripts/ep14_your_episode_title_KC.md | Ideas writes the exact approved script, stable IDs, cast, sets, actions, voice sheet, and sound cues. |
| C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/Audio/EP14/sources.json | Creator reuses voice parameters from Audio/EP13/sources.json and writes the new character transcripts and prompts. |
| C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/Audio/EP14/voices.json | Creator records the actual new generation receipts, model, and voice ID after generating speech. |
| C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/production/mix-ep14.py | Adapt production/mix-ep13.py for the new audio directory, script, output names, music sections, effects, gaps, and named beats. |
| C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/production/cover-ep14.py | Adapt production/cover-ep13.py for the episode's cover directory, headlines, colors, and composition. |
| C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/production/blender/ep14.py | Adapt ep13.py for the actual episode ID, title, paths, modules, cast, beat names, audio, review frames, and saved ep14.blend. |
| C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/production/blender/check_ep14.py | Adapt check_ep13.py for the real cast, line count, geometry, prop names, contacts, exits, and explicit effects gaps. |
| C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/production/blender/kc/sets_ep14.py | Create the episode's set geometry, measurements, lights, signs, doors, and solids. Reuse existing set construction helpers. |
| C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/production/blender/kc/props_ep14.py | Create new episode prop geometry with correctly located pivots and names. Reuse established shared props where applicable. |
| C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/production/blender/kc/acting_ep14.py | Write the new cast blocking, planted movement, poses, face beats, grip constraints, and prop transfers. Preserve returning cast settings. |
| C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/production/blender/kc/effects_ep14.py | Define new effects and their named timeline triggers. Reuse existing effect helpers. |
| C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/production/blender/kc/camera_ep14.py | Define the episode's actual audio-aligned shot ranges, cameras, tracking, and impact shake. |
| C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/production/blender/kc/render_ep14.py | Define episode-specific scenery batching and cover poses/cameras. |
| C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/Videos/EP14/UPLOAD - EP14 Your Episode Title.md | Adapt the EP13 upload document with episode-specific titles, description, sourced tags, caption/cover notes, and measured final duration. |
| C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/Videos/EP14/EP14 Your Episode Title - tag research.md | Save the actual research queries, results, sources, and observation date. |

A copied module is the starting structure. Finish its new story-specific implementation before execution. Create modules only when the episode needs them.

To copy a reference into a new destination while preserving an existing destination, use this pattern.

~~~powershell
$sourcePath = Join-Path $project 'production/mix-ep13.py'
$destinationPath = Join-Path $project "production/mix-$episodeLower.py"

if (Test-Path -LiteralPath $destinationPath) {
    Get-Content -LiteralPath $destinationPath
} else {
    Copy-Item -LiteralPath $sourcePath -Destination $destinationPath
}
~~~

Then edit the destination for the new episode. Review each inherited reference individually. An import from acting_ep12 or motion_ep09 may intentionally provide a shared helper. AUD, SCRIPT, scene episode_id, episode output names, and new episode-specific module imports must point to the actual new work.

## Building sources.json correctly

Start from the most recent returning voice parameters. For each character actually speaking in the new script, copy who, model, pitch or target_hz, applicable pitch bounds, tempo, and the raw output filename convention.

Replace text with all of that character's new spoken lines in script order. Replace prompt with the new lines and appropriate delivery tags. Review line_pitch overrides against the new line IDs. Keep paths like adam/KC.mp3 relative to the new Audio/EPNN/ directory.

voices.json records newly returned generation information. Save the actual raw speech to Audio/EPNN/adam/. Keep transcripts, generated MP3s, and receipt IDs consistent with the episode.

If a new character has no established voice configuration, select it under the episode's instructions and record that decision for future continuity.

## Registering the new episode with the shared programs

The existing EP12/EP13 helpers contain explicit episode selections. Creator must adapt them for the new episode before running the full pipeline.

| Existing file | Required registration or review |
|---|---|
| production/mix-ep12.py | Its reusable plan() currently expects L01 through L19. Support the actual approved IDs when the new script differs. Pass the episode's real explicit silent gaps. Keep existing callers working. |
| production/captions-ep05.py | Add the new font to width_fonts, add the episode to lock_captions and relevant source-alignment fallback handling, and measure at the same font size used in assembly. |
| production/blender/render_ep06.py | Add the title to TITLES, add the new cover function dispatch, add the new scenery-batching dispatch, and choose the new episode's review/source-render settings and frame quality explicitly. |
| production/assemble-ep05.py | Add an EPISODES entry with title slug, font path, font name, and highlight color. Set the new caption size, spatial cleanup, encoding choices, and upload-only handling. |
| production/complete-ep12.ps1 | Add the new Episode ValidateSet entry and episodeTitle mapping. Set the actual line-count expectation and add episode-specific contact/exit checks in Assert-Continuity. Its current else branch applies EP13's washer and wrench checks. Replace that assumption with explicit handling for the new episode. |

Use new episode modules for its actual content. Shared-helper edits should preserve existing episode behavior.

Before rendering, inspect the new scripts for inherited references to old episode output directories, cast members, props, and action beats. Check Python syntax and parse JSON inputs. Build and audit the saved scene, then confirm it wrote the new episode's files.

## Which program writes each generated output

| Producer | Outputs and destinations relative to $project |
|---|---|
| ElevenLabs generation and result retrieval | Audio/EPNN/adam/*.mp3 and actual metadata saved in Audio/EPNN/voices.json. |
| production/cut-lines-ep05.py | Audio/EPNN/raw-cut/ and Audio/EPNN/L##_Character[_VO].wav. |
| production/mix-epNN.py | Audio/EPNN/locked/*.wav, EPNN-mix.wav, EPNN-bed.wav, and timeline.json. |
| production/captions-ep05.py | Audio/EPNN/word-times.json, captions-timings.tsv, and captions.srt. |
| production/blender/epNN.py | production/blender/epNN.blend and production/blender/renders/EPNN/build.log. |
| production/blender/check_epNN.py | production/blender/renders/EPNN/continuity.json. |
| render_ep06.py in review mode | production/blender/renders/EPNN/review/f####.jpg. |
| render_ep06.py in source-review mode | production/blender/renders/EPNN/source-review/f####.jpg. |
| render_ep06.py in frames mode | production/blender/frames_epNN/f####.jpg and production/blender/renders/EPNN/frames.log. |
| render_ep06.py in cover mode | Videos/EPNN/cover/raw-A.png and raw-B.png, plus the cover log. |
| production/cover-epNN.py | Videos/EPNN/cover/Short-cover.png, Short-cover-feed200.png, and alternate cover outputs. |
| production/assemble-ep05.py | Videos/EPNN/KC-Campus-Show-EPNN-Title-With-Hyphens.mp4, render-report.json, and cover-verify/ tail images. |
| production/complete-ep12.ps1 after registration | production/blender/renders/EPNN/supervisor.log and final copies of the SRT and packed .blend in Videos/EPNN/. |
| Ideas, Director, Creator, or Observer as assigned | The episode script, human-readable review notes, real tag research, and upload document in their relevant episode directories. |

If the supervisor is bypassed during recovery, finish its final copy steps explicitly. Copy Audio/EPNN/captions.srt to Videos/EPNN/EPNN-captions.srt. Copy the final packed production/blender/epNN.blend to Videos/EPNN/Title With Spaces.blend.

## Running the new episode after implementation and registration

Use the variables initialized above and the actual completed new files.

~~~powershell
$scriptRelative = "Scripts/${episodeLower}_${scriptSlug}_KC.md"
$audioRelative = "Audio/$episode"

& $voicePython (Join-Path $project 'production/cut-lines-ep05.py') $scriptRelative $audioRelative
if ($LASTEXITCODE -ne 0) { throw 'Speech processing failed.' }

& $voicePython (Join-Path $project "production/mix-$episodeLower.py")
if ($LASTEXITCODE -ne 0) { throw 'Mix generation failed.' }

& $voicePython (Join-Path $project 'production/captions-ep05.py') $scriptRelative $audioRelative
if ($LASTEXITCODE -ne 0) { throw 'Caption generation failed.' }

Push-Location -LiteralPath (Join-Path $project 'production/blender')
try {
    & powershell -NoProfile -ExecutionPolicy Bypass -File 'run-blender.ps1' -Script "$episodeLower.py" -TimeoutMin 20
    if ($LASTEXITCODE -ne 0) { throw 'Blender launch or execution failed.' }

    Get-Content -LiteralPath "renders/$episode/build.log"

    & powershell -NoProfile -ExecutionPolicy Bypass -File 'run-blender.ps1' -Blend "$episodeLower.blend" -Script "check_$episodeLower.py" -Args '1'
    if ($LASTEXITCODE -ne 0) { throw 'Blender audit launch or execution failed.' }

    & powershell -NoProfile -ExecutionPolicy Bypass -File 'run-blender.ps1' -Blend "$episodeLower.blend" -Script 'render_ep06.py' -Args 'review'
    if ($LASTEXITCODE -ne 0) { throw 'Review render launch or execution failed.' }
} finally {
    Pop-Location
}
~~~

Read the resulting build log, saved scene timestamp, audit, and review images. The launcher wrapper can return after a Blender process that logged a script exception, so the output files and logs determine success.

After corrections and current validation, run the registered supervisor to completion.

~~~powershell
& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $project 'production/complete-ep12.ps1') -Episode $episode -Stage Validate
if ($LASTEXITCODE -ne 0) { throw 'Episode validation failed.' }

& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $project 'production/complete-ep12.ps1') -Episode $episode -Stage Render
if ($LASTEXITCODE -ne 0) { throw 'Episode rendering or packaging failed.' }
~~~

The full workflow, required reviews, cover creation, export checks, and delivery conditions remain in SEND-TO-ALL-FOUR-AGENTS.md.

## Finding files and checking current work

Run these read-only searches from the main project root.

~~~powershell
rg --files Scripts
rg --files production -g '*.py' -g '*.ps1'
rg --files 'Agent Instructions'
Get-Content -LiteralPath (Join-Path $project "Audio/$episode/timeline.json")
Get-Content -LiteralPath (Join-Path $project "production/blender/renders/$episode/continuity.json")
Get-Content -LiteralPath (Join-Path $project "production/blender/renders/$episode/supervisor.log") -Tail 12
Get-ChildItem -LiteralPath (Join-Path $project "production/blender/frames_$episodeLower") -File
Get-ChildItem -LiteralPath (Join-Path $project "Videos/$episode")
~~~

Use the exact reported path in every agent handoff. Include the episode ID, source revision, current outputs, completed checks, remaining defects, and next step so another agent can continue from the actual files.

