"""Build the three locations for The Off-Campus Energy Drink."""

import math
import random

import bpy
from mathutils import Vector

from .rig import srgb
from .sets import area, floor_mat, point
from .sets_ep04 import color, solid
from .sets_ep06 import label
from .util import box, coll, cyl, emit_mat, empty, mat, sphere

STORE_X, HALL_X = -55, 55
STORE_CAN = (STORE_X + .99, 1.82, 1.15)
STORE_BIN = (STORE_X + 3.48, .62, .79)
DOOR_Y, DOOR_FLOOR = 8.30, .42
FOUNTAIN = (3.85, .95)
DESK_X, CHAIR_Y = HALL_X + 1.30, 1.78


def aim(light, target):
    light.rotation_euler = (Vector(target) - light.location).to_track_quat("-Z", "Y").to_euler()
    return light


def text(col, name, words, loc, size, material):
    return label(col, name, words, loc, size, material, rotation=(math.pi / 2, 0, 0))


def can(col, name, location, parent=None, glowing=True):
    metal = color("Can aluminum", "939EA1", rough=.25, metal=.55)
    body = mat("Voltage green", srgb("5DDE29"), rough=.3, emission=srgb("77FA1D"), strength=.58)
    if not glowing:
        body = color("Stock can green", "67A439", rough=.36, metal=.25)
    root = empty(name, col, location, parent)
    cyl(name + " blank body", col, .071, .213, (0, 0, 0), body, root, verts=20, bevel=.005)
    for z in (-.103, .105):
        cyl(name + " rolled rim", col, .071, .013, (0, 0, z), metal, root, verts=20, bevel=.003)
    tab = box(name + " pull tab", col, (.031, .051, .009), (0, -.009, .116), metal, root, bevel=.008)
    for part in root.children:
        part["solid"] = True
    return root, tab


