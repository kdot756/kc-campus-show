"""Miller Hall's double room and its adjoining corridor."""
import math
import random

from . import props, props_ep02
from .rig import srgb
from .sets import area, floor_mat, paint, point
from .util import box, coll, cyl, emit_mat, empty, fabric, mat, sphere


ROOM_X = 3.4
ROOM_BACK = 2.62
HALL_WALL = -3.18
ROOM_H = 2.82
DOOR_X = 0.35
DOOR_WIDTH = 1.72
TABLE = (0.0, -1.22, 0.89)
FUSION = (0.0, -0.06, 0.0)


def color(name, hex_color, **kwargs):
    return mat(name, srgb(hex_color), **kwargs)


def solid(name, col, size, loc, material, parent=None, **kwargs):
    ob = box(name, col, size, loc, material, parent, **kwargs)
    ob["solid"] = True
    return ob


def light(col, name, loc, target, energy, size, rgb, shadows=False):
    lamp = area(col, name, loc, (0, 0, 0), energy, size, rgb)
    from mathutils import Vector
    lamp.rotation_euler = (Vector(target) - lamp.location).to_track_quat('-Z', 'Y').to_euler()
    lamp.data.use_shadow = shadows
    return lamp


def bed(col, name, x, y, blanket, messy=False):
    base = empty(name, col, (x, y, 0))
    oak = props.wood("DoubleBedOak", srgb("a97a51"))
    linen = fabric("DormLinen", srgb("e8e3d5"), "knit")
    for side in (-1, 1):
        for end in (-1, 1):
            solid(f"{name}_Post{side}_{end}", col, (0.09, 0.09, 1.06 if end > 0 else 0.66),
                  (0.5 * side, 1.0 * end, 0.53 if end > 0 else 0.33), oak, base)
    solid(f"{name}_Frame", col, (1.13, 2.13, 0.23), (0, 0, 0.47), oak, base)
    solid(f"{name}_Headboard", col, (1.04, 0.086, 0.42), (0, 1.0, 0.82), oak, base)
    solid(f"{name}_Mattress", col, (1.04, 1.98, 0.16), (0, 0, 0.65), linen, base, bevel=0.04)
    solid(f"{name}_Pillow", col, (0.75, 0.38, 0.13), (0.04 if messy else 0, 0.67, 0.79),
          linen, base, bevel=0.05, rot=(0, 0, -0.22 if messy else 0))
    cloth = fabric(f"{name}_Blanket", srgb(blanket), "knit")
    solid(f"{name}_Cover", col, (0.98, 1.43, 0.061), (0, -0.16, 0.76), cloth, base,
          bevel=0.027, rot=(0, 0, 0.09 if messy else 0))
    box(f"{name}_Hem", col, (0.99, 0.10, 0.04), (0, 0.55, 0.78), cloth, base, bevel=0.012)
    if messy:
        box(f"{name}_Fold", col, (0.72, 0.45, 0.12), (0.11, -0.67, 0.81),
            cloth, base, bevel=0.047, rot=(0, 0, -0.32))


def can(col, name, parent, loc, rgb, tilt=0):
    body = cyl(name, col, 0.035, 0.116, loc, color("Can" + rgb, rgb), parent, verts=12,
               bevel=0.007, rot=(tilt, 0, 0))
    ring = color("CanAluminum", "bcc7d5", metal=0.68)
    for sign in (-1, 1):
        cyl(f"{name}_Rim{sign}", col, 0.033, 0.006, (0, 0, sign * 0.054), ring, body, verts=12)
    box(f"{name}_Pulltab", col, (0.016, 0.025, 0.004), (0, 0, 0.059), ring, body, bevel=0)
    return body


