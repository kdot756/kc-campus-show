"""Vending cabinets, the Snack Golem and the small props used in EP05."""
import math

import bpy
from mathutils import Vector

from .rig import torus
from .sets_ep04 import color, solid
from .util import box, cyl, emit_mat, empty, mat, sphere


def text(col, name, content, loc, size, material, parent=None):
    data = bpy.data.curves.new(name, "FONT")
    data.body = content
    data.align_x = 'CENTER'
    data.align_y = 'CENTER'
    data.size = size
    ob = bpy.data.objects.new(name, data)
    col.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler.x = math.pi / 2
    data.materials.append(material)
    return ob


def line_curve(col, name, coords, width, material, parent=None, resolution=1):
    data = bpy.data.curves.new(name, 'CURVE')
    data.dimensions = "3D"
    data.bevel_depth = width
    data.bevel_resolution = resolution
    points = data.splines.new('POLY').points
    points.add(len(coords)-1)
    for point, xyz in zip(points, coords):
        point.co = (*xyz, 1)
    ob = bpy.data.objects.new(name, data)
    col.objects.link(ob)
    ob.parent = parent
    data.materials.append(material)
    return ob


def soda(col, name, loc, parent=None, scale=1):
    root = empty(name, col, loc, parent)
    brown = color("RootBeerCan", "7f3421", metal=0.20, rough=0.32)
    ivory = color("RootBeerLabel", "ead8ab", rough=0.41)
    silver = color("CanSilveryEnds", "bbc9d5", metal=0.63, rough=0.28)
    cyl(name+"Body", col, 0.067, 0.202, (0, 0, 0), brown, root, verts=16, bevel=0.009)
    for direction in (-1, 1):
        cyl(name+f"Rim{direction}", col, 0.068, 0.014, (0, 0, direction*0.097), silver, root, verts=16, bevel=0.005)
    cyl(name+"Band", col, 0.0682, 0.057, (0, 0, 0.009), ivory, root, verts=16, bevel=0)
    box(name+"Tab", col, (0.029, 0.041, 0.005), (0.007, 0, 0.109), silver, root, bevel=0.002)
    text(col, name+"Type", "ROOT", (0, -0.070, 0.008), 0.028, brown, root)
    root.scale = (scale,)*3
    return root


def wrapper(col, name, parent, loc, hue, bun=False):
    root = empty(name, col, loc, parent)
    base = color(f"SnackWrap{hue}", hue, rough=0.52)
    white = color("SnackWrapPrint", "f2e8c8", rough=0.60)
    ink = color("HoneyPrint", "694026")
    if bun:
        box(name+"Pack", col, (0.24, 0.128, 0.175), (0, 0, 0), base, root, bevel=0.028)
        box(name+"Panel", col, (0.19, 0.008, 0.127), (0, -0.064, 0), white, root, bevel=0.003)
        text(col, name+"Top", "HONEY", (0, -0.069, 0.029), 0.045, ink, root)
        text(col, name+"Bottom", "BUN", (0, -0.069, -0.027), 0.045, ink, root)
    else:
        box(name+"Pack", col, (0.145, 0.082, 0.148), (0, 0, 0), base, root, bevel=0.023)
        box(name+"Label", col, (0.10, 0.004, 0.042), (0, -0.042, 0.005), white, root,
            bevel=0, rot=(0, 0.19, 0))
        for z in (-0.070, 0.070):
            box(name+f"Seal{z}", col, (0.139, 0.060, 0.010), (0, 0.012, z), base, root, bevel=0)
    return root


