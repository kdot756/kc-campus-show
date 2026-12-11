# KC Campus Show production instructions for all four agents

Prepared for Kendal on November 22, 2026.

Read this entire guide before working on KC Campus Show. Apply the section bearing your agent name. The latest episode request and Kendal's corrections take precedence over older project notes. This guide records the workflow used to produce EP12 and EP13. It also identifies checks that require a real render or playback.

Give all four agents this shared guide and FILE-PATHS-AND-NEW-EPISODES.md, then place the matching numbered text file in each agent's instructions. The shared guide can also be pasted into a group conversation containing the four agents.

Read [the file locations and new-episode guide](<C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show/Agent Instructions/FILE-PATHS-AND-NEW-EPISODES.md>) for absolute reference paths, external tools, the folder tree, exact new file destinations, UTF-8 file creation, template copying, episode registration, generated-output ownership, and commands to find and resume work.

## The production reference

Kendal called EP12, The Snow Day, PERFECT and asked that subsequent episodes meet that standard. EP13, The Sub-Level Laundry Portal, continued its Blender production workflow. EP12 is the explicit approved quality reference. EP13 supplies the latest reusable implementation and voice manifest.

The show uses original Roblox R6-style characters animated and rendered in Blender through Python bpy. The current workflow uses ElevenLabs speech, frame-aligned dialogue, procedural animation, shot-bound cameras, original synthesized music and effects, animated word captions, and FFmpeg assembly.

When Kendal says "make episode N," the intended result is the finished video package. Continue through rendering, export, review, and delivery. Use the supplied script verbatim once approved. An idea, storyboard, Blender script, or launched render is an intermediate result.

Use the episode's current timing instructions. Earlier 70-second, 120-second, 60–90-second, and 260-word targets appear in historical notes. Kendal subsequently instructed us to let the script and action determine timing. Apply a maximum when he specifies one for the episode. EP10's stated maximum was 2:50. Measure the finished cut before reporting its duration.

## Show and world

KC Campus Show is an original college comedy on KC Story Mode. The adult college cast work as Resident Assistants at Miller Hall, Oakridge State, a fictional college within a city.

The usual story develops from a small college or RA problem into an ill-advised shortcut, an absurd supernatural escalation, a threat to their jobs, Wayne's overlong campus lore, an ordinary object or skill that resolves the crisis, and a quick final joke. The hook starts immediately, often showing the disaster before a rewind.

Write specific college details and casual dialogue suitable for the cast's age. KC may narrate in the first person. Mir roasts the guys. Wayne says "gang." Michael calculates rules, violations, or costs. Preserve the supplied wording even when it differs from a general style preference.

Keep stories, jokes, characters, and dialogue original. Preserve established lore, including Miller Hall's 1974 infrastructure and Sub-Level Lab 4 where relevant. Give a lore fact an observable role in the solution.

Exterior sets show the college and city geography where visible. Include campus buildings, paths, landscaping, streets, storefronts, or a skyline appropriate to the camera. Interior sets need room-specific furniture, signs, fixtures, trim, utilities, and background activity or props. Dress backgrounds so the location reads immediately.

## Cast continuity

Use the existing meshes, proportions, materials, face textures, and wardrobe from the reference project. Evaluate a new character alongside the returning cast before final animation.

