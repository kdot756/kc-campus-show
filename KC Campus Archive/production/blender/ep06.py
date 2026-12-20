"""Build and animate The Mandatory Hall Meeting from the aligned episode mix."""

import json
import math
import sys
import traceback
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
AUD = ROOT / "Audio" / "EP06"
LOGS = HERE / "renders" / "EP06"
sys.path.insert(0, str(HERE))
from kc import anim as A, props_ep03, props_ep06 as P, rig, sets, sets_ep06 as S
from kc.util import box, coll, emit_mat, empty

MIX = json.loads((AUD / "timeline.json").read_text(encoding="utf-8"))
LINES = {int(row["id"][1:]): row for row in MIX["lines"]}
B = {name:A.t2f(second) for name,second in MIX["beats"].items()}
END = round(MIX["duration"] * A.FPS)
MIR = (-1.60, -1.26)
MICHAEL = (1.18, -1.06)
KC = (.13, -.57)
DAVE = (-1.48, -.87)
WAYNE = (4.23, S.HALL_Y)
DEAN = (2.73, S.HALL_Y)
TABLE = (*S.LECTERN, S.LECTERN_TOP)
ALL_GHOSTS = ("GhostDave", "GhostAndre", "GhostTina")


def line(n, frac=0.0):
    row = LINES[n]
    return A.t2f(row["start"] + frac*(row["end"]-row["start"]))


def move(obj, frame, location, yaw=None, interpolation="BEZIER"):
    A.key(obj, "location", frame, location, interpolation)
    if yaw is not None:
        A.key(obj, "rotation_euler", frame, (0,0,math.radians(yaw)), interpolation)


def pose(actor, frame, **parts):
    A.pose_to(actor, frame, dur=8, **parts)


def aim_arm(scene, actor, side, frame, target, approach=7):
    arm = actor["Arm"+side]
    prior = A.cur(arm, "rotation_euler", frame-approach)
    A.key(arm, "rotation_euler", frame-approach, prior)
    scene.frame_set(frame)
    goal = arm.parent.matrix_world.inverted() @ Vector(target) - arm.location
    swing = Vector((0,-.02,-.55)).rotation_difference(goal)
    A.key(arm, "rotation_euler", frame, swing.to_euler())


def hide_span(obj, first, last):
    A.hide(obj, 1, True)
    A.hide(obj, first, False)
    A.hide(obj, last, True)


def constraint(obj, anchor, name):
    hold = obj.constraints.new("COPY_TRANSFORMS")
    hold.name, hold.target = name, anchor
    return hold


def span(obj, anchor, name, start, stop):
    hold = constraint(obj, anchor, name)
    for frame, value in ((1,0.), (start,1.), (stop,0.)):
        hold.influence = value
        hold.keyframe_insert("influence", frame=frame)
        A.set_interp(obj, hold.path_from_id("influence"), frame, "CONSTANT")
    return hold


def hand_anchor(col, who, side, name, loc, orient):
    anchor = empty(name, col, loc, who.hand(side), size=.039)
    anchor.rotation_euler = A.rad(orient)
    return anchor


def match_at(scene, obj, anchor, frame, frame_to_sample=None):
    scene.frame_set(frame if frame_to_sample is None else frame_to_sample)
    matrix = anchor.matrix_world.copy()
    A.key(obj, "location", frame, matrix.translation)
    A.key(obj, "rotation_euler", frame, matrix.to_euler())


