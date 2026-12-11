# Brief 5: remaining foot slides (EP34, EP36), Golem peak, duck-hop review

B = /opt/kc/Youtube/Shorts Rebrand/KC Campus Show/production/blender. HARD RULES from brief1-4 still apply: never edit checks/qa/review/rig/anim/camera_ep12 or EP01–EP33;
backups to /workspace/kc-renders/diag/ksc3/bak/<name>.pre-claude5; no env printing; no network; the ElevenLabs key is never available.
Do NOT touch: ep35.py (supervisor), $SHOW/CLAUDE.md, $SHOW/.claude/, deliver/ (other workers). In ep34.py/ep36.py you may edit only blocking() moves
for the frames below (the supervisor edits SHOTS/camera plans in ep34.py at the same time — re-read before every edit).
Context: read /workspace/kc-renders/diag/ksc3/CLAUDE_REPORT3.md first (foot pin `_pin`, duck hop, teleport spring reset, gait turn limit).

## Process rules (important)
- Every Blender run in the FOREGROUND with `timeout 9m`; one at a time. Never background a job and wait (background jobs die 10 min after your last turn).
- Use the Perf-only harness pintest.py and measure_dbg.py. Do NOT build EP34 (its extras placement takes ~40 min) and do NOT run its placement test; the supervisor does.
  EP35 IS FINAL-LOCKED (Kendal approved it; its final render is running): never build EP35, never write ep35.blend or anything in frames_ep35_*/.
  You MAY build EP36 (`timeout 9m ... -P ep36.py`) if a build fits in 9 min; otherwise measure with pintest only and say so.
- Max 3 fix attempts per item; then report honestly.

## Items
1. EP34 slides: KC / Mir / Michael f1323–1327 (11–16 cm), Gary f832 and f995 (30–34 cm). Target < 1 cm per planted frame, no spikes (set-change teleports excluded).
   Prefer general Perf fixes; use EP34 blocking tweaks only if the cause is staging (e.g. a planted actor's root asked to jump).
2. EP36 slides: Wayne f1–134 and f598–810 (2–6 cm). Same target.
3. (dropped: EP35 is locked.)
4. Duck hop review: the brief-4 duck has a 3-frame 3.5 cm hop at the drop and the pop-up. Render small stills (25% res, `sc.render.resolution_percentage=25`,
   eevee samples 4) of EP35 frames 1036–1044 and 1058–1066 from the read-only copy /workspace/kc-renders/diag/sample35v5/ep35-v5.blend (do not save it) for KC/Mir/Michael/Wayne, OPEN them, and judge whether it reads
   as a deliberate drop/spring or a glitch (feet popping). If it reads as a glitch, replace it with a cleaner solution (e.g. fold the legs while sliding the root
   so each sole stays on its spot, or a 1-frame lift) keeping the < 1 cm slip target (it will apply to EP34/EP36 only). Say exactly what you saw.
5. Re-run the EP36/EP34 Perf-only slide sweeps; append before/after tables. If you rebuilt EP36, run check_shots_future and the private clipping copy
   (/workspace/kc-renders/diag/ksc3/clipcheck/check_clipping.py) on it.
6. Write /workspace/kc-renders/diag/ksc3/CLAUDE_REPORT5.md: changes (file/function), numbers before/after, what you saw in the stills, what's left.
