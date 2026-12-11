"""EP03 sets: LOBBY / front desk at the origin (brick back wall, fire panel), STAIRWELL at x=30 (concrete, 5 m tall,
stairs up the east side, fire door to the lobby on the west wall, fire door to the HALLWAY stub on the south wall),
HALLWAY stub south of the stairwell. No windows (no flashing). Solids get ["solid"], floors/glows get ["noclip"]."""
import math
import bpy
from .util import box, cyl, empty, mat, emit_mat, plane, coll, fabric
from . import props as P
from . import props_ep03 as Q3
from .sets import floor_mat, paint, area, point
from .sets_ep02 import mark, noclip

SX = 30.0                      # stairwell origin x
S_X0, S_X1, S_Y0, S_Y1, S_H = SX - 2.5, SX + 3.5, -2.0, 5.0, 5.0
LOBBY_DOOR_Y = -0.4            # stairwell west wall door (to the lobby); hinge on its NORTH edge
HALL_DOOR_X = SX + 1.5         # stairwell south wall door (to the hallway)
EXT_X = SX - 0.9               # wall extinguisher on the south wall
FIRST_RISER_Y = S_Y1 - 4.6     # stair flight: 10 x 0.3 m steps then a 1.6 m landing against the north wall


def _solid_box(name, col, size, loc, m):
    return box(name, col, size, loc, m, bevel=0)


def build_lobby():
    c = coll("Set_Lobby")
    W, D, H = 7.0, 6.0, 3.0
    hw, hd = W / 2, D / 2
    wall = paint("LobbyWall", (0.82, 0.78, 0.68))
    brick = Q3.brick_wall_material()
    trim = mat("LobbyTrim", (0.35, 0.22, 0.14), rough=0.5)
    fl = box("Lobby_Floor", c, (W, D, 0.1), (0, 0, -0.05), floor_mat("LobbyFloor", (0.62, 0.55, 0.45), (0.5, 0.43, 0.35), "tiles"), bevel=0)
    ce = box("Lobby_Ceil", c, (W, D, 0.1), (0, 0, H + 0.05), mat("LobbyCeil", (0.92, 0.92, 0.9)), bevel=0)
    noclip(fl, ce)
    _solid_box("Lobby_WallB", c, (W, 0.12, H), (0, hd + 0.06, H / 2), brick)
    _solid_box("Lobby_WallL", c, (0.12, D, H), (-hw - 0.06, 0, H / 2), wall)
    _solid_box("Lobby_WallF", c, (W, 0.12, H), (0, -hd - 0.06, H / 2), wall)
    # east wall with the opening to the stairwell fire door (y 0, 1.6 m clear)
    _solid_box("Lobby_WallR_S", c, (0.12, hd - 0.82, H), (hw + 0.06, (-hd - 0.82) / 2, H / 2), wall)
    _solid_box("Lobby_WallR_N", c, (0.12, hd - 0.82, H), (hw + 0.06, (hd + 0.82) / 2, H / 2), wall)
    _solid_box("Lobby_WallR_T", c, (0.12, 1.64, H - 2.2), (hw + 0.06, 0, (H + 2.2) / 2), wall)
    for nm, sz, lc in (("L", (0.03, D, 0.12), (-hw + 0.015, 0, 0.06)), ("F", (W, 0.03, 0.12), (0, -hd + 0.015, 0.06))):
        box(f"Lobby_Base{nm}", c, sz, lc, trim, bevel=0)
    desk = Q3.front_desk(c, "Desk", (0.4, 1.95, 0), 0)
    Q3.fire_panel(c, "Panel", (2.6, hd - 0.02, 1.15), 0)
    Q3.mailboxes(c, "Mail", (-hw + 0.05, 1.3, 0), -math.pi / 2)
    Q3.lobby_chair(c, "LobbyChairA", (-2.4, -1.6, 0), math.pi / 4)
    Q3.lobby_chair(c, "LobbyChairB", (-1.4, -2.3, 0), math.pi / 8)
    Q3.potted_plant(c, "Plant", (-3.1, -2.6, 0), 0)
    P.bulletin_board(c, "LobbyBoard", (-1.6, hd - 0.03, 1.6))
    dr = empty("LobbyDoorRoot", c, (hw - 0.01, 0, 0)); dr.rotation_euler.z = -math.pi / 2
    ld = Q3.fire_door(c, "LobbyFireDoor", (0, 0, 0), 0, width=1.6)
    ld.parent = dr
    sl = Q3.strobe_light(c, "LobbyStrobe", (hw - 0.07, 1.4, 2.4), -math.pi / 2)
    L = coll("Light_Lobby")
    for k, (x, y) in enumerate(((-1.6, -1.0), (1.6, -1.0), (-1.6, 1.6), (1.6, 1.6))):
        box(f"LobbyPanel{k}", c, (1.0, 0.5, 0.03), (x, y, H - 0.02), emit_mat("PanelLight", (1.0, 0.97, 0.9), 1.6), bevel=0)
        area(L, f"LobbyLight{k}", (x, y, H - 0.06), (0, 0, 0), 40, 1.0, (1, 0.92, 0.8), size_y=0.5)
    area(L, "LobbyFill", (0, -2.5, 2.4), (math.radians(60), 0, 0), 110, 4.0, (0.85, 0.88, 1.0))
    red = point(L, "LobbyRed", (2.0, 0.5, 2.6), 0, (1, 0.08, 0.05), 0.3)
    mark(c)
    return dict(desk=desk, top_z=desk.get("top_z", 1.05), red=red, door_hinge=bpy.data.objects.get("LobbyFireDoor_DoorHinge"))