def store():
    col = coll("01 Corner Mart")
    x = STORE_X
    tile = floor_mat("Corner Mart vinyl", srgb("ADA5A0"), srgb("B9B1A7"), "tile")
    plaster = color("Corner Mart cream", "BFB8A4", rough=.82)
    teal = color("Corner Mart teal", "264E4C", rough=.74)
    metal = color("Cooler frame", "39444B", metal=.3)
    cool = color("Cooler interior", "B9D3CF")
    trim = color("Cooler cream aluminum", "B2BDB9", metal=.2)
    strip = emit_mat("Corner Mart strip lamp", srgb("EAFEFF"), 1.35)
    wood = color("Checkout laminate", "674631")
    box("Store vinyl", col, (8.5, 6.6, .10), (x, .10, -.05), tile, bevel=0)["noclip"] = True
    solid("Store rear wall", col, (8.5, .18, 3.53), (x, 3.41, 1.765), plaster, bevel=0)
    for name, dx in (("west", -4.25), ("east", 4.25)):
        solid("Store " + name + " wall", col, (.15, 6.48, 3.53), (x + dx, .10, 1.765), plaster, bevel=0)
    box("Store dropped ceiling", col, (8.5, 6.6, .075), (x, .10, 3.56), cool, bevel=0)
    box("Store teal wainscot", col, (8.4, .041, .78), (x, 3.293, .39), teal, bevel=.009)
    for y in (-1.70, .30, 2.18):
        box(f"Store fluorescent tray {y}", col, (2.58, .25, .041), (x, y, 3.483), trim, bevel=.008)
        box(f"Store fluorescent lens {y}", col, (2.46, .18, .021), (x, y, 3.452), strip, bevel=.007)

    solid("Cooler rear casing", col, (3.47, .22, 2.63), (x + .14, 2.80, 1.325), metal, bevel=.038)
    box("Cooler lit back panel", col, (3.28, .05, 2.38), (x + .14, 2.66, 1.31), cool, bevel=.015)
    for dx in (-1.59, -.47, .65, 1.76):
        solid(f"Cooler mullion {dx}", col, (.074, .86, 2.58), (x + dx, 2.21, 1.34), metal, bevel=.012)
    for z in (.16, .61, .994, 1.365, 1.75, 2.14, 2.56):
        solid(f"Cooler shelf {z}", col, (3.30, .82, .037), (x + .088, 2.22, z), trim, bevel=.004)
    for z in (.996, 1.37, 1.75, 2.14):
        for i in range(15):
            dx = -1.47 + i * .218
            can(col, f"Cooler stock {z:.2f} {i:02}", (x + dx, 2.34, z + .136), glowing=False)
    pane = mat("Cooler glass", srgb("91C6CB"), rough=.17, alpha=.12)
    for index, dx in enumerate((-1.034, .09)):
        glass = box(f"Cooler closed glass {index}", col, (1.02, .024, 2.30),
                    (x + dx, 1.759, 1.32), pane, bevel=0)
        glass["solid"] = True
        box(f"Cooler handle {index}", col, (.042, .085, .30),
            (x + dx + .42, 1.715, 1.34), metal, bevel=.012)
    box("Cooler cold top strip", col, (3.34, .06, .077), (x + .085, 1.76, 2.48), strip, bevel=.010)
    box("Corner Mart sign panel", col, (2.05, .055, .36), (x + .12, 2.662, 2.94), teal)
    text(col, "Corner Mart lettering", "CORNER MART", (x + .12, 2.625, 2.95), .21, strip)
    box("Open sign", col, (.80, .07, .38), (x + 2.81, 3.262, 2.69), metal, bevel=.059)
    text(col, "Open sign neon letters", "OPEN", (x + 2.81, 3.218, 2.69), .23,
         emit_mat("Open sign red", srgb("FF553E"), 2.3))
    solid("Checkout counter", col, (1.27, .80, 1.04), (x + 3.30, 2.28, .52), teal, bevel=.025)
    solid("Checkout countertop", col, (1.38, .94, .10), (x + 3.29, 2.24, 1.07), wood, bevel=.022)
    box("Register base", col, (.37, .33, .10), (x + 3.43, 2.21, 1.17), metal)
    box("Register screen", col, (.30, .058, .20), (x + 3.43, 2.23, 1.31), metal, rot=(.18, 0, 0))
    for j, (dx, shade, wording) in enumerate(((2.47, "96535E", "HOT FOOD"), (3.25, "557E81", "COFFEE"))):
        board = color(f"Corner Mart menu panel {j}", shade)
        box("Store checkout menu", col, (.61, .039, .53), (x + dx, 3.268, 2.11), board, bevel=.017)
        text(col, "Store menu header", wording, (x + dx, 3.243, 2.24), .077, strip)
        for i in range(3):
            box("Store menu ruling", col, (.39 - i * .02, .004, .014), (x + dx, 3.242, 2.13 - i * .070), plaster, bevel=.006)
    for z in (.23, .62, 1.02, 1.43, 1.80):
        solid(f"Snack rack tier {z}", col, (.74, 1.38, .065), (x - 3.48, 1.47, z), metal)
        for j in range(5):
            snack = color(f"Snack packaging {j}", ("B46344", "E0A904", "6E8DAE", "A56B90", "70A08D")[j])
            box(f"Snack packet {z} {j}", col, (.145, .175, .265), (x - 3.40, .97 + .222 * j, z + .168),
                snack, bevel=.037, rot=(0, .12 * (-1) ** j, 0))
    solid("Snack rack upright", col, (.065, 1.38, 1.83), (x - 3.79, 1.47, .92), teal)
    bx, by, bz = STORE_BIN
    recycle = color("Recycling blue", "236D8C")
    cyl("Store recycling bin body", col, .228, .73, (bx, by, .365), recycle, verts=16, bevel=.014)["solid"] = True
    cyl("Store recycling bin lip", col, .246, .080, (bx, by, .754), metal, verts=16, bevel=.014)
    cyl("Recycling bin dark opening", col, .17, .009, (bx, by, .802), color("Bin inside", "20292D"), verts=16)
    soft = aim(area(col, "Store overhead soft box", (x, -.30, 3.30), (0, 0, 0), 350, 4.6,
                    (1, .91, .80), size_y=3.20), (x, 1.13, .25))
    soft.data.use_shadow = False
    point(col, "Store ceiling contact light", (x + .12, -.51, 3.38), 52, (1, .94, .87), .028)
    edge = aim(area(col, "Cooler fill", (x + .1, 2.29, 2.43), (0, 0, 0), 42, 2.7,
                    (.60, .87, 1), size_y=.31), (x + .3, .8, 1.03))
    edge.data.use_shadow = False
    return col


def double_doors(col, name, x, y, z, inward):
    frame = color("Lecture doors bronze frame", "33424E", rough=.34, metal=.33)
    glass = mat("Lecture doors blue glass", srgb("82B2B9"), rough=.24, alpha=.31)
    pivots = []
    for side in (-1, 1):
        outer = x + side * 1.45
        pivot = empty(name + (" left" if side < 0 else " right"), col, (outer, y, z))
        pivots.append(pivot)
        span = -side * .715
        for dx in (-.697, .697):
            solid(name + " stile", col, (.051, .105, 2.47), (span + dx, 0, 1.235), frame, pivot, bevel=.007)
        for height in (.035, .99, 2.425):
            solid(name + " rail", col, (1.42, .105, .063), (span, 0, height), frame, pivot, bevel=.007)
        solid(name + " glass", col, (1.34, .021, 2.34), (span, 0, 1.23), glass, pivot, bevel=0)
        solid(name + " push bar", col, (.76, .080, .044), (span, -.071, .98), frame, pivot, bevel=.010)
    for dx in (-1.484, 1.484):
        solid(name + " fixed jamb", col, (.076, .22, 2.52), (x + dx, y, z + 1.26), frame, bevel=.004)
    solid(name + " fixed lintel", col, (3.04, .22, .081), (x, y, z + 2.50), frame, bevel=.004)
    return tuple(zip(pivots, (inward * 102, inward * -102)))


