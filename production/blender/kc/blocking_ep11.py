"""Block the lecture hall action, foot routes and fountain stunt."""

import json
import math
from pathlib import Path

import bpy
from mathutils import Vector

from . import anim as A, motion_ep09 as M, sets_ep11 as S
from .walk_ep11 import animate as walk

ROOT = Path(__file__).resolve().parents[3]
AUD = ROOT / "Audio" / "EP11"
DATA = json.loads((AUD / "timeline.json").read_text(encoding="utf-8"))
LINES = {int(row["id"][1:]): row for row in DATA["lines"]}
B = {name: A.t2f(value) for name, value in DATA["beats"].items()}
END = round(DATA["duration"] * A.FPS)
LOOK = M.gesture
CHLOE_SEAT = (-1.62, 4.155)
CHLOE_STAND = (-1.64, 3.22)
CHLOE_BAG = (-2.11, 3.25)
TERRY_WALL = (-3.53, 7.57)
TERRY_TALK = (-.91, 2.87)
TERRY_PAT = (-1.24, 5.61)
PACE_END = (-.37, 5.46)
BOARD_PLACE = (3.63, 4.21)
ROBOT_STOP = (-.53, 3.43)
MEET = (-1.87, 3.23)
PILLAR_HIDE = (-3.84, 7.53)
MAYA_MARK = (-.76, 5.75)
MAYA_BACK = (-1.48, 5.51)
MAYA_FAR = (-2.17, 5.22)
MIR_TALK = (1.01, 5.17)
SLIP_MARK = (1.58, 4.46)
POOL_SEAT = (2.23, 2.79)
POOL_REACH = (2.36, 2.62)
POOL_PULL = (1.63, 2.95)
KC_HELP = (.40, 4.58)
KC_TOP = (-.80, 7.53)
MIR_LAND = (1.90, 4.36)
CHLOE_EXIT_SHOT = B["chloe_walk"] + 15
MAYA_EXIT_SHOT = B["maya_walk"] + 5


def line(number, fraction=0.):
    row = LINES[number]
    return A.t2f(row["start"] + fraction * (row["end"] - row["start"]))


def show(obj, *windows):
    for frame in sorted({1, *(f for span in windows for f in span if f <= END)}):
        A.hide(obj, frame, not any(a <= frame < b for a, b in windows))


