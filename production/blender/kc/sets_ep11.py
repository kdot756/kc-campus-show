"""Dress the existing Oakridge lecture hall for Rizz Bootcamp."""

import math

import bpy

from . import sets_ep09 as Q
from .rig import srgb
from .sets import floor_mat
from .sets_ep04 import color, solid
from .util import box, cyl, emit_mat, mat, sphere


LABEL = "02 Oakridge State campus quad"
DOOR_Y, DOOR_FLOOR = Q.DOOR_Y, Q.DOOR_FLOOR
POOL = (1.75, 1.95)
POOL_OUTER, POOL_INNER, WATER_Z = 1.98, 1.71, .321
CHLOE_BENCH = (-2.14, 4.11)
POOL_BENCH = (3.88, 2.83)
BOARD_REST = (3.594, 3.154, .547)
BAG_REST = (-2.44, 4.005, .892)
TABLE = (3.25, 5.70)
PILLAR = (-3.53, 6.42)
FLYER = (1.56, 4.43, .009)
STAIR_FRONTS = (6.55, 6.93, 7.31)


def floor(x, y):
    for width, front, height in ((2.56, 7.31, .42), (2.68, 6.93, .28), (2.80, 6.55, .14)):
        if abs(x) <= width and front <= y <= 8.71:
            return height
    if abs(x) <= 1.58 and DOOR_Y <= y:
        return DOOR_FLOOR
    return 0.


def stair_pitch(x, y):
    return min(.42, max(0., (y - 6.40) * .42 / .96)) if abs(x) < 2.56 else floor(x, y)


def ring(collection, name, profile, center, materials, divisions=32):
    vertices, faces = [], []
    count = len(profile)
    for i in range(divisions):
        angle = math.tau * i / divisions
        vertices.extend((center[0] + r * math.cos(angle), center[1] + r * math.sin(angle), z) for r, z, _ in profile)
    for i in range(divisions):
        first, next_first = i * count, ((i + 1) % divisions) * count
        for j in range(count):
            following = (j + 1) % count
            faces.append((first + j, next_first + j, next_first + following, first + following))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    for material in materials:
        mesh.materials.append(material)
    for i, poly in enumerate(mesh.polygons):
        poly.material_index = profile[i % count][2]
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj["solid"] = True
    return obj


def fountain(col, stone, trim, edge):
    blue = mat("Plaza water blue", srgb("4BA8CC"), rough=.21, metal=.10)
    ice = color("Fountain light aqua reflection", "95E4EA", rough=.23)
    azure = color("Fountain darker fountain reflection", "4BABC6", rough=.27)
    profile = ((1.69, .066, 2), (1.93, .066, 0), (POOL_OUTER, .133, 1), (POOL_OUTER - .03, .398, 1),
               (POOL_OUTER, .428, 0), (POOL_OUTER - .038, .488, 0), (POOL_INNER + .048, .488, 0),
               (POOL_INNER, .449, 2), (POOL_INNER, .103, 2))
    ring(col, "Octagonal fountain lower basin wall", profile, POOL, (trim, stone, edge), divisions=32)
    cyl("Pool water surface", col, POOL_INNER - .007, .033, (*POOL, WATER_Z - .0165), blue,
        verts=48, bevel=.007)["noclip"] = True
    foot = (POOL[0] - .24, POOL[1] - .61)
    for z, r, h, material in ((.33, .35, .135, edge), (.588, .235, .459, stone), (.892, .455, .15, trim),
                              (.984, .395, .030, blue), (1.11, .111, .260, stone)):
        cyl("Fountain upper pedestal and tray", col, r, h, (*foot, z), material,
            verts=20, bevel=.023 if h > .033 else .006)["solid"] = h > .04
    for i in range(20):
        a = i * math.tau / 20
        r = .96 + .40 * math.sin(i * 5.123)
        box("Shallow blue water glints", col, (.19 + .09 * math.sin(i), .051, .013),
            (POOL[0] + r * math.cos(a), POOL[1] + r * math.sin(a), WATER_Z + .008), ice if i % 3 == 0 else azure,
            bevel=.004, rot=(0, 0, a + math.pi / 2))["noclip"] = True
    for i in range(6):
        a = math.tau * i / 6
        for j in range(4):
            d = .19 + .085 * j
            z = .91 - j * .145
            box("Fountain falling aqua blocks", col, (.054, .048, .090), (foot[0] + math.cos(a) * d,
                foot[1] + math.sin(a) * d, z), ice if j % 2 else azure, bevel=.009, rot=(.16, 0, a))["noclip"] = True
    return blue, ice


def sign_up(col, stone):
    x, y = TABLE
    navy = color("Activities board blue", "275768", rough=.68)
    white = color("Club table white top", "E6E7DB", rough=.66)
    metal = color("Folding table tubular steel", "5F6469", rough=.31, metal=.41)
    tones = [color(f"Club paper {tone}", tone, rough=.89) for tone in ("B8E7E0", "F3AB69", "EFC55F", "DCB2DA", "F0F0E3")]
    solid("Club folding tabletop", col, (1.42, .63, .078), (x, y, .779), white, bevel=.022)
    box("Oakridge blue table banner", col, (1.18, .024, .36), (x, y - .319, .557), navy, bevel=.010)
    Q.text(col, "Club table banner lettering", "STUDENT CLUBS", (x, y - .338, .595), .142, white)
    for dx in (-.51, .51):
        for dy in (-.249, .249):
            cyl("Folding table leg", col, .032, .757, (x+dx, y+dy, .379), metal, verts=10)["solid"] = True
        box("Folding frame brace", col, (.062, .51, .044), (x + dx, y, .276), metal, bevel=.007)
    for i in range(4):
        bx, by = x - .46 + .276 * i, y + .045 * (i % 2)
        for j in range(4):
            box("Club flyer paper stack", col, (.205, .270, .009), (bx, by, .826 + .010 * j),
                tones[(i + j) % 5], bevel=.002, rot=(0, 0, .08 + .027 * j))
        for j in range(3):
            box("Club flyer printed lines", col, (.13 - .012*j, .006, .003),
                (bx + .007, by - .042 + j * .039, .868), navy, bevel=0, rot=(0, 0, .16))
    return tones


