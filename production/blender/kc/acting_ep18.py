"""Frame-locked R6 performances and prop contact for No Yelling on Game Night."""
import math
import random

import bpy
from mathutils import Matrix, Vector

from . import anim as A, rig, walk_ep11
from .acting_ep12 import aim_hand, snap
from .acting_ep13 import cast_assets as returning_cast
from .effects_ep12 import show
from .props_ep18 import CAN_SPOTS, PHONE_DOCK, SWITCH_DOCK, line_curve, world
from .sets_ep04 import color
from .sets_ep06 import label
from .sets_ep18 import ENTRY, FRONT, GROUND, SEATS
from .util import box, cyl, emit_mat, empty, sphere

COLD = {"KC":(-2.12,.82,29), "Michael":(-3.54,.49,47),
        "Mir":(2.36,1.54,-53), "Wayne":SEATS["Wayne"], "Caldie":(.53,.96,1)}
MIR_END = (.40-1.2192,1.53,-13)
CUP_READY = (1.76,.22,-12)
SWITCH_READY = (2.74,1.30,154)
DOCK_READY = (3.40,1.19,-150)


def build_cast():
    actors = returning_cast()
    for unused in ("Maya","Dean"):
        root = actors.pop(unused)["Root"]
        for obj in (*root.children_recursive,root):
            bpy.data.objects.remove(obj,do_unlink=True)
    rig.SKIN["Caldie"] = rig.srgb("754A3D")
    rig.CAST["Caldie"] = dict(face="kc",hair="none",hair_col=rig.srgb("201524"),
                             shirt=rig.srgb("7452A6"),sleeves="long",
                             pants=rig.srgb("293042"),pants_kind="canvas",pants_len="long",cargo=True,
                             shoes=rig.srgb("F0EDF3"),sole=rig.srgb("DAD3DD"),shoe_h=.135)
    caldie=actors["Caldie"]=rig.build("Caldie")
    col=caldie["Root"].users_collection[0]
    hair=color("Caldie braid black","201724")
    edge=color("Caldie raised braid highlight","392933")
    lilac=color("Caldie lavender braid cuffs","926DB4",rough=.42)
    gold=color("Caldie gold braid cuffs","C09553",metal=.60)
    hoodie=color("Caldie ribbed lavender hoodie","7452A6")
    pale=color("Caldie print mint paint","AEF0D7")
    dark=color("Caldie print indigo","3C2C60")
    head,torso=caldie["Head"],caldie["Torso"]
    # Hair cap fixed 2026-12-10 (Kendal: "fix Caldie's hair"). The old flattened sphere sat inside the head's top
    # rim, so a ring of scalp and the head's pale top edge showed through. Now: the same full cap + back piece the
    # rig gives every other haired character, wrapped around the rim, with the braids hanging from it.
    top=rig.HEAD_H+.005;r=rig.HEAD_R+.016
    cap=cyl("Braided hair cap",col,r,.12,(0,.004,top-.052),hair,head,verts=32)
    bevel=cap.modifiers.new("Bevel",'BEVEL');bevel.width=.05;bevel.segments=4;bevel.limit_method='ANGLE'
    back=cyl("Braided hair back",col,r-.001,.31,(0,.045,top-.175),hair,head,verts=32);back.scale=(1,.9,1)
    for k in range(-3,4):   # raised braid rows front-to-back over the cap, so it reads as braids, not a beanie
        x=k*.046;half=math.sqrt(r*r-x*x)
        row=[(x,-half*.93,top-.006),(x,-half*.7,top+.012),(x,0,top+.017),
             (x,half*.7,top+.012),(x,half*.9,top-.014),(x,half+.004,top-.07)]
        line_curve("Braided cap row",col,row,edge,.013,head)
    braids=[]
    for i in range(11):
        t=math.radians(-23+22.6*i)
        x,y=math.cos(t),math.sin(t)
        root=empty(f"Caldie braid swing {i:02d}",col,(.172*x,.167*y+.019,.286),head,.035)
        length=.34+.077*math.sin(i*1.8)**2
        curve=[(0,0,0),(.035*x,.027*y,-.055),(.051*x,.050*y,-length*.42),
               (.073*x-.010,.057*y+.018,-length*.77),(.081*x,.061*y+.027,-length)]
        line_curve("Braided plait main",col,curve,hair,.026,root)
        line_curve("Fine plait highlight",col,[(a+.012,b-.013,c) for a,b,c in curve],edge,.006,root)
        for c in range(7):
            part=(c+1)/8
            sphere("Raised braid knit",col,.018,(.078*x*part,.059*y*part,-length*part),hair,root,
                   scale=(1.,1.,.72),segs=8)
        cyl("Small cuff on braid",col,.022,.019,(.080*x,.061*y+.027,-length+.025),gold if i%3 else lilac,root,verts=10)
        braids.append((root,x,y))
    sphere("Relaxed hoodie folded hood",col,.212,(0,.130,.543),hoodie,torso,scale=(1.27,.74,.51))
    box("Anime cel pocket patch",col,(.329,.006,.225),(0,-.153,.331),dark,torso,bevel=.010)
    for i in range(3):
        box("Illustration cell registration corner",col,(.033,.006,.033),(-.119,.014-.175,.263+i*.056),
            pale,torso,bevel=.002,rot=(0,math.pi/4,0))
    label(col,"Caldie animator hoodie print","KEYFRAME",(0,-.166,.326),.043,pale,torso,rotation=FRONT)
    for x in (-.086,.086):
        line_curve("Hoodie ivory drawstring",col,((x,-.160,.568),(x*.8,-.162,.477),
                   (x*1.1,-.166,.430)),pale,.007,torso)
    box("Kangaroo pocket seam",col,(.251,.010,.086),(0,-.154,.114),hoodie,torso,bevel=.019)
    return actors,braids


