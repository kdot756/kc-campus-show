"""Blender production scene for EP23, All Day, Every Day."""
import hashlib
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from ep12 import scene_audio
from kc import anim as A, sets, sets_ep23 as S, walk_ep11 as W
from kc.acting_ep12 import add_armatures, aim_hand, snap
from kc.acting_ep13 import mark
from kc.acting_ep19 import finalize_stable
from kc.camera_ep12 import Coverage, WIDE, OTS, ECU, TRACK
from kc.effects_ep12 import show
from kc.props_ep18 import world
from kc.util import box, coll, cyl, emit_mat, empty
from kc.rig import srgb

AUDIO=HERE.parents[1]/"Audio/EP23"
SCRIPT=HERE.parents[1]/"Scripts/ep23_all_day_every_day_KC.md"
REPORT=HERE/"renders/EP23"
P=json.loads((AUDIO/"timeline.json").read_text(encoding="utf8"))
ROWS,B,END=(P[k] for k in ("lines","beats","end"))
K0=S.DORM_KC
M0=S.DORM_MICHAEL
MIR=(-2.98,.0)
CAP="Captain Redbeard"


def line(n,t=0):
    a,z=ROWS[n-1]["f0"],ROWS[n-1]["f1"]
    return a+round((z-a)*t)


def yaw(origin,target):
    return A.face_toward(*origin[:2],*target[:2])


def stance(actor,f,at,facing=None,*,z=.018,**pose):
    mark(actor,f,*at,yaw(at,facing) if isinstance(facing,tuple) else facing or 0,z=z,**pose)


def position(actor,a,z,start,stop,face=None,curve="BEZIER"):
    A.key(actor["Root"],"location",a,start,curve)
    A.key(actor["Root"],"location",z,stop,"CONSTANT")
    if face is not None:
        A.key(actor["Root"],"rotation_euler",z,(0,0,math.radians(face)),"CONSTANT")


def walk(actor,a,z,route,target,ground=lambda x,y:.018,stride=.56,carry=()):
    angle=math.degrees(A.cur(actor["Root"],"rotation_euler",a)[2])
    W.animate(actor,a,z,route,ground=ground,first_yaw=angle,end_yaw=yaw(route[-1],target),
              stride=stride,swing=26,lift=.095,carry=carry)


def jump(actor,a,z,start,stop,height):
    for f in range(a,z+1):
        t=(f-a)/(z-a)
        x,y,h=Vector(start).lerp(Vector(stop),t)
        A.key(actor["Root"],"location",f,(x,y,h+height*4*t*(1-t)),"LINEAR")


