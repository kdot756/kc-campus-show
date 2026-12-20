# Codex brief: EP34 fixes (Claude = lead, Codex = worker). Kendal: "keep working ... and utilize codex".

EP34 ("Catch Santa On Camera") is delivered, but these spots need fixing. You prepare the CODE; Claude builds, checks and shows Kendal.
EP34 is NOT re-rendered unless Kendal approves the fixes. EP36 is rendering right now: do NOT touch any ep36 / env_ep36 / Audio/EP36 file.

## Files you may edit (only these)
- production\blender\ep34.py   (SHOTS lenses and blocking poses only; keep line IDs, timing and the story)
- production\blender\kc\env_ep34.py   (environment dressing)
Do not run Blender (your sandbox can't; Claude builds). No network, no commit, no other files.
Do NOT edit kc/rig.py, kc/anim.py, kc/camera_ep12.py, kc/v21_show.py, kc/vivid.py, any check_*/qa_*/review_* file, or any ep01-ep35 file other than ep34.py.

## Frames to open (from the delivered render, 30 fps): renders-local\codex\ep34\fNNNN.jpg
1. ~31 s, f0900-f0960 (lines L05a KC, L05b Mall Santa, 'quad' set): a big flat RED/maroon plane fills the bottom 30-45% of the frame (f0920, f0940, f0960).
   It reads as a red block in the foreground. Find what it is (road / rink border / carpet / slab in env_ep34.py or the ep34.py set build, or the camera too low behind something).
   Fix by re-aiming the shot (fixed lens in SHOTS, like ep34.py L07b/L07c/L09b/L10b: fixed=((x,y,z),(tx,ty,tz),focal)) or by re-colouring/shrinking a DECOR piece. Do not move solids the actors use.
2. ~46 s, f1350-f1390 (L07 KC, roof / Miller Hall): again a red plane / wall slab dominates the lower frame (f1350, f1370, f1390 left half). Same treatment.
3. ~56 s, f1650-f1670 (L08b Mir, roof): the bottom half is bare white snow. Dress the roof snow in env_ep34.py: footprints/drifts, string lights, a sled, scattered presents,
   roof vents/chimney caps, a cool rim light so it is not flat white. Decor only (noclip), keep the actors' paths clear (Mir/KC/Michael/Gary positions in ep34.py blocking).
4. Idle check FAIL: Mir 'arms_out' held still f1752-1779 (L09a). Give her small motion (a reach/point change mid-line, or a second pose key) in ep34.py blocking for L09a so no limb is frozen > 30 frames.

## Rules (from CLAUDE.md)
- No two consecutive identical presets in SHOTS (Coverage raises). Keep the WIDE/TRACK/ECU/OTS alternation.
- Faces above the caption band (56-68% of frame height). No foreground shoulder/arm/pillar. No camera inside geometry.
- Christmas-night town: keep it night but readable.

## Report
Write renders-local\codex\ep34-fixes-report.md: what you changed for each of the 4 items (file, line, before -> after), and what you could not verify.
