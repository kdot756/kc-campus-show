"""Blender animation for The Neural Cramming Router."""
import hashlib
import json
import math
import random
import sys
import traceback
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from ep12 import scene_audio
from kc import anim as A, rig, sets, sets_ep26 as S, walk_ep11 as W
from kc.acting_ep12 import add_armatures, aim_hand, snap
from kc.acting_ep13 import mark
from kc.acting_ep19 import finalize_stable
from kc.camera_ep12 import Coverage, ECU, OTS, TRACK, WIDE
from kc.effects_ep12 import show
from kc.props_ep09 import maya
from kc.props_ep11 import chloe
from kc.props_ep18 import Hero, line_curve, world
from kc.sets_ep04 import color, light
from kc.sets_ep06 import label
from kc.sets_ep25 import book
from kc.util import box, coll, cyl, emit_mat, empty, sphere

ROOT=HERE.parents[1]
AUD=ROOT/"Audio/EP26"
REPORT=HERE/"renders/EP26"
PLAN=json.loads((AUD/"timeline.json").read_text())
ROWS={r["id"]:r for r in PLAN["lines"]}
B=PLAN["beats"]
END=PLAN["end"]


def at(lid,t=0):
    row=ROWS[lid]
    return row["f0"]+round((row["f1"]-row["f0"])*t)


def loc(obj,f,xyz,curve="LINEAR"):
    A.key(obj,"location",f,xyz,curve)


def rot(obj,f,xyz,curve="BEZIER"):
    A.key(obj,"rotation_euler",f,A.rad(xyz),curve)


def placement(actor,f,xy,yaw=0,z=.016,**pose):
    mark(actor,f,*xy,yaw,z=z,**pose)


def walk(actor,a,z,route,yaw=0,carry=(),swing=25):
    W.animate(actor,a,z,route,first_yaw=yaw,end_yaw=yaw,stride=.54,swing=swing,lift=.095,
              carry=carry,ground=lambda x,y:.016)


def arc(obj,a,z,start,finish,height=.12):
    for f in range(a,z+1):
        t=(f-a)/(z-a)
        p=Vector(start).lerp(Vector(finish),t)
        p.z+=4*height*t*(1-t)
        loc(obj,f,p)


def cast():
    colors={
        "KC":("4A2E1B",dict(shirt="1A1A1A",pants="C2B280",shoes="F5F0E1")),
        "Mir":("8D5B4C",dict(shirt="008080",jacket="D4AF37",jacket_trim="F5F0E1",pants="2B4C7E")),
        "Michael":("4A2E1B",dict(shirt="2E6F40",pants="6E737B")),
        "Wayne":("8D5B4C",dict(shirt="E66C2C",pants="222428",shoes="C92A2A")),
    }
    for name,(skin,clothes) in colors.items():
        rig.SKIN[name]=rig.srgb(skin)
        rig.CAST[name].update({key:rig.srgb(value) for key,value in clothes.items()})
    rig.CAST["Mir"]["hair"]="locs"
    rig.CAST["Dean Vance"]=dict(rig.CAST["Dean"])
    rig.SKIN["Dean Vance"]=rig.SKIN["Dean"]
    result={name:rig.build(name) for name in (*colors,"Dean Vance")}
    result["Maya"]=maya(laundry=True)
    result["Chloe"]=chloe()[0]
    for ob in result["Mir"]["Head"].children:
        if ob.name.startswith("Mir_Loc") and "Bun" not in ob.name:
            ob.scale.z*=.72
            ob.location.z+=.041
    return result


