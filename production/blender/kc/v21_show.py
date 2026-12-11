"""Shared v2.1 episode machinery for EP34+ (new file, Dec 2026).
Story files (epNN.py) describe sets, cast, blocking and stunts; this module turns them into
keyed performances, searched camera coverage (face in frame, unblocked, facing the lens),
per-shot background extras, stakes HUD cards with dark plates, the loop ending and the
qa_v21 metadata the future-episode gates read. It never edits or bypasses a check."""
import json, math, random
import bpy
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view as project
from . import anim as A, rig
from .camera_ep12 import Coverage, WIDE, ECU, TRACK, OTS
from .util import box, coll, cyl, sphere, empty, emit_mat, mat
from .sets_ep04 import color, light, solid
from .sets_ep06 import label

FRONT = (math.pi / 2, 0, 0)
STYLE = dict(ECU=ECU, WIDE=WIDE, TRACK=TRACK, OTS=OTS)


# ------------------------------------------------------------------ tagging
def tag(objs, set_id, role, pid):
    for o in objs if isinstance(objs, (list, tuple)) else [objs]:
        for x in [o, *o.children_recursive]:
            if x.type in ('MESH', 'CURVE', 'FONT'):
                x['qa_set'] = set_id; x['qa_role'] = role
                if pid: x['qa_prop_id'] = pid
    return objs


def asset(objs, asset_id, detail):
    for o in objs if isinstance(objs, (list, tuple)) else [objs]:
        for x in [o, *o.children_recursive]:
            if x.type in ('MESH', 'CURVE', 'FONT'):
                x['qa_asset'] = asset_id; x['qa_detail'] = detail
    return objs


def cone(name, c, r1, r2, depth, loc, material):
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=r1, radius2=r2, depth=depth, location=loc)
    o = bpy.context.object
    for old in list(o.users_collection): old.objects.unlink(o)
    c.objects.link(o); o.name = name; o.data.materials.append(material)
    return o


def pine(c, x, y, z=0, s=1., lights=True):
    trunk = color('Pine trunk', '6B4A32'); green = color('Pine needles', '1F7A4D')
    gold = emit_mat('Pine fairy lights', rig.srgb('FFD27A'), 3)
    objs = [solid('Pine trunk', c, (.28 * s, .28 * s, .7 * s), (x, y, z + .35 * s), trunk)]
    for zz, r in ((1.0, 1.25), (1.7, .98), (2.35, .7), (2.9, .42)):
        o = cone('Pine tier', c, r * s, 0, 1.2 * s, (x, y, z + zz * s), green); o['solid'] = True; objs.append(o)
    if lights:
        for i in range(18):
            th = i * 2.3; zz = .6 + i * .14; r = 1.22 * (1 - (zz - .4) / 3.0)
            objs.append(sphere('Pine light', c, .05 * s, (x + r * s * math.cos(th), y + r * s * math.sin(th), z + zz * s), gold, segs=8))
    objs.append(sphere('Pine star', c, .13 * s, (x, y, z + 3.55 * s), gold, segs=10))
    return objs


def lamppost(c, x, y, z=0):
    iron = color('Lamppost iron', '22303C'); glow = emit_mat('Lamppost glow', rig.srgb('FFE3A3'), 6)
    o = [solid('Lamppost pole', c, (.14, .14, 3.4), (x, y, z + 1.7), iron),
         solid('Lamppost base', c, (.32, .32, .3), (x, y, z + .15), iron),
         box('Lamppost cap', c, (.5, .5, .1), (x, y, z + 3.75), iron),
         sphere('Lamppost globe', c, .24, (x, y, z + 3.5), glow, segs=12)]
    l = bpy.data.lights.new('Lamppost light', 'POINT'); l.energy = 260; l.color = (1, .85, .6); l.shadow_soft_size = .3
    lo = bpy.data.objects.new('Lamppost light', l); c.objects.link(lo); lo.location = (x, y, z + 3.2)
    return o


def bench(c, x, y, z=0, yaw=0):
    wood = color('Bench slats', 'A4693F'); iron = color('Bench iron', '2B2F36')
    root = empty('Bench', c, (x, y, z)); root.rotation_euler.z = yaw
    o = [solid('Bench seat', c, (1.8, .5, .08), (0, 0, .48), wood, root),
         solid('Bench back', c, (1.8, .08, .45), (0, .25, .82), wood, root)]
    for dx in (-.8, .8): o.append(solid('Bench leg', c, (.08, .45, .46), (dx, 0, .23), iron, root))
    return o


def snowbank(c, x, y, sx=1.4, sy=.9, sz=.45):
    snow = color('Snowbank powder', 'DCEBFA')
    o = sphere('Snowbank', c, 1, (x, y, sz * .55), snow, scale=(sx, sy, sz)); o['solid'] = True
    return [o]


def string_lights(c, p0, p1, n=14, sag=.25):
    cols = [emit_mat('Bulb ' + h, rig.srgb(h), 5) for h in ('FF4D4D', 'FFD24D', '4DFF88', '4DB8FF', 'FF7AE6')]
    wire = color('Light wire', '1E3B2B'); objs = []
    p0, p1 = Vector(p0), Vector(p1)
    for i in range(n + 1):
        t = i / n; p = p0.lerp(p1, t) - Vector((0, 0, sag * 4 * t * (1 - t)))
        objs.append(sphere('String bulb', c, .045, p, cols[i % len(cols)], segs=8))
    return objs


# ------------------------------------------------------------------ cast
def build_cast(names, extras):
    from .acting_ep18 import build_cast as bc
    actors, _ = bc()
    for n in list(actors):
        if n not in names:
            root = actors.pop(n)['Root']
            for o in (*root.children_recursive, root): bpy.data.objects.remove(o, do_unlink=True)
    for n in names:
        if n not in actors and n in rig.CAST: actors[n] = rig.build(n)
    for i, (name, spec) in enumerate(extras.items()):
        rig.SKIN[name] = rig.srgb(spec.pop('skin'))
        rig.CAST[name] = spec
        a = rig.build(name, seed=11 + i); actors[name] = a
        a['Root']['qa_background_extra'] = True; a['Root']['qa_outfit_id'] = name + '-' + spec.get('outfit', 'outfit')
    return actors


def mark_actor(actor, name):
    for o in (actor['Root'], *actor['Root'].children_recursive):
        o['actor'] = name


def handprop(actor, side, name, kind, c=None):
    c = c or coll('Hero props'); root = empty(name, c, (0, 0, 0), actor.hand(side))
    red = color('Prop red', 'D5223D'); ivory = color('Prop ivory', 'FFF4DB'); gold = color('Prop gold', 'FBD56B', metal=.6)
    foil = color('Prop foil', 'D9DEE6', metal=.8, rough=.25); black = color('Prop black', '1A1C20')
    maroon = color('Business Law maroon', '7A1F2B')
    if kind == 'book':
        box(name + ' pages', c, (.3, .1, .4), (0, 0, -.13), ivory, root)
        for y in (-.065, .065): box(name + ' cover', c, (.33, .025, .43), (0, y, -.13), maroon, root)
        label(c, name + ' title', 'BUSINESS LAW', (0, -.08, -.08), .035, gold, root, rotation=FRONT)
    elif kind == 'camera':
        box(name + ' body', c, (.2, .09, .13), (0, -.03, -.06), black, root)
        box(name + ' foil wrap', c, (.21, .07, .06), (0, -.03, -.02), foil, root)
        cyl(name + ' lens', c, .04, .05, (0, -.1, -.06), foil, root, axis='Y')
        box(name + ' flash', c, (.06, .02, .03), (.06, -.08, .0), emit_mat('Camera flash glow', rig.srgb('E8F6FF'), 4), root)
        for dx in (-.05, .05): cyl(name + ' battery', c, .015, .09, (dx, .03, -.13), gold, root)
    elif kind == 'mug':
        cyl(name + ' cup', c, .065, .15, (0, -.02, -.06), ivory, root)
    elif kind == 'coffee':
        cyl(name + ' cup', c, .055, .17, (0, -.02, -.05), ivory, root, r2=.065)
        cyl(name + ' lid', c, .068, .03, (0, -.02, .045), red, root)
    elif kind == 'bell':
        cyl(name + ' body', c, .09, .12, (0, 0, .06), gold, root, verts=20)
        sphere(name + ' clapper', c, .035, (0, 0, -.01), gold, root, segs=10)
    elif kind == 'note':
        box(name + ' card', c, (.18, .005, .12), (0, 0, 0), color('Note cream', 'FFF1C9'), root)
    elif kind == 'trophy':
        cyl(name + ' base', c, .08, .06, (0, -.02, -.16), color('Trophy walnut', '5A3420'), root)
        cyl(name + ' stem', c, .025, .1, (0, -.02, -.08), gold, root)
        cyl(name + ' cup', c, .075, .13, (0, -.02, .03), gold, root, r2=.05)
        for sx in (-1, 1): rig.torus(name + ' handle', c, .045, .012, (sx * .085, -.02, .04), gold, root, rot=(math.pi / 2, 0, 0))
    elif kind == 'slip':
        box(name + ' paper', c, (.2, .005, .14), (0, -.03, -.05), color('Pink slip', 'FF8FB8'), root)
    elif kind == 'whisk':
        cyl(name + ' handle', c, .022, .16, (0, -.02, -.02), color('Whisk handle', '2B6CB0'), root)
        for k in range(4):
            rig.torus(name + ' loop', c, .045, .006, (0, -.02, -.15), foil, root, rot=(math.pi / 2, 0, k * math.pi / 4))
        box(name + ' foil pack', c, (.07, .05, .05), (0, .02, .0), foil, root)
        for dx in (-.03, .03): cyl(name + ' battery', c, .012, .06, (dx, .045, .03), gold, root)
    elif kind == 'trailmix':
        box(name + ' bag', c, (.13, .05, .17), (0, -.02, -.07), color('Trail mix bag', 'F5B638'), root)
        box(name + ' label', c, (.09, .003, .06), (0, -.047, -.07), color('Trail mix label', '2E7D32'), root)
    for o in root.children_recursive:
        o['actor'] = actor.name
    return root


# ------------------------------------------------------------------ performance
def smooth(t):
    t = min(1, max(0, t)); return t * t * (3 - 2 * t)


class _ipo:
    """Fast keying: set the new-key interpolation preference once instead of scanning every key (A.key is O(n) per key)."""
    def __init__(s, ip): s.ip = ip
    def __enter__(s):
        e = bpy.context.preferences.edit; s.old = e.keyframe_new_interpolation_type; e.keyframe_new_interpolation_type = s.ip
    def __exit__(s, *x): bpy.context.preferences.edit.keyframe_new_interpolation_type = s.old


def kf(ob, path, f, v):
    setattr(ob, path, v); ob.keyframe_insert(path, frame=f)


# rigid R6 leg geometry (rig.build): leg box LEG_H tall, half-depth h; pivot at hip. Angles in radians.
def _drop(th, h, L=rig.LEG_H):  # height of the leg's lowest corner above the Root plane (negative = below)
    return L - L * math.cos(th) - h * abs(math.sin(th))


def _stride(th, h, L):  # hip travel while one rigid leg rolls heel->sole->toe from +th to -th
    return 2 * L * math.sin(th) + 2 * h * (1 - math.cos(th))


def _bisect(fn, y, lo, hi, n=30):  # fn increasing
    for _ in range(n):
        m = (lo + hi) / 2
        if fn(m) < y: lo = m
        else: hi = m
    return (lo + hi) / 2


def _stance(d, L, h, th):
    """Stance-leg angle after the hip travelled d since heel strike: heel pivot (th>0), then toe pivot (th<0) -> no slide."""
    h0 = L * math.sin(th) - h * math.cos(th); d0 = h0 + h
    g = lambda x: h0 - (L * math.sin(x) - h * math.cos(x)) if x >= 0 else d0 + h - (L * math.sin(x) + h * math.cos(x))
    return -_bisect(lambda x: g(-x), d, -th, th)


def _prog(t, ri, ro):  # trapezoid-velocity progress (smooth accel ri / decel ro fractions)
    S = lambda u: u ** 3 - u ** 4 / 2; t = min(1, max(0, t)); tot = 1 - (ri + ro) / 2
    if ri and t < ri: x = ri * S(t / ri)
    elif ro and t > 1 - ro: x = tot - ro * S((1 - t) / ro)
    else: x = ri / 2 + (t - ri)
    return x / tot


def _lerp(Pa, Pb, u):
    return {k: [x + (y - x) * u for x, y in zip(Pa[k], Pb.get(k, Pa[k]))] for k in Pa}


def _mirror(P):  # right-side pose -> left-side pose
    sw = dict(ArmR='ArmL', ArmL='ArmR', LegR='LegL', LegL='LegR')
    return {sw.get(k, k): [v[0], -v[1], -v[2]] for k, v in P.items()}


# gait: leg amplitude deg, torso lean deg, flight lift m (walk: passing bob), arm swing deg, arm carry deg, nominal speed m/s
GAIT = dict(walk=(28, 6, .012, 30, 6, 1.3), run=(48, 18, .05, 66, 20, 3.2), sprint=(58, 27, .07, 92, 24, 4.5), stomp=(22, 8, 0, 30, 12, 1.1))
MOTION_BLUR = False  # round 3: render_settings applies it (shutter .5) when switched on; off until the cost is measured
DANGER = ('duck', 'dive', 'prone', 'run', 'sprint', 'stagger', 'flinch')
SPR = dict(idle=(1.0, .22, .72, .5), act=(1.8, .12, .85, .3), snap=(2.6, .06, .95, .2))  # stiffness x, damping, leg lag, yaw keep
GROUP = dict(swing='snap', duck='snap', dive='snap', flinch='snap', run='act', walk='act', sprint='act', stomp='act', stagger='act',
             crouch='act', jump='act', land='act', leap='act')
BASE = .012  # sole clearance above the ground plane
# swing key poses (right-handed; mirrored for side='L'). Torso [pitch (+ fwd), roll (+ = lean to own left), yaw (+ = turn to own
# left)]; raised arms [X (- = forward/up), 0, Z (- = out to own right, + = across to the left)]. Round 3: real coil (torso twisted
# back ~45 deg, bent spine, weight on the back leg), 3-frame snap through ~80 deg, heavy follow-through that drags the root round.
# *RT = root offsets per pose: (yaw deg, roll deg, forward m, toward-own-left m), x Root scale.
SW = dict(guard=dict(Torso=[10, 0, -8], Head=[-6, 0, 8], ArmR=[-55, 0, -18], ArmL=[-62, 0, 22], LegR=[14, 0, 0], LegL=[-14, 0, 0]),
          wind=dict(Torso=[16, -10, -46], Head=[-10, 4, 42], ArmR=[-112, 0, -105], ArmL=[-85, 0, 42], LegR=[6, 0, 0], LegL=[-28, 0, 0]),
          hit=dict(Torso=[24, 6, 30], Head=[6, -4, -18], ArmR=[-86, 0, 0], ArmL=[-18, 0, -34], LegR=[28, 0, 0], LegL=[-22, 0, 0]),
          follow=dict(Torso=[32, 9, 62], Head=[12, -5, -34], ArmR=[-76, 0, 55], ArmL=[12, 0, -48], LegR=[30, 0, 0], LegL=[-18, 0, 0]))
SWRT = dict(guard=(0, 0, 0, 0), wind=(-8, -4, -.14, -.06), hit=(6, 4, .1, .02), follow=(18, 6, .16, .04))
# backhand with the same arm: cocked across the chest, whips out to the own right (EP35 "Duck, duck, duck!" swing over the kids)
SWB = dict(guard=SW['guard'], wind=dict(Torso=[18, 8, 55], Head=[4, -3, -40], ArmR=[-104, 0, 70], ArmL=[-30, 0, -40], LegR=[-24, 0, 0], LegL=[10, 0, 0]),
           hit=dict(Torso=[22, -6, -28], Head=[-4, 4, 24], ArmR=[-80, 0, -30], ArmL=[-40, 0, 30], LegR=[-18, 0, 0], LegL=[22, 0, 0]),
           follow=dict(Torso=[28, -9, -60], Head=[2, 5, 36], ArmR=[-84, 0, -80], ArmL=[-55, 0, 50], LegR=[-14, 0, 0], LegL=[26, 0, 0]))
