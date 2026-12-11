"""Props for EP01 (dorm room + Miller Hall hallway + portal). Real-life scale vs the ~1.6 m R6 cast.
Every function returns a root EMPTY at the prop's floor center; the prop's front faces -Y; no text, no logos."""
import math, os, random
import bpy
from .util import box, cyl, sphere, empty, mat, emit_mat, plane, coll, fabric

TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tex")


def img_mat(name, file, emission=0.0, rough=0.5):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.name = "Image"
    tx.image = bpy.data.images.load(os.path.join(TEX, file), check_existing=True)
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if emission:
        nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emission
    return m


def wood(name, rgb, scale=6.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.55
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = scale; wv.inputs["Distortion"].default_value = 3
    wv.inputs["Detail"].default_value = 3
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*[c * 0.88 for c in rgb], 1); ramp.color_ramp.elements[1].color = (*rgb, 1)
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    m.diffuse_color = (*rgb, 1)
    return m


# ---------------------------------------------------------------- dorm room
def loft_bed(col, name, loc, rot=0, blanket=(0.2, 0.3, 0.6)):
    r = empty(name, col, loc); r.rotation_euler.z = rot
    w = wood(f"LoftWood", (0.62, 0.42, 0.24))
    L, W, H = 2.0, 1.0, 1.55
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_Post{sx}{sy}", col, (0.07, 0.07, H + 0.35), (sx * (L / 2 - 0.035), sy * (W / 2 - 0.035), (H + 0.35) / 2), w, r)
    for sy in (-1, 1):
        box(f"{name}_Rail{sy}", col, (L, 0.05, 0.12), (0, sy * (W / 2 - 0.035), H + 0.25), w, r)
        box(f"{name}_Side{sy}", col, (L, 0.05, 0.1), (0, sy * (W / 2 - 0.035), H - 0.05), w, r)
    box(f"{name}_Deck", col, (L - 0.05, W - 0.05, 0.05), (0, 0, H - 0.05), w, r)
    box(f"{name}_Mattress", col, (L - 0.12, W - 0.12, 0.16), (0, 0, H + 0.06), mat("Mattress", (0.92, 0.92, 0.95)), r, bevel=0.04)
    box(f"{name}_Blanket", col, (L - 0.5, W - 0.08, 0.06), (0.2, 0, H + 0.16), fabric(f"{name}_Blanket", blanket, "fuzz"), r, bevel=0.03)
    box(f"{name}_Pillow", col, (0.32, W - 0.3, 0.1), (-L / 2 + 0.28, 0, H + 0.19), mat("Pillow", (0.97, 0.97, 0.99)), r, bevel=0.04)
    for k in range(5):  # ladder
        box(f"{name}_Rung{k}", col, (0.05, 0.45, 0.04), (L / 2 - 0.035, 0, 0.3 + k * 0.3), w, r, rot=(0, 0, 0))
    # desk under the loft
    dw = wood("DeskTop", (0.8, 0.65, 0.45))
    box(f"{name}_DeskTop", col, (1.3, 0.6, 0.04), (-0.25, -W / 2 + 0.32, 0.75), dw, r)
    box(f"{name}_Drawers", col, (0.4, 0.55, 0.72), (-0.72, -W / 2 + 0.32, 0.36), dw, r)
    for k in range(3):
        box(f"{name}_Knob{k}", col, (0.08, 0.02, 0.02), (-0.72, -W / 2 + 0.04, 0.15 + k * 0.22), mat("Knob", (0.2, 0.2, 0.22)), r, bevel=0)
    return r


def gaming_chair(col, name, loc, rot=0, color=(0.75, 0.08, 0.1)):
    r = empty(name, col, loc); r.rotation_euler.z = rot
    blk = mat("ChairBlack", (0.04, 0.04, 0.045), rough=0.4)
    red = fabric(f"{name}_Pad", color, "leather", rough=0.45)
    cyl(f"{name}_Stem", col, 0.03, 0.3, (0, 0, 0.2), mat("Chrome", (0.8, 0.8, 0.82), rough=0.2, metal=1), r)
    for k in range(5):
        a = k / 5 * 2 * math.pi
        box(f"{name}_Leg{k}", col, (0.3, 0.05, 0.04), (math.cos(a) * 0.15, math.sin(a) * 0.15, 0.06), blk, r, rot=(0, 0, a))
        sphere(f"{name}_Wheel{k}", col, 0.035, (math.cos(a) * 0.3, math.sin(a) * 0.3, 0.035), blk, r)
    box(f"{name}_Seat", col, (0.52, 0.5, 0.1), (0, 0, 0.42), red, r, bevel=0.03)
    box(f"{name}_Back", col, (0.5, 0.1, 0.75), (0, 0.27, 0.85), red, r, bevel=0.04)
    box(f"{name}_BackStripe", col, (0.16, 0.11, 0.7), (0, 0.27, 0.86), blk, r, bevel=0.02)
    return r