def fridge(col):
    root = empty("SharedMiniFridge", col, (0, 1.85, 0))
    shell = color("FridgeSteelBlue", "365370", metal=0.12, rough=0.32)
    trim = color("FridgeMoldedSeal", "192a3d")
    inside = color("FridgeInterior", "c4e6ed")
    for sx in (-1, 1):
        solid(f"FridgeSide{sx}", col, (0.065, 0.60, 0.93), (sx * 0.41, 0, 0.495), shell, root, bevel=0.02)
    for z in (0.06, 0.96):
        solid(f"FridgeCap{z}", col, (0.88, 0.60, 0.065), (0, 0, z), shell, root, bevel=0.019)
    solid("FridgeBack", col, (0.78, 0.05, 0.87), (0, 0.268, 0.51), inside, root)
    solid("FridgeShelf", col, (0.76, 0.52, 0.025), (0, -0.01, 0.61), inside, root, bevel=0)
    solid("FridgeFloor", col, (0.76, 0.53, 0.025), (0, -0.01, 0.105), inside, root, bevel=0)
    hinge = empty("FridgeHinge", col, (-0.43, -0.312, 0), root)
    hinge.rotation_euler.z = -1.66
    solid("FridgeDoor", col, (0.86, 0.062, 0.93), (0.43, -0.026, 0.5), shell, hinge, bevel=0.022)
    box("FridgeInnerDoor", col, (0.74, 0.024, 0.81), (0.43, 0.014, 0.5), inside, hinge, bevel=0.01)
    box("FridgeDoorHandle", col, (0.065, 0.086, 0.31), (0.75, -0.076, 0.65), trim, hinge, bevel=0.02)
    strip = box("FridgeInteriorLight", col, (0.62, 0.02, 0.036), (0, 0.221, 0.882),
                emit_mat("FridgeLightOn", (0.42, 0.83, 1.0), 4.2), root, bevel=0)
    lamp = point(col, "FridgeFill", (0, 1.63, 0.78), 7.0, (0.48, 0.82, 1.0), 0.2)
    for i, x in enumerate((-0.265, -0.13, 0.005, 0.14, 0.275)):
        can(col, f"FridgeEnergy{i}", root, (x, -0.08 + 0.035 * (i % 2), 0.68),
            ("b0244d", "2490bf", "adbd32")[i % 3])
    ranch = color("RanchPacket", "ede5b1")
    stripe = color("RanchPacketAccent", "41704f")
    for i in range(3):
        x, y, z = -0.14 + 0.12 * i, -0.12 + 0.07 * i, 0.13
        packet = box(f"FridgeRanch{i}", col, (0.10, 0.126, 0.019), (x, y, z), ranch, root,
                     bevel=0.008, rot=(0, 0, 0.27 * (i - 1)))
        box(f"FridgeRanchGreen{i}", col, (0.10, 0.022, 0.004), (0, -0.034, 0.011), stripe, packet, bevel=0)
    return strip, lamp


def contract(col, name, loc, parent=None, segment="whole"):
    root = empty(name, col, loc, parent)
    paper = color("ContractParchment", "f6bd69", emission=(1, 0.35, 0.09), strength=0.18)
    ink = color("ContractInk", "522b65")
    magic = emit_mat("ContractSeal", (0.54, 0.13, 1.0), 3.6)
    if segment == "whole":
        box(f"{name}_Sheet", col, (0.70, 0.43, 0.017), (0, 0, 0), paper, root, bevel=0.007)
        for x in (-0.35, 0.35):
            cyl(f"{name}_Curl{x}", col, 0.028, 0.44, (x, 0, 0.012), paper, root, verts=12, axis='Y')
        for i, z in enumerate((-0.09, -0.029, 0.032, 0.093)):
            for j in range(6):
                x = -0.234 + 0.082 * j
                box(f"{name}_Glyph{i}_{j}", col, (0.027 + (j % 2) * 0.012, 0.008, 0.004),
                    (x, z, 0.01), ink if i % 2 else magic, root, bevel=0, rot=(0, 0, 0.55 * ((i + j) % 3 - 1)))
        cyl(f"{name}_Wax", col, 0.042, 0.011, (0.24, -0.142, 0.014), magic, root, verts=14)
        return root

    side = -1 if segment == "left" else 1
    # One mesh for each torn side. Their center edges fit before KC pulls them apart.
    import bpy
    edge = [(0.008, -0.215), (-0.026, -0.12), (0.036, -0.045),
            (-0.011, 0.035), (0.032, 0.12), (-0.012, 0.215)]
    outline = [(-0.35, -0.215), *edge, (-0.35, 0.215)] if side < 0 else [(0.35, 0.215), *reversed(edge), (0.35, -0.215)]
    mesh = bpy.data.meshes.new(f"{name}_TornEdge")
    mesh.from_pydata([(x - side * 0.17, y, 0) for x, y in outline], [], [list(range(len(outline)))])
    mesh.materials.append(paper)
    page = bpy.data.objects.new(f"{name}_TornEdge", mesh)
    col.objects.link(page)
    page.parent = root
    page.modifiers.new("PaperThickness", "SOLIDIFY").thickness = 0.011
    for i, y in enumerate((-0.10, -0.04, 0.025, 0.087)):
        box(f"{name}_Ink{i}", col, (0.20, 0.009, 0.004), (0, y, 0.007), ink, root, bevel=0)
    return root