def people(sc, c, kc_chair, chairs):
    kc, mir, mike, wayne, dean, dave = (c[k] for k in ("KC","Mir","Michael","Wayne","Dean","GhostDave"))
    for actor in c.values():
        A.pose(actor, 1)
    A.place(kc,1,-1.85,-1.48,29)
    A.pose(kc,1,"lean_back",Head=(-10,0,29), ArmL=(-19,-9,0))
    A.pose(kc,B["cold_freeze"],"lean_back",Head=(-16,0,38), ArmL=(-24,-13,0))
    A.place(kc,B["rewind"]+16,*S.KC_CHAIR,90,z=-.009)
    A.pose(kc,B["rewind"]+16,"sit",Head=(4,0,-23),ArmR=(-17,25,0),ArmL=(-23,-12,0))
    A.pose(kc,line(3,.50),"sit",Head=(-3,0,-42),ArmR=(-23,29,0),ArmL=(-26,-14,0))
    A.pose(kc,B["closet_in"],"sit",Head=(-3,0,-42),ArmR=(-23,29,0),ArmL=(-26,-14,0))
    A.place(kc,B["closet_out"],*KC,-13)
    A.pose(kc,B["closet_out"],Head=(3,0,-19))
    move(kc_chair,1,(*S.KC_CHAIR,0),yaw=-90,interpolation="CONSTANT")
    move(kc_chair,B["closet_out"],(-2.04,-2.38,0),yaw=-118,interpolation="CONSTANT")
    pose(kc,B["blast"]+11,Torso=(-13,0,0),ArmR=(-37,14,0),ArmL=(-17,5,0),Head=(-5,0,-22))
    pose(kc,line(8,.73),Head=(-8,0,-33))
    pose(kc,line(10,.35),ArmR=(-88,16,0),Torso=(-7,0,-12),Head=(-5,0,-28))
    pose(kc,line(10,.90),Head=(-8,0,-28),ArmR=(-43,20,0))
    pose(kc,line(12,.40),ArmR=(-76,21,0),ArmL=(-15,-17,0),Head=(3,0,-38))
    pose(kc,line(13),Head=(1,0,27))
    A.walk(kc,line(15,.13),line(16)-9,KC,(.04,-1.17),cycle=20,swing=15)
    A.turn(kc,line(16)-9,line(16)+3,-7,-8)
    pose(kc,line(16,.65),Head=(4,0,37),ArmL=(-77,6,0))
    pose(kc,B["slide"]-2,ArmL=(-81,6,0),Head=(13,0,0))
    pose(kc,B["slide"]+15,Head=(7,0,10))
    A.walk(kc,B["twelve"]+8,line(18)-9,(.04,-1.17),(1.49,-1.19),cycle=22,swing=22)
    A.turn(kc,line(18)-9,line(18),90,80)
    pose(kc,B["dean_grab"],ArmR=(-75,4,0),Head=(0,0,6))
    pose(kc,line(18,.56),Head=(2,0,-5),ArmR=(-32,13,0))
    pose(kc,line(18,.94),Head=(-10,0,36),ArmL=(-38,-22,0))
    A.place(kc,line(19),1.19,-.72,123)
    A.pose(kc,line(19),Head=(-1,0,-13))
    A.turn(kc,line(19,.68),B["fist_bump"]-3,123,-88)
    pose(kc,B["fist_bump"],ArmL=(-45,1,0),Head=(3,0,-2))
    pose(kc,B["fist_bump"]+13,ArmL=(-28,0,0),Head=(0,0,14))

    A.place(mir,1,*MIR,12)
    A.pose(mir,1,Head=(0,0,28),ArmR=(-25,13,0))
    pose(mir,line(4,.20),ArmR=(-48,13,0),Head=(-9,0,13))
    A.place(mir,B["closet_in"],31.34,.98,178)
    A.pose(mir,B["closet_in"],ArmR=(-18,0,0),Head=(3,0,0))
    pose(mir,B["closet_grab"],ArmR=(-78,-2,0),Torso=(4,0,-1),Head=(4,0,0))
    pose(mir,B["closet_out"]-4,ArmR=(-31,14,0),Torso=(-7,0,-8),Head=(0,0,-15))
    A.place(mir,B["closet_out"],*MIR,22)
    A.pose(mir,B["closet_out"],ArmR=(-61,11,0),Head=(-6,0,19))
    pose(mir,line(5,.63),ArmR=(-55,11,0),Head=(5,0,35))
    pose(mir,line(6,.55),ArmR=(-69,3,0),Head=(-7,0,24),Torso=(3,0,0))
    pose(mir,B["horn_click"],ArmR=(-82,2,0),Head=(1,0,-7))
    pose(mir,B["blast"]+8,Torso=(-13,0,0),ArmR=(-78,12,0),Head=(-12,0,-5),ArmL=(-31,-16,0))
    pose(mir,line(8,.72),ArmR=(-28,14,0),Head=(-13,0,38))
    pose(mir,line(15,.21),ArmR=(-21,18,0),ArmL=(-38,-18,0),Head=(-9,0,39))
    A.glide(mir,line(15,.12),line(15,.70),(-1.27,-1.37),yaw1=61)
    pose(mir,line(15,.68),ArmR=(-35,16,0),ArmL=(-85,-9,0),Torso=(12,0,12),Head=(3,0,-8))
    pose(mir,line(16,.45),ArmR=(-28,14,0),Head=(2,0,26))
    A.place(mir,line(19),.12,-.75,63)
    A.pose(mir,line(19),ArmR=(-22,10,0),Head=(-2,0,-25))
    A.turn(mir,line(19,.68),B["fist_bump"]-3,63,91)
    pose(mir,B["fist_bump"],ArmR=(-45,-1,0),Head=(0,0,2))
    pose(mir,B["fist_bump"]+13,ArmR=(-24,0,0),Head=(0,0,-15))

    A.place(mike,1,*MICHAEL,8)
    A.pose(mike,1,ArmR=(-53,-2,0),ArmL=(-43,-11,0),Head=(13,0,-5))
    pose(mike,line(3,.58),ArmR=(-45,-9,0),ArmL=(-38,-10,0),Head=(2,0,-35))
    pose(mike,line(5,.35),ArmR=(-49,-8,0),ArmL=(-66,-11,0),Torso=(8,0,-11),Head=(4,0,-21))
    pose(mike,B["clipboard_down"],ArmR=(-59,7,0),ArmL=(-56,-3,0),Torso=(6,0,0),Head=(9,0,-23))
    pose(mike,line(7,.42),Head=(-4,0,-33),ArmR=(-39,22,0),ArmL=(-40,-23,0))
    pose(mike,line(7,.92),Torso=(5,0,0),ArmR=(-137,-12,0),ArmL=(-137,12,0),Head=(-5,0,-18))
    pose(mike,line(8,.58),ArmR=(-31,21,0),ArmL=(-25,-22,0),Head=(-12,0,-23))
    A.place(mike,line(15,.80),1.50,-1.07,0)
    pose(mike,line(16,.69),Head=(10,0,-17),ArmR=(-64,6,0))
    pose(mike,B["handoff"]-1,ArmR=(-68,4,0),Head=(4,0,-35))
    pose(mike,B["slide"]-1,Head=(-4,0,-18),ArmR=(-15,10,0))

    A.place(wayne,1,5.46,S.HALL_Y,-90)
    A.walk(wayne,line(10,.62),line(11)+4,(5.46,S.HALL_Y),WAYNE,cycle=21,swing=23)
    pose(wayne,line(11,.34),ArmL=(-120,-27,0),Head=(-7,0,4),Torso=(-6,0,4))
    pose(wayne,line(11,.77),ArmL=(-34,-25,0),Head=(2,0,-2))
    pose(wayne,line(13,.45),Head=(8,0,-6),ArmL=(-48,-16,0))
    A.walk(wayne,line(14)-5,line(14)+13,WAYNE,(4.98,-2.01),cycle=18,swing=22)

    A.place(dean,1,10.51,S.HALL_Y,-90)
    A.walk(dean,B["footsteps"],B["dean_arrives"],(10.51,S.HALL_Y),DEAN,cycle=25,swing=20)
    pose(dean,line(17,.46),ArmR=(-76,8,0),Head=(1,0,-4),Torso=(3,0,0))
    pose(dean,line(17,.88),ArmR=(-42,18,0),Head=(-4,0,4))
    pose(dean,B["dean_grab"],ArmL=(-53,1,0),Head=(9,0,-5))
    pose(dean,line(18,.30),ArmL=(-49,-4,0),Head=(15,0,1),Torso=(5,0,-5))
    pose(dean,line(18,.91),ArmL=(-47,-7,0),Head=(-6,0,29))

    A.place(dave,1,-1.32,.24,16,z=.79)
    A.pose(dave,1,Torso=(-9,0,-12),ArmL=(-93,-22,0),ArmR=(-36,43,0),LegR=(-12,3,0),LegL=(13,-3,0))
    A.pose(dave,B["cold_freeze"],Torso=(-4,0,-5),ArmL=(-105,-21,0),ArmR=(-58,33,0),LegR=(-7,4,0),LegL=(17,-4,0))
    A.place(dave,B["rewind"],*DAVE,13,z=-1.76)
    rises = (DAVE, (.35,-.68), (2.21,-.86))
    for i,name in enumerate(ALL_GHOSTS):
        actor = c[name]
        start = B["rise"]+i*9
        A.place(actor,start-1,*rises[i],13-19*i,z=-1.76)
        A.place(actor,start,*rises[i],13-19*i,z=-1.76,interp="BEZIER")
        A.place(actor,start+43,*rises[i],13-19*i,z=.27-i*.065,interp="BEZIER")
        A.place(actor,start+60,*rises[i],13-19*i,z=.22-i*.055,interp="BEZIER")
        A.pose(actor,start,Torso=(0,0,-7),ArmR=(-21,18,0),ArmL=(-16,-24,0))
        pose(actor,start+39,Torso=(-6,0,0),ArmR=(-45,7,0),ArmL=(-40,-8,0),Head=(-10,0,10*i))
        if i:
            A.glide(actor,line(12)+2,line(16)-3,(S.ROW_X[i-1],S.ROW_Y[i-1]), yaw1=0,z1=-.007)
            A.pose(actor,line(16)-3,"sit",Head=(5,0,7*(1-2*i)),ArmR=(-36,16,0),ArmL=(-35,-11,0))

    pose(dave,B["disco"],ArmL=(-123,19,0),ArmR=(-30,28,0),Torso=(-10,4,-18),Head=(-8,-4,15),
         LegR=(-23,12,0),LegL=(12,-7,0))
    pose(dave,B["disco"]+18,ArmL=(-139,22,0),ArmR=(-38,31,0),Torso=(-8,4,-23),Head=(-4,-6,14),
         LegR=(-16,9,0),LegL=(9,-7,0))
    pose(dave,line(10),ArmL=(-20,-17,0),ArmR=(-35,16,0),Head=(4,0,-7))
    pose(dave,line(11,.49),ArmR=(-128,-18,0),ArmL=(-20,-19,0),Head=(0,0,22))
    pose(dave,line(12),ArmR=(-40,20,0),ArmL=(-27,-30,0),Head=(0,0,13))
    A.glide(dave,B["phase"]-12,B["phase"]+42,(-1.32,1.32),yaw1=89,z1=.23)
    A.glide(dave,B["phase"]+42,B["phase"]+65,(-1.32,1.84),yaw1=113,z1=.82)
    pose(dave,B["phase"]+38,ArmR=(-40,14,0),ArmL=(-36,-20,0),LegR=(-13,0,0),LegL=(16,0,0),Head=(0,0,17))
    A.place(dave,line(16)-1,-.45,-2.15,91,z=.24)
    A.pose(dave,line(16)-1,Head=(8,0,-5))
    pose(dave,B["sign"]-4,ArmL=(-74,7,0),ArmR=(-14,10,0),Head=(11,0,-7))
    pose(dave,B["sign"]+19,ArmL=(-57,12,0),ArmR=(-16,11,0),Head=(12,0,0))
    A.pose(dave,line(17)-5,ArmL=(-57,12,0),ArmR=(-16,11,0),Head=(12,0,0))
    A.place(dave,line(17)-4,S.ROW_X[0],S.ROW_Y[2],0,z=-.007)
    A.pose(dave,line(17),"sit",ArmR=(-41,12,0),ArmL=(-37,-10,0),Head=(1,0,9))
    A.pose_to(dave,B["raise_hand"]+6,"sit",dur=10,ArmL=(-145,20,0),ArmR=(-39,15,0),Head=(-3,0,-12))
    A.pose(dave,line(19)-1,"sit",ArmL=(-145,20,0),ArmR=(-39,15,0),Head=(-3,0,-12))
    A.place(dave,line(19),1.61,2.07,68,z=.28)
    A.pose(dave,line(19),ArmR=(-62,9,0),ArmL=(-48,14,0),Head=(1,0,6),Torso=(2,0,-4))
    pose(dave,B["chair_stack"]-3,ArmR=(-53,6,0),ArmL=(-46,13,0),Head=(6,0,-6))
    pose(dave,B["chair_stack"]+12,ArmR=(-31,15,0),ArmL=(-37,-17,0),Head=(-8,0,-23))

    for i,chair in enumerate(chairs[:-1]):
        move(chair,line(19),(S.STACK[0],S.STACK[1]-.038*i,.118*i),yaw=0,interpolation="CONSTANT")
    resting = (S.STACK[0],S.STACK[1]-.038*5,.118*5)
    final_chair = chairs[-1]
    move(final_chair,line(19)-1,tuple(final_chair.location),yaw=0,interpolation="CONSTANT")
    move(final_chair,line(19),(S.STACK[0]+.09,S.STACK[1]-.06,1.01),yaw=13)
    move(final_chair,B["chair_stack"],resting,yaw=0,interpolation="CONSTANT")


