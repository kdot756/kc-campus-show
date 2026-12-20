"""Miller Hall's daytime lounge, the Oakridge quad drill lane, and the Java Junction patio.

The lounge and quad are the EP15 sets. EP19 adds a low hedge beside the quad's
drill lane, Terry's practice bench and cones, and a separate Friday-afternoon
coffee patio that the episode only reaches by a cut.
"""
import math
import random

import bpy

from . import props, sets_ep09 as campus, sets_ep15 as base
from .rig import srgb
from .sets_ep04 import color, light, solid
from .sets_ep06 import label
from .sets_ep14 import floor
from .util import box, coll, cyl, emit_mat, empty, sphere

LX = base.LX
LOUNGE_NAME, QUAD_NAME = base.LOUNGE_NAME, base.QUAD_NAME
PATIO_NAME = "03 Java Junction Friday patio"
FRONT = (math.pi/2, 0, 0)

# Lounge (absolute coordinates).
TABLE = base.TABLE
PLATE = (LX+.42, 2.06, .735)          # on Mir's lap
DOOR_X = LX+3.13
COUCH_SEATS = {"Mir": (LX+.42, 2.36), "Michael": (LX+1.40, 2.36)}

# Quad drill lane: Terry runs west to east along the lane, the low hedge sits on the lawn south of it.
LANE_Y = -.95
HEDGE = (-.6, 4.4, -2.02)            # x from, x to, centre y
TRIP_X = 1.05
DRILL_BENCH = (-6.9, -2.55)
CONES = ((-4.6,), (-2.4,), (3.6,), (5.8,))

# Java Junction patio, a separate set reached only by a cut.
PX, PY = -60.0, 0.0
NIA_TABLE = (PX+1.15, PY+1.35)
WATCH = {"KC": (PX-3.55, PY-1.05), "Michael": (PX-2.75, PY-1.35), "Mir": (PX-4.35, PY-.45)}
HIDE_POST = (PX-4.05, PY-.05)


def hedge(col, name, x0, x1, y, depth=.62, height=.78, seed=19):
    rng = random.Random(seed)
    leaf = color("Clipped boxwood green", "4E7A3C", rough=.92)
    light_leaf = color("Boxwood sunlit tips", "6C9A48", rough=.9)
    core = solid(name+" clipped core", col, (x1-x0, depth, height*.84), ((x0+x1)/2, y, height*.42), leaf, bevel=.09)
    core["hedge"] = True
    n = max(3, int((x1-x0)/.34))
    for i in range(n):
        x = x0+.17+(x1-x0-.34)*i/(n-1)
        for row in (-1, 1):
            sphere(name+" leafy crown", col, 1, (x+rng.uniform(-.05,.05), y+row*depth*.22, height*.84+rng.uniform(-.04,.03)),
                   light_leaf if (i+row) % 3 == 0 else leaf, scale=(.24, depth*.36, .17), segs=8)
    return core


def cone(col, x, y, orange, white):
    root = empty("Agility drill cone", col, (x, y, 0), size=.05)
    cyl("Drill cone shell", col, .14, .34, (0, 0, .17), orange, root, verts=14, r2=.025)
    cyl("Drill cone reflective band", col, .088, .045, (0, 0, .205), white, root, verts=14, r2=.077)
    box("Drill cone base", col, (.33, .33, .028), (0, 0, .014), orange, root, bevel=.008)
    return root


def quad_additions():
    col = coll(QUAD_NAME)
    floor(col, "Lawn under the drill hedge", (HEDGE[0]-.4, HEDGE[1]+.4, -2.65, -1.57), .04, .002,
          color("Hedge bed mulch", "5A3E2C", rough=.95))
    hedge(col, "Quad drill-lane hedge", HEDGE[0], HEDGE[1], HEDGE[2])
    orange = color("Practice cone safety orange", "F26B21", rough=.55)
    white = color("Practice cone reflective white", "F2F2EE", rough=.4)
    for (x,) in CONES:
        cone(col, x, LANE_Y+.62, orange, white)
    bench = campus.bench(col, *DRILL_BENCH, 180)
    label(col, "Painted drill lane mark", "OAKRIDGE FOOTBALL · DRILL LANE", (-3.2, LANE_Y-.48, .004), .10,
          color("Chalk lane paint", "F4F1E6"), rotation=(0, 0, 0))
    return bench


