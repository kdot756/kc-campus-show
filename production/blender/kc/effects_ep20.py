"""EP20 effects: the 12-foot Crimson Cap Golem (neon-red CAP blocks and static lightning), the vent surge,
the emitter's crackle, shockwave and smoke, the confetti implosion, sweat and the crimson light shift."""
import math
import random

import bpy
from mathutils import Vector

from . import anim as A
from .effects_ep12 import burst, flake_mesh, show
from .props_ep09 import ribbon
from .props_ep15 import sweat
from .rig import srgb, torus
from .sets_ep20 import PX, VENT
from .util import box, coll, emit_mat, empty, mat, sphere

IMPACT = "/opt/kc/fonts/impact.ttf"
GOLEM_START = (PX-.90, -4.60)        # cold-open charge start
COLD_END = (PX-.80, -3.15)           # where the charge freezes
FINAL_Y = -3.10                      # it never gets past the hedge gap
EMITTER_REST = (PX+.35, -3.45, .045)


def golem_y(f, b):
    """Golem root y on the quad after it forms: lunges in chunks, stomps in place between them."""
    track = ((b["golem_formed"], VENT[1]), (b["golem_step"]+72, -3.62), (b["stomp"]-6, -3.58), (b["stomp"]+14, -3.42),
             (b["bolt"], -3.16), (b["poof"], FINAL_Y))
    if f <= track[0][0]:
        return track[0][1]
    for (f0, y0), (f1, y1) in zip(track, track[1:]):
        if f <= f1:
            return y0+(y1-y0)*(f-f0)/(f1-f0)
    return track[-1][1]


def _text(col, name, words, loc, size, material, parent, font):
    data = bpy.data.curves.new(name, "FONT")
    data.body, data.size, data.font = words, size, font
    data.align_x, data.align_y = "CENTER", "CENTER"
    data.extrude = .006
    data.materials.append(material)
    obj = bpy.data.objects.new(name, data)
    col.objects.link(obj)
    obj.parent = parent
    obj.location, obj.rotation_euler = loc, (math.pi/2, 0, 0)
    return obj


def build_golem(col):
    """Blocky 3.7 m giant built facing local -Y; the root sits on the ground between its feet."""
    font = bpy.data.fonts.load(IMPACT, check_existing=True)
    # Saturated red at low emission so AgX keeps it crimson instead of washing it to salmon.
    block = mat("Cap Golem neon crimson block", srgb("3A0307"), rough=.35, emission=(1., .012, .01), strength=.42)
    hot = mat("Cap Golem hot red block", srgb("5A050B"), rough=.3, emission=(1., .03, .015), strength=.75)
    core_m = emit_mat("Cap Golem static core", (1., .06, .02), 2.4)
    letters = emit_mat("Cap Golem CAP lettering", srgb("FFE6DC"), 1.6)
    eye_m = emit_mat("Cap Golem eyes", (1., .85, .3), 3.0)
    root = empty("Crimson Cap Golem", col, size=.4)
    hips = empty("Golem hips", col, (0, 0, 1.45), root, .3)
    blocks = []

    def b(name, size, loc, parent, material=block, words=None, wsize=.16):
        obj = box(name, col, size, loc, material, parent, bevel=.035)
        blocks.append(obj)
        if words:
            t = _text(col, name+" CAP", words, (0, -size[1]/2-.008, 0), wsize, letters, obj, font)
            t["golem_text"] = True
        return obj

    b("Golem pelvis block", (1.20, .70, .42), (0, 0, .08), hips, hot)
    legs = {}
    for side, x in (("L", .42), ("R", -.42)):
        leg = empty(f"Golem leg {side}", col, (x, 0, 0), hips, .2)
        b(f"Golem thigh {side}", (.56, .56, .62), (0, 0, -.36), leg, words="CAP", wsize=.15)
        b(f"Golem shin {side}", (.50, .52, .55), (0, -.02, -.95), leg)
        b(f"Golem foot {side}", (.64, .80, .27), (0, -.10, -1.315), leg, hot)
        legs[side] = leg
    torso = empty("Golem torso", col, (0, 0, .30), hips, .3)
    core = sphere("Golem static core", col, 1, (0, .05, .55), core_m, torso, scale=(.62, .30, .48), segs=16)
    for row, z in enumerate((.27, .80)):
        for colm, x in enumerate((-.545, 0., .545)):
            b(f"Golem chest CAP block r{row}c{colm}", (.51, .62, .50), (x, 0, z), torso,
              hot if (row+colm) % 2 else block, words="CAP", wsize=.17)
    head = empty("Golem head", col, (0, 0, 1.08), torso, .25)
    b("Golem head block", (.80, .70, .62), (0, 0, .33), head)
    b("Golem jaw block", (.62, .58, .16), (0, -.04, .02), head, hot)
    for x in (-.17, .17):
        eye = box("Golem glowing eye", col, (.20, .03, .07), (x, -.36, .40), eye_m, head, bevel=0,
                  rot=(0, math.copysign(.32, x), 0))
        blocks.append(eye)
    for k, x in enumerate((-.24, 0., .24)):
        b("Golem crown block", (.18, .18, .22+.06*(k == 1)), (x, 0, .74+.03*(k == 1)), head, hot)
    arms = {}
    for side, x in (("L", .99), ("R", -.99)):
        arm = empty(f"Golem arm {side}", col, (x, 0, .84), torso, .2)
        b(f"Golem shoulder {side}", (.50, .58, .46), (0, 0, .04), arm, hot)
        b(f"Golem upper arm {side}", (.44, .46, .58), (0, 0, -.36), arm)
        b(f"Golem forearm {side}", (.48, .50, .55), (0, 0, -.92), arm)
        b(f"Golem fist {side}", (.62, .62, .54), (0, -.02, -1.44), arm, hot, words="CAP", wsize=.16)
        arms[side] = arm
    root.rotation_euler.z = math.pi        # faces north toward the patio
    return dict(root=root, hips=hips, torso=torso, head=head, legs=legs, arms=arms, blocks=blocks, core=core)