def objects(sc, c, fx):
    mir, mike, kc, dean, dave = (c[k] for k in ("Mir","Michael","KC","Dean","GhostDave"))
    horn = P.horn(fx)
    A.hide(horn,1,True)
    A.hide(horn,line(4)-3,False)
    anchor = hand_anchor(fx,mir,"R","Mir Horn Grip",(0,-.035,-.015),(57,0,23))
    span(horn,anchor,"Held by Mir before flashback",line(4)-3,B["closet_in"])
    span(horn,anchor,"Held by Mir after closet pickup",B["closet_grab"],line(19))
    match_at(sc,horn,anchor,B["closet_in"],B["closet_grab"])
    A.key(horn,"location",1,horn.location,"CONSTANT")
    A.key(horn,"rotation_euler",1,horn.rotation_euler,"CONSTANT")
    move(horn,line(19),(-.95,-2.47,.19),yaw=27,interpolation="CONSTANT")
    trigger = bpy.data.objects["Megaphone Trigger"]
    pos = tuple(trigger.location)
    A.key(trigger,"location",B["horn_click"]-4,pos)
    A.key(trigger,"location",B["horn_click"],(pos[0],pos[1]+.028,pos[2]))
    A.key(trigger,"location",B["blast"]+15,pos)

    clipboard, signatures, tallies = P.clipboard(fx)
    mike_anchor = hand_anchor(fx,mike,"R","Michael Clipboard Grip",(0,-.141,.017),(27,0,-6))
    kc_anchor = hand_anchor(fx,kc,"L","KC Clipboard Grip",(0,-.12,.04),(50,0,5))
    dean_anchor = hand_anchor(fx,dean,"L","Dean Clipboard Grip",(0,-.135,.046),(48,0,90))
    clip_down = (TABLE[0]+.205,TABLE[1]+.034,TABLE[2]+.016)
    slide_end = (TABLE[0]-.18,TABLE[1]-.041,TABLE[2]+.016)
    slide, down = B["slide"], B["clipboard_down"]+7
    handoff = B["handoff"]
    aim_arm(sc,mike,"R",down-1,(clip_down[0],clip_down[1]+.19,clip_down[2]+.20))
    for start, stop, hand, label in (
        (1,down,mike_anchor,"Initial clipboard"),
        (handoff-12,handoff,mike_anchor,"Michael picks up clipboard"),
        (handoff,slide,kc_anchor,"KC receives attendance"),
        (line(18)-18,B["dean_grab"],kc_anchor,"KC takes signed attendance"),
        (B["dean_grab"],END+1,dean_anchor,"Dean checks signed attendance"),
    ):
        span(clipboard,hand,label,start,stop)
    move(clipboard,down-1,clip_down,yaw=0,interpolation="CONSTANT")
    move(clipboard,slide,clip_down,yaw=0)
    move(clipboard,slide+17,slide_end,yaw=-7,interpolation="CONSTANT")
    for i,sig in enumerate(signatures[3:]):
        A.hide(sig,1,True)
        A.hide(sig,B["sign"]+round(i*.145*A.FPS),False)
    for i,tally in enumerate(tallies):
        A.hide(tally,1,i != 0)
        if i:
            A.hide(tally,B["sign"]+round((i-1)*.145*A.FPS),False)
        if i < 9:
            A.hide(tally,B["sign"]+round(i*.145*A.FPS),True)
    simple_pen = P.pen(fx)
    y = slide_end[1]+.106-3*.026
    pen_start = (slide_end[0]-.12,y,slide_end[2]+.028)
    hide_span(simple_pen,B["sign"]-7,line(18)-12)
    A.key(simple_pen,"rotation_euler",B["sign"]-7,A.rad((10,-22,0)))
    move(simple_pen,B["sign"]-7,(pen_start[0]-.025,pen_start[1],pen_start[2]+.095))
    move(simple_pen,B["sign"],pen_start)
    move(simple_pen,B["sign"]+5,(pen_start[0]+.084,pen_start[1]-.007,pen_start[2]))
    move(simple_pen,B["sign"]+16,(pen_start[0]+.115,pen_start[1]-.032,pen_start[2]+.060))
    A.key(simple_pen,"rotation_euler",B["sign"]+26,A.rad((88,0,0)))
    move(simple_pen,B["sign"]+26,(slide_end[0]+.31,slide_end[1]+.15,TABLE[2]+.023))
    aim_arm(sc,dave,"L",B["sign"]+4,(pen_start[0]+.065,pen_start[1]-.02,pen_start[2]+.20))
    book = props_ep03.code_book(fx,"Michael Code Book")
    book_anchor = hand_anchor(fx,mike,"L","Michael Book Grip",(.027,-.069,-.135),(16,0,-4))
    span(book,book_anchor,"Michael holds code book",1,down)
    move(book,down,(.80,-2.24,TABLE[2]+.032),yaw=17,interpolation="CONSTANT")
    return clipboard