def chair_pose(actor, frame, xy, *, hands=True):
    x,y,yaw=xy
    A.place(actor,frame,x,y,yaw,z=-.171)
    for p in ("LegR","LegL"):
        A.key(actor[p],"location",frame,(actor[p].location.x,0,.6),"CONSTANT")
    A.pose(actor,frame,"sit",interp="CONSTANT",ArmR=(-49,22,3) if hands else (-12,10,0),
           ArmL=(-49,-22,-3) if hands else (-12,-10,0),Torso=(-4,0,0),Head=(7,0,0))


def standing(actor, frame, place, z=GROUND, **pose):
    x,y,yaw=place
    A.place(actor,frame,x,y,yaw,z)
    for p in ("LegR","LegL"):
        A.key(actor[p],"location",frame,(actor[p].location.x,0,.6),"CONSTANT")
    A.pose(actor,frame,interp="CONSTANT",**pose)


def easing(actor, begin, finish, xyz, yaw):
    root=actor["Root"]
    A.key(root,"location",begin,A.cur(root,"location",begin),"BEZIER")
    A.key(root,"rotation_euler",begin,A.cur(root,"rotation_euler",begin),"BEZIER")
    A.key(root,"location",finish,xyz,"CONSTANT")
    A.key(root,"rotation_euler",finish,A.rad((0,0,yaw)),"CONSTANT")


def walk(actor, first, last, points, yaw, carry=(), **kwargs):
    walk_ep11.animate(actor,first,last,points,stride=.45,swing=18,carry=carry,
                      ground=lambda x,y: GROUND,rounding=.31,end_yaw=yaw,**kwargs)


def orient_to(scene, actor, f, side, target):
    # The rig hands sit at the end of straight R6 arms.
    aim_hand(scene,actor,f,side,target)


def low_reach(scene, actor, f, side, target, lean, yaw=0):
    snap(actor,f-4,Torso=(lean,0,yaw),Head=(-6,0,0))
    orient_to(scene,actor,f,side,target)