def matrix(scene, obj, frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    return obj.matrix_world.copy()


def aim_hand(scene, actor, side, frame, position, reach=9):
    arm = actor["Arm" + side]
    held = A.cur(arm, "rotation_euler", frame - reach)
    A.key(arm, "rotation_euler", frame - reach, held)
    matrix(scene, arm, frame)
    target = arm.parent.matrix_world.inverted() @ Vector(position) - arm.location
    turn = Vector((0., -.02, -.55)).rotation_difference(target)
    A.key(arm, "rotation_euler", frame, turn.to_euler("XYZ", arm.rotation_euler))


def place(actor, f, point, yaw, z=.010, **pose):
    A.place(actor, f, *point, yaw, z=z)
    for side in ("R", "L"):
        leg = actor["Leg" + side]
        A.key(leg, "location", f, (leg.location.x, 0., .60), "CONSTANT")
    A.pose(actor, f, interp="CONSTANT", **pose)


def flyer_fall(mir, slip, water, cutoff):
    yaw = math.degrees(A.cur(mir["Root"], "rotation_euler", slip - 8)[2])
    land_yaw = math.degrees(M.unwrap(math.radians(184), math.radians(yaw)))
    A.place(mir, slip - 11, *SLIP_MARK, yaw, z=.01, interp="BEZIER")
    LOOK(mir, slip - 4, Torso=(-18, 0, -5), Head=(-7, 3, 11), ArmL=(14, -21, -7), ArmR=(8, 18, 6))
    LOOK(mir, slip + 4, Torso=(-31, 0, -6), Head=(-20, 5, 7), ArmL=(-34, -30, 0), ArmR=(-25, 31, 0))
    start, land = Vector(SLIP_MARK), Vector(POOL_SEAT)
    for f in range(slip, min(cutoff, water + 8) + 1):
        t = min(1., (f - slip) / (water - slip))
        contact = min(1., max(0., (f - water) / 8))
        xy = start.lerp(land, M.ease(t))
        # Clear the stone lip before the hips and feet drop into the bowl.
        height = .01 + .93 * math.sin(math.pi * t) - .282 * t ** 4 - .017 * M.ease(contact)
        pitch = -63. * math.sin(math.pi * min(1., t / .87)) - 9. * M.ease(contact)
        leg = -88. * t**1.9
        angle = math.radians(yaw + (land_yaw - yaw) * M.ease(t))
        M.linear_keys(mir["Root"], f, location=(*xy, height), rotation_euler=(0.,0.,angle))
        M.linear_keys(mir["Torso"], f, rotation_euler=A.rad((pitch, 3.2 * math.sin(math.pi*t), 0.)))
        for i, side in enumerate(("R", "L")):
            ob = mir["Leg" + side]
            M.linear_keys(ob, f, location=(ob.location.x,0.,.60),
                          rotation_euler=A.rad((leg + (-1)**i * 10 * math.sin(math.pi*t),0.,0.)))
        if f >= slip + 5:
            for i, side in enumerate(("R", "L")):
                arm = mir["Arm"+side]
                M.linear_keys(arm, f, rotation_euler=A.rad((-29 - 87*math.sin(math.pi*t) + 9*contact,
                                                           (24+8*math.sin(math.pi*t))*(-1)**i,0.)))
    span = min(cutoff, water + 8)
    for ob in (mir["Root"], mir["Torso"], mir["LegR"], mir["LegL"], mir["ArmR"], mir["ArmL"]):
        M.set_span(ob, slip, span, ("location", "rotation_euler"))


def cold_open(cast):
    mir, terry, maya = (cast[k] for k in ("Mir", "Terry", "Maya"))
    place(mir, 1, SLIP_MARK, 172, Head=(4, 0, -14), ArmR=(-13, 12, 0), ArmL=(-18, -12, 3))
    place(terry, 1, (-.92, 3.14), 59, Head=(3, 7, 17), ArmR=(-16, 11, 0))
    place(maya, 1, (-1.16, 5.11), 68, Head=(5, 2, 16))
    walk(maya, B["cold_slip"] - 15, B["freeze"] - 4, ((-1.16, 5.11),(-2.28,5.17)), carry=("L",), swing=12)
    LOOK(terry, B["cold_slip"] + 12, ArmR=(-135, 37, -10), Head=(15, 4, 8))
    flyer_fall(mir, B["cold_slip"], B["cold_splash"], B["freeze"] - 1)
    LOOK(mir, B["freeze"] - 1, Head=(-5, 0, -18))
    # Re-use the actual stunt poses for the rewind.
    for actor in (mir, terry, maya):
        for part in ("Root", *A.PARTS):
            ob = actor[part]
            for path in ("location", "rotation_euler"):
                stop = B["freeze"] - 1
                A.key(ob, path, stop, A.cur(ob,path,stop), "CONSTANT")
                A.key(ob, path, B["rewind"]-1, A.cur(ob,path,stop), "CONSTANT")
                for f in range(B["rewind"],B["plaza"],2):
                    frac = (f-B["rewind"])/max(1,B["plaza"]-B["rewind"]-1)
                    A.key(ob,path,f,A.cur(ob,path,stop-(stop-1)*frac),"LINEAR")


def first_trial(scene, cast):
    mir, terry, chloe = (cast[k] for k in ("Mir", "Terry", "Chloe"))
    plaza = B["plaza"]
    start = (.08, 5.35)
    place(mir, plaza, start, -88, Head=(9, 0, 4), ArmR=(-24, 9, -2))
    place(terry, plaza, TERRY_WALL, 13, Torso=(-5, 0, -5), Head=(2, -5, 4))
    place(chloe, plaza, CHLOE_SEAT, 0, z=.129, LegR=(-85, 0, 0), LegL=(-85,0,0),
          Head=(6,0,-7), ArmR=(-17,7,0), ArmL=(-12,-9,0))
    walk(mir, plaza+6, line(2,.92), (start,(-1.39,5.38),(-1.21,5.93),(.19,5.84),(.59,5.40),PACE_END),
         carry=("R",), stride=.43, rounding=.29, swing=14)
    M.turn(mir, line(2,.92), line(3,.13), -126)
    LOOK(terry, line(3,.68), ArmL=(-72,-35,3), Head=(1,-4,11))
    LOOK(terry, line(3,.96), ArmL=(-5,-7,0), Head=(-3,0,-3))
    LOOK(mir, line(4,.28), ArmR=(-79,25,0), ArmL=(-23,-29,6), Head=(11,0,-14), Torso=(4,0,4))
    LOOK(mir, line(4,.58), ArmR=(-52,23,-4), Head=(-3,-7,14), ArmL=(-55,-32,-8))
    LOOK(mir, line(4,.92), ArmR=(-22,12,0), ArmL=(-7,-9,0), Head=(8,0,-3))
    LOOK(chloe, line(4,.78), Head=(-2,3,13))
    LOOK(terry,line(5)+7,ArmL=(-8,12,0))
    walk(terry, line(5,.11), line(6,.08), (TERRY_WALL,(-4.85,7.45),(-4.90,4.22),(-3.73,2.56),TERRY_TALK),
         stride=.48, rounding=.46, swing=17, end_yaw=178, carry=("L",))
    LOOK(terry, line(6,.31), ArmR=(-98,35,-10), Head=(-7,3,6))
    LOOK(terry, line(6,.68), ArmR=(-12,8,0), Head=(2,3,-8))
    LOOK(chloe, B["headphones"], ArmR=(-117,52,6), Head=(4,-6,12))
    LOOK(chloe, B["headphones"] + 14, duration=14, ArmR=(-18,10,0), Head=(-3,2,-7))
    LOOK(chloe, line(7,.25), Head=(-9,5,5), ArmL=(-48,-22,-6))

    walk(terry, B["phones"]+10, B["pat"]-11,
         (TERRY_TALK,(-1.49,2.40),(-3.69,2.45),(-3.73,5.19),TERRY_PAT), rounding=.35, stride=.49,
         swing=16, end_yaw=84)
    f = B["chloe_stand"]
    for off, y, root_z, pitch, tilt in ((0,CHLOE_SEAT[1],.129,-85,0),(11,3.93,.174,-72,14),
                                       (22,3.54,.16,-43,14),(32,CHLOE_STAND[1],.01,0,0)):
        A.place(chloe,f+off,CHLOE_STAND[0] if off else CHLOE_SEAT[0],y,0,z=root_z,interp="LINEAR")
        A.pose(chloe,f+off,LegR=(pitch,0,0),LegL=(pitch+min(8,off*.35) if off<32 else 0,0,0),
               Torso=(tilt,0,0),ArmR=(-12,10,0),ArmL=(-16,-9,0),interp="LINEAR")
    LOOK(chloe, f+47, ArmL=(-98,-26,9), Head=(-4,4,-13))
    LOOK(chloe, f+62, ArmL=(-13,-9,0))
    M.turn(chloe, line(8,.42), line(8,.60), -14)
    LOOK(chloe, line(8,.83), Head=(13,0,-17), Torso=(6,0,0))
    LOOK(chloe, line(9,.85), Head=(2,0,26), Torso=(0,0,0))

    LOOK(terry, B["pat"]-3, ArmL=(-80,-10,0), Head=(1,0,10))
    LOOK(terry, B["pat"]+6, duration=9, ArmL=(-77,0,0))
    LOOK(terry, B["pat"]+14, duration=8, ArmL=(-14,-9,0))
    LOOK(mir, B["pat"]+11, Head=(4,0,18))
    walk(mir, B["pat"]+17, B["board_down"]-15,
         (PACE_END,(.51,4.86),(2.00,4.58),(3.49,4.56),BOARD_PLACE), stride=.49, rounding=.34,
         carry=("R",),end_yaw=12)
    LOOK(mir, B["board_down"], duration=12, Torso=(44,0,-5), Head=(8,0,-9), ArmL=(28,-9,0))
    LOOK(mir, B["board_down"]+11, duration=11, Torso=(0,0,0), ArmR=(-9,6,0), Head=(-1,0,-11))
    walk(mir, B["board_down"]+14, line(10)-5,
         (BOARD_PLACE,(3.37,4.54),(1.24,4.64),(-.65,4.61),ROBOT_STOP), stride=.49, rounding=.29,
         robot=True, lift=.072, swing=18, end_yaw=-98)
    LOOK(mir, line(10,.43), Head=(0,0,-1), ArmR=(-8,8,0), ArmL=(-8,-8,0))
    LOOK(chloe, line(10,.54), Head=(8,2,-17))
    M.turn(chloe, line(9,.82), line(10,.20), 82)
    walk(chloe, line(11)+3, B["bag"]-9, (CHLOE_STAND,CHLOE_BAG), stride=.39, swing=10, end_yaw=184)
    LOOK(chloe, B["bag"]-2, Torso=(26,0,1), Head=(14,0,0))
    LOOK(chloe, B["chloe_walk"]-3, Torso=(0,0,0), Head=(-3,3,8))
    walk(chloe, B["chloe_walk"], B["chloe_out"]-1,
         (CHLOE_BAG,(-4.96,3.17),(-7.78,3.00),(-9.20,2.97)), stride=.50, carry=("L",),
         rounding=.37, lift=.085, swing=23, end_yaw=-90)
    LOOK(chloe, B["chloe_walk"]+22, Head=(3,0,31))

    walk(terry, line(11,.30), line(12,.80), (TERRY_PAT,(-3.66,5.12),(-3.68,3.25),MEET),
         stride=.45, rounding=.37, swing=15, end_yaw=87)
    M.turn(mir, line(12,.24), line(12,.51), -95)
    LOOK(mir, line(12,.32), ArmR=(-137,35,-6), ArmL=(-140,-31,9), Head=(-7,6,4))
    LOOK(mir, line(12,.89), ArmR=(-12,10,0), ArmL=(-13,-10,0), Head=(7,-4,-11))
    LOOK(terry, line(13,.15), ArmR=(-33,25,0), Head=(4,-5,-8))


def second_trial(cast, doors):
    mir, terry, maya = (cast[k] for k in ("Mir", "Terry", "Maya"))
    for hinge, angle in doors:
        A.door(hinge, B["maya_door"], line(16,.63), angle=angle, dur=19)
        A.door(hinge, B["class_door"], angle=angle, dur=20)
    walk(terry, B["ear_on"]+3, line(15)-5,
         (MEET,(-3.69,3.13),(-4.98,5.64),(-4.85,7.34),PILLAR_HIDE), stride=.53, swing=14,
         rounding=.26,end_yaw=18)
    LOOK(terry,line(15,.19),ArmR=(-95,36,5),Head=(9,-9,5),Torso=(6,0,1))
    LOOK(terry,line(15,.84),ArmR=(-62,25,5),Head=(4,2,-12),Torso=(3,0,-3))
    LOOK(terry,line(18,.29),ArmR=(-105,31,1),ArmL=(-68,-26,8),Head=(-5,3,13))
    LOOK(terry,line(18,.72),ArmR=(-59,26,-3),ArmL=(-113,-29,10),Head=(1,-5,-5))
    LOOK(terry,line(19,.86),ArmR=(-62,22,11),ArmL=(-7,-9,0),Head=(8,7,-3))
    LOOK(terry,line(21,.45),ArmR=(-124,47,-16),Head=(12,2,-15))
    LOOK(terry,line(21,.95),ArmR=(-28,19,4),Head=(7,0,6))
    foyer = (.23,9.58)
    place(maya,B["maya_in"],foyer,0,z=S.DOOR_FLOOR+.01,Head=(4,0,-8),ArmL=(-26,-11,0))
    walk(maya,B["maya_in"]+1,line(15,.55),(foyer,(.24,7.25),(.03,6.20),MAYA_MARK),ground=S.floor,
         base=S.stair_pitch,stairs=S.STAIR_FRONTS,carry=("L",),stride=.353,swing=13,rounding=.31,lift=.115,end_yaw=43)
    LOOK(maya,line(16,.57),Head=(11,4,13),ArmR=(-13,15,3))
    LOOK(maya,B["recognize"],ArmR=(-77,28,5),Head=(7,-8,12),Torso=(-6,0,2))
    walk(maya,line(17,.42),line(17,.75),(MAYA_MARK,MAYA_BACK),carry=("L","R"),rounding=.14,
         stride=.39,first_yaw=77,end_yaw=71,backward=True)
    LOOK(maya,line(17,.91),ArmR=(-24,12,2),Head=(8,3,10),Torso=(0,0,0))
    walk(maya,line(20,.25),line(20,.61),(MAYA_BACK,MAYA_FAR),carry=("L",),stride=.39,first_yaw=78,end_yaw=103,
         backward=True)
    LOOK(maya,line(20,.82),ArmR=(-48,29,4),Head=(5,0,8))
    LOOK(maya,line(22,.54),ArmR=(-13,9,0),Head=(10,4,15))
    LOOK(maya,B["splash"]+10,ArmR=(-78,26,-4),Head=(-8,-1,13),Torso=(-7,0,6))
    walk(maya,B["maya_walk"],B["maya_out"]-1,(MAYA_FAR,(-3.56,5.21),(-5.17,4.75),(-9.26,4.01)),
         carry=("L",),stride=.51,rounding=.46,swing=21,first_yaw=102,end_yaw=-102)
    LOOK(maya,B["maya_walk"]+17,Head=(2,-4,34))
    LOOK(maya,B["maya_walk"]+32,Head=(9,0,7))

    walk(mir,line(15,.31),line(16)-5,(ROBOT_STOP,(-.52,4.57),(.43,4.78),MIR_TALK),
         stride=.45,rounding=.32,swing=15,end_yaw=-106)
    LOOK(mir,line(16,.58),ArmL=(-36,-25,3),Head=(-5,2,-5))
    LOOK(mir,B["recognize"]+4,ArmL=(-13,-9,0),Head=(8,4,8),Torso=(-6,0,-2))
    LOOK(mir,line(18,.28),Head=(2,0,-11),ArmR=(-26,20,-5))
    LOOK(mir,line(19,.29),Head=(0,0,-6),ArmL=(-9,-13,0),ArmR=(-11,8,0))
    LOOK(mir,line(20,.65),Head=(4,7,-14),Torso=(-4,0,6))
    walk(mir,line(21,.45),line(22,.32),(MIR_TALK,(1.66,4.83),SLIP_MARK),stride=.39,
         rounding=.22,swing=16,end_yaw=174)
    LOOK(mir,line(22,.48),ArmL=(-49,-36,14),ArmR=(-67,31,5),Head=(4,4,16))
    flyer_fall(mir,B["slip"],B["splash"],END)
    LOOK(mir,B["splash"]+12,Head=(8,9,-9))


def aftermath(cast):
    mir, terry, kc, michael = (cast[k] for k in ("Mir","Terry","KC","Michael"))
    kc_start, mike_start = (-.57,9.53),(.63,10.42)
    place(kc,B["class_out"],kc_start,0,z=S.DOOR_FLOOR+.01,Head=(2,0,-6))
    place(michael,B["class_out"],mike_start,0,z=S.DOOR_FLOOR+.01,Head=(-3,0,4))
    walk(kc,B["class_out"]+1,line(23,.82),(kc_start,(-.54,7.68),KC_TOP),stride=.41,ground=S.floor,
         base=S.stair_pitch,stairs=S.STAIR_FRONTS,swing=13,end_yaw=0)
    walk(michael,B["class_out"]+9,line(24)-5,(mike_start,(.53,8.10),(.56,7.63),(.90,7.59)),stride=.44,ground=S.floor,
         base=S.stair_pitch,stairs=S.STAIR_FRONTS,swing=11,carry=("R",),end_yaw=17)
    LOOK(kc,line(23,.95),Head=(13,4,11),ArmL=(-27,-17,4))
    LOOK(michael,line(24,.23),ArmL=(-62,-28,6),Head=(13,-3,16))
    LOOK(michael,line(24,.61),ArmL=(-28,-22,0),Head=(6,9,-33))
    LOOK(michael,line(24,.85),ArmL=(-17,-11,0),Head=(11,-2,18))
    LOOK(terry,line(24,.33),ArmR=(-6,11,1),Head=(14,7,13))
    LOOK(terry,line(26,.55),Head=(7,5,-19))
    LOOK(kc,line(26,.57),Torso=(-13,0,-6),Head=(-14,0,9),ArmL=(-40,-30,6))
    LOOK(kc,line(27,.09),Head=(5,0,8),Torso=(-2,0,3),ArmL=(-18,-11,2))
    LOOK(michael,line(26,.68),ArmL=(-61,-27,6),Head=(11,-7,20))
    LOOK(michael,line(27,.20),ArmL=(-13,-8,0),Head=(7,0,8))

    Bup = B["board_up"]
    current = A.cur(mir["Root"],"rotation_euler",Bup-20)[2]
    A.glide(mir,Bup-20,Bup-3,POOL_REACH,yaw1=math.degrees(M.unwrap(math.radians(145),current)),z1=-.234)
    LOOK(mir,Bup-1,Torso=(42,0,-6),Head=(12,0,6),LegR=(-60,2,0),LegL=(-63,-2,0),ArmL=(-14,-16,0))
    LOOK(mir,Bup+17,Torso=(-7,0,0),ArmL=(-16,-9,0),Head=(-5,0,-17))
    LOOK(mir,line(26,.29),Head=(6,5,-29))
    settle = B["grip"]-15
    current = A.cur(mir["Root"],"rotation_euler",line(27,.37))[2]
    lift_yaw = M.unwrap(math.radians(174), current)
    A.glide(mir,line(27,.37),settle,POOL_PULL,yaw1=math.degrees(lift_yaw),z1=-.207)
    LOOK(mir,settle,Torso=(7,0,0),Head=(-10,1,12),ArmL=(-34,-30,-5))
    walk(kc,line(27,.20),B["grip"]-8,
         (KC_TOP,(-.56,6.49),(-.22,5.02),KC_HELP),stride=.44,swing=15,ground=S.floor,base=S.stair_pitch,
         rounding=.34,lift=.123,end_yaw=7,stairs=S.STAIR_FRONTS)
    LOOK(kc,B["grip"],duration=11,Torso=(33,0,3),Head=(7,0,4),ArmR=(-19,8,0))
    LOOK(kc,B["rim"]-8,Torso=(20,0,-5),Head=(14,0,9))
    LOOK(kc,B["feet_down"],duration=15,Torso=(0,0,0),Head=(-4,0,9))
    start = Vector(POOL_PULL)
    end = Vector(MIR_LAND)
    lift = B["grip"]+10
    for f in range(lift,B["feet_down"]+1):
        t=(f-lift)/(B["feet_down"]-lift)
        # Lift vertically first, clear the north coping, then step down.
        u=M.ease(max(0.,min(1.,(t-.19)/.70)))
        xy=start.lerp(end,u)
        z=-.207 + .94*math.sin(math.pi*t)**.78 + .215*t
        angle=lift_yaw+math.radians(3*math.sin(math.pi*t))
        M.linear_keys(mir["Root"],f,location=(*xy,z),rotation_euler=(0.,0.,angle))
        M.linear_keys(mir["Torso"],f,rotation_euler=A.rad((14*math.sin(math.pi*t),0.,-4*math.sin(math.pi*t))))
        for side, delta in (("R",8),("L",-8)):
            leg=mir["Leg"+side]
            pitch=(-63*(1.-M.ease(min(1.,t/.49))) + delta*math.sin(math.pi*t))
            M.linear_keys(leg,f,location=(leg.location.x,0.,.60),rotation_euler=A.rad((pitch,0.,0.)))
    for ob in (mir["Root"],mir["Torso"],mir["LegR"],mir["LegL"]):
        M.set_span(ob,lift,B["feet_down"],("location","rotation_euler"))
    M.turn(mir,B["feet_down"],B["end_walk"]+5,0)
    M.turn(kc,B["feet_down"],B["end_walk"]+6,0)
    LOOK(mir,B["feet_down"]+7,Head=(-7,3,12),ArmL=(-16,-10,0))
    LOOK(kc,B["feet_down"]+7,Head=(-5,1,-11),ArmR=(-22,18,1))
    walk(mir,B["end_walk"]+8,END-2,(MIR_LAND,(2.76,4.47),(3.55,4.48)),stride=.42,
         rounding=.24,carry=("R",),swing=12,end_yaw=104)
    walk(kc,B["end_walk"]+9,END-2,(KC_HELP,(.35,4.90),(.96,5.32)),stride=.38,
         rounding=.24,swing=11,end_yaw=104)