def spectral(sc, fx, c, light):
    halo = emit_mat("Spectral Shockwave", (.06,.84,1.0), 3.5)
    for i in range(3):
        beginning = B["blast"]+5*i
        ring = rig.torus(f"Megaphone Floor Ripple {i+1}",fx,1,.008,(-1.28,-1.22,.022+i*.007),halo,None,seg=88,rseg=6)
        ring["noclip"] = True
        hide_span(ring,beginning,beginning+38)
        A.key(ring,"scale",beginning,(.17,.17,.43))
        A.key(ring,"scale",beginning+36,(3.63,3.63,.42),"LINEAR")
    for i,name in enumerate(ALL_GHOSTS):
        root = c[name]["Root"]
        trail = P.particles(fx, f"{name} Rise Motes", (0,0,.57), 22 if i == 0 else 14, 83+i*7)
        trail.parent = root
        hide_span(trail,B["rise"]+i*9+12,B["rise"]+86)
        A.key(trail,"rotation_euler",B["rise"],(0,0,0))
        A.key(trail,"rotation_euler",B["rise"]+89,(.16,.15,1.4))
    crossing = P.particles(fx,"Ping Pong Phasing Sparks",(0,0,.60),24,31)
    crossing.parent = c["GhostDave"]["Root"]
    hide_span(crossing,B["phase"]-7,B["phase"]+47)
    A.key(crossing,"rotation_euler",B["phase"]-7,(0,0,0))
    A.key(crossing,"rotation_euler",B["phase"]+47,(.1,.04,1.45))
    A.light_key(light,1,43,"CONSTANT")
    A.light_key(light,B["rewind"]+12,0,"CONSTANT")
    A.light_key(light,B["blast"]-1,0)
    A.light_key(light,B["blast"]+7,69)
    A.light_key(light,B["rise"]+30,37)
    A.light_key(light,B["phase"]+22,49)
    A.light_key(light,B["phase"]+55,28)
    A.light_key(light,line(17)-2,9)
    A.light_key(light,line(19),27)
    move(light,1,(-1.15,.13,1.28),interpolation="CONSTANT")
    move(light,B["phase"]+45,(-1.33,1.20,.94))
    move(light,line(16)-1,(.44,-2.51,1.14),interpolation="CONSTANT")
    move(light,line(17),(.81,1.65,1.33),interpolation="CONSTANT")
    move(light,line(19),(2.37,2.03,1.19),interpolation="CONSTANT")