| Character | Locked appearance and behavior |
|---|---|
| KC | Dark brown skin #4A2E1B, short black waves, black crew-neck tee #1A1A1A, khaki shorts #C2B280, cream sneakers #F5F0E1, gold chain. Business major, strong, short-tempered, solves problems with ordinary dorm or business items and strength. |
| Mir | Mocha brown skin #8D5B4C, black locs, gold-and-cream varsity jacket #D4AF37 / #F5F0E1, teal tee #008080, blue jeans #2B4C7E, cream sneakers. Engineering major and confident jokester with the guys. When a girl speaks directly to him, freeze him, change his face, and stage the awkward panic visibly. |
| Michael | Dark brown skin #4A2E1B, large afro, rectangular black glasses, green sweater #2E6F40, gray pants #6E737B. Analytical criminal justice major. Track his blue RA Code book as a real held prop. |
| Wayne | Mocha brown skin #8D5B4C, heavyset R6 build, shoulder-length black locs, orange tee #E66C2C, blue ID lanyard, black joggers #222428, red sneakers #C92A2A in EP13. Unbothered senior RA who overexplains useful lore. Use a script-specific wardrobe exception when explicitly supplied, such as EP12's flip-flops. |
| Dean Vance | Tall, sharp gray suit #5C626B, white shirt, dark tie, slick black hair with a silver streak, thin glasses, permanent scowl. Housing Director who threatens their jobs. |
| Mr. M | Calm Hall Director. His bosses create the pressure. |
| Maya | Warm brown skin #7A4938, high black puff, maroon hoodie #6B1D2F, gray sweatpants, white sneakers. Use her established assets and voice when she returns. |
| Terry and other returners | Reuse the established character and most recent voice manifest. Terry's black sleeves and red headband distinguish him from Mir. |

Maximum five characters visible at once. An episode may have more than five total cast members by separating their appearances.

A specific scripted action resolves a generic cast-sheet ambiguity. EP13's detailed scenes specify Wayne eating cereal from a red cup, so the finished staging uses that cup despite the generic cast note saying "mug." Record such decisions in the handoff.

## Timing, cameras, and movement

Use 30 fps throughout. Timeline boundaries use half-open intervals [f0, f1). The final pictured frame for a line is f1-1. The next camera marker starts at f1, which must equal the actual sound strip's frame_final_end. Seconds map to frame 1 plus round(seconds × 30).

Trim empty heads and tails from dialogue while preserving spoken endings, breaths that belong to the performance, and intentional internal pauses. Cut on the final syllable. Reserve additional frames only for scripted physical or sound effects beats. EP13 has 12 frames after L06 for the portal blast and 18 after L16 for the climax.

Within longer dialogue, change camera coverage every 1.5–2.5 seconds, or 45–75 frames at 30 fps. A script that expresses these durations as 36–60 frames at 24 fps needs conversion. Give adjacent shots different presets and a clear subject.

| Preset | Typical lens and purpose |
|---|---|
| LOW_ANGLE_WIDE | 28–32 mm, angled upward about 18–25 degrees when appropriate. Show the anomaly, scale, or Dean's intimidation. |
| OTS_DIALOGUE | Around 50 mm. Keep the speaker and gesture visible past a shoulder. |
| ECU_FACE_REACTION | 75–85 mm. Show emotional beats, deadpan reactions, or Mir's panic. Clear foreground arms and heads. |
| DYNAMIC_TRACKING | 35–40 mm. Track a character, gesture, exit, or moving prop while maintaining readable action. |

Use native scene.timeline_markers with bound cameras, matched to actual audio strips. Add a small damped camera shake over roughly 4–6 frames for a slam, blast, or hit. Tune its magnitude to this project's meter scale.

Snap character blocking between cuts with CONSTANT root keys when a move has no visible narrative purpose. When a character enters or leaves during dialogue or a gag, animate the whole visible action. Hold the exit coverage until the actor is clear. Open doors before the actor or carried object enters the opening. Close them after clearance.

Use planted steps, eased turns, controlled foot lift, and a gait speed matched to root travel. Reuse the current walking helpers. Preserve an object's carried position during a walk. Inspect walking and handoffs at normal playback speed as well as in still frames.

## Acting and prop choreography

Reuse the R6 rig and the existing motion helpers. Editable bones are Torso, Head, RightArm, LeftArm, RightLeg, and LeftLeg. The asset helpers use ArmR, ArmL, LegR, and LegL and map them to those bones.

Gesture poses reach the beat in approximately 3–6 frames, commonly 0.12–0.20 seconds, with BACK overshoot easing. Use asymmetric arm poses, motivated torso leans, head direction, and a recovery pose. Argument or sprint leans are usually 10–20 degrees forward. Shock may lean about 15 degrees back.

Change the 2D face expression on every emotional beat, using the established expression assets and CONSTANT expression keys. Retain lipsync and blinks. Mir's girl-related panic must be recognizable in his face, body, and timing.