def tv_set(col, name, loc, rot=0):
    r = empty(name, col, loc); r.rotation_euler.z = rot
    w = wood("StandWood", (0.18, 0.18, 0.2), 3)
    box(f"{name}_Stand", col, (1.3, 0.42, 0.5), (0, 0, 0.25), w, r)
    box(f"{name}_Shelf", col, (1.22, 0.4, 0.02), (0, -0.01, 0.2), mat("ShelfDark", (0.06, 0.06, 0.07)), r, bevel=0)
    box(f"{name}_Console", col, (0.36, 0.28, 0.08), (-0.25, -0.02, 0.08 + 0.17), mat("ConsoleWhite", (0.92, 0.92, 0.94), rough=0.3), r, bevel=0.015)
    box(f"{name}_ConsoleLight", col, (0.25, 0.01, 0.01), (-0.25, -0.165, 0.28), emit_mat("ConsoleGlow", (0.3, 0.6, 1.0), 6), r, bevel=0)
    box(f"{name}_Foot", col, (0.3, 0.2, 0.03), (0, 0, 0.515), mat("TVBlack", (0.02, 0.02, 0.025), rough=0.3), r, bevel=0)
    box(f"{name}_Neck", col, (0.06, 0.04, 0.12), (0, 0.02, 0.58), mat("TVBlack", (0.02, 0.02, 0.025)), r, bevel=0)
    box(f"{name}_Frame", col, (1.12, 0.05, 0.66), (0, 0.02, 0.97), mat("TVBlack", (0.02, 0.02, 0.025)), r, bevel=0.01)
    scr = plane(f"{name}_Screen", col, 1.06, 0.6, (0, -0.007, 0.97), img_mat("TVScreen", "tv_boss.png", emission=2.2), r)
    return r, scr


