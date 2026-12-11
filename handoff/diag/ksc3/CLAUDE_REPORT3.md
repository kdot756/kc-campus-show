# CLAUDE_REPORT3: brief 3 (written after the fact) + brief 4

Shared file edited in both rounds: `production/blender/kc/v21_show.py` (Perf). Backups: `bak/v21_show.py.pre-claude3` (before brief 3),
`bak/v21_show.py.pre-claude4` + `bak/ep35.blend.pre-claude4` (before brief 4). ep35.py was NOT edited in brief 4 (the supervisor owns it).
No check, qa, review, rig, anim, camera_ep12 or EP01–EP33 file was touched. Every Blender run was in the foreground with `timeout 9m`, one at a time.

## Brief 3: what changed (from the diffs `bak/*.pre-claude3` -> current; that session ended without a report)

### kc/v21_show.py (Perf)
- `PIN` tuple + `DBG_PIN` (diag print set): the kinds whose planted feet must not slide (walk run sprint stomp stand lookup swing flinch stagger crouch).
- `_legverts(actor)`: caches the real (bevelled, evaluated) lower-leg vertices of each leg mesh in leg-pivot space, per actor.
- `_corners(VL, P, LS, rot, sc)`: those vertices posed (leg angles, leg scale, root pitch/roll/yaw, Root scale) as world offsets from the Root.
- `Perf._pin(...)`: the foot pin. A foot that was planted on the previous frame and is still on the floor stays put; the Root is shifted by a
  "debt" `dv` (paid back at <= 7 mm/frame while a foot is planted, 4 cm/frame with no foot down, 0.6 m safety cap). Yaw turns twist the planted
  leg at the hip (Z, capped +-60 deg) so the sole keeps its floor orientation, and the twist unwinds once that foot is in the air. If the second
  planted foot would still slide, it lifts (its leg is shortened = a small step). No pin across a teleport (> 0.6 m plan jump).
