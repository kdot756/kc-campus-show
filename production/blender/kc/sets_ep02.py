"""EP02 sets: Miller Hall LOUNGE (night, lights on) centered at the origin, a short HALLWAY stub behind the lounge door
(x 3.5..7), and MR. M'S OFFICE centered at x=30. Clean painted walls with trim. The window is NOT emissive-flashy:
moderate emission + no raytracing. Every solid surface gets obj["solid"]=True for the clipping audit; floors/rugs/glows
get obj["noclip"]=True."""
import math
import bpy
from .util import box, cyl, sphere, empty, mat, emit_mat, plane, coll, fabric
from . import props as P
from . import props_ep02 as Q
from .sets import floor_mat, paint, area, point

LW, LD, LH = 7.0, 6.0, 2.8            # lounge size
DOOR_Y = -1.5                          # lounge door on the right wall (x = +3.5)
OFF_X = 30.0


def mark(col, solid=True):
    for o in col.all_objects:
        if o.type == 'MESH':
            o["solid"] = solid


def noclip(*objs):
    for o in objs:
        for x in [o] + list(o.children_recursive):
            x["noclip"] = True


def build_lounge():
    c = coll("Set_Lounge")
    hw, hd = LW / 2, LD / 2
    wall = paint("LoungeWall", (0.86, 0.74, 0.55))
    lower = paint("LoungeLower", (0.55, 0.32, 0.25))
    trim = mat("LoungeTrim", (0.95, 0.94, 0.9), rough=0.4)
    fl = box("Lounge_Floor", c, (LW, LD, 0.1), (0, 0, -0.05), fabric("LoungeCarpet", (0.24, 0.3, 0.42), "fuzz"), bevel=0)
    ce = box("Lounge_Ceiling", c, (LW, LD, 0.1), (0, 0, LH + 0.05), mat("LoungeCeil", (0.93, 0.93, 0.9)), bevel=0)
    noclip(fl, ce)
    for nm, sz, lc in (("B", (LW, 0.12, LH), (0, hd + 0.06, LH / 2)), ("L", (0.12, LD, LH), (-hw - 0.06, 0, LH / 2)),
                       ("F", (LW, 0.12, LH), (0, -hd - 0.06, LH / 2))):
        box(f"Lounge_Wall{nm}", c, sz, lc, wall, bevel=0)
    # right wall with the door opening (to the hallway)
    y0, y1 = DOOR_Y - 0.82, DOOR_Y + 0.82          # 1.64 m opening
    box("Lounge_WallR_S", c, (0.12, y0 + hd, LH), (hw + 0.06, (-hd + y0) / 2, LH / 2), wall, bevel=0)
    box("Lounge_WallR_N", c, (0.12, hd - y1, LH), (hw + 0.06, (y1 + hd) / 2, LH / 2), wall, bevel=0)
    box("Lounge_WallR_T", c, (0.12, y1 - y0, LH - 2.15), (hw + 0.06, DOOR_Y, (LH + 2.15) / 2), wall, bevel=0)
    for nm, sz, lc in (("B", (LW, 0.03, 0.9), (0, hd - 0.015, 0.45)), ("L", (0.03, LD, 0.9), (-hw + 0.015, 0, 0.45))):
        box(f"Lounge_Wainscot{nm}", c, sz, lc, lower, bevel=0)
        box(f"Lounge_Rail{nm}", c, (sz[0], sz[1] + 0.02, 0.05), (lc[0], lc[1], 0.92), trim, bevel=0)
        box(f"Lounge_Crown{nm}", c, (sz[0], sz[1] + 0.02, 0.07), (lc[0], lc[1], LH - 0.035), trim, bevel=0)
    rd = empty("LoungeDoorRoot", c, (hw - 0.01, DOOR_Y, 0)); rd.rotation_euler.z = -math.pi / 2
    door_root, door_hinge = P.door(c, "LoungeDoor", 0, 0, facing=-1, color=(0.5, 0.33, 0.2), opening=True)
    door_root.parent = rd
    door_root.scale = (1.55, 1, 1)                     # 1.47 m slab to match the opening
    # hallway stub outside the door
    h = coll("Set_LoungeHall", c)
    hf = box("LHall_Floor", h, (3.5, 2.4, 0.1), (hw + 1.75, DOOR_Y, -0.05), floor_mat("HallFloor", (0.86, 0.84, 0.78), (0.72, 0.7, 0.64), "tiles"), bevel=0)
    noclip(hf)
    box("LHall_Ceil", h, (3.5, 2.4, 0.1), (hw + 1.75, DOOR_Y, 2.65), mat("HallCeil", (0.92, 0.92, 0.9)), bevel=0)
    for sy in (-1, 1):
        box(f"LHall_Wall{sy}", h, (3.5, 0.12, 2.6), (hw + 1.75, DOOR_Y + sy * 1.26, 1.3), paint("HallUpper", (0.93, 0.89, 0.78)), bevel=0)
    box("LHall_End", h, (0.12, 2.4, 2.6), (hw + 3.5, DOOR_Y, 1.3), paint("HallUpper", (0.93, 0.89, 0.78)), bevel=0)
    area(coll("Light_Lounge"), "LHallLight", (hw + 1.8, DOOR_Y, 2.55), (0, 0, 0), 60, 1.0, (1, 0.97, 0.92))
    # furniture (Codex's props_ep02)
    Q.kitchenette(c, "Kitchen", (-1.9, hd - 0.33, 0), 0, length=2.6)
    Q.broken_microwave(c, "DeadMicro", (-2.55, hd - 0.36, 0.90), 0)
    pp = Q.ping_pong_table(c, "PingPong", (0.2, 0.35, 0), 0)
    Q.couch(c, "CouchA", (-hw + 0.55, -0.4, 0), math.pi / 2, color=(0.45, 0.2, 0.18), seats=3)
    Q.couch(c, "CouchB", (0.4, -2.35, 0), math.pi, color=(0.25, 0.38, 0.3), seats=3)
    Q.armchair(c, "Armchair", (hw - 0.6, 0.9, 0), -math.pi / 2)
    Q.beanbag(c, "Beanbag", (2.5, 2.3, 0), 0)
    Q.floor_lamp(c, "FloorLamp", (hw - 0.35, 2.6, 0), 0)
    P.window(c, "LoungeWindow", (1.6, hd - 0.02, 1.0), w=1.4, h=1.1, file="night_window.png", glow=0.9)
    P.poster(c, "LPosterA", (-0.4, hd - 0.005, 1.7), "poster_b.png", rot=(math.pi / 2, 0, 0))
    P.poster(c, "LPosterB", (-hw + 0.005, 1.6, 1.6), "poster_c.png", rot=(math.pi / 2, 0, math.pi / 2))
    P.bulletin_board(c, "LBulletin", (-hw + 0.03, -1.9, 1.5), rot=-math.pi / 2)
    cl = empty("LoungeClock", c, (0.2, -hd + 0.01, 2.2)); cl.rotation_euler.z = math.pi
    cyl("LClockFace", c, 0.16, 0.03, (0, 0, 0), mat("ClockFace", (0.97, 0.97, 0.95)), cl, axis='Y')
    cyl("LClockRim", c, 0.17, 0.035, (0, 0.002, 0), mat("ClockRim", (0.1, 0.1, 0.12)), cl, axis='Y')
    box("LClockH", c, (0.015, 0.01, 0.09), (0.02, -0.02, 0.035), mat("ClockHand", (0.05, 0.05, 0.05)), cl, bevel=0, rot=(0, math.radians(-30), 0))
    box("LClockM", c, (0.01, 0.01, 0.13), (0, -0.022, -0.06), mat("ClockHand", (0.05, 0.05, 0.05)), cl, bevel=0)
    L = coll("Light_Lounge")
    for k, (x, y) in enumerate(((-1.6, -0.8), (1.6, -0.8), (-1.6, 1.6), (1.6, 1.6))):
        box(f"LPanel{k}", c, (1.0, 0.5, 0.03), (x, y, LH - 0.02), emit_mat("PanelLight", (1.0, 0.97, 0.9), 2.2), bevel=0)
        area(L, f"LoungeLight{k}", (x, y, LH - 0.06), (0, 0, 0), 55, 1.0, (1, 0.93, 0.82), size_y=0.5)
    point(L, "LampGlow", (hw - 0.35, 2.6, 1.6), 40, (1, 0.75, 0.45), 0.2)
    area(L, "LoungeFill", (0, -2.6, 2.3), (math.radians(60), 0, 0), 120, 4.0, (0.85, 0.88, 1.0))
    green = point(L, "GreenGlow", (0.2, 0.35, 1.3), 0, (0.3, 1.0, 0.35), 0.4)
    mark(c)
    return dict(door_hinge=door_hinge, pingpong=pp, top_z=pp.get("top_z", 0.76), green=green)