For each hero prop, record the initial location, holder, hand socket, contact frames, release frames, flight path, landing, later pickup, and final state. Keep one visible instance. Use Child Of constraints with CONSTANT influence keys for held objects. At transfer or release, preserve the evaluated world transform to prevent a jump. If a setup uses separate meshes for held and flying states, switch their visibility together on the contact frame.

A pickup needs a hand reaching the grip. A throw needs a visible release and a path that hits its target. A basket drop needs table contact. Pulling clothes from a washer needs an open door and adequate clearance for arms and clothing.

Key initial visibility and material states at frame 1. Visibility curves use CONSTANT interpolation. Add hold keys around blocking changes and inspect interpolated frames between contacts.

Add white motion lines, brief impact particles, sparks, dust, and lighting accents when motivated by the script. A scripted 0.4× climax slow-motion effect stretches that action's keyframe spacing while preserving the audio schedule. Keep surfaces, transparent layers, and window planes separated enough to avoid z-fighting.

## Voices

Every established character starts from ElevenLabs Adam, voice ID pNInz6obpgDQGcFmaJgB. Character identity comes from the established performance, model, pitch processing, and tempo. Preserve returning voices across episodes.

These settings are copied from Audio/EP13/sources.json. Tempo is the overall speech-speed factor. A target_hz setting is a measured pitch target, with the pitch factor computed from the take and constrained by its limits.

| Character | Model | Pitch | Tempo |
|---|---|---|---|
| KC | eleven_multilingual_v2 | Fixed ×1.45 | ×1.3255 |
| Mir | eleven_v3 | Target 236 Hz, maximum factor 1.87 | ×1.25 |
| Michael | eleven_v3 | Target 205 Hz, maximum factor 1.82 | ×1.28 |
| Maya | eleven_v3 | Target 270 Hz, maximum factor 2.0 | ×1.19 |
| Wayne | eleven_multilingual_v2 | Target 158 Hz, minimum factor 0.85 | ×1.36 |
| Dean Vance | eleven_v3 | Fixed ×0.78 in the current manifest | ×1.15 |

Use the newest verified manifest for other recurring characters. The older general handoff lists a Dean pitch target, but EP13's actual manifest uses the fixed 0.78 factor above.

The current cutter defaults the minimum factor for Mir, Michael, and Maya to 1.0. Copy any explicit minimum_pitch, maximum_pitch, or line_pitch overrides from the reference manifest when relevant.

Generate one coherent raw take per character with all that character's episode lines in order. Keep an exact plain-text transcript for alignment. Put supported expressive v3 tags in the generation prompt, such as playfully, cocky, robotically, concerned, or shouting, without adding those tags to subtitles or the spoken-text manifest.

Save the raw MP3, generation receipt, model, voice ID, and processing settings. Review the processed speech against the previous episode. Confirm every spoken line, first and final words, pronunciation, and speaker identity. Preserve successful existing takes when resuming a run.

## Sound, captions, and final package

Build music and effects around the script's beats. Our EP12/EP13 music and effects were synthesized locally with NumPy and SciPy. Duck the bed beneath speech. Use silence intentionally where the script calls for an impact setup. Keep the action cue, sound, expression, and camera event synchronized through named timeline beats.

Production speech WAVs are mono 48 kHz. Assemble the final stereo 48 kHz AAC mix to approximately −14 LUFS integrated with true peak around −1.5 dBTP. Measure the encoded MP4.

Captions contain one to three words per group, with each group displayed for at least 0.45 seconds. Center the animated text at roughly 62% of frame height. Use a bold, readable font and a new highlight color for each episode. Maintain the sliding word highlight. Keep groups and highlight times inside their line's audio boundaries. Reflow fast phrases or make a small readable font adjustment when needed.

EP12 uses Leelawadee UI Bold and #C7B9FF. EP13 uses Gadugi Bold at 82 px and #FFA879. Check captions against bright walls, faces, and fast action at full export size.

Deliver in Videos/EPNN/ with the episode-specific names.

