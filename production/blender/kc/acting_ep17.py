"""Character blocking on one frame-locked R6 timeline."""
import array
import math
import wave

import bpy
from mathutils import Vector

from . import anim as A, rig, walk_ep11 as W
from .acting_ep12 import aim_hand, evaluated, snap
from .acting_ep13 import cast_assets as returning_cast, mark
from .acting_ep15 import pose_look
from .effects_ep12 import show
from .props_ep17 import helmet, shadow_parts
from .sets_ep17 import (BATTER, COUCH_KC, COUCH_MICHAEL, DOOR_Y, FIELD_X, FIRST, JACK, MIR_DORM, MOUND,
                        QUAD_KC, QUAD_SHADOW, SECOND, WAYNE_DORM)

DORM_FLOOR = .027
FIELD_KC = (-31.08, 1.00)
FIELD_MIR = (FIRST[0] - .75, FIRST[1] - .19)
FIELD_MICHAEL = (-27.15, 8.61)
FIELD_EXTRA = (-24.10, 7.70)
RETURN = {"KC":(-1.035,.71,9), "Michael":(1.02,.19,-8), "Mir":(.12,1.66,7)}
WAYNE_LANE = (WAYNE_DORM, (3.68, 3.47), (3.70, 4.55), (3.74, 5.25))
KC_LANE = ((-.70,.66), (.65,1.05), (3.39,1.66), (3.68,3.52), (3.68,5.19))
ENTRY = (3.67, 4.30)
CONSOLE = (1.30, 1.48)
OFFER = (25.83, 1.58, 1.33)


def cast_assets():
    cast = returning_cast()
    for name in ("Maya", "Dean"):
        root = cast.pop(name)["Root"]
        for obj in (*root.children_recursive, root):
            bpy.data.objects.remove(obj, do_unlink=True)
    jaw = None
    for name, size, hood in (("Shadow Figure", 1.42, True), ("Shadow Pitcher", 2.28, False),
                             ("Shadow Fielder", 1.24, False)):
        rig.SKIN[name] = rig.srgb("292033")
        rig.CAST[name] = dict(face="kc", hair="none", hair_col=rig.srgb("212239"),
                              shirt=rig.srgb("31263C"), sleeves="long", pants=rig.srgb("242035"),
                              pants_kind="canvas", pants_len="long", shoes=rig.srgb("211A30"),
                              sole=rig.srgb("674674"), tall=size)
        cast[name] = rig.build(name)
        for obj in cast[name]["Head"].children:
            if "_Face" in obj.name:
                bpy.data.objects.remove(obj, do_unlink=True)
        mouth = shadow_parts(cast[name], giant=name=="Shadow Pitcher", cloak=hood)
        if mouth is not None:
            jaw = mouth
    return cast, helmet(cast["Mir"]), jaw


def run(actor, first, last, path, yaw, *, initial_yaw=None, carry=(), lift=.105, stride=.60,
        ground=lambda _x,_y: DORM_FLOOR):
    W.animate(actor,first,last,path,stride=stride,swing=25,carry=carry,ground=ground,lift=lift,
              rounding=.48,first_yaw=initial_yaw,end_yaw=yaw)


def portal_pull(actor, start, points, finish, yaw):
    root = actor["Root"]
    for index, (frame, location, scale) in enumerate(points):
        A.key(root,"location",frame,location,"BEZIER")
        A.key(root,"scale",frame,(scale,)*3,"BEZIER" if index<len(points)-1 else "CONSTANT")
        A.key(root,"rotation_euler",frame,A.rad((index*-12,4*index,yaw+6*index)),"BEZIER")
    snap(actor,start,ArmL=(-76,-34,-3),ArmR=(-102,22,6),LegL=(15,-8,0),LegR=(-27,4,0))
    A.key(root,"scale",finish,(1.,1.,1.),"CONSTANT")