SWBRT = dict(guard=(0, 0, 0, 0), wind=(10, 5, -.12, .05), hit=(-6, -4, .1, -.02), follow=(-20, -6, .15, -.04))
SWU = dict(guard=SW['guard'], wind=dict(Torso=[34, -6, -24], Head=[-20, 0, 16], ArmR=[38, 18, 0], ArmL=[-60, -20, 0], LegR=[22, 3, 0], LegL=[-26, -3, 0]),
           hit=dict(Torso=[-12, 4, 18], Head=[-24, 0, -10], ArmR=[-172, -8, 0], ArmL=[-25, -18, 0], LegR=[16, 3, 0], LegL=[-14, -3, 0]),
           follow=dict(Torso=[-18, 6, 26], Head=[-28, 0, -14], ArmR=[-186, -14, 0], ArmL=[-10, -22, 0], LegR=[14, 3, 0], LegL=[-12, -3, 0]))
SWURT = dict(guard=(0, 0, 0, 0), wind=(-6, -3, -.1, -.04), hit=(4, 3, .08, 0), follow=(8, 4, .12, 0))
DUCK = dict(Torso=[42, 0, 0], Head=[28, 0, 0], ArmR=[-165, -12, 0], ArmL=[-142, 22, 0], LegR=[-80, 4, 0], LegL=[-77, -6, 0])
# flinch: recoil (arms over the face, lean back) then a scared guard with a tremble
RECOIL = dict(Torso=[-20, 0, 0], Head=[-14, 0, 0], ArmR=[-150, 0, 28], ArmL=[-142, 0, -30])
GUARD = dict(Torso=[14, 0, 0], Head=[8, 0, 0], ArmR=[-112, 0, 30], ArmL=[-104, 0, -32])


def _leg_floor(P, LS, pitch, roll, sc, heavy):
    """Lowest leg-mesh corner (Root-plane units x Root scale) for leg angles P, leg scales LS and root pitch/roll (rig.build boxes:
    lw x td x LEG_H under a hip pivot at (+-lw/2, 0, LEG_H)). Exact for the box; the bevel only rounds corners inward."""
    tw, td = (.78, .42) if heavy else (.6, .3); lw = tw / 2; Rr = Euler((math.radians(pitch), math.radians(roll), 0)).to_matrix(); lo = 9.
    for s, sx in (('LegR', -1), ('LegL', 1)):
        M = Euler(A.rad(P[s])).to_matrix(); piv = Vector((sx * lw / 2, 0, rig.LEG_H))
        for cx in (-lw / 2, lw / 2):
            for cy in (-td / 2 - .02, td / 2):
                for cz in (0., -rig.LEG_H * LS[s]):
                    lo = min(lo, (Rr @ (piv + M @ Vector((cx, cy, cz)))).z)
    return lo * sc


# brief 3 foot pin: kinds whose planted feet must not slide (stunts like duck/dive/sit/jump drive the root themselves)
DBG_PIN = set()  # {(Root name, frame)}: print pin state (diag harness)
PIN = ('walk', 'run', 'sprint', 'stomp', 'stand', 'lookup', 'swing', 'flinch', 'stagger', 'crouch', 'duck',
       'jump', 'land', 'sit')  # brief 4: + duck (its fold/unfold frames hop); brief 5: + jump crouch/take-off, land squash, sit-down/get-up
PIN_BOTH = ('duck', 'jump', 'land', 'sit')  # brief 5: both legs fold together (no one-leg-at-a-time hold)


def _legverts(actor):  # lower-leg vertices of the evaluated (bevelled) leg meshes in leg-pivot space + the pivots (cached per actor)
    dg = bpy.context.evaluated_depsgraph_get(); out = {}
    for s in ('LegR', 'LegL'):
        m = next(o for o in actor[s].children if o.type == 'MESH'); e = m.evaluated_get(dg); me = e.to_mesh()
        vs = [m.matrix_local @ v.co for v in me.vertices]; e.to_mesh_clear(); vs = [v for v in vs if v.z < -.2 * rig.LEG_H / .6]
        out[s] = (Vector(actor[s].location), vs)
    return out


def _corners(VL, P, LS, rot, sc):  # lower-leg vertices as world-oriented offsets from the Root origin (rot = pitch, roll, yaw deg)
    Rr = Euler([math.radians(x) for x in rot]).to_matrix(); out = {}
    for s in ('LegR', 'LegL'):
        piv, vs = VL[s]; M = Euler(A.rad(P[s])).to_matrix()
        out[s] = [(Rr @ (piv + M @ Vector((v.x, v.y, v.z * LS[s])))) * sc for v in vs]
    return out