def faces(c):
    f = A.Faces(c,END)
    speakers = {3:"KC",4:"Mir",5:"Michael",6:"Mir",7:"Michael",9:"GhostDave",10:"KC",11:"Wayne",
                12:"KC",13:"Wayne",15:"Mir",16:"KC",17:"Dean",18:"KC"}
    for n,who in speakers.items():
        row = LINES[n]
        f.lipsync(who,str(AUD / row["file"]),row["start"],gain=1.05)
    f.expr("KC",1,B["rewind"]+6,eyes=5,mouth=5)
    f.expr("KC",line(7,1),line(12,1),eyes=5,mouth=3)
    f.expr("KC",line(16),line(18,1),eyes=4)
    f.expr("KC",line(19),END,eyes=3,mouth=4)
    f.expr("Michael",line(5),line(6),eyes=4)
    f.expr("Michael",line(7)-5,B["horn_click"],eyes=2,mouth=3)
    f.expr("Mir",B["closet_out"],line(6,1),eyes=3,mouth=4)
    f.expr("Mir",line(14,1),line(16),eyes=5,mouth=5)
    f.expr("Dean",1,END,eyes=2,mouth=3)
    f.expr("GhostDave",1,END,eyes=3,mouth=0)
    f.expr("GhostAndre",1,END,eyes=3,mouth=7)
    f.expr("GhostTina",1,END,eyes=4,mouth=0)
    f.finalize(seed=1984)