def brick(name, first, second, mortar, axis="XY"):
    material = color(name, first, rough=.88)
    nodes = material.node_tree.nodes
    link = material.node_tree.links.new
    pattern = nodes.new("ShaderNodeTexBrick")
    pattern.inputs["Color1"].default_value = (*srgb(first), 1)
    pattern.inputs["Color2"].default_value = (*srgb(second), 1)
    pattern.inputs["Mortar"].default_value = (*srgb(mortar), 1)
    pattern.inputs["Scale"].default_value = 1
    pattern.inputs["Brick Width"].default_value = .39
    pattern.inputs["Row Height"].default_value = .155
    pattern.inputs["Mortar Size"].default_value = .007
    pattern.inputs["Mortar Smooth"].default_value = .15
    coord = nodes.new("ShaderNodeTexCoord")
    if axis == "XZ":
        split = nodes.new("ShaderNodeSeparateXYZ")
        combine = nodes.new("ShaderNodeCombineXYZ")
        link(coord.outputs["Object"], split.inputs[0])
        link(split.outputs["X"], combine.inputs["X"])
        link(split.outputs["Z"], combine.inputs["Y"])
        link(combine.outputs[0], pattern.inputs["Vector"])
    else:
        link(coord.outputs["Object"], pattern.inputs["Vector"])
    link(pattern.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])
    return material


def oak(col, index, x, y, height, autumn):
    rng = random.Random(300 + index)
    wood = color("Oak bark", "6A482F")
    greens = ("748C3D", "529852", "496D38", "8DB659")
    golds = ("CC8C30", "DFAF43", "CD712E", "D8AE59")
    trunk = cyl(f"Oak {index} trunk", col, .19, height * .75, (x, y, height * .375), wood,
                verts=7, r2=.12)
    trunk["solid"] = True
    for k in range(6):
        angle = k / 6 * math.tau + rng.uniform(-.3, .3)
        reach = .72 if k < 5 else .13
        radius = rng.uniform(.63, .88) * (height / 3.4)
        top = height * (.76 if k < 5 else .98) + rng.uniform(-.12, .18)
        leaf_color = color("Oak foliage " + str(autumn) + str(k % 4), (golds if autumn else greens)[k % 4])
        puff = sphere(f"Oak {index} crown {k}", col, radius,
                      (x + math.cos(angle) * reach, y + math.sin(angle) * reach, top),
                      leaf_color, scale=(1.18, 1.06, .83), segs=8)
        for face in puff.data.polygons:
            face.use_smooth = False


def bench(col, x, y, yaw=0):
    base = empty("Wrought iron campus bench", col, (x, y, 0))
    base.rotation_euler.z = math.radians(yaw)
    timber = color("Bench varnished oak", "8D5635")
    iron = color("Campus black iron", "253536", metal=.33)
    for j in range(3):
        solid("Bench seat slat", col, (1.66, .125, .052), (0, -.22 + .131 * j, .502), timber, base, bevel=.011)
    for j in range(2):
        solid("Bench back slat", col, (1.66, .048, .15), (0, .224, .795 + .179 * j), timber, base, bevel=.012)
    for dx in (-.676, .676):
        for dy in (-.21, .195):
            solid("Bench foot", col, (.080, .090, .47), (dx, dy, .24), iron, base, bevel=.013)
        solid("Bench rear upright", col, (.073, .079, .61), (dx, .25, .70), iron, base, bevel=.010)
    return base