- One leg at a time: on non-gait PIN kinds, a big leg-pose change at a segment start moves one leg first (the other is held), so it reads as a step.
- Gait turn rate: the yaw spring uses 0.25 (faster) while a gait drives the legs, so the turn happens before the first footfall.
- Floor clamp refactor: `zfn(LS)` closure, which the pin re-evaluates when it shortens a leg.
- Extras CONSTANT-key guard (hit-stop): never insert a Bezier key inside a held CONSTANT span (the extras' fixed spots), so extras can't slide between spots.

### EP34 / EP36 round-3 wiring (ep34.py, ep36.py)
- EP34: `perf.panic` (L07b–L07c), heads turn to the speaker (`perf.focus`), `V.camera_fx(panic=L04b,L05a,L07b,L07c, extra_shakes=IMPACT_GRAB)`,
  `V.hitstop(IMPACT_TACKLE, IMPACT_BOOST, IMPACT_GRAB, REVEAL_FLASH, 3)`, `V.squash`, `V.danger_faces` (skips Gary/SantaFig/Golem/Hulk/Officer;
  Gary's eyes=2/mouth=8 kept), `V.action_fx` + `V.fx_finalize` after the extras verify, `V.pop_light` with coloured rims (night stays night).
- EP36: `perf.panic` (grow -> L03c, uppercut -> L04c, L05c, regrow -> L09a), heads turn to the Hulk in panic windows, Hulk scale keys
  LINEAR -> BEZIER, L04c added to the stunt list, `V.camera_fx(panic=...)`, `V.hitstop(wall fly, IMPACT_WALL, UPPERCUT, FRIDGE, COLLAR_SNAP)`,
  `V.squash`, `V.action_fx(heavy=Hulk)`, `V.fx_finalize`, `V.danger_faces`, `V.pop_light`.
- EP34 inwin contiguous-window merge (the ep35 fix): tried, then reverted (the line in ep34.py now says so). Placement test 1 with the merge
  (`ep34-placetest-c3.log`) gave `PLACETEST [('CAM_TRACK_30 · L08b 1', 1), ('VERIFY CAM_WIDE_14 · L04b 1', 1), ('VERIFY CAM_TRACK_17 · L05b 1', 1)]`
  = 3 gaps. Placement test 2 (after the revert, `ep34-placetest-c3b.log`) was killed unfinished when the session ended, so the reverted state
  has NOT been placement-tested. The supervisor runs it (brief 4 says not to).
- Not done in brief 3: EP34 and EP36 builds + clipping (no logs exist for them in ksc3). EP35 was built (`ep35-build-c3b.log`), with clipping CLEAN.

### Brief 3 foot-slide numbers (measure_dbg.py on the real ep35.blend)
- Before (`slide-before.log`, f1065–1134): Michael 15.4 cm (f1066), KC 20.9 cm, Wayne 37.6 cm (f1134), Mir 13.0 cm; Golem f907–1001: 17.6 cm (f1001).
- After brief 3 (Perf-only sweep `slide-sweep-a.log`): the sprint-start spikes were gone, but the duck still slid 26–36 cm for all four kids at
  f1040/1041 (duck start) and f1063/1064 (pop-up). That was brief 4 item 1.

## Brief 4

### Changes (kc/v21_show.py, Perf only)
1. **Duck fold/unfold hop** (`_run`, kind `duck`): the rigid legs fold to about -80 deg in 2–3 frames (and unfold on the pop-up). The feet now leave
   the floor for those 3 frames (lift 3.5 cm x Root scale) instead of sweeping 30 cm along it while planted. `duck` was added to `PIN`, so
   its standing (pre-drop) and cowering frames are pinned. It is excluded from the one-leg-at-a-time hold so the pop-up stays snappy.
2. **Teleport = hard cut for the spring** (`_run` fluid block): if the planned root jumps > 2 m from the previous frame (set change), the
   spring state (pose, yaw, pitch, roll, offset) is not carried over. This was the item-2 bug: at the 1818 set change, MrM's yaw spring
   carried his boardroom facing (175 deg) into the office, so he spun about 165 deg over the first ~10 frames of L10a and his face left the frame.
   `self.prev` now stores `loc`.
3. **Gait turn limited by the planted foot** (`_pin`, new arg `gait=legfree`): while a gait drives the legs, the body only turns as far as each planted
   foot's hip twist allows (+-60 deg). The rest of the turn happens once that foot lifts (a step-turn). `_pin` returns the yaw it actually used
   and the spring continues from it. Found while measuring: Wayne's sprint -> stagger at f1134 is a 118 deg turn on a planted foot. The debt
   hit the 0.6 m cap, so his foot slid 2–3.4 cm/frame (f1143–1148) and his root stood up to 0.6 m off his mark.
4. **Twisted gait legs still roll along the travel** (`_pin.twist`): the gait's leg swing (X, Y) is counter-rotated by the leg's hip twist,
   so a twisted stance leg pushes the hip in the planned direction (before this, it pushed 60 deg off and the debt grew). Then the floor
   clamp is re-evaluated (without it, min leg z dropped to 1.8 mm).

`python3 -m py_compile kc/v21_show.py`: OK.

### Foot slide, before -> after (planted-frame slip; target < 1 cm, no spikes)
Perf-only harness (`pintest.py`), EP35 f1030–1070, before (`b4-pin0.log`) -> after (`b4-pin5.log`):
| Actor | before max (frame) | spikes > 1 cm | after max | spikes |
|---|---|---|---|---|
| Wayne | 36.3 cm (f1041); also 28.8 f1063, 27.8 f1040, 23.2 f1064 | 9 | 0.70 cm | 0 |
| Mir | 36.1 cm (f1041); 28.9 f1063, 26.0 f1040 | 6 | 0.70 cm | 0 |
| Michael | 35.2 cm (f1041); 29.9 f1040, 26.6 f1063 | 7 | 0.70 cm | 0 |
| KC | 33.2 cm (f1041); 28.8 f1063, 26.9 f1040 | 10 | 0.70 cm | 0 |

On the **fresh ep35.blend build** with `measure_dbg.py` (`slide-after-c4.log`; no SLIP > 2 cm lines printed in any range):
- f1030–1070: Wayne, Mir, Michael, KC all max 0.70 cm/frame, min leg z 0.012 m.
- f1065–1134 (sprint): Michael, Mir, KC, Wayne max 0.70 cm (brief-3 "before": 15.4 / 13.0 / 20.9 / 37.6 cm).
- Wayne f1134–1193 (stagger): max 0.70 cm (was 2–3.4 cm at f1143–1148).
- Golem f907–1001: max **1.01 cm** (one frame just over the 1 cm target; was 17.6 cm at f1001).
- MrM f1818–1869: max 0.49 cm.
- Whole-cast EP35 sweep (`b4-pin5.log`): the only spikes left are teleports at set changes/cuts (f142, 746, 1348, 1399, 1576, 1818), where the
  actor jumps metres between frames; those are not slides.

### EP35 checks (fresh build, `ep35-build-c4.log`)
- Build: `renders/EP35/build.log` = "Built 2031 frames, 46 shots; extras gaps [...]". No `WARN no clean camera`. The interior shots (office/
  boardroom L02–L04b, L09–L10b) list extras gaps. I did not compare that list with the previous build's (its build.log was overwritten), so I
  can't say whether it changed. The dressing check was not run.
- **check_shots_future**: run, **PASS** (`renders/EP35/shots_report.txt`, copy `shots_report-c4.txt`; log `shots-c4.log`). The f1818–1869 MrM
  face-off-frame failure is gone.
- **check_clipping -- 1** (every frame): run with the private, byte-identical copy (`cmp` = identical) in `clipcheck/` so the shared report path
  isn't clobbered. Result **CLEAN: no intersections** (`clipcheck/renders/clipping_report.txt`, copy `clipping_report-c4.txt`; log `clip-c4.log`).
- Not run: idle, look, dressing, lint/pacing/story. No stills opened and no renders made in this session.

### EP34 / EP36 (shared Perf changed; NOT built, NOT placement-tested, per brief 4)
Perf-only slide sweep (`slide-sweep-c4.log`) vs the brief-3 sweep (`slide-sweep-a.log`): no regressions; spike counts equal or lower, and min leg z
>= 1.18 cm everywhere (EP36 Hulk was 0.9 cm). Still open, outside brief 4: EP34 KC/Mir/Michael f1323–1327 (11–16 cm), Gary f832/f995
(30–34 cm), EP36 Wayne f1–134 and f598–810 (2–6 cm), EP36 f135 segment start. The supervisor's EP34/EP36 builds, placement test and
clipping should be re-run on this v21_show.py.

### Anything unsure
- The duck now has a 3.5 cm hop over 3 frames at the drop and at the pop-up. It should read as "dropping/springing" but I have not looked at a frame of it.
- The gait turn limit means a big turn at a gait start is finished at the first step (e.g. Wayne faces ~112 deg until his first stagger step, then 170).
  This changes facing on those frames, but shots and clipping both pass.