def act(scene,actors,collection,furniture,table,hinges,morning):
    k,m,mi,w,ma,ch,de=(actors[name] for name in ("KC","Mir","Michael","Wayne","Maya","Chloe","Dean Vance"))
    golem,core,arms,green=S.golem(collection)
    for i,(actor,x,y) in enumerate(((k,-.75,3.8),(m,.67,5.2),(mi,.06,6.8))):
        placement(actor,1,(x,y),Torso=(16,0,0))
        walk(actor,1,B["rewind"]-4,((x,y),(x,y-6)),swing=35)
    placement(ma,1,(-3.20,3.52),9,ArmL=(-108,-14,0),Head=(5,0,0))
    loc(golem,1,(.1,8.5,.02))
    loc(golem,B["rewind"]-4,(.1,2.5,.02),"CONSTANT")
    for f in range(6,B["rewind"]-5,14):
        for j,arm in enumerate(arms):
            rot(arm,f,(25*(-1)**(f//14+j),8,15*(-1)**j))
    # Freeze the character travel for the hit-stop and reverse it under the rewind.
    for actor in (k,m,mi):
        end=A.cur(actor["Root"],"location",B["rewind"]-4)
        loc(actor["Root"],B["rewind"]-1,end,"CONSTANT")
        for part in A.PARTS:
            held=A.cur(actor[part],"rotation_euler",B["rewind"]-4)
            A.key(actor[part],"rotation_euler",B["rewind"]-4,held,"CONSTANT")
            A.key(actor[part],"rotation_euler",B["rewind"]-1,held,"CONSTANT")
    show(golem,(1,B["table"]),(B["burst"],B["dissolve"]+51))
    for ob in list(furniture.objects):
        if not ob.parent:
            show(ob,(B["table"],END))
    sitting=dict(LegR=(-83,3,0),LegL=(-83,-3,0))
    table_positions={"KC":(-1.46,.28),"Michael":(0,.28),"Mir":(1.55,.28)}
    for frame in (B["table"],B["morning"]):
        for name,xy in table_positions.items():
            placement(actors[name],frame,xy,z=.02,**sitting,ArmR=(-45,15,0),ArmL=(-42,-14,0))
    placement(w,B["table"],(2.88,2.65),-20,ArmR=(-64,16,0),ArmL=(-69,-13,0))
    snap(mi,at("L02",.29),Torso=(13,0,-6),ArmL=(-76,-23,0),Head=(-3,0,-16))
    snap(mi,at("L02",.67),ArmR=(-88,29,-4),Head=(-1,0,23),Torso=(13,0,8))
    snap(w,B["wing"],ArmR=(-124,17,0),Head=(12,0,-5))
    snap(w,B["wing"]+12,ArmR=(-73,14,0),Head=(1,0,-12))
    walk(w,at("L03",.75),B["wayne_exit"],((2.88,2.65),(3.46,3.10),(5.31,3.26)),yaw=90,carry=("R","L"))
    girls=B["girls"]
    placement(ma,girls,(-3.65,3.20),-18,Head=(2,0,7),ArmL=(-29,-19,0))
    placement(ch,girls,(-2.59,3.60),-12,ArmL=(-77,-16,0),Head=(1,0,5))
    walk(ma,girls,girls+22,((-3.65,3.20),(-2.95,2.40)),yaw=-18)
    walk(ch,girls,girls+22,((-2.59,3.60),(-1.80,3.10)),yaw=-12,carry=("L",))
    snap(k,girls+11,Head=(-3,0,-23),ArmL=(-53,-27,9),Torso=(4,0,-8))
    snap(mi,girls+16,Head=(-3,0,-25),ArmR=(-43,31,8))
    snap(m,B["panic"],Torso=(-16,0,-4),Head=(-9,0,-14),ArmR=(-14,9,0),ArmL=(-10,-11,0))
    snap(m,at("L05",.16),Head=(-14,0,0),Torso=(-9,0,2))
    snap(ma,at("L05",.43),Head=(-6,0,-22),ArmR=(-17,34,6))
    loc(ch["Root"],B["coffee_down"]-15,(-1.80,3.10,.016),"BEZIER")
    loc(ch["Root"],B["coffee_down"]-5,(-1.75,2.55,.016),"CONSTANT")
    for i,actor in enumerate((ma,ch)):
        start=at("L05",.63)+i*9
        origin=(-2.95,2.40) if actor is ma else (-1.75,2.55)
        lane=-3.50 if actor is ma else -1.55
        doorway_x=-.65 if actor is ma else .65
        walk(actor,start,B["girls_exit"]-i*4,(origin,(lane,4.4),(doorway_x,10.85)),
             yaw=180,carry=("L",) if actor is ch else ())
    for i,hinge in enumerate(hinges):
        rot(hinge,1,(0,0,0),"CONSTANT")
        rot(hinge,B["girls_exit"]-34,(0,0,0))
        rot(hinge,B["girls_exit"]-21,(0,0,94*(-1)**i),"CONSTANT")
        rot(hinge,B["girls_exit"]+4,(0,0,94*(-1)**i))
        rot(hinge,B["girls_exit"]+17,(0,0,0),"CONSTANT")
    snap(m,at("L06",.14),Torso=(13,0,-6),Head=(-4,0,-17),ArmR=(-63,34,8))
    snap(m,at("L06",.35),ArmL=(-97,-18,0),Head=(8,0,13))
    A.place(m,B["router_slam"]-8,1.88,.76,180,z=.016)
    snap(m,B["router_slam"]-6,ArmL=(-120,-17,0),Torso=(-7,0,-8))
    snap(m,B["router_slam"],ArmL=(-66,-14,0),Torso=(16,0,7))
    snap(k,at("L07",.25),ArmR=(-89,27,-4),Head=(-7,0,18),Torso=(11,0,2))
    loc(golem,B["burst"]-1,(.26,5.30,-3.6),"CONSTANT")
    loc(golem,B["burst"]+28,(.26,5.30,.04),"BEZIER")
    loc(golem,B["burst"]+42,(.26,5.30,.02),"CONSTANT")
    for actor in (k,m,mi):
        snap(actor,B["burst"]+5,Head=(-15,0,0),Torso=(-14,0,0),ArmR=(-57,28,0),ArmL=(-60,-26,0))
    # Clear the front of the table before Mir's visible dive to the side.
    placement(m,at("L08"),(2.72,.10),-6,z=.016,ArmL=(-61,-15,0),Head=(7,0,-9))
    arc(m["Root"],at("L08")+4,B["papers"]+32,(2.72,.10,.016),(2.96,1.95,-.39),.30)
    snap(m,B["papers"]+22,Torso=(29,0,6),LegR=(-71,0,0),LegL=(-64,0,0),ArmR=(-93,19,0),ArmL=(-87,-16,0))
    placement(k,at("L08"),(-1.46,.28),ArmR=(-39,24,0),Head=(3,0,12),**sitting)
    placement(mi,at("L08"),(.0,.28),ArmR=(-66,17,0),Head=(5,0,6),**sitting)
    snap(mi,at("L09",.22),Torso=(15,0,9),Head=(1,0,12),ArmR=(-117,28,3))
    snap(mi,at("L09",.67),ArmR=(-82,17,-13),Torso=(16,0,-9))
    for j,arm in enumerate(arms):
        rot(arm,B["guide"]-18,(-61,8,(-1)**j*22))
        rot(arm,B["guide"]+12,(-11,0,(-1)**j*8))
    placement(w,B["wayne_back"],(4.91,4.20),-60,ArmL=(-61,-17,0),ArmR=(-26,14,0))
    walk(w,B["wayne_back"],B["wayne_back"]+42,((4.91,4.20),(3.0,3.7),(2.11,3.60)),yaw=-15,carry=("L",))
    snap(w,at("L10",.49),ArmR=(-78,35,9),Head=(-4,0,-17),Torso=(8,0,9))
    snap(k,at("L10",.79),Head=(5,0,18),ArmL=(-58,-22,8))
    placement(k,at("L11"),(-.67,2.65),0,Head=(3,0,14),ArmR=(-62,12,0),ArmL=(-28,-18,0))
    loc(k["Root"],B["coffee_pickup"]+5,(-.67,2.65,.016),"CONSTANT")
    pickup=Vector(S.COFFEE)+Vector((0,0,.22))
    aim_hand(scene,k,B["coffee_pickup"],"R",pickup)
    loc(k["Root"],B["leap"]-10,(-.67,2.65,.016),"BEZIER")
    loc(k["Root"],B["leap"],(-1.46,3.20,.54),"CONSTANT")
    snap(k,B["leap"]-6,LegR=(-29,0,0),LegL=(-21,0,0),Torso=(16,0,4),ArmR=(-86,14,0))
    snap(k,B["leap"],LegR=(0,0,0),LegL=(0,0,0))
    snap(k,B["leap"]+5,LegR=(-29,0,0),LegL=(-21,0,0))
    # Jump goes around the west end of the table and lands in the open aisle.
    arc(k["Root"],B["leap"],B["splash"]-8,(-1.46,3.20,.54),(-2.66,4.1,.61),.49)
    rot(k["Root"],B["leap"],(0,0,0))
    rot(k["Root"],B["splash"]-11,(0,0,142),"CONSTANT")
    snap(k,B["splash"]-5,ArmR=(-125,24,0),ArmL=(-84,-29,0),Torso=(17,0,-8))
    loc(k["Root"],B["splash"]+20,(-2.60,4.10,.016),"CONSTANT")
    rot(k["Root"],B["splash"]+30,(0,0,-10),"CONSTANT")
    snap(k,B["splash"]+21,LegR=(0,0,0),LegL=(0,0,0),Torso=(6,0,0),ArmR=(-53,26,0))
    for f,amount in ((B["splash"],1),(B["dissolve"]+23,.72),(B["dissolve"]+50,.02)):
        A.key(golem,"scale",f,(amount,)*3)
    placement(de,B["dean"]-12,(0,10.64),0,ArmR=(-72,17,0),Head=(-8,0,0))
    snap(de,B["doors"]+3,LegR=(-76,0,0),Torso=(-10,0,0))
    snap(de,B["dean"]-2,LegR=(0,0,0),Torso=(13,0,0))
    for i,hinge in enumerate(hinges):
        rot(hinge,B["doors"]-1,(0,0,0))
        rot(hinge,B["doors"]+8,(0,0,108*(-1)**i),"CONSTANT")
    walk(de,B["dean"]+1,B["dean"]+44,((0,10.64),(0,8.50),(0,6.8)),yaw=0)
    snap(de,at("L12",.54),Torso=(18,0,-5),ArmR=(-93,24,0),ArmL=(-67,-27,0),Head=(9,0,-6))
    snap(de,at("L12",.79),ArmR=(-143,24,5),Head=(3,0,11),Torso=(15,0,9))
    A.light_key(morning,1,0)
    A.light_key(morning,B["morning"],190)
    for f in (1,B["morning"]):
        A.set_interp(morning.data,"energy",f,"CONSTANT")
    for actor in (k,m,mi):
        snap(actor,B["morning"]+5,Head=(20,0,0),ArmR=(-20,12,0),ArmL=(-17,-15,0),Torso=(8,0,0))
    props=hero_props(scene,actors,collection)
    effects(scene,collection,golem,core,green,props)
    props.update(monster=golem,core=core)
    vis={name:((1,END),) for name in ("KC","Mir","Michael")}
    vis.update(Wayne=((B["table"],B["wayne_exit"]),(B["wayne_back"],B["morning"])),
               Maya=((1,B["table"]),(B["girls"],B["girls_exit"])),
               Chloe=((B["girls"],B["girls_exit"]),),
               **{"Dean Vance":((B["dean"]-12,B["morning"]),)})
    for name,spans in vis.items():
        show(actors[name]["Root"],*spans)
    return props,vis


def hero_props(scene,actors,c):
    k,m,mi,w,ch,ma=(actors[n] for n in ("KC","Mir","Michael","Wayne","Chloe","Maya"))
    code=book(c,"Michael's blue RA Code","234B96",("RA","CODE"))
    code.held(scene,mi,"R",B["table"],offset=(0,0,.02),orient=(23,0,0))
    show(code.root,(B["table"],B["morning"]))
    textbook=book(c,"KC's 800-page Business Law","74283A",("BUSINESS","LAW"))
    textbook.rest(1,(-1.55,1.77,1.01),(math.pi/2,0,-.15))
    show(textbook.root,(B["table"],END))
    router=S.router(c)
    grip=router.held(scene,m,"L",at("L06"),orient=(0,0,0))
    aim_hand(scene,m,B["router_slam"],"L",Vector(S.ROUTER))
    router.release(scene,grip,B["router_slam"])
    router.rest(B["router_slam"]+5,S.ROUTER)
    show(router.root,(at("L06"),END))
    coffee=S.coffee(c)
    held=coffee.held(scene,ch,"L",B["girls"],orient=(0,0,0))
    aim_hand(scene,ch,B["coffee_down"]-5,"L",Vector(S.COFFEE))
    aim_hand(scene,ch,B["coffee_down"],"L",Vector(S.COFFEE))
    coffee.release(scene,held,B["coffee_down"])
    coffee.rest(B["coffee_down"]+3,S.COFFEE)
    coffee.attach(scene,k.hand("R"),B["coffee_pickup"])
    show(coffee.root,(B["girls"],B["morning"]))
    soda=Hero("Wayne's vending-machine soda",c)
    red=color("Wayne soda red","CB422D")
    cyl("Red soda can",c,.068,.21,(0,0,.05),red,soda.root,verts=16,bevel=.008)
    soda.held(scene,w,"L",B["wayne_back"],orient=(0,0,0))
    show(soda.root,(B["wayne_back"],B["morning"]))
    takeout,wing=S.snacks(c)
    takeout.held(scene,w,"L",B["table"],orient=(0,0,0))
    wing.held(scene,w,"R",B["table"],orient=(0,0,0))
    show(takeout.root,(B["table"],B["wayne_exit"]))
    show(wing.root,(B["table"],B["wayne_exit"]))
    water=Hero("Maya's water bottle",c)
    blue=color("Maya bottle pale blue","9ABBCB",rough=.30)
    cyl("Reusable water bottle",c,.065,.24,(0,0,.07),blue,water.root,verts=16)
    water.held(scene,ma,"L",1,orient=(12,0,0))
    show(water.root,(1,B["table"]))
    guide=S.sheet(c,"Michael's study guide",(.15,1.67,.98))
    rot(guide,1,(90,0,0),"CONSTANT")
    loc(guide,B["guide"]-24,(.15,1.67,.98))
    loc(guide,B["guide"]+10,(.22,5.05,2.39),"CONSTANT")
    show(guide,(B["table"],B["guide"]+11))
    fine=empty("Library cleanup fine",c,(0,1.58,1.008))
    box("Yellow fine slip",c,(.82,.65,.012),(0,0,0),color("Fine paper yellow","FFE571"),fine,bevel=.006)
    label(c,"Five hundred dollar fine","$500",(0,.05,.012),.22,color("Fine black ink","25282D"),fine)
    label(c,"Cleanup fee explanation","LIBRARY CLEANUP",(0,-.19,.014),.052,color("Fine black ink","25282D"),fine)
    show(fine,(B["morning"],END))
    return {name:prop.root for name,prop in dict(code=code,textbook=textbook,router=router,coffee=coffee,
            soda=soda,takeout=takeout,wing=wing,water=water).items()}|dict(guide=guide,fine=fine)


def effects(scene,c,golem,core,green,props):
    cyan=emit_mat("Cyan Wi-Fi waves",rig.srgb("67EAFF"),1.6)
    white=emit_mat("Exam storm white",rig.srgb("E0FFD6"),.95)
    brown=color("Cold coffee splash","8F582E",rough=.34)
    rng=random.Random(126)
    for i in range(6):
        root=empty("Router expanding Wi-Fi wave",c,S.ROUTER)
        coords=[(.13*math.cos(j*math.tau/28),.13*math.sin(j*math.tau/28),.33) for j in range(29)]
        line_curve("Cyan Wi-Fi ring",c,coords,cyan,.014,root)
        f=B["power"]+i*7
        for frame,amount in ((f,.2),(f+30,8.2)):
            A.key(root,"scale",frame,(amount,amount,.8))
        show(root,(f,f+31))
    wire=line_curve("Cyan archive electrical connection",c,(Vector(S.ROUTER)+Vector((.12,-.04,.48)),
                    (2.37,1.71,.48),S.PORT),cyan,.020)
    show(wire,(B["zap"]-10,B["burst"]+15))
    for i in range(22):
        angle=i*math.tau/22
        root=empty("Paper storm orbit",c,(.26,5.30,1.55))
        leaf=S.sheet(c,"Airborne scantron",(math.cos(angle)*1.19,math.sin(angle)*.73,(i%5-2)*.43),root,size=.56)
        for f in (B["burst"],B["burst"]+100,at("L09"),B["dissolve"]):
            rot(root,f,(0,0,((f-B["burst"])*3.2+i*7)%1080),"LINEAR")
        show(root,(B["burst"]+i,B["dissolve"]+5))
    for i in range(6):
        paper=S.sheet(c,"Thrown razor scantron",(0,0,0),size=.8)
        a=B["papers"]+i*9
        arc(paper,a,a+12,(.4,5.14,2.0),(2.50-i*.22,2.30,.97),.11)
        rot(paper,a,(0,0,30))
        rot(paper,a+12,(70,0,-17),"CONSTANT")
        show(paper,(a,B["morning"]))
    for i in range(18):
        angle=i*math.tau/18
        root=empty("Radial leap speed line",c,(-2.6,2.7,1.2))
        coords=[(math.cos(angle)*r,0,math.sin(angle)*r) for r in (.57,1.25)]
        line_curve("Anime radial speed streak",c,coords,white,.009+(i%3)*.004,root)
        show(root,(B["leap"]+4,B["splash"]+3))
    source=world(scene,props["coffee"],B["splash"]-3)@Vector((0,0,.40))
    target=world(scene,core,B["splash"]).translation
    splash=line_curve("Cold coffee striking lab ink",c,(source,source.lerp(target,.5)+Vector((0,0,.13)),target),brown,.065)
    show(splash,(B["splash"],B["splash"]+11))
    for i in range(25):
        drop=sphere("Cold coffee droplet",c,.029,target,brown,segs=8)
        dest=target+Vector((rng.uniform(-.75,.75),rng.uniform(-.30,.7),rng.uniform(-1.1,.2)))
        arc(drop,B["splash"]+2,B["splash"]+18+i%8,target,dest,.16)
        show(drop,(B["splash"]+2,B["splash"]+19+i%8))
    for i in range(32):
        leaf=S.sheet(c,"Soggy dissolved exam confetti",(0,0,0),size=.32)
        start=(.26+rng.uniform(-.9,.9),5.3+rng.uniform(-.31,.31),rng.uniform(.5,2.9))
        end=(rng.uniform(-1.6,1.6),rng.uniform(4.0,6.5),.033)
        a=B["dissolve"]+i%11
        arc(leaf,a,a+33,start,end,.05)
        rot(leaf,a,(0,0,rng.uniform(-50,50)))
        rot(leaf,a+33,(90,0,rng.uniform(-90,90)),"CONSTANT")
        show(leaf,(a,B["morning"]))


def facial(actors):
    faces=A.Faces(actors,END)
    moods={"KC":{1:5,2:6,4:2,7:4,8:5,11:4,13:6},
           "Mir":{1:5,2:6,4:5,5:5,6:6,7:5,8:5,10:3,13:6},
           "Michael":{1:5,2:4,4:2,7:5,9:4,13:6},
           "Wayne":{2:6,10:2},"Maya":{1:6,4:2,5:3},"Chloe":{4:2,5:3},"Dean Vance":{12:4}}
    for who,cues in moods.items():
        starts=sorted((at(f"L{n:02}"),eye) for n,eye in cues.items())
        for i,(a,eye) in enumerate(starts):
            z=starts[i+1][0]-1 if i+1<len(starts) else END-1
            faces.expr(who,a,z,eyes=eye)
    for row in PLAN["lines"]:
        for f in row["mouth"]:
            faces.talk[row["speaker"]][f]=1 if f%4==0 else 2
    finalize_stable(faces,26,blink_until=END-3)
    head=actors["Mir"]["Head"]
    sweat=emit_mat("Mir cartoon blue panic drops",rig.srgb("69CDFF"),.67)
    for i,x in enumerate((-.16,.16)):
        drop=sphere("Mir blue sweat drop",head.users_collection[0],1,(x,-.14,.33-i*.04),sweat,
                    head,scale=(.026,.018,.049),segs=10)
        show(drop,(B["panic"],at("L06")))


def cameras(scene,actors):
    cam=Coverage(scene,shakes=[(B["burst"],.037,6),(B["splash"],.04,3),(B["doors"]+6,.033,6)])
    entries=[
        (1,TRACK,"Cold-open paper chase",(.0,-.7,1.60),(0,4.7,1.68),26),
        (B["table"],OTS,"Michael needs his wings",(-.12,-2.7,1.62),(.03,.43,1.51),39),
        (at("L02",.65),ECU,"Wayne has the exact box",(1.8,.05,1.65),(2.80,2.60,1.45),43),
        (at("L03",1),TRACK,"Wayne exits toward vending",(2.46,-.5,1.72),(4.05,3.10,1.37),35),
        (B["girls"],OTS,"Maya and Chloe arrive",(-3.60,-1.51,1.70),(-1.90,1.95,1.49),29),
        (at("L05"),ECU,"Mir panics around girls",(1.68,-1.75,1.64),(1.56,.29,1.54),50),
        (B["coffee_down"]-10,TRACK,"Chloe sets down the iced coffee",(-3.90,1.1,1.65),(-1.30,2.40,1.35),32),
        (at("L05",1),WIDE,"Maya and Chloe leave the table",(-2.60,3.0,1.65),(-2.80,6.10,1.45),30),
        (at("L06"),OTS,"Mir presents the cram router",(.64,-1.70,1.65),(1.53,.38,1.50),39),
        (B["router_slam"]-8,TRACK,"Router slams onto oak",(2.60,3.70,1.70),(1.70,1.20,1.35),33),
        (at("L07"),ECU,"KC tries to stop the router",(-1.61,-1.51,1.62),(-1.44,.32,1.55),45),
        (B["zap"]-4,WIDE,"1974 archive line and paper golem",(-1.21,-1.61,1.82),(.46,4.90,1.73),30),
        (at("L08"),TRACK,"Mir dives behind the desk",(4.30,-.81,1.71),(2.79,1.80,1.25),32),
        (at("L09"),ECU,"Michael defends his name",(.34,-1.71,1.62),(.0,.35,1.49),44),
        (B["wayne_back"],OTS,"Wayne knows the caffeine lore",(2.16,.13,1.68),(2.26,3.60,1.49),37),
        (at("L11"),TRACK,"KC grabs the iced coffee",(-3.29,.90,1.64),(-.86,2.58,1.39),34),
        (B["leap"]-5,WIDE,"Liquidate the assets",(-4.36,.0,1.89),(-.80,3.86,1.67),27),
        (B["dissolve"]+24,OTS,"Golem dissolves into wet paper",(-4.40,1.0,1.63),(-1.20,4.75,1.40),29),
        (B["doors"]-4,WIDE,"Dean kicks open the library doors",(.69,4.39,1.38),(0,8.92,1.55),32),
        (at("L12",.49),ECU,"Dean fires the crew",(.63,4.82,1.70),(0,6.80,1.70),43),
        (B["morning"],OTS,"Morning cleanup fee",(-.05,-4.10,1.75),(0,.40,1.35),28),
        (at("L13",.60),ECU,"Five hundred dollar bill",(.16,.32,2.17),(0,1.58,1.01),40),
    ]
    for i,(a,preset,title,pos,target,lens) in enumerate(entries):
        z=entries[i+1][0] if i+1<len(entries) else END
        track=None
        if a==1:
            def track(f,t):
                sample=min(f,B["rewind"]-4)
                shift=A.cur(actors["KC"]["Root"],"location",sample)[1]-3.8
                return Vector(pos)+Vector((0,shift,0)),Vector(target)+Vector((0,shift,0))
        camera=cam.shot(a,z,preset,title,pos,target,lens,track=track)
        if a in (at("L05"),at("L09")):
            base=[Euler(A.cur(camera,"rotation_euler",f),"XYZ") for f in range(a,z)]
            roll=Matrix.Rotation(math.radians(12 if a==at("L05") else 10),3,"Z")
            for f,angle in zip(range(a,z),base):
                tilted=(angle.to_matrix()@roll).to_euler("XYZ",angle)
                A.key(camera,"rotation_euler",f,tilted,"LINEAR")
        if a==1:
            for f,value in ((1,26),(4,31),(8,29),(z-1,29)):
                A.key(camera.data,"lens",f,value,"LINEAR")
        if a==at("L06"):
            for f,value in ((a,lens),(a+3,lens+4),(a+8,lens),(z-1,lens)):
                A.key(camera.data,"lens",f,value,"LINEAR")
        if a==B["doors"]-4:
            for f,value in ((B["dean"],lens),(B["dean"]+3,lens+4),(z-1,lens+4)):
                A.key(camera.data,"lens",f,value,"LINEAR")
    return cam.shots


def main():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene
    scene.name="EP26 · The Neural Cramming Router"
    scene["episode_id"]="EP26"
    scene["timeline_sha256"]=hashlib.sha256((AUD/"timeline.json").read_bytes()).hexdigest()
    scene.frame_start,scene.frame_end=1,END-1
    sets.world_and_render(scene,30)
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    scene.view_settings.exposure=.31
    scene.render.resolution_percentage=78
    scene.eevee.use_raytracing=False
    scene.eevee.use_fast_gi=False
    scene.eevee.taa_render_samples=12
    scene.render.dither_intensity=0
    room,furniture,table,hinges,morning=S.library()
    actors=cast()
    props,visibility=act(scene,actors,room,furniture,table,hinges,morning)
    add_armatures(actors,scene)
    facial(actors)
    shots=cameras(scene,actors)
    scene_audio(scene,PLAN,AUD,"EP26")
    for key,f in B.items():
        scene.timeline_markers.new("Beat · "+key,frame=f)
    scene["shots"]=json.dumps(shots)
    scene["actors"]=json.dumps({k:v["Root"].name for k,v in actors.items()})
    scene["props"]=json.dumps({k:v.name for k,v in props.items()})
    scene["visibility"]=json.dumps(visibility)
    scene.frame_set(1)
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"ep26.blend"))
    (REPORT/"build.log").write_text(f"Saved {END-1} frames and {len(shots)} cameras.",encoding="utf8")


if __name__=="__main__":
    try:
        main()
    except Exception:
        (REPORT/"build.log").write_text(traceback.format_exc(),encoding="utf8")
        raise