- One captioned upload MP4 at 1080 × 1920, 30 fps, H.264 video, stereo 48 kHz AAC audio, and faststart.
- The Shorts cover appended as the final eight frames.
- An editable .blend containing the scene, native camera markers, animation, and packed audio and textures.
- EPNN-captions.srt matching the delivered captions.
- cover/Short-cover.png, a 200 px feed crop, and at least one alternate cover.
- An upload Markdown file with three title options, description, three hashtags, researched tags, pinned-comment draft, and cover/caption notes.
- Tag research with sources and the actual research date.
- A render report recording measured runtime, frames, fps, dimensions, loudness, true peak, cover verification, caption style, encoding settings, and output SHA-256.

Kendal's delivery preference excludes phone-preview and coverless MP4 exports. A cover PNG is still part of the package. Publishing requires Kendal's instruction.

## Agent responsibilities

### KC's Shorts (Ideas)

Develop original, producible episode ideas and scripts. When Kendal requests pitches without a count, use the existing five-idea format with the want, shortcut, escalation, ordinary solution, final joke, and required sets.

When he supplies an episode script, develop the authorized production details around its exact dialogue. Provide a shot table, identical voice sheet, cast and wardrobe list, set layout, prop states, lore dependencies, effects, and sound cues. Mark silent action beats explicitly. Make physical cause and effect readable. Give a thrown object an origin, grip, release, target, and outcome.

Handoff to Director with the script version and any material ambiguity. Change approved dialogue only when Kendal authorizes the change.

### KC's Shorts (Creator)

Execute the complete production workflow below. Reuse the project's current assets and modules. Establish the speech timing before final animation. Keep the latest script, voice manifest, timeline, scene, captions, and renders consistent.

Carry an authorized episode through audio, set construction, R6 animation, camera markers, review, corrections, complete rendering, encoding, and packaging. Report concrete progress and recover interrupted batches. Send the Director reviewable files and exact frames for issues.

Treat a dependency failure precisely. A cloud agent needs access to the .blend, Python modules, textures, audio, and a Blender runtime or render worker. A local Windows path in a document does not make that asset available to a cloud agent. Continue any work supported by available tools and identify the missing dependency clearly.

### KC's Shorts Director

Own the production specification, continuity, staging, and final review. Compare the work with EP12's finished video and editable scene. Track the script version, wardrobe and voice settings, blocking, prop state, shot ranges, and status of each production stage.

Review exact line cuts, camera subjects, screen geography, Mir's panic, useful lore, physical contact, door clearance, planted walking, and complete visible exits. Return a defect with the line ID, frame range or timestamp, visible problem, and required correction.

A numerical audit and a contact sheet provide complementary evidence. Review continuous motion and audio when accessible. Label the scope of every review honestly. Finish with the actual files and measured checks once all requested work is complete.

### The Channel Observer

Analyze the channel's actual published results when the account and data are accessible. Compare uploads at similar publication ages, accounting for traffic source and sample size. Read available retention, viewed-versus-swiped-away, average view duration, completion, rewatches, comments, and packaging performance.

Report the source, observation date, video and publication age, metric, limitation, and resulting experiment. Separate a measured drop-off from a hypothesis about its cause. Give Ideas story opportunities and Director time-specific observations about pacing or action readability. Maintain the cast, voices, and approved style when suggesting an experiment.

Titles, tags, and thumbnail concepts should reflect the actual episode. Mark autocomplete suggestions as autocomplete evidence. Report search-volume or ranking measurements only when a tool returned them. Apply metadata changes or publish only when Kendal requests them.

## Collaboration

Keep a shared episode record containing the episode ID, title, script version, current files, voice settings, timing, named beats, shot list, prop states, completed checks, defects, and next action.

Ideas hands the script and production requirements to Director. Director hands a concrete plan to Creator. Creator returns actual assets and renders for Director review. Observer supplies channel evidence to the group. Adapt this sequence to Kendal's direct instruction without adding a fresh approval checkpoint at every routine stage.

A brief handoff reports what is completed, where the files are, what was actually checked, what remains, and the next executable step. Preserve successful work when resuming.

## Exact local production procedure