def block(scene,cast,hinge):
    kc,mir,mi,w,cap=(cast[k] for k in ("KC","Mir","Michael","Wayne",CAP))
    hold=dict(ArmR=(-67,11,0),ArmL=(-67,-11,0))
    seated=dict(LegR=(-87,4,0),LegL=(-87,-4,0))
    cold_k,cold_m,cold_x,cold_c=(45.45,4.50),(47.33,4.72),(46.76,6.91),(45.97,5.91)
    for actor,spot,foe in ((kc,cold_k,cold_c),(mir,cold_m,cold_c),(mi,cold_x,cold_k),(cap,cold_c,cold_k)):
        stance(actor,1,spot,(-39 if actor is mir else 46) if actor in (kc,mir) else foe,z=1.22,**hold)
    snap(mi,17,Torso=(14,0,0),Head=(-14,0,0),ArmR=(-83,10,0))
    snap(cap,13,ArmR=(-150,33,10),Torso=(8,0,-15))
    snap(cap,34,ArmR=(-57,39,19),Torso=(19,0,21))
    snap(kc,33,ArmL=(-114,-20,10),Torso=(20,0,-15))
    snap(mir,35,Torso=(-22,-25,10),Head=(-9,0,8),ArmR=(-45,20,0))
    snap(cap,63,ArmR=(-120,39,-9),Torso=(14,0,15))
    snap(kc,62,ArmL=(-85,-25,-10),Torso=(-8,0,-19))

    d=line(2)
    stance(kc,d,K0,S.SCREEN,z=-.13,**hold,**seated)
    stance(mi,d,M0,S.SCREEN,z=-.13,**hold,**seated)
    stance(mir,d,MIR,(.4,.5),Torso=(13,0,-8),Head=(14,0,-8))
    snap(mir,line(2,.65),ArmL=(-150,-23,-19),Head=(-18,0,9),Torso=(-10,0,0))
    snap(kc,B["toss"]-5,ArmR=(-105,24,16),Head=(10,0,14))
    snap(kc,B["toss"],ArmR=(-26,25,23))
    snap(kc,line(2,.91),ArmL=(-160,-24,17),Head=(-13,0,14))
    snap(mir,line(3,.35),ArmL=(-38,-12,0),ArmR=(-66,30,0),Head=(5,0,-18))
    snap(mi,B["trance"],Torso=(14,0,0),Head=(-9,0,0))
    snap(mi,line(4,.64),ArmR=(-73,8,0),ArmL=(-70,-11,0),Head=(-12,0,0))
    a,z=line(5)-16,B["exit"]
    p,q=(3.67,4.12),(3.67,2.55)
    stance(w,a,p,MIR,ArmL=(-58,-20,0))
    A.key(hinge,"rotation_euler",a-20,(0,0,0),"BEZIER")
    A.key(hinge,"rotation_euler",a-2,(0,0,-1.62),"CONSTANT")
    walk(w,a,a+36,[p,q],MIR,carry=("L",),stride=.50)
    snap(w,B["slurp"],ArmL=(-120,-15,-18),Head=(10,0,9))
    snap(w,B["slurp"]+21,ArmL=(-62,-15,0),Head=(-6,0,1))
    walk(w,z-43,z+7,[q,(3.67,3.72),(3.06,4.22),(1.96,4.38)],(1.29,4.55),carry=("L",),stride=.56)
    A.key(hinge,"rotation_euler",z+8,(0,0,-1.62),"BEZIER")
    A.key(hinge,"rotation_euler",z+25,(0,0,0),"CONSTANT")

    s=B["suck"]
    position(mi,s,s+12,(*M0,-.13),(.97,-.01,.17))
    snap(mi,s+10,LegR=(-18,0,0),LegL=(21,0,0),ArmR=(-130,22,0),ArmL=(-127,-19,0),Torso=(26,0,0))
    position(mi,s+12,B["gulp"]+3,(.97,-.01,.17),(.96,2.025,.87))
    for f,scale in ((s+30,1),(s+43,.60),(B["gulp"]+2,.034),(B["gulp"]+3,.019)):
        A.key(mi["Root"],"scale",f,(scale,)*3,"LINEAR")
    stance(kc,s+12,(-.63,.32),S.SCREEN,Head=(-7,0,20),ArmR=(-100,24,0))
    position(kc,s+1,s+12,(*K0,-.13),(-.63,.32,.018))
    snap(kc,line(7,.65),ArmL=(-82,-28,0),ArmR=(-93,27,0),Head=(6,0,-8))
    stance(mir,line(8),(-2.95,-.04),(S.DESK[0],S.DESK[1]),Torso=(12,0,0))
    snap(mir,B["lift"]+8,ArmR=(-80,15,2),Head=(7,0,14))
    walk(mir,line(8,.39),line(8,.84),[(-2.95,-.04),(-2.13,-.17),(-1.31,.82)],S.SCREEN,carry=("R",),stride=.60)
    snap(mir,B["spark"],ArmR=(-108,17,-14),Torso=(18,0,8))
    snap(kc,B["spark"],ArmR=(-60,20,0),ArmL=(-62,-19,0),Head=(4,0,14))
    dive_centers=[(-.63,.32,.018),(-1.31,.82,.018)]
    for i,actor in enumerate((kc,mir)):
        a,z=B["dive"]+i*8,B["beach"]-12+i*6
        position(actor,a,z,dive_centers[i],(.96,2.025,.86))
        snap(actor,a+6,ArmR=(-142,23,7),ArmL=(-115,-22,1),LegR=(22,0,0),LegL=(-20,0,0),Torso=(26,0,0))
        for f,scale in ((a,1),(z-8,.53),(z,.036)):
            A.key(actor["Root"],"scale",f,(scale,)*3,"CONSTANT" if scale < .05 else "LINEAR")

    f=B["beach"]
    k,m,x,c=(44.12,-.45),(42.96,.32),S.CAGE,(47.10,3.60)
    for actor,spot,look,h in ((kc,k,x,.75),(mir,m,x,1.07),(mi,x,k,.081),(cap,c,k,1.20)):
        stance(actor,f,spot,look,z=h,**hold)
        A.key(actor["Root"],"scale",f,(1,1,1),"CONSTANT")
    for actor,spot,h in ((kc,k,.75),(mir,m,1.07)):
        position(actor,f,f+16,(*spot,h),(*spot,.018))
        snap(actor,f+15,Torso=(25,0,0),LegR=(-22,0,0),LegL=(-24,0,0))
        snap(actor,f+25,Torso=(0,0,0),LegR=(0,0,0),LegL=(0,0,0))
    for n in (4,10):
        for i,f in enumerate(range(line(n)+12,line(n,1)-5,12)):
            snap(mi,f,ArmR=(-74+3*(i%2),13+5*(i%2),0),ArmL=(-74+3*((i+1)%2),-13,0))
    g=B["captain"]
    walk(cap,g,g+54,[c,(47.10,1.06),(47.90,.76)],k,
         ground=lambda x,y:.018+max(0,min(1.17,(y-1.04)*.45)),carry=("R",),stride=.53)
    slash=B["slash"]
    snap(cap,slash-14,ArmR=(-161,48,7),Torso=(-10,0,19),ArmL=(-47,-38,0))
    snap(cap,slash,ArmR=(-57,53,-41),Torso=(19,0,-29))
    snap(cap,slash+12,ArmR=(-87,28,0),Torso=(9,0,8))
    d=B["dodge"]
    snap(cap,d-11,ArmR=(-140,38,9),Torso=(4,0,-18))
    snap(cap,d,ArmR=(-58,58,-35),Torso=(18,0,28))
    snap(cap,d+14,ArmR=(-76,22,-8),Torso=(1,0,8))
    snap(mir,d-7,Head=(-14,0,24),ArmL=(-35,-31,0))
    jump(mir,d-5,d+13,(*m,.018),(42.36,-.41,.018),.135)
    snap(mir,d+3,Torso=(23,-36,14),ArmR=(-69,35,-17),LegL=(-26,0,0))
    snap(mir,d+18,Torso=(6,0,8),LegL=(0,0,0),ArmL=(-87,-13,0))
    a,z=B["sprint"],B["leap"]
    run_end=(45.61,.48)
    walk(kc,a,z,[k,(44.39,-.21),run_end],S.TOKEN[:2],carry=("R",),stride=.59)
    h=B["shatter"]
    jump(kc,z,h,(*run_end,.018),(45.57,.87,.41),.58)
    snap(kc,z+7,ArmR=(-143,17,10),ArmL=(-80,-30,0),LegR=(-39,0,0),LegL=(39,0,0),Torso=(16,0,-9))
    snap(kc,h-9,ArmR=(-159,10,4),Torso=(2,0,0))
    snap(kc,h+5,Torso=(23,0,8),ArmL=(-63,-38,8),LegR=(-21,0,0),LegL=(-17,0,0))
    position(kc,h,h+16,(45.57,.87,.41),(45.43,.80,.018))
    snap(cap,h+8,Torso=(-20,0,16),Head=(-17,0,12),ArmL=(-98,-45,0),ArmR=(-93,35,0))
    for f,scale in ((h,1),(h+13,.85),(h+27,.035)):
        A.key(cap["Root"],"scale",f,(scale,)*3,"LINEAR")

    drop=B["return_dorm"]
    for i,(actor,spot,ang) in enumerate(((kc,(-.96,.52),135),(mir,(-1.88,1.28),140),(mi,(.62,.65),30))):
        start=drop+i*2
        land=B["landing"]+i*2
        stance(actor,start,spot,ang,z=1.01,ArmL=(-82,-34,0),ArmR=(-80,37,0))
        position(actor,start,land,(*spot,1.01),(*spot,.018))
        snap(actor,land,Torso=(29,0,12),LegR=(-32,0,0),LegL=(-31,0,0),ArmR=(-49,28,0))
        if actor is mi:
            position(actor,land,land+11,(*spot,.018),(*spot,-.47))
        snap(actor,land+11,Torso=(-3,0,0),LegR=(-88,0,0) if actor is mi else (0,0,0),
             LegL=(-88,0,0) if actor is mi else (0,0,0),ArmR=(-14,17,0),ArmL=(-12,-19,0))
    snap(mi,line(14,.33),ArmR=(-163,-13,0),Head=(12,0,7))
    snap(mi,line(14,.78),ArmR=(-60,22,0),Head=(-7,0,28))
    snap(mir,line(15,.37),ArmL=(-89,-12,0),Head=(0,0,-8),Torso=(-10,0,6))
    snap(mi,line(16,.20),ArmL=(-71,-35,0),Head=(7,0,17))
    snap(kc,line(16,.90),Torso=(-14,0,0),Head=(-24,0,-16),ArmL=(-76,-36,8))
    snap(mir,line(16,.92),Torso=(-13,0,0),Head=(-18,0,-24),ArmR=(-67,29,-8))
    return {who:((1,END),) for who in ("KC","Mir")} | {
        "Michael":((1,B["gulp"]+3),(B["beach"],END)),
        "Wayne":((line(5)-16,B["exit"]+8),),
        CAP:((1,line(2)),(B["beach"],B["shatter"]+28)),
    }