def decor(col):
    oak = props.wood("DormOiledOak", srgb("846348"))
    muted = color("DormCork", "ae8a61")
    for side in (-1, 1):
        x = side * 2.43
        box(f"DormPinboard{side}", col, (0.84, 0.06, 0.63), (x, 2.575, 1.93), oak, bevel=0.013)
        box(f"DormCork{side}", col, (0.76, 0.035, 0.54), (x, 2.535, 1.93), muted, bevel=0)
        for i in range(4):
            box(f"DormNote{side}_{i}", col, (0.12, 0.009, 0.14), (x - 0.24 + i * 0.14, 2.507, 1.94 + 0.05 * (-1)**i),
                color(f"Note{i}", ("e9e2c9", "d3be67", "a1bbab", "d29980")[i]), bevel=0,
                rot=(0, 0.17 * i * side, 0))
    for idx in range(3):
        box(f"NeatFoldedShirt{idx}", col, (0.38 - idx * 0.02, 0.31, 0.058),
            (-2.64, -1.37, 0.15 + idx * 0.058), color(f"FoldedShirt{idx}", ("abc3c4", "587088", "91ae98")[idx]),
            bevel=0.019)
    for i, x in enumerate((-2.80, -2.54)):
        box(f"BradSpareSneaker{i}", col, (0.17, 0.27, 0.13), (x, -0.54, 0.072),
            color("SpareSneaker", "d3d6d2"), bevel=0.024)
    props.pizza_box(col, "DormPizza", (2.58, -0.86, 0.018), -0.22, open_=True)
    rnd = random.Random(41)
    for i, (x, y) in enumerate(((2.29, -0.40), (2.76, -0.32), (2.47, -1.48), (2.95, -1.19))):
        c = can(col, f"CrushedCan{i}", None, (x, y, 0.036), ("b0244d", "2490bf", "adbd32")[i % 3], 1.57)
        c.rotation_euler.z = rnd.random() * 6.0
    for i in range(4):
        box(f"DormPaper{i}", col, (0.19, 0.12, 0.013), (2.75 + rnd.random() * 0.28, -1.65 + rnd.random() * 0.2, 0.019),
            color("CrumpledPaper", "d6cbb4"), bevel=0.003, rot=(0, 0.12, rnd.random() * 5.5))
    props_ep02.tool_bag(col, "MirBag", (2.55, -1.95, 0), -0.38)


