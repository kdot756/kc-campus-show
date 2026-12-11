"""Dress the existing Miller Hall double and corridor for Episode 8."""

import math

import bpy

from . import props, sets_ep04 as double
from .rig import srgb
from .sets import point
from .sets_ep04 import color, light, solid
from .sets_ep06 import label
from .sets_ep07 import trim_set
from .util import box, cyl, emit_mat, empty

DOOR_X = double.DOOR_X
PORT = (1.50, 2.275, 1.482)
PLUGGED = (1.37, 2.534, .207)
PIZZA = (1.47, 1.18, .003)
STEP_START = 5.55
TREAD, RISE = .32, .15
HALL_SOUTH = -6.29


def wire(col, name, points, material, radius=.013, parent=None):
    shape = bpy.data.curves.new(name, "CURVE")
    shape.dimensions = "3D"
    shape.resolution_u, shape.bevel_resolution, shape.bevel_depth = 8, 2, radius
    path = shape.splines.new("BEZIER")
    path.bezier_points.add(len(points) - 1)
    for node, location in zip(path.bezier_points, points):
        node.co = location
        node.handle_left_type = node.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, shape)
    col.objects.link(obj)
    obj.parent = parent
    obj.data.materials.append(material)
    obj["noclip"] = True
    return obj


def network_hardware(room, lamps):
    shell = color("Router Satin Black", "242734", rough=.48)
    dark = color("Router Vents", "0d101a", rough=.67)
    shelf = color("Router Shelf Sand", "aa8a6a", rough=.78)
    x, y, z = PORT
    solid("Router Wall Shelf", room, (.93, .36, .055), (1.28, 2.427, 1.385), shelf, bevel=.011)
    for i, bx in enumerate((.95, 1.61)):
        solid(f"Router Shelf Bracket {i}", room, (.034, .14, .15), (bx, 2.51, 1.28), shell, bevel=.005)
    solid("Router Chassis", room, (.68, .233, .145), (1.285, y + .130, z), shell, bevel=.026)
    box("Router Front Fascia", room, (.592, .025, .088), (1.28, y + .010, z), dark, bevel=.010)
    box("Router USB Jack", room, (.093, .014, .045), (x, y - .006, z), shell, bevel=.004)
    box("Router USB Opening", room, (.069, .006, .024), (x, y - .015, z), dark, bevel=.004)
    for i in range(5):
        box(f"Router Vent {i}", room, (.35, .015, .004), (1.24, 2.346 + .031 * i, z + .074), dark, bevel=.002)
    for i, ax in enumerate((.985, 1.58)):
        cyl(f"Router Aerial {i}", room, .025, .38, (ax, 2.495, 1.698), shell,
            verts=12, bevel=.009, rot=(0, .14 * (2 * i - 1), 0))
    idle = emit_mat("Router Idle Green", srgb("70ffad"), 2.1)
    active = emit_mat("Router Live Cyan", srgb("25defe"), 4.1)
    leds, live = [], []
    for i in range(3):
        cx = 1.035 + i * .065
        leds.append(box(f"Router Idle LED {i}", room, (.025, .006, .016), (cx, y - .007, z - .01), idle, bevel=.004))
        live.append(box(f"Router Cyan LED {i}", room, (.025, .006, .016), (cx, y - .014, z - .01), active, bevel=.004))
    plate = color("Power Outlet Ivory", "d9d5b7", rough=.65)
    box("Router Outlet Faceplate", room, (.148, .041, .197), (x - .13, 2.582, .253), plate, bevel=.008)
    for i, h in enumerate((.310, .214)):
        box(f"Router Receptacle {i}", room, (.103, .013, .071), (x - .13, 2.554, h), plate, bevel=.011)
        for j, side in enumerate((-.021, .021)):
            box(f"Router Outlet Slot {i} {j}", room, (.012, .005, .027), (x - .13 + side, 2.545, h), dark, bevel=.001)
    plug = empty("Router Power Plug", room, PLUGGED)
    box("Plug Adapter", room, (.093, .100, .082), (0, -.055, 0), shell, plug, bevel=.012)
    box("Plug Strain Relief", room, (.036, .064, .033), (0, -.120, -.010), dark, plug, bevel=.008)
    cable = wire(room, "Router Power Cable", (
        (1.57, 2.508, 1.482), (1.68, 2.44, 1.22), (1.70, 2.42, .30),
        (1.53, 2.29, .07), (1.37, 2.31, .113), (1.37, 2.386, .197),
    ), dark)
    wash = point(lamps, "Router Cyan Spill", (1.26, 2.07, 1.55), 0, (.12, .77, 1), .18)
    wash.data.use_shadow = False
    return dict(leds=leds, live=live, plug=plug, cable=cable, wash=wash)