def cameras(sc, c, room, office, hall):
    camera_data = bpy.data.cameras.new("Episode 6 portrait lens")
    camera_data.clip_start, camera_data.clip_end = .042, 120
    camera = bpy.data.objects.new("Episode Camera", camera_data)
    sc.collection.objects.link(camera)
    sc.camera = camera
    cam = A.Camera(camera)
    ghost = "GhostDave"
    trio = ("KC","Mir","Michael")
    audience = (ghost,"GhostAndre","GhostTina")
    shots = [
        (1,(-1.91,-2.88,1.68),(-1.57,-.18,1.54),17,("KC",ghost),None),
        (B["cold_freeze"]-5,(-1.40,-2.83,1.57),(-1.86,-1.47,1.13),29,("KC",),"KC"),
        (B["rewind"],(1.26,-1.20,2.27),(1.24,1.11,1.05),18,(),None),
        (line(2,.47),(1.39,-.46,1.72),(1.23,2.79,1.67),34,(),None),
        (line(2,.80),(1.58,-2.82,1.56),(1.10,-1.44,.97),28,("Michael",),"Michael"),
        (line(3)-2,(.53,-2.92,1.61),(-.59,-1.23,1.04),29,("KC",),"KC"),
        (line(4)-3,(-1.53,-2.91,1.53),(-1.59,-1.28,1.02),26,("Mir",),"Mir"),
        (B["closet_in"],(31.08,.14,1.62),(31.44,1.49,1.37),19,("Mir",),None),
        (B["closet_grab"]-9,(32.04,.67,1.75),(31.70,1.51,1.21),23,("Mir",),None),
        (B["closet_out"],(-1.44,-2.92,1.50),(-1.75,-1.38,1.16),29,("Mir",),"Mir"),
        (line(5)-3,(1.69,-2.89,1.59),(1.16,-1.16,1.13),29,("Michael",),"Michael"),
        (line(6)-2,(-1.25,-2.84,1.53),(-1.70,-1.28,1.15),29,("Mir",),"Mir"),
        (line(7)-2,(.92,-2.88,1.58),(1.09,-1.16,1.16),32,("Michael",),"Michael"),
        (B["horn_click"]-3,(-2.74,-2.17,1.24),(-1.99,-1.75,1.16),24,("Mir",),None),
        (B["blast"]+5,(.01,-2.92,1.78),(-.42,-.55,.96),18,trio,None),
        (B["rise"]-4,(.45,-2.95,2.16),(.36,-.61,.97),10.5,audience,None),
        (line(8,.56),(.22,-2.95,1.96),(.37,-.73,1.13),11.8,audience,None),
        (line(9)-3,(-1.46,-2.68,1.97),(-1.48,-.83,1.44),26,(ghost,),ghost),
        (line(10)-3,(.18,-2.88,1.56),(.13,-.57,1.10),32,("KC",),"KC"),
        (line(11)-4,(2.36,-1.95,1.57),(4.23,-1.51,1.09),28,("Wayne",),"Wayne"),
        (line(11,.66),(-.49,-2.80,1.62),(-1.45,-.84,1.26),23,(ghost,),ghost),
        (line(12)-2,(.65,-2.88,1.65),(.11,-.53,1.07),29,("KC",),"KC"),
        (B["phase"]-2,(.38,.04,1.62),(-1.37,.61,.98),15,(ghost,),None),
        (line(13)-3,(2.44,-1.96,1.57),(4.22,-1.52,1.14),29,("Wayne",),"Wayne"),
        (line(14)-5,(5.02,-1.93,1.18),(9.27,-1.51,1.05),27,("Dean",),"Dean"),
        (line(14,.78),(4.17,-1.90,1.55),(6.76,-1.51,1.13),25,("Dean",),"Dean"),
        (line(15)-4,(-.40,-2.88,1.53),(-1.45,-1.27,1.10),27,("Mir",),"Mir"),
        (line(15,.70),(2.17,-2.92,1.03),(2.96,-2.66,.38),25,(),None),
        (line(16)-3,(.61,-2.90,1.57),(.55,-1.18,1.06),21,("KC","Michael"),None),
        (B["slide"]-5,(-.51,-2.73,1.62),(.63,-2.10,.92),26,("KC",),None),
        (B["sign"]-4,(.270,-2.33,1.73),(.273,-2.14,.888),31,(ghost,),None),
        (line(17)-4,(.43,-1.99,1.61),(2.77,-1.45,1.16),29,("Dean",),"Dean"),
        (line(17,.59),(1.22,-1.13,1.74),(1.05,1.10,1.05),19,audience,None),
        (line(18)-4,(1.79,-2.95,1.53),(2.10,-1.48,1.07),22,("KC","Dean"),None),
        (line(18,.42),(1.99,-2.13,1.66),(2.14,-1.91,.88),23,("Dean",),None),
        (B["raise_hand"]-1,(.97,.06,1.43),(.58,2.08,1.07),25,audience,ghost),
        (line(19),(1.36,.60,1.68),(2.12,2.34,1.24),19,(ghost,),None),
        (B["chair_stack"]+9,(.67,-2.89,1.74),(.66,-.70,1.12),26,("KC","Mir"),None),
    ]
    review = []
    for index,(first,pos,target,lens,visible,subject) in enumerate(shots):
        stop = shots[index+1][0] if index+1 < len(shots) else END+1
        if stop-first < 3 or len(visible) > 5:
            raise ValueError(f"Invalid coverage at frames {first}-{stop}: {visible}")
        for name,actor in c.items():
            for ob in (actor["Root"], *actor["Root"].children_recursive):
                if ob.get("actor") == name:
                    A.key(ob,"hide_render",first,name not in visible,"CONSTANT")
                    A.key(ob,"hide_viewport",first,name not in visible,"CONSTANT")
        office_shot = B["closet_in"] <= first < B["closet_out"]
        hall_shot = line(14)-5 <= first < line(15)-4
        for ob in office.objects:
            A.key(ob,"hide_render",first,not office_shot,"CONSTANT")
        for ob in room.objects:
            A.key(ob,"hide_render",first,office_shot or hall_shot,"CONSTANT")
        for ob in hall.objects:
            A.key(ob,"hide_render",first,office_shot,"CONSTANT")
        drift = (Vector(target)-Vector(pos)).normalized()*min(.082,.032*(stop-first)/30)
        cam.shot(first,stop,pos,target,lens,pos1=tuple(Vector(pos)+drift),subject=subject)
        review.append((first+stop)//2)
    sc["review_frames"] = json.dumps(review)
    sc["cover_frame"] = B["raise_hand"]+10
    sc["phase_from"] = B["phase"]-16
    sc["phase_to"] = B["phase"]+65
    sc["rewind_frame"] = B["rewind"]


def main():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj,do_unlink=True)
    sc = bpy.context.scene
    sets.world_and_render(sc)
    sc.frame_start, sc.frame_end = 1,END
    sc.render.resolution_percentage = 67
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 91
    sc.render.threads_mode, sc.render.threads = "FIXED",4
    sc.eevee.use_raytracing = False
    sc.eevee.use_fast_gi = False
    sc.eevee.taa_render_samples = 6
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = .09
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = .20
    room, office, hall, kc_chair, chairs, cyan = S.build()
    for chair in chairs:
        A.key(chair,"location",1,tuple(chair.location),"CONSTANT")
        A.key(chair,"rotation_euler",1,tuple(chair.rotation_euler),"CONSTANT")
    fx = coll("Episode 6 Props and Effects")
    cast = {name:rig.build(name) for name in ("KC","Mir","Michael","Wayne","Dean")}
    for i,name in enumerate(ALL_GHOSTS):
        cast[name] = P.ghost(name,i,coll("Class of 1984"))
    people(sc,cast,kc_chair,chairs)
    objects(sc,cast,fx)
    spectral(sc,fx,cast,cyan)
    faces(cast)
    cameras(sc,cast,room,office,hall)
    for label, frame in B.items():
        sc.timeline_markers.new(label.replace("_"," ").title(),frame=frame)
    sc.frame_set(1)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"ep06.blend"))


LOGS.mkdir(parents=True,exist_ok=True)
try:
    main()
    (LOGS/"build.log").write_text(f"OK, {END} frames\n",encoding="utf-8")
except Exception:
    (LOGS/"build.log").write_text(traceback.format_exc(),encoding="utf-8")
    raise