def play(scene, actors, room, props, plan, braids):
    rows,b,end=plan["lines"],plan["beats"],plan["end"]
    first = lambda n: rows[n-1]["f0"]
    finish = lambda n: rows[n-1]["f1"]

    def at(n,u=.5):
        return first(n)+round((finish(n)-first(n))*u)

    def gaze(actor, f, **kwargs):
        snap(actor,f,**kwargs)

    kc, mir, mike, wayne, caldie=(actors[name] for name in ("KC","Mir","Michael","Wayne","Caldie"))
    standing(kc,1,COLD["KC"],ArmR=(-30,24,2),ArmL=(-85,-28,14),Head=(-13,0,23))
    standing(mike,1,COLD["Michael"],ArmR=(-75,36,9),ArmL=(-34,-24,0),Head=(-16,0,21))
    standing(mir,1,COLD["Mir"],ArmR=(-72,26,-8),ArmL=(-52,-33,18),Head=(-19,0,-21))
    chair_pose(wayne,1,COLD["Wayne"])
    standing(caldie,1,COLD["Caldie"],z=1.036,ArmR=(-56,50,10),ArmL=(-61,-52,-10),
             Head=(-10,4,3),Torso=(-9,-4,2),LegR=(-17,0,0),LegL=(19,0,0))
    for f in range(12,b["cold_freeze"],11):
        u=f/30
        A.key(caldie["Root"],"location",f,(.53+.11*math.sin(u*1.5),.96,1.04+.135*math.sin(u*2.8)),"BEZIER")
        A.key(caldie["Head"],"rotation_euler",f,A.rad((-10+4*math.sin(u*2.9),4*math.sin(u),2)),"BEZIER")
    for part in (caldie["Root"],caldie["Head"]):
        for key in ("location","rotation_euler"):
            A.key(part,key,b["cold_freeze"],A.cur(part,key,b["cold_freeze"]),"CONSTANT")
    for person,actor in actors.items():
        if person!="Caldie":
            chair_pose(actor,first(2),SEATS[person])
            show(actor["Root"],(1,b["black"]))
    standing(caldie,first(2),(ENTRY[0],ENTRY[1]+.35,2),ArmR=(-64,14,0),ArmL=(-47,-19,0))
    standing(caldie,first(5)-3,(*ENTRY,-4),ArmR=(-67,15,2),ArmL=(-48,-20,0),
             Head=(-5,0,-12),Torso=(4,0,-4))
    show(caldie["Root"],(1,first(2)),(first(5)-3,b["exit_clear"]))
    A.door(room["door"],first(5)-2,None,angle=-99,dur=19)
    A.door(room["door"],b["room_clear"]+4,b["room_clear"]+4,angle=-99,dur=13)
    # Door helper's close key must retain the fully open heading until the actor is clear.
    A.key(room["door"],"rotation_euler",b["room_clear"]+4,A.rad((0,0,-99)),"BEZIER")
    A.key(room["door"],"rotation_euler",b["room_clear"]+21,(0,0,0),"CONSTANT")
    A.door(room["door"],b["exit_open"],None,angle=-99,dur=14)
    A.key(room["door"],"rotation_euler",b["exit_close"],A.rad((0,0,-99)),"BEZIER")
    A.key(room["door"],"rotation_euler",b["exit_close"]+13,(0,0,0),"CONSTANT")

    gaze(kc,at(2,.25),Head=(1,0,13),Torso=(10,0,3))
    gaze(kc,at(2,.61),Head=(12,0,-7),Torso=(-6,2,1))
    gaze(mike,at(2,.52),Head=(21,0,19),Torso=(9,2,21))
    gaze(mike,at(3,.24),Head=(0,0,47),Torso=(9,1,26),ArmL=(-74,-19,12))
    gaze(mike,at(3,.81),Head=(7,0,37),ArmL=(-58,-17,-12))
    gaze(wayne,at(4,.13),Head=(5,0,-17),ArmR=(-114,11,22))
    gaze(wayne,b["bite"],Head=(13,3,-15),ArmR=(-127,9,17))
    gaze(wayne,at(4,.63),ArmR=(-84,28,11),Head=(3,0,-42))
    gaze(wayne,at(4,.90),ArmL=(-48,-43,-12),Head=(4,0,-35))
    gaze(kc,first(5)+6,Head=(-5,0,47),Torso=(1,2,16))
    gaze(caldie,at(5,.55),Head=(1,-7,15),Torso=(-7,0,-6))
    gaze(mir,first(5)+5,Head=(-12,0,38),Torso=(-17,2,19),ArmR=(-47,18,0),ArmL=(-47,-18,0))
    gaze(kc,at(6,.35),ArmL=(-84,-36,4),Head=(0,0,41))
    gaze(kc,at(6,.83),ArmL=(-48,-18,4),Head=(10,0,13),Torso=(-6,0,0))
    gaze(wayne,first(6)+12,Head=(0,0,38),ArmR=(-68,27,6))
    walk(caldie,b["entry_walk"],b["switch_set"]-16,
         (ENTRY,(3.78,3.10),(3.79,2.39),(3.76,1.12),DOCK_READY[:2]),DOCK_READY[2],carry=("L","R"))
    for frame,side,target in ((b["switch_set"]-3,"R",SWITCH_DOCK),(b["phone_plug"]-4,"L",PHONE_DOCK)):
        low_reach(scene,caldie,frame,side,target,23)
    gaze(caldie,b["phone_plug"]+8,Head=(13,0,-4),Torso=(13,0,0))
    gaze(caldie,first(6)+16,ArmL=(-51,-14,4),ArmR=(-27,17,0),Head=(7,0,36),Torso=(2,0,7))
    walk(caldie,finish(6)-20,b["stand_at_table"],(DOCK_READY[:2],(3.24,.87),(2.42,.28),CUP_READY[:2]),
         CUP_READY[2],first_yaw=DOCK_READY[2])
    for i,(prefix,side,spot) in enumerate((("can_one","R",CAN_SPOTS[0]),("can_two","R",CAN_SPOTS[1]))):
        if i:
            easing(caldie,b["can_one_down"]+3,b["can_two"]-6,(1.52,.207,GROUND),-16)
        low_reach(scene,caldie,b[prefix],side,spot,21)
        gaze(caldie,b[prefix+"_crack"],Torso=(8,0,2),ArmL=(-96,-8,17),Head=(13,-3,-4))
        gaze(caldie,b[prefix+"_sip"]-5,Torso=(-6,0,3),Head=(-21,0,0),ArmL=(-31,-24,10))
        mouth=world(scene,caldie["Head"],b[prefix+"_sip"])@Vector((0,-.215,.134))
        orient_to(scene,caldie,b[prefix+"_sip"],side,mouth)
        gaze(caldie,b[prefix+"_sip"]+16,Head=(-30,-3,-5),Torso=(-9,0,2))
        low_reach(scene,caldie,b[prefix+"_down"]-7,side,spot,20)
    easing(mir,b["mir_scoot"],b["mir_clear"]-18,(-.21,1.55,-.171),-13)
    easing(mir,b["mir_clear"]-17,b["mir_clear"],(MIR_END[0],1.53,-.171),-13)
    gaze(mir,b["mir_scoot"]+10,LegR=(-85,9,4),LegL=(-85,-12,-1),Head=(-5,0,54),Torso=(-15,-8,22))
    gaze(mir,b["mir_clear"]+3,LegR=(-88,4,0),LegL=(-88,-4,0),Head=(7,0,36),Torso=(-8,-2,7))

    walk(caldie,b["can_two_down"]+5,b["switch_take"]-5,((1.52,.207),(2.35,.30),SWITCH_READY[:2]),
         SWITCH_READY[2])
    low_reach(scene,caldie,b["switch_take"],"R",SWITCH_DOCK,13)
    walk(caldie,b["switch_take"]+5,b["sit"]-14,(SWITCH_READY[:2],(2.10,.91),(1.64,1.06)),-10,carry=("R",))
    easing(caldie,b["sit"]-13,b["sit"],(SEATS["Caldie"][0],1.54,-.171),-10)
    gaze(caldie,b["sit"],LegR=(-88,4,0),LegL=(-88,-4,0),ArmR=(-60,17,15),ArmL=(-64,-17,-9),
         Torso=(2,0,-2),Head=(7,0,0))
    for f,loser in ((b["wayne_ko"],wayne),(b["mir_ko"],mir),(b["michael_ko"],mike)):
        gaze(caldie,f-18,Head=(12,0,-4),Torso=(10,-5,6),ArmR=(-61,22,-2),ArmL=(-57,-21,-12))
        gaze(caldie,f+12,Head=(2,0,6),Torso=(-5,4,-5),ArmR=(-58,18,0),ArmL=(-52,-18,-5))
        gaze(loser,f+8,Head=(-15,4,17),Torso=(-12,5,8),ArmL=(-93,-25,0))
        gaze(loser,f+39,Head=(13,0,8),Torso=(5,0,0),ArmL=(-42,-14,0))
    gaze(caldie,at(8,.52),Head=(-3,0,-21),Torso=(-9,4,-16))
    gaze(kc,at(8,.71),Head=(3,0,19),Torso=(-17,0,-7))
    gaze(kc,b["first_hit"],ArmL=(-57,-17,8),ArmR=(-52,19,3),Head=(12,-5,2))
    gaze(caldie,b["first_hit"]+7,Head=(-12,2,11),Torso=(-10,5,-8))
    gaze(caldie,at(9,.54),Head=(14,0,-12),Torso=(9,4,-9),ArmR=(-57,14,9))
    for f in (b["rematch"]+41,b["second_hit"]-21,b["rematch_ko"]+7):
        gaze(caldie,f,Head=(11,5,-9),Torso=(12,-7,-3),ArmR=(-64,15,6),ArmL=(-66,-15,8))
    gaze(kc,b["second_hit"]+6,Head=(-6,9,13),Torso=(-18,6,0))
    gaze(kc,b["rematch_ko"]+14,Head=(-5,-7,11),Torso=(-14,1,-2))
    gaze(caldie,b["steam"],Head=(23,0,-9),Torso=(17,0,-1),ArmR=(-38,31,17),ArmL=(-37,-34,-17))
    easing(caldie,finish(10),b["ignite"]+14,(1.34,.79,.40),-6)
    gaze(caldie,b["ignite"]+6,LegR=(-13,11,-7),LegL=(17,-7,-6),Torso=(-10,1,-2),
         Head=(-11,0,3),ArmR=(-62,47,7),ArmL=(-67,-43,-12))
    g0,g1=b["ignite"]+14,b["final_game"]
    for f in range(g0,g1,13):
        t=(f-g0)/30
        A.key(caldie["Root"],"location",f,(1.24+.12*math.sin(t*1.6),.81+.080*math.sin(t*2.1),
              .84+.17*math.sin(t*2.8)),"BEZIER")
        A.key(caldie["Root"],"rotation_euler",f,A.rad((3*math.cos(t*2.6),6*math.sin(t*2.0),-6+7*math.sin(t*.8))),"BEZIER")
        A.key(caldie["Head"],"rotation_euler",f,A.rad((-18+7*math.sin(t*3.2),3*math.sin(t*3.1),2)),"BEZIER")
    easing(caldie,b["final_game"],b["furniture_home"]-3,(1.91,.69,GROUND),-17)
    gaze(caldie,b["calm"],ArmR=(-65,18,6),ArmL=(-29,-31,4),Head=(9,0,14),Torso=(6,0,0),
         LegL=(8,0,-2),LegR=(-9,0,2))
    gaze(caldie,b["furniture_home"]-3,LegL=(0,0,0),LegR=(0,0,0),Torso=(2,0,0))
    for person,spot in (("KC",(-1.95,.66,23)),("Mir",(-.82,.83,45)),("Michael",(-3.56,1.04,43))):
        actor=actors[person]
        easing(actor,b["lift"]-23,b["lift"]-5,(*spot[:2],GROUND),spot[2])
        gaze(actor,b["lift"]-6,LegR=(-4,0,0),LegL=(-10,0,0),Torso=(-9,2,4),Head=(-13,0,12))
    gaze(mike,at(11,.28),Head=(7,0,38),ArmR=(-67,25,-15),ArmL=(-42,-20,3),Torso=(8,7,22))
    easing(mike,b["duck"]-4,b["duck"]+11,(-4.16,1.72,.15),55)
    easing(mike,b["duck"]+12,b["shelter"]-6,(-4.08,3.07,-.10),25)
    gaze(mike,b["duck"]+9,Head=(22,-9,17),Torso=(47,-15,17),LegR=(44,13,6),
         LegL=(33,-15,2),ArmR=(-93,52,1),ArmL=(-76,-42,-8))
    gaze(mike,b["shelter"],LegR=(-65,14,0),LegL=(-66,-12,0),Torso=(23,0,9),
         Head=(-5,-9,-14),ArmL=(-93,-34,-9),ArmR=(-90,39,8))
    gaze(mir,at(12,.31),Head=(-9,0,24),Torso=(-8,-11,22),ArmL=(-83,-43,18),ArmR=(-65,28,-14))
    gaze(mir,at(12,.79),Head=(12,8,48),Torso=(4,-8,17),ArmR=(-90,43,9),ArmL=(-66,-32,-5))
    easing(kc,b["smack"]-9,b["smack"]-4,(-1.64,.71,GROUND),17)
    head=world(scene,mir["Head"],b["smack"])@Vector((0,0,.382))
    orient_to(scene,kc,b["smack"],"L",head)
    gaze(mir,b["mir_react"]-7,Head=(24,4,2),Torso=(12,-14,-18),ArmL=(-137,-31,-2),ArmR=(-53,31,0))
    gaze(kc,b["smack"]+10,ArmL=(-58,-20,4),Torso=(11,0,-2),Head=(19,-3,-7))
    gaze(kc,at(13,.53),Torso=(17,-8,0),Head=(23,6,4),ArmR=(-63,17,10),ArmL=(-63,-17,-12))
    gaze(kc,b["walkoff"]+25,Torso=(11,6,-5),Head=(17,-4,-5),ArmR=(-62,24,10),ArmL=(-53,-19,-3))
    gaze(kc,b["final_game"]+7,Head=(-13,0,3),Torso=(-13,6,-3),ArmL=(-36,-28,-9))
    for who,spot in (("KC",(-1.66,1.53,15)),("Mir",MIR_END),("Michael",SEATS["Michael"])):
        actor=actors[who]
        # Let the cushions settle first, then slide into the seated pose between coverage cuts.
        f=b["furniture_home"]
        if who=="Michael":
            chair_pose(actor,first(14),spot)
        else:
            easing(actor,f+1,first(14)+14,(*spot[:2],-.171),spot[2])
        gaze(actor,first(14)+14,LegR=(-88,4,0),LegL=(-88,-4,0),Head=(4,0,34 if who!="Michael" else 25),
             Torso=(0,0,6),ArmL=(-31,-20,0),ArmR=(-44,16,0))
    walk(caldie,b["furniture_home"],b["phone_unplug"]-6,((1.91,.69),(2.55,.96),(2.68,1.32)),132,carry=("R",))
    low_reach(scene,caldie,b["phone_unplug"],"L",PHONE_DOCK,17)
    gaze(caldie,b["wave"]-10,ArmL=(-62,-11,-3),Torso=(5,0,-2),Head=(-4,-5,12))
    gaze(caldie,b["wave"],ArmL=(-147,-28,-29),Torso=(-5,0,-8),Head=(5,0,11))
    gaze(caldie,b["wave"]+9,ArmL=(-151,-43,12),Head=(2,0,-11))
    wave_hand = caldie.hand("L")
    fingers=empty("Caldie peace gesture",wave_hand.users_collection[0],(0,0,0),wave_hand,.04)
    finger_tone=color("Caldie peace sign skin","754A3D")
    for x in (-.029,.029):
        box("Raised finger",wave_hand.users_collection[0],(.034,.055,.103),(x,0,-.083),
            finger_tone,fingers,bevel=.012,rot=(0,x*4,0))
    show(fingers,(b["wave"]-3,b["wave"]+17))
    walk(caldie,b["exit_walk"],b["exit_clear"]-1,
         ((2.68,1.32),(2.58,.94),(3.75,1.11),(3.88,2.09),(3.84,3.23),(3.79,5.18)),
         178,carry=("R",))
    gaze(wayne,at(15,.38),Head=(1,0,-26),Torso=(5,0,-19),ArmR=(-96,33,-7))
    gaze(wayne,b["worms_empty"],Head=(7,-4,-33),ArmR=(-101,29,-8))
    for person,actor in (("KC",kc),("Michael",mike),("Mir",mir)):
        gaze(actor,b["last_look"]-2,Head=(4,0,42 if person!="Mir" else 54),Torso=(3,3,8))
    animate_braids(braids,b)
    return {"Caldie":[(1,first(2)),(first(5)-3,b["exit_clear"])],
            **{name:[(1,b["black"])] for name in actors if name!="Caldie"}}


