# KC Campus Show quality memory for Codex and cloud agents

Updated 2026-12-20. Read this with `AGENTS.md`. Kendal's latest instruction takes priority when they differ. This file records the newer Claude project memory and a visual review of the five most recent completed episode files available locally: EP38, EP39, EP43, EP44, and EP45. The finished MP4s are intentionally excluded from GitHub.

## Current direction

- Build an episode whose plot is clear on screen. Show the cause, consequence, solution, and each important character's fate. EP35's final story-clarity cut was explicitly loved and approved. Later episodes should keep that clarity and use richer, layered environments.
- Keep the Roblox-style, colorful 3D look. The recent five use saturated teal, pink, red, blue, and purple sets; distinct clothes and silhouettes; visible holiday or campus props; and varied close, medium, and wide compositions. Even night or snow scenes stay bright enough to read.
- Make action visible with whole bodies and the important prop or threat in frame. Keep speakers' faces readable and out of the caption band. Review actual frames for blocked cameras, foreground geometry, and giant-character close-ups.
- Use large, bold captions near the lower middle with a contrasting outline and a colored highlight on the active word. The five recent videos use this consistently. Keep captions clear of faces and the action.
- Use specific, physical story beats. In EP43, the sweater gag changes into a visibly bulky costume; in EP44, the donation setup becomes a mobile donation vehicle; in EP45, the bathroom exchange escalates to a car crash and the characters react to it. These observations come from sampled scene frames, so they do not prove every transition or movement is clean.
- Recurring powers should keep their established look. Claude's memory says Kendal approved EP38's EP18-style Burna Mode flame wall for Caldie; use that version as the reference.

## Newer instructions recorded by Claude

- **No stakes HUD from EP38 onward.** Kendal rejected the top-left numeric stakes label. Use captions for speech, without a `V.hud` stakes overlay. If an existing check requires the old HUD, report the conflict; do not alter the check to make it pass.
- **No mandatory five-second sample from EP39 onward.** Kendal said “no samples” while EP39 was built. Continue to inspect stills and the full video; do not treat the older sample approval gate in `AGENTS.md` as current for later episodes.
- **Zero clipping before a full render.** Characters must not intersect each other, sets, or props. A clipping check must be fully clean; no small leftover is acceptable.
- **Voice consistency matters.** Claude's notes say Kendal preferred original voice takes over pitch-normalized ones, and Wayne's pitch should stay fixed. Use Kendal's ElevenLabs connector for voices when authorized, never paid sound effects without approval.
- **No animal-face imagery for Black characters.** Claude recorded an EP45 poster correction; check character art and set props for this.
- **Rendering resources and cost.** Claude's memory calls for one cool Blender worker on the laptop and records cloud render farm costs. Do not assume cloud rendering is free; report actual cost before any paid render.

## Review basis and limits

The `watch` skill extracted 12 scene-change frames from each of EP38, EP39, EP43, EP44, and EP45. I inspected all five contact sheets and the timestamp indexes. I also checked the local caption sidecars. The skill found no embedded subtitles, and Whisper is not installed, so this review does not verify the sound, acting delivery, music, effects, or continuous motion. Inspect those directly before making claims about them.

Claude's source memory is under the local `.claude/projects/.../memory` directory, especially `MEMORY.md`, `ep35-env-stills-approved.md`, `no-stakes-hud-text.md`, `no-samples.md`, `clipping-hard-no.md`, and `burna-mode-look-approved.md`. Those files are outside this repository, so the relevant decisions are summarized here for cloud work.
