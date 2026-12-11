"""Animate The Roommate Agreement on the measured EP04 voice timeline."""
import json
import math
import random
import sys
import traceback
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from kc import anim as A, cast_ep04, props_ep02, props_ep03, rig, sets, sets_ep04 as D
from kc.anim import key, hide, place, pose, pose_to, turn, walk
from kc.util import box, coll, cyl, emit_mat, empty, mat

T = A.t2f
AUD = HERE.parents[1] / "Audio" / "EP04"
TIMELINE = json.loads((AUD / "timeline.json").read_text(encoding="utf-8"))
LINES = {line["id"]: line for line in TIMELINE["lines"]}
BEATS = {name: T(t) for name, t in TIMELINE["beats"].items()}
END = round(TIMELINE["duration"] * 30)


def line(n, progress=0.0):
    x = LINES[f"L{n:02d}"]
    return T(x["start"] + (x["end"] - x["start"]) * progress)


def move_prop(ob, f, loc, rotation=(0, 0, 0), interp='BEZIER'):
    key(ob, "location", f, loc, interp)
    key(ob, "rotation_euler", f, A.rad(rotation), interp)


def gesture(actor, n, target="gesture_R", phase=0.28, recovery=0.92, keep=(), **parts):
    enter = line(n, phase)
    back = max(enter + 9, line(n, recovery))
    pose_to(actor, enter, target, dur=6, keep=keep, **parts)
    pose_to(actor, back, "neutral", dur=8, keep=keep)


def ribbon_arc(col, name, parent, radius, start, end, material, width=0.014, rise=0):
    curve = bpy.data.curves.new(name, 'CURVE')
    curve.dimensions = '3D'
    curve.resolution_u = 1
    curve.bevel_depth = width
    curve.bevel_resolution = 1
    points = curve.splines.new('POLY').points
    points.add(31)
    for i, p in enumerate(points):
        t = i / 31
        a = start + (end - start) * t
        p.co = (radius * math.cos(a), radius * math.sin(a), rise * t, 1)
    ob = bpy.data.objects.new(name, curve)
    col.objects.link(ob)
    ob.parent = parent
    ob.data.materials.append(material)
    return ob


def magic_event(col, name, f, center, separating=False):
    root = empty(name, col, center)
    lavender = emit_mat("MagicLilac", (0.65, 0.25, 1.0), 3.2)
    blue = emit_mat("MagicBlue", (0.27, 0.18, 1.0), 3.65)
    pale = emit_mat("MagicPearl", (0.85, 0.67, 1.0), 2.8)
    for i in range(11):
        a = 2 * math.pi * i / 11 + 0.27
        ribbon_arc(col, f"{name}_Arc{i}", root, 0.46 + (i % 3) * 0.15,
                   a, a + 0.92 + 0.20 * (i % 2), (lavender, blue, pale)[i % 3],
                   width=0.014 + (i % 3) * 0.004, rise=0.09 * (1 + i % 3))
    for i in range(24):
        a = i * 2.399
        r = 0.62 + 0.09 * (i % 5)
        sz = 0.021 + (i % 3) * 0.01
        box(f"{name}_Sparks{i}", col, (sz, sz * 0.85, sz * (2 + i % 4)),
            (r * math.cos(a), r * math.sin(a), 0.03 + (i % 11) * 0.117),
            (lavender, blue, pale)[i % 3], root, bevel=0, rot=(0.5, i * 0.3, a))
    hide(root, 1, True)
    hide(root, f - 14, False)
    hide(root, f + 22, True)
    speed = -1 if separating else 1
    for fr, loc, scale, angle in (
        (f-15, center, (0.24, 0.24, 0.16), 0),
        (f-5, (center[0], center[1], center[2] + 0.35), (0.80, 0.80, 0.75), 30 * speed),
        (f, (center[0], center[1], center[2] + 0.52), (1.92, 1.84, 0.96), 54 * speed),
        (f+10, (center[0], center[1], center[2] + 1.12), (2.24, 2.17, 0.62), 116 * speed),
        (f+21, (center[0], center[1], center[2] + 1.75), (2.47, 2.36, 0.13), 160 * speed),
    ):
        move_prop(root, fr, loc, (0, 0, angle))
        key(root, "scale", fr, scale)
    gl = sets.point(col, name + "_Glow", (center[0], center[1] - 0.80, 1.36), 0, (0.43, 0.12, 1), 0.58)
    gl.data.use_shadow = False
    for fr, energy in ((1, 0), (f-17, 0), (f-4, 54), (f, 435), (f+8, 105), (f+24, 0)):
        A.light_key(gl, fr, energy)