def controller(col, name, parent, loc=(0, -0.06, 0.0)):
    r = empty(name, col, loc, parent, 0.05)
    blk = mat("PadBlack", (0.05, 0.05, 0.06), rough=0.35)
    box(f"{name}_Body", col, (0.16, 0.06, 0.035), (0, 0, 0), blk, r, bevel=0.012)
    for sx in (-1, 1):
        box(f"{name}_Grip{sx}", col, (0.05, 0.08, 0.035), (sx * 0.06, 0.03, -0.004), blk, r, bevel=0.015, rot=(0, 0, sx * 0.4))
    for k, c in enumerate([(1, 0.2, 0.2), (0.2, 0.9, 0.3), (0.2, 0.5, 1), (1, 0.85, 0.1)]):
        sphere(f"{name}_Btn{k}", col, 0.007, (0.04 + (k % 2) * 0.016, -0.01 + (k // 2) * 0.016, 0.02), emit_mat(f"Btn{k}", c, 1.5), r)
    return r


def pizza_box(col, name, loc, rot=0, open_=False):
    r = empty(name, col, loc); r.rotation_euler.z = rot
    card = mat("Cardboard", (0.72, 0.55, 0.36), rough=0.9)
    box(f"{name}_Base", col, (0.4, 0.4, 0.045), (0, 0, 0.0225), card, r, bevel=0.004)
    if open_:
        box(f"{name}_Lid", col, (0.4, 0.4, 0.01), (0, 0.2, 0.22), card, r, bevel=0.003, rot=(math.radians(80), 0, 0))
        cheese = mat("Cheese", (0.98, 0.72, 0.25), rough=0.5)
        for k in range(2):
            box(f"{name}_Slice{k}", col, (0.12, 0.16, 0.015), (-0.07 + k * 0.14, 0, 0.052), cheese, r, bevel=0.004, rot=(0, 0, 0.3 * k))
            sphere(f"{name}_Pep{k}", col, 0.02, (-0.07 + k * 0.14, 0.02, 0.06), mat("Pepperoni", (0.7, 0.12, 0.08)), r, scale=(1, 1, 0.3))
    else:
        box(f"{name}_Lid", col, (0.4, 0.4, 0.012), (0, 0, 0.05), card, r, bevel=0.003)
    return r


def window(col, name, loc, w=1.2, h=1.1, file="night_window.png", glow=1.6):
    r = empty(name, col, loc)
    frm = mat("WindowFrame", (0.95, 0.95, 0.95), rough=0.4)
    # sky picture sits 2.5 cm IN FRONT of the wall surface (it used to be exactly flush -> z-fighting = "flashing window")
    plane(f"{name}_View", col, w, h, (0, -0.005, h / 2), img_mat(f"{name}_ViewMat", file, emission=glow), r)
    for sx in (-1, 1):
        box(f"{name}_Side{sx}", col, (0.07, 0.1, h + 0.14), (sx * (w / 2 + 0.035), 0, h / 2), frm, r)
    for sz in (0, 1):
        box(f"{name}_Sill{sz}", col, (w + 0.2, 0.14 if sz == 0 else 0.1, 0.07), (0, -0.02 * (sz == 0), sz * (h + 0.035) - 0.035 * (sz == 0)), frm, r)
    box(f"{name}_Mullion", col, (0.04, 0.06, h), (0, 0, h / 2), frm, r)
    slat = mat("Blind", (0.96, 0.95, 0.9), rough=0.5)
    for k in range(7):  # blinds pulled up into a stack at the top
        box(f"{name}_Slat{k}", col, (w, 0.06, 0.012), (0, -0.05, h - 0.02 - k * 0.018), slat, r, bevel=0)
    return r


def poster(col, name, loc, file, w=0.6, h=0.84, rot=(math.pi / 2, 0, 0)):
    from mathutils import Euler, Vector
    n = Euler(rot).to_matrix() @ Vector((0, 0, 1))      # the way the poster faces
    loc = Vector(loc) + n * 0.012                         # keep it off the wall surface (no z-fighting)
    return plane(name, col, w, h, loc, img_mat(f"{name}_Mat", file), None, rot)


def string_lights(col, name, p0, p1, n=16, sag=0.15):
    r = empty(name, col, (0, 0, 0))
    cols = [(1, 0.75, 0.3), (1, 0.35, 0.5), (0.4, 0.8, 1), (0.6, 1, 0.5)]
    for i in range(n):
        t = i / (n - 1)
        x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t
        z = p0[2] + (p1[2] - p0[2]) * t - sag * math.sin(math.pi * t)
        sphere(f"{name}_B{i}", col, 0.025, (x, y, z), emit_mat(f"Bulb{i % 4}", cols[i % 4], 3), r, segs=8)
    return r


def mini_fridge(col, name, loc, rot=0):
    r = empty(name, col, loc); r.rotation_euler.z = rot
    box(f"{name}_Body", col, (0.5, 0.5, 0.85), (0, 0, 0.425), mat("FridgeWhite", (0.93, 0.93, 0.95), rough=0.3), r, bevel=0.025)
    box(f"{name}_Handle", col, (0.03, 0.03, 0.3), (0.2, -0.265, 0.6), mat("Chrome", (0.8, 0.8, 0.82), rough=0.2, metal=1), r, bevel=0)
    box(f"{name}_Line", col, (0.5, 0.505, 0.008), (0, 0, 0.62), mat("FridgeGap", (0.6, 0.6, 0.62)), r, bevel=0)
    return r


def desk_lamp(col, name, loc, glow=(1, 0.8, 0.5)):
    r = empty(name, col, loc)
    blk = mat("LampBody", (0.15, 0.35, 0.65), rough=0.4)
    cyl(f"{name}_Base", col, 0.08, 0.025, (0, 0, 0.0125), blk, r)
    box(f"{name}_Arm", col, (0.025, 0.025, 0.35), (0, 0, 0.18), blk, r, bevel=0, rot=(0.25, 0, 0))
    cyl(f"{name}_Shade", col, 0.09, 0.1, (0, -0.06, 0.36), blk, r, r2=0.04, rot=(0.6, 0, 0))
    sphere(f"{name}_Bulb", col, 0.035, (0, -0.09, 0.32), emit_mat("LampBulb", glow, 12), r)
    return r


def side_table(col, name, loc):
    r = empty(name, col, loc)
    box(f"{name}_Top", col, (0.45, 0.45, 0.5), (0, 0, 0.25), wood("CrateWood", (0.75, 0.55, 0.32), 8), r, bevel=0.01)
    return r


def duty_phone(col, name, parent=None, loc=(0, 0, 0)):
    r = empty(name, col, loc, parent, 0.05)
    box(f"{name}_Body", col, (0.065, 0.13, 0.022), (0, 0, 0.011), mat("DutyPhone", (0.1, 0.1, 0.12), rough=0.3), r, bevel=0.008)
    scr = box(f"{name}_Screen", col, (0.052, 0.09, 0.004), (0, -0.01, 0.0235), emit_mat("DutyScreen", (0.35, 0.85, 0.5), 0.2), r, bevel=0)
    r["screen"] = scr.name
    return r


def smartphone(col, name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    r = empty(name, col, loc, parent, 0.04); r.rotation_euler = rot
    box(f"{name}_Body", col, (0.075, 0.012, 0.15), (0, 0, 0), mat("PhoneBody", (0.08, 0.08, 0.1), rough=0.25), r, bevel=0.006)
    box(f"{name}_Screen", col, (0.066, 0.002, 0.136), (0, -0.0065, 0), emit_mat("PhoneScreen", (0.55, 0.2, 1.0), 1.5), r, bevel=0)
    return r


def notepad(col, name, parent=None, loc=(0, 0, 0)):
    r = empty(name, col, loc, parent, 0.04)
    box(f"{name}_Pad", col, (0.1, 0.012, 0.14), (0, 0, 0), mat("PadYellow", (0.98, 0.9, 0.45), rough=0.8), r, bevel=0.003)
    box(f"{name}_Ring", col, (0.1, 0.016, 0.012), (0, 0, 0.072), mat("Chrome", (0.8, 0.8, 0.82), rough=0.2, metal=1), r, bevel=0)
    return r


def cash(col, name, parent=None, loc=(0, 0, 0)):
    r = empty(name, col, loc, parent, 0.04)
    box(f"{name}_Bills", col, (0.15, 0.03, 0.07), (0, 0, 0), mat("Cash", (0.45, 0.72, 0.4), rough=0.7), r, bevel=0.004)
    return r


# ---------------------------------------------------------------- hallway
def door(col, name, x, y, facing=-1, color=(0.55, 0.35, 0.2), with_frame=True, opening=False):
    """Door on a wall at (x, y); facing=-1 means it faces -Y (north wall), +1 faces +Y (south wall).
    Returns (root, slab_pivot). The slab pivot hinges at the door's left edge (seen from the hall)."""
    r = empty(name, col, (x, y, 0)); r.rotation_euler.z = 0 if facing < 0 else math.pi
    frm = mat("DoorFrame", (0.93, 0.92, 0.88), rough=0.45)
    W, H = 0.95, 2.1
    if with_frame:
        for sx in (-1, 1):
            box(f"{name}_Jamb{sx}", col, (0.08, 0.2 if opening else 0.06, H + 0.08), (sx * (W / 2 + 0.04), -0.0, (H + 0.08) / 2), frm, r, bevel=0.01)
        box(f"{name}_Head", col, (W + 0.16, 0.2 if opening else 0.06, 0.08), (0, 0, H + 0.04), frm, r, bevel=0.01)
    piv = empty(f"{name}_Hinge", col, (-W / 2, -0.03, 0), r, 0.05)
    slab = box(f"{name}_Slab", col, (W - 0.02, 0.045, H - 0.01), (W / 2, 0, H / 2), wood(f"DoorWood{name[-1]}", color, 5), piv, bevel=0.008)
    for k in range(2):  # recessed panels
        box(f"{name}_Panel{k}", col, (W - 0.3, 0.05, 0.7), (W / 2, -0.004, 0.55 + k * 0.95), wood(f"DoorPanel{name[-1]}", tuple(c * 0.86 for c in color), 5), piv, bevel=0.01)
    box(f"{name}_Knob", col, (0.12, 0.05, 0.03), (W - 0.12, -0.04, 1.0), mat("Brass", (0.85, 0.65, 0.3), rough=0.25, metal=1), piv, bevel=0.008)
    rd = box(f"{name}_Reader", col, (0.07, 0.03, 0.12), (W - 0.1, -0.035, 1.22), mat("ReaderGray", (0.25, 0.26, 0.28), rough=0.4), piv, bevel=0.008)
    led = sphere(f"{name}_LED", col, 0.008, (W - 0.1, -0.052, 1.265), emit_mat(f"{name}_LEDMat", (1, 0.1, 0.1), 6), piv)
    box(f"{name}_Plate", col, (0.16, 0.012, 0.08), (W / 2, -0.03, 1.72), mat("PlateGold", (0.82, 0.7, 0.4), rough=0.3, metal=0.6), piv, bevel=0.003)
    return r, piv


def bulletin_board(col, name, loc, rot=0):
    r = empty(name, col, loc); r.rotation_euler.z = rot
    box(f"{name}_Cork", col, (1.2, 0.03, 0.8), (0, 0, 0), wood("Cork", (0.72, 0.52, 0.32), 30), r, bevel=0.004)
    box(f"{name}_Frame", col, (1.26, 0.025, 0.86), (0, 0.006, 0), wood("BoardFrame", (0.45, 0.28, 0.15), 5), r, bevel=0.006)
    rr = random.Random(7)
    pal = [(1, 0.95, 0.5), (0.6, 0.85, 1), (1, 0.6, 0.7), (0.7, 1, 0.7), (1, 1, 1), (1, 0.75, 0.4)]
    for k in range(9):
        c = pal[k % len(pal)]
        box(f"{name}_Paper{k}", col, (rr.uniform(0.16, 0.26), 0.005, rr.uniform(0.18, 0.3)),
            (-0.45 + (k % 5) * 0.22 + rr.uniform(-0.03, 0.03), -0.02, 0.17 - (k // 5) * 0.36 + rr.uniform(-0.04, 0.04)),
            mat(f"Paper{k % 6}", c, rough=0.8), r, bevel=0, rot=(0, rr.uniform(-0.12, 0.12), 0))
    return r


def exit_sign(col, name, loc, rot=0):
    r = empty(name, col, loc); r.rotation_euler.z = rot
    box(f"{name}_Box", col, (0.4, 0.08, 0.2), (0, 0, 0), mat("ExitWhite", (0.95, 0.95, 0.95)), r, bevel=0.01)
    g = emit_mat("ExitGreen", (0.1, 1, 0.3), 6)
    box(f"{name}_Bar", col, (0.2, 0.01, 0.04), (-0.02, -0.042, 0), g, r, bevel=0)
    box(f"{name}_HeadA", col, (0.1, 0.01, 0.035), (0.09, -0.042, 0.03), g, r, bevel=0, rot=(0, math.radians(-40), 0))
    box(f"{name}_HeadB", col, (0.1, 0.01, 0.035), (0.09, -0.042, -0.03), g, r, bevel=0, rot=(0, math.radians(40), 0))
    return r


def extinguisher(col, name, loc, rot=0):
    r = empty(name, col, loc); r.rotation_euler.z = rot
    red = mat("ExtRed", (0.85, 0.05, 0.05), rough=0.3)
    cyl(f"{name}_Tank", col, 0.08, 0.45, (0, 0, 0.23), red, r)
    sphere(f"{name}_Top", col, 0.08, (0, 0, 0.45), red, r, scale=(1, 1, 0.5))
    box(f"{name}_Valve", col, (0.05, 0.05, 0.08), (0, 0, 0.52), mat("ExtBlack", (0.05, 0.05, 0.05)), r, bevel=0.01)
    box(f"{name}_Bracket", col, (0.12, 0.02, 0.3), (0, 0.09, 0.25), mat("ExtBlack", (0.05, 0.05, 0.05)), r, bevel=0.005)
    return r


def ceiling_panel(col, name, loc):
    return box(name, col, (1.2, 0.6, 0.03), loc, emit_mat("PanelLight", (1.0, 0.97, 0.9), 2.2), bevel=0)


# ---------------------------------------------------------------- portal + void
def portal_material():
    m = bpy.data.materials.get("PortalSwirl")
    if m:
        return m
    m = bpy.data.materials.new("PortalSwirl"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ph = nt.nodes.new("ShaderNodeValue"); ph.name = "Phase"; ph.outputs[0].default_value = 0
    # swirl: rotate the generated coords around the center by an amount growing toward the middle
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["UV"], sep.inputs[0])
    cx = nt.nodes.new("ShaderNodeMath"); cx.operation = 'SUBTRACT'; cx.inputs[1].default_value = 0.5; nt.links.new(sep.outputs[0], cx.inputs[0])
    cy = nt.nodes.new("ShaderNodeMath"); cy.operation = 'SUBTRACT'; cy.inputs[1].default_value = 0.5; nt.links.new(sep.outputs[1], cy.inputs[0])
    comb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(cx.outputs[0], comb.inputs[0]); nt.links.new(cy.outputs[0], comb.inputs[1])
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; nt.links.new(comb.outputs[0], ln.inputs[0])
    ang = nt.nodes.new("ShaderNodeMath"); ang.operation = 'ARCTAN2'; nt.links.new(cy.outputs[0], ang.inputs[0]); nt.links.new(cx.outputs[0], ang.inputs[1])
    tw = nt.nodes.new("ShaderNodeMath"); tw.operation = 'MULTIPLY'; tw.inputs[1].default_value = 38; nt.links.new(ln.outputs["Value"], tw.inputs[0])
    arms = nt.nodes.new("ShaderNodeMath"); arms.operation = 'MULTIPLY'; arms.inputs[1].default_value = 3; nt.links.new(ang.outputs[0], arms.inputs[0])
    a2 = nt.nodes.new("ShaderNodeMath"); a2.operation = 'ADD'; nt.links.new(arms.outputs[0], a2.inputs[0]); nt.links.new(tw.outputs[0], a2.inputs[1])
    a3 = nt.nodes.new("ShaderNodeMath"); a3.operation = 'ADD'; nt.links.new(a2.outputs[0], a3.inputs[0]); nt.links.new(ph.outputs[0], a3.inputs[1])
    s1 = nt.nodes.new("ShaderNodeMath"); s1.operation = 'SINE'; nt.links.new(a3.outputs[0], s1.inputs[0])
    m4 = nt.nodes.new("ShaderNodeMath"); m4.operation = 'MULTIPLY'; m4.inputs[1].default_value = 2; nt.links.new(a3.outputs[0], m4.inputs[0])
    s2 = nt.nodes.new("ShaderNodeMath"); s2.operation = 'SINE'; nt.links.new(m4.outputs[0], s2.inputs[0])
    mix = nt.nodes.new("ShaderNodeMath"); mix.operation = 'ADD'; nt.links.new(s1.outputs[0], mix.inputs[0]); nt.links.new(s2.outputs[0], mix.inputs[1])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.25, (0.08, 0.0, 0.25, 1)
    e[1].position, e[1].color = 0.75, (0.85, 0.45, 1.0, 1)
    mid = ramp.color_ramp.elements.new(0.5); mid.color = (0.55, 0.05, 0.95, 1)
    norm = nt.nodes.new("ShaderNodeMapRange"); norm.inputs[1].default_value = -2; norm.inputs[2].default_value = 2
    nt.links.new(mix.outputs[0], norm.inputs[0]); nt.links.new(norm.outputs[0], ramp.inputs["Fac"])
    # brighter core
    core = nt.nodes.new("ShaderNodeMapRange"); core.inputs[1].default_value = 0.0; core.inputs[2].default_value = 0.45
    core.inputs[3].default_value = 6; core.inputs[4].default_value = 2.2
    nt.links.new(ln.outputs["Value"], core.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(ramp.outputs[0], em.inputs[0]); nt.links.new(core.outputs[0], em.inputs[1])
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def floating_blocks(col, name, center, count=26, radius=1.6, seed=3):
    rr = random.Random(seed)
    r = empty(name, col, center)
    cols = [(0.55, 0.1, 0.95), (0.85, 0.3, 1.0), (0.3, 0.1, 0.7), (1, 0.6, 1)]
    blocks = []
    for k in range(count):
        s = rr.uniform(0.08, 0.3)
        b = box(f"{name}_B{k}", col, (s, s, s), (rr.uniform(-radius, radius), rr.uniform(0.4, 2.6), rr.uniform(0.2, 2.6)),
                emit_mat(f"VoidBlock{k % 4}", cols[k % 4], rr.choice([1.5, 3, 6])), r, bevel=0.01,
                rot=(rr.uniform(0, 3), rr.uniform(0, 3), rr.uniform(0, 3)))
        blocks.append(b)
    return r, blocks