def landing(actor, start, impact, mark_xy, yaw, height, ground):
    mark(actor,start,*mark_xy,yaw,z=height,ArmR=(-39,36,8),ArmL=(-33,-37,0),LegL=(-14,-7,3),
         LegR=(21,7,-3),Head=(17,0,2),Torso=(12,4,0))
    A.key(actor["Root"],"scale",start,(1.,1.,1.),"CONSTANT")
    A.key(actor["Root"],"location",start,(*mark_xy,height),"BEZIER")
    A.key(actor["Root"],"location",impact,(*mark_xy,ground),"CONSTANT")
    snap(actor,impact,LegL=(-5,-4,0),LegR=(-6,4,0),Head=(18,1,0),Torso=(17,0,0))
    snap(actor,impact+8,LegL=(0,-1,0),LegR=(0,1,0),Torso=(3,0,0),Head=(1,-3,0),
         ArmL=(-10,-12,0),ArmR=(-14,15,3))


def block(scene, cast, door, rows, b, end, helmet_obj):
    k, m, g, w, shade, pitcher, fielder = (cast[who] for who in
        ("KC","Mir","Michael","Wayne","Shadow Figure","Shadow Pitcher","Shadow Fielder"))
    line = lambda n:rows[n-1]["f0"]
    field_ground = lambda _x,_y: .027
    mark(k,1,-30.99,-.81,137,z=.027,Head=(-2,-3,18),ArmR=(-85,28,0),ArmL=(-66,-30,4))
    run(k,b["cold_step"],b["cold_plant"],((-30.99,-.81),(-30.83,-.37),BATTER),150,
        initial_yaw=137,carry=("R","L"),ground=field_ground)
    snap(k,b["cold_plant"]+5,Torso=(-8,2,-14),Head=(-14,0,24),ArmL=(-70,-27,0))
    snap(k,101,Torso=(-15,1,-16),Head=(-20,0,40),ArmR=(-109,43,-15),ArmL=(-74,-40,6))
    mark(m,1,*FIELD_MIR,-84,z=.027,Head=(-11,0,-21),ArmL=(-22,-14,0))
    mark(g,1,*FIELD_MICHAEL,-12,z=.027,Head=(-5,-7,-16))
    mark(pitcher,1,*MOUND,-10,z=.169,Torso=(7,0,1),ArmR=(-28,26,0),Head=(1,0,-9))
    snap(pitcher,b["cold_wind"]-12,ArmR=(-75,26,0),ArmL=(-48,-14,3),Torso=(0,-6,7))
    snap(pitcher,b["cold_wind"],ArmR=(-132,55,-36),ArmL=(-73,-31,3),Torso=(-14,8,30),
         Head=(9,0,-17),LegL=(-14,0,1),LegR=(4,1,1))
    snap(pitcher,b["freeze"],ArmR=(-140,58,-42),Torso=(-19,8,38),Head=(9,0,-19))

    for actor,xy,yaw in ((k,COUCH_KC,158),(g,COUCH_MICHAEL,-164)):
        mark(actor,line(2),*xy,yaw,z=-.178,LegR=(-82,-4,0),LegL=(-82,4,0),Torso=(9,0,0),
             ArmR=(-60,-12,0),ArmL=(-55,12,0),Head=(3,0,12))
    mark(m,line(2),*MIR_DORM,8,z=DORM_FLOOR,ArmL=(-12,-11,0),Head=(4,-1,26))
    mark(w,line(2),*WAYNE_DORM,-61,z=.012,ArmL=(-57,-18,3),ArmR=(-35,16,8),Head=(3,0,-8))
    pose_look(g,184,*COUCH_KC,6)
    snap(k,b["strikeout"],Torso=(-7,-3,-1),Head=(-4,1,-9),ArmR=(-78,-9,-4))
    snap(g,b["strikeout"]+8,Torso=(12,2,2),ArmR=(-52,4,4),ArmL=(-64,11,-6))
    snap(g,260,Torso=(-5,-2,2),ArmL=(-74,10,0),Head=(-7,-4,29))
    snap(k,304,Torso=(14,-2,-3),ArmR=(-63,-7,2),Head=(9,6,17))
    pose_look(m,line(3)+5,*WAYNE_DORM)
    aim_hand(scene,m,b["empty_desk"],"R",(-2.40,1.25,1.09))
    snap(m,b["snack_reveal"]-2,ArmR=(-21,18,-7),Torso=(-9,-3,-12))
    pose_look(m,b["snack_reveal"]+1,*WAYNE_DORM,-4)
    snap(w,b["snack_reveal"]+1,ArmL=(-67,-15,4),Head=(-3,3,0))
    snack = evaluated(scene,w["Head"],b["snack_bite"]) @ Vector((.027,-.235,.11))
    aim_hand(scene,w,b["snack_bite"],"R",snack)
    snap(w,b["snack_bite"]+9,ArmR=(-40,19,4),Head=(3,2,-8))
    pose_look(w,b["wayne_walk"]-4,*COUCH_KC)
    run(w,b["wayne_walk"],b["wayne_clear"]-1,WAYNE_LANE,177,initial_yaw=-61,
        carry=("L",),stride=.71,ground=lambda _x,_y:.013)
    for frame,angle in ((1,0),(467,0),(482,101),(509,101),(520,0),(704,0),
                        (b["dorm_open"],101),(784,101),(b["door_slam"],0),
                        (1031,101),(b["dorm_return"]+26,101),(b["dorm_return"]+38,0)):
        A.key(door,"rotation_euler",frame,A.rad((0,0,angle)),"BEZIER")

    pose_look(g,b["taunt"],*COUCH_KC)
    snap(g,b["taunt"]-6,Torso=(10,0,-1),ArmL=(-68,14,4))
    pose_look(k,b["taunt"]+2,*COUCH_MICHAEL)
    snap(k,595,Torso=(16,0,-4),ArmL=(-55,-31,2))
    A.glide(k,606,b["stand"],(-.70,.66),yaw1=-63,z1=DORM_FLOOR)
    snap(k,b["stand"],seconds=.35,LegL=(0,-2,0),LegR=(-2,3,0),Torso=(8,0,-6),
         ArmL=(-17,5,2),Head=(-5,-3,-10))
    snap(k,b["throw"]-7,ArmR=(-141,41,-57),Torso=(-9,7,-14),ArmL=(-49,20,4))
    aim_hand(scene,k,b["throw"]-1,"R",(-2.53,1.84,1.47))
    snap(k,b["throw"]+7,ArmR=(-70,10,-6),Torso=(17,-3,26))
    A.glide(m,635,643,(-2.07,2.11),yaw1=16,z1=-.161)
    snap(m,643,Head=(29,9,-6),Torso=(31,0,13),LegR=(-46,4,0),LegL=(-43,-4,1),
         ArmR=(-17,-7,3),ArmL=(-23,-34,2))
    A.glide(m,654,674,(-2.16,1.95),yaw1=24,z1=DORM_FLOOR)
    snap(m,672,LegR=(0,2,1),LegL=(0,-2,1),ArmL=(-70,-54,-8),Head=(6,13,14),Torso=(-7,5,3))
    snap(m,716,ArmL=(-18,-18,0),ArmR=(-63,35,0),Head=(2,-5,22))
    run(k,b["kc_walk"],b["kc_clear"]-1,KC_LANE,174,initial_yaw=-63,stride=.68)
    snap(g,b["door_slam"]-2,ArmL=(-35,-23,1),Head=(5,-10,-30),Torso=(-4,-5,-8))

    mark(k,line(8),24.24,.84,106,z=.013,Head=(7,0,-13))
    run(k,line(8)+4,line(8)+41,((24.24,.84),QUAD_KC),65,initial_yaw=106,ground=lambda _x,_y:.012)
    snap(k,b["shade_reveal"]-2,Head=(7,-2,-6),Torso=(-4,0,3))
    mark(shade,b["shade_reveal"],28.80,5.68,-111,z=.013,ArmR=(-13,18,-1),ArmL=(-32,-12,0))
    run(shade,b["shade_reveal"]+1,b["figure_stop"],((28.80,5.68),(26.27,5.37),(26.13,4.56),(26.39,3.19),QUAD_SHADOW),
        -79,initial_yaw=-111,carry=("L",),ground=lambda _x,_y:.013,stride=.76)
    pose_look(k,b["figure_stop"]-3,*QUAD_SHADOW,-14)
    pose_look(shade,b["figure_stop"]+5,*QUAD_KC,16)
    aim_hand(scene,shade,b["offer"],"L",OFFER)
    aim_hand(scene,shade,b["snatch"]-1,"L",OFFER)
    snap(k,b["offer"]+9,Head=(7,-4,22),Torso=(4,0,-2),ArmL=(-19,-12,-5))
    snap(shade,b["snatch"]+13,ArmL=(-12,-10,-3),Head=(12,10,10))
    run(k,978,997,(QUAD_KC,(25.28,1.48),(25.44,1.63)),124,initial_yaw=65,carry=("R",),
        stride=.49,ground=lambda _x,_y:.012)
    snap(k,b["snatch"]+6,Head=(12,-9,-5),ArmR=(-55,-13,12),Torso=(-4,-3,9))

    mark(k,b["dorm_return"],*ENTRY,-8,z=.016,ArmR=(-69,16,-8),Head=(-5,0,6))
    run(k,b["dorm_return"]+1,b["plug"]-10,(ENTRY,(3.68,2.58),(3.13,1.58),CONSOLE),168,
        carry=("R",),initial_yaw=-8,stride=.71,lift=.13)
    pose_look(g,b["dorm_return"]+16,*CONSOLE,-4)
    pose_look(m,b["dorm_return"]+17,*CONSOLE,-2)
    snap(k,b["plug"]-2,Torso=(24,0,-8),Head=(21,1,-7),ArmR=(-75,-19,-10))
    aim_hand(scene,k,b["plug"],"L",JACK)
    snap(k,b["start_button"],Torso=(15,-2,3),Head=(17,2,1),ArmR=(-71,-23,-9),ArmL=(-36,-10,1))
    snap(g,b["portal_open"]+7,Head=(-23,-5,-8),ArmL=(-77,12,-3),Torso=(19,0,5))
    portal_pull(k,1092,((1092,(*CONSOLE,DORM_FLOOR),1.),(1101,(1.30,1.51,.45),.92),
                         (1110,(1.03,1.83,.93),.48),(1115,(.98,2.035,1.47),.08)),line(11),167)
    portal_pull(g,1098,((1098,(1.15,-.43,-.155),1.),(1106,(.94,.60,.48),.91),
                         (1114,(.79,1.13,1.02),.56),(1122,(.91,2.042,1.57),.065)),line(11),-167)
    portal_pull(m,1101,((1101,(-2.16,1.95,DORM_FLOOR),1.),(1109,(-1.55,1.88,.4),.87),
                         (1116,(-.31,1.40,.92),.57),(1126,(.95,2.044,1.53),.062)),line(11),110)

    landing(k,line(11),b["void_land"],FIELD_KC,139,1.38,.027)
    landing(m,line(11),b["void_land"]+2,FIELD_MIR,-88,1.62,.027)
    landing(g,line(11),b["void_land"]+4,FIELD_MICHAEL,-114,1.52,.027)
    mark(fielder,line(11),*FIELD_EXTRA,-46,z=.027,Head=(7,1,-9),ArmL=(-23,-17,5))
    mark(pitcher,line(11),*MOUND,-8,z=.169,Head=(8,0,-7),ArmR=(-36,21,0))
    snap(g,1191,Torso=(-9,4,-1),Head=(-20,-8,-25),ArmR=(-81,39,3),ArmL=(-58,-39,1))
    snap(g,1214,ArmR=(-44,23,2),ArmL=(-32,-29,1),Torso=(10,0,3))
    snap(pitcher,b["threat"],ArmL=(-88,-37,-1),ArmR=(-91,56,6),Head=(13,-5,-3),Torso=(8,-4,-3))
    A.turn(pitcher,b["threat"]+2,b["pitch_fire"]-11,-8,69)
    snap(pitcher,b["pitch_fire"]-6,ArmR=(-130,53,-31),Torso=(-12,14,32),ArmL=(-44,-33,-6))
    snap(pitcher,b["pitch_fire"],ArmR=(-106,4,3),ArmL=(-24,-22,0),Torso=(16,-6,1),Head=(3,7,-16))
    snap(pitcher,b["pitch_fire"]+8,ArmR=(-59,4,-2),Torso=(22,-4,-17),Head=(9,3,-18))
    snap(m,b["pitch_miss"]-2,Head=(29,7,-12),Torso=(17,9,-18),ArmL=(-98,-37,-9))
    snap(m,b["pitch_miss"]+8,Head=(1,-11,16),Torso=(-8,-2,-11),ArmL=(-31,-31,-5))
    snap(m,b["phone"],ArmL=(-86,-25,5),ArmR=(-109,52,-12),Head=(17,13,-7),Torso=(5,-3,7))
    snap(m,b["phone"]+34,ArmR=(-82,56,-12),Head=(18,6,0))
    aim_hand(scene,m,b["dive"]+13,"R",evaluated(scene,m["Head"],b["dive"]+13)@Vector((-.558,-.067,.39)))
    snap(m,1469,ArmR=(-65,44,1),Torso=(-8,4,1),Head=(21,12,5))
    snap(m,1538,ArmR=(-14,18,3),ArmL=(-32,-15,-1),Torso=(0,2,2),Head=(8,-3,9))

    root=g["Root"]
    snap(g,b["dive"],Torso=(17,2,7),ArmR=(-80,20,9),ArmL=(-64,-14,-3),Head=(4,-5,0))
    for frame,location,angle in ((b["dive"],(*FIELD_MICHAEL,.027),0),
        (b["dive"]+11,(-27.29,8.58,.51),47),(b["slide"],(-27.42,8.60,.22),87),
        (b["safe"]-5,(-27.50,8.57,.22),87),(b["safe"]+9,(-28.12,8.72,.027),0)):
        A.key(root,"location",frame,location,"BEZIER")
        A.key(root,"rotation_euler",frame,A.rad((angle,0,-99)),"BEZIER")
    snap(g,b["slide"],Torso=(0,0,0),ArmR=(-174,6,2),ArmL=(-174,-4,-1),Head=(-12,0,-10),
         LegR=(4,2,0),LegL=(1,-4,-2))
    aim_hand(scene,g,b["safe"]-5,"R",(SECOND[0]+.015,SECOND[1]+.161,.151))
    snap(g,b["safe"]+4,ArmR=(-115,20,-4),ArmL=(-108,-21,5))
    snap(g,b["safe"]+12,Torso=(8,0,0),ArmR=(-37,26,3),ArmL=(-28,-18,0),Head=(-6,4,-6))

    snap(k,b["bat_grip"],ArmR=(-89,18,-2),ArmL=(-58,-37,0),Torso=(-6,2,6))
    run(k,b["bat_grip"]+4,b["batter_set"],(FIELD_KC,(-30.45,.63),BATTER),126,
        initial_yaw=139,carry=("R","L"),ground=field_ground)
    snap(k,b["batter_set"],ArmR=(-105,29,-7),ArmL=(-80,-31,5),Head=(-11,5,51),Torso=(-13,3,-11))
    A.turn(pitcher,1574,1593,69,-10)
    snap(pitcher,1599,Head=(6,-4,-5),ArmR=(-78,16,5),ArmL=(-30,-20,2),Torso=(-5,4,15))
    snap(pitcher,b["final_pitch"]-5,ArmR=(-150,24,-33),Torso=(-12,6,39),LegL=(-12,3,0))
    snap(pitcher,b["final_pitch"],ArmR=(-113,18,0),ArmL=(-38,-27,2),Torso=(7,3,1),LegL=(-4,1,0))
    snap(pitcher,b["final_pitch"]+8,ArmR=(-46,15,6),Torso=(24,-3,-21),LegL=(2,1,0))
    snap(k,b["swing"],ArmR=(-159,32,-29),ArmL=(-96,-27,2),Torso=(-12,-3,-28),Head=(5,0,48))
    snap(k,b["grand_slam"],ArmR=(-91,24,4),ArmL=(-67,-24,1),Torso=(11,2,-1),Head=(-2,-1,21))
    snap(k,b["grand_slam"]+5,ArmR=(-97,51,8),ArmL=(-33,-29,-3),Torso=(8,-4,37),Head=(-11,5,22))
    snap(k,b["roof_hit"],ArmR=(-97,52,8),Head=(-40,3,13),Torso=(-6,-5,32))
    snap(pitcher,b["roof_hit"]+2,Head=(-27,11,3),ArmL=(-84,-40,4))

    for name,(x,y,yaw) in RETURN.items():
        i=("KC","Michael","Mir").index(name)
        landing(cast[name],line(15),b["rug_land"]+2*i,(x,y),yaw,1.18+.16*i,DORM_FLOOR)
    pose_look(g,b["crumble"]+5,.68,.41,24)
    pose_look(k,b["crumble"]+4,.68,.41,23)
    pose_look(m,b["crumble"]+8,.68,.41,31)
    snap(k,1722,ArmL=(-42,-32,0),Torso=(4,9,4))
    snap(k,1778,ArmL=(-5,14,0),ArmR=(-9,21,0),Torso=(0,0,-5))
    pose_look(k,1790,.5,.22,3)
    snap(g,1777,ArmL=(-74,-28,-3),Head=(0,3,17),Torso=(7,1,-7))
    run(g,1785,1810,((1.02,.19),(.59,.205),(.10,.222)),-13,initial_yaw=-8,carry=("R",),stride=.48)
    snap(g,1817,ArmR=(-46,29,-7),ArmL=(-18,10,2),Torso=(0,0,1),Head=(-4,-2,-40))
    snap(k,b["bonk_kc"]+6,Head=(25,-27,-28),Torso=(10,6,10),ArmL=(-29,-5,4))
    snap(g,b["bonk_kc"]+6,ArmL=(-18,13,2),ArmR=(-58,10,-3),Torso=(0,0,0))
    run(g,1840,1872,((.10,.222),(1.16,.34),(1.55,1.04),(1.62,1.70)), -7,initial_yaw=-13,
        carry=("R",),stride=.55)
    run(k,1840,1872,((-1.035,.71),(-1.19,1.03),(-1.30,1.89)),10,initial_yaw=9,stride=.54)
    snap(g,1839,ArmR=(-12,-12,-2),ArmL=(-13,-13,1))
    snap(m,1854,ArmL=(-99,-42,-9),ArmR=(-96,47,11),Torso=(-6,3,0),Head=(-8,-7,8))
    snap(m,1886,ArmL=(-62,-35,-8),ArmR=(-52,43,1),Torso=(13,-4,-16),Head=(8,8,-25))
    snap(m,1923,ArmL=(-103,-49,3),ArmR=(-102,52,-8),Torso=(-10,0,10),Head=(-6,-8,16))
    snap(m,1966,ArmL=(-88,-52,-6),ArmR=(-90,53,6),Torso=(3,0,-8),Head=(15,6,-5))
    for actor in (k,g):
        pose_look(actor,b["double_bonk"]-10,*RETURN["Mir"][:2])
    A.glide(k,1980,1988,(-.947,1.848),yaw1=13)
    A.glide(g,1980,1988,(1.22,1.77),yaw1=-12)
    snap(k,b["double_bonk"]-4,ArmL=(-24,-29,5),Torso=(2,0,2))
    snap(g,b["double_bonk"]-4,ArmR=(-30,32,-7),Torso=(1,0,0))
    A.glide(m,1980,1986,(.12,1.391),yaw1=7,z1=.017)
    snap(m,1981,ArmL=(-25,14,0),ArmR=(-23,-14,2),Torso=(11,0,0),Head=(0,0,0))
    A.glide(m,1991,1997,(.12,1.251),yaw1=7)
    snap(m,b["double_bonk"]+6,ArmL=(-37,6,0),ArmR=(-37,-6,0),Torso=(15,5,4),Head=(34,0,-4))
    A.glide(k,1990,1998,(-1.28,1.91),yaw1=10)
    A.glide(g,1990,1997,(1.64,1.75),yaw1=-7)
    snap(k,b["double_bonk"]+7,ArmL=(-23,-21,3),Torso=(6,0,2))
    snap(g,b["double_bonk"]+7,ArmR=(-24,22,-3),Torso=(6,0,-2))

    late=line(15)
    out=b["black"]
    cold = (1,line(2))
    windows = {
        "KC":(cold,(line(2),b["kc_clear"]),(line(8),1116),(line(11),out)),
        "Mir":(cold,(line(2),line(8)),(line(10),1127),(line(11),out)),
        "Michael":(cold,(line(2),line(8)),(line(10),1123),(line(11),out)),
        "Wayne":((line(2),b["wayne_clear"]),),
        "Shadow Figure":((b["shade_reveal"],b["dorm_return"]),),
        "Shadow Pitcher":(cold,(line(11),late)),
        "Shadow Fielder":((line(11),b["phone"]),),
    }
    for actor in (k,m,g,pitcher):
        motion = [(actor["Root"],"location"),(actor["Root"],"rotation_euler")]
        motion.extend((actor[part],"rotation_euler") for part in A.PARTS)
        for obj,path in motion:
            reverse = [(f,A.cur(obj,path,round(b["freeze"]*(line(2)-1-f)/(line(2)-1-b["rewind"]))))
                       for f in range(b["rewind"],line(2))]
            for f,value in reverse:
                A.key(obj,path,f,value,"LINEAR")
    for who, spans in windows.items():
        show(cast[who]["Root"],*spans)
    show(helmet_obj,cold,(line(11),late))
    return windows