def table_with_umbrella(col, name, x, y, canvas, stripe, wood, iron):
    root = empty(name, col, (x, y, 0), size=.1)
    top = cyl(name+" round top", col, .52, .045, (0, 0, .76), wood, root, verts=32, bevel=.012)
    top["solid"] = True
    cyl(name+" pedestal", col, .055, .74, (0, 0, .37), iron, root, verts=12)["solid"] = True
    cyl(name+" foot", col, .34, .04, (0, 0, .02), iron, root, verts=16, bevel=.01)
    cyl(name+" umbrella pole", col, .022, 2.25, (0, 0, 1.12), iron, root, verts=10)
    cyl(name+" umbrella canopy", col, 1.15, .32, (0, 0, 2.30), canvas, root, verts=8, r2=.05)
    for k in range(8):
        a = k*math.tau/8
        box(name+" umbrella rib stripe", col, (.04, 1.1, .012), (.55*math.cos(a), .55*math.sin(a), 2.19), stripe, root,
            bevel=0, rot=(0, -.27, a+math.pi/2))
    return root


def chair(col, x, y, yaw, wood, iron):
    root = empty("Patio bistro chair", col, (x, y, 0), size=.08)
    root.rotation_euler.z = math.radians(yaw)
    solid("Bistro chair seat", col, (.44, .42, .05), (0, 0, .47), wood, root, bevel=.02)
    solid("Bistro chair back", col, (.44, .05, .40), (0, .21, .74), wood, root, bevel=.015)
    for dx in (-.19, .19):
        for dy in (-.17, .17):
            box("Bistro chair leg", col, (.035, .035, .47), (dx, dy, .235), iron, root, bevel=.006)
    return root