def build_office():
    c = coll("Set_Office")
    W, D, H = 4.6, 4.2, 2.7
    x0 = OFF_X
    wall = paint("OfficeWall", (0.78, 0.82, 0.78))
    trim = mat("OfficeTrim", (0.94, 0.94, 0.92), rough=0.4)
    fl = box("Office_Floor", c, (W, D, 0.1), (x0, 0, -0.05), floor_mat("OfficeFloor", (0.62, 0.6, 0.56), (0.55, 0.53, 0.5), "tiles"), bevel=0)
    ce = box("Office_Ceil", c, (W, D, 0.1), (x0, 0, H + 0.05), mat("OfficeCeil", (0.93, 0.93, 0.92)), bevel=0)
    noclip(fl, ce)
    for nm, sz, lc in (("B", (W, 0.12, H), (x0, D / 2 + 0.06, H / 2)), ("L", (0.12, D, H), (x0 - W / 2 - 0.06, 0, H / 2)),
                       ("R", (0.12, D, H), (x0 + W / 2 + 0.06, 0, H / 2)), ("F", (W, 0.12, H), (x0, -D / 2 - 0.06, H / 2))):
        box(f"Office_Wall{nm}", c, sz, lc, wall, bevel=0)
        box(f"Office_Base{nm}", c, (sz[0] - 0.02 if sz[0] > 1 else 0.03, sz[1] - 0.02 if sz[1] > 1 else 0.03, 0.12),
            (lc[0] - (0.0 if sz[0] > 1 else math.copysign(0.07, lc[0] - x0)), lc[1] - (0.0 if sz[1] > 1 else 0), 0.06), trim, bevel=0)
    Q.metal_desk(c, "Desk", (x0 - 0.5, 0.6, 0), 0)
    Q.office_chair(c, "OfficeChair", (x0 - 0.5, 1.25, 0), math.pi)
    for k in range(2):
        Q.filing_cabinet(c, f"Files{k}", (x0 - W / 2 + 0.35, -0.6 + k * 0.55, 0), -math.pi / 2)
    closet = Q.storage_closet(c, "Closet", (x0 + 1.45, D / 2 - 0.02, 0), 0)
    P.poster(c, "OfficePoster", (x0 - 0.5, D / 2 - 0.005, 1.7), "poster_a.png", rot=(math.pi / 2, 0, 0))
    L = coll("Light_Office")
    for k, x in enumerate((x0 - 1.0, x0 + 1.0)):
        box(f"OPanel{k}", c, (1.0, 0.5, 0.03), (x, 0, H - 0.02), emit_mat("PanelLight", (1.0, 0.97, 0.9), 2.2), bevel=0)
        area(L, f"OfficeLight{k}", (x, 0, H - 0.06), (0, 0, 0), 60, 1.0, (1, 0.98, 0.94), size_y=0.5)
    area(L, "OfficeFill", (x0, -1.8, 2.2), (math.radians(60), 0, 0), 80, 3.0, (0.9, 0.92, 1.0))
    mark(c)
    hinge = bpy.data.objects.get("Closet_DoorHinge")
    return dict(closet=closet, closet_hinge=hinge)
