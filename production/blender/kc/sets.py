"""EP01 sets. ROOM (KC & Mir's double) centered at the origin; HALL (Miller Hall, 2nd floor) along X from 32 to 48;
VOID behind door 214 (x=40, north wall y=+1.4). Clean painted walls with trim (no dirt), hands-only clocks, no text."""
import math
import bpy
from mathutils import Vector
from .util import box, cyl, sphere, empty, mat, emit_mat, plane, coll, fabric
from . import props as P

HALL_X0, HALL_X1, HALL_Y = 32.0, 48.0, 1.4
DOOR214_X = 40.0
BASH_X = 41.35          # where KC breaks through the wall, right of door 214


def floor_mat(name, c1, c2, kind="planks"):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    if kind == "planks":
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.inputs["Scale"].default_value = 1.0
        br.inputs["Brick Width"].default_value = 1.2; br.inputs["Row Height"].default_value = 0.16
        br.inputs["Mortar Size"].default_value = 0.004; br.offset = 0.37
        br.inputs["Color1"].default_value = (*c1, 1); br.inputs["Color2"].default_value = (*c2, 1)
        br.inputs["Mortar"].default_value = (*[c * 0.5 for c in c1], 1)
        wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 3; wv.inputs["Distortion"].default_value = 8
        nt.links.new(mp.outputs[0], wv.inputs[0])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs["Factor"].default_value = 0.1
        nt.links.new(mp.outputs[0], br.inputs["Vector"])
        nt.links.new(br.outputs["Color"], mix.inputs[6]); nt.links.new(wv.outputs["Color"], mix.inputs[7])
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.35
    else:  # vinyl tiles
        ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 1.0
        mp.inputs["Scale"].default_value = (1 / 0.6, 1 / 0.6, 1)
        ck.inputs["Color1"].default_value = (*c1, 1); ck.inputs["Color2"].default_value = (*c2, 1)
        nt.links.new(mp.outputs[0], ck.inputs["Vector"]); nt.links.new(ck.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.25
    m.diffuse_color = (*c1, 1)
    return m


def paint(name, rgb):
    return fabric(name, rgb, "canvas", rough=0.85)


def area(col, name, loc, rot, energy, size, color=(1, 1, 1), shape='RECTANGLE', size_y=None):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.color = color; l.shape = shape
    l.size = size; l.size_y = size_y or size
    o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_euler = rot; col.objects.link(o)
    return o


def point(col, name, loc, energy, color=(1, 1, 1), radius=0.1):
    l = bpy.data.lights.new(name, 'POINT'); l.energy = energy; l.color = color; l.shadow_soft_size = radius
    o = bpy.data.objects.new(name, l); o.location = loc; col.objects.link(o)
    return o


# ===================================================================== ROOM
def build_room():
    c = coll("Set_Room")
    W, D, H = 4.4, 5.2, 2.7
    hw, hd = W / 2, D / 2
    wall = paint("RoomWall", (0.55, 0.62, 0.78))
    trim = mat("Trim", (0.95, 0.95, 0.93), rough=0.4)
    box("Room_Floor", c, (W, D, 0.1), (0, 0, -0.05), floor_mat("RoomFloor", (0.55, 0.36, 0.2), (0.47, 0.3, 0.17)), bevel=0)
    box("Room_Ceiling", c, (W, D, 0.1), (0, 0, H + 0.05), mat("Ceiling", (0.95, 0.95, 0.95)), bevel=0)
    box("Room_WallBack", c, (W, 0.12, H), (0, hd + 0.06, H / 2), wall, bevel=0)
    box("Room_WallL", c, (0.12, D, H), (-hw - 0.06, 0, H / 2), wall, bevel=0)
    box("Room_WallR", c, (0.12, D, H), (hw + 0.06, 0, H / 2), wall, bevel=0)
    # front wall with the room door at x=+1.3 (opening)
    dx = 1.3
    box("Room_WallF_L", c, (hw + dx - 0.55, 0.12, H), ((-hw + dx - 0.55) / 2, -hd - 0.06, H / 2), wall, bevel=0)
    box("Room_WallF_R", c, (hw - dx - 0.55, 0.12, H), ((hw + dx + 0.55) / 2, -hd - 0.06, H / 2), wall, bevel=0)
    box("Room_WallF_T", c, (1.1, 0.12, H - 2.15), (dx, -hd - 0.06, (H + 2.15) / 2), wall, bevel=0)
    rd, rpiv = P.door(c, "Room_Door", dx, -hd + 0.02, facing=1, color=(0.62, 0.42, 0.25), opening=True)
    for nm, sz, lc in (("B", (W, 0.03, 0.12), (0, hd - 0.015, 0.06)), ("L", (0.03, D, 0.12), (-hw + 0.015, 0, 0.06)),
                       ("R", (0.03, D, 0.12), (hw - 0.015, 0, 0.06))):
        box(f"Room_Base{nm}", c, sz, lc, trim, bevel=0)
        box(f"Room_Crown{nm}", c, (sz[0], sz[1], 0.07), (lc[0], lc[1], H - 0.035), trim, bevel=0)
    # furniture
    P.loft_bed(c, "LoftKC", (-hw + 0.55, 0.55, 0), rot=math.pi / 2, blanket=(0.12, 0.12, 0.14))
    P.loft_bed(c, "LoftMir", (hw - 0.55, 0.55, 0), rot=-math.pi / 2, blanket=(0.85, 0.6, 0.12))
    tv, scr = P.tv_set(c, "TV", (0.0, hd - 0.3, 0), rot=0)
    P.gaming_chair(c, "Chair", (0.0, 0.45, 0), rot=math.pi)  # KC sits facing the TV (+Y)
    box("Room_Rug", c, (2.2, 1.6, 0.012), (0, 0.6, 0.006), fabric("Rug", (0.75, 0.18, 0.22), "fuzz"), bevel=0)
    box("Room_RugBorder", c, (2.3, 1.7, 0.01), (0, 0.6, 0.004), fabric("RugBorder", (0.95, 0.85, 0.6), "fuzz"), bevel=0)
    P.side_table(c, "SideTable", (-0.75, 0.75, 0))
    P.duty_phone(c, "DutyPhone", None, (-0.75, 0.72, 0.5))
    P.pizza_box(c, "PizzaA", (-0.5, -0.35, 0), rot=0.3, open_=True)
    P.pizza_box(c, "PizzaB", (0.75, 1.35, 0), rot=-0.2)
    P.pizza_box(c, "PizzaB2", (0.75, 1.35, 0.05), rot=0.1)
    P.mini_fridge(c, "Fridge", (hw - 0.4, hd - 0.4, 0), rot=math.pi)
    P.window(c, "Window", (-1.15, hd - 0.02, 1.0), w=1.1, h=1.05)
    P.poster(c, "PosterA", (1.25, hd - 0.005, 1.6), "poster_a.png", rot=(math.pi / 2, 0, 0))
    P.poster(c, "PosterB", (-hw + 0.005, -1.2, 1.55), "poster_b.png", rot=(math.pi / 2, 0, math.pi / 2))
    P.poster(c, "PosterC", (hw - 0.005, -1.0, 1.55), "poster_c.png", rot=(math.pi / 2, 0, -math.pi / 2))
    P.string_lights(c, "Lights", (-hw + 0.1, hd - 0.08, 2.45), (hw - 0.1, hd - 0.08, 2.45), n=22, sag=0.18)
    P.desk_lamp(c, "LampKC", (-hw + 0.45, 0.0, 0.77))
    P.desk_lamp(c, "LampMir", (hw - 0.45, 1.0, 0.77), glow=(0.7, 0.85, 1))
    clock = empty("Clock", c, (0.0, -hd + 0.01, 2.15)); clock.rotation_euler.z = math.pi
    cyl("ClockFace", c, 0.16, 0.03, (0, 0, 0), mat("ClockFace", (0.97, 0.97, 0.95)), clock, axis='Y')
    torus_ring = cyl("ClockRim", c, 0.17, 0.035, (0, 0.002, 0), mat("ClockRim", (0.1, 0.1, 0.12)), clock, axis='Y')
    box("ClockHandH", c, (0.015, 0.01, 0.09), (0.02, -0.02, 0.035), mat("ClockHand", (0.05, 0.05, 0.05)), clock, bevel=0, rot=(0, math.radians(-60), 0))
    box("ClockHandM", c, (0.01, 0.01, 0.13), (0, -0.022, 0.06), mat("ClockHand", (0.05, 0.05, 0.05)), clock, bevel=0)
    # night lighting: TV glow, lamps, string lights, moonlight through the window, soft fill
    L = coll("Light_Room")
    area(L, "RoomTVGlow", (0, hd - 0.45, 1.0), (math.radians(90), 0, 0), 60, 1.0, (0.65, 0.45, 1.0), size_y=0.6)
    point(L, "RoomLampKC", (-hw + 0.45, -0.1, 1.1), 35, (1, 0.75, 0.45), 0.15)
    point(L, "RoomLampMir", (hw - 0.45, 0.9, 1.1), 25, (0.7, 0.85, 1), 0.15)
    area(L, "RoomMoon", (-1.15, hd - 0.3, 1.6), (math.radians(110), 0, 0), 40, 1.0, (0.55, 0.65, 1.0))
    area(L, "RoomFill", (0, -1.5, 2.6), (0, 0, 0), 110, 3.5, (0.8, 0.82, 1.0))
    area(L, "RoomStrings", (0, hd - 0.3, 2.3), (math.radians(120), 0, 0), 10, 4.0, (1, 0.6, 0.5), size_y=0.3)
    return dict(tv_screen=scr, room_door_pivot=rpiv)


# ===================================================================== HALL
def build_hall():
    c = coll("Set_Hall")
    H = 2.6
    y = HALL_Y
    L = HALL_X1 - HALL_X0
    xm = (HALL_X0 + HALL_X1) / 2
    upper = paint("HallUpper", (0.93, 0.89, 0.78))
    lower = paint("HallLower", (0.32, 0.52, 0.55))
    trim = mat("HallTrim", (0.96, 0.95, 0.92), rough=0.4)
    box("Hall_Floor", c, (L, 2 * y, 0.1), (xm, 0, -0.05), floor_mat("HallFloor", (0.86, 0.84, 0.78), (0.72, 0.7, 0.64), "tiles"), bevel=0)
    box("Hall_Ceiling", c, (L, 2 * y, 0.1), (xm, 0, H + 0.05), mat("HallCeil", (0.92, 0.92, 0.9)), bevel=0)
    # SOUTH wall (y = -1.4): solid, doors mounted flush
    for nm, z0, z1, m_ in (("Lo", 0, 1.0, lower), ("Up", 1.0, H, upper)):
        box(f"Hall_S{nm}", c, (L, 0.12, z1 - z0), (xm, -y - 0.06, (z0 + z1) / 2), m_, bevel=0)
    # NORTH wall (y = +1.4) in segments: real opening at door 214, separate panel where KC bashes through
    d0, d1 = DOOR214_X - 0.56, DOOR214_X + 0.56
    b0, b1 = d1, 42.3
    segs = [(HALL_X0, d0, "N1"), (b1, HALL_X1, "N3")]
    for x0, x1, nm in segs:
        for part_, z0, z1, m_ in (("Lo", 0, 1.0, lower), ("Up", 1.0, H, upper)):
            box(f"Hall_{nm}{part_}", c, (x1 - x0, 0.12, z1 - z0), ((x0 + x1) / 2, y + 0.06, (z0 + z1) / 2), m_, bevel=0)
    for part_, z0, z1, m_ in (("Lo", 2.15, H, upper),):
        box("Hall_N214Top", c, (d1 - d0, 0.12, z1 - z0), (DOOR214_X, y + 0.06, (z0 + z1) / 2), m_, bevel=0)
    # the bash panel: intact + broken (KC-shaped hole via boolean); visibility is swapped in the animation
    bash = coll("Set_Hall_Bash", c)
    intact = []
    for part_, z0, z1, m_ in (("Lo", 0, 1.0, lower), ("Up", 1.0, H, upper)):
        intact.append(box(f"Hall_Bash{part_}", bash, (b1 - b0, 0.12, z1 - z0), ((b0 + b1) / 2, y + 0.06, (z0 + z1) / 2), m_, bevel=0))
    broken = []
    cutter = empty("BashCutter", bash, (BASH_X, y + 0.06, 0))
    cut_parts = [((0.62, 0.6, 0.78), (0, 0, 1.0)), ((0.66, 0.6, 0.36), (0, 0, 1.6)), ((0.4, 0.6, 0.42), (0, 0, 1.98)),
                 ((0.62, 0.6, 0.6), (0, 0, 0.36)), ((0.28, 0.6, 0.22), (0.38, 0, 1.25)), ((0.28, 0.6, 0.22), (-0.38, 0, 1.35))]
    cutters = []
    for i, (sz, off) in enumerate(cut_parts):
        cb = box(f"BashCut{i}", bash, sz, off, None, cutter, bevel=0, rot=(0, 0.12 * (i % 3 - 1), 0))
        cb.hide_render = True; cb.display_type = 'WIRE'
        cutters.append(cb)
    for part_, z0, z1, m_ in (("Lo", 0, 1.0, lower), ("Up", 1.0, H, upper)):
        bp = box(f"Hall_Broken{part_}", bash, (b1 - b0, 0.12, z1 - z0), ((b0 + b1) / 2, y + 0.06, (z0 + z1) / 2), m_, bevel=0)
        for cb in cutters:
            md = bp.modifiers.new(f"Cut{cb.name}", 'BOOLEAN'); md.object = cb; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
        broken.append(bp)
    # jagged drywall edge chunks around the hole (on the broken version)
    import random
    rr = random.Random(11)
    for k in range(14):
        a = k / 14 * 2 * math.pi
        bx = box(f"Hall_Jag{k}", bash, (0.12, 0.13, 0.1), (BASH_X + math.cos(a) * 0.38, y + 0.06, 1.0 + math.sin(a) * 0.95),
                 mat("Drywall", (0.9, 0.88, 0.82), rough=0.95), None, bevel=0.01, rot=(rr.uniform(0, 1), rr.uniform(0, 1), rr.uniform(0, 1)))
        broken.append(bx)
    # trim (chair rail + baseboard) on both walls, skipping the door 214 opening and the bash panel
    for sy, ranges in ((-1, [(HALL_X0, HALL_X1)]), (1, [(HALL_X0, d0), (b1, HALL_X1)])):
        for x0, x1 in ranges:
            box(f"Hall_Rail{sy}{x0}", c, (x1 - x0, 0.04, 0.06), ((x0 + x1) / 2, sy * (y - 0.02), 1.0), trim, bevel=0)
            box(f"Hall_Baseb{sy}{x0}", c, (x1 - x0, 0.03, 0.13), ((x0 + x1) / 2, sy * (y - 0.015), 0.065), trim, bevel=0)
    for part_ in ("Rail", "Baseb"):
        zc, h_ = (1.0, 0.06) if part_ == "Rail" else (0.065, 0.13)
        o = box(f"Hall_Bash{part_}", bash, (b1 - b0, 0.04, h_), ((b0 + b1) / 2, y - 0.02, zc), trim, bevel=0)
        intact.append(o)
    # end walls: stairwell door at the east end (Wayne comes from there), window at the west end
    box("Hall_EndE", c, (0.12, 2 * y, H), (HALL_X1 + 0.06, 0, H / 2), upper, bevel=0)
    box("Hall_EndW", c, (0.12, 2 * y, H), (HALL_X0 - 0.06, 0, H / 2), upper, bevel=0)
    sd = empty("StairDoorRoot", c, (HALL_X1 - 0.01, 0, 0)); sd.rotation_euler.z = -math.pi / 2
    stair, stair_piv = P.door(c, "StairDoor", 0, 0, facing=-1, color=(0.2, 0.35, 0.55))
    stair.parent = sd
    P.window(c, "HallWindow", (HALL_X0 + 0.01, 0, 1.0), w=1.0, h=1.0, file="night_window.png", glow=1.2)
    bpy.data.objects["HallWindow"].rotation_euler.z = math.pi / 2
    # doors
    doors = {}
    for i, x in enumerate([34.0, 36.8, 43.6, 46.2]):
        doors[f"N{i}"] = P.door(c, f"HallDoorN{i}", x, y - 0.025, facing=-1, color=(0.55, 0.36, 0.2))
    for i, x in enumerate([33.6, 36.2, 39.4, 42.6, 45.4]):
        doors[f"S{i}"] = P.door(c, f"HallDoorS{i}", x, -y + 0.025, facing=1, color=(0.55, 0.36, 0.2))
    d214 = P.door(c, "Door214", DOOR214_X, y - 0.03, facing=-1, color=(0.58, 0.38, 0.22), opening=True)
    P.bulletin_board(c, "Bulletin", (38.2, y - 0.03, 1.55))
    P.bulletin_board(c, "Bulletin2", (41.0, -y + 0.03, 1.55), rot=math.pi)
    P.exit_sign(c, "Exit", (HALL_X1 - 0.6, 0, 2.45), rot=math.pi / 2)
    P.extinguisher(c, "Extinguisher", (44.9, y - 0.12, 0.9))
    cl = empty("HallClock", c, (37.6, -y + 0.02, 2.15)); cl.rotation_euler.z = math.pi
    cyl("HallClockFace", c, 0.15, 0.03, (0, 0, 0), mat("ClockFace", (0.97, 0.97, 0.95)), cl, axis='Y')
    cyl("HallClockRim", c, 0.16, 0.035, (0, 0.002, 0), mat("ClockRim", (0.1, 0.1, 0.12)), cl, axis='Y')
    box("HallClockH", c, (0.015, 0.01, 0.08), (-0.02, -0.02, 0.03), mat("ClockHand", (0.05, 0.05, 0.05)), cl, bevel=0, rot=(0, math.radians(50), 0))
    box("HallClockM", c, (0.01, 0.01, 0.12), (0, -0.022, -0.055), mat("ClockHand", (0.05, 0.05, 0.05)), cl, bevel=0)
    Lc = coll("Light_Hall")
    for k, x in enumerate([33.5, 36.5, 39.5, 42.5, 45.5]):
        P.ceiling_panel(c, f"HallPanel{k}", (x, 0, H - 0.02))
        area(Lc, f"HallLight{k}", (x, 0, H - 0.06), (0, 0, 0), 24, 1.2, (1, 0.97, 0.92), size_y=0.6)
    # portal (hidden until the zap) + void room behind door 214
    portal = plane("Portal", c, 0.95, 2.1, (DOOR214_X, y + 0.02, 1.05), P.portal_material())
    portal.scale = (1, 1, 1)
    v = coll("Set_Void")
    vx0, vx1 = 38.2, 43.2
    vm = emit_mat("VoidWall", (0.18, 0.02, 0.35), 1.4)
    box("Void_Back", v, (vx1 - vx0, 0.1, 3.4), ((vx0 + vx1) / 2, 5.2, 1.4), vm, bevel=0)
    box("Void_Floor", v, (vx1 - vx0, 3.8, 0.1), ((vx0 + vx1) / 2, 3.35, -0.35), emit_mat("VoidFloor", (0.08, 0.0, 0.18), 1.0), bevel=0)
    box("Void_Ceil", v, (vx1 - vx0, 3.8, 0.1), ((vx0 + vx1) / 2, 3.35, 3.0), vm, bevel=0)
    for sx, xx in ((-1, vx0), (1, vx1)):
        box(f"Void_Side{sx}", v, (0.1, 3.8, 3.4), (xx, 3.35, 1.4), vm, bevel=0)
    vb, blocks = P.floating_blocks(v, "VoidBlocks", ((vx0 + vx1) / 2, 1.6, 0), count=34, radius=2.2)
    point(coll("Light_Void"), "VoidGlow", (DOOR214_X, y + 0.4, 1.2), 0, (0.7, 0.2, 1.0), 0.5)
    return dict(door214=d214, portal=portal, bash_intact=intact, bash_broken=broken, stair_pivot=stair_piv,
                doors=doors, void_blocks=blocks)


def world_and_render(sc, fps=30):
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.fps = fps
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0.0
    ee = sc.eevee
    for attr, val in (("taa_render_samples", 24), ("use_shadows", True), ("use_raytracing", True),
                      ("fast_gi_method", 'GLOBAL_ILLUMINATION'), ("use_fast_gi", True)):
        if hasattr(ee, attr):
            try:
                setattr(ee, attr, val)
            except Exception:
                pass
    w = sc.world or bpy.data.worlds.new("World"); sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.3, 0.35, 0.5, 1)
    bg.inputs[1].default_value = 0.35