class Perf:
    """Keys one actor over [a,b) from a move description. Every part keeps moving (no idle holds).
    Kinds: stand lookup walk run sprint stomp stagger crouch duck dive prone sit sitslide jump land leap swing.
    walk/run/sprint/stomp: leg phase follows distance travelled (rigid-leg heel/toe roll -> planted feet), eased start/stop
    (linear=True: constant speed, chains phase into the next segment). Heavy actors (CAST heavy / mv heavy) stomp with sway,
    footfall dips (frames in self.footfalls[name]). duck: at=drop offset, up=pop-up offset (then sprints to p1 if given).
    swing: side 'R'/'L', impact=absolute contact frame (default 40% in), arc='up' for an uppercut."""

    # fluid=True (Kendal 2026-12-10 'more fluid animations'): parts follow their target pose through a per-part damped
    # spring (follow-through/overlap), poses carry across segment cuts, every key is Bezier. Spring tuned per kind (SPR):
    # snappy for action kinds (~3 frames, ~10% overshoot), softer for idle (~4-5 frames).
    LAG = dict(Torso=.55, Head=.42, ArmR=.38, ArmL=.38, LegR=.72, LegL=.72)

    def __init__(self, scene, ground=0., fluid=False):
        self.scene = scene; self.fluid = fluid; self.prev = {}; self.gs = {}; self.plans = {}; self.footfalls = {}
        # round 3: events for hit-stop / squash / FX (kind, actor, frame, extra), every gait footfall (frame, gait) per actor,
        # panic windows [(f0, f1)] (scared acting + gestures) and a per-segment focus point (speaker / threat) for head turns
        self.events = []; self.steps = {}; self.panic = []; self.focus = None; self.focus_name = None; self.pin = {}; self.legv = {}

    def _pin(self, key_, f, kind, loc, z, g0, P, LS, rot, sc, VL, zfn, gait=False):
        """Brief 3 foot pin: a foot planted on the previous frame and still on the floor stays put. The Root is shifted by a debt dv
        (paid back <= 7 mm/frame while planted, 4 cm/frame with no foot down) so the steadiest planted foot keeps its spot: yaw turns
        pivot on the stance foot, segment starts/ends and leg pose changes don't drag it. The other planted foot, if it would still
        slide, lifts (shorter leg = a small step). Same contact test as the slide measure (lowest corner < BASE + 12 mm)."""
        thr = BASE + .012; st = self.pin.get(key_); st = st if st and st['f'] == f - 1 and (loc.xy - st['plan']).length < .6 else None  # no pin across a teleport
        def feet(dv):
            C = _corners(VL, P, LS, rot, sc); out = {}
            for s in ('LegR', 'LegL'):
                i = min(range(len(C[s])), key=lambda j: C[s][j].z)
                out[s] = (C[s], i, z + C[s][i].z - g0)
            return out
        def xy(Fe, s, i, dv): return Vector((loc.x + dv.x + Fe[s][0][i].x, loc.y + dv.y + Fe[s][0][i].y))
        def pay(dv, r): return dv - dv.normalized() * min(dv.length, r) if dv.length > 1e-9 else dv
        # a planted foot also keeps its floor orientation: the leg twists at the hip (Z) against the root's yaw change, and unwinds
        # once that foot is in the air (turns become step-turns; no corner of a planted sole sweeps the floor)
        dyaw = (rot[2] - st['yaw'] + 180) % 360 - 180 if st else 0.; bz = {s: P[s][2] for s in ('LegR', 'LegL')}
        if st and gait and kind in PIN:  # brief 4: a gait turns only as far as the planted foot's hip twist allows (+-60); the rest
            for s in ('LegR', 'LegL'):     # of the turn waits for that foot to lift (step-turn; no sole sweeping the floor)
                if st['c'][s]: dyaw = max(st['tw'][s] - 60., min(st['tw'][s] + 60., dyaw))
            rot = (rot[0], rot[1], st['yaw'] + dyaw)
        twc = 75. if kind == 'sit' else 60.  # brief 5: a seated leg may splay further (a sit-down that also turns the body)
        tw = {s: (max(-twc, min(twc, st['tw'][s] - dyaw)) if st['c'][s] and kind in PIN else .5 * st['tw'][s]) if st else 0. for s in bz}
        bx = {s: (P[s][0], P[s][1]) for s in bz}
        def twist():  # brief 4: a gait leg's swing (X,Y) is counter-rotated by its twist, so a twisted stance leg still rolls along the travel
            for s in bz:
                c_, s_ = (math.cos(math.radians(tw[s])), math.sin(math.radians(tw[s]))) if gait else (1., 0.); x0, y0 = bx[s]
                P[s] = [y0 * s_ + x0 * c_, y0 * c_ - x0 * s_, bz[s] + tw[s]]
        twist(); z = zfn(LS) if gait else z  # brief 4: re-clamp to the floor after the swing counter-rotation
        dv = st['dv'].copy() if st else Vector((0., 0.)); pin = None; Fe = feet(dv)
        if st and kind in PIN:
            pl = [s for s in ('LegR', 'LegL') if st['c'][s] and Fe[s][2] < thr]
            sl = {s: xy(Fe, s, st['i'][s], dv) - st['p'][s] for s in pl}
            if pl:
                pin = st['pin'] if st['pin'] in pl else min(pl, key=lambda s: sl[s].length)
                o = next((s for s in pl if s != pin), None)
                if o and sl[o].length < .5 * sl[pin].length: pin, o = o, pin
                dv = pay(dv - sl[pin], .007)
                cap = max(.8 if kind == 'sit' else .6, st['dv'].length)  # brief 5: a sit-down/get-up moves the hips about a leg length (plus the turn); an inherited debt is paid down, never clamped in one jump
                if dv.length > cap: dv = dv.normalized() * cap  # safety cap
                for _ in range(4):  # lift the other planted foot while it would slide (reads as a step / pivot turn); it unwinds in the air
                    if not o or (xy(Fe, o, st['i'][o], dv) - st['p'][o]).length <= .008 or Fe[o][2] >= thr + .003: break
                    tw[o] = .5 * st['tw'][o]; twist()
                    LS[o] = max(.7, LS[o] - (thr + .008 - Fe[o][2]) / (rig.LEG_H * sc * .8)); z = zfn(LS); Fe = feet(dv)
            elif dv.length > 1e-9: dv = pay(dv, .04)
        elif dv.length > 1e-9: dv = pay(dv, .04)
        Fe = feet(dv)
        if (key_, f) in DBG_PIN: print('PINDBG', key_, f, kind, pin, tuple(round(x, 3) for x in dv), {s: round(Fe[s][2], 4) for s in Fe}, LS, flush=True)
        self.pin[key_] = dict(f=f, dv=dv, pin=pin, plan=loc.xy.copy(), yaw=rot[2], tw=tw, i={s: Fe[s][1] for s in Fe}, c={s: Fe[s][2] < thr for s in Fe},
                              p={s: xy(Fe, s, Fe[s][1], dv) for s in Fe})
        return Vector((loc.x + dv.x, loc.y + dv.y, loc.z)), z, rot[2]

    def _idle(self, tt, ph):
        """Contrapposto + breathing + head looks + 3-phase arm sway (keeps the idle check happy without waving)."""
        br = math.sin(2 * math.pi * .3 * tt + ph); ws = math.tanh(2.5 * math.sin(2 * math.pi * tt / (5.5 + ph % 1.5) + ph))
        roll = 2.2 * ws; sw = 2 * math.pi * tt / 2.3 + ph
        P = dict(Torso=[1.5 * br + 1.2 * math.sin(tt * 1.1 + ph), -1.8 * roll, 3 * math.sin(tt * 1.3 + ph)],
                 Head=[-.8 * br + 3 * math.sin(tt * 1.4 + 1), .8 * roll, 8 * math.sin(tt * .8 + ph) + 4 * math.sin(sw + 4.2)],
                 ArmR=[-8 + 7 * math.sin(sw), 7 + 2 * max(0, -ws), 0], ArmL=[-4 + 7 * math.sin(sw + 2.1), -9 - 2 * max(0, ws), 0],
                 LegR=[-5 * max(0, ws), 3 * max(0, ws), 0], LegL=[-5 * max(0, -ws), -3 * max(0, -ws), 0])
        return P, roll

    def _gait(self, key_, f, fa, fb, p0, p1, gk, sc, hb, lw, yaw, lin, prog=None):
        pl = self.plans.get((key_, fa))
        if pl is None:
            amp, lean, lift, arm, base, vn = GAIT[gk]; D = (p1 - p0).length; L = rig.LEG_H * sc
            d = (p1 - p0).normalized() if D > 1e-6 else Vector((0, -1, 0)); y = math.radians(yaw)
            fc = d.dot(Vector((math.sin(y), -math.cos(y), 0))); lc = d.dot(Vector((math.cos(y), math.sin(y), 0)))
            h = (hb * abs(fc) + lw / 2 * abs(lc)) * sc; N = max(1, fb - fa - 1)
            st = self.gs.get(key_); cont = bool(st and st['f'] == fa and st.get('loco'))
            q0 = st['q'] if cont else .5
            ri = 0 if cont or prog else min(.3, 9 / N); ro = 0 if lin or prog else min(.3, 9 / N)
            v = D / N * 30 / (1 - (ri + ro) / 2) / sc  # cruise speed m/s (scale-normalised)
            if gk in ('run', 'sprint'):  # too slow for this gait -> shorter, calmer stride (cadence stays believable)
                amp = 28 + (amp - 28) * min(1, max(0, (v - 1.) / (vn - 1.)))
            th = math.radians(amp); s0 = _stride(th, h, L)
            if not lin and D > .01:  # end on a passing pose (legs together) so the stop is planted
                steps = max(.5, round(q0 + D / s0 - .5) + .5 - q0)
                th = min(th * 1.4, max(th * .6, _bisect(lambda x: _stride(x, h, L), D / steps, 0, 1.4))); s0 = _stride(th, h, L)
            pl = self.plans[(key_, fa)] = dict(D=D, d=d, th=th, s=s0, q0=q0, fc=fc, lc=lc, h=h, L=L, ri=ri, ro=ro, ff=None,
                                               vpk=(3 * D / N if prog else D / N / (1 - (ri + ro) / 2)), prog=prog)
            self.gs[key_] = dict(f=fb, q=q0 + D / s0, loco=True)
        N = max(1, fb - fa - 1); pr_ = pl['prog'] or (lambda t: _prog(t, pl['ri'], pl['ro']))
        pr, pr1 = pr_((f - fa) / N), pr_((f - 1 - fa) / N)
        q = pl['q0'] + pl['D'] * pr / pl['s']; q1 = pl['q0'] + pl['D'] * pr1 / pl['s']
        frac = q % 1; stance = int(math.floor(q)) % 2
        ths = _stance(frac * pl['s'], pl['L'], pl['h'], pl['th'])
        thR = ths if stance == 0 else -ths
        if f > fa and math.floor(q) > math.floor(q1): pl['ff'] = f
        vr = min(1., pl['D'] * (pr - pr1) / pl['vpk']) if pl['vpk'] > 1e-6 else 0.
        # rigid legs: the swing leg shortens a little (reads as a knee lift) so only the stance foot touches the floor
        sh = (.14 if gk in ('run', 'sprint') else .09) * min(1, 4 * math.sin(math.pi * frac)) * min(1, 4 * max(vr, .05))
        ls = dict(LegR=1., LegL=1.); ls['LegL' if stance == 0 else 'LegR'] = 1 - sh
        return dict(loc=p0 + pl['d'] * (pl['D'] * pr), thR=thR, ls=ls, sR=thR / pl['th'] if pl['th'] else 0, vr=max(0., vr), frac=frac,
                    stance=stance, q=q, fc=pl['fc'], lc=pl['lc'], ff=pl['ff'], new=pl['ff'] == f, ri=pl['ri'], ro=pl['ro'])

    def _loco(self, P, g, gk, hv, sc, f, fa, fb, tt, speaking, ay=None):
        """Write legs/torso/arms/head for a gait sample g; returns (roll, lift, torso z offset).
        Round 3: run/sprint pump the arms hard (+-75-90 deg) even while talking, bent spine (torso pitch + roll with the stance,
        head counters), heavy arm spread `ay` (mv 'ay'; narrower default so the Golem's fists clear door jambs and pillars)."""
        amp, lean, lift, arm, base, vn = GAIT[gk]; vr = g['vr']; sR = g['sR']; fc, lc = g['fc'], g['lc']
        dR = math.degrees(g['thR'])
        P['LegR'] = [-dR * fc, -dR * lc, 0]; P['LegL'] = [dR * fc, dR * lc, 0]
        push = 9 * math.sin(math.pi * (f - fa) / 4) if g['ri'] and f - fa < 4 else 0
        settle = -6 * math.sin(math.pi * (f - fb + 7) / 7) if g['ro'] and 0 <= f - fb + 7 < 7 else 0
        tx = lean * vr * (1 if fc >= 0 else -.4) + push + settle
        fast = gk in ('run', 'sprint')
        P['Torso'] = [tx + .8 * math.sin(2 * math.pi * .3 * tt) + (3 * abs(sR) * vr if fast else 0), (4 * sR * vr if fast else 0), -8 * sR * vr * fc]
        ay = (14 if hv else (4 if fast else 6)) if ay is None else ay
        P['ArmR'] = [-base * vr + arm * sR * vr * fc, ay, 0]; P['ArmL'] = [-base * vr - arm * sR * vr * fc, -ay, 0]
        if speaking and not fast: P['ArmR'] = [-58 + 26 * math.sin(tt * 3.1), 18 + 10 * math.sin(tt * 2.2), 0]
        P['Head'] = [-.6 * tx + 2 * math.sin(4 * math.pi * g['q']) * vr, -.7 * P['Torso'][1], 6.4 * sR * vr * fc + 3 * math.sin(tt * .9)]
        if gk == 'walk': up = lift * sc * (1 - abs(sR)) * vr
        elif gk in ('run', 'sprint'): up = lift * sc * math.sin(math.pi * min(1, max(0, (g['frac'] - .2) / .6))) ** 2 * vr
        else: up = 0
        roll = tz = 0
        if hv:  # heavy: sway over the stance leg, hard dip + torso jolt on each footfall
            roll = 5 * (-1 if g['stance'] == 0 else 1) * math.sin(math.pi * g['frac']) * vr; P['Torso'][1] = -.6 * roll
            j = math.exp(-(f - g['ff']) / 2.2) if g['ff'] is not None and 0 <= f - g['ff'] < 10 else 0
            P['Torso'][0] += 7 * j; P['Head'][0] -= 4 * j; tz = -.04 * j
            P['ArmR'][1] += 4 * j; P['ArmL'][1] -= 4 * j
        return roll, up, tz

    def run(self, actor, a, b, mv, speaking, seed):
        if self.fluid:
            with _ipo('BEZIER'): self._run(actor, a, b, mv, speaking, seed)
        else:
            with _ipo('LINEAR'): self._run(actor, a, b, mv, speaking, seed)

    def _run(self, actor, a, b, mv, speaking, seed):
        kind = mv.get('kind', 'stand'); p0 = Vector(mv['p0']); p1 = Vector(mv.get('p1', mv['p0']))
        g0 = mv.get('ground', 0.); yaw0 = mv.get('yaw', 0.); yaw1 = mv.get('yaw1', yaw0)
        name = actor.name; R = actor['Root']; key_ = R.name; sc = R.scale.z; spec = rig.CAST.get(name, {})
        hb, lw = (.21, .39) if spec.get('heavy') else (.15, .3)
        hv = mv.get('heavy', spec.get('heavy', False)) or kind == 'stomp'
        if kind in GAIT and (p1 - p0).length < .15: kind = 'stand'  # no real travel: stand, don't moonwalk
        gk = ('stomp' if kind == 'walk' and hv else kind) if kind in GAIT else None
        frames = list(range(a, b)) if self.fluid else sorted(set([*range(a, b, 2), b - 1]))
        rnd = random.Random(seed); ph0 = rnd.random() * 6
        grp = SPR[GROUP.get(kind, 'idle')]
        side = mv.get('side', 'R'); sg = 1 if side == 'R' else -1
        fi = mv.get('impact') or a + round(.4 * (b - a)); Wd = 14 if hv else 10
        if not self.plans.get((key_, a)) and not gk: self.gs[key_] = dict(f=b, q=.5, loco=False)
        if kind == 'swing' and a <= fi < b: self.events.append(('swing', name, fi, dict(side=side, arc=mv.get('arc'), heavy=hv)))
        if kind == 'duck' and a + mv.get('at', 0) + 3 < b: self.events.append(('drop', name, a + mv.get('at', 0) + 3, {}))
        if kind == 'flinch' and a + mv.get('at', 0) < b: self.events.append(('flinch', name, a + mv.get('at', 0), {}))
        if kind == 'land': self.events.append(('land', name, a + round(.25 * (b - a)), dict(h=mv.get('h', 4.))))
        if kind == 'dive': self.events.append(('land', name, a + 2 + round(.8 * (b - a - 3)), dict(h=.6)))
        AS = None; VL = self.legv.get(name) or self.legv.setdefault(name, _legverts(actor))
        for f in frames:
            t = (f - a) / max(1, b - a - 1); w = f / 30 + ph0; tt = w; crisp = False; off = Vector((0, 0, 0))
            loc = p0.lerp(p1, smooth(t)); z = None; pitch = 0.; yaw = yaw0 + (yaw1 - yaw0) * smooth(t); tz = 0.; lift = 0.
            P, roll = self._idle(tt, ph0); legfree = False; LS = dict(LegR=1., LegL=1.)
            pan = any(x <= f < y for x, y in self.panic)
            if speaking and kind not in ('swing', 'duck', 'flinch'):
                gi = (int(f // 38) + seed) % 3  # varied, more expressive talking poses (round 3)
                if pan:  # panic: point at the threat / both hands up recoiling / hands on the head
                    P['ArmR'], P['ArmL'] = ([[-96 + 5 * math.sin(w * 4), 0, -6], [-30 + 10 * math.sin(w * 3), -12, 0]], [[-128 + 8 * math.sin(w * 6), 0, 26], [-122 + 8 * math.sin(w * 6 + 1), 0, -26]],
                                            [[-168 + 6 * math.sin(w * 5), 0, 52], [-166 + 6 * math.sin(w * 5 + 2), 0, -52]])[gi]
                    P['Torso'][0] += (-10, -14, 6)[gi]; P['Head'][0] += 5 * math.sin(w * 7)
                else:
                    P['ArmR'], P['ArmL'] = ([[-58 + 26 * math.sin(w * 3.1), 18 + 10 * math.sin(w * 2.2), 0], [-20 + 12 * math.sin(w * 2.4 + 2), -10, 0]],
                                            [[-92 + 10 * math.sin(w * 2.6), 0, -8], [-14 + 8 * math.sin(w * 2), -12, 0]],
                                            [[-62 + 14 * math.sin(w * 2.8), 0, -38], [-58 + 14 * math.sin(w * 2.8 + 1.5), 0, 38]])[gi]
                    P['Torso'][0] += 4 * math.sin(w * 1.7)
                P['Head'][0] += 4 * math.sin(w * 5)
            elif pan and kind in ('stand', 'lookup'):  # everyone in a panic beat reacts: scared guard, lean back, tremble
                P = _lerp(P, GUARD, .55); P['Torso'][0] -= 12; P['Torso'][2] += 4 * math.sin(w * 2.2)
                P['ArmR'][0] += 4 * math.sin(2 * math.pi * 5.1 * tt); P['ArmL'][0] += 4 * math.sin(2 * math.pi * 4.7 * tt + 1)
            if self.focus is not None and name != self.focus_name and not speaking and kind in ('stand', 'lookup', 'crouch', 'flinch'):
                dv = self.focus - p0; dy = (math.degrees(math.atan2(dv.x, -dv.y)) - yaw + 180) % 360 - 180
                dy = max(-55, min(55, dy)); P['Head'][2] += .62 * dy; P['Torso'][2] += .2 * dy  # head (and a little chest) to the speaker
            pk = kind; ga = a + mv.get('rise', 0) if gk else a  # brief 5: 'rise' = frames to get up in place (e.g. out of a sit) before the gait starts
            if gk and f < ga:
                loc = p0.copy(); pv_ = self.prev.get(key_)
                if pv_ and 'yaw' not in mv: yaw = pv_['yaw']  # no turning while getting up (the gait step-turns afterwards)
                R0 = self.__dict__.setdefault('rise0', {})
                if f == a: R0[key_] = {s: list((pv_ or {}).get('P', {}).get(s, P[s])) for s in ('LegR', 'LegL')}
                u = smooth((f - a + 1) / max(1, ga - a))  # both legs unfold together, eased; the floor clamp lifts the hips, the pin keeps the soles
                for s in ('LegR', 'LegL'): P[s] = [x + (y - x) * u for x, y in zip(R0[key_][s], P[s])]
                P['Torso'][0] += 25 * math.sin(math.pi * u); legfree = True; pk = 'sit'  # lean forward over the feet to stand (pinned like a sit)
            elif gk:
                if 'yaw' not in mv: d = p1 - p0; yaw = math.degrees(math.atan2(d.x, -d.y))
                g = self._gait(key_, f, ga, b, p0, p1, gk, sc, hb, lw, yaw0 if 'yaw' in mv else yaw, mv.get('linear'))
                loc = g['loc']; roll, lift, tz = self._loco(P, g, gk, hv, sc, f, ga, b, tt, speaking, mv.get('ay')); legfree = True; LS = g['ls']
                if hv and g['new']: self.footfalls.setdefault(name, []).append(f)
                if g['new']: self.steps.setdefault(name, []).append((f, gk))
            elif kind == 'flinch':  # recoil from a near miss (optional step back p0->p1 at 'at'), then scared guard + tremble
                at_ = mv.get('at', 0); u = f - a - at_
                if (p1 - p0).length > .15:
                    pr = lambda x, at_=at_, N=max(1, b - a - 1): smooth((x * N - at_) / 6)
                    g = self._gait(key_, f, a, b, p0, p1, 'walk', sc, hb, lw, yaw0, False, prog=pr); loc = g['loc']
                    dR = math.degrees(g['thR']); P['LegR'] = [-dR * g['fc'], -dR * g['lc'], 0]; P['LegL'] = [dR * g['fc'], dR * g['lc'], 0]
                    legfree = True; LS = g['ls']
                else: loc = p0.copy()
                if u < 0: P = _lerp(P, GUARD, .35); P['Torso'][0] -= 4
                else:
                    k = math.sin(math.pi * min(1, u / 9)) if u < 9 else 0; c = smooth((u - 4) / 8)
                    P = _lerp(_lerp(P, GUARD, c), RECOIL, k); crisp = u < 3
                    P['Torso'][0] += 2 * math.sin(2 * math.pi * 6 * tt); P['ArmR'][0] += 3 * math.sin(2 * math.pi * 5.3 * tt)
                    P['ArmL'][0] += 3 * math.sin(2 * math.pi * 5.9 * tt + 1); P['Head'][2] += 4 * math.sin(2 * math.pi * 2.7 * tt)
                roll *= .3
            elif kind == 'dive':
                if self.fluid and f - a < 2:  # 2-frame anticipation crouch
                    loc = p0.copy()
                    P.update(Torso=[28, 0, 0], ArmR=[35, 10, 0], ArmL=[35, -10, 0], LegR=[-22, 0, 0], LegL=[20, 0, 0], Head=[-10, 0, 0])
                else:
                    t2 = (f - a - (2 if self.fluid else 0)) / max(1, b - a - (3 if self.fluid else 1))
                    h = mv.get('h', .7); loc = p0.lerp(p1, t2); s = min(1, t2 / .5)
                    pitch = 90 * smooth(s); roll = 0
                    z = g0 + .025 + (.225) * smooth(s) + h * math.sin(math.pi * min(1, t2 / .8)) * (1 if t2 < .8 else 0)
                    P['ArmR'] = [-170, -6, 0]; P['ArmL'] = [-160, 10, 0]; P['LegR'] = [12, 0, 0]; P['LegL'] = [22, 0, 0]
                    P['Head'] = [-35, 0, 3 * math.sin(w * 3)]
            elif kind == 'prone':
                pitch = 90; z = g0 + .25; roll = 0
                P['ArmR'] = [-172 + 5 * math.sin(w * 3), -4, 0]; P['ArmL'] = [-150 + 8 * math.sin(w * 2.5), 12, 0]
                P['LegR'] = [8 + 4 * math.sin(w * 2), 0, 0]; P['LegL'] = [14 - 4 * math.sin(w * 2), 0, 0]
                P['Head'] = [-40 + 5 * math.sin(w * 2), 0, 6 * math.sin(w * 1.5)]
            elif kind in ('sit', 'sitslide'):
                if kind == 'sitslide': loc = p0.lerp(p1, 1 - (1 - t) ** 2)
                z = g0 - .42 + .02; roll = 0
                P['LegR'] = [-86, 4, 0]; P['LegL'] = [-84, -4, 0]; P['Torso'][0] = -8 + 3 * math.sin(w * 2)
                if kind == 'sitslide':
                    P['ArmR'] = [-120 + 40 * math.sin(w * 6), 30, 0]; P['ArmL'] = [-70 + 40 * math.sin(w * 5 + 1), -40, 0]
            elif kind == 'jump':
                lift_ = mv.get('h', 6.); crouch = .2; roll = 0
                if t < crouch:
                    P['Torso'][0] = 30 * t / crouch; z = g0 + .025
                    if self.fluid:  # anticipation: wind the arms back and sink before take-off
                        u0 = smooth(t / crouch); P['ArmR'] = [35 * u0, 10, 0]; P['ArmL'] = [35 * u0, -10, 0]
                        P['LegR'] = [-35 * u0, 0, 0]; P['LegL'] = [-35 * u0, 0, 0]; z = g0 + .025 - .12 * u0
                else:
                    u = (t - crouch) / (1 - crouch); z = g0 + .025 + lift_ * u * u
                    P['ArmR'] = [-165, -10, 0]; P['ArmL'] = [-120, 25, 0]; P['LegR'] = [-25, 0, 0]; P['LegL'] = [15, 0, 0]
            elif kind == 'land':
                drop = mv.get('h', 4.); u = min(1, t / .25); z = g0 + .025 + drop * (1 - u) ** 2; roll = 0
                if t < .25: P['ArmR'] = [-150, 30, 0]; P['ArmL'] = [-100, -30, 0]; P['LegR'] = [-20, 0, 0]
                elif self.fluid and t < .45:  # impact squash: knees give, torso pitches, then springs back
                    sq = math.sin(math.pi * (t - .25) / .2); z -= .14 * sq; P['Torso'][0] += 22 * sq
                    P['LegR'] = [-40 * sq, 0, 0]; P['LegL'] = [-40 * sq, 0, 0]; P['ArmR'] = [-60 * sq, 25, 0]; P['ArmL'] = [-60 * sq, -25, 0]
            elif kind == 'crouch':  # lower + snappier: lunge stance, deep torso pitch, guard arms
                P['Torso'] = [44 + 3 * math.sin(w * 3), P['Torso'][1] * .5, 3 * math.sin(w * 1.3)]
                P['ArmR'] = [-82 + 5 * math.sin(w * 4), -14, 0]; P['ArmL'] = [-70 + 5 * math.sin(w * 4 + 1), 16, 0]
                P['Head'] = [-30 + 4 * math.sin(w * 2), 0, 6 * math.sin(w)]; P['LegR'] = [-40, 3, 0]; P['LegL'] = [38, -3, 0]; roll *= .4
            elif kind == 'duck':
                at_ = mv.get('at', 0); up = mv.get('up'); loc = p0.copy()
                e = smooth((f - a - at_) / 2.5) if f >= a + at_ else 0.; crisp = 0 <= f - a - at_ < 3  # HARD drop (round 3)
                if f < a + at_: P = _lerp(P, GUARD, .4)  # already scared before the drop
                eu = smooth((f - a - up) / 3) if up is not None and f >= a + up else 0.
                P = _lerp(P, DUCK, e * (1 - eu)); roll *= 1 - e
                if e > .9 and not eu:  # cower tremble
                    P['Torso'][0] += 1.5 * math.sin(2 * math.pi * 6 * tt); P['ArmR'][0] += 2.5 * math.sin(2 * math.pi * 5.3 * tt + 1)
                    P['ArmL'][0] += 2.5 * math.sin(2 * math.pi * 5.7 * tt + 2); P['Head'][2] += 3 * math.sin(2 * math.pi * 3.1 * tt)
                # brief 4: the rigid legs fold/unfold in 2-3 frames; the feet leave the floor for those frames (a drop / spring-up
                # hop) instead of sweeping 30 cm along it while planted
                if 1 <= f - a - at_ <= 3 or (up is not None and 1 <= f - a - up <= 3): lift = .035 * sc
                if up is not None and f >= a + up:
                    pop = math.sin(math.pi * min(1, (f - a - up) / 7)); P['Torso'][0] -= 12 * pop; P['Head'][0] -= 10 * pop
                    P['ArmR'][0] -= 30 * pop; P['ArmL'][0] -= 25 * pop
                    fa = a + up + 4
                    if (p1 - p0).length > .15 and f >= fa and b - fa > 4:  # scramble away after popping up
                        d = p1 - p0; yaw = math.degrees(math.atan2(d.x, -d.y))
                        g = self._gait(key_, f, fa, b, p0, p1, 'sprint', sc, hb, lw, yaw, mv.get('linear')); loc = g['loc']
                        roll, lift, tz = self._loco(P, g, 'sprint', hv, sc, f, fa, b, tt, False); legfree = True; LS = g['ls']
                        grp = SPR['act']
            elif kind == 'swing':  # round 3: ease into the coil, hold it (anticipation), 3-frame snap, impact, overshoot, slow recovery
                arc = mv.get('arc'); K, RT = (SWU, SWURT) if arc == 'up' else ((SWB, SWBRT) if arc == 'back' else (SW, SWRT))
                def pz(n): return {k_: list(v) for k_, v in (K[n] if sg > 0 else _mirror(K[n])).items()}
                hold = mv.get('hold', 10); w1 = fi - 3 - hold; w0 = w1 - 7
                def mix(n0, n1, s): return _lerp(pz(n0), pz(n1), s), [x + (y - x) * s for x, y in zip(RT[n0], RT[n1])]
                if f < w0: T, rt = pz('guard'), list(RT['guard'])
                elif f < w1: T, rt = mix('guard', 'wind', smooth((f - w0) / 7))
                elif f < fi - 3:  # coil keeps tightening + strain tremble (weight on the back leg)
                    u = (f - w1) / max(1, hold); T, rt = pz('wind'), list(RT['wind'])
                    T['Torso'][2] += -7 * u * (1 if arc != 'back' else -1) * sg; T['Torso'][0] += 3 * u
                    T['ArmR' if sg > 0 else 'ArmL'][0] += 2.5 * math.sin(2 * math.pi * 4.5 * tt); T['Head'][0] += 1.5 * math.sin(2 * math.pi * 3 * tt)
                elif f < fi: T, rt = mix('wind', 'hit', ((f - fi + 3) / 3) ** 1.5); crisp = True
                elif f < fi + 2: T, rt = pz('hit'), list(RT['hit']); T['Torso'][0] += 4 * (1 - (f - fi) / 2); crisp = True
                elif f < fi + 9: T, rt = mix('hit', 'follow', 1 - (1 - (f - fi - 2) / 7) ** 2.2); crisp = f < fi + 4
                else: T, rt = mix('follow', 'guard', smooth((f - fi - 9) / 22))
                T['Torso'][0] += P['Torso'][0] * .6; T['Head'][2] += .3 * P['Head'][2]; T['ArmL' if sg > 0 else 'ArmR'][0] += .4 * (P['ArmL'][0] + 4)  # life
                P = T; roll = rt[1] * sg; yaw += rt[0] * sg; yy = math.radians(yaw0)
                fw = Vector((math.sin(yy), -math.cos(yy), 0)); lf = Vector((math.cos(yy), math.sin(yy), 0))
                ws_ = max(w0, a); loc = p0.lerp(p1, smooth((f - ws_) / max(1, fi - ws_)))  # lunge (step) into the swing
                off = (fw * rt[2] + lf * rt[3] * sg) * sc  # weight shift back on the coil, forward through the hit (sprung below)
                arm = 'ArmR' if sg > 0 else 'ArmL'; AS = {arm: {fi - 2: 1.14, fi - 1: 1.22, fi: 1.1, fi + 1: 1.03}.get(f, 1.)}  # smear stretch
            elif kind == 'stagger':
                pr = lambda u: smooth(min(1, u * 2))
                g = self._gait(key_, f, a, b, p0, p1, 'walk', sc, hb, lw, yaw0, False, prog=pr) if (p1 - p0).length > .15 else None
                if g:
                    loc = g['loc']; dR = math.degrees(g['thR']); P['LegR'] = [-dR * g['fc'], -dR * g['lc'], 0]; P['LegL'] = [dR * g['fc'], dR * g['lc'], 0]
                    legfree = True; LS = g['ls']
                else: loc = p0.lerp(p1, smooth(min(1, t * 2)))
                P['Torso'][0] = -16 + 5 * math.sin(w * 7); P['ArmR'] = [-150, -38, 0]; P['ArmL'] = [-55 + 35 * math.sin(w * 6), 25, 0]
                P['Head'] = [-12 + 8 * math.sin(w * 5), 0, 15 * math.sin(w * 4)]; roll *= .3
            elif kind == 'lookup':
                P['Head'][0] = -24 + 4 * math.sin(w * 2)
                if mv.get('point'): P['ArmR'] = [-155 + 6 * math.sin(w * 3), -12, 0]
            elif kind == 'leap':  # spectacle figure: rising arc
                h = mv.get('h', 5.); loc = p0.lerp(p1, t); z = g0 + .025 + h * math.sin(math.pi * .5 * t); roll = 0
                P['ArmR'] = [-150, -20, 0]; P['ArmL'] = [-60, 30, 0]; P['LegR'] = [-35, 0, 0]; P['LegL'] = [20, 0, 0]
            for part, v in mv.get('pose', {}).items():
                P[part] = [x + (2 * math.sin(w * 2.6 + len(part)) if i == 0 else 0) for i, x in enumerate(v)]
            if mv.get('z') is not None: z = mv['z']
            if self.fluid:
                pv = self.prev.get(key_)
                if pv and (loc.xy - pv.get('loc', loc.xy)).length > 2.: pv = None  # brief 4: set change / teleport = hard cut, no spring carry-over
                if pv and 0 <= f - pv['f'] <= 6:
                    k = min(1., (f - pv['f']) / 2.)  # lag factors are per 2 frames
                    vel = pv.setdefault('V', {}); sm, dm, ll, yk = grp; hold = None
                    if not (legfree or crisp) and kind in PIN and kind not in PIN_BOTH:  # brief 3: a big leg-pose change moves one leg at a time (it steps)
                        dl = {s: max(abs(P[s][i] - pv['P'].get(s, P[s])[i]) for i in range(3)) for s in ('LegR', 'LegL')}
                        if min(dl.values()) > 3: hold = min(dl, key=dl.get)
                    for part, v in P.items():
                        q = pv['P'].get(part, v)
                        if part in ('LegR', 'LegL'):  # legs: plain lag (none while a gait drives them: contacts stay exact)
                            if legfree or crisp: continue
                            if part == hold: P[part] = list(q); continue
                            al = 1 - (1 - ll) ** k; P[part] = [q[i] + (v[i] - q[i]) * al for i in range(3)]
                        elif crisp: vel[part] = [(v[i] - q[i]) * .5 for i in range(3)]  # snap frames hit the key pose exactly
                        else:  # torso/head/arms: damped spring -> anticipation lag, small overshoot, settle
                            vv = vel.get(part, [0., 0., 0.]); st = min(.95, self.LAG.get(part, .5) * .9 * k * sm); dmp = dm ** k
                            vv = [vv[i] * dmp + (v[i] - q[i]) * st for i in range(3)]
                            P[part] = [q[i] + vv[i] for i in range(3)]; vel[part] = vv
                    dy = (yaw - pv['yaw'] + 180) % 360 - 180; yaw = pv['yaw'] + dy * (1 - (.15 if crisp else (.25 if legfree else yk)) ** k)  # gaits turn before the 1st footfall
                    pitch = pv['pitch'] + (pitch - pv['pitch']) * (1 - .45 ** k); roll = pv['roll'] + (roll - pv['roll']) * (1 - (.15 if crisp else .4) ** k)
                    tz = pv['tz'] + (tz - pv['tz']) * (1 - .3 ** k)
                    if 'off' in pv: off = pv['off'] + (off - pv['off']) * (1 - (.12 if crisp else .5) ** k)
                self.prev[key_] = dict(f=f, P={k2: list(v2) for k2, v2 in P.items()}, yaw=yaw, pitch=pitch, roll=roll, tz=tz, off=off.copy(), loc=loc.xy.copy(),
                                       V=(pv or {}).get('V', {}) if pv and 0 <= f - pv['f'] <= 6 else {})
            loc = loc + off
            # feet on the floor (round 3: exact lowest leg-box corner incl. leg angles, leg scale, root pitch/roll -> never below
            # the floor; explicit heights (dive/prone/sit/jump/mv z) are clamped up to it too)
            zx = z; zfn = lambda LS_: (g0 + BASE - _leg_floor(P, LS_, pitch, roll, sc, spec.get('heavy'))) + (lift if zx is None else 0)
            z = zfn(LS) if zx is None else max(zx, zfn(LS))
            if self.fluid:
                loc, z, yaw = self._pin(key_, f, pk, loc, z, g0, P, LS, (pitch, roll, yaw), sc, VL,
                                        lambda LS_: zfn(LS_) if zx is None else max(zx, zfn(LS_)), gait=legfree)
                self.prev[key_]['yaw'] = yaw  # the spring continues from the yaw actually keyed
            kf(R, 'location', f, (loc.x, loc.y, z))
            kf(R, 'rotation_euler', f, (math.radians(pitch), math.radians(roll), math.radians(yaw)))
            kf(actor['Torso'], 'location', f, (0, 0, rig.LEG_H + tz))
            for s in ('LegR', 'LegL'): kf(actor[s], 'scale', f, (1, 1, LS[s]))
            if AS is not None or kind == 'swing':
                for s in ('ArmR', 'ArmL'): kf(actor[s], 'scale', f, (1, 1, (AS or {}).get(s, 1.)))
            for part, v in P.items():
                kf(actor[part], 'rotation_euler', f, A.rad(v))


def react_faces(faces, segs, names, skip=()):
    """Expressions from the move kind on NON-speaking frames (lipsync still drives the mouth while talking)."""
    M = dict(duck=(5, 6), dive=(5, 5), prone=(5, 6), run=(5, 5), sprint=(5, 6), stagger=(5, 6), swing=(4, 7), stomp=(4, 4), crouch=(6, 7))
    for a, b, sid, moves in segs:
        for n, mv in moves.items():
            em = M.get(mv.get('kind'))
            if not em or n not in names or n in skip or n not in faces.eyes: continue
            tk = faces.talk[n]
            for f in range(max(1, a), min(faces.n, b - 1) + 1):
                if any(tk[max(0, f - 6):f + 7]): continue
                faces.eyes[n][f], faces.mouth[n][f] = em


def danger_faces(faces, segs, names, skip=(), panic=()):
    """Round 3 (post-process of the A.Faces arrays before finalize; anim.py untouched): during danger moves (DANGER kinds) the
    face stays scared EVEN WHILE TALKING (eyes 5), and inside panic windows [(f0, f1)] everyone present is at least worried (3).
    In both, no smile/grin/smirk mouth (0/3/8) is allowed: the base mouth becomes 6 (wavy) and lipsync's big open shape (2, a
    grin-like D) is remapped to 5 ('o'); small open (1) stays."""
    for a, b, sid, moves in segs:
        for n, mv in moves.items():
            if n not in names or n in skip or n not in faces.eyes: continue
            dang = mv.get('kind') in DANGER
            for f in range(max(1, a), min(faces.n, b - 1) + 1):
                pn = any(x <= f < y for x, y in panic)
                if not (dang or pn): continue
                if dang: faces.eyes[n][f] = 5
                elif faces.eyes[n][f] not in (3, 4, 5, 6): faces.eyes[n][f] = 3
                if faces.mouth[n][f] in (0, 3, 8): faces.mouth[n][f] = 6
                if faces.talk[n][f] in (2, 3, 8): faces.talk[n][f] = 5


def secondary(cast, end, follow=()):
    """Secondary motion after the performances: chains (rig '<name>_Link*' under the Torso) swing as a damped pendulum from the
    neck, driven by torso pitch/roll and root acceleration (never into the chest); follow=[(obj, arm)] gives held props
    (e.g. EP36 'Michael bat') lag + overshoot from the arm's angular acceleration."""
    with _ipo('BEZIER'):
        for n, act in cast.items():
            T = act['Torso']; links = [o for o in T.children if o.name.startswith(n + '_Link')]
            if not links: continue
            y = sum(o.location.y for o in links) / len(links); top = max(o.location.z for o in links)
            pv = empty(n + '_ChainPivot', links[0].users_collection[0], (0, y, top + .01), T, .05); pv['actor'] = n
            for o in links: o.parent = pv; o.location = o.location - pv.location
            R = act['Root']; W = 7.0; C = 2 * .11 * W; ph = om = ps = oy = 0.  # round 3: livelier, reads at TRACK distance
            for f in range(1, end + 1):
                rr = A.cur(R, 'rotation_euler', f); tr = A.cur(T, 'rotation_euler', f)
                l0, l1, l2 = (Vector(A.cur(R, 'location', g)) for g in (f - 1, f, f + 1)); acc = (l2 - 2 * l1 + l0) * 900
                yz = rr[2] + tr[2]; af = max(-25, min(25, acc.dot(Vector((math.sin(yz), -math.cos(yz), 0)))))
                al = max(-25, min(25, acc.dot(Vector((math.cos(yz), math.sin(yz), 0)))))
                eq = 1.15 * max(0., rr[0] + tr[0]) - 1.1 * af / 9.81; eqy = -1.3 * (rr[1] + tr[1]) - .8 * al / 9.81
                for _ in range(4):
                    dt = 1 / 120; om += (-W * W * (ph - eq) - C * om) * dt; ph += om * dt
                    oy += (-W * W * (ps - eqy) - C * oy) * dt; ps += oy * dt
                    if ph < 0: ph = 0.; om = -.3 * om if om < 0 else om
                    ph = min(ph, 1.25); ps = max(-.6, min(.6, ps))
                if f % 2 or f == end: kf(pv, 'rotation_euler', f, (-ph, ps, 0))
        for ob, arm in follow:
            W = 11.; C = 2 * .3 * W; be = om = 0.; base = ob.rotation_euler.copy()
            for f in range(1, end + 1):
                ang = [A.cur(arm, 'rotation_euler', g)[0] for g in (f - 1, f, f + 1)]
                al = max(-400, min(400, (ang[2] - 2 * ang[1] + ang[0]) * 900))
                for _ in range(4):
                    dt = 1 / 120; om += (-W * W * be - C * om - 1.6 * al) * dt; be += om * dt  # round 3: bigger lag/overshoot
                be = max(-1.0, min(1.0, be))
                if f % 2 or f == end: kf(ob, 'rotation_euler', f, (base.x + be, base.y, base.z))


def visibility(actor, windows, end):
    objs = (actor['Root'], *actor['Root'].children_recursive)
    state = {}
    for f in range(1, end + 1):
        vis = any(a <= f < b for a, b in windows)
        state[f] = vis
    prev = None
    for f in range(1, end + 1):
        if state[f] != prev:
            for o in objs:
                A.key(o, 'hide_render', f, not state[f], 'CONSTANT'); A.key(o, 'hide_viewport', f, not state[f], 'CONSTANT')
            prev = state[f]


def show_window(obj, windows, end):
    objs = [obj, *obj.children_recursive]
    prev = None
    for f in range(1, end + 1):
        v = any(a <= f < b for a, b in windows)
        if v != prev:
            for o in objs:
                A.key(o, 'hide_render', f, not v, 'CONSTANT'); A.key(o, 'hide_viewport', f, not v, 'CONSTANT')
            prev = v


# ------------------------------------------------------------------ head sampling
def sample_heads(scene, actors, end):
    H = {n: {} for n in actors}
    for f in range(1, end):
        scene.frame_set(f)
        for n, a in actors.items():
            hm = a['Head'].matrix_world
            H[n][f] = (hm @ Vector((0, -.19, .2)), (hm.to_quaternion() @ Vector((0, -1, 0))).normalized(), not a['Root'].hide_render, max(1., hm.to_scale().z))  # [3] = body scale (Golem/Hulk) for framing
    return H


def smooth_track(H, name, f, k=6, lo=None, hi=None):
    lo = f - k if lo is None else max(lo, f - k); hi = f + k if hi is None else min(hi, f + k)
    pts = [H[name][g][0] for g in range(lo, hi + 1) if g in H[name]]
    fw = [H[name][g][1] for g in range(lo, hi + 1) if g in H[name]]
    p = sum(pts, Vector()) / len(pts); d = sum(fw, Vector()) / len(fw)
    d.z = 0
    if d.length < 1e-4: d = Vector((0, -1, 0))
    return p, d.normalized()


def rotz(v, deg):
    return Matrix.Rotation(math.radians(deg), 3, 'Z') @ v


class Shots:
    def __init__(self, scene, actors, H, shakes):
        self.scene = scene; self.actors = actors; self.H = H
        self.cov = Coverage(scene, shakes=shakes)

    def pose_fn(self, style, subject, a, b, az, el, listener=None, dist=None, k=6):
        H = self.H

        def fn(f, t):
            F, d = smooth_track(H, subject, min(max(f, 1), max(H[subject])), k, a, b - 1)
            d = rotz(d, az); g = H[subject][min(max(f, 1), max(H[subject]))]; sz = g[3] if len(g) > 3 else 1.  # giants: frame the whole body
            dist_ = dist
            giant = style in (WIDE, TRACK) and sz > 1.05
            if giant:
                F = F + Vector((0, 0, -.45 * (sz - 1))); dist_ = (dist or (5.6 if style == WIDE else 2.7)) * sz
            def low(p):  # round 3: giants (Golem/Hulk) get a low angle looking up (camera ~0.5-1.3 m off their floor)
                if giant:
                    g0 = A.cur(self.actors[subject]['Root'], 'location', min(max(f, 1), max(H[subject])))[2]
                    p.z = max(g0 + .5, p.z - .7 * (sz - .55))
                return p
            if style == ECU:
                dd = (dist or 1.25) - .22 * t
                return F + d * dd + Vector((0, 0, el)), F + Vector((0, 0, -.03))
            if style == TRACK:
                dd = (dist_ or 2.7) - .35 * t
                return low(F + d * dd + Vector((0, 0, .1 + el))), F + Vector((0, 0, -.28 + (.25 if giant else 0)))
            if style == WIDE:
                dd = (dist_ or 5.6) - .6 * t
                return low(F + d * dd + Vector((0, 0, -.75 + el))), F + Vector((0, 0, -.05 + (.2 if giant else 0)))
            if style == OTS:
                L, _ = smooth_track(H, listener, min(max(f, 1), max(H[listener])), k, a, b - 1)
                v = (F - L); v.z = 0; v.normalize(); side = Vector((-v.y, v.x, 0)) * (.5 if az >= 0 else -.5)
                return L - v * (.75 + .1 * t) + side + Vector((0, 0, .1 + el)), F
        return fn

    def lens(self, style):
        return {ECU: 50, TRACK: 35, WIDE: 24, OTS: 40}[style]

    def ok(self, fn, subject, frames, a, b, ots, blockers_hidden=()):
        sc = self.scene
        for f in frames:
            t = (f - a) / max(1, b - a - 1)
            pos, tgt = fn(f, t)
            face = self.H[subject][f][0]
            d = face - pos
            if d.length < .62: return False
            # facing
            fwd = self.H[subject][f][1]
            if not ots and math.degrees(fwd.angle(-d.normalized())) > 68: return False
            dg = bpy.context.evaluated_depsgraph_get()
            hit, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, pos, d.normalized(), distance=d.length - .02)
            if hit and (ob.get('actor') if ob else None) != subject: return False
            if not ots:  # second ray to the chest: rejects pillars/walls that swallow the body while the face peeks out
                g = self.H[subject][f]; chest = face + Vector((0, 0, -.75 * (g[3] if len(g) > 3 else 1.)))
                d2 = chest - pos; hit, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, pos, d2.normalized(), distance=max(0, d2.length - .1))
                if hit and not (ob and ob.get('actor')): return False
                if g[3] > 1.05 and getattr(self, 'strict', False):  # giants: no kid in front of the upper body (preferred pass)
                    d3 = face + Vector((0, 0, -.45 * g[3])) - pos; hit, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, pos, d3.normalized(), distance=max(0, d3.length - .1))
                    if hit and ob.get('actor') != subject: return False
            if getattr(self, 'occl', True) and self.occluder(pos, tgt, subject, f, ots): return False
            if getattr(self, 'occl', True) and not ots:  # v4: set pieces (pillars, walls) filling part of the frame up close
                fw = (Vector(tgt) - pos).normalized(); rt = fw.cross(Vector((0, 0, 1))).normalized(); up = rt.cross(fw)
                for sx in (-.85, -.45, 0, .45, .85):
                    for sy in (.4, 0, -.5):
                        dv = (fw + rt * sx * .29 + up * sy * .51).normalized()
                        hit, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, pos, dv, distance=1.6)
                        if hit and not (ob and ob.get('actor')) and nrm.z < .7 and not (ob and ob.get('noclip')): return False
        return True

    def occluder(self, pos, tgt, subject, f, ots=False):
        """Round 3: reject a lens with a NON-subject actor (body sampled feet->head) within 1.2 m of it, or filling the lower
        frame from close range (the f992 'head across the bottom of the Golem shot' problem). OTS keeps its listener shoulder."""
        fw = (Vector(tgt) - pos).normalized(); rt = fw.cross(Vector((0, 0, 1))).normalized(); up = rt.cross(fw)
        for n, Hn in self.H.items():
            if n == subject or f not in Hn or not Hn[f][2] or ots: continue
            r = Vector(A.cur(self.actors[n]['Root'], 'location', f)); hd = Hn[f][0]
            for u, hw in ((.15, 0), (.45, 0), (.75, 0), (1., 0), (.7, .5), (.7, -.5)):  # v4: + shoulder/arm points
                sd = rt * hw; p = r.lerp(hd, u) + sd; v = p - pos; z = v.dot(fw)
                if z <= 0: continue
                if v.length < 1.2: return True
                x = v.dot(rt) / (z * .29); y = v.dot(up) / (z * .51)  # ~35 mm, 9:16 vertical sensor fit
                if z < 2.4 and abs(x) < 1.05 and -1.15 < y < -.25: return True
        return False

    def add(self, a, b, style, subject, context, listener=None, set_id=None, prefer=None, stunt=False, allow_ecu=True, allow_repeat=False, dist=None, fixed=None):
        sc = self.scene
        last = self.cov.shots[-1]['style'] if self.cov.shots else None
        if last == style and not allow_repeat and not fixed:
            style = {ECU: TRACK, TRACK: ECU, WIDE: TRACK, OTS: ECU}[style]
        if not allow_ecu and style == ECU: style = WIDE if last != WIDE else TRACK
        top = max(self.H[subject])
        frames = sorted({min(f, top) for f in (a, a + 1, (a + b) // 2, max(a + 1, b - 2), max(a, b - 1))})
        # round 3: action shots prefer a 3/4 angle (arm pump, lean and stride read from the side, not foreshortened head-on)
        azs = prefer if prefer is not None else ([32, -32, 46, -46, 18, -18, 58, -58, 0] if stunt else [0, 20, -20, 38, -38, 55, -55])
        giant = max(self.H[subject][f][3] if len(self.H[subject][f]) > 3 else 1. for f in range(a, min(b, top + 1)) if f in self.H[subject]) > 1.05
        if stunt and giant and style == ECU and not fixed: style = TRACK if last != TRACK else WIDE  # never an ECU inside a swinging giant's reach
        order = [style] + [s for s in (TRACK, ECU, WIDE) if s != style]
        if not allow_ecu or (stunt and giant): order = [o for o in order if o != ECU]
        chosen = None
        if fixed:  # v4: hand-placed lens (pos, target) with a slow push-in + light handheld drift, for staged action beats
            P0, T0 = Vector(fixed[0]), Vector(fixed[1])
            def ffn(f, t, P0=P0, T0=T0):
                w = f / 30.; return P0.lerp(T0, .1 * smooth(t)) + Vector((.03 * math.sin(w * 2.3), .02 * math.sin(w * 1.7), .025 * math.sin(w * 2.9))), T0
            chosen = (style, ffn); self.strict = self.occl = False
        # round 3 passes: (giant upper-body clear + no foreground occluder) -> (no occluder) -> (original rules only)
        for self.strict, self.occl in (() if chosen else ((True, True), (False, True), (False, False))):
            for st in order:
                if (st == last and not allow_repeat) or (st == OTS and not listener): continue
                els = [.05, .3, -.15] if st != WIDE else ([.5, 1.0, 0] if giant else [0, .5, 1.0])
                dists = [dist] if (dist and st == style) else [None, 1.0] if st == ECU else ([None, 4.0] if st == WIDE else ([3.5, None] if stunt else [None]))  # stunt TRACK: whole body
                cands = [self.pose_fn(st, subject, a, b, az, el, listener, dist, max(2, round((3 if stunt else 6) * getattr(self, 'kscale', 1)))) for dist in dists for el in els for az in azs]
                alive = list(range(len(cands)))
                for f in frames:
                    sc.frame_set(f)
                    alive = [i for i in alive if self.ok(cands[i], subject, [f], a, b, st == OTS)]
                    if not alive: break
                if alive:
                    chosen = (st, cands[alive[0]]); break
            if chosen:
                if self.strict is False: print('NOTE camera for', context, 'used relaxed pass', 'occl' if self.occl else 'base', flush=True)
                break
        self.strict, self.occl = False, False
        if not chosen:
            st = style
            chosen = (st, self.pose_fn(st, subject, a, b, 0, .05, listener, None, max(2, round((3 if stunt else 6) * getattr(self, 'kscale', 1)))))
            print('WARN no clean camera for', context)
        st, fn = chosen
        cam = self.cov.shot(a, b, st, context, (0, 0, 0), (0, 1, 0), fixed[2] if fixed and len(fixed) > 2 else self.lens(st), track=fn)  # v4: fixed may carry its own focal length
        self.cov.shots[-1].update(subject=subject, ots=st == OTS, stunt=stunt, set_id=set_id)
        return cam


# ------------------------------------------------------------------ HUD
def hud(scene, c, shots, states, beats, end, hold=0, plate=True):
    use_plate = plate
    """states: list of (beat_name, 'TEXT\\nLINE2'). Card per shot, dark plate behind pale text.
    hold>0 (Kendal 2026-12-10: no title over the screen the whole time): each stakes state only shows for
    `hold` frames from when it first appears (the hook card = the opening seconds), then the screen is clear."""
    first_seen = {}
    # plate=False (Kendal 2026-12-10 'no black box text above'): plain white text with a thick black outline, no box
    ink = emit_mat('HUD ink', rig.srgb('FFF3B0'), 1.2); plate = emit_mat('HUD dark plate', rig.srgb('0B1622'), 1.0)
    if not use_plate: ink = emit_mat('HUD white ink', rig.srgb('FFFFFF'), 1.3); olm = emit_mat('HUD black outline', rig.srgb('000000'), 1.0); olm.diffuse_color = (0, 0, 0, 1)
    plate.diffuse_color = (*rig.srgb('0B1622'), 1)
    probe = bpy.data.curves.new('cap probe', 'FONT'); probe.body = 'H'; probe.size = 1
    po = bpy.data.objects.new('cap probe', probe); scene.collection.objects.link(po); bpy.context.view_layer.update()
    cap = po.dimensions.y; bpy.data.objects.remove(po, do_unlink=True)
    for i, s in enumerate(shots):
        f0 = s['f0']
        st = [txt for name, txt in states if beats[name] <= f0]
        if not st: continue
        text = st[-1]
        cam = bpy.data.objects[s['camera']]; lens = cam.data.lens
        d = .35; Hh = d * 36 / lens; W = Hh * 9 / 16
        size = Hh * 98 / 1920 / cap
        lab = label(c, 'STAKES_LABEL_%03d' % i, text, (0, Hh * .35, -d), size, ink, cam)
        lab.data.align_y = 'CENTER'; lab.data.space_line = .95
        bpy.context.view_layer.update()
        dims = lab.dimensions
        if dims.x > W * .9:
            lab.data.size = size * W * .9 / dims.x * 1.0
            bpy.context.view_layer.update(); dims = lab.dimensions
        if use_plate:
            pl = box('HUD plate %03d' % i, c, (dims.x + Hh * .05, dims.y + Hh * .045, .001), (0, Hh * .35, -d - .002), plate, cam, bevel=0)
            # centre the plate on the text's actual bounds
            bb = [Vector(v) for v in lab.bound_box]; cx = (min(v.x for v in bb) + max(v.x for v in bb)) / 2 * lab.scale.x
            cy = (min(v.y for v in bb) + max(v.y for v in bb)) / 2
            pl.location = (cx, Hh * .35 + cy, -d - .002)
            lab['qa_plate'] = pl.name
        else:  # outline = same text grown ~10 px per side (curve offset is per side in object units), just behind
            pl = lab.copy(); pl.data = lab.data.copy(); pl.name = 'HUD outline %03d' % i; c.objects.link(pl)
            pl.data.offset = Hh * 10 / 1920; pl.data.materials.clear(); pl.data.materials.append(olm)
            pl.location = (lab.location.x, lab.location.y, -d - .001)
            lab['qa_outline'] = pl.name
        ev = [name for name, txt in states if beats[name] <= f0][-1]; lab['qa_event_beat'] = ev
        pl['noclip'] = True
        w0, w1 = s['f0'], s['f1']
        if hold:
            fs = first_seen.setdefault(text, f0); w1 = min(w1, fs + hold)
        if w1 <= w0:
            lab.hide_render = pl.hide_render = True; lab.hide_viewport = pl.hide_viewport = True
            bpy.data.objects.remove(pl, do_unlink=True); bpy.data.objects.remove(lab, do_unlink=True); continue
        show_window(lab, [(w0, w1)], end); show_window(pl, [(w0, w1)], end)


# ------------------------------------------------------------------ extras
def solid_boxes(scene):
    out = []
    for o in scene.objects:
        if o.type == 'MESH' and o.get('solid'):
            bb = [o.matrix_world @ Vector(v) for v in o.bound_box]
            lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
            hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
            if hi.z - lo.z < .25 and hi.z < .2: continue  # floor slabs
            out.append((lo, hi))
    return out


IMPACTS = []  # episode impact frames (filled by epNN.py): extras in shot flinch, then cower and settle
FLINCH = dict(Torso=[-24, 0, 0], Head=[-14, 0, 0], ArmR=[-158, 0, 34], ArmL=[-150, 0, -36])  # round 3: bigger, reads in the background
COWER = dict(Torso=[30, 0, 0], Head=[20, 0, 0], ArmR=[-150, 0, 46], ArmL=[-142, 0, -48])


def extra_life(act, k, a, b, p, yaw, seed, look=None):
    """Background extra over [a,b): Root location CONSTANT at p (never slides), varied idle (relaxed / hand on hip / phone /
    look-around, weight shifts, breathing) and impact reactions (flinch toward the action within ~8 frames, then cower, settle)."""
    for f in sorted(set([*range(a, b, 3), b - 1])):
        A.key(act['Root'], 'location', f, (p.x, p.y, p.z + .025), 'CONSTANT' if f == a else 'BEZIER')  # constant spot (no slide)
    style = seed % 4; ph = seed * 1.7 + k
    with _ipo('BEZIER'):
        for f in sorted(set([*range(a, b, 2), b - 1])):
            tt = f / 30 + ph; br = math.sin(2 * math.pi * .3 * tt); sw = 2 * math.pi * tt / 2.3
            roll = 2 * math.tanh(2.5 * math.sin(2 * math.pi * tt / 6))
            P = dict(Torso=[1.5 * br, -1.6 * roll, 3 * math.sin(tt * 1.1)], Head=[3 * math.sin(tt * 1.4), .8 * roll, 8 * math.sin(tt * .8) + 4 * math.sin(sw + 4.2)],
                     ArmR=[-8 + 6 * math.sin(sw), 7, 0], ArmL=[-4 + 6 * math.sin(sw + 2.1), -9, 0])
            if style == 1: P['ArmL'] = [12 + 6 * math.sin(sw + 2.1), -32, 0]  # hand on hip
            elif style == 2: P['ArmR'] = [-78 + 6 * math.sin(sw), -14, 0]; P['Head'][0] += 16 * (1 - max(0, math.sin(tt * .7)) ** 4)  # phone
            elif style == 3: P['Head'][2] = 32 * math.sin(tt * .9); P['Torso'][2] = 8 * math.sin(tt * .9 - .5)  # look around
            hit = max([i for i in IMPACTS if a - 50 < i <= f] or [None], key=lambda i: i or -1)
            if hit is not None:
                u = f - hit; la = look(hit) if look else 0
                wF = smooth((u - 1) / 4) if u < 12 else (1 - smooth((u - 12) / 8) if u < 20 else 0)
                wC = smooth((u - 12) / 8) if 12 <= u < 20 else (1 if 20 <= u < 34 else (1 - smooth((u - 34) / 16) if 34 <= u < 50 else 0))
                P = _lerp(P, FLINCH, wF); P = _lerp(P, COWER, wC); P['Head'][2] += la * (wF + .5 * wC); roll *= 1 - max(wF, wC)
            kf(act['Root'], 'rotation_euler', f, (0, math.radians(roll), math.radians(yaw + 4 * math.sin(tt * .7))))
            for part, v in P.items(): kf(act[part], 'rotation_euler', f, A.rad(v))


def _looker(p, yaw, subj, H):
    def la(i):
        if not subj or subj not in H or not H[subj]: return 0
        q = H[subj][min(max(i, min(H[subj])), max(H[subj]))][0]; d = q - p
        return max(-60, min(60, (math.degrees(math.atan2(d.x, -d.y)) - yaw + 180) % 360 - 180))
    return la


def place_extras(scene, shots, actors, extras, sets, H, end, kinds):
    """For every shot, stand two differently dressed extras where the lens sees their faces unblocked."""
    sc = scene; solids = solid_boxes(sc); subj_of = {s['camera']: s.get('subject') for s in shots}
    names = list(extras); report = []
    # keep extras hidden until placed
    for n in names:
        mark_actor(actors[n], n)
    placed = {n: [] for n in names}
    for si, s in enumerate(shots):
        sid = s.get('set_id'); st = sets.get(sid)
        if not st: continue
        a, b = s['f0'], s['f1']; frames = sorted({a, (a + b - 1) // 2, b - 1})
        cam = bpy.data.objects[s['camera']]
        mains = [n for n in actors if n not in names]
        x0, x1, y0, y1, g = st['area']
        pts = [Vector((x, y, g)) for x in frange(x0, x1, .7) for y in frange(y0, y1, .7)]
        scores = {i: 0 for i in range(len(pts))}; alive = set(range(len(pts)))
        # static rejections
        for i, p in enumerate(pts):
            for lo, hi in solids:
                if lo.x - .9 < p.x < hi.x + .9 and lo.y - .9 < p.y < hi.y + .9 and lo.z < g + 2.4 and hi.z > g + .05:
                    alive.discard(i); break
        for f in frames:
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cp = cam.matrix_world.translation.copy()
            subj = s['subject']; face = H[subj][min(f, max(H[subj]))][0]
            for i in list(alive):
                p = pts[i]; head = p + Vector((0, 0, 1.25))
                q = project(sc, cam, head)
                if not (q.z > 2.5 and .1 < q.x < .9 and .12 < q.y < .9 and q.z < 22): alive.discard(i); continue
                # no main actor nearby (clipping) at this frame
                if any((Vector(A.cur(actors[m]['Root'], 'location', f)).xy - p.xy).length < 1.3 * max(1., actors[m]['Root'].scale.z) + .25 for m in mains if not actors[m]['Root'].hide_render): alive.discard(i); continue
                d = head - cp
                hit, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, cp, d.normalized(), distance=max(0, d.length - .35))
                if hit: alive.discard(i); continue
                # do not block the subject's face
                seg = face - cp; u = max(0, min(1, (p - cp).dot(seg) / seg.length_squared)); near = cp + seg * u
                if (near.xy - p.xy).length < .7 and near.z < g + 2.0 and u < .98: alive.discard(i); continue
                scores[i] += abs(q.x - .5) * -1 + (q.z < 12) * 1
        cand = sorted(alive, key=lambda i: -scores[i])
        pick = []
        for i in cand:
            if all((pts[i] - pts[j]).length > 1.8 for j in pick): pick.append(i)
            if len(pick) == 2: break
        ex = [names[(2 * si) % len(names)], names[(2 * si + 1) % len(names)]]
        if len(pick) < 2:
            report.append(dict(shot=s['camera'], placed=len(pick)))
        for n, i in zip(ex, pick):
            placed[n].append((a, b, pts[i], cam))
    for n in names:
        act = actors[n]
        wins = [(a, b) for a, b, p, cam in placed[n]]
        visibility(act, wins if wins else [(end + 5, end + 6)], end)
        for k, (a, b, p, cam) in enumerate(placed[n]):
            cp = cam.matrix_world.translation
            yaw = math.degrees(math.atan2(cp.x - p.x, -(cp.y - p.y)))
            extra_life(act, k, a, b, p, yaw, sum(map(ord, n)) + k, _looker(p, yaw, subj_of.get(cam.name), H))
    return report


def frange(a, b, s):
    x = a
    while x <= b:
        yield x; x += s


# ------------------------------------------------------------------ loop + finish
def loop_to_opening(scene, cov, actors, end, keep_objects=()):
    scene.frame_set(1)
    opening = bpy.data.objects[cov.shots[0]['camera']]
    pose = {n: {p: (a[p].location.copy(), a[p].rotation_euler.copy()) for p in ('Root', 'Torso', 'Head', 'ArmR', 'ArmL', 'LegR', 'LegL')} for n, a in actors.items()}
    hidden = {n: a['Root'].hide_render for n, a in actors.items()}
    objs = {o: (o.location.copy(), o.rotation_euler.copy(), o.scale.copy(), o.hide_render) for o in keep_objects}
    cam_pose = (opening.matrix_world.translation.copy(), opening.matrix_world.to_euler(), opening.data.lens)
    loop = opening.copy(); loop.data = opening.data.copy(); loop.animation_data_clear(); loop.data.animation_data_clear()
    for m in list(loop.constraints): loop.constraints.remove(m)
    scene.collection.objects.link(loop); loop.name = 'CAM_WIDE_LOOP · opening match'
    loop.location = cam_pose[0]; loop.rotation_euler = cam_pose[1]; loop.data.lens = cam_pose[2]
    cov.shots[-1]['f1'] = end - 3
    mk = scene.timeline_markers.new('Opening match', frame=end - 3); mk.camera = loop
    for f in range(end - 3, end):
        for n, a in actors.items():
            for o in (a['Root'], *a['Root'].children_recursive):
                A.key(o, 'hide_render', f, hidden[n], 'CONSTANT'); A.key(o, 'hide_viewport', f, hidden[n], 'CONSTANT')
            for p, (loc, rot) in pose[n].items():
                A.key(a[p], 'location', f, loc, 'CONSTANT'); A.key(a[p], 'rotation_euler', f, rot, 'CONSTANT')
        for o, (loc, rot, sca, hid) in objs.items():
            A.key(o, 'location', f, loc, 'CONSTANT'); A.key(o, 'rotation_euler', f, rot, 'CONSTANT'); A.key(o, 'scale', f, sca, 'CONSTANT')
            for x in (o, *o.children_recursive):
                A.key(x, 'hide_render', f, hid, 'CONSTANT')
    first = cov.shots[0]
    cov.shots.append(dict(f0=end - 3, f1=end, style=WIDE, context='LOOP', camera=loop.name, subject=first['subject'], set_id=first.get('set_id'), ots=first.get('ots', False), stunt=False))
    return loop


# ------------------------------------------------------------------ round 3: camera post, hit-stop, squash, action FX, light
def _fc(ob, paths):
    return [fc for fc in A.fcurves(ob) if fc.data_path in paths] if ob else []


def _set_keys(fc, pts):
    """Replace every key of fc by [(frame, value)]: Bezier, auto-clamped handles (no linear camera motion)."""
    kp = fc.keyframe_points
    for i in range(len(kp) - 1, -1, -1): kp.remove(kp[i], fast=True)
    kp.add(len(pts))
    for k, (f, v) in zip(kp, pts):
        k.co = (f, v); k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
    fc.update()


def _cam_yaw(M):
    d = M @ Vector((0, 0, -1)); return math.degrees(math.atan2(d.x, d.y))


def camera_fx(scene, cov, end, panic=(), extra_shakes=(), footfalls=None, whip=16., dutch=8.):
    """Round 3 post-process of the searched shot cameras (call BEFORE loop_to_opening and extras placement so both see the
    final cameras). Per shot, re-keyed every frame (Bezier): decaying impact shake (replaces Coverage's short noise modifiers:
    random alternating offsets keyed down over ~12 frames, plus tiny heavy-footfall rumbles), 2-3 frame whip-pan into the new
    framing on cuts between different action subjects, slight handheld drift on stunt shots, dutch tilt (roll) on panic lines,
    quick lens push-in on ECUs. Offsets stay small at the shot check frames so faces stay framed."""
    shakes = [(s_[0], s_[1]) for s_ in cov.shakes] + list(extra_shakes)
    for ff in (footfalls or {}).values(): shakes += [(f, .012) for f in ff]
    prev = None; stats = dict(shots=0, whips=0, dutch=0, shakes=0, push=0)
    for i, s in enumerate(cov.shots):
        cam = bpy.data.objects.get(s['camera']); f0, f1 = s['f0'], s['f1']
        fcs = _fc(cam, ('location', 'rotation_euler'))
        if len(fcs) < 6: prev = None; continue
        for fc in fcs:
            for m in list(fc.modifiers): fc.modifiers.remove(m)
        ch = {(fc.data_path, fc.array_index): fc for fc in fcs}
        base = {f: (Vector([ch['location', k].evaluate(f) for k in range(3)]), Euler([ch['rotation_euler', k].evaluate(f) for k in range(3)]).to_matrix())
                for f in range(f0, f1)}
        stunt = s.get('stunt'); lid = s['context'].split(' ')[0]; rnd = random.Random(i * 7 + 3); ph = [rnd.uniform(0, 6) for _ in range(5)]
        W = 0.
        if prev and prev.get('subject') != s.get('subject') and (stunt or prev.get('stunt')):
            dy = (prev['yaw'] - _cam_yaw(base[f0][1]) + 180) % 360 - 180
            W = math.copysign(min(whip, 6 + .5 * abs(dy)), dy) if abs(dy) > 2 else whip * (1 if i % 2 else -1); stats['whips'] += 1
        roll0 = dutch * (1 if i % 2 else -1) if lid in panic else 0.; stats['dutch'] += bool(roll0)
        mine = [(sf, amp) for sf, amp in shakes if f0 <= sf < f1]; stats['shakes'] += len(mine)
        L, R = [], []; pe = None
        for f in range(f0, f1):
            p, M = base[f][0].copy(), base[f][1].copy(); k = f - f0
            yw = W * (1., .38, .1)[k] if k < 3 else 0.; pt = 0.; rl = roll0 * (.6 + .4 * smooth(k / 3)) if roll0 else 0.
            if stunt:  # handheld drift
                yw += .55 * math.sin(f * .11 + ph[0]) + .25 * math.sin(f * .29 + ph[1]); pt += .35 * math.sin(f * .13 + ph[2])
                p += Vector((.012 * math.sin(f * .09 + ph[3]), .012 * math.sin(f * .07 + ph[4]), .008 * math.sin(f * .12 + ph[0])))
            for sf, amp in mine:
                if 0 <= f - sf < 14:
                    dec = math.exp(-(f - sf) / 3.2); r2 = random.Random(sf * 131 + f); sgn = -1 if (f - sf) % 2 else 1
                    yw += 24 * amp * dec * sgn * r2.uniform(.4, 1); pt += 24 * amp * dec * -sgn * r2.uniform(.3, 1); rl += 12 * amp * dec * r2.uniform(-1, 1)
                    p += Vector([r2.uniform(-1, 1) for _ in range(3)]) * .45 * amp * dec
            M = Matrix.Rotation(math.radians(yw), 3, 'Z') @ M @ Matrix.Rotation(math.radians(pt), 3, 'X') @ Matrix.Rotation(math.radians(rl), 3, 'Z')
            e = M.to_euler('XYZ', pe) if pe else M.to_euler('XYZ'); pe = e
            L.append((f, p)); R.append((f, e))
        for k in range(3):
            _set_keys(ch['location', k], [(f, v[k]) for f, v in L]); _set_keys(ch['rotation_euler', k], [(f, v[k]) for f, v in R])
        if s['style'] == ECU and f1 - f0 >= 18:  # quick push-in on reaction close-ups (lens, so framing/aim is unchanged)
            lf = _fc(cam.data, ('lens',))
            if lf:
                l0 = lf[0].evaluate(f0); _set_keys(lf[0], [(f, l0 * (1 + .16 * (1 - (1 - min(1, (f - f0) / 8)) ** 2))) for f in range(f0, f0 + 9)] + [(f1 - 1, l0 * 1.16)])
                stats['push'] += 1
        stats['shots'] += 1; prev = dict(s, yaw=_cam_yaw(base[f1 - 1][1]))
    print('CAMERA_FX', stats, flush=True)
    return stats


def hitstop(actors, frames, n=3):
    """Hit-stop: every actor's pose (all transform channels of the rig empties, chain pivots, held props) freezes for n frames at
    each big hit, then the motion carries on. Channels with a CONSTANT key inside the hold (window/cut keys) are left alone."""
    cnt = 0
    for act in actors.values():
        for o in (act['Root'], *act['Root'].children_recursive):
            for fc in _fc(o, ('location', 'rotation_euler', 'scale')):
                kp = fc.keyframe_points
                if len(kp) < 2: continue
                for fi in frames:
                    if not (kp[0].co.x < fi and fi + n < kp[-1].co.x): continue
                    idx = [j for j, k in enumerate(kp) if fi - .01 <= k.co.x <= fi + n + .01]
                    if any(kp[j].interpolation == 'CONSTANT' for j in idx): continue
                    lastk = max((k for k in kp if k.co.x < fi - .01), key=lambda k: k.co.x, default=None)
                    if lastk is not None and lastk.interpolation == 'CONSTANT': continue  # held span (extras' spots): never add a Bezier key in it
                    v0, v1 = fc.evaluate(fi), fc.evaluate(fi + n)
                    for j in reversed(idx): kp.remove(kp[j], fast=True)
                    kp.insert(fi, v0, options={'FAST'}).interpolation = 'CONSTANT'; kp.insert(fi + n, v1, options={'FAST'}).interpolation = 'BEZIER'
                    cnt += 1
                fc.update()
    print('HITSTOP', frames, cnt, flush=True)


def squash(actors, perf, extra=()):
    """Volume-preserving squash & stretch on the Root (scale z * s, x/y / sqrt s) for 2-4 frames: swing impacts (stretch on the
    snap, squash on contact), ducks/landings/flinches, heavy footfalls. extra = [(actor, frame, amount)]."""
    ev = []
    for k, n, f, x in perf.events:
        a_ = dict(swing=.07, land=min(.18, .06 + .03 * x.get('h', 1)), flinch=.06).get(k)  # (ducks: root origin below the floor)
        if a_: ev.append((n, f, a_, k == 'swing'))
    ev += [(n, f, .045, False) for n, ff in perf.footfalls.items() for f in ff] + [(n, f, a_, False) for n, f, a_ in extra]
    with _ipo('BEZIER'):
        for n, f, a_, pre in ev:
            if n not in actors: continue
            R = actors[n]['Root']; plan = ([(f - 2, 0.), (f - 1, -.6 * a_)] if pre else [(f - 1, 0.)]) + [(f, a_), (f + 2, -.35 * a_), (f + 4, 0.)]
            if any(A.cur(R, 'location', g)[2] < -.03 for g, _ in plan): continue  # origin below the floor: squash would sink the legs
            bases = [Vector(A.cur(R, 'scale', g)) for g, _ in plan]  # read every base BEFORE keying (no drift)
            for (g, s_), b0 in zip(plan, bases):
                z = 1 - s_; xy = 1 / math.sqrt(z)
                kf(R, 'scale', g, (b0.x * xy, b0.y * xy, b0.z * z))
    print('SQUASH', len(ev), flush=True)


_FX = []


def _fx_mat(name, rgb, strength, alpha=1., grad=False):
    """Emission FX material; grad=True: alpha ramps tail->head along UV x and fades at the edges across UV y (reads as a
    directional motion smear even without real motion blur)."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); m.diffuse_color = (*rgb, 1)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value = (*rgb, 1); em.inputs[1].default_value = strength
    if not grad and alpha >= 1: nt.links.new(em.outputs[0], out.inputs[0]); return m
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mix = nt.nodes.new('ShaderNodeMixShader')
    if grad:
        uv = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs['UV'], sep.inputs[0])
        pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.8; nt.links.new(sep.outputs[0], pw.inputs[0])
        e1 = nt.nodes.new('ShaderNodeMath'); e1.operation = 'MULTIPLY_ADD'; e1.inputs[1].default_value = 2; e1.inputs[2].default_value = -1
        nt.links.new(sep.outputs[1], e1.inputs[0]); e2 = nt.nodes.new('ShaderNodeMath'); e2.operation = 'ABSOLUTE'; nt.links.new(e1.outputs[0], e2.inputs[0])
        e3 = nt.nodes.new('ShaderNodeMath'); e3.operation = 'SUBTRACT'; e3.inputs[0].default_value = 1; nt.links.new(e2.outputs[0], e3.inputs[1])
        mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(pw.outputs[0], mu.inputs[0]); nt.links.new(e3.outputs[0], mu.inputs[1])
        fa = nt.nodes.new('ShaderNodeMath'); fa.operation = 'MULTIPLY'; fa.inputs[1].default_value = alpha; nt.links.new(mu.outputs[0], fa.inputs[0])
        nt.links.new(fa.outputs[0], mix.inputs[0])
    else: mix.inputs[0].default_value = alpha
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])
    for at, v in (('surface_render_method', 'BLENDED'), ('blend_method', 'BLEND')):
        try: setattr(m, at, v)
        except Exception: pass
    return m


def _card_mesh():
    me = bpy.data.meshes.get('FX card')
    if me: return me
    me = bpy.data.meshes.new('FX card'); me.from_pydata([(0, -.5, 0), (1, -.5, 0), (1, .5, 0), (0, .5, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='UVMap')
    for lp, (x, y) in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))): lp.uv = (x, y)
    return me


def _active_cam(scene, f):
    ms = [m for m in scene.timeline_markers if m.camera and m.frame <= f]
    return max(ms, key=lambda m: m.frame).camera if ms else scene.camera


def _card(c, scene, name, pa, pb, width, mat, f, win):
    """Smear/speed-line card from pa (transparent tail) to pb (bright head), turned to face the shot camera at frame f."""
    ax = pb - pa
    if ax.length < .05: return None
    cam = _active_cam(scene, f); view = (cam.matrix_world.translation - (pa + pb) / 2) if cam else Vector((0, -1, 0))
    wd = ax.cross(view)
    if wd.length < 1e-5: return None
    wd = wd.normalized() * width; zn = ax.normalized().cross(wd.normalized())
    o = bpy.data.objects.new(name, _card_mesh()); c.objects.link(o)
    if not o.data.materials: o.data.materials.append(mat)
    o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mat
    M = Matrix.Identity(4)
    for r in range(3): M[r][0], M[r][1], M[r][2], M[r][3] = ax[r], wd[r], zn[r], pa[r]
    o.matrix_world = M; o['noclip'] = True; _FX.append([o, list(win)]); return o


def _ball(c, name, r, loc, mat, win, segs=6):
    o = sphere(name, c, r, loc, mat, segs=segs); o['noclip'] = True; _FX.append([o, list(win)]); return o


def _foot(act):
    lo = None
    for s in ('LegR', 'LegL'):
        m = next((o for o in act[s].children if o.type == 'MESH'), None)
        if not m: continue
        for v in m.bound_box:
            w = m.matrix_world @ Vector(v)
            if lo is None or w.z < lo.z: lo = w
    return lo


def action_fx(scene, c, actors, perf, end, heavy=(), sprint_lines=True):
    """Cheap action effects (low-poly emission balls + gradient-alpha cards, short show_window windows, noclip): spark burst +
    emission flash + light pop + whoosh smear cards on every swing impact; dust ring + debris on heavy impacts, stomps and
    landings/ducks; small footstep dust and speed-line cards on sprints/runs. FX that would cross a check ray (camera -> any
    visible head at the shot check frames) are hidden on that frame by fx_finalize."""
    rnd = random.Random(35); dust = _fx_mat('FX dust', rig.srgb('E8D5B5'), .9); deb = color('FX debris stone', '8A7356')
    spark = _fx_mat('FX spark', rig.srgb('FFD45A'), 14); flash = _fx_mat('FX flash', rig.srgb('FFF4D6'), 20, alpha=.85)
    whoosh = _fx_mat('FX whoosh', rig.srgb('E6F7FF'), 4, alpha=.8, grad=True); speed = _fx_mat('FX speed line', rig.srgb('FFFFFF'), 3, alpha=.55, grad=True)
    def ring(p, f, s=1., n=8, debris=0):
        for i in range(n):
            a = i * math.tau / n + rnd.uniform(-.2, .2); d = Vector((math.cos(a), math.sin(a), 0))
            o = _ball(c, 'FX dust puff', .09 * s, p, dust, [(f, f + 13)])
            with _ipo('BEZIER'):
                for k, u in ((0, 0), (4, .55), (8, .85), (12, 1)):
                    kf(o, 'location', f + k, p + d * (.15 + .75 * u) * s + Vector((0, 0, (.05 + .25 * u) * s)))
                    kf(o, 'scale', f + k, (1 + 1.6 * u,) * 3 if k < 12 else (.05,) * 3)
        for i in range(debris):
            v = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized() * rnd.uniform(1.2, 2.4) * s + Vector((0, 0, rnd.uniform(2, 3.4) * s))
            o = box('FX debris chunk', c, (.07 * s,) * 3, p, deb, bevel=0); o['noclip'] = True; _FX.append([o, [(f, f + 15)]])
            with _ipo('BEZIER'):
                for k in range(0, 15, 2):
                    t = k / 30; q = p + v * t + Vector((0, 0, -4.9 * t * t)); q.z = max(p.z + .04, q.z)
                    kf(o, 'location', f + k, q); kf(o, 'rotation_euler', f + k, (k * .5, k * .3, 0))
    n0 = len(_FX)
    for k, n, fi, x in perf.events:
        if n not in actors: continue
        act = actors[n]; sc = act['Root'].scale.z; scene.frame_set(fi)
        if k == 'swing':
            side = x.get('side', 'R'); hand = act.hand(side); p = hand.matrix_world.translation.copy()
            for i in range(12):  # spark burst
                v = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.2, 1))).normalized() * rnd.uniform(2.5, 4.5)
                o = _ball(c, 'FX spark', .03 * sc, p, spark, [(fi, fi + 9)])
                with _ipo('BEZIER'):
                    for kk in range(0, 9, 2):
                        t = kk / 30; q = p + v * t + Vector((0, 0, -4.9 * t * t)); kf(o, 'location', fi + kk, q); kf(o, 'scale', fi + kk, ((1 - kk / 9) * 1.3 + .1,) * 3)
            o = _ball(c, 'FX impact flash', .22 * sc, p, flash, [(fi, fi + 5)], segs=10)
            with _ipo('BEZIER'):
                for kk, s_ in ((0, .4), (1, 1.25), (3, .7), (4, .1)): kf(o, 'scale', fi + kk, (s_,) * 3)
            ld = bpy.data.lights.new('FX hit light', 'POINT'); ld.shadow_soft_size = .2; ld.color = (1, .9, .7); lo = bpy.data.objects.new('FX hit light', ld)
            c.objects.link(lo); lo.location = p
            for kk, e_ in ((-1, 0), (0, 1800 * sc), (2, 900 * sc), (5, 0)): ld.energy = e_; ld.keyframe_insert('energy', frame=fi + kk)
            pts = {}
            for g in range(fi - 6, fi + 4): scene.frame_set(g); pts[g] = hand.matrix_world.translation.copy()
            for g in range(fi - 3, fi + 3):  # whoosh smear cards along the fist arc
                _card(c, scene, 'FX whoosh', pts[g - 2], pts[g] + (pts[g] - pts[g - 1]) * .3, .26 * sc, whoosh, g, [(g, g + 2)])
            if x.get('heavy'):
                scene.frame_set(fi); ft = _foot(act)
                if ft: ring(Vector((ft.x, ft.y, ft.z + .02)), fi, sc * .9, 9, 5)
        elif k in ('land', 'drop'):
            r = act['Root'].matrix_world.translation; ring(Vector((r.x, r.y, r.z + .03)), fi, max(.7, sc * .8), 8, 3 if k == 'land' else 0)
    for n in heavy:
        for fi in perf.footfalls.get(n, []):
            scene.frame_set(fi); ft = _foot(actors[n])
            if ft: ring(Vector((ft.x, ft.y, ft.z + .02)), fi, actors[n]['Root'].scale.z * .7, 6, 2)
    for n, st in perf.steps.items():
        if n not in actors or n in heavy: continue
        fast = [f for f, gk in st if gk in ('sprint', 'run')]
        for j, fi in enumerate(fast):
            if j % 2: continue
            scene.frame_set(fi); ft = _foot(actors[n])
            if not ft: continue
            for i in range(3):
                d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized()
                o = _ball(c, 'FX step dust', .05, ft + Vector((0, 0, .03)), dust, [(fi, fi + 9)])
                with _ipo('BEZIER'):
                    for kk, u in ((0, 0), (4, .6), (8, 1)): kf(o, 'location', fi + kk, ft + d * .25 * u + Vector((0, 0, .03 + .12 * u))); kf(o, 'scale', fi + kk, ((1 + 1.4 * u) if kk < 8 else .05,) * 3)
        if not sprint_lines: continue
        runs = []
        for fi in fast:
            if runs and fi - runs[-1][1] <= 14: runs[-1][1] = fi
            else: runs.append([fi, fi])
        T = actors[n]['Torso']
        for r0, r1 in runs:
            for j, fi in enumerate(range(r0, r1 + 1, 3)):
                scene.frame_set(fi - 4); q0 = T.matrix_world.translation.copy(); scene.frame_set(fi); q1 = T.matrix_world.translation.copy()
                v = (q1 - q0) / 4; v.z = 0
                if v.length * 30 < 2.2: continue
                sd = v.normalized().cross(Vector((0, 0, 1))) * (.22 if j % 2 else -.22)
                base_ = q1 + sd + Vector((0, 0, (.25 if j % 2 else -.1)))
                _card(c, scene, 'FX speed line', base_ - v * 9, base_ - v * 2, .06, speed, fi, [(fi, fi + 3)])
    print('ACTION_FX objects', len(_FX) - n0, flush=True)


def fx_finalize(scene, cov, actors, end):
    """Key FX visibility; drop an FX object from any shot/dressing check frame where it would cross the ray from the shot camera
    to a visible head (subject, other mains, extras) so the effects never 'block' a face for the checks."""
    vis = lambda w, f: any(x <= f < y for x, y in w)
    frames = {}
    for s in cov.shots:
        for f in {s['f0'], s['f0'] + 1, (s['f0'] + s['f1']) // 2, (s['f0'] + s['f1'] - 1) // 2, max(s['f0'] + 1, s['f1'] - 2), s['f1'] - 1}:
            frames[f] = s['camera']
    drop = {}
    for f, cn in sorted(frames.items()):
        live = [e for e in _FX if vis(e[1], f)]
        if not live: continue
        scene.frame_set(f); cam = bpy.data.objects.get(cn)
        if not cam: continue
        cp = cam.matrix_world.translation.copy()
        heads = [a['Head'].matrix_world @ Vector((0, -.19, .2)) for a in actors.values() if not a['Root'].hide_render] + \
                [a['Head'].matrix_world.translation.copy() for a in actors.values() if not a['Root'].hide_render]
        for e in live:
            o = e[0]; ctr = o.matrix_world @ (sum((Vector(v) for v in o.bound_box), Vector()) / 8); rad = max(o.dimensions) / 2 + .1
            for h in heads:
                sg = h - cp; u = max(0., min(1., (ctr - cp).dot(sg) / max(1e-6, sg.length_squared)))
                if (cp + sg * u - ctr).length < rad: drop.setdefault(o.name, set()).add(f); break
    for o, w in _FX:
        cut = sorted(drop.get(o.name, ()))
        for f in cut:
            nw = []
            for x, y in w:
                if x <= f < y: nw += [(x, f), (f + 1, y)]
                else: nw.append((x, y))
            w = [(x, y) for x, y in nw if y > x]
        show_window(o, w or [(end + 5, end + 6)], end)
    print('FX_FINALIZE objects', len(_FX), 'frames dropped', sum(len(v) for v in drop.values()), flush=True)
    _FX.clear()


def pop_light(scene, rigs, look='AgX - Punchy', sun=None, exposure=None):
    """Round 3 light pass (stays bright + colourful): key lights stronger, smaller (hard shadows) and shadow-casting; fills a bit
    lower (contrast); existing rims up; plus two coloured back/rim spots per set (rigs = [(x, y_back, y_front)]) for character
    separation; optional sun (energy, rgb, (rx, ry, rz) deg); AgX look with more pop."""
    for o in list(scene.objects):
        if o.type != 'LIGHT': continue
        nm = o.name.lower(); L = o.data
        if 'key' in nm:
            L.energy *= 1.45; L.use_shadow = True
            if L.type == 'AREA': L.size = min(L.size, 1.2)
            else: L.shadow_soft_size = min(L.shadow_soft_size, .25)
        elif 'fill' in nm: L.energy *= .72
        elif 'rim' in nm: L.energy *= 1.4
    c = coll('Round3 rim lights')
    for x, yb, yf in rigs:
        for sx, rgb in ((-1, (.55, .85, 1)), (1, (1, .6, .8))):
            ld = bpy.data.lights.new('R3 back rim', 'SPOT'); ld.energy = 2600; ld.color = rgb; ld.spot_size = math.radians(80); ld.spot_blend = .6
            ld.use_shadow = False; o = bpy.data.objects.new('R3 back rim', ld); c.objects.link(o)
            o.location = (x + 4.2 * sx, yb - .7, 4.4); o.rotation_euler = (Vector((x - 1.2 * sx, (yb + yf) / 2, 1.3)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    if sun:
        ld = bpy.data.lights.new('R3 sun key', 'SUN'); ld.energy, ld.color = sun[0], sun[1]; ld.angle = math.radians(.8); ld.use_shadow = True
        o = bpy.data.objects.new('R3 sun key', ld); c.objects.link(o); o.rotation_euler = A.rad(sun[2])
    for o in scene.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN' and not o.name.startswith('R3'): o.data.angle = min(o.data.angle, math.radians(1.2)); o.data.use_shadow = True
    if look: scene.view_settings.look = look
    if exposure is not None: scene.view_settings.exposure = exposure


def render_settings(scene, end):
    from . import sets
    scene.frame_start = 1; scene.frame_end = end - 1
    sets.world_and_render(scene)
    scene.eevee.use_raytracing = False; scene.eevee.use_fast_gi = False; scene.eevee.taa_render_samples = 12
    scene.view_settings.view_transform = 'AgX'; scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = .3; scene.render.dither_intensity = 0
    if hasattr(scene.render, 'use_motion_blur'):  # V.MOTION_BLUR (round 3): off until the supervisor has measured the cost
        scene.render.use_motion_blur = MOTION_BLUR; scene.render.motion_blur_shutter = .5


def sky(scene, top, horizon, strength=1.0):
    w = scene.world; nt = w.node_tree; bg = nt.nodes['Background']
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    ramp.color_ramp.elements[0].position = .5; ramp.color_ramp.elements[0].color = (*rig.srgb(horizon), 1)
    ramp.color_ramp.elements[1].position = .75; ramp.color_ramp.elements[1].color = (*rig.srgb(top), 1)
    nt.links.new(sep.outputs['Z'], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = strength


def place_extras_framed(scene, shots, actors, extras, sets, H, end, kinds=('exterior', 'common_room'), defer_verify=False):
    """Exterior shots: put two differently dressed extras where the lens sees their heads at every sampled frame.
    Candidates come from screen positions un-projected onto the head-height plane (works for tight ECUs too)."""
    sc = scene; solids = solid_boxes(sc); names = list(extras); report = []; subj_of = {s['camera']: s.get('subject') for s in shots}
    for n in names: mark_actor(actors[n], n)
    mains = [n for n in actors if n not in names]
    placed = {n: [] for n in names}; info = []
    # real head-origin height of the extras (the dressing check ray-casts to the Head origin, not to a 1.25 m guess)
    sc.frame_set(1); hs = sorted(actors[n]['Head'].matrix_world.translation.z - actors[n]['Root'].matrix_world.translation.z for n in names)
    HH = hs[len(hs) // 2] if hs and .6 < hs[len(hs) // 2] < 3 else 1.25
    print('EXTRAS_HH', round(HH, 3), [round(h, 3) for h in hs], flush=True)
    for si, s in enumerate(shots):
        st = sets.get(s.get('set_id'))
        if not st or st['kind'] not in kinds: continue
        a, b = s['f0'], s['f1']; frames = sorted({a, (a + b - 1) // 2, b - 1}); dense = sorted(set([*range(a, b, 2), b - 1]))
        cam = bpy.data.objects[s['camera']]; x0, x1, y0, y1, g = st['area']
        sc.frame_set(frames[1]); mw = cam.matrix_world.copy(); cp = mw.translation.copy()
        fr = cam.data.view_frame(scene=sc)  # 4 corners in camera space at depth -d
        xs = [v.x for v in fr]; ys = [v.y for v in fr]; zf = fr[0].z
        cands = []
        for sx in sorted([.06 + .04 * i for i in range(23)], key=lambda v: -abs(v - .5)):
            for sy in [.12 + .04 * i for i in range(20)]:
                vx = min(xs) + (max(xs) - min(xs)) * sx; vy = min(ys) + (max(ys) - min(ys)) * sy
                d = (mw.to_3x3() @ Vector((vx, vy, zf))).normalized()
                if abs(d.z) < 1e-4: continue
                t = (g + HH - cp.z) / d.z
                if not (2.2 < t < 26): continue
                head = cp + d * t; p = Vector((head.x, head.y, g))
                if not (x0 - 3 < p.x < x1 + 3 and y0 - 3 < p.y < y1 + 3): continue
                if any(lo.x - .9 < p.x < hi.x + .9 and lo.y - .9 < p.y < hi.y + .9 and lo.z < g + 2.4 and hi.z > g + .05 for lo, hi in solids): continue
                cands.append((sx, p))
            vx = min(xs) + (max(xs) - min(xs)) * sx; vy = (min(ys) + max(ys)) / 2
            dh = (mw.to_3x3() @ Vector((vx, vy, zf))); dh.z = 0
            if dh.length > 1e-4:
                dh.normalize()
                for k in range(48):
                    p = cp + dh * (2.5 + .4 * k); p.z = g
                    if not (x0 - 3 < p.x < x1 + 3 and y0 - 3 < p.y < y1 + 3): continue
                    if any(lo.x - .9 < p.x < hi.x + .9 and lo.y - .9 < p.y < hi.y + .9 and lo.z < g + 2.4 and hi.z > g + .05 for lo, hi in solids): continue
                    cands.append((sx, p))
        why = {}
        def test(cands, mx, my):
            alive = []
            for sx, p in cands:
                ok = True
                for f in dense:
                    sc.frame_set(f)
                    if any(not actors[m]['Root'].hide_render and (Vector(A.cur(actors[m]['Root'], 'location', f)).xy - p.xy).length < 1.3 * max(1., actors[m]['Root'].scale.z) + .15 for m in mains):
                        ok = False; why['near'] = why.get('near', 0) + 1; break
                    if f in frames:
                        c2 = cam.matrix_world.translation.copy(); head = p + Vector((0, 0, HH)); q = project(sc, cam, head)
                        if not (q.z > 1.5 and mx < q.x < 1 - mx and my < q.y < 1 - my): ok = False; why['frame'] = why.get('frame', 0) + 1; break
                        dg = bpy.context.evaluated_depsgraph_get(); dd = head - c2
                        hit, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, c2, dd.normalized(), distance=max(0, dd.length - .35))
                        if hit: ok = False; why['hit:' + (ob.name[:18] if ob else '?')] = why.get('hit:' + (ob.name[:18] if ob else '?'), 0) + 1; break
                        subj = s['subject']; face = H[subj][min(f, max(H[subj]))][0]; seg = face - c2
                        u = max(0, min(1, (p - c2).dot(seg) / seg.length_squared)); near = c2 + seg * u
                        if (near.xy - p.xy).length < 1.0 and u < .98: ok = False; why['face'] = why.get('face', 0) + 1; break
                if ok: alive.append((sx, p))
            return alive
        def choose(alive, pick, gap):
            for sx, p in alive:
                if len(pick) == 3: break  # 3 extras per exterior shot: the check needs any 2 visible, the 3rd is slack
                # different screen columns too: depth-graded candidates share a column, so the 2nd extra hid behind the 1st
                if all((p - q).length > 1.8 and abs(sx - sq) >= gap for sq, q in pick): pick.append((sx, p))
            return pick
        al1 = test(cands, .04, .06); alive_all = list(al1); pick = choose(al1, [], .12)
        if len(pick) < 2 or len(al1) < 25:
            # fallback (tight TRACK shots): wider screen grid and depth rays on 3 screen rows, slightly looser in-frame margin
            more = []
            sc.frame_set(frames[1])
            for sx in [.03 + .03 * i for i in range(32)]:
                for ry in (.3, .5, .7):
                    vx = min(xs) + (max(xs) - min(xs)) * sx; vy = min(ys) + (max(ys) - min(ys)) * ry
                    dh = (mw.to_3x3() @ Vector((vx, vy, zf))); dh.z = 0
                    if dh.length < 1e-4: continue
                    dh.normalize()
                    for k in range(70):
                        p = cp + dh * (1.8 + .35 * k); p.z = g
                        if not (x0 - 4 < p.x < x1 + 4 and y0 - 4 < p.y < y1 + 4): continue
                        if any(lo.x - .9 < p.x < hi.x + .9 and lo.y - .9 < p.y < hi.y + .9 and lo.z < g + 2.4 and hi.z > g + .05 for lo, hi in solids): continue
                        more.append((sx, p))
            al2 = test(more, .025, .04); alive_all += al2; pick = choose(al2, pick, .08)
        ex = [names[(3 * si + j) % len(names)] for j in range(3)]
        if len(pick) < 2: report.append(dict(shot=s['camera'], placed=len(pick), cands=len(cands), why=why))
        for n, (sx, p) in zip(ex, pick): placed[n].append((a, b, p, cam))
        info.append((s, frames, cam, list(zip(ex, pick)), alive_all, st['area'], dense))
    def key_one(n, k, a, b, p, cam):
        act = actors[n]
        sc.frame_set((a + b) // 2); cp = cam.matrix_world.translation
        yaw = math.degrees(math.atan2(cp.x - p.x, -(cp.y - p.y)))
        extra_life(act, k, a, b, p, yaw, sum(map(ord, n)) + k, _looker(p, yaw, subj_of.get(cam.name), H))
    for n in names:
        act = actors[n]; wins = [(a, b) for a, b, p, cam in placed[n]]
        visibility(act, wins if wins else [(end + 5, end + 6)], end)
        for k, (a, b, p, cam) in enumerate(placed[n]):
            key_one(n, k, a, b, p, cam)
    def verify_all():
        vrep = []
        # Verify pass after keyframing: same rule as the dressing check (real Head origin inside the frame and an
        # unblocked ray from the lens, at the shot's start/mid/end). Re-place an extra that fails; never edits the check.
        vwhy = {}
        def seen(n, cam):
            act = actors[n]; head = act['Head']
            if head.hide_render: vwhy['hidden'] = vwhy.get('hidden', 0) + 1; return False
            q = project(sc, cam, head.matrix_world.translation)
            if not (q.z > 0 and 0 <= q.x <= 1 and 0 <= q.y <= 1): vwhy['frame'] = vwhy.get('frame', 0) + 1; return False
            c = cam.matrix_world.translation.copy(); d = head.matrix_world.translation - c
            hit, _, _, _, ob, _ = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), c, d.normalized(), distance=max(0, d.length - .02))
            if (not hit) or (ob is not None and ob.get('actor') == act['Root'].get('actor')): return True
            key = 'hit:' + (ob.name[:18] if ob else '?'); vwhy[key] = vwhy.get(key, 0) + 1; return False
        def fresh(s, frames, cam, area, dense):
            # dense screen scan evaluated against the FULL scene (faces, props, HUD now exist), lower 3/4 of frame only
            x0, x1, y0, y1, g = area; out = []
            sc.frame_set(frames[len(frames) // 2]); mw = cam.matrix_world.copy(); cp = mw.translation.copy()
            fr = cam.data.view_frame(scene=sc); xs = [v.x for v in fr]; ys = [v.y for v in fr]; zf = fr[0].z
            for sx in [.04 + .03 * i for i in range(31)]:
                for sy in [.1 + .05 * i for i in range(14)]:
                    vx = min(xs) + (max(xs) - min(xs)) * sx; vy = min(ys) + (max(ys) - min(ys)) * sy
                    d = (mw.to_3x3() @ Vector((vx, vy, zf))).normalized()
                    if abs(d.z) < 1e-4: continue
                    t = (g + HH - cp.z) / d.z
                    if not (2.0 < t < 30): continue
                    hp = cp + d * t; p = Vector((hp.x, hp.y, g))
                    if not (x0 - 4 < p.x < x1 + 4 and y0 - 4 < p.y < y1 + 4): continue
                    if any(lo.x - .9 < p.x < hi.x + .9 and lo.y - .9 < p.y < hi.y + .9 and lo.z < g + 2.4 and hi.z > g + .05 for lo, hi in solids): continue
                    ok = True
                    for f in dense:
                        sc.frame_set(f)
                        if any(not actors[m]['Root'].hide_render and (Vector(A.cur(actors[m]['Root'], 'location', f)).xy - p.xy).length < 1.3 * max(1., actors[m]['Root'].scale.z) + .15 for m in mains): ok = False; break
                        if f in frames:
                            c2 = cam.matrix_world.translation.copy(); head = p + Vector((0, 0, HH)); q = project(sc, cam, head)
                            if not (q.z > 1.5 and .02 < q.x < .98 and .03 < q.y < .8): ok = False; break
                            dd = head - c2
                            hit, _, _, _, ob, _ = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), c2, dd.normalized(), distance=max(0, dd.length - .3))
                            if hit and not (ob and str(ob.get('actor', '')).startswith('Extra')): ok = False; break
                            subj = s['subject']; face = H[subj][min(f, max(H[subj]))][0]; seg = face - c2
                            u = max(0, min(1, (p - c2).dot(seg) / seg.length_squared)); near = c2 + seg * u
                            if (near.xy - p.xy).length < 1.0 and u < .98: ok = False; break
                    if ok: out.append((sx, p))
            return out
        for s, frames, cam, pairs, alive_all, area, dense in info:
            if len(pairs) < 2: continue
            def ok_all():
                for f in frames:
                    sc.frame_set(f)
                    if sum(1 for n, _ in pairs if seen(n, cam)) < 2: return False
                return True
            if ok_all(): continue
            a, b = s['f0'], s['f1']; good = False; vwhy.clear(); alive_all = fresh(s, frames, cam, area, dense) + list(alive_all)
            for idx in range(len(pairs)):
                n, (sx0, p0) = pairs[idx]; k = next(i for i, w in enumerate(placed[n]) if w[0] == a)
                others = [q for j, (_, q) in enumerate(pairs) if j != idx]; tries = 0
                for sx, p in alive_all:
                    if tries >= 100: break
                    if any((p - op).length <= 1.8 or abs(sx - osx) < .08 for osx, op in others) or (p - p0).length < .3: continue
                    tries += 1
                    key_one(n, k, a, b, p, cam); placed[n][k] = (a, b, p, cam); pairs[idx] = (n, (sx, p))
                    if ok_all(): good = True; break
                if good: break
                key_one(n, k, a, b, p0, cam); placed[n][k] = (a, b, p0, cam); pairs[idx] = (n, (sx0, p0))
            if not good:
                # third extra: the check counts ANY two visible extras, so bring in a free extra (no window in this shot)
                def two_seen(members):
                    for f in frames:
                        sc.frame_set(f)
                        if sum(1 for n in members if seen(n, cam)) < 2: return False
                    return True
                used = [n for n, _ in pairs]
                for n3 in [n for n in names if n not in used and not any(wa < b and a < wb for wa, wb, _, _ in placed[n])]:
                    wins3 = [(wa, wb) for wa, wb, _, _ in placed[n3]] + [(a, b)]
                    visibility(actors[n3], wins3, end); k3 = len(placed[n3]); tries = 0
                    for sx, p in alive_all:
                        if tries >= 100: break
                        if any((p - q).length <= 1.8 or abs(sx - qs) < .08 for _, (qs, q) in pairs): continue
                        tries += 1
                        key_one(n3, k3, a, b, p, cam)
                        if two_seen(used + [n3]): good = True; placed[n3].append((a, b, p, cam)); break
                    if good: break
                    visibility(actors[n3], [(wa, wb) for wa, wb, _, _ in placed[n3]] or [(end + 5, end + 6)], end)
                    for o in (actors[n3]['Root'], *actors[n3]['Root'].children_recursive):  # undo the trial window's 'visible' key at a
                        A.key(o, 'hide_render', a, True, 'CONSTANT'); A.key(o, 'hide_viewport', a, True, 'CONSTANT')
            if not good: vrep.append(dict(shot='VERIFY ' + s['camera'], placed=1, cands=len(alive_all), why=dict(vwhy)))
        return vrep
    global LAST_VERIFY
    LAST_VERIFY = verify_all
    if not defer_verify: report += verify_all()
    return report