def props(scene,cast,prop):
    kc,mir,mi,w,cap=(cast[k] for k in ("KC","Mir","Michael","Wayne",CAP))
    cup=prop["cup"]
    cup.held(scene,w,"L",line(5)-16)
    show(cup.root,(line(5)-16,B["exit"]+8))
    pad=prop["kc_pad"]
    link=pad.held(scene,kc,"R",line(2),orient=(12,0,0))
    f=B["toss"]
    released=pad.release(scene,link,f)
    dest=(-.32,-.58,.492)
    pad.rest(f+7,released.translation.lerp(Vector(dest),.49)+Vector((0,0,.16)),(.14,.1,.18),"BEZIER")
    pad.rest(f+17,dest,(0,0,-.15))
    show(pad.root,(line(2),B["beach"]),(B["return_dorm"],END))
    pad=prop["michael_pad"]
    link=pad.held(scene,mi,"R",line(2),orient=(15,0,10))
    f=B["suck"]+10
    pad.release(scene,link,f)
    spot=(.40,.43,.108)
    pad.rest(f+13,spot,(0,0,1.2))
    f=B["controller"]
    snap(mi,f-5,Torso=(35,0,4))
    aim_hand(scene,mi,f,"R",spot)
    pad.attach(scene,mi.hand("R"),f,notes="picks controller up from rug")
    snap(mi,f+10,ArmR=(-73,17,0),ArmL=(-65,-14,0))
    show(pad.root,(line(2),B["beach"]),(B["return_dorm"],END))

    device=prop["digitizer"]
    pickup=B["lift"]
    aim_hand(scene,mir,pickup,"R",S.DESK)
    link=device.attach(scene,mir.hand("R"),pickup,notes="lifts assembled digitizer")
    device.release(scene,link,B["dive"]+4)
    device.rest(B["dive"]+20,(-1.27,.90,.095),(.1,.2,.7))
    show(device.root,(line(2),B["beach"]),(B["return_dorm"],END))
    book=prop["book"]
    cold=book.held(scene,kc,"R",1,orient=(82,0,-14))
    book.release(scene,cold,line(2))
    pick=B["spark"]-13
    shelf=(-.87,.040,.83)
    book.rest(line(2)+1,shelf,(0,0,.12))
    aim_hand(scene,kc,pick,"R",shelf)
    book.attach(scene,kc.hand("R"),pick,notes="lifts textbook from the sofa shelf")
    aim_hand(scene,kc,B["shatter"],"R",S.TOKEN)
    settle=B["landing"]+9
    book.release(scene,book.root.constraints[-1],settle)
    book.rest(settle+10,(-.92,.31,.109),(0,0,.22))
    show(book.root,(1,line(2)),(line(2)+1,END))
    cut=prop["cutlass"]
    cut.held(scene,cap,"R",1,orient=(-59,0,0))
    show(cut.root,(1,line(2)),(B["beach"],B["shatter"]+28))