def build():
    col, doors = Q.quad()
    prefixes = ("Campus fountain", "Fountain cut", "Fountain highlight", "Fountain falling", "Fountain plaza stone",
                "Brick main walk", "Brick cross walk", "Walkway limestone edge")
    old_benches = [obj for obj in col.objects if obj.parent is None and obj.name.startswith("Wrought iron campus bench")]
    for obj in old_benches:
        for part in list(obj.children_recursive):
            bpy.data.objects.remove(part, do_unlink=True)
        bpy.data.objects.remove(obj, do_unlink=True)
    for obj in [obj for obj in col.objects if obj.name.startswith(prefixes)]:
        bpy.data.objects.remove(obj, do_unlink=True)
    limestone = color("Bootcamp pavilion limestone", "C6C7BA", rough=.89)
    cream = color("Bootcamp sunlit coping", "EEE5CE", rough=.68)
    gray = color("Bootcamp fountain ash underlay", "879CA2", rough=.67)
    grass = color("Lecture plaza hedge green", "507C46", rough=.95)
    tile = floor_mat("Lecture hall limestone plaza", srgb("ACABA1"), srgb("BEBBB1"), "tile")
    box("The Academic Lecture Hall plaza", col, (18.3, 10.92, .085), (0, 1.07, -.0425), tile, bevel=0)["noclip"] = True
    box("South paved walkway to campus gate", col, (5.87, 6.62, .071), (0, -7.69, -.0375), limestone, bevel=0)["noclip"] = True
    for dx in (-8.96, 8.96):
        box("Plaza pale edging", col, (.112, 10.44, .022), (dx, 1.10, .014), cream, bevel=.005)
    Q.bench(col, *CHLOE_BENCH, 0)
    Q.bench(col, *POOL_BENCH, -90)
    for lamp in [obj for obj in col.objects if obj.name.startswith("Lamppost 2 ")]:
        lamp.location.x = -8.32
        lamp.location.y = 5.72
    water = fountain(col, limestone, cream, gray)
    tones = sign_up(col, limestone)
    for side in (-1, 1):
        x, y = abs(PILLAR[0]) * side, PILLAR[1]
        solid("Lecture portico column footing", col, (1.12, 1.10, .15), (x, y, .075), gray, bevel=.033)
        cyl("Lecture portico fluted shaft", col, .465, 4.93, (x, y, 2.55), cream,
            r2=.407, verts=28, bevel=.020)["solid"] = True
        cyl("Lecture portico bell", col, .515, .16, (x, y, 5.004), limestone, verts=28, bevel=.015)
        box("Lecture portico capital", col, (1.14, .96, .22), (x, y, 5.16), cream, bevel=.041)
        for i in range(12):
            a = i * math.tau / 12
            box("Plaza column fluting", col, (.046, .033, 4.45),
                (x + .442 * math.cos(a), y + .442 * math.sin(a), 2.52), limestone,
                bevel=.009, rot=(0, 0, a + math.pi / 2))
    box("Lecture hall shaded portico", col, (8.62, 2.91, .33), (0, 7.10, 5.40), cream, bevel=.027)
    for i, (x, y, width, depth) in enumerate(((-6.4, 5.9, 3.04, .82), (6.82, 5.49, 3.46, .80),
                                               (-6.99, -.70, 2.8, .79), (7.25, -1.94, 2.8, .81))):
        box("Stone hedge planter", col, (width, depth, .285), (x, y, .14), limestone, bevel=.036)
        for j in range(5):
            box("Manicured box hedge", col, (width / 4.9, depth * .81, .55), (x + (j - 2) * width / 5.1, y, .498),
                grass, bevel=.115)
    cloud = bpy.data.materials.get("Peach sunrise clouds")
    cloud.node_tree.nodes["Emission"].inputs["Color"].default_value = (*srgb("EFF7FF"), 1)
    cloud.node_tree.nodes["Emission"].inputs["Strength"].default_value = .90
    sun = bpy.data.objects["Morning sun"]
    sun.data.energy, sun.data.color, sun.data.angle = 1.77, (1, .94, .81), math.radians(3.7)
    sun.rotation_euler = (math.radians(39), math.radians(-26), math.radians(-18))
    return col, doors, water, tones


def sky(scene):
    world = scene.world
    nodes, links = world.node_tree.nodes, world.node_tree.links
    axis = nodes.new("ShaderNodeSeparateXYZ")
    source = nodes.new("ShaderNodeTexCoord")
    links.new(source.outputs["Normal"], axis.inputs[0])
    up = nodes.new("ShaderNodeMath")
    up.operation = "MULTIPLY"
    up.inputs[1].default_value = -2.8
    links.new(axis.outputs["Z"], up.inputs[0])
    ramp = nodes.new("ShaderNodeValToRGB")
    colors = ramp.color_ramp.elements
    colors[0].color, colors[1].color = (*srgb("D6EEFA"), 1), (*srgb("3C92D8"), 1)
    colors.new(.36).color = (*srgb("8DCAE8"), 1)
    links.new(up.outputs[0], ramp.inputs[0])
    links.new(ramp.outputs[0], nodes["Background"].inputs["Color"])
    nodes["Background"].inputs["Strength"].default_value = .76