def city(col, sandstone, iron):
    """Connect the corner store to the campus gate across an urban Main Street."""
    asphalt = color("Main Street asphalt", "63696B", rough=.95)
    concrete = color("Main Street sidewalk", "B7B2AA", rough=.93)
    white = color("Street painted white", "ECE2D0")
    gold = color("Street painted yellow", "F0BE51")
    glass = color("Main Street storefront glass", "456675", rough=.29, metal=.13)
    leaf = color("Corner Mart awning green", "2D675B", rough=.66)
    box("Main Street asphalt", col, (60, 6.16, .065), (0, -15.22, -.029), asphalt, bevel=0)
    for y, width in ((-11.80, .93), (-19.01, 1.65), (-24.27, 9.05)):
        box("Main Street sidewalk", col, (60, width, .092), (0, y, .002), concrete, bevel=.008)
    for x in range(-26, 28, 3):
        if abs(x) >= 2:
            box("Main Street center paint", col, (1.52, .076, .009), (x, -15.24, .007), gold, bevel=0)
    for y in (-17.52, -16.91, -16.30, -15.69, -15.08, -14.47, -13.86, -13.25):
        box("Campus crosswalk marking", col, (3.04, .254, .010), (0, y, .009), white, bevel=.009)
    storefronts = (
        (-15.7, 5.75, 7.8, "907061"), (-9.42, 6.62, 6.9, "A99E8C"), (-2.83, 6.48, 6.2, "A9755C"),
        (3.90, 6.75, 5.56, "B2866B"), (10.85, 6.86, 8.1, "A28B7E"), (17.8, 6.75, 6.72, "9F7D69"),
    )
    for i, (x, width, height, tone) in enumerate(storefronts):
        wall = color(f"City masonry {i}", tone)
        box("Main Street row building", col, (width, 6.0, height), (x, -23.69, height / 2), wall, bevel=.020)
        box("City cornice", col, (width + .11, .14, .155), (x, -20.62, height - .21), sandstone, bevel=.011)
        box("Storefront glass display", col, (width - .49, .14, 1.86), (x, -20.62, 1.197), glass, bevel=.026)
        for k in (-1, 0, 1):
            off = k * width * .283
            box("Storefront facade mullion", col, (.076, .063, 1.84), (x + off, -20.529, 1.20), iron, bevel=.009)
            for z in (3.34, 4.71):
                box("City sash trim", col, (.995, .108, .935), (x + off, -20.635, z), sandstone, bevel=.018)
                box("City sash blue glazing", col, (.835, .046, .780), (x + off, -20.555, z), glass, bevel=.015)
            if height > 6.5:
                box("Upper apartment sash", col, (.87, .075, .805), (x + off, -20.57, 5.98), glass, bevel=.015)
        if i == 3:
            box("Corner Mart storefront fascia", col, (6.30, .21, .55), (x, -20.52, 2.73), leaf, bevel=.025)
            label(col, "Corner Mart exterior lettering", "CORNER MART", (x, -20.398, 2.74), .34, white,
                  rotation=(math.pi / 2, 0, math.pi))
            for j in range(14):
                box("Corner Mart canvas awning", col, (.405, .82, .06), (x - 2.64 + j * .402, -20.10, 2.35),
                    leaf if j % 2 == 0 else white, bevel=.008, rot=(-.16, 0, 0))
    for x in (-3.55, 3.55):
        cyl("Crossing traffic pole", col, .049, 3.20, (x, -11.83, 1.64), iron, verts=12)
        box("Crossing signal housing", col, (.276, .223, .675), (x, -11.83, 2.91), iron, bevel=.044)
        for j, shade in enumerate(("CD4D32", "DA9D36", "62B56F")):
            cyl("Crossing signal lens", col, .069, .020, (x, -11.701, 3.114 - j * .20),
                color("Crossing lamp " + shade, shade, rough=.25), axis="Y", verts=12)
    for i, (x, y, w, h) in enumerate(((-26, -28, 6.4, 10.7), (-17, -31, 5.7, 12.8), (-8, -33, 6.3, 9.6),
                                      (1.1, -31, 6.1, 11.6), (11, -34, 7.0, 13.6), (20.6, -29, 5.4, 9.4),
                                      (-23, 17, 5.3, 10.9), (-16, 22, 6.3, 9.8), (8.8, 24, 6.3, 13.2),
                                      (18.2, 18, 6.6, 8.1), (25.1, 25, 5.9, 11.4))):
        face = color("Skyline facade " + str(i % 4), ("8D98A2", "8393A3", "9C9BA3", "909C9D")[i % 4])
        windows = color("Skyline shaded windows", "69828F", rough=.55)
        box("Distant city tower", col, (w, 5.75, h), (x, y, h / 2), face, bevel=.023)
        sign = 1 if y < 0 else -1
        for z in range(3, int(h), 2):
            box("Skyline window ribbon", col, (w * .77, .065, .355), (x, y + sign * 2.887, z), windows, bevel=.010)