def _key_rot(obj, f, deg, interp="BEZIER"):
    A.key(obj, "rotation_euler", f, A.rad(deg), interp)


def _step(g, f, side, lift=.10, dur=9):
    """One heavy step that lands on frame f."""
    leg = g["legs"][side]
    other = g["legs"]["L" if side == "R" else "R"]
    _key_rot(leg, f-dur, (0, 0, 0))
    _key_rot(leg, f-dur//2, (-28, 0, 0))
    _key_rot(leg, f, (0, 0, 0))
    _key_rot(other, f-dur//2, (10, 0, 0))
    _key_rot(other, f, (0, 0, 0))
    A.key(g["hips"], "location", f-dur, (0, 0, 1.45))
    A.key(g["hips"], "location", f-dur//2, (0, 0, 1.45+lift))
    A.key(g["hips"], "location", f, (0, 0, 1.40))
    A.key(g["hips"], "location", f+3, (0, 0, 1.45))
    sway = 5 if side == "L" else -5
    _key_rot(g["torso"], f, (4, 0, sway))


def animate_golem(scene, g, b, end):
    root, hips, torso, head = g["root"], g["hips"], g["torso"], g["head"]
    arms = g["arms"]
    # Cold open: a charge across the quad toward the patio, freeze, then a rewind slide back.
    A.key(root, "location", 1, (*GOLEM_START, 0), "LINEAR")
    steps = list(range(10, b["cold_freeze"]+1, 12))
    for i, f in enumerate(steps):
        u = (f-1)/(b["cold_freeze"]-1)
        p = Vector(GOLEM_START).lerp(Vector(COLD_END), u)
        A.key(root, "location", f, (p.x, p.y, 0), "BEZIER")
        _step(g, f, "L" if i % 2 else "R", lift=.14, dur=8)
    A.key(root, "location", b["cold_freeze"], (*COLD_END, 0), "CONSTANT")
    _key_rot(arms["R"], 1, (-158, 8, 0), "CONSTANT")
    _key_rot(arms["L"], 1, (-70, -14, 0), "CONSTANT")
    _key_rot(head, 1, (8, 0, 0), "CONSTANT")
    _key_rot(torso, b["cold_freeze"], (8, 0, 0), "CONSTANT")
    rew0, rew1 = b["cold_freeze"]+9, b["rewind"]-2
    A.key(root, "location", rew0, (*COLD_END, 0), "LINEAR")
    A.key(root, "location", rew1, (*GOLEM_START, 0), "CONSTANT")

    # The vent surge: it rises out of the ground as the blocks pop into place, head first.
    rise, formed = b["golem_rise"], b["golem_formed"]
    A.key(root, "location", rise-1, (VENT[0], VENT[1], -3.8), "CONSTANT")
    A.key(root, "location", rise, (VENT[0], VENT[1], -3.4), "BEZIER")
    A.key(root, "location", formed, (VENT[0], VENT[1], 0.), "BEZIER")
    for part in (hips, torso, head, arms["L"], arms["R"], *g["legs"].values()):
        _key_rot(part, rise-1, (0, 0, 0), "CONSTANT")
    A.key(hips, "location", rise-1, (0, 0, 1.45), "CONSTANT")
    _key_rot(arms["R"], rise, (-30, 40, 0))
    _key_rot(arms["L"], rise, (-30, -40, 0))
    scene.frame_set(formed)
    order = sorted(g["blocks"], key=lambda o: -o.matrix_world.translation.z)
    for i, obj in enumerate(order):
        t0 = rise+round(i*(formed-rise-10)/len(order))
        A.key(obj, "scale", 1, (1, 1, 1), "CONSTANT")
        A.key(obj, "scale", rise-1, (0, 0, 0), "CONSTANT")
        A.key(obj, "scale", t0, (0, 0, 0), "BEZIER")
        A.key(obj, "scale", t0+5, (1.18, 1.18, 1.18), "BEZIER")
        A.key(obj, "scale", t0+9, (1, 1, 1), "CONSTANT")
    # Roar: head thrown back, arms wide.
    roar = b["golem_roar"]
    _key_rot(head, roar-4, (0, 0, 0))
    _key_rot(head, roar+2, (-24, 0, 0))
    _key_rot(torso, roar+2, (-10, 0, 0))
    _key_rot(arms["R"], roar+2, (-60, 70, 0))
    _key_rot(arms["L"], roar+2, (-60, -70, 0))
    _key_rot(head, roar+26, (-18, 0, 4))
    _key_rot(head, roar+34, (6, 0, 0))
    _key_rot(arms["R"], roar+34, (-35, 18, 0))
    _key_rot(arms["L"], roar+34, (-35, -18, 0))
    # Heavy steps on the music's footfalls; the root glides forward in lunges.
    landings = [f for f in range(b["golem_step"], b["poof"]-6, 18)]
    for i, f in enumerate(landings):
        _step(g, f, "L" if i % 2 else "R", lift=.12 if f < b["stomp"]-20 or f > b["stomp"]+20 else .2)
        A.key(root, "location", f, (VENT[0]+.05*math.sin(i*.7), golem_y(f, b), 0.), "BEZIER")
    # The massive glowing fist goes up during L13 and comes down on the stomp.
    fist = b["fist_raise"]
    _key_rot(arms["R"], fist-8, (-40, 18, 0))
    _key_rot(arms["R"], fist+4, (-172, 6, 0))
    for k, f in enumerate(range(fist+16, b["stomp"]-8, 20)):
        _key_rot(arms["R"], f, (-166+6*(k % 2), 8, 0))
    _key_rot(arms["R"], b["stomp"]-6, (-176, 4, 0))
    _key_rot(arms["R"], b["stomp"]+2, (-62, 10, 0))
    _key_rot(arms["L"], fist+4, (-50, -30, 0))
    for k, f in enumerate(range(b["stomp"]+20, b["poof"]-10, 40)):
        _key_rot(arms["R"], f, (-70+18*(k % 2), 14, 0))
        _key_rot(arms["L"], f+20, (-72+18*(k % 2), -14, 0))
        _key_rot(head, f+10, (4, 0, 10*(-1)**k))
    # Implosion: a swell then collapse to a point at the poof.
    poof = b["poof"]
    A.key(root, "scale", 1, (1, 1, 1), "CONSTANT")
    A.key(root, "scale", poof-3, (1, 1, 1), "BEZIER")
    A.key(root, "scale", poof, (1.12, 1.12, 1.06), "BEZIER")
    A.key(root, "scale", poof+5, (.02, .02, .02), "CONSTANT")
    show(root, (1, b["rewind"]), (rise, poof+5))
    return landings


def lightning(col, g, b):
    """Static arcs crawling over the Golem and the bolts that erupt from the vent."""
    red = emit_mat("Static lightning crimson", (1., .05, .03), 2.6)
    white = emit_mat("Static lightning white core", srgb("FFE9E4"), 3.0)
    rng = random.Random(2020)
    groups = []
    for k, (parent, span) in enumerate(((g["torso"], 1.2), (g["arms"]["R"], .9), (g["arms"]["L"], .9),
                                        (g["hips"], 1.0), (g["head"], .7))):
        root = empty(f"Golem static arc {k}", col, parent=parent)
        for j in range(2):
            pts = [Vector((rng.uniform(-.4, .4), -.36, rng.uniform(-.2, .7)))]
            for _ in range(5):
                pts.append(pts[-1]+Vector((rng.uniform(-.25, .25)*span, rng.uniform(-.12, .05), rng.uniform(-.3, .3)*span)))
            ribbon(col, "Golem static arc", root, pts, .018, red)
            ribbon(col, "Golem static arc core", root, pts, .007, white)
        groups.append(root)
    windows = ((1, b["rewind"]), (b["golem_rise"], b["poof"]+2))
    for k, root in enumerate(groups):
        r = random.Random(77+k)
        A.hide(root, 1, False)
        for w0, w1 in windows:
            f = w0
            on = True
            while f < w1:
                A.hide(root, f, not on)
                f += r.randint(2, 5) if on else r.randint(1, 4)
                on = not on
            A.hide(root, w1, True)
    # Vent eruption: six tall jagged bolts.
    vroot = empty("Vent lightning eruption", col, (VENT[0], VENT[1], .05))
    for j in range(6):
        a = j*math.tau/6
        pts = [Vector((math.cos(a)*.3, math.sin(a)*.25, 0))]
        for s in range(7):
            pts.append(pts[-1]+Vector((rng.uniform(-.35, .35), rng.uniform(-.3, .3), rng.uniform(.45, .8))))
        ribbon(col, "Vent bolt", vroot, pts, .03, red)
        ribbon(col, "Vent bolt core", vroot, pts, .012, white)
    f = b["lightning"]
    A.hide(vroot, 1, True)
    while f < b["golem_formed"]:
        A.hide(vroot, f, False)
        A.hide(vroot, f+2, True)
        f += 4
    return groups, vroot


def build(scene, cast, props, built, line, b):
    col = coll("05 EP20 effects")
    end = b["black"]+4
    g = build_golem(col)
    landings = animate_golem(scene, g, b, end)
    arcs, vroot = lightning(col, g, b)

    # Crimson light shift while the Golem is up.
    glow = bpy.data.lights.new("Golem crimson glow", "POINT")
    glow.color, glow.shadow_soft_size = (1., .16, .1), 1.2
    lamp = bpy.data.objects.new(glow.name, glow)
    col.objects.link(lamp)
    lamp.parent = g["torso"]
    lamp.location = (0, -1.2, .5)
    for f, e in ((1, 300), (b["rewind"], 0), (b["golem_rise"]-1, 0), (b["golem_formed"], 360), (b["poof"], 360),
                 (b["poof"]+6, 0)):
        A.light_key(lamp, f, e, "LINEAR")
    for f in range(b["golem_formed"], b["poof"], 6):
        A.light_key(lamp, f, 300+90*((f//6) % 2), "LINEAR")
    vent_light = bpy.data.lights.new("Vent crimson uplight", "AREA")
    vent_light.color, vent_light.size = (1., .12, .08), 1.2
    vl = bpy.data.objects.new(vent_light.name, vent_light)
    col.objects.link(vl)
    vl.location = (VENT[0], VENT[1], .15)
    vl.rotation_euler = (math.pi, 0, 0)
    for f, e in ((1, 200), (b["rewind"], 0), (b["mash"], 0), (b["blast"], 450), (b["golem_formed"], 180),
                 (b["poof"], 150), (b["poof"]+10, 0)):
        A.light_key(vl, f, e, "LINEAR")
    sun = built["patio"]["sun"]
    for f, e in ((1, 1.1), (b["rewind"], 2.3), (b["golem_rise"], 2.3), (b["golem_formed"], 1.1), (b["poof"], 1.1),
                 (b["poof"]+12, 2.3)):
        sun.data.energy = e
        sun.data.keyframe_insert("energy", frame=f)
    vent_glow = built["quad"]["vent_glow"]
    em = vent_glow.active_material.node_tree.nodes["Emission"].inputs["Strength"]
    for f, v in ((1, 3.), (b["rewind"], 0.), (b["mash"], 0.), (b["blast"], 8.), (b["golem_rise"], 12.),
                 (b["golem_formed"], 3.5), (b["poof"], 3.5), (b["poof"]+10, 0.)):
        em.default_value = v
        em.keyframe_insert("default_value", frame=f)

    # The button: a tiny crackle burst on the mash, then the crimson shockwave down into the vent.
    sparks = (emit_mat("Spark white hot", srgb("FFF1D6"), 4.), emit_mat("Spark crimson", srgb("FF3A2A"), 4.))
    scene.frame_set(b["mash"])
    mash_point = props["emitter"].root.matrix_world.translation.copy()
    burst(col, "Button mash crackle", b["mash"], tuple(mash_point), sparks, 2001, radius=.35, count=14, length=10)
    ring_m = emit_mat("Crimson shockwave", srgb("FF2A1E"), 4.5)
    ring = torus("Crimson shockwave ring", col, .5, .045, (VENT[0], VENT[1]+.4, .25), ring_m, None, seg=40, rseg=6)
    for f, s in ((b["blast"], .2), (b["blast"]+10, 3.2)):
        A.key(ring, "scale", f, (s, s, s*.6), "LINEAR")
    show(ring, (b["blast"], b["blast"]+11))
    flash = sphere("Blast flash", col, .9, (VENT[0], VENT[1], .5), emit_mat("Blast flash", srgb("FF6A50"), 6.), segs=16)
    for f, s in ((b["blast"], .1), (b["blast"]+4, 1.4), (b["blast"]+9, .2)):
        A.key(flash, "scale", f, (s, s, s*.7), "LINEAR")
    show(flash, (b["blast"], b["blast"]+9))
    debris = (emit_mat("Vent spark crimson", srgb("FF3020"), 3.), mat("Vent grit", srgb("3A3330")))
    burst(col, "Vent blast grit", b["boom"], (VENT[0], VENT[1], .1), debris, 2002, radius=1.6, count=30, length=20)

    # Footfall dust on the bigger stomps.
    dust = (mat("Quad dust", srgb("C8B49A")), mat("Quad dust light", srgb("E6DACA")))
    for k, f in enumerate(landings[::3]):
        scene.frame_set(f)
        foot = g["legs"]["L" if (landings.index(f) % 2) else "R"].matrix_world.translation
        burst(col, "Golem footfall dust", f, (foot.x, foot.y, .05), dust, 2100+k, radius=.7, count=12, length=14)

    # POOF: harmless red confetti, then it litters the quad and patio until the cut to the lounge.
    conf = (mat("Confetti red", srgb("E3182D"), rough=.6), mat("Confetti crimson", srgb("A10F1E"), rough=.6),
            mat("Confetti pink", srgb("FF6F8A"), rough=.6), mat("Confetti white", srgb("FFF3F0"), rough=.6))
    centre = (VENT[0], FINAL_Y, 2.1)
    burst(col, "Golem confetti implosion", b["poof"], centre, conf, 2201, radius=3.2, count=160, length=40)
    burst(col, "Golem confetti implosion high", b["poof"]+2, (centre[0], centre[1], 3.2), conf, 2202, radius=2.6,
          count=110, length=46)
    rng = random.Random(2203)
    items = []
    for _ in range(420):
        r = 3.6*math.sqrt(rng.random())
        a = rng.uniform(0, math.tau)
        items.append(((VENT[0]+r*math.cos(a)*1.25, FINAL_Y+r*math.sin(a)*.95+.4, .012), (.045, .045, .004)))
    litter = flake_mesh(col, "Red confetti on the quad", items, conf)
    show(litter, (b["poof"]+20, b["lounge"]))

    # The burnt emitter smokes on the walkway from the blast until the cut.
    grey = mat("Burnt emitter smoke", srgb("54545A"), rough=1., alpha=.65)
    smoke = empty("Smoking smoke detector plume", col, EMITTER_REST)
    for k in range(6):
        puff = sphere("Smoke puff", col, 1, (0, 0, 0), grey, smoke, segs=10)
        f0 = b["blast"]+18+k*11
        for f, z, s in ((f0, .04, .03), (f0+66, 1.3, .24)):
            A.key(puff, "location", f, (.06*math.sin(k*2.1), .05*math.cos(k*1.7), z), "LINEAR")
            A.key(puff, "scale", f, (s, s, s), "LINEAR")
        for fc in A.fcurves(puff):
            fc.modifiers.new("CYCLES")
    show(smoke, (b["blast"]+18, b["lounge"]))
    for obj in smoke.children:
        show(obj, (b["blast"]+18, b["lounge"]))

    # Live crackle on the emitter while Mir holds it, and sweat.
    crackle = props["crackle"]
    A.hide(crackle, 1, True)
    r = random.Random(31)
    f = b["trio_out"]
    while f < b["blast"]:
        A.hide(crackle, f, False)
        A.hide(crackle, f+2, True)
        f += r.randint(5, 14) if f < b["mash"] else 3
    wayne_sweat = sweat(cast["Wayne"])
    show(wayne_sweat, (line(2), line(6)), (b["bolt"], line(18)))
    mir_sweat = sweat(cast["Mir"])
    show(mir_sweat, (b["trio_out"], b["mir_wipe"]+4), (line(13), b["hide"]))
    return dict(golem=g["root"].name, landings=landings, arcs=[a.name for a in arcs], vent_bolts=vroot.name,
                litter=litter.name), g
