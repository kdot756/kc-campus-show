# Brief 4: follow-ups after brief 3 (same HARD RULES as brief1/2/3; ELEVENLABS key never available; no env printing; no network)

B = /opt/kc/Youtube/Shorts Rebrand/KC Campus Show/production/blender. Supervisor owns ep35.py (v5 staging + fixed lenses in SHOTS, Mir's L06/L06b/L06c spots) — do NOT edit ep35.py. Only kc/v21_show.py (Perf) for these items. Do not touch $SHOW/CLAUDE.md, $SHOW/.claude/ or deliver/ (another worker owns them).

1. Foot slide on duck enter/exit: your slide-sweep-a.log shows EP35 Wayne planted-foot slips of 26–36 cm at f1040, f1041 (duck start) and f1063 (duck end / pop-up). Fix generally in Perf (duck/flinch/sprint transitions keep the stance feet pinned, or move the root only while a foot is lifted). Re-measure Wayne, Mir, Michael, KC over f1030–1070 on a fresh EP35 build: target < 1 cm per planted frame, no spikes.
2. check_shots_future on a current-code EP35 build reported "BAD shot f1818-1869 MrM: f1819 face off-frame (-0.09,0.53)" — it passed on the 05:28 build (before your Perf changes), so the change is likely from the new pinning/turn code around the 1818 set change. Fix in Perf (not cameras, not the check).
3. Rebuild ep35 (normal build), run check_shots_future and check_clipping exactly as the pipeline does; both must pass.
4. Write /workspace/kc-renders/diag/ksc3/CLAUDE_REPORT3.md (brief 3 session ended without one): what changed in brief 3 (foot pin `_pin`, `_legverts`, `_corners`, one-leg-at-a-time pose changes, gait turn rate, extras CONSTANT-key guard; EP34/EP36 round-3 wiring; EP34 inwin merge tried and reverted because placement test 1 reported 3 gaps: L08b 1, VERIFY L04b 1, VERIFY L05b 1; placement test 2 was killed unfinished), plus a "Brief 4" section with before/after slip numbers and the EP35 check results.

## Process rules for this session (important)
- Every Blender run in the FOREGROUND with `timeout 9m` (a build takes ~4 min, each check ~2 min). Never background a job and wait for it: background jobs are killed 10 min after your last turn.
- Do NOT run the EP34 placement test or build EP34/EP36: the supervisor runs those after you finish.
- Max 3 fix attempts per item; then report honestly what's left.