def campus_background(col, stone, brickwork):
    blue = color("Campus annex glass", "6E8993", rough=.38, metal=.15)
    roof = color("Campus annex roof", "706459")
    for i, (x, y, width, height) in enumerate(((-13.4, 7.6, 8.1, 4.9), (14.7, 6.7, 9.2, 6.8),
                                                (-14.9, -6.8, 7.2, 6.0), (15.0, -7.5, 7.0, 5.6))):
        box("Neighboring campus hall", col, (width, 5.4, height), (x, y, height / 2),
            brickwork if i % 2 == 0 else stone, bevel=.024)
        box("Campus hall roof coping", col, (width + .22, 5.7, .22), (x, y, height), roof, bevel=.021)
        box("Campus hall first-floor sill", col, (width + .08, 5.45, .13), (x, y, 3.04), stone, bevel=.006)
        for z in (1.71, 4.12):
            for window in range(5):
                dx = (window - 2) * width / 5.55
                for side in (-1, 1):
                    box("Campus annex window trim", col, (.81, .09, 1.11), (x + dx, y + side * 2.725, z), stone, bevel=.016)
                    box("Campus annex window pane", col, (.66, .038, .97), (x + dx, y + side * 2.789, z), blue, bevel=.014)


def quad():
    col = coll("02 Oakridge State campus quad")
    grass = color("Manicured lawn", "6B9D46", rough=.95)
    sandstone = color("Lecture limestone", "D8C3A2", rough=.79)
    shadow_stone = color("Lecture ash stone", "A9AAA3", rough=.83)
    campus_brick = brick("Campus warm brick", "AF634D", "994C3E", "D3B59E", "XZ")
    pavers = brick("Brick walkway", "B57257", "A66351", "CFA88D", "XY")
    white = color("Stone bevel highlight", "E2D5BC")
    iron = color("Campus black iron", "253536", metal=.33)
    blue = color("Fountain clear blue", "39A7C4", rough=.27)
    foam = color("Fountain sparkle blocks", "89D8E1", rough=.26)
    box("Oakridge ground", col, (75, 77, .15), (0, 0, -.092), grass, bevel=0)["noclip"] = True
    box("Brick main walk", col, (5.62, 21.00, .07), (0, -.86, -.036), pavers, bevel=0)["noclip"] = True
    box("Brick cross walk", col, (30, 2.58, .058), (0, -.30, -.041), pavers, bevel=0)["noclip"] = True
    box("Fountain plaza stone", col, (4.10, 3.87, .014), (4.39, 1.03, -.008), shadow_stone, bevel=.006)["noclip"] = True
    for dx in (-2.86, 2.86):
        for yy, length in ((-7.34, 9.9), (4.52, 6.83)):
            box("Walkway limestone edge", col, (.14, length, .055), (dx, yy, -.015), white, bevel=.007)

    fx, fy = FOUNTAIN
    for z, radius, height, material in ((.115, 1.58, .23, shadow_stone), (.315, 1.46, .22, sandstone),
                                        (.404, 1.37, .029, blue), (.614, .38, .42, sandstone),
                                        (.883, .59, .12, shadow_stone), (.953, .54, .026, blue)):
        cyl("Campus fountain stone or water", col, radius, height, (fx, fy, z), material,
            verts=16, bevel=.024)["solid"] = True
    for i in range(16):
        a = i * math.tau / 16
        box("Fountain cut limestone lip", col, (.57, .158, .107),
            (fx + 1.388 * math.cos(a), fy + 1.388 * math.sin(a), .46),
            white, bevel=.018, rot=(0, 0, a + math.pi / 2))["solid"] = True
        if i % 2 == 0:
            box("Fountain highlight", col, (.188, .052, .017),
                (fx + .97 * math.cos(a), fy + .97 * math.sin(a), .424), foam, bevel=.008, rot=(0, 0, a))
    for j in range(8):
        a = j * math.tau / 8
        for k in range(5):
            d = .10 + .11 * k
            z = 1.18 + .47 * math.sin((k + 1) * math.pi / 6)
            box("Fountain falling water", col, (.064, .064, .137 - .013 * k),
                (fx + d * math.cos(a), fy + d * math.sin(a), z),
                foam if k % 2 else blue, bevel=.014, rot=(.38, 0, a))

    bench(col, -5.36, 2.53, 15)
    bench(col, 6.90, -3.19, -22)
    for i, (x, y, h) in enumerate(((-5.9, -6.3, 3.8), (5.3, -7, 4.0), (-7, 1.8, 4.7), (7.3, .2, 4.1),
                                  (-6.7, 7.0, 4.9), (7.8, 7.6, 4.8), (-9.8, -10, 4.8), (9.7, -9.7, 4.3),
                                  (-12.8, 3.8, 4.7), (13.4, 8.8, 4.2), (-16.8, 10.8, 3.4), (16.3, -3.1, 3.9))):
        oak(col, i, x, y, h, i % 3 != 1)
    lamp_glass = emit_mat("Campus lamp cream panels", srgb("FFF0B0"), .72)
    for i, (x, y) in enumerate(((-3.6, -6.85), (3.53, -5.1), (-4.84, 5.20), (5.18, 5.1), (7.03, -2.0))):
        cyl(f"Lamppost {i} pedestal", col, .176, .30, (x, y, .15), iron, verts=12)["solid"] = True
        cyl(f"Lamppost {i} pole", col, .057, 2.63, (x, y, 1.41), iron, verts=12, r2=.038)["solid"] = True
        box(f"Lamppost {i} lantern", col, (.25, .25, .34), (x, y, 2.91), lamp_glass, bevel=.028)
        cyl(f"Lamppost {i} crown", col, .219, .143, (x, y, 3.129), iron, verts=4, r2=.018)

    gate_y = -10.2
    for x in (-3.01, 3.01):
        solid("Brick gateway pillar", col, (.68, .81, 3.31), (x, gate_y, 1.655), campus_brick, bevel=.016)
        solid("Gateway limestone footing", col, (.92, .95, .34), (x, gate_y, .17), shadow_stone, bevel=.019)
    for i in range(17):
        a = (i + .5) / 17 * math.pi
        solid(f"Gateway arch voussoir {i}", col, (.596, .78, .44),
              (3.02 * math.cos(a), gate_y, 3.20 + 1.82 * math.sin(a)), campus_brick,
              bevel=.017, rot=(0, -math.atan2(1.82 * math.cos(a), -3.02 * math.sin(a)), 0))
    box("Gateway name plaque", col, (2.45, .071, .312), (0, gate_y - .418, 4.95), shadow_stone, bevel=.020)
    text(col, "Oakridge State gateway text", "OAKRIDGE STATE", (0, gate_y - .464, 4.95), .174, white)
    box("Campus side gateway name plaque", col, (2.45, .071, .312), (0, gate_y + .419, 4.95), shadow_stone, bevel=.020)
    label(col, "Oakridge State campus side text", "OAKRIDGE STATE", (0, gate_y + .467, 4.95), .174,
          white, rotation=(math.pi / 2, 0, math.pi))
    for side in (-1, 1):
        box("Campus boundary brick wall", col, (9.3, .24, .71), (side * 7.91, gate_y, .355), campus_brick, bevel=.011)
        box("Campus boundary stone cap", col, (9.38, .34, .12), (side * 7.91, gate_y, .766), white, bevel=.011)
    city(col, sandstone, iron)
    campus_background(col, sandstone, campus_brick)

    y = DOOR_Y
    for side in (-1, 1):
        solid("Lecture hall brick wing", col, (6.50, .44, 5.69), (side * 4.75, y + .17, 2.85), campus_brick, bevel=.019)
        for dx in (3.68, 5.56, 7.08):
            for zz in (1.90, 4.04):
                box("Lecture window limestone sash", col, (.94, .12, 1.42), (side * dx, y - .115, zz), sandstone, bevel=.024)
                box("Lecture window blue inset", col, (.79, .046, 1.24), (side * dx, y - .198, zz),
                    color("Lecture reflective glazing", "567E93", rough=.24, metal=.26), bevel=.016)
                box("Lecture window muntin", col, (.044, .028, 1.21), (side * dx, y - .240, zz), shadow_stone, bevel=.005)
        for dx in (2.20, 7.78):
            solid("Lecture stone pilaster", col, (.35, .64, 5.28), (side * dx, y - .21, 2.73), sandstone, bevel=.019)
    solid("Lecture facade over doors", col, (3.18, .48, 2.85), (0, y + .192, 4.25), campus_brick, bevel=.025)
    box("Lecture entablature", col, (16.43, .90, .29), (0, y - .07, 5.65), white, bevel=.027)
    box("Lecture roof cap", col, (16.60, .98, .22), (0, y - .045, 5.90), shadow_stone, bevel=.034)
    box("Lecture frieze", col, (5.06, .30, .63), (0, y - .194, 3.44), sandstone, bevel=.027)
    text(col, "Academic Lecture Hall letters", "ACADEMIC LECTURE HALL", (0, y - .353, 3.46), .211, iron)
    for i in range(3):
        z = .14 * (i + 1)
        front = 6.55 + .38 * i
        depth = y + .40 - front
        solid(f"Lecture hall entrance tread {i}", col, (5.60 - .24 * i, depth, .14),
              (0, front + depth / 2, z - .07), shadow_stone if i % 2 == 0 else sandstone, bevel=.012)
    doors = double_doors(col, "Campus glass entrance", 0, y, DOOR_FLOOR, 1)
    vestibule = color("Lecture vestibule painted plaster", "B59D82")
    box("Exterior vestibule floor", col, (3.56, 3.25, .106), (0, y + 1.62, DOOR_FLOOR - .06), sandstone, bevel=0)
    for side in (-1, 1):
        box("Exterior vestibule return", col, (.14, 3.25, 2.62),
            (side * 1.62, y + 1.61, DOOR_FLOOR + 1.31), vestibule, bevel=.009)
    box("Exterior vestibule back", col, (3.38, .13, 2.54), (0, y + 3.22, DOOR_FLOOR + 1.27), vestibule, bevel=.008)
    box("Exterior vestibule lower molding", col, (3.28, .07, .45),
        (0, y + 3.122, DOOR_FLOOR + .22), color("Lecture dark oak trim", "6D5040"), bevel=.006)
    dawn = emit_mat("Peach sunrise clouds", srgb("F6DCCC"), 1.12)
    for i, (cx, cy, cz) in enumerate(((-15, 26, 7.1), (12, 27, 8.8), (2, 32, 10.3), (-10, -28, 6.2),
                                     (7, -30, 8.9), (24, -8, 8.6), (-27, 8, 10.9))):
        for k in range(3):
            sphere(f"Morning cloud {i}.{k}", col, 1, (cx + k * 2.0, cy, cz + .18 * (k % 2)),
                   dawn, scale=(2.6 - .33 * k, 1.1, .48 + .10 * k), segs=12)["noclip"] = True
    sun = bpy.data.lights.new("Morning sun", "SUN")
    sun.energy, sun.color, sun.angle = 2.02, (1.0, .868, .72), math.radians(5)
    light = bpy.data.objects.new("Morning sun", sun)
    col.objects.link(light)
    light.rotation_euler = (math.radians(29), math.radians(-33), math.radians(-19))
    fill = aim(area(col, "Blue sky fill", (1, -5, 10), (0, 0, 0), 850, 16, (.69, .85, 1)), (0, 0, 0))
    fill.data.use_shadow = False
    bounce = bpy.data.lights.new("Soft light from the north", "SUN")
    bounce.energy, bounce.color, bounce.use_shadow = .57, (.72, .84, 1), False
    light = bpy.data.objects.new("Soft light from the north", bounce)
    col.objects.link(light)
    light.rotation_euler = (math.radians(-48), math.radians(20), 0)
    return col, doors