def faces(cast, plan, audio, jaw):
    rows, b = plan["lines"], plan["beats"]
    tone = A.Faces({who:cast[who] for who in ("KC","Mir","Michael","Wayne")},plan["end"])
    line = lambda n:rows[n-1]["f0"]
    mark_face = lambda who, start, end, eyes, mouth: tone.expr(who,start,end-1,eyes=eyes,mouth=mouth)
    for values in (
        ("KC",1,line(2),4,3),("KC",b["strikeout"],line(3),3,3),("KC",line(5),b["kc_clear"],2,4),
        ("KC",line(8),b["offer"],4,3),("KC",b["offer"],b["dorm_return"],5,5),
        ("KC",line(10),b["portal_open"],2,4),("KC",b["portal_open"],line(12),5,5),
        ("KC",line(14),b["roof_hit"],4,3),("KC",line(15),line(16),7,0),
        ("KC",b["bonk_kc"],line(17),5,5),("KC",line(17),b["black"],4,3),
        ("Michael",line(2),line(3),7,0),("Michael",line(5),line(6),7,0),
        ("Michael",line(10),line(12),5,5),("Michael",b["slide"],line(14),5,5),
        ("Michael",line(16),b["black"],2,4),("Mir",line(3),line(5),2,4),
        ("Mir",b["wall_hit"],b["kc_clear"],5,5),("Mir",b["portal_open"],line(12),5,5),
        ("Mir",b["pitch_miss"],line(14),5,5),("Mir",line(17),b["black"],5,5),
        ("Wayne",line(2),b["wayne_clear"],4,0),
    ):
        mark_face(*values)
    for row in rows:
        if not row["vo"] and row["speaker"] in tone.a:
            tone.lipsync(row["speaker"],str(audio/row["file"]),row["start"])
    pitch = rows[11]
    with wave.open(str(audio/pitch["file"]),"rb") as recorded:
        hop = recorded.getframerate() // 30
        samples = array.array("h",recorded.readframes(recorded.getnframes()))
    anchors = [max(abs(v) for v in samples[index:index+hop])/32768.
               for index in range(0,len(samples),hop)]
    for index, value in enumerate(anchors):
        f = pitch["f0"] + index
        if f >= pitch["f1"]:
            break
        A.key(jaw,"rotation_euler",f,(-.34*min(1.,value*5.8),0,0),"LINEAR")
    A.key(jaw,"rotation_euler",pitch["f1"],(0,0,0),"CONSTANT")
    tone.finalize(seed=1707)