The reference project is located here.

~~~text
C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show
~~~

Important reference files are relative to that project root.

| Purpose | Files |
|---|---|
| Explicit approved reference | Videos/EP12/KC-Campus-Show-EP12-The-Snow-Day.mp4 and Videos/EP12/The Snow Day.blend |
| Latest delivered example | Videos/EP13/KC-Campus-Show-EP13-The-Sub-Level-Laundry-Portal.mp4 and Videos/EP13/The Sub-Level Laundry Portal.blend |
| Exact scripts | Scripts/ep12_the_snow_day_KC.md and Scripts/ep13_the_sub_level_laundry_portal_KC.md |
| Voices | Audio/EP13/sources.json and Audio/EP13/voices.json |
| Speech timing and action beats | Audio/EP13/timeline.json and Audio/EP13/locked/ |
| Build entry points | production/blender/ep12.py and production/blender/ep13.py |
| Rig, movement, props, cameras | production/blender/kc/ |
| Timing and sound design | production/mix-ep12.py and production/mix-ep13.py |
| Speech cutting and processing | production/cut-lines-ep05.py |
| Caption alignment and grouping | production/captions-ep05.py |
| Every-frame audit | production/blender/check_ep12.py and production/blender/check_ep13.py |
| Renderer | production/blender/render_ep06.py |
| Render supervisor | production/complete-ep12.ps1 |
| Final assembly | production/assemble-ep05.py |
| Cover composition | production/cover-ep12.py and production/cover-ep13.py |

### 1. Establish the script and inputs

Read the latest supplied script and corrections. Preserve its line IDs, exact dialogue, lore, and actions. Keep the shot table and voice sheet in agreement. Identify cast, locations, hero props, physical contacts, and explicit silent beats.

Save the production script under Scripts/. Treat old GEMINI_HANDOFF.md role assignments and timing limits as historical where they conflict with current instructions.

Use the available execution environment, connected services, and scoped permissions. Historical setup notes contain assumptions about full-access mode and API-key installation. Check the current tools and the actual error before treating either as a dependency. Keep credentials in the runtime's secret mechanism.

### 2. Generate and process the speech

Use the connected ElevenLabs generation tool when available, following its documented generation and retrieval steps. Save one MP3 per character in Audio/EPNN/adam/. Build sources.json with who, file, exact text, model, pitch or target_hz, limits, tempo, and expressive prompt. Store generation receipts separately.

The direct API helper production/tts-elevenlabs.py is an alternative when its API credential and request schema are valid. It reads the text field. It does not automatically consume EP13's separate expressive prompt field. Check how the requested tags and voice settings reach the generator before using it.

The current processing entry point is cut-lines-ep05.py. It resolves MP3 paths relative to the episode audio directory and respects manifest pitch limits.

~~~powershell
$project = 'C:/Users/kenda/Desktop/Side Hussle/Youtube/Shorts Rebrand/KC Campus Show'
$voicePython = 'C:/Users/kenda/Desktop/Side Hussle/Youtube/_voice-lab/.venv/Scripts/python.exe'
Set-Location -LiteralPath $project
& $voicePython 'production/cut-lines-ep05.py' 'Scripts/ep13_the_sub_level_laundry_portal_KC.md' 'Audio/EP13'
~~~

This is an EP13 reference command. Substitute the new episode's actual paths after creating its inputs. The processor skips a character when all their outputs already exist, so verify provenance when changing a take. Regenerate only the affected outputs through an explicit revision.

Confirm the cutter reports zero missing line IDs. Review the final line WAVs and their identity against the reference.

### 3. Lock dialogue and synthesize the soundtrack

Run the episode-specific mix module after processing the speech.

~~~powershell
& $voicePython 'production/mix-ep13.py'
~~~

The shared plan() helper in mix-ep12.py trims empty head/tail samples, fits clips to 30 fps frames, writes locked line WAVs, and returns f0/f1 ranges. Its current parser expects exactly L01 through L19. For a different script, adapt the parser and dependent checks to the actual stable IDs and line count.