def posed_hand(scene, fr, actor, side, offset=(0, -0.025, -0.058)):
    scene.frame_set(fr)
    return actor.hand(side).matrix_world @ Vector(offset)


def main():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    sc = bpy.context.scene
    sets.world_and_render(sc)
    sc.frame_start, sc.frame_end = 1, END
    sc.render.fps = 30
    sc.render.resolution_percentage = 67
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 94
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.10
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.22
    sc.eevee.taa_render_samples = 5
    sc.eevee.use_raytracing = False
    sc.eevee.use_fast_gi = False
    sc["fast_samples"] = 5
    sc.render.threads_mode = 'FIXED'
    sc.render.threads = 4
    comp = bpy.data.node_groups.new("EP04_Glow", "CompositorNodeTree")
    sc.compositing_node_group = comp
    comp.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = comp.nodes.new("CompositorNodeRLayers")
    fog = comp.nodes.new("CompositorNodeGlare")
    fog.inputs["Type"].default_value = "Bloom"
    for socket, value in (("Threshold", 1.75), ("Strength", 0.24)):
        if fog.inputs.get(socket):
            fog.inputs[socket].default_value = value
    out = comp.nodes.new("NodeGroupOutput")
    comp.links.new(rl.outputs["Image"], fog.inputs["Image"])
    comp.links.new(fog.outputs["Image"], out.inputs["Image"])

    room, hall, hinge, strip, fridge_light, desk = D.build()
    cast_ep04.register()
    names = ("KC", "Mir", "Michael", "Wayne", "MrM", "Brad", "Chad")
    actors = {name: cast_ep04.make(name) if name in ("Brad", "Chad") else rig.build(name) for name in names}
    kc, mir, michael, wayne, mr_m, brad, chad = (actors[n] for n in names)
    monster, shared_torso, heads = cast_ep04.fused()
    fx = coll("Contract_And_Props")
    room_book = props_ep03.code_book(fx, "MichaelCodeBook", michael.hand("R"), (0.065, -0.105, -0.068))
    room_book.rotation_euler.x = 1.0
    mug = props_ep02.coffee_mug(fx, "MrMEmptyMug", mr_m.hand("R"), (-0.012, -0.056, -0.049))
    parchment = D.contract(fx, "BoilerRoomAgreement", (0, 0, 1))
    left_page = D.contract(fx, "AgreementTornLeft", (0, 0, 1), segment="left")
    right_page = D.contract(fx, "AgreementTornRight", (0, 0, 1), segment="right")
    pen = empty("SigningPen", fx)
    barrel = mat("SigningPenNavy", (0.022, 0.035, 0.107), rough=0.38)
    cap = mat("SigningPenGold", (0.78, 0.44, 0.12), metal=0.55)
    cyl("PenBarrel", fx, 0.014, 0.174, (0, 0, 0), barrel, pen, verts=10, axis='Y')
    cyl("PenCap", fx, 0.016, 0.046, (0, 0.067, 0), cap, pen, verts=10, axis='Y')
    cyl("PenNib", fx, 0.010, 0.026, (0, -0.097, 0), cap, pen, verts=10, axis='Y')

    close = BEATS["hall_rewind"]
    room_in = line(3)
    fuse, apart = BEATS["fusion"], BEATS["separate"]
    paper_down, grab, tear = (BEATS[k] for k in ("paper_down", "contract_grab", "tear"))
    unplug = BEATS["unplug"]
    hall_visit = line(16) - 3
    room_again = line(20) - 3
    hide(pen, 1, True)
    hide(pen, room_in, False)

    # Blocking uses the same physical double and corridor. The actors can stand
    # in the doorway without crossing through its swung-open slab.
    for who, (x, y, yaw) in {
        "Brad": (-1.28, 0.14, 22), "Chad": (1.28, 0.12, -21),
        "Mir": (2.15, -1.19, -14), "Michael": (-2.19, -1.39, 19),
        "KC": (0.32, -4.34, -31), "Wayne": (-3.73, -4.19, 74),
        "MrM": (3.80, -4.29, -87),
    }.items():
        place(actors[who], 1, x, y, yaw)
        pose(actors[who], 1)
    key(monster, "location", 1, D.FUSION, "CONSTANT")
    for person in (brad, chad):
        hide(person["Root"], 1, True)
        hide(person["Root"], room_in, False)
        hide(person["Root"], fuse, True)
        hide(person["Root"], apart, False)
    hide(monster, 1, False)
    hide(monster, close, True)
    hide(monster, fuse, False)
    hide(monster, apart, True)

    A.door(hinge, BEATS["door_open"], angle=-112, dur=20)
    turn(kc, line(2) + 11, line(2, 0.50), -31, -25)
    turn(kc, room_in-19, room_in-3, -25, -179)
    walk(kc, room_in-1, line(3, 0.78), (0.32, -4.34), (0.44, -2.23), cycle=18, swing=20)
    # The next cut shows him already to the left of the signing table.
    place(kc, line(4, 0.48), -1.29, -2.04, 25)
    gesture(chad, 3, "point_R", ArmR=(-79, 0, -17), Head=(-3, 0, -13))
    gesture(brad, 4, "gesture_L", Torso=(3, 0, 0), Head=(1, 0, 14))
    gesture(kc, 5, "gesture_L", ArmL=(-69, -21, 13))

    pose_to(mir, line(6) - 3, "gesture_R", dur=9, ArmR=(-68, -9, -7))
    pose_to(mir, line(6, 0.43), "gesture_R", dur=8, ArmR=(-81, -10, -3), ArmL=(-43, -15, -4))
    pose_to(mir, paper_down - 4, "gesture_R", dur=14, ArmR=(-67, -28, -23))
    pose_to(mir, paper_down + 9, dur=7)
    for f in (line(8) - 10, line(8, 0.5)):
        pose_to(michael, f, dur=7, ArmR=(-54, -7, -9), Head=(15 if f < line(8) else -4, 0, 4))
    gesture(mir, 9, "gesture_L", Head=(1, 0, -18))
    gesture(mir, 15, "shrug", Head=(-3, 0, -11))
    gesture(mir, 20, "gesture_L", ArmL=(-73, -37, 0))

    # Each signer picks up the same pen. The table insert keeps both hands
    # and the paper in frame through each pickup and set-down.
    signers = ((brad, "L", -1, 10, "brad_sign", 22), (chad, "R", 1, 11, "chad_sign", -21))
    rest = Vector((0.012, -0.995, D.TABLE[2] + 0.027))
    move_prop(pen, 1, rest, (0, 0, 74), "CONSTANT")
    for actor, hand, side, n, beat, yaw in signers:
        f = BEATS[beat]
        near = (side * 0.46, -0.338)
        A.glide(actor, f-25, f-9, near, yaw1=0)
        pose_to(actor, f-9, dur=8, **{"Arm"+hand: (-58, side * 2, 0), "Head": (17, 0, side * -8)})
        pose_to(actor, f+5, dur=10, **{"Arm"+hand: (-66, side * 4, 9 * side), "Head": (15, 0, side * -8)})
        pose_to(actor, f+12, dur=7, **{"Arm"+hand: (-60, 0, 0), "Head": (5, 0, 0)})
        pose_to(actor, f+20, dur=7)
        A.glide(actor, f+13, f+25, (side * 1.24, 0.12), yaw1=yaw)
        move_prop(pen, f-11, rest, (0, 0, 74))
        for fr in range(f-8, f+12):
            p = posed_hand(sc, fr, actor, hand, (0, -0.06, -0.052))
            p.z = max(p.z, D.TABLE[2] + 0.04)
            move_prop(pen, fr, p, (-36 + 15 * math.sin((fr-f) * 0.63), 0, 7 * side), "LINEAR")
        move_prop(pen, f+14, rest, (0, 0, 74), "CONSTANT")

    for actor, side in ((brad, -1), (chad, 1)):
        A.glide(actor, fuse-13, fuse-1, (side * 0.72, 0.055), yaw1=side * -12)
        pose_to(actor, fuse-1, "lean_back", dur=8, ArmR=(-22, 3, 0), ArmL=(-22, -3, 0))
        place(actor, apart, side * 0.84, 0.045, side * -14)
        pose(actor, apart, "lean_back", ArmR=(-20, 3, 0), ArmL=(-20, -3, 0))
        A.glide(actor, apart+1, apart+15, (side * 1.28, 0.12), yaw1=side * -22)
        pose_to(actor, apart+13, dur=10)
    gesture(chad, 23, "point_R", ArmR=(-73, 5, -10))
    gesture(brad, 24, "gesture_L", Head=(0, 0, 14))
    pose_to(brad, line(25, 0.53), "lean_back", dur=9, Head=(-5, 0, -23))
    pose_to(chad, line(25, 0.53), "lean_back", dur=9, Head=(-5, 0, 25))

    # All four limbs have their own swing. The top arms stay well above the
    # lower arms during their pass forward, preserving the four silhouettes.
    for start, end in ((1, close), (fuse, apart)):
        for f in range(start, end, 6):
            t = (f - start) / 30
            key(shared_torso, "rotation_euler", f, A.rad((2*math.sin(4*t), 3*math.sin(4.8*t), 6*math.sin(3*t))))
            for name, sign in (("Brad", -1), ("Chad", 1)):
                p = heads[name]
                phase = 0.0 if sign < 0 else 1.8
                talking = (line(13) <= f <= line(13, 1)) if sign < 0 else (line(14) <= f <= line(14, 1))
                x = 14 if talking else 0
                key(p["head"], "rotation_euler", f, A.rad((x+5*math.sin(8*t+phase), sign*6, sign*(-12+11*math.sin(5*t+phase)))))
                key(p["upper"], "rotation_euler", f, A.rad((-107-23*math.sin(9*t+phase), -sign*34, sign*8)))
                key(p["lower"], "rotation_euler", f, A.rad((-36-23*math.sin(10*t+phase), -sign*32, sign*9)))

    walk(wayne, hall_visit-2, line(16, 0.72), (-3.73, -4.19), (-1.21, -4.19), cycle=18, swing=22)
    turn(wayne, line(16, 0.72)+2, line(17)-3, 90, 62)
    gesture(wayne, 17, "gesture_L", ArmL=(-58, -20, 6), Head=(0, 0, 7))
    walk(wayne, line(18)-2, line(18)+13, (-1.21, -4.19), (-2.43, -4.32), cycle=14, swing=20)
    walk(mr_m, line(17, 1)-17, line(18)-2, (3.8, -4.29), (0.88, -4.19), cycle=16, swing=14)
    turn(mr_m, line(18)-2, line(18)+6, -92, -45)
    pose_to(mr_m, line(19, 0.49), "gesture_R", dur=12, ArmR=(-82, -9, -4), Head=(-3, 0, 4))
    pose_to(mr_m, line(19, 0.9), dur=10)
    walk(mr_m, room_again+1, room_again+22, (0.88, -4.19), (2.45, -4.20), cycle=16, swing=17)

    hide(parchment, 1, True)
    hide(parchment, line(6)-3, False)
    for f in range(line(6)-3, line(7, 0.34), 2):
        p = posed_hand(sc, f, mir, "R", (0.065, -0.14, -0.025))
        move_prop(parchment, f, p, (79, 4, -11), "LINEAR")
    tx, ty, tz = D.TABLE
    slammed = (0.14, -2.76, 0)
    move_prop(desk, 1, slammed, (0, 0, 13), "CONSTANT")
    move_prop(desk, close, (tx, ty, 0), interp="CONSTANT")
    move_prop(desk, fuse-3, (tx, ty, 0))
    move_prop(desk, fuse+12, slammed, (0, 0, 13), "CONSTANT")
    move_prop(pen, fuse-3, rest, (0, 0, 74))
    move_prop(pen, fuse+12, (slammed[0] + 0.12, slammed[1] + 0.15, rest.z), (0, 0, 63), "CONSTANT")
    paper_rest = (tx, ty, tz + 0.018)
    move_prop(parchment, paper_down, paper_rest, (0, 0, 3))
    move_prop(parchment, fuse-18, paper_rest, (0, 0, 3))
    move_prop(parchment, fuse+11, (1.41, -1.03, 1.04), (67, -8, 12))
    for f in range(fuse+12, grab-17, 17):
        t = f / 30
        move_prop(parchment, f, (1.41, -1.03, 1.04 + 0.064 * math.sin(t * 3.8)),
                  (76, 8 * math.sin(t * 3.8), 9 * math.sin(t * 2.4)))

    # KC reaches for the page, pulls the jagged halves apart, then keeps
    # them in his hands until he drops them onto the table.
    A.glide(kc, line(21)-4, line(21, 0.63), (-1.29, -1.78), yaw1=21)
    pose_to(kc, grab, dur=14, ArmR=(-72, -27, 12), ArmL=(-74, 32, -8), Head=(10, 0, 3))
    pose_to(kc, tear+7, dur=10, ArmR=(-80, 29, 5), ArmL=(-79, -34, -10), Head=(-5, 0, 2))
    pose_to(kc, apart+13, dur=12, ArmR=(-61, 5, 0), ArmL=(-62, -5, 0))
    hands = ("R", "L")
    for f in range(grab, tear, 2):
        hold = [posed_hand(sc, f, kc, side, (0, -0.10, -0.053)) for side in hands]
        move_prop(parchment, f, sum(hold, Vector()) / 2, (78, 0, 20), "LINEAR")
    hide(parchment, tear, True)
    release = apart + 16
    for page, side, direction in ((left_page, "R", -1), (right_page, "L", 1)):
        hide(page, 1, True)
        hide(page, tear, False)
        for f in range(tear, release+1, 2):
            hand = posed_hand(sc, f, kc, side, (0, -0.10, -0.051))
            move_prop(page, f, hand, (79, direction * 13, 22 + (f-tear)*direction*0.5), "LINEAR")
        move_prop(page, release + 7, (-1.48 + direction * 0.24, -2.20, 0.016), (0, 0, 35 * direction), "CONSTANT")
    turn(kc, line(24)+2, unplug-14, 21, -19)
    pose_to(kc, unplug-3, dur=10, ArmR=(-64, -5, 8), Head=(14, 0, 2))
    pose_to(kc, unplug+9, dur=11, ArmR=(-96, 12, 0), Head=(4, 0, -8))
    pose_to(kc, line(25, 0.73), "shrug", dur=12, ArmR=(-28, 7, 0), ArmL=(-42, -29, 0))

    # Power strip and cord shown close enough that the light cut reads.
    plug_box = empty("FridgePlug", fx)
    cord_col = mat("BlackCord", (0.028, 0.039, 0.052), rough=0.83)
    box("CordPlugBody", fx, (0.098, 0.10, 0.063), (0, 0, 0), cord_col, plug_box, bevel=0.011)
    for sx in (-1, 1):
        box(f"Prong{sx}", fx, (0.014, 0.038, 0.011), (sx*0.022, 0.052, 0), cap, plug_box, bevel=0)
    jack = posed_hand(sc, unplug-4, kc, "R", (0, -0.055, -0.052))
    plug_start = jack + Vector((0, 0.065, 0))
    box("FridgePowerStrip", fx, (0.27, 0.09, 0.13), plug_start + Vector((0, 0.087, -0.006)),
        mat("FridgePowerStripOrange", (0.49, 0.16, 0.035), rough=0.65), bevel=0.013)
    move_prop(plug_box, 1, plug_start, (0, 0, -5), "CONSTANT")
    for f in range(unplug-3, line(25, 0.60), 2):
        grip = posed_hand(sc, f, kc, "R", (0.012, -0.063, -0.056))
        move_prop(plug_box, f, grip, (-6, 0, -12), "LINEAR")
    move_prop(plug_box, line(25, 0.60)+9, plug_start + Vector((0.09, -0.35, -plug_start.z + 0.028)),
              (0, 0, -8), "CONSTANT")
    data = bpy.data.curves.new("PowerCablePath", "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = 0.012
    data.bevel_resolution = 1
    pts = data.splines.new("POLY").points
    anchor = (0.42, 2.06, 0.11)
    path = [anchor, (0.75, 2.07, 0.02), (0.64, 2.30, 0.018), (-1.74, 2.30, 0.018),
            (-1.77, -1.35, 0.018), (plug_start.x, plug_start.y+0.14, 0.021), tuple(plug_start)]
    pts.add(len(path)-1)
    for p, xyz in zip(pts, path):
        p.co = (*xyz, 1)
    cord = bpy.data.objects.new("FridgePowerCable", data)
    fx.objects.link(cord)
    data.materials.append(cord_col)
    for f in (1, unplug-4, *range(unplug-3, line(25, 0.60), 2), line(25, 0.60)+9):
        sc.frame_set(f)
        pts[-1].co = (*plug_box.location, 1)
        data.keyframe_insert(f"splines[0].points[{len(path)-1}].co", frame=f)

    bright = strip.data.materials[0].node_tree.nodes["Emission"]
    for f, strength in ((1, 4.2), (unplug-1, 4.2), (unplug, 0.035)):
        bright.inputs["Strength"].default_value = strength
        bright.inputs["Strength"].keyframe_insert("default_value", frame=f)
    A.light_key(fridge_light, 1, 7.0, 'CONSTANT')
    A.light_key(fridge_light, unplug, 0.0, 'CONSTANT')
    magic_event(fx, "Fusion", fuse, (0, 0.09, 0.12))
    magic_event(fx, "Separation", apart, (0, 0.13, 0.09), separating=True)

    # Eye, mouth and lip flap tracks reuse the series rig's facial rendering.
    talkers = dict(actors)
    for name, data in heads.items():
        talkers["Fused" + name] = data
    faces = A.Faces(talkers, END)
    for n, info in LINES.items():
        file = info["file"]
        who = Path(file).stem.split("_")[1]
        if "_VO" not in file:
            who = "Fused" + who if n in ("L13", "L14") else who
            faces.lipsync(who, str(AUD / file), info["start"])
    for who in ("Brad", "Chad"):
        faces.expr(who, room_in, line(5), eyes=4, mouth=4)
        faces.expr(who, fuse-20, fuse, eyes=5, mouth=5)
        faces.expr(who, apart, line(23)-1, eyes=5, mouth=5)
        faces.expr(who, line(23), END, eyes=4, mouth=4)
        faces.expr("Fused" + who, 1, close, eyes=5, mouth=5)
        faces.expr("Fused" + who, fuse, line(13)-1, eyes=5, mouth=5)
        faces.expr("Fused" + who, line(13), apart, eyes=4, mouth=4)
    faces.expr("Mir", line(6), line(9, 1), eyes=2, mouth=8)
    faces.expr("Mir", line(15), line(15, 1)+6, eyes=2, mouth=8)
    faces.expr("KC", fuse, line(20), eyes=5, mouth=5)
    faces.expr("KC", line(25), END, eyes=6, mouth=8)
    faces.expr("Michael", line(8)-12, fuse+40, eyes=3, mouth=4)
    faces.expr("MrM", hall_visit, room_again, eyes=6, mouth=7)
    faces.finalize()

    data = bpy.data.cameras.new("EP04_Camera")
    data.sensor_fit = 'VERTICAL'
    data.sensor_height = 32
    data.clip_start = 0.045
    data.clip_end = 70
    camera = bpy.data.objects.new("EP04_Camera", data)
    sc.collection.objects.link(camera)
    sc.camera = camera
    cam = A.Camera(camera)

    # Camera moves stay within the set walls. Keep the actors above the
    # caption band in dialogues and keep the silhouettes clear in wides.
    shots = [
        (1, (-0.015,-2.36,1.51), (0,0.03,1.05), 22, (0.08,-2.19,1.54), None),
        (close, (-1.63,-5.12,1.88), (0.30,-3.96,1.05), 24, (-1.27,-5.02,1.80), "KC"),
        (line(2,0.54), (-1.46,-5.29,2.21), (0.32,-3.82,1.06), 23, (-1.40,-5.23,2.12), None),
        (room_in, (1.29,-1.33,1.91), (1.21,0.17,1.13), 25, (1.23,-1.26,1.87), "Chad"),
        (line(3,0.72), (0.65,0.55,1.63), (0,1.77,0.63), 28, (0.53,0.53,1.58), None),
        (line(4), (-1.76,-2.50,1.91), (-1.28,0.14,1.06), 39, (-1.68,-2.41,1.87), "Brad"),
        (line(5), (-1.72,-3.00,1.86), (-1.26,-2.04,1.15), 22, (-1.68,-2.93,1.83), "KC"),
        (line(6)-2, (2.98,-2.99,1.94), (1.99,-1.27,1.11), 29, (2.85,-2.82,1.86), "Mir"),
        (line(7)+7, (0.66,-2.36,2.31), (0.00,-1.18,0.92), 30, (0.52,-2.28,2.23), None),
        (line(8)-2, (-2.87,-2.88,1.95), (-2.12,-1.38,1.07), 31, (-2.71,-2.77,1.93), "Michael"),
        (line(9)-2, (2.69,-2.98,1.80), (2.04,-1.32,1.08), 32, (2.62,-2.92,1.77), "Mir"),
        (line(10)-2, (-0.6,-2.24,2.10), (-0.41,-0.77,1.00), 29, (-0.55,-2.04,2.22), None),
        (line(11)-2, (0.75,-2.21,2.11), (0.42,-0.76,1.00), 29, (0.67,-2.02,2.20), None),
        (fuse-15, (0.02,-2.46,2.15), (0,-0.02,0.97), 21, (0.03,-2.24,1.91), None),
        (line(12,0.49), (-0.49,-2.30,1.66), (-0.02,0.00,1.04), 21, (-0.44,-2.15,1.63), None),
        (line(13)-2, (-0.51,-2.12,1.68), (-0.10,-0.03,1.12), 21, (-0.46,-1.98,1.65), None),
        (line(14)-1, (0.48,-2.14,1.68), (0.10,-0.03,1.13), 21, (0.41,-2.04,1.65), None),
        (line(15)-2, (2.50,-3.04,1.88), (2.12,-1.33,1.12), 32, (2.45,-2.92,1.86), "Mir"),
        (hall_visit, (1.22,-5.23,1.96), (-1.73,-4.16,1.08), 26, (1.13,-5.13,1.93), None),
        (line(17)-1, (0.34,-5.13,1.85), (-1.18,-4.18,1.10), 30, (0.27,-5.06,1.81), "Wayne"),
        (line(18)-3, (-0.89,-5.14,1.90), (0.87,-4.18,1.09), 31, (-0.79,-5.02,1.86), "MrM"),
        (line(19)+2, (-0.65,-5.05,1.79), (0.88,-4.19,1.12), 27, (-0.72,-5.08,1.82), "MrM"),
        (room_again, (2.85,-3.06,1.88), (2.14,-1.34,1.06), 29, (2.80,-2.96,1.85), "Mir"),
        (line(21)-1, (-0.62,-2.66,1.78), (-1.29,-1.89,1.17), 21, (-0.59,-2.59,1.75), "KC"),
        (grab-3, (-0.33,-2.91,2.06), (-1.32,-1.90,1.18), 24, (-0.39,-2.88,1.99), None),
        (apart-14, (0.02,-2.41,2.12), (0,0.09,0.99), 21, (0.05,-2.28,2.06), None),
        (line(23)-2, (1.53,-1.32,1.91), (1.27,0.14,1.13), 25, (1.47,-1.24,1.89), "Chad"),
        (line(24)-2, (-1.65,-2.40,1.88), (-1.28,0.14,1.03), 37, (-1.59,-2.27,1.84), "Brad"),
        (line(25)-2, (-0.51,-2.76,2.19), (-1.54,-2.12,0.96), 21, (-0.59,-2.67,2.10), None),
        (unplug+10, (0.73,0.61,1.60), (0,1.78,0.60), 26, (0.70,0.49,1.56), None),
        (line(25,0.50), (-0.07,-2.71,2.18), (0,0.12,1.10), 18, (-0.07,-2.62,2.13), None),
    ]
    for i, (f, pos, target, lens, end_pos, subject) in enumerate(shots):
        finish = shots[i+1][0] if i+1 < len(shots) else END+1
        if finish <= f:
            raise RuntimeError(f"Overlapping shots at {f}, {finish}")
        cam.shot(f, finish, pos, target, lens, pos1=end_pos, subject=subject)
    sc["cover_frames"] = json.dumps([fuse + 46, line(12, 0.62)])
    sc["review_frames"] = json.dumps([(x[0]+(shots[i+1][0] if i+1 < len(shots) else END))//2
                                      for i, x in enumerate(shots)])

    sc.frame_set(1)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "ep04.blend"))


log = HERE / "renders" / "ep04_build.log"
try:
    main()
    log.write_text(f"OK, {END} frames\n", encoding="utf-8")
except Exception:
    log.write_text(traceback.format_exc(), encoding="utf-8")
    raise
