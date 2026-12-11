"""Animation helpers: keyframes with chosen interpolation, poses, walks, face timeline (expressions + lip flap +
blinks), camera shots with hard cuts, shake. Works with Blender 5 layered actions."""
import math, random, wave, array
import bpy
from mathutils import Vector, Euler

FPS = 30


def t2f(t):
    return int(round(t * FPS)) + 1


def fcurves(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for bag in strip.channelbags:
                out.extend(bag.fcurves)
    if not out and hasattr(act, "fcurves"):
        out = list(act.fcurves)
    return out


def set_interp(idblock, data_path, frame, interp):
    for fc in fcurves(idblock):
        if fc.data_path == data_path:
            for kp in fc.keyframe_points:
                if abs(kp.co.x - frame) < 0.01:
                    kp.interpolation = interp


def key(ob, path, frame, value, interp='BEZIER'):
    if path == "location":
        ob.location = value
    elif path == "rotation_euler":
        ob.rotation_euler = value
    elif path == "scale":
        ob.scale = value
    else:
        setattr(ob, path, value)
    ob.keyframe_insert(path, frame=frame)
    set_interp(ob, path, frame, interp)


def rad(v):
    return tuple(math.radians(x) for x in v)


# ------------------------------------------------------------------ body
POSES = {
    "neutral": {},
    "sit": {"LegR": (-88, 4, 0), "LegL": (-88, -4, 0)},
    "pad": {"ArmR": (-58, -10, 0), "ArmL": (-58, 10, 0)},
    "arms_up": {"ArmR": (-165, 22, 0), "ArmL": (-165, -22, 0)},
    "arms_wide": {"ArmR": (-35, 70, 0), "ArmL": (-35, -70, 0)},
    "point_L": {"ArmL": (-92, 6, 0)},
    "point_R": {"ArmR": (-92, -6, 0)},
    "hand_out_R": {"ArmR": (-78, -14, 0)},
    "phone_L": {"ArmL": (-88, 18, 0)},
    "phone_L_up": {"ArmL": (-105, 22, 0)},
    "glasses": {"ArmR": (-160, -38, 0)},
    "cup_ear": {"ArmL": (-155, -48, 0)},
    "notepad": {"ArmR": (-70, -22, 0), "ArmL": (-62, 24, 0)},
    "lean_back": {"Torso": (-14, 0, 0), "ArmR": (-25, 15, 0), "ArmL": (-25, -15, 0)},
    "lean_in": {"Torso": (16, 0, 0)},
    "charge": {"Torso": (24, 0, 28), "ArmR": (-15, 35, 0), "ArmL": (-40, -20, 0)},
    "reach_in": {"Torso": (28, 0, 0), "ArmR": (-95, -5, 0), "ArmL": (-95, 5, 0)},
    "floor_sit": {"LegR": (-88, 8, 0), "LegL": (-88, -8, 0), "Torso": (-6, 0, 0), "ArmR": (-15, 30, 0), "ArmL": (-15, -30, 0)},
    "dust_a": {"ArmR": (-62, -28, 0), "ArmL": (-50, 22, 0)},
    "dust_b": {"ArmR": (-50, -20, 0), "ArmL": (-62, 30, 0)},
    "shrug": {"ArmR": (-40, 45, 0), "ArmL": (-40, -45, 0), "Head": (0, 10, 0)},
    "gesture_R": {"ArmR": (-55, 25, 0)},
    "gesture_L": {"ArmL": (-55, -25, 0)},
}
PARTS = ("Torso", "Head", "ArmR", "ArmL", "LegR", "LegL")


def pose(a, f, name="neutral", interp='BEZIER', keep=(), **extra):
    """Key every body part at frame f to the named pose (parts not in the pose go to neutral, except `keep`)."""
    p = dict(POSES[name]); p.update(extra)
    for part in PARTS:
        if part in keep and part not in p:
            continue
        key(a[part], "rotation_euler", f, rad(p.get(part, (0, 0, 0))), interp)


def cur(ob, path, f):
    """Value of a 3-vector property at frame f from its fcurves (falls back to the current value)."""
    base = list(getattr(ob, path))
    for fc in fcurves(ob):
        if fc.data_path == path and fc.array_index < 3:
            base[fc.array_index] = fc.evaluate(f)
    return tuple(base)


def pose_to(a, f, name="neutral", dur=6, keep=(), **extra):
    """Hold the current pose until f-dur, then ease into the named pose at f (no slow drift between poses)."""
    p = dict(POSES[name]); p.update(extra)
    for part in PARTS:
        if part in keep and part not in p:
            continue
        ob = a[part]
        v0 = cur(ob, "rotation_euler", f - dur)
        key(ob, "rotation_euler", f - dur, v0, 'BEZIER')
        key(ob, "rotation_euler", f, rad(p.get(part, (0, 0, 0))), 'BEZIER')


def glide(a, f0, f1, p1, yaw1=None, z1=None):
    """Move the root from wherever it is at f0 to p1 by f1 (hop, step, lean), then hold."""
    r = a["Root"]
    l0, r0 = cur(r, "location", f0), cur(r, "rotation_euler", f0)
    key(r, "location", f0, l0, 'BEZIER'); key(r, "rotation_euler", f0, r0, 'BEZIER')
    key(r, "location", f1, (p1[0], p1[1], l0[2] if z1 is None else z1), 'CONSTANT')
    key(r, "rotation_euler", f1, (0, 0, r0[2] if yaw1 is None else math.radians(yaw1)), 'CONSTANT')


def place(a, f, x, y, face_deg, z=0.0, interp='CONSTANT'):
    key(a["Root"], "location", f, (x, y, z), interp)
    key(a["Root"], "rotation_euler", f, (0, 0, math.radians(face_deg)), interp)


def face_toward(x0, y0, x1, y1):
    """Root Z rotation (deg) that turns the character (front = -Y) toward the point."""
    return math.degrees(math.atan2(x1 - x0, -(y1 - y0)))


def walk(a, f0, f1, p0, p1, cycle=16, swing=32, z=0.0, end_pose="neutral"):
    yaw = face_toward(p0[0], p0[1], p1[0], p1[1])
    hold_r, hold_l = cur(a["Root"], "rotation_euler", f0 - 1), cur(a["Root"], "location", f0 - 1)
    key(a["Root"], "rotation_euler", f0 - 1, hold_r, 'CONSTANT')   # hold, then snap to the walking direction
    key(a["Root"], "location", f0 - 1, hold_l, 'CONSTANT')
    key(a["Root"], "rotation_euler", f0, (0, 0, math.radians(yaw)), 'LINEAR')
    key(a["Root"], "location", f0, (p0[0], p0[1], z), 'LINEAR')
    for f in range(f0, f1, 4):
        s = math.sin((f - f0) / cycle * 2 * math.pi)
        key(a["LegR"], "rotation_euler", f, rad((swing * s, 0, 0)))
        key(a["LegL"], "rotation_euler", f, rad((-swing * s, 0, 0)))
        key(a["ArmR"], "rotation_euler", f, rad((-swing * 0.8 * s, 0, 0)))
        key(a["ArmL"], "rotation_euler", f, rad((swing * 0.8 * s, 0, 0)))
        key(a["Root"], "location", f, (p0[0] + (p1[0] - p0[0]) * (f - f0) / max(1, f1 - f0),
                                         p0[1] + (p1[1] - p0[1]) * (f - f0) / max(1, f1 - f0),
                                         z + 0.025 * abs(s)), 'LINEAR')
    key(a["Root"], "location", f1, (p1[0], p1[1], z), 'CONSTANT')
    key(a["Root"], "rotation_euler", f1, (0, 0, math.radians(yaw)), 'CONSTANT')
    pose(a, f1 + 3, end_pose)
    return yaw


def turn(a, f0, f1, yaw0, yaw1):
    key(a["Root"], "rotation_euler", f0, (0, 0, math.radians(yaw0)))
    key(a["Root"], "rotation_euler", f1, (0, 0, math.radians(yaw1)), 'CONSTANT')


def door(hinge, f_open, f_close=None, angle=95, dur=8):
    """Swing a door slab (hinge pivot at its left edge) open before someone walks through, and shut it again after.
    Positive angle swings it into the room behind the door (away from -Y)."""
    key(hinge, "rotation_euler", f_open - dur, (0, 0, 0), 'BEZIER')
    key(hinge, "rotation_euler", f_open, (0, 0, math.radians(angle)), 'CONSTANT' if f_close is None else 'BEZIER')
    if f_close is not None:
        key(hinge, "rotation_euler", f_close, (0, 0, math.radians(angle)), 'BEZIER')
        key(hinge, "rotation_euler", f_close + dur + 4, (0, 0, 0), 'CONSTANT')


def hide(ob, f, hidden):
    for o in [ob] + list(ob.children_recursive):
        o.hide_render = hidden
        o.hide_viewport = hidden
        o.keyframe_insert("hide_render", frame=f)
        o.keyframe_insert("hide_viewport", frame=f)


def value_key(material, node, f, v, interp='CONSTANT'):
    n = material.node_tree.nodes[node]
    n.outputs[0].default_value = v
    n.outputs[0].keyframe_insert("default_value", frame=f)
    set_interp(material.node_tree, f'nodes["{node}"].outputs[0].default_value', f, interp)


def light_key(light_ob, f, energy, interp='BEZIER'):
    light_ob.data.energy = energy
    light_ob.data.keyframe_insert("energy", frame=f)
    set_interp(light_ob.data, "energy", f, interp)


# ------------------------------------------------------------------ face timeline
class Faces:
    """Per-frame eye/mouth state for every actor, merged with lip flap and blinks, then written as constant keys."""

    def __init__(self, actors, nframes):
        self.a = actors
        self.n = nframes
        self.eyes = {k: [0] * (nframes + 2) for k in actors}
        self.mouth = {k: [0] * (nframes + 2) for k in actors}
        self.talk = {k: [0] * (nframes + 2) for k in actors}

    def expr(self, who, f0, f1, eyes=None, mouth=None):
        for f in range(max(1, f0), min(self.n, f1) + 1):
            if eyes is not None:
                self.eyes[who][f] = eyes
            if mouth is not None:
                self.mouth[who][f] = mouth

    def lipsync(self, who, wav_path, t_start, gain=1.0):
        w = wave.open(wav_path, "rb")
        sr, n = w.getframerate(), w.getnframes()
        data = array.array("h", w.readframes(n))
        w.close()
        hop = sr // FPS
        levels = []
        for i in range(0, len(data), hop):
            chunk = data[i:i + hop]
            if not chunk:
                break
            levels.append(math.sqrt(sum(x * x for x in chunk) / len(chunk)) / 32768.0)
        peak = max(levels) or 1
        f0 = t2f(t_start)
        prev = 0
        for i, lv in enumerate(levels):
            r = lv / peak * gain
            st = 2 if r > 0.5 else (1 if r > 0.16 else 0)
            if st == prev == 2 and i % 3 == 0:   # vary big/small so it doesn't look stuck open
                st = 1
            f = f0 + i
            if 1 <= f <= self.n:
                self.talk[who][f] = st
            prev = st

    def finalize(self, seed=5):
        rnd = random.Random(seed)
        for who, actor in self.a.items():
            eyes = list(self.eyes[who])
            f = rnd.randint(20, 80)
            while f < self.n - 4:          # blinks on open-eye states only
                if eyes[f] in (0, 3, 4, 7) and eyes[f + 3] == eyes[f]:
                    for k in range(f, f + 3):
                        eyes[k] = 1
                f += rnd.randint(70, 130)
            mouth = [self.talk[who][i] if self.talk[who][i] else self.mouth[who][i] for i in range(len(eyes))]
            for matkey, arr in (("EyesMat", eyes), ("MouthMat", mouth)):
                m = actor[matkey]
                node = m.node_tree.nodes["Idx"]
                last = None
                for fr in range(1, self.n + 1):
                    if arr[fr] != last:
                        node.outputs[0].default_value = arr[fr]
                        node.outputs[0].keyframe_insert("default_value", frame=fr)
                        last = arr[fr]
                for fc in fcurves(m.node_tree):
                    for kp in fc.keyframe_points:
                        kp.interpolation = 'CONSTANT'


# ------------------------------------------------------------------ camera
class Camera:
    def __init__(self, cam):
        self.cam = cam
        self.prev = Euler((math.radians(80), 0, 0))

    def _rot(self, pos, tgt, roll=0.0):
        d = Vector(tgt) - Vector(pos)
        e = d.to_track_quat('-Z', 'Y').to_euler('XYZ', self.prev)
        e.rotate_axis('Z', math.radians(roll)) if roll else None
        self.prev = e
        return e

    def shot(self, f0, f1, pos0, tgt0, lens0, pos1=None, tgt1=None, lens1=None, ease='BEZIER', subject=None, ots=False):
        """Hard cut at f0; optional move to pos1/tgt1/lens1 by f1; holds (constant) until the next shot.
        subject = the actor this shot is about (checked by check_shots.py: face visible, not blocked, in frame)."""
        import json
        c = self.cam
        log = json.loads(c.get("shots", "[]"))
        log.append(dict(f0=f0, f1=f1, subject=subject, ots=ots))
        c["shots"] = json.dumps(log)
        f1 = max(f0 + 1, f1 - 1)   # end one frame before the next cut so the next shot's first key can't replace it
        pos1, tgt1, lens1 = pos1 or pos0, tgt1 or tgt0, lens1 or lens0
        e0 = self._rot(pos0, tgt0)
        key(c, "location", f0, pos0, ease); key(c, "rotation_euler", f0, e0, ease)
        c.data.lens = lens0; c.data.keyframe_insert("lens", frame=f0); set_interp(c.data, "lens", f0, ease)
        e1 = self._rot(pos1, tgt1)
        key(c, "location", f1, pos1, 'CONSTANT'); key(c, "rotation_euler", f1, e1, 'CONSTANT')
        c.data.lens = lens1; c.data.keyframe_insert("lens", frame=f1); set_interp(c.data, "lens", f1, 'CONSTANT')
        self.shots = getattr(self, "shots", []) + [(f0, f1, pos0, tgt0, pos1, tgt1)]

    def shake(self, f0, f1, amp=0.035, seed=1):
        """Adds jitter keys on top of the shot (sampled position along the move + random offset)."""
        rnd = random.Random(seed)
        c = self.cam
        bpy.context.scene.frame_set(f0)
        for f in range(f0, f1 + 1, 2):
            bpy.context.scene.frame_set(f)
            base_l = Vector(c.location); base_r = Euler(c.rotation_euler)
            k = 1 - (f - f0) / max(1, f1 - f0)
            off = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * amp * k
            key(c, "location", f, base_l + off, 'LINEAR')
            key(c, "rotation_euler", f, (base_r.x + rnd.uniform(-1, 1) * amp * k * 0.6, base_r.y, base_r.z + rnd.uniform(-1, 1) * amp * k * 0.6), 'LINEAR')