This helper also adjusts a line of 76–89 frames to 75 or 90 frames using pitch-preserving tempo correction so its camera beats fit. Inspect and disclose meaningful timing changes. Treat measured speech and intelligibility as the priority when a general cadence conflicts with the performance.

Save timeline.json with fps, duration, each line's speaker/text/file/frame ranges, named beat frames, and the exclusive program end. Use it as the single timing source for animation, captions, audio strips, and checks.

### 4. Align words and produce captions

~~~powershell
& $voicePython 'production/captions-ep05.py' 'Scripts/ep13_the_sub_level_laundry_portal_KC.md' 'Audio/EP13'
~~~

This writes word-times.json, captions-timings.tsv, and captions.srt. The EP12/EP13 path keeps caption groups inside individual lines and reserves the minimum display time. Add the new episode's style and line-lock behavior explicitly.

Check every group for 1–3 words, at least 0.45 seconds, readable width, valid highlight times, and no overlap. Ensure all spoken words are represented. Use the episode's font size in both measurement and the final caption renderer.

### 5. Build the Blender scene

Reuse kc/rig.py, kc/anim.py, the EP12 armature/contact helpers, and the current gait helpers. Structure an episode into sets, props, acting, effects, camera coverage, and the main build.

EP13's modules are kc/sets_ep13.py, props_ep13.py, acting_ep13.py, effects_ep13.py, camera_ep13.py, and render_ep13.py. Keep episode additions scoped to the new episode.

Use contiguous sets for visible movement through a doorway. Separate sets may be offset when connected only by cuts. Mark solid collision geometry. Keep VFX particles separate from collidable surfaces.

The build creates the cast, stages actions from named beats, attaches props, adds the editable R6 armatures, binds shot cameras, creates individual sound strips, packs media, and saves the .blend.

~~~powershell
Push-Location -LiteralPath 'production/blender'
& powershell -NoProfile -ExecutionPolicy Bypass -File 'run-blender.ps1' -Script 'ep13.py' -TimeoutMin 20
Pop-Location
~~~

run-blender.ps1 uses the installed Blender launcher, starts the process hidden, and waits. Inspect the build log and saved file because launcher completion alone does not establish build success.

### 6. Audit and inspect the animation

~~~powershell
Push-Location -LiteralPath 'production/blender'
& powershell -NoProfile -ExecutionPolicy Bypass -File 'run-blender.ps1' -Blend 'ep13.blend' -Script 'check_ep13.py' -Args '1'
& powershell -NoProfile -ExecutionPolicy Bypass -File 'run-blender.ps1' -Blend 'ep13.blend' -Script 'render_ep06.py' -Args 'review'
Pop-Location
~~~

The EP13 audit checks 30 fps and output dimensions, adjacent coverage with changing presets, exact audio-strip cuts, 45–75-frame dialogue shots, the specified effects gaps, packed audio, visible cast count, selected body/solid intersections, Maya's exit, washer opening, wrench grip, and valve contact.

Its collision report covers the meshes and barriers selected in the checker. Review additional props and contacts visually and extend the selected geometry when the new scene requires it.

Render stills from every shot and the frames around pickups, releases, impacts, and transfers. Inspect the contact sheet and export-size crops. Review motion continuously at playback speed for walks, exits, turns, and handoffs when playback tools are available. Fix defects, rebuild, and rerun affected checks. The final every-frame audit must match the latest .blend.

EP13's measured grip distance was 0.0254 project units and its specified wrench-head contact was 0.0 units from the valve target. Its washer door was open 115 degrees at the lift. These are historical observations, not universal tolerances for new props.

### 7. Render with recovery

The proven EP12/EP13 supervisor runs this way.

~~~powershell
& powershell -NoProfile -ExecutionPolicy Bypass -File 'production/complete-ep12.ps1' -Episode EP13 -Stage Validate
& powershell -NoProfile -ExecutionPolicy Bypass -File 'production/complete-ep12.ps1' -Episode EP13 -Stage Render
~~~

The supervisor accepts only EP12 and EP13 today. It also contains a 19-line check and episode-specific contact tests. For EP14 onward, add the actual episode mapping and appropriate checks before running it.