def animate_braids(braids,b):
    for j,(obj,x,y) in enumerate(braids):
        for start,end in ((1,b["cold_freeze"]),(b["ignite"],b["final_game"])):
            if start>1:
                A.key(obj,"rotation_euler",start-8,(0,0,0),"BEZIER")
            for f in range(start,end+1,11):
                swirl=math.sin(f*.17+j*.61)
                A.key(obj,"rotation_euler",f,A.rad((y*(28+13*swirl),-x*(37+17*swirl),13*swirl)),"BEZIER")
        A.key(obj,"rotation_euler",b["rewind"],(0,0,0),"CONSTANT")
        A.key(obj,"rotation_euler",b["calm"],(0,0,0),"CONSTANT")


def contacts(scene,actors,room,props,plan):
    b,rows=plan["beats"],plan["lines"]
    first=lambda n:rows[n-1]["f0"]
    caldie=actors["Caldie"]
    for key,person,side,offset in (("kc","KC","R",(.131,0,-.012)),("mir","Mir","R",(.132,0,-.012)),
                                   ("michael","Michael","R",(.129,0,-.012)),("bag","Wayne","R",(.038,-.061,-.028))):
        held=props[key]
        a=actors[person]
        held.held(scene,a,side,1,offset,(0,0,8 if key=="bag" else 0))
    wayne=actors["Wayne"]
    props["wayne"].held(scene,wayne,"L",first(5)-3,(-.12,0,-.010),(0,0,-40))
    show(props["wayne"].root,(first(5)-3,b["black"]))
    props["bag"].root["continuity"] = "The same neon bag is held by Wayne through the final line."
    show(props["worms"],(1,b["bite"]+9))
    gummy=empty("Wayne's visible gummy bite",props["col"],(0,-.221,.122),wayne["Head"],.03)
    tint=color("Gummy bite neon pink","ED507F",rough=.32)
    for n in range(3):
        line_curve("Gummy bite curling ropes",props["col"],((-.045+n*.041,0,-.012),
                   (-.042+n*.041,-.014,-.038),(-.016+n*.041,-.018,-.043)),tint,.010,gummy)
    show(gummy,(b["bite"]-3,b["bite"]+13),(b["bite"]+21,b["bite"]+25))

    switch=props["switch"]
    first_link=switch.held(scene,caldie,"R",first(5)-3,(.094,.010,-.028),(4,-5,9))
    fd=b["switch_set"]
    switch.release(scene,first_link,fd-3)
    switch.rest(fd,SWITCH_DOCK,A.rad((-90,0,9)))
    link=switch.attach(scene,caldie.hand("R"),b["switch_take"],notes="switch pickup from charger table")
    switch.root["reused"] = True
    show(switch.root,(first(5)-3,b["exit_clear"]))

    phone=props["phone"]
    link=phone.held(scene,caldie,"L",first(5)-3,(-.020,-.036,-.040),(0,0,9))
    plug,unplug=b["phone_plug"],b["phone_unplug"]
    phone.release(scene,link,plug-5)
    phone.rest(plug,PHONE_DOCK,A.rad((-90,0,0)))
    link=phone.attach(scene,caldie.hand("L"),unplug,notes="phone pickup and charger disconnect")
    pocket=empty("Caldie phone pocket socket",caldie["Torso"].users_collection[0],(.34,.04,-.13),caldie["Torso"],.04)
    appear=b["wave"]-9
    phone.release(scene,link,appear-7)
    pocket_world=world(scene,pocket,appear)
    phone.rest(appear,pocket_world.translation,pocket_world.to_euler())
    phone.attach(scene,pocket,appear,notes="phone stowed in cargo pocket")
    show(phone.root,(first(5)-3,appear))
    show(props["charge_icon"],(plug,unplug))
    show(props["cable_connected"],(plug,unplug))
    show(props["cable_loose"],(1,plug),(unplug,b["black"]))

    for index,((can,tab),prefix,rest) in enumerate(zip(props["cans"],("can_one","can_two"),CAN_SPOTS)):
        take,drop=b[prefix],b[prefix+"_down"]
        can.rest(1,rest)
        grip=can.attach(scene,caldie.hand("R"),take,notes=f"energy drink {index+1} pickup")
        can.release(scene,grip,drop-7)
        can.rest(drop,rest,A.rad((0,0,(index+1)*16)))
        can.attach(scene,room["table"],b["lift"]-10,notes="can at rest on lifting table")
        A.key(tab,"rotation_euler",b[prefix+"_crack"]-4,(0,0,0),"BEZIER")
        A.key(tab,"rotation_euler",b[prefix+"_crack"]+2,A.rad((0,32,0)),"CONSTANT")
    return {key: p.history for key,p in props.items() if hasattr(p,"history")} | {
        f"drink_{i+1}":can.history for i,(can,_tab) in enumerate(props["cans"])
    }