def stairwell(hall, lamps):
    bpy.data.objects.remove(bpy.data.objects["HallEnd1"], do_unlink=True)
    stone = color("Stair Tread Stone", "757c7f", rough=.84)
    edge = color("Stair Nosing", "9eb7b8", rough=.63)
    wall = bpy.data.materials["MillerUpper"]
    railing = color("Stair Rail Teal", "346466", rough=.51, metal=.23)
    y = (-3.18 + HALL_SOUTH) / 2
    width = -3.18 - HALL_SOUTH
    for i in range(6):
        x = STEP_START + (i + .5) * TREAD
        z = -RISE * (i + 1)
        solid(f"Stair Tread {i + 1}", hall, (TREAD + .006, width, .18), (x, y, z - .09), stone, bevel=.004)
        box(f"Stair Nosing {i + 1}", hall, (.036, width - .08, .013), (x - TREAD / 2 + .024, y, z + .009), edge, bevel=.004)
    solid("Stair Landing", hall, (1.02, width, .12), (7.98, y, -.965), stone, bevel=0)
    for i, side in enumerate((HALL_SOUTH - .06, -3.12)):
        solid(f"Stairwell Side {i}", hall, (2.95, .12, 3.80), (7.02, side, .92), wall, bevel=0)
        wire(hall, f"Stair Handrail {i}", ((5.59, side + (.128 if i == 0 else -.128), .99),
             (7.48, side + (.128 if i == 0 else -.128), .12),
             (8.37, side + (.128 if i == 0 else -.128), .12)), railing, radius=.029)
    solid("Stairwell End", hall, (.12, width, 3.80), (8.49, y, .92), wall, bevel=0)
    box("Stairwell Ceiling", hall, (2.91, width, .08), (7.00, y, 2.86), bpy.data.materials["Ceiling"], bevel=0)
    ink = emit_mat("Stair Sign Copy", srgb("e1ffe9"), 1.4)
    box("Stair Sign", hall, (.72, .035, .24), (5.86, -3.201, 2.20), railing, bevel=.009)
    label(hall, "Stair Sign Text", "STAIRS", (5.86, -3.223, 2.20), .14, ink, rotation=(math.pi / 2, 0, 0))
    light(lamps, "Stairwell Cool Fill", (6.88, y, 2.63), (6.04, y, .64), 148, 2.17, (.67, .84, 1))