def fx(dorm,cove,game,capture,unplug,cage,token,cast):
    rng=random.Random(238)
    blue=emit_mat("TV voxel cyan",srgb("52CEF8"),3.1)
    frost=emit_mat("TV vortex white",srgb("D6F5FF"),4.1)
    gold=emit_mat("Shattering token pixel",srgb("FFBB51"),3.6)
    regular=((line(2),B["gulp"]),)
    show(game,*regular)
    show(capture,(B["gulp"],B["beach"]))
    show(unplug,(B["return_dorm"],END))
    black=S.color("TV black glass with power disconnected","131822",rough=.55)
    display=box("TV glass with no signal",dorm,(2.041,.019,1.143),(.96,2.121,1.54),black,bevel=.018)
    show(display,(B["return_dorm"],END))
    show(cage,(B["beach"],B["shatter"]+23))
    show(token,(B["beach"],B["shatter"]))
    for f in range(B["beach"],B["shatter"],18):
        A.key(token,"rotation_euler",f,(0,0,.25*math.sin(f*.04)),"LINEAR")
    for who,start,stop in (("Michael",1,line(2)),("Michael",B["trance"],B["gulp"]),
                          ("Michael",B["beach"],B["shatter"]+5)):
        actor=cast[who]
        for side in (-1,1):
            pixel=box("Michael's hypnotic pixel eye",actor["Head"].users_collection[0],(.091,.016,.057),
                      (.10*side,-.263,.134),blue,actor["Head"],bevel=.005)
            show(pixel,(start,stop))
    for a,z,count,center,palette,drift in (
        (B["rewind"],line(2),19,(46.15,4.46,2.25),(blue,frost),1.8),
        (B["suck"],B["gulp"]+4,30,S.SCREEN,(blue,frost),1.1),
        (B["spark"],B["beach"],37,S.SCREEN,(blue,frost),1.4),
        (B["beach"],B["beach"]+18,22,(43.7,.04,.83),(blue,frost),1.5),
        (B["shatter"],B["shatter"]+43,44,S.TOKEN,(gold,blue),2.1),
        (B["return_dorm"],B["landing"]+21,22,(-.51,.73,1.14),(blue,frost),1.6),
    ):
        collection=dorm if center[0]<10 else cove
        for i in range(count):
            start=a+i%6
            size=rng.uniform(.029,.115)
            angle=rng.random()*math.tau
            radius=rng.uniform(.12,.77)
            startvec=Vector((math.cos(angle)*radius,-.1-rng.random()*.26,math.sin(angle)*radius))
            dest=startvec*(1+drift)+Vector((rng.uniform(-.25,.25),-.48,rng.uniform(-.38,.48)))
            ob=box("Animated digital voxel",collection,(size,size,size),center,palette[i%2],bevel=.009)
            show(ob,(start,z))
            A.key(ob,"location",start,Vector(center)+startvec,"LINEAR")
            A.key(ob,"location",z,Vector(center)+dest,"LINEAR")
            A.key(ob,"rotation_euler",start,(angle,angle*.2,0),"LINEAR")
            A.key(ob,"rotation_euler",z,(angle+1,angle+.2,2),"LINEAR")
            A.key(ob,"scale",start,(1,1,1),"LINEAR")
            A.key(ob,"scale",z,(.06,)*3,"LINEAR")
    for f in (B["slash"],B["dodge"]):
        for i in range(9):
            angle=-1+i*.235
            x=47.3-1.04*math.cos(angle)
            y=.85+.98*math.sin(angle)
            ob=box("Cutlass wave segments",cove,(.30,.074,.074),(x,y,1.06),blue,bevel=.009,
                   rot=(0,0,angle))
            show(ob,(f+i//3,f+18))
            A.key(ob,"location",f,(x,y,1.06),"LINEAR")
            travel=4.55 if f==B["dodge"] else 2.15
            A.key(ob,"location",f+18,(x-travel,y-.39,.70),"LINEAR")
            A.key(ob,"scale",f,(1,1,1),"LINEAR")
            A.key(ob,"scale",f+18,(.33,.4,.35),"LINEAR")
    for i in range(10):
        angle=i*math.tau/10
        x,y=47.9+1.23*math.cos(angle),.76+1.23*math.sin(angle)
        seg=box("Broken cyan boss shield",cove,(.15,.09,.52 if i%2 else .39),(x,y,1.13),blue,bevel=.018,
                rot=(.21,0,angle))
        show(seg,(B["slash"]-7,B["slash"]+17),(line(12)+8,B["shatter"]))


def coverage(scene,cast):
    shake=[(B[k], strength, 6) for k,strength in (("gulp",.052),("spark",.033),("beach",.031),
                                                   ("slash",.051),("shatter",.063),("landing",.051))]
    cam=Coverage(scene,shakes=shake)
    cuts={1,END,line(2),B["suck"],B["gulp"]+4,B["spark"],B["beach"],B["shatter"],
          B["return_dorm"],B["landing"]+11,*(r["f1"] for r in ROWS)}
    ordered=sorted(cuts)
    for a,z in zip(ordered,ordered[1:]):
        n=max(1,math.ceil((z-a)/74))
        cuts.update(a+round((z-a)*j/n) for j in range(1,n))
    ordered=sorted(cuts)
    presets=(WIDE,TRACK,OTS,ECU)

    def spec(n,phase):
        p=phase%2
        table={
            1:[((46.28,1.74,2.79),(46.44,5.76,2.38),26),
               ((45.28,2.58,2.60),(46.40,5.40,2.39),25)],
            2:[((.24,1.12,1.74),(-.33,-.64,1.28),36),
               ((-1.94,.75,1.49),(-.48,-.56,1.40),41)],
            3:[((-.86,.69,1.55),(-2.70,.03,1.29),37),
               ((.31,1.50,1.84),(.40,-.50,1.22),38)],
            4:[((1.33,1.15,2.05),(.92,-.48,1.40),50),
               ((.48,.93,1.92),(.90,-.47,1.37),57)],
            5:[((1.37,1.70,1.84),(3.57,2.81,1.31),35),
               ((-.92,-1.06,1.87),(-2.68,.0,1.41),43)],
            6:[((2.74,.82,1.79),(3.62,2.77,1.57),43),
               ((1.18,.71,1.55),(3.52,3.08,1.24),34)],
            7:[((-1.06,1.80,1.67),(-.60,.27,1.45),47),
               ((-.35,.16,1.53),(.88,2.05,1.55),45)],
            8:[((-.97,-1.22,1.60),(-2.61,.08,1.05),35),
               ((-.06,-.55,1.80),(-1.82,.65,1.19),35)],
            9:[((42.10,-3.05,1.48),(44.40,1.11,1.01),34),
               ((46.06,-2.28,1.68),(44.37,.16,1.05),41)],
            10:[((45.80,.39,1.88),(45.75,2.02,1.44),43),
                ((48.52,-.56,2.13),(47.03,2.36,1.52),39)],
            11:[((45.02,-1.70,1.67),(47.69,.89,1.28),37),
                ((45.78,-.95,1.79),(47.75,.75,1.48),42)],
            12:[((42.09,-2.93,1.55),(44.49,.31,1.13),34),
                ((43.52,-1.85,1.46),(43.17,.04,1.11),38)],
            13:[((43.34,-2.32,1.58),(45.53,1.15,1.18),36),
                ((44.25,-.72,2.33),(45.47,1.27,1.68),42)],
            14:[((1.81,.045,1.14),(.63,.67,.86),35),
                ((2.35,.36,1.27),(.61,.68,.85),41)],
            15:[((-.88,.27,1.67),(-1.73,1.23,1.35),43),
                ((.78,-1.22,1.74),(-.49,.73,1.11),34)],
            16:[((1.81,.045,1.14),(.63,.67,.86),35),
                ((2.30,.32,1.60),(-.59,.85,.96),30)],
        }
        return table[n][p]

    for i,(a,z) in enumerate(zip(ordered,ordered[1:])):
        mid=(a+z)//2
        overlaps=[max(0,min(z,r["f1"])-max(a,r["f0"])) for r in ROWS]
        n=1+max(range(len(ROWS)),key=overlaps.__getitem__)
        if not max(overlaps):
            n=max(j+1 for j,r in enumerate(ROWS) if r["f0"]<=mid)
        pos,target,lens=spec(n,i)
        if B["suck"]<=a<B["gulp"]+4:
            pos,target,lens=(-1.32,-1.49,1.65),(.80,.79,1.16),33
        elif B["gulp"]+4<=a<line(7):
            pos,target,lens=(-.21,.14,1.73),(.96,2.04,1.57),50
        elif B["spark"]<=a<B["beach"]:
            pos,target,lens=(-.08,-1.25,1.59),(.33,1.25,1.26),34
        elif B["beach"]<=a<line(9):
            pos,target,lens=(42.02,-3.60,1.48),(44.14,.33,1.0),30
        elif B["shatter"]<=a<B["return_dorm"]:
            pos,target,lens=(43.94,.68,2.10),(45.71,1.39,1.33),32
        elif B["return_dorm"]<=a<line(14):
            pos,target,lens=(1.98,-.39,1.92),(-.57,.84,.87),32
        elif B["exit"]-22<=mid<B["suck"]:
            pos,target,lens=(2.42,.37,1.55),(3.65,3.08,1.22),35
        elif B["dodge"]-14<=mid<B["leap"]:
            pos,target,lens=(43.15,-3.02,1.34),(43.35,.50,1.03),29
        elif B["leap"]<=mid<B["shatter"]:
            pos,target,lens=(44.12,1.59,2.09),(45.57,1.09,1.53),34
        elif n==16 and a < B["controller"] < z:
            pos,target,lens=(1.83,.13,1.10),(.58,.57,.62),33
        tracking=None
        if n==8 and a<B["spark"]:
            root=cast["Mir"]["Root"]
            def tracking(f,t):
                pivot=Vector(A.cur(root,"location",f))
                eye=(min(-.51,pivot.x+1.30+.08*t), min(1.76,pivot.y+1.36), pivot.z+1.62)
                return eye,pivot+Vector((.05,.025,1.16))
            lens=33
        cam.shot(a,z,presets[i%4],f"EP23 / L{n:02d} / angle {i+1:02d}",pos,target,lens,track=tracking,
                 to=Vector(pos)+Vector((.08 if i%2 else -.07,-.05,.022)))
    return cam.shots


def main():
    assert P["fps"]==30 and len(ROWS)==16 and END+7<=5100
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene
    scene.name="EP23 • All Day, Every Day"
    scene["episode_id"]="EP23"
    scene["script_sha256"]=hashlib.sha256(SCRIPT.read_bytes()).hexdigest()
    scene["timeline_sha256"]=hashlib.sha256((AUDIO/"timeline.json").read_bytes()).hexdigest()
    scene.frame_start,scene.frame_end=1,END-1
    sets.world_and_render(scene,30)
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    scene.view_settings.exposure=.38
    bg=next(n for n in scene.world.node_tree.nodes if n.type=="BACKGROUND")
    bg.inputs["Color"].default_value=(.19,.42,.57,1.)
    bg.inputs["Strength"].default_value=.58
    scene.eevee.use_raytracing=False
    scene.eevee.use_fast_gi=False
    scene.eevee.taa_render_samples=16
    scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage=1080,1920,100
    scene.render.dither_intensity=0
    scene.render.threads_mode,scene.render.threads="FIXED",6

    dorm,hinge,game,avatar,cord=S.dorm()
    cove,cage,token,gold,blue=S.island()
    cast,prop=S.cast_and_props(dorm,cove,blue)
    vis=block(scene,cast,hinge)
    for who,windows in vis.items():
        show(cast[who]["Root"],*windows)
    props(scene,cast,prop)
    fx(dorm,cove,game,avatar,cord,cage,token,cast)
    add_armatures(cast,scene)
    tone=A.Faces(cast,END)
    for who,a,z,eyes,mouth in (("Michael",B["trance"],B["shatter"],4,0),
         ("KC",B["suck"],B["beach"],6,7),("Mir",line(5),line(6),6,5),
         ("Mir",B["slash"],B["shatter"],6,7),(CAP,1,END,6,5),
         ("Michael",line(16),END,2,3),("KC",line(16,.9),END,4,5)):
        tone.expr(who,a,z-1,eyes=eyes,mouth=mouth)
    for row in ROWS:
        if not row["vo"]:
            tone.lipsync(row["speaker"],str(AUDIO/row["file"]),row["start"])
    finalize_stable(tone,2301,blink_until=END-4)
    shots=coverage(scene,cast)
    scene_audio(scene,P,AUDIO,"EP23")
    for label,frame in B.items():
        scene.timeline_markers.new("Beat · "+label,frame=frame)
    scene["shots"]=json.dumps(shots)
    scene["beats"]=json.dumps(B)
    scene["visibility"]=json.dumps(vis)
    scene["actors"]=json.dumps({k:v["Root"].name for k,v in cast.items()})
    scene["contacts"]=json.dumps({k:v.history for k,v in prop.items()})
    scene["prop_roots"]=json.dumps({k:v.root.name for k,v in prop.items()})
    scene["review_frames"]=json.dumps(sorted({*B.values(),1,*(min(END-1,r["f0"]+16) for r in ROWS)}))
    scene.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.region_3d.view_perspective="CAMERA"
                area.spaces.active.overlay.show_overlays=False
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"ep23.blend"))
    print(f"EP23 {END-1} frames, {len(shots)} shots, {len(scene.objects)} objects")


if __name__=="__main__":
    main()