def expressions(actors,plan,audio):
    rows,b=plan["lines"],plan["beats"]
    first,finish=lambda n: rows[n-1]["f0"],lambda n: rows[n-1]["f1"]
    faces=A.Faces(actors,plan["end"]-1)
    for person,eyes,mouth in (("KC",3,4),("Michael",5,5),("Mir",5,6),("Caldie",4,5),("Wayne",6,7)):
        faces.expr(person,1,first(2)-1,eyes,mouth)
    for person,start,last,eyes,mouth in (
        ("Michael",first(3),finish(4),4,4),("Wayne",first(4),first(5),6,7),
        ("Caldie",first(5),finish(6),0,8),("Mir",first(5),b["mir_clear"]+18,5,6),
        ("Caldie",b["sit"],b["first_hit"]+2,6,8),("KC",first(8),b["first_hit"]+7,6,8),
        ("Caldie",b["first_hit"]+3,finish(9),3,4),("KC",b["second_hit"],first(10)-1,2,3),
        ("Caldie",first(10),b["final_game"]-1,4,4),("Caldie",b["ignite"],b["calm"],4,5),
        ("Michael",b["ignite"],first(14)-1,5,5),("Mir",b["ignite"],first(12)-1,5,6),
        ("Mir",first(12),b["smack"],2,3),("Mir",b["smack"]+1,b["final_game"],5,6),
        ("KC",first(13),b["final_game"],3,4),("Caldie",b["calm"],b["exit_clear"],2,8),
        ("Wayne",first(15),b["black"],6,7),("Michael",b["last_look"],b["black"],4,4),
        ("Mir",b["last_look"],b["black"],4,7),("KC",b["last_look"],b["black"],6,7),
    ):
        faces.expr(person,start,last,eyes,mouth)
    for row in rows:
        if not row["vo"]:
            faces.lipsync(row["speaker"],str(audio/row["file"]),row["start"],gain=1.06)
    faces.finalize(seed=180)
    mir=actors["Mir"]
    sweat=emit_mat("Mir's cel-animated PanicSweat",rig.srgb("63D7FF"),1.25)
    for i in range(3):
        drop=sphere("Mir PanicSweat decal",mir["Head"].users_collection[0],.016,
                    (.095+i*.030,-.203+.015*i,.243+.025*i),sweat,mir["Head"],scale=(.72,.32,1.61))
        show(drop,(first(5)+6,b["mir_clear"]+19),(b["ignite"]+16,b["calm"]))