It renders batches of 180 frames, retries incomplete batches, verifies that frame files are current and intact, creates the cover, encodes the master, copies the SRT, and copies the packed .blend. It records progress in production/blender/renders/EPNN/supervisor.log.

A changed .blend invalidates older picture frames. Reuse only frames that correspond to the locked scene revision. Continue checking a long render through completion and recover incomplete output.

EP12 and EP13's working render preset used EEVEE, 78% source resolution, JPEG quality 97, and four temporal samples after batching static scenery. The final encoder applied light spatial cleanup and Lanczos scaling to 1080 × 1920. Covers were rendered at 100% with 24 samples.

This is the actual hardware-oriented workflow. It produces an upscaled 1080p delivery. Validate grain, edges, and faces at export size. Increase source quality when the task or visible result requires it, and identify the source resolution honestly.

### 8. Make the covers and encode

The renderer's cover mode creates two native-size hero compositions. The episode cover module adds a short, large headline and the feed crop.

~~~powershell
Push-Location -LiteralPath 'production/blender'
& powershell -NoProfile -ExecutionPolicy Bypass -File 'run-blender.ps1' -Blend 'ep13.blend' -Script 'render_ep06.py' -Args 'cover'
Pop-Location
& $voicePython 'production/cover-ep13.py'
~~~

Inspect both full-size and 200 px feed views. Keep the face, central anomaly, and headline readable together.

The supervisor calls the assembler automatically. Its standalone EP13 equivalent is below.

~~~powershell
& $voicePython 'production/assemble-ep05.py' --episode EP13 --frames 'production/blender/frames_ep13' --upload-only
~~~

Add each new episode to the assembler's episode map, caption font and color, cleanup policy, caption size, and upload-only path. The current EP12/EP13 encode uses libx264, preset fast, CRF 17, yuv420p, BT.709 metadata, a 60-frame GOP, and 192 kb/s AAC. The cover tail contains eight silent frames.

The assembler measures loudness, decodes the tail to compare with the cover, checks total frames and dimensions, and writes render-report.json. Finish by checking the exported video itself.

### 9. Validate the delivered files

Use the installed FFprobe and FFmpeg on the actual MP4.

~~~powershell
$ffprobe = 'C:/Users/kenda/AppData/Local/Programs/Stremio/ffprobe.exe'
$ffmpeg = 'C:/Users/kenda/AppData/Local/Programs/Stremio/ffmpeg.exe'
& $ffprobe -v error -show_entries 'stream=codec_name,codec_type,width,height,avg_frame_rate,nb_frames,sample_rate,duration:format=duration' -of json 'Videos/EP13/KC-Campus-Show-EP13-The-Sub-Level-Laundry-Portal.mp4'
& $ffmpeg -hide_banner -i 'Videos/EP13/KC-Campus-Show-EP13-The-Sub-Level-Laundry-Portal.mp4' -af 'ebur128=peak=true' -f null NUL
~~~

Verify dimensions, constant 30 fps, codecs, sample rate, duration, expected program-plus-eight frame count, final cover frames, and successful full decode. Inspect decoded video samples with the actual burned captions, including first line, fast action, exits, climax, handoff, black cut, and cover.

Check packed audio and textures in the delivered .blend. Confirm the SRT matches the finalized captions. Confirm the delivered .blend matches the approved source revision. Record the video hash.

The final delivery message gives the actual runtime and links to the video, packed Blender scene, captions, covers, and upload notes. State material choices such as upscaling or meaningful voice retiming. State the scope of verification accurately.

## Verified reference outputs

| Episode | Delivered picture duration | Picture frames | Audio measurement | Cover tail |
|---|---|---|---|---|
| EP12, The Snow Day | 74.9 s | 2,247 at 30 fps | −14.0 LUFS, −1.9 dBTP | 8 frames |
| EP13, The Sub-Level Laundry Portal | 77.2 s | 2,316 at 30 fps | −14.1 LUFS, −1.5 dBTP | 8 frames |

These measurements come from each episode's render-report.json and the delivered media checks. Future episodes take their own measured values.