def build():
    room, hall, door, _, _, _ = double.build()
    lamps = bpy.data.collections["Lights"]
    trim_set(room)
    # Keep the dorm side fixed and give the passing actors room along the opposite wall.
    shift = HALL_SOUTH + 5.44
    for obj in hall.objects:
        if obj.name.startswith(("HallSouth", "HallTrimSouth")):
            obj.location.y += shift
        if obj.name.startswith(("MillerHallFloor", "MillerHallCeiling", "HallEnd")):
            obj.dimensions.y += -shift
            obj.location.y += shift / 2
    for obj in list(room.objects):
        if obj.name.startswith("DormPaper"):
            bpy.data.objects.remove(obj, do_unlink=True)
    for name, x, blanket, rotation in (("KC Loft", -2.71, "28394d", -math.pi / 2),
                                        ("Mir Loft", 2.72, "c48638", math.pi / 2)):
        bed = props.loft_bed(room, name, (x, .37, 0), rotation, srgb(blanket))
        for part in bed.children_recursive:
            if part.type == "MESH":
                part["solid"] = True
    desk = empty("Gaming Desk", room, (-1.14, 2.193, 0))
    metal = color("Gaming Desk Graphite", "263248", rough=.63)
    solid("Gaming Desk Top", room, (1.30, .58, .049), (0, 0, .735), metal, desk, bevel=.012)
    for dx in (-.59, .59):
        for dy in (-.24, .24):
            solid(f"Gaming Desk Leg {dx} {dy}", room, (.057, .057, .725), (dx, dy, .362), metal, desk, bevel=.006)
    box("Monitor Stand", room, (.29, .17, .024), (0, .063, .774), metal, desk, bevel=.007)
    box("Monitor Neck", room, (.083, .049, .17), (0, .087, .862), metal, desk, bevel=.006)
    box("Monitor Frame", room, (.74, .052, .45), (0, .08, 1.091), metal, desk, bevel=.021)
    box("Monitor Idle Screen", room, (.679, .011, .391), (0, .050, 1.097),
        emit_mat("Monitor Sleep Blue", srgb("253957"), .78), desk, bevel=.012)
    keyboard = color("Gaming Keyboard", "37344e", rough=.60)
    box("Keyboard Base", room, (.366, .140, .026), (-.04, -.152, .772), keyboard, desk, bevel=.006)
    for i in range(8):
        for j in range(3):
            box(f"Keyboard Key {i} {j}", room, (.037, .028, .008), (-.178 + .039 * i, -.185 + .034 * j, .788), keyboard, desk, bevel=.002)
    props.desk_lamp(room, "Gaming Lamp", (-1.63, 2.34, .764), glow=(.63, .58, 1))
    pizza = props.pizza_box(room, "Climax Pizza Box", PIZZA, rot=-.14)
    label(room, "Pizza Box Lettering", "PIZZA", (0, 0, .059), .105, color("Pizza Box Ink", "803c33"), pizza)
    carpet = color("Hall Runner Slate", "476072", rough=.96)
    box("Hall Runner", hall, (4.79, 1.05, .016), (1.99, -3.96, .006), carpet, bevel=.008)
    for y in (-4.43, -3.49):
        box(f"Runner Stripe {y}", hall, (4.65, .028, .006), (1.99, y, .016),
            color("Hall Runner Stripe", "a69b85", rough=.89), bevel=.004)
    stairwell(hall, lamps)
    hardware = network_hardware(room, lamps)
    bpy.data.objects["RoomKey"].data.energy = 176
    bpy.data.objects["RoomRearGlow"].data.color = (.52, .68, 1.)
    bpy.data.objects["RoomCoolFill"].data.energy = 106
    return room, hall, door, pizza, hardware


def smooth_materials():
    """Remove procedural grain while retaining the R6 clothes geometry and face decals."""
    for material in bpy.data.materials:
        if not material.use_nodes:
            continue
        nodes = material.node_tree.nodes
        shader = nodes.get("Principled BSDF")
        if not shader:
            continue
        for link in list(shader.inputs["Normal"].links):
            material.node_tree.links.remove(link)
        base = shader.inputs["Base Color"]
        if any(node.type == "TEX_NOISE" for node in nodes) and not any(node.type == "TEX_IMAGE" for node in nodes):
            for link in list(base.links):
                material.node_tree.links.remove(link)
            base.default_value = tuple(material.diffuse_color)
    for lamp in bpy.data.lights:
        if hasattr(lamp, "use_shadow_jitter"):
            lamp.use_shadow_jitter = False
    # The rectangular frames are part of the cast design. Keep the eyes clear through them.
    lens = bpy.data.materials["GlassesLens"].node_tree.nodes["Principled BSDF"]
    lens.inputs["Specular IOR Level"].default_value = 0
    lens.inputs["Alpha"].default_value = .025
