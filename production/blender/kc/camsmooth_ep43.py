"""EP43 camera smoothing (copy of camsmooth_ep39 with EP43 beats; travelling "dolly" lenses are skipped, they are smooth already; EP36 notes below kept), final pass (2026-12-12, Kendal: "a few camera glitches").

The auto shot search keys its track every 2 frames and switches between candidate heights, so some EP34 shot paths had
stair-steps of ~0.19 m and 1-5 frame dips (worst: Gary's L05b/L05c shots, 0.4 m). Per shot camera, every location /
rotation channel gets: rolling median (+-5 frames, removes spikes and short steps), then a triangular moving average
(+-7 frames, turns the remaining steps into gentle ramps). The intended camera_fx offsets are kept: in the first 3 frames of a
shot (whip-pan) and for 14 frames after each impact/shake beat, the original ROTATION's offset from its median is added back
(camera_fx whips are pure turns and its shake moves the lens < 3 cm, so location is always smoothed).

Called as the very last camera step in ep34.main() (after env pass, before save), so running apply() on a built ep34.blend
gives the same cameras as a rebuild. Episode-only file: shared camera code (camera_ep12 / v21_show) is untouched."""
import json, math
import bpy

MED, AVG = 5, 7
PROTECT_LEN = 14
BEATS = ('IMPACT_GROW', 'IMPACT_TOP', 'IMPACT_COUCH', 'IMPACT_DOORS', 'IMPACT_ROAR', 'IMPACT_SLIDE', 'IMPACT_PULL', 'IMPACT_LAND', 'SHADOW', 'hook_hit')


def _curves(ob):
    ad = ob.animation_data
    act = ad.action if ad else None
    if act is None: return []
    try:
        if len(act.fcurves): return list(act.fcurves)
    except Exception:
        pass
    out = []
    for layer in getattr(act, 'layers', []):
        for st in layer.strips:
            for cb in getattr(st, 'channelbags', []): out += list(cb.fcurves)
    return out


def _median(vals, i, h):
    w = sorted(vals[max(0, i - h):i + h + 1]); return w[len(w) // 2]


def _smooth(vals, protect):
    n = len(vals)
    med = [_median(vals, i, MED) for i in range(n)]
    pad = [med[0]] * AVG + med + [med[-1]] * AVG
    wts = [AVG + 1 - abs(k) for k in range(-AVG, AVG + 1)]; tot = float(sum(wts))
    sm = [sum(w * pad[i + j] for j, w in enumerate(wts)) / tot for i in range(n)]
    return [sm[i] + (vals[i] - med[i] if protect[i] else 0.) for i in range(n)]


def apply(scene):
    shots = json.loads(scene['shots'])
    marks = {m.name: m.frame for m in scene.timeline_markers}
    beats = [marks[b] for b in BEATS if b in marks]
    changed = 0; worst = 0.
    for s in shots:
        cam = bpy.data.objects.get(s['camera']); f0, f1 = s['f0'], s['f1']
        if cam is None or cam.get('dolly') or f1 - f0 < 2 * MED + 2: continue
        fcs = [fc for fc in _curves(cam) if fc.data_path in ('location', 'rotation_euler')]
        if len(fcs) < 6: continue
        frames = list(range(f0, f1))
        protect = [(f - f0 < 3) or any(b <= f < b + PROTECT_LEN for b in beats) for f in frames]
        # EP36: never smooth ACROSS a cut inside one camera's shot (a > .5 m / 20 deg one-frame jump): smooth each piece alone
        L = [[fc.evaluate(f) for f in frames] for fc in sorted((x for x in fcs if x.data_path == 'location'), key=lambda x: x.array_index)]
        R = [[fc.evaluate(f) for f in frames] for fc in sorted((x for x in fcs if x.data_path == 'rotation_euler'), key=lambda x: x.array_index)]
        cuts = [0] + [i for i in range(1, len(frames))
                      if sum((c[i] - c[i - 1]) ** 2 for c in L) ** .5 > .5 or max(abs(c[i] - c[i - 1]) for c in R) > math.radians(20)] + [len(frames)]
        if len(cuts) > 2: print('CAMSMOOTH', s['camera'], 'pieces at', [frames[i] for i in cuts[1:-1]], flush=True)
        shot_worst = 0.
        for fc in fcs:
            vals = [fc.evaluate(f) for f in frames]; out = []
            for a, b in zip(cuts, cuts[1:]):
                seg = vals[a:b]
                if b - a < 2 * MED + 2: out += seg; continue
                out += _smooth(seg, protect[a:b] if fc.data_path == 'rotation_euler' else [False] * (b - a))  # whip/shake offsets are turns
            if fc.data_path == 'location':
                w = max(abs(a - b) for a, b in zip(out, vals)); worst = max(worst, w); shot_worst = max(shot_worst, w)
            kp = fc.keyframe_points
            for i in range(len(kp) - 1, -1, -1): kp.remove(kp[i], fast=True)
            kp.add(len(frames))
            for k, f, v in zip(kp, frames, out):
                k.co = (f, v); k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
            fc.update(); changed += 1
        if shot_worst > .25: print('CAMSMOOTH', s['camera'], f0, f1, 'location shift %.2f m' % shot_worst, flush=True)
    print('CAMSMOOTH channels', changed, 'max location shift %.3f m' % worst, flush=True)
    return changed


def nudge_extra(name, f0, f1, dx=0., dy=0.):
    """Shift one placed extra's root keys inside [f0, f1) (episode staging fix; the shared placer is untouched)."""
    root = bpy.data.objects.get(name + '_Root')
    if root is None: print('NUDGE missing', name, flush=True); return 0
    n = 0
    for fc in _curves(root):
        if fc.data_path != 'location' or fc.array_index > 1: continue
        d = dx if fc.array_index == 0 else dy
        for k in fc.keyframe_points:
            if f0 <= k.co.x < f1:
                k.co.y += d; k.handle_left.y += d; k.handle_right.y += d; n += 1
        fc.update()
    print('NUDGE', name, f0, f1, dx, dy, 'keys', n, flush=True)
    return n