def patio():
    col = coll(PATIO_NAME)
    grass = color("Patio lawn spring green", "6E9A4A", rough=.9)
    pavers = campus.brick("Patio warm brick pavers", "B97B5D", "9C6249", "D8B79F")
    stone = color("Java Junction limestone trim", "DCCDB0", rough=.7)
    teal = color("Java Junction teal paint", "2F6E6C", rough=.6)
    cream = color("Java Junction cream signage", "F6E9CF")
    glass = color("Java Junction storefront glass", "7FA7B3", rough=.18, metal=.2)
    wood = props.wood("Patio teak", srgb("9A6A45"), scale=3.0)
    iron = color("Patio black iron", "23292C", rough=.45, metal=.3)
    brick = campus.brick("Java Junction red brick", "A9604A", "8C4D3B", "D2B49C", "XZ")
    canvas = color("Umbrella canvas teal", "2E7F7A", rough=.75)
    stripe = color("Umbrella canvas cream", "EFE2C6", rough=.75)
    floor(col, "Patio lawn", (PX-26, PX+26, PY-20, PY+20), .09, -.02, grass)
    floor(col, "Java Junction patio pavers", (PX-6.5, PX+6.0, PY-2.6, PY+4.2), .08, 0., pavers)
    # Café front along the north edge.
    solid("Java Junction brick front", col, (11.4, .36, 4.6), (PX, PY+4.55, 2.3), brick, bevel=.02)
    for x in (PX-3.6, PX-1.2, PX+3.4):
        box("Café storefront window frame", col, (1.9, .14, 2.05), (x, PY+4.33, 1.55), teal, bevel=.02)
        box("Café storefront glass", col, (1.72, .05, 1.86), (x, PY+4.26, 1.55), glass, bevel=.01)
        box("Window bar menu decal", col, (.6, .02, .32), (x+.45, PY+4.225, 1.95), cream, bevel=.005)
    box("Café door frame", col, (1.15, .14, 2.35), (PX+1.15, PY+4.33, 1.18), teal, bevel=.02)
    box("Café glass door", col, (.95, .05, 2.15), (PX+1.15, PY+4.25, 1.10), glass, bevel=.01)
    box("Café awning", col, (11.0, 1.15, .14), (PX, PY+3.85, 3.05), canvas, bevel=.03, rot=(.22, 0, 0))
    for i in range(12):
        box("Awning cream stripe", col, (.42, 1.16, .145), (PX-5.05+i*.92, PY+3.85, 3.052), stripe, bevel=.02, rot=(.22, 0, 0))
    box("Java Junction sign board", col, (4.2, .12, .62), (PX, PY+4.36, 3.85), teal, bevel=.03)
    label(col, "Java Junction sign", "JAVA JUNCTION", (PX, PY+4.29, 3.90), .34, cream, rotation=FRONT)
    label(col, "Java Junction sub sign", "COFFEE · OAKRIDGE STATE", (PX, PY+4.29, 3.66), .12, cream, rotation=FRONT)
    board = empty("Sidewalk chalkboard", col, (PX+2.6, PY+3.2, 0), size=.05)
    board.rotation_euler.z = math.radians(-12)
    box("Chalkboard A-frame", col, (.62, .05, .95), (0, 0, .5), color("Chalkboard slate", "2D3436"), board, bevel=.02, rot=(.12, 0, 0))
    label(col, "Chalkboard special", "FRIDAY", (0, -.05, .78), .09, emit_mat("Chalk white", srgb("F4EEE0"), .6), board, rotation=(math.pi/2-.12, 0, 0))
    label(col, "Chalkboard special 2", "HONEY LATTE", (0, -.06, .62), .07, emit_mat("Chalk peach", srgb("F6C39A"), .6), board, rotation=(math.pi/2-.12, 0, 0))
    # Tables. Nia sits at the front table; the others dress the background.
    tables = []
    for name, (x, y) in (("Nia's patio table", NIA_TABLE), ("Back patio table", (PX-1.7, PY+2.55)),
                         ("Right patio table", (PX+3.9, PY+1.75)), ("Far left patio table", (PX-4.6, PY+2.45))):
        tables.append(table_with_umbrella(col, name, x, y, canvas, stripe, wood, iron))
    chairs = {}
    for name, (x, y, yaw) in (("nia", (NIA_TABLE[0]+.62, NIA_TABLE[1]+.12, -100)),
                              ("empty", (NIA_TABLE[0]-.62, NIA_TABLE[1]+.05, 95)),
                              ("b1", (PX-1.05, PY+2.75, -95)), ("b2", (PX-2.35, PY+2.5, 85)),
                              ("r1", (PX+4.55, PY+1.85, -95)), ("r2", (PX+3.3, PY+1.6, 90)),
                              ("f1", (PX-5.2, PY+2.4, 80))):
        chairs[name] = chair(col, x, y, yaw, wood, iron)
    # Hedge planters and lamp post Mir hides behind.
    for x0, x1, y in ((PX-6.2, PX-2.4, PY-2.95), (PX+.6, PX+5.6, PY-2.95)):
        hedge(col, "Patio edge hedge", x0, x1, y, depth=.55, height=.72, seed=int(abs(x0)))
    cyl("Patio iron lamp post", col, .075, 3.0, (*HIDE_POST, 1.5), iron, verts=10)["solid"] = True
    box("Patio lamp lantern", col, (.30, .30, .38), (HIDE_POST[0], HIDE_POST[1], 3.15), stone, bevel=.03)
    for x in (PX-6.0, PX+5.6):
        cyl("Patio string light pole", col, .05, 3.3, (x, PY+3.6, 1.65), iron, verts=8)
    warm = emit_mat("Patio string bulbs", srgb("FFE1A6"), 2.2)
    for i in range(17):
        t = i/16
        x = PX-6.0+11.6*t
        z = 3.25-.55*math.sin(math.pi*t)
        sphere("Patio string bulb", col, .045, (x, PY+3.6, z), warm, segs=8)
    # Background campus.
    for i, (x, y, h) in enumerate(((PX-9.5, PY+6.5, 4.2), (PX+8.8, PY+5.8, 4.6), (PX-8.2, PY-6.5, 3.8), (PX+9.4, PY-5.0, 4.1))):
        campus.oak(col, 190+i, x, y, h, False)
    sandstone = color("Oakridge library limestone", "C9B897", rough=.8)
    for x, y, w, h in ((PX-14, PY+12, 9.0, 8.5), (PX+12, PY+13, 10.0, 10.5), (PX, PY+16, 8.0, 12.5)):
        box("Oakridge campus hall behind the café", col, (w, 4.0, h), (x, y, h/2), brick if x != PX else sandstone, bevel=.03)
        for z in range(2, int(h)-1, 2):
            for k in range(-2, 3):
                box("Campus hall window", col, (.8, .05, 1.05), (x+k*w/5.4, y-2.02, z+.4), glass, bevel=.01)
    sun_data = bpy.data.lights.new("Friday afternoon sun", "SUN")
    sun_data.energy, sun_data.color, sun_data.angle = 2.3, (1., .88, .74), math.radians(6.)
    sun = bpy.data.objects.new(sun_data.name, sun_data)
    col.objects.link(sun)
    sun.rotation_euler = (.62, -.48, -.55)
    sun["patio_only"] = True
    light(col, "Patio soft sky fill", (PX, PY-7, 8.5), (PX, PY+1, 0), 520, 13, (.74, .86, 1.), True)
    light(col, "Patio warm face fill", (PX-1.0, PY-3.0, 2.6), (NIA_TABLE[0], NIA_TABLE[1], 1.2), 210, 3.0, (1., .93, .84))
    return dict(tables=tables, chairs=chairs, sun=sun)


def build():
    lounge_doors = base.lounge()
    # The EP15 coffee table would hide the floor collapse; Mir keeps his plate on his lap instead.
    for obj in list(bpy.data.collections[LOUNGE_NAME].objects):
        if obj.name.startswith(("Low solid oak coffee table", "Coffee table legs", "Campus newspaper",
                                "Oakridge Daily masthead", "Closed engineering notebook")):
            bpy.data.objects.remove(obj, do_unlink=True)
    porch_doors = base.quad()
    bench = quad_additions()
    patio_parts = patio()
    return dict(lounge_doors=lounge_doors, porch_doors=porch_doors, drill_bench=bench, patio=patio_parts)