def build():
    room, hall, lamps = coll("Set_Double"), coll("Set_Hall"), coll("Lights")
    wall = paint("DoubleWall", srgb("afbab4"))
    back = paint("DoubleBack", srgb("879e98"))
    ceil = paint("Ceiling", srgb("dcd6c8"))
    trim = color("DormTrim", "d5cfb8")
    oak = props.wood("DormDoorOak", srgb("a97c55"))
    metal = color("DormDoorBrass", "b48d53", rough=0.28, metal=0.65)
    W, D = ROOM_X * 2, ROOM_BACK - HALL_WALL
    room_center_y = (ROOM_BACK + HALL_WALL) / 2
    floor = floor_mat("DoubleVinyl", srgb("8a7764"), srgb("776553"), "planks")
    box("DoubleFloor", room, (W, D, 0.08), (0, room_center_y, -0.042), floor, bevel=0)
    box("DoubleCeiling", room, (W, D, 0.08), (0, room_center_y, ROOM_H + 0.04), ceil, bevel=0)
    solid("DoubleBackWall", room, (W, 0.12, ROOM_H), (0, ROOM_BACK + 0.06, ROOM_H / 2), back, bevel=0)
    box("DoubleBackBaseboard", room, (W, 0.032, 0.104), (0, ROOM_BACK - 0.016, 0.052), trim, bevel=0)
    for side in (-1, 1):
        solid(f"DoubleWall{side}", room, (0.12, D, ROOM_H), (side * (ROOM_X + 0.06), room_center_y, ROOM_H / 2), wall, bevel=0)
        box(f"DoubleBaseboard{side}", room, (0.031, D, 0.104), (side * (ROOM_X - 0.015), room_center_y, 0.052), trim, bevel=0)
    tape = color("RedRoommateTape", "e22e3d", rough=0.65)
    box("RoommateBoundary", room, (0.077, 4.97, 0.004), (0, -0.24, 0.008), tape, bevel=0)
    bed(room, "BradBed", -2.60, 1.22, "346282")
    bed(room, "ChadBed", 2.60, 1.22, "74334c", messy=True)
    decor(room)
    fridge_strip, fridge_light = fridge(room)

    tx, ty, tz = TABLE
    table_wood = props.wood("SigningTableWood", srgb("a8845f"))
    table_frame = color("SigningTableLegs", "3c454a", metal=0.25)
    desk = empty("SigningTable", room, (tx, ty, 0))
    solid("SigningTableTop", room, (1.20, 0.66, 0.052), (0, 0, tz - 0.026), table_wood, desk, bevel=0.022)
    for sx in (-1, 1):
        for sy in (-1, 1):
            solid(f"SigningTableLeg{sx}_{sy}", room, (0.05, 0.05, tz - 0.052),
                  (0.49 * sx, 0.245 * sy, (tz - 0.052) / 2), table_frame, desk, bevel=0.009)

    upper, lower = paint("MillerUpper", srgb("d8cdad")), paint("MillerLower", srgb("62898a"))
    corridor_y, half_span = -4.31, 5.6
    hall_floor = floor_mat("MillerFloor", srgb("a99d88"), srgb("7d8175"), "tiles")
    box("MillerHallFloor", hall, (half_span * 2, 2.26, 0.08), (0, corridor_y, -0.042), hall_floor, bevel=0)
    box("MillerHallCeiling", hall, (half_span * 2, 2.26, 0.08), (0, corridor_y, ROOM_H + 0.04), ceil, bevel=0)
    edge_a, edge_b = DOOR_X - DOOR_WIDTH / 2, DOOR_X + DOOR_WIDTH / 2
    for wname, xa, xb, y in (("South", -half_span, half_span, -5.50), ("West", -half_span, edge_a, HALL_WALL - 0.06),
                             ("East", edge_b, half_span, HALL_WALL - 0.06)):
        mid, span = (xa + xb) / 2, xb - xa
        for layer, bottom, top, m in (("Low", 0, 1.06, lower), ("Top", 1.06, ROOM_H, upper)):
            solid(f"Hall{wname}{layer}", hall, (span, 0.12, top - bottom), (mid, y, (top + bottom) / 2), m, bevel=0)
        for z in (0.07, 1.06):
            box(f"HallTrim{wname}{z}", hall, (span, 0.14, 0.06), (mid, y, z), trim, bevel=0)
    for sx in (-1, 1):
        box(f"HallEnd{sx}", hall, (0.08, 2.26, ROOM_H), (sx * half_span, corridor_y, ROOM_H / 2), upper, bevel=0)
    solid("DoorHeader", hall, (DOOR_WIDTH, 0.12, ROOM_H - 2.15), (DOOR_X, HALL_WALL - 0.06, (ROOM_H + 2.15) / 2), upper, bevel=0)
    for x in (edge_a, edge_b):
        box(f"RoomJamb{x}", hall, (0.067, 0.19, 2.23), (x, HALL_WALL - 0.055, 1.115), trim, bevel=0.011)
    box("RoomDoorHead", hall, (DOOR_WIDTH + 0.08, 0.19, 0.067), (DOOR_X, HALL_WALL - 0.055, 2.18), trim, bevel=0.011)
    hinge = empty("RoomDoorPivot", hall, (edge_b - 0.055, HALL_WALL - 0.06, 0.0))
    solid("RoomDoorLeaf", hall, (DOOR_WIDTH - 0.10, 0.065, 2.075), (-(DOOR_WIDTH - 0.10) / 2, 0, 1.061), oak, hinge, bevel=0.015)
    for side in (-1, 1):
        cyl(f"RoomDoorKnob{side}", hall, 0.039, 0.071, (-(DOOR_WIDTH - 0.23), side * 0.055, 0.98),
            metal, hinge, axis='Y', bevel=0.008)
    for i, x in enumerate((-4.72, -2.90, 2.18, 4.11)):
        props.door(hall, f"NeighborDoor{i}", x, HALL_WALL - 0.135, facing=-1)
    props.bulletin_board(hall, "HallBulletin", (-1.39, HALL_WALL - 0.138, 1.57))
    for i, x in enumerate((-3.85, -0.2, 3.7)):
        props.ceiling_panel(hall, f"HallFixture{i}", (x, corridor_y, ROOM_H - 0.051))
    light(lamps, "RoomKey", (-1.55, -1.20, 2.73), (0, 0.24, 1.0), 238, 3.0, (1, 0.89, 0.77), shadows=True)
    light(lamps, "RoomCoolFill", (2.65, -1.72, 2.52), (0, 0.5, 1.1), 78, 2.75, (0.74, 0.86, 1))
    light(lamps, "RoomRearGlow", (0.1, 2.30, 2.61), (0, 0.06, 0.8), 70, 2.1, (0.65, 0.82, 1))
    light(lamps, "HallPool", (0.03, -4.51, 2.73), (0.40, -3.9, 1.0), 178, 3.4, (1, 0.85, 0.68), shadows=True)
    light(lamps, "HallWest", (-3.25, -4.35, 2.70), (-2.1, -4.1, 1.1), 88, 2.5, (0.83, 0.9, 1))
    light(lamps, "HallEast", (3.82, -4.29, 2.70), (2.5, -4.2, 1.03), 90, 2.3, (0.83, 0.9, 1))
    return room, hall, hinge, fridge_strip, fridge_light, desk
