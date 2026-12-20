"""The new classmate, story props and animated effect geometry."""

import math
import random

import bpy

from . import anim as A, rig
from .rig import srgb
from .sets_ep04 import color, solid
from .sets_ep06 import label
from .util import box, cyl, emit_mat, empty, mat, sphere


def maya(laundry=False):
    rig.SKIN["Maya"] = srgb("7A4938" if laundry else "BD845F")
    rig.CAST["Maya"] = dict(
        face="mir", hair="lowcut", hair_col=srgb("1C1413" if laundry else "281911"),
        shirt=srgb("6B1D2F" if laundry else "A987CB"), sleeves="long", crop=not laundry,
        pants=srgb("73757B" if laundry else "353545"), pants_kind="knit" if laundry else "canvas",
        pants_len="long", cargo=not laundry, shoes=srgb("F9F4EA"), sole=srgb("E0DCD8"),
    )
    actor = rig.build("Maya", seed=22)
    col = actor["Root"].users_collection[0]
    head, torso = actor["Head"], actor["Torso"]
    hair = color("Maya warm black ponytail", "1C1413" if laundry else "281911")
    lilac = color("Maya hoodie trim", "4D172B" if laundry else "9879BF")
    piping = color("Maya drawstring", "D3AFBA" if laundry else "F3D4F1")
    bag = color("Maya backpack purple", "5F5375", rough=.73)
    clasp = color("Maya backpack zipper", "BDB3BC", metal=.33)
    sphere("Maya high curly ponytail", col, .137, (0, .158, .451), hair, head,
           scale=(1.0, 1.05, 1.35), segs=14)["actor"] = "Maya"
    rnd = random.Random(92)
    for i in range(14):
        a = i * math.tau / 7
        z = .429 + .105 * (i // 7)
        tuft = sphere(f"Maya ponytail curl {i}", col, rnd.uniform(.057, .083),
                      (.103 * math.cos(a), .157 + .099 * math.sin(a), z), hair, head, segs=10)
        tuft["actor"] = "Maya"
    cyl("Maya lavender hair tie", col, .079, .049, (0, .104, .438), lilac, head, axis="Y", bevel=.010)
    if laundry:
        sphere("Maya folded maroon hood",col,.155,(0,.153,.470),lilac,torso,(1.50,.66,.84),16)
    else:
        box("Maya backpack", col, (.42, .159, .41), (0, .223, .304), bag, torso, bevel=.053)["actor"] = "Maya"
        box("Maya backpack pouch", col, (.35, .043, .20), (0, .307, .233), bag, torso, bevel=.031)
        box("Maya backpack zipper pull", col, (.017, .019, .059), (.122, .335, .26), clasp, torso, bevel=.005)
    for side in (-1, 1):
        if not laundry:
            box("Maya shoulder strap", col, (.045, .013, .35), (side * .217, -.153, .347), bag, torso,
                bevel=.005, rot=(0, side * .092, 0))
        box("Maya hoodie drawstring", col, (.012, .010, .122), (side * .048, -.157, .48),
            piping, torso, bevel=.003, rot=(0, side * .13, 0))
    return actor


def textbook(col, name, loc=(0, 0, 0), parent=None, binder=False):
    root = empty(name, col, loc, parent)
    cover = color("RA code book navy", "284760") if binder else color("Business Law burgundy", "5A2535")
    paper = color("Book ivory pages", "DAC5A1")
    gilding = color("Book gold foil", "EBC87B", metal=.35)
    scale = .73 if binder else 1
    box(name + " page block", col, (.434 * scale, .372 * scale, .106 * scale),
        (.005 * scale, 0, 0), paper, root, bevel=.006)
    for z in (-.066, .066):
        box(name + " cover", col, (.464 * scale, .403 * scale, .024 * scale),
            (0, 0, z * scale), cover, root, bevel=.008)
    box(name + " spine", col, (.027 * scale, .401 * scale, .131 * scale), (-.221 * scale, 0, 0),
        cover, root, bevel=.010)
    for z in (-.036, -.013, .013, .036):
        box(name + " bound paper edge", col, (.415 * scale, .003, .0015),
            (.012 * scale, -.187 * scale, z * scale), color("Book fine edges", "AF9772"), root, bevel=0)
    label(col, name + " cover title", "RA CODE" if binder else "BUSINESS LAW",
          (0, .010 * scale, .080 * scale), .048 * scale, gilding, root)
    for y in (-.149, .149):
        box(name + " foil rule", col, (.335 * scale, .006, .001), (0, y * scale, .079 * scale), gilding, root, bevel=0)
    return root


def exam(col, parent):
    root = empty("Completed exam packet", col, (0, -.167, -.125), parent)
    root.rotation_euler.x = math.pi / 2
    paper = color("Final exam ivory", "F7E9CB")
    ink = color("Final exam slate ink", "506877")
    box("Stapled exam papers", col, (.292, .410, .016), (0, 0, 0), paper, root, bevel=.006)
    label(col, "Exam header", "FINAL", (0, .126, .010), .062, ink, root)
    for y in (.036, -.018, -.072, -.126):
        box("Exam answer ruling", col, (.171, .0038, .001), (.025, y, .010), ink, root, bevel=0)
        box("Exam filled bubble", col, (.016, .016, .001), (-.093, y, .010), ink, root, bevel=.004)
    return root


def ribbon(col, name, parent, points, thickness, material):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth, curve.bevel_resolution = thickness, 0
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for point, xyz in zip(spline.points, points):
        point.co = (*xyz, 1)
    ob = bpy.data.objects.new(name, curve)
    col.objects.link(ob)
    ob.parent = parent
    curve.materials.append(material)
    ob["noclip"] = True
    return ob


def tornado(col):
    root = empty("Study note tornado", col, (.38, .63, .035))
    silk = mat("Warm dust in the funnel", srgb("D5BD90"), rough=.82, alpha=.53)
    air = mat("Cool white wind ribbons", srgb("D8EDF2"), rough=.50, alpha=.58)
    for j in range(10):
        base = j / 10 * math.tau
        points = []
        for k in range(36):
            u = k / 35
            level = (j / 10 + .27 * u) * 3.90
            angle = base + u * math.tau * .79
            radius = .24 + .53 * level
            points.append((radius * math.cos(angle), radius * math.sin(angle), level))
        ribbon(col, f"Spiral wind ribbon {j}", root, points, .023 + .012 * (j % 3), air if j % 2 else silk)
    rng = random.Random(902)
    objects = []
    for i in range(51):
        h = rng.uniform(.15, 4.0)
        a = rng.uniform(0, math.tau)
        r = .35 + h * .52 + rng.uniform(-.16, .35)
        paper = i % 4 == 0
        name = f"Flying {'exam note' if paper else 'oak leaf'} {i}"
        shade = "F2EBD3" if paper else rng.choice(("C97D27", "A44625", "F3BB44", "7C9939"))
        xyz = (r * math.cos(a), r * math.sin(a), h)
        chip = box(name, col, (.22, .163, .012) if paper else (.127, .051, .014),
                   xyz, color("Tornado debris " + shade, shade), root, bevel=.008,
                   rot=(rng.uniform(-1.4, 1.4), rng.uniform(-1.7, 1.7), a))
        chip["noclip"] = True
        objects.append(chip)
    return root, objects


def speed(col, mir):
    root = empty("Mir cyan speed streaks", col, (0, 0, 0), mir["Root"])
    cyan = emit_mat("Trail outer cyan", srgb("26C8F2"), 1.6)
    pale = emit_mat("Trail bright core", srgb("D0FAFF"), 1.45)
    for i, (x, z, length) in enumerate(((-.40, .50, 2.2), (.31, .73, 2.4), (-.20, 1.16, 2.6),
                                       (.25, 1.40, 1.72), (.02, .90, 3.05), (.29, .32, 1.45))):
        points = [(x * (1 + j * .049), .25 + length * j / 8, z - j * .026) for j in range(9)]
        ribbon(col, f"Cyan streak {i}", root, points, .028 if i % 2 else .048, cyan if i % 2 else pale)
    return root


def dean_tie(scene, dean, f0, f1, f2, f3):
    """Stagger the suit tie from its collar while it catches the crosswind."""
    base = bpy.data.objects["Dean_Tie"]
    jacket = bpy.data.materials["Dean_Tie"]
    col = base.users_collection[0]
    hinge = empty("Tie wind pivot", col, (0, -.163, .56), dean["Torso"])
    tie = box("Dean windblown tie", col, (.061, .013, .365), (0, -.011, -.18), jacket, hinge, bevel=.008)
    tie["actor"] = "Dean"
    base.hide_render = True
    for frame, angle in ((1, 60), (max(2, f0), 54), (f1, 21), (f2, 71), (f3, 47)):
        A.key(hinge, "rotation_euler", frame, A.rad((8, angle, 7)))
    return hinge, base