def build_stairwell():
    c = coll("Set_Stair")
    conc = Q3.concrete_material()
    paintw = paint("StairPaint", (0.78, 0.8, 0.78))
    fl = box("Stair_Floor", c, (S_X1 - S_X0, S_Y1 - S_Y0, 0.1), ((S_X0 + S_X1) / 2, (S_Y0 + S_Y1) / 2, -0.05), conc, bevel=0)
    ce = box("Stair_Ceil", c, (S_X1 - S_X0, S_Y1 - S_Y0, 0.1), ((S_X0 + S_X1) / 2, (S_Y0 + S_Y1) / 2, S_H + 0.05), conc, bevel=0)
    noclip(fl, ce)
    xm, ym = (S_X0 + S_X1) / 2, (S_Y0 + S_Y1) / 2
    _solid_box("Stair_WallN", c, (S_X1 - S_X0, 0.15, S_H), (xm, S_Y1 + 0.075, S_H / 2), paintw)
    _solid_box("Stair_WallE", c, (0.15, S_Y1 - S_Y0, S_H), (S_X1 + 0.075, ym, S_H / 2), paintw)
    # west wall with the lobby door opening, south wall with the hallway door opening
    for nm, y0, y1 in (("S", S_Y0, LOBBY_DOOR_Y - 0.82), ("N", LOBBY_DOOR_Y + 0.82, S_Y1)):
        _solid_box(f"Stair_WallW_{nm}", c, (0.15, y1 - y0, S_H), (S_X0 - 0.075, (y0 + y1) / 2, S_H / 2), paintw)
    _solid_box("Stair_WallW_T", c, (0.15, 1.64, S_H - 2.2), (S_X0 - 0.075, LOBBY_DOOR_Y, (S_H + 2.2) / 2), paintw)
    for nm, x0, x1 in (("W", S_X0, HALL_DOOR_X - 0.82), ("E", HALL_DOOR_X + 0.82, S_X1)):
        _solid_box(f"Stair_WallS_{nm}", c, (x1 - x0, 0.15, S_H), ((x0 + x1) / 2, S_Y0 - 0.075, S_H / 2), paintw)
    _solid_box("Stair_WallS_T", c, (1.64, 0.15, S_H - 2.2), (HALL_DOOR_X, S_Y0 - 0.075, (S_H + 2.2) / 2), paintw)
    # painted safety stripe at hand height
    stripe = mat("StairStripe", (0.85, 0.65, 0.1), rough=0.5)
    box("Stair_StripeN", c, (S_X1 - S_X0, 0.02, 0.12), (xm, S_Y1 - 0.01, 1.2), stripe, bevel=0)
    stairs = Q3.stair_flight(c, "Flight", (SX + 2.2, S_Y1 - 2.3, 0), 0, steps=10, rise=0.18, run=0.3, width=1.8)
    top = stairs.get("top_z", 1.8)
    # lobby door (west wall, swings INTO the stairwell toward +X... hinge handled by the caller)
    wr = empty("StairLobbyDoorRoot", c, (S_X0 + 0.01, LOBBY_DOOR_Y, 0)); wr.rotation_euler.z = -math.pi / 2   # hinge north, +angle swings into the stairwell
    sd = Q3.fire_door(c, "StairLobbyDoor", (0, 0, 0), 0, width=1.6); sd.parent = wr
    hr = empty("StairHallDoorRoot", c, (HALL_DOOR_X, S_Y0 + 0.01, 0)); hr.rotation_euler.z = math.pi
    hd_ = Q3.fire_door(c, "StairHallDoor", (0, 0, 0), 0, width=1.6); hd_.parent = hr
    ext = Q3.wall_extinguisher(c, "WallExt", (EXT_X, S_Y0 + 0.13, 0.6), math.pi)   # south wall, faces into the room
    Q3.poster_with_tape(c, "TapePoster", (SX + 0.1, S_Y0 + 0.02, 1.45), math.pi)
    st = [Q3.strobe_light(c, f"Strobe{k}", p, r) for k, (p, r) in enumerate((((S_X0 + 0.08, 2.5, 2.6), -math.pi / 2),
                                                                             ((S_X1 - 0.08, -1.0, 2.6), math.pi / 2),
                                                                             ((xm, S_Y1 - 0.08, 3.4), math.pi)))]
    # hallway stub beyond the south door
    h = coll("Set_StairHall", c)
    hf = box("SHall_Floor", h, (5.0, 2.6, 0.1), (HALL_DOOR_X, S_Y0 - 1.38, -0.05), floor_mat("HallFloor", (0.86, 0.84, 0.78), (0.72, 0.7, 0.64), "tiles"), bevel=0)
    noclip(hf)
    box("SHall_Ceil", h, (5.0, 2.6, 0.1), (HALL_DOOR_X, S_Y0 - 1.38, 2.65), mat("HallCeil", (0.92, 0.92, 0.9)), bevel=0)
    for sx in (-1, 1):
        box(f"SHall_Wall{sx}", h, (0.12, 2.6, 2.6), (HALL_DOOR_X + sx * 2.5, S_Y0 - 1.38, 1.3), paint("HallUpper", (0.93, 0.89, 0.78)), bevel=0)
    box("SHall_WallS", h, (5.0, 0.12, 2.6), (HALL_DOOR_X, S_Y0 - 2.7, 1.3), paint("HallUpper", (0.93, 0.89, 0.78)), bevel=0)
    L = coll("Light_Stair")
    area(L, "StairTop", (xm, ym, S_H - 0.1), (0, 0, 0), 160, 3.0, (1, 0.96, 0.9))
    area(L, "StairFill", (xm, S_Y0 + 0.4, 2.6), (math.radians(70), 0, 0), 120, 4.0, (0.85, 0.88, 1.0))
    area(L, "SHallLight", (HALL_DOOR_X, S_Y0 - 1.4, 2.55), (0, 0, 0), 60, 1.0, (1, 0.97, 0.92))
    reds = [point(L, f"StairRed{k}", p, 0, (1, 0.06, 0.04), 0.3) for k, p in enumerate(((S_X0 + 0.5, 2.5, 2.6), (S_X1 - 0.5, -1.0, 2.6)))]
    mark(c)
    return dict(stairs=stairs, top_z=top, ext=ext, reds=reds,
                lobby_hinge=bpy.data.objects.get("StairLobbyDoor_DoorHinge"),
                hall_hinge=bpy.data.objects.get("StairHallDoor_DoorHinge"))