def vending(col, name, loc, drink=False):
    """Recessed display, payment panel, stock and one physical delivery tray."""
    source = empty(name, col, loc)
    core = empty(name+"Cabinet", col, (0, 0, 0), source)
    navy = color(name+"Shell", "215767" if drink else "28334d", metal=0.26, rough=0.37)
    rim = color(name+"Frame", "3b6874" if drink else "511c30", metal=0.28, rough=0.40)
    dark = color("VendingDark", "101826", rough=0.61)
    metal = color("VendingTrim", "b5becd", metal=0.46, rough=0.35)
    deck = color("VendingDeck", "384957", metal=0.24, rough=0.45)
    neutral = emit_mat(name+"Accent", (0.26, 0.83, 0.92) if drink else (1.0, 0.47, 0.09), 1.65)
    fascia = color(name+"Fascia", "213d53" if drink else "241b31", rough=0.36)
    for side in (-1, 1):
        solid(name+f"Side{side}", col, (0.09, 0.89, 1.99), (side*0.741, 0, 1.02), navy, core, bevel=0.029)
    solid(name+"Back", col, (1.46, 0.086, 1.89), (0, 0.395, 1.01), navy, core, bevel=0.014)
    solid(name+"Cap", col, (1.54, 0.94, 0.11), (0, 0, 2.00), navy, core, bevel=0.030)
    solid(name+"Base", col, (1.52, 0.91, 0.18), (0, 0, 0.11), rim, core, bevel=0.027)
    box(name+"BackInset", col, (1.40, 0.02, 1.65), (0, 0.337, 1.02), dark, core, bevel=0.008)
    box(name+"TopMarquee", col, (1.46, 0.06, 0.31), (0, -0.455, 1.813), fascia, core, bevel=0.025)
    box(name+"MarqueeEdge", col, (1.36, 0.025, 0.021), (0, -0.488, 1.693), neutral, core, bevel=0.006)
    brand = empty(name+"MarqueeType", col, (0, -0.491, 1.85), core)
    text(col, name+"Name", "DRINKS" if drink else "SNACKS", (0, 0, 0), 0.151, neutral, brand)
    for x in (-0.711, 0.305):
        box(name+f"GlassRail{x}", col, (0.037, 0.055, 1.006), (x, -0.424, 1.146),
            metal, core, bevel=0.011)
    for z in (0.677, 1.631):
        box(name+f"GlassTrack{z}", col, (1.045, 0.033, 0.041), (-0.204, -0.425, z), metal, core, bevel=0.008)
    glaze = mat("VendingGlass", (0.30, 0.59, 0.83), metal=0.04, rough=0.12, alpha=0.082)
    pane = box(name+"Glass", col, (0.984, 0.014, 0.915), (-0.202, -0.407, 1.158), glaze, core, bevel=0)
    pane["glass_display"] = True
    for row, z in enumerate((0.735, 1.012, 1.293)):
        box(name+f"Shelf{row}", col, (1.026, 0.57, 0.028), (-0.204, -0.100, z), deck, core, bevel=0.005)
        rail = neutral if row == 2 else metal
        box(name+f"PriceRail{row}", col, (1.024, 0.025, 0.025), (-0.204, -0.367, z-0.007), rail, core, bevel=0.003)
        for index, x in enumerate((-0.581, -0.334, -0.080, 0.174)):
            spiral_m = metal if not drink else deck
            if not drink:
                coords = []
                for i in range(49):
                    a = 2*math.pi*3*i/48
                    coords.append((x+0.082*math.cos(a), -0.299+0.46*i/48, z+0.091+0.066*math.sin(a)))
                line_curve(col, name+f"Coil{row}_{index}", coords, 0.009, spiral_m, core)
            for pos in (-0.227, 0.035):
                tag = name+f"Stock{row}_{index}_{pos}"
                if drink:
                    soda(col, tag, (x, pos, z+0.095), core, 0.81)
                else:
                    bun = row == 2 and index == 2 and pos < 0
                    hue = "d59b44" if bun else ("d3404f", "309aa2", "d67836", "769c57", "8052a0")[(row*2+index) % 5]
                    wrapper(col, tag, core, (x, pos, z+0.117), hue, bun)
    box(name+"Payment", col, (0.35, 0.077, 1.213), (0.515, -0.453, 1.034), fascia, core, bevel=0.016)
    box(name+"LCDRecess", col, (0.215, 0.017, 0.102), (0.515, -0.502, 1.463), dark, core, bevel=0.010)
    box(name+"LCD", col, (0.162, 0.018, 0.048), (0.515, -0.516, 1.468), neutral, core, bevel=0.005)
    for i in range(9):
        box(name+f"Pad{i}", col, (0.034, 0.016, 0.030), (0.454+0.061*(i % 3), -0.510, 1.348-0.055*(i//3)),
            metal if i != 8 else neutral, core, bevel=0.004)
    slots = {}
    for label, size, x, z in (("BillReader", (0.206,0.077), 0.512, 1.092),
                             ("CoinSlot", (0.114,0.044), 0.512, 0.951),
                             ("CoinReturn", (0.25,0.146), 0.512, 0.648)):
        box(name+label+"Surround", col, (size[0]+0.034, 0.045, size[1]+0.035), (x, -0.504, z), metal, core, bevel=0.012)
        box(name+label+"Inset", col, (size[0], 0.017, size[1]), (x, -0.530, z), dark, core, bevel=0.007)
        slots[label] = empty(name+label+"Point", col, (x, -0.554, z), core, 0.05)
    box(name+"ReturnLip", col, (0.275, 0.105, 0.039), (0.512, -0.550, 0.580), fascia, core, bevel=0.008)
    box(name+"TrayFace", col, (1.276, 0.05, 0.373), (-0.083, -0.438, 0.382), rim, core, bevel=0.020)
    box(name+"TrayShadow", col, (0.78, 0.02, 0.203), (-0.145, -0.473, 0.386), dark, core, bevel=0.016)
    box(name+"TrayLip", col, (0.82, 0.17, 0.035), (-0.145, -0.482, 0.275), metal, core, bevel=0.008)
    barrel = empty(name+"PickupBay", col, (-0.145, -0.568, 0.385), core, 0.05)
    dock = empty(name+"CableDock", col, (-0.57, 0.453, 0.22), core, 0.06)
    return dict(root=source, core=core, neutral=neutral, marquee=brand, barrel=barrel, dock=dock, slots=slots)


def golem(col, snack):
    core, root = snack["core"], snack["root"]
    alloy = color("GolemAlloy", "425067", metal=0.38, rough=0.36)
    dark = color("GolemJoint", "1c2538", metal=0.37, rough=0.44)
    armor = color("GolemArmor", "762438", metal=0.32, rough=0.37)
    rib = color("GolemHydraulic", "91a6b7", metal=0.62, rough=0.26)
    hot = emit_mat("GolemDisplayRed", (1, 0.055, 0.018), 3.8)
    dim = emit_mat("GolemEdgeRed", (1, 0.10, 0.04), 1.6)
    face = empty("GolemAlertFace", col, (0, -0.502, 1.84), core)
    for sx in (-1, 1):
        eye = empty(f"GolemEye{sx}", col, (sx*0.275, -0.010, 0.019), face)
        eye.rotation_euler.y = sx*0.26
        for i in range(4):
            box(f"GolemEye{sx}Cell{i}", col, (0.050, 0.016, 0.071+0.007*i), ((i-1.5)*0.055, 0, 0),
                hot, eye, bevel=0.004)
        box(f"GolemEye{sx}Brow", col, (0.246, 0.015, 0.027), (0, 0, 0.064), dim, eye, bevel=0.004)
    for i in range(6):
        box(f"GolemMouth{i}", col, (0.036, 0.014, 0.026+0.011*(i%2)), ((i-2.5)*0.043, -0.012, -0.079), dim, face, bevel=0.002)
    shoulders, elbows, legs = {}, {}, {}
    for sx in (-1, 1):
        shoulder = empty(f"GolemShoulder{sx}", col, (sx*0.825, 0.009, 1.49), core)
        cyl(f"GolemShoulderPin{sx}", col, 0.232, 0.25, (sx*0.07, 0, 0), rib, shoulder, axis="X", verts=12, bevel=0.016)
        solid(f"GolemPauldron{sx}", col, (0.48, 0.66, 0.52), (sx*0.272, 0, -0.058), armor, shoulder, bevel=0.052)
        box(f"GolemPauldronStrip{sx}", col, (0.29, 0.024, 0.073), (sx*0.283, -0.333, 0.030), dim, shoulder, bevel=0.009)
        elbow = empty(f"GolemElbow{sx}", col, (sx*0.37, -0.004, -0.284), shoulder)
        cyl(f"GolemElbowPin{sx}", col, 0.189, 0.34, (0, 0, -0.01), dark, elbow, axis="X", verts=12, bevel=0.014)
        solid(f"GolemForearm{sx}", col, (0.46, 0.54, 0.57), (sx*0.046, -0.068, -0.285), alloy, elbow, bevel=0.044)
        solid(f"GolemFist{sx}", col, (0.58, 0.65, 0.28), (sx*0.057, -0.110, -0.579), armor, elbow, bevel=0.034)
        for kn in range(3):
            box(f"GolemKnuckle{sx}_{kn}", col, (0.089, 0.037, 0.053),
                (sx*0.052+(kn-1)*0.139, -0.445, -0.564), rib, elbow, bevel=0.011)
        shoulders[sx], elbows[sx] = shoulder, elbow

        foot = empty(f"GolemLeg{sx}", col, (sx*0.473, -0.10, 0), root)
        solid(f"GolemFoot{sx}", col, (0.64, 0.83, 0.22), (0, -0.144, 0.108), armor, foot, bevel=0.029)
        solid(f"GolemShin{sx}", col, (0.42, 0.52, 0.46), (0, 0.037, 0.435), dark, foot, bevel=0.033)
        for dx in (-0.11, 0.11):
            cyl(f"GolemPiston{sx}_{dx}", col, 0.052, 0.50, (dx, -0.22, 0.46), rib, foot, verts=12, bevel=0.008)
        box(f"GolemFootMarker{sx}", col, (0.31, 0.025, 0.037), (0, -0.568, 0.125), dim, foot, bevel=0.006)
        legs[sx] = foot
    return dict(face=face, shoulders=shoulders, elbows=elbows, legs=legs)


def bill(col):
    root = empty("MirLastDollar", col)
    paper = color("DollarGreen", "b7d195", rough=0.84)
    ink = color("DollarInk", "456b50", rough=0.87)
    vertices = [(x, y, z) for x, z, y in ((-0.090,-0.039,0.006), (-0.091,0.038,-0.002),
                (-0.022,-0.042,-0.009), (-0.026,0.031,-0.002), (0.034,-0.039,0.005),
                (0.040,0.039,0.009), (0.091,-0.032,0.001), (0.085,0.036,-0.012))]
    geom = bpy.data.meshes.new("FoldedDollar")
    geom.from_pydata(vertices, [], [(0, 2, 3, 1), (2, 4, 5, 3), (4, 6, 7, 5)])
    geom.materials.append(paper)
    surface = bpy.data.objects.new("FoldedDollar", geom)
    col.objects.link(surface)
    surface.parent = root
    surface.modifiers.new("PaperEdge", "SOLIDIFY").thickness = 0.002
    for x, z, label in ((-0.062,0.010,"1"), (0.064,0.008,"1")):
        text(col, f"DollarInk{x}", label, (x,-0.014,z), 0.045, ink, root)
    box("DollarCenterSeal", col, (0.042,0.005,0.021), (0,-0.012,-0.005), ink, root, bevel=0.005)
    return root


def paperclip(col):
    points = [(-0.015,0,-0.063), (0.025,0,-0.063), (0.035,0,-0.044), (0.035,0,0.040),
              (0.014,0,0.061), (-0.018,0,0.061), (-0.035,0,0.043), (-0.035,0,-0.028),
              (-0.019,0,-0.041), (0.006,0,-0.041), (0.016,0,-0.030), (0.016,0,0.031)]
    return line_curve(col, "MirSilverPaperclip", points, 0.0056, color("PaperclipSteel", "c0cbd4", metal=0.53, rough=0.31))


def power(col, plug_loc):
    black = color("CordRubber", "151c24", rough=0.70)
    plate = color("PowerOutletPlate", "cdbca4", rough=0.61)
    brass = color("PlugProngs", "d3af73", rough=0.35, metal=0.61)
    box("WallServiceBox", col, (0.285,0.232,0.319), (plug_loc.x,plug_loc.y+0.245,plug_loc.z),
        color("OutletEnclosure", "6f777b", metal=0.46,rough=0.42), bevel=0.022)
    box("OutletPlate", col, (0.234,0.053,0.28), (plug_loc.x, plug_loc.y+0.146, plug_loc.z), plate, bevel=0.019)
    box("OutletFace", col, (0.164,0.027,0.213), (plug_loc.x, plug_loc.y+0.108, plug_loc.z),
        color("OutletShadow", "615c61"), bevel=0.010)
    for dx in (-0.027, 0.027):
        box(f"OutletSlot{dx}", col, (0.014,0.013,0.061), (plug_loc.x+dx,plug_loc.y+0.09,plug_loc.z),
            black, bevel=0)
    plug = empty("SnackMachinePlug", col, plug_loc)
    box("PlugHousing", col, (0.151,0.138,0.113), (0,0,0), black, plug, bevel=0.020)
    for x in (-0.027,0.027):
        box(f"PowerProng{x}", col, (0.015,0.057,0.043), (x,0.088,0), brass, plug, bevel=0.005)
    shape = [(plug_loc.x, plug_loc.y, plug_loc.z)]*9
    cable = line_curve(col, "SnackMachineHeavyCord", shape, 0.026, black, resolution=2)
    return plug, cable
