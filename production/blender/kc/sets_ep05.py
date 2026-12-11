"""The Miller Hall basement vending alcove and the connected main corridor."""
import math

from . import props
from .rig import srgb
from .sets import floor_mat, paint, point
from .sets_ep04 import color, light, solid
from .util import box, coll, empty

LEFT, RIGHT = -5.55, 5.72
FRONT, BACK = -3.70, 3.54
HEIGHT = 3.68
HALL_Y, HALL_HALF = -1.20, 1.16
MACHINE = (0, 1.42, 0)
DRINKS = (2.87, 1.95, 0)
LOCKER_IMPACT = (4.90, 0.92, 1.28)
COLD_IMPACT = (LEFT+0.050, -1.73, 1.17)
ROOF_IMPACT = (2.64, -1.23, HEIGHT-0.027)


def wall_y(col, name, x0, x1, y, upper, lower, trim, inward):
    width, x = x1-x0, (x0+x1)/2
    for label, b, t, material in (("Base",0,1.08,lower), ("Top",1.08,HEIGHT,upper)):
        solid(name+label, col, (width,0.138,t-b), (x,y,(b+t)/2), material, bevel=0)
    for z in (0.086,1.08):
        box(name+f"Trim{z}", col, (width,0.023,0.057), (x,y+inward*0.073,z), trim, bevel=0.004)


def wall_x(col, name, y0, y1, x, upper, lower, trim, inward):
    width, y = y1-y0, (y0+y1)/2
    for label, b, t, material in (("Base",0,1.08,lower), ("Top",1.08,HEIGHT,upper)):
        solid(name+label, col, (0.138,width,t-b), (x,y,(b+t)/2), material, bevel=0)
    for z in (0.086,1.08):
        box(name+f"Trim{z}", col, (0.023,width,0.057), (x+inward*0.073,y,z), trim, bevel=0.004)


def lockers(col):
    union = empty("BasementLockers", col, (5.31,1.59,0))
    union.rotation_euler.z = -math.pi/2
    case = color("LockersBlueSteel", "475c6b", metal=0.21, rough=0.44)
    door = color("LockersPanels", "38505e", metal=0.12, rough=0.57)
    holes = color("LockersVents", "182a35")
    handle = color("LockersHardware", "b0b8be", metal=0.57)
    for i in range(3):
        x = (i-1)*0.68
        solid(f"LockerShell{i}", col, (0.67,0.51,2.16), (x,0.025,1.11), case, union, bevel=0.021)
        box(f"LockerDoor{i}", col, (0.612,0.052,2.07), (x,-0.247,1.12), door, union, bevel=0.015)
        for k in range(4):
            box(f"LockerVent{i}_{k}", col, (0.32,0.009,0.024), (x,-0.275,1.77+0.062*k), holes, union, bevel=0.003)
        box(f"LockerKnob{i}", col, (0.055,0.071,0.16), (x+0.19,-0.267,1.11), handle, union, bevel=0.012)
        box(f"LockerPlate{i}", col, (0.115,0.010,0.059), (x,-0.280,1.60), handle, union, bevel=0.004)
    return union