def lecture():
    col = coll("03 Auditorium 101")
    x = HALL_X
    cream = color("Auditorium painted wall", "C6A985")
    bottom = color("Auditorium wall panel", "755547")
    oak = color("Auditorium oak desktop", "A16842")
    steel = color("Auditorium dark bronze", "535353", metal=.27)
    board = color("Chalkboard green", "315B51")
    chalk = color("Chalk powder", "EEEBD3")
    floor = floor_mat("Auditorium floorboards", srgb("9A6442"), srgb("805638"))
    box("Lecture auditorium floor", col, (10.5, 10.0, .10), (x, 1.0, -.05), floor, bevel=0)["noclip"] = True
    box("Auditorium plaster ceiling", col, (10.56, 10.0, .11), (x, 1.0, 4.465),
        color("Lecture ceiling cream", "D9C5A7"), bevel=0)
    for dx in (-5.28, 5.28):
        solid("Auditorium side wall", col, (.155, 10.0, 4.4), (x + dx, 1, 2.20), cream, bevel=0)
        box("Auditorium lower wall inset", col, (.06, 10, .94), (x + dx * .982, 1, .47), bottom, bevel=.010)
    for side in (-1, 1):
        solid("Auditorium entrance wall", col, (3.79, .126, 4.38), (x + side * 3.35, -3.96, 2.19), cream, bevel=0)
    solid("Auditorium entrance overdoor", col, (3.10, .126, 1.95), (x, -3.96, 3.48), cream, bevel=0)
    box("Auditorium room plaque", col, (2.09, .077, .315), (x, -3.858, 2.95), bottom, bevel=.016)
    label(col, "Auditorium room number", "AUDITORIUM 101", (x, -3.811, 2.95), .161, chalk,
          rotation=(math.pi / 2, 0, math.pi))
    acoustic = color("Auditorium acoustic panel felt", "8B796A")
    box("Lecture entrance lobby floor", col, (3.52, 3.15, .10), (x, -5.50, -.05), floor, bevel=0)["noclip"] = True
    box("Lecture entrance vestibule back", col, (3.56, .14, 3.53), (x, -7.09, 1.76), cream, bevel=.010)
    for side in (-1, 1):
        box("Lecture entrance vestibule side", col, (.15, 3.09, 3.52), (x + side * 1.82, -5.53, 1.76), cream, bevel=.010)
        box("Lecture entrance lobby base molding", col, (.041, 3.08, .16), (x + side * 1.72, -5.51, .08), bottom, bevel=.008)
    box("Lobby campus bulletin board", col, (1.42, .092, .90), (x - .10, -6.993, 1.93), acoustic, bevel=.025)
    for dx, dz, tone in ((-.54, 1.93, "D3B970"), (-.26, 2.06, "E7D2AD"), (.16, 1.91, "ADB5A8")):
        box("Lobby notice paper", col, (.204, .01, .277), (x + dx, -6.937, dz),
            color("Lecture lobby note " + tone, tone), bevel=.007)
    for side in (-1, 1):
        bx = x + side * 3.51
        box("Auditorium rear acoustic panel", col, (2.32, .095, 2.30), (bx, -3.842, 2.41), acoustic, bevel=.021)
        for j in range(9):
            box("Auditorium wood acoustic slat", col, (.097, .045, 2.18),
                (bx - .99 + .2475 * j, -3.779, 2.41), oak, bevel=.007)
    solid("Auditorium front teaching wall", col, (10.5, .155, 4.4), (x, 5.94, 2.20), cream, bevel=0)
    box("Lecture front wood wainscot", col, (10.4, .052, 1.02), (x, 5.844, .51), bottom, bevel=.012)
    doors = double_doors(col, "Auditorium double door", x, -3.89, 0, 1)
    solid("Auditorium teaching rostrum", col, (9.65, 1.69, .17), (x, 5.04, .085), bottom)
    box("Chalkboard oak frame", col, (4.64, .12, 1.67), (x, 5.783, 2.37), oak, bevel=.031)
    box("Chalkboard writing surface", col, (4.46, .053, 1.48), (x, 5.704, 2.37), board, bevel=.011)
    box("Chalkboard ledge", col, (4.63, .15, .067), (x, 5.624, 1.56), oak, bevel=.012)
    for i, (dx, dz, angle, length) in enumerate(((-.73, -.31, 0, .62), (-.9, -.07, -.96, .58),
                                                 (-.56, -.07, .96, .58), (.58, -.24, 0, .53),
                                                 (.58, .26, 0, .53), (.32, .01, 1.571, .52),
                                                 (.84, .01, 1.571, .52))):
        box(f"Chalk geometry line {i}", col, (length, .013, .016),
            (x + dx, 5.667, 2.36 + dz), chalk, bevel=.005, rot=(0, angle, 0))
    solid("Lecturer podium base", col, (.78, .63, 1.11), (x - 1.95, 4.91, .725), oak, bevel=.042)
    solid("Lecturer podium top", col, (.94, .71, .102), (x - 1.95, 4.91, 1.30), bottom, bevel=.026)

    for row, (y, level) in enumerate(((-1.86, .28), (-.28, .145), (CHAIR_Y, 0))):
        for side in (-1, 1):
            if level:
                solid(f"Auditorium tier {row} {side}", col, (3.94, 1.56, level), (x + side * 3.185, y + .16, level / 2), bottom)
        for dx in (-4.10, -2.97, -1.83, 1.30 if row == 2 else 1.83, 2.99, 4.12):
            pos = x + dx
            offset = .855 if dx == 1.30 and row == 2 else .615
            solid("Wooden student desk top", col, (1.025, .50, .064), (pos, y + offset, .805 + level), oak, bevel=.021)
            for side in (-1, 1):
                solid("Student desk upright", col, (.056, .066, .742),
                      (pos + .435 * side, y + offset + .11, .40 + level), steel, bevel=.009)
            if dx in (-2.97, 4.12):
                box("Forgotten lecture handout", col, (.201, .26, .008),
                    (pos + .13, y + offset, .842 + level), chalk, bevel=.004, rot=(0, 0, .19 * (-1) ** row))
            # The nearest chair is staged facing the dais, with room for Mir to land from the aisle.
            solid("Wooden lecture seat", col, (.64, .50, .063), (pos, y - .011, .458 + level), oak, bevel=.020)
            solid("Wooden lecture back", col, (.67, .052, .34), (pos, y - .337, .788 + level), oak, bevel=.026)
            for dx2 in (-.263, .263):
                for dy2 in (-.206, .177):
                    solid("Lecture chair leg", col, (.050, .060, .427), (pos + dx2, y + dy2, .218 + level),
                          steel, bevel=.008)
    soft = aim(area(col, "Auditorium upper cool softbox", (x + .50, .60, 4.37), (0, 0, 0), 614, 6.2,
                    (.90, .96, 1), size_y=4.1), (x, 2.1, .3))
    soft.data.use_shadow = False
    point(col, "Lecture ceiling contact light", (x + .46, .72, 4.13), 86, (1, .94, .84), .024)
    fill = aim(area(col, "Auditorium chalkboard warm fill", (x - 1.7, 3.5, 3.60), (0, 0, 0), 155, 3.5,
                    (1, .91, .75), size_y=2.3), (x + 1.3, 1.5, 1.20))
    fill.data.use_shadow = False
    return col, doors


def build():
    mart = store()
    lawn, outer = quad()
    room, inner = lecture()
    return {"store": mart, "quad": lawn, "hall": room}, outer + inner