def build():
    alcove, hall = coll("Set_BasementVending"), coll("Set_MainHall")
    lighting = coll("Lighting")
    warm = paint("EP05WarmWall", srgb("c6baa3"))
    cool = paint("EP05VendingWall", srgb("8ca29f"))
    wainscot = paint("EP05Wainscot", srgb("517a7f"))
    trim = color("EP05Baseboards", "c5c3b1")
    ceiling = paint("EP05Ceiling", srgb("c5c2b1"))
    tile = floor_mat("EP05Tile", srgb("afa994"), srgb("7f8985"), "tiles")
    metal = color("PassageSteel", "78858c", metal=0.25, rough=0.49)
    sx, sy = RIGHT-LEFT, BACK-FRONT
    center = ((LEFT+RIGHT)/2,(FRONT+BACK)/2)
    box("AlcoveTileFloor", alcove, (sx,sy,0.084), (*center,-0.042), tile, bevel=0)
    box("AlcoveCeiling", alcove, (sx,sy,0.09), (*center,HEIGHT+0.045), ceiling, bevel=0)
    wall_y(alcove,"North",LEFT,RIGHT,BACK+0.069,cool,wainscot,trim,-1)
    wall_y(alcove,"South",LEFT,RIGHT,FRONT-0.069,warm,wainscot,trim,1)
    wall_x(alcove,"West",FRONT,BACK,LEFT-0.069,warm,wainscot,trim,1)
    door_low, door_high = HALL_Y-HALL_HALF,HALL_Y+HALL_HALF
    for i,(lo,hi) in enumerate(((FRONT,door_low),(door_high,BACK))):
        wall_x(alcove,f"PassageWall{i}",lo,hi,RIGHT+0.068,warm,wainscot,trim,-1)
    solid("PassageHeader", alcove, (0.19,door_high-door_low,HEIGHT-2.48),
          (RIGHT, HALL_Y, (HEIGHT+2.48)/2), warm, bevel=0)
    box("PassageTopTrim", alcove, (0.28,2.39,0.075), (RIGHT,HALL_Y,2.46), metal, bevel=0.014)
    for y in (door_low, door_high):
        box(f"PassageJamb{y}", alcove, (0.28,0.072,2.49), (RIGHT,y,1.24), metal, bevel=0.014)
    props.exit_sign(alcove, "BasementPassageLight", (RIGHT-0.14,HALL_Y,2.70), -math.pi/2)
    props.bulletin_board(alcove, "AlcoveNoticeboard", (-3.437,BACK-0.045,1.78))
    props.door(alcove, "UtilityDoor1", -4.78,BACK-0.095, facing=-1)
    lockers(alcove)

    hx1 = RIGHT+9.45
    hx = (RIGHT+hx1)/2
    box("MainHallTile", hall, (hx1-RIGHT,2*HALL_HALF,0.083), (hx,HALL_Y,-0.0415), tile, bevel=0)
    box("MainHallCeiling", hall, (hx1-RIGHT,2*HALL_HALF,0.09), (hx,HALL_Y,HEIGHT+0.045), ceiling, bevel=0)
    wall_y(hall,"MainNorth",RIGHT,hx1,door_high+0.069,warm,wainscot,trim,-1)
    wall_y(hall,"MainSouth",RIGHT,hx1,door_low-0.069,warm,wainscot,trim,1)
    wall_x(hall,"MainEnd",door_low,door_high,hx1+0.069,warm,wainscot,trim,-1)
    for i,x in enumerate((7.25,9.47,11.64,13.76)):
        props.door(hall, f"MainHallRoom{i}", x,door_high-0.07, facing=-1)
    props.bulletin_board(hall, "MainHallNotices", (10.52,door_high-0.03,1.61))
    for i,(x,y) in enumerate(((-3.65,-1.22),(0,-0.44),(3.65,-1.18),(7.22,HALL_Y),(10.55,HALL_Y),(13.68,HALL_Y))):
        fixture = alcove if i < 3 else hall
        box(f"FixtureHousing{i}", fixture, (1.59,0.46,0.071), (x,y,HEIGHT-0.049), metal, bevel=0.015)
        for j in (-1,1):
            props.ceiling_panel(fixture, f"TubePanel{i}_{j}", (x, y+0.123*j, HEIGHT-0.095)).scale.y = 0.27

    overhead = light(lighting,"AlcoveFluorescent",(-0.44,-0.10,3.49),(0.4,0.71,0.90),230,3.08,(0.76,0.88,1.0),shadows=True)
    light(lighting,"AlcoveFrontSoft",(-2.06,-2.90,2.65),(0.15,0.98,1.10),157,3.48,(0.84,0.93,1.0))
    light(lighting,"AlcoveRearCool",(0.32,3.24,2.78),(0.03,0.75,1.15),112,2.1,(0.34,0.65,1.0))
    light(lighting,"AlcoveEastWarm",(3.82,-2.46,2.61),(2.03,0.3,1.0),108,2.0,(1.0,0.74,0.49))
    light(lighting,"AlcoveWestWarm",(-4.28,0.04,3.18),(-2.81,-0.25,1.22),115,2.5,(1.0,0.86,0.73))
    light(lighting,"RoundLightA",(8.25,HALL_Y,3.44),(8.69,HALL_Y,1.06),175,2.43,(1.0,0.85,0.68),shadows=True)
    light(lighting,"RoundLightB",(11.62,HALL_Y,3.44),(10.45,HALL_Y,1.14),187,2.60,(0.82,0.93,1.0))
    hot = point(lighting,"SnackGolemBounce",(0.18,0.32,1.97),0,(1,0.07,0.05),0.64)
    zap = point(lighting,"SnackSlotZap",(0.58,0.53,1.08),0,(0.10,0.40,1.0),0.37)
    for bulb in (hot,zap):
        bulb.data.use_shadow=False
    for bulb in lighting.objects:
        if hasattr(bulb.data, "use_shadow_jitter"):
            bulb.data.use_shadow_jitter=False
    return dict(alcove=alcove, hall=hall, overhead=overhead, red=hot, zap=zap)
