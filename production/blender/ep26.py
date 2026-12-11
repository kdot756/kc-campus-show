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
    # The final sample must hold instead of drifting toward a later blocking mark.
    loc(obj,z,finish,"CONSTANT")


def reach(scene,actor,f,side,target):
    aim_hand(scene,actor,f,side,Vector(target))
    scene.frame_set(f)
    error=Vector(target)-actor.hand(side).matrix_world.translation
    loc(actor["Root"],f,actor["Root"].location+error,"CONSTANT")
    scene.frame_set(f)


def carry_upright(prop,scene,actor,side,a,z,grip):
    """Bake a rigid grip in world space so cups and routers never swing below oak."""
    for f in range(a,z+1):
        scene.frame_set(f)
        prop.rest(f,actor.hand(side).matrix_world.translation-Vector(grip),interpolation="LINEAR")
    scene.frame_set(z)
    prop.rest(z,actor.hand(side).matrix_world.translation-Vector(grip))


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
    show(golem,(1,B["table"]),(B["burst"],B["dissolve"]+34))
    for ob in list(furniture.objects):
        if not ob.parent:
            show(ob,(B["table"],END))
    sitting=dict(LegR=(-83,3,0),LegL=(-83,-3,0))
    table_positions={"KC":(-1.95,.28),"Michael":(0,.28),"Mir":(1.55,.28)}
    for frame in (B["table"],B["morning"]):
        for name,xy in table_positions.items():
            placement(actors[name],frame,xy,z=.02,**sitting,ArmR=(-45,15,0),ArmL=(-42,-14,0))
    placement(w,B["table"],(3.25,2.85),-20,ArmR=(-90,16,0),ArmL=(-69,-13,0))
    snap(mi,at("L02",.29),Torso=(13,0,-6),ArmL=(-76,-23,0),Head=(-3,0,-16))
    snap(mi,at("L02",.67),ArmR=(-88,29,-4),Head=(-1,0,23),Torso=(13,0,8))
    snap(w,B["wing"],ArmR=(-124,17,0),Head=(12,0,-5))
    snap(w,B["wing"]+12,ArmR=(-90,14,0),Head=(1,0,-12))
    walk(w,at("L03",.46),B["wayne_exit"],((3.25,2.85),(3.78,3.20),(3.87,4.25)),yaw=180,carry=("R","L"))
    girls=B["girls"]
    placement(ma,girls,(-3.55,3.10),-18,Head=(2,0,7),ArmL=(-29,-19,0))
    placement(ch,girls,(-1.25,4.35),-12,ArmL=(-105,-16,0),Head=(1,0,5))
    walk(ma,girls,girls+22,((-3.55,3.10),(-3.55,2.70)),yaw=-18)
    walk(ch,girls,girls+26,((-1.25,4.35),(-1.25,2.95)),yaw=0,carry=("L",))
    snap(k,girls+11,Head=(-3,0,-23),ArmL=(-53,-27,9),Torso=(4,0,-8))
    snap(mi,girls+16,Head=(-3,0,-25),ArmR=(-43,31,8))
    snap(m,B["panic"],Torso=(-16,0,-4),Head=(-9,0,-14),ArmR=(-14,9,0),ArmL=(-10,-11,0))
    snap(m,at("L05",.16),Head=(-14,0,0),Torso=(-9,0,2))
    snap(ma,at("L05",.43),Head=(-6,0,-22),ArmR=(-17,12,0))
    placement(ch,B["coffee_down"]-8,(-1.25,2.95),0,ArmL=(-105,-16,0),Torso=(8,0,0))
    for i,actor in enumerate((ma,ch)):
        start=at("L05",.48)+i*16
        origin=(-3.55,2.70) if actor is ma else (-1.25,2.95)
        doorway_x=-.65 if actor is ma else .65
        via=((-3.55,4.25),(-.65,4.25)) if actor is ma else ((.65,4.65),)
        walk(actor,start,B["girls_exit"]-i*4,(origin,*via,(doorway_x,8.90),(doorway_x,11.40)),
             yaw=180,carry=('R','L'))
        snap(actor,start+18,ArmR=(-8,0,0),ArmL=(-8,0,0))
    for i,hinge in enumerate(hinges):
        rot(hinge,1,(0,0,0),"CONSTANT")
        rot(hinge,at("L05",.65),(0,0,0))
        rot(hinge,at("L05",.85),(0,0,100*(-1)**i),"CONSTANT")
        rot(hinge,B["girls_exit"]+4,(0,0,94*(-1)**i))
        rot(hinge,B["girls_exit"]+17,(0,0,0),"CONSTANT")
    snap(m,at("L06",.14),Torso=(13,0,-6),Head=(-4,0,-17),ArmR=(-63,34,8))
    snap(m,at("L06",.35),ArmL=(-115,-18,0),Head=(8,0,13))
    placement(m,B["router_slam"]-8,(1.88,.49),180,z=.016,
              ArmR=(-20,15,0),ArmL=(-120,-17,0))
    chair=bpy.data.objects['Oak study chair 2']
    loc(chair,1,(1.55,.30,0),"CONSTANT")
    loc(chair,B["router_slam"]-8,(1.55,-.70,0),"CONSTANT")
    loc(chair,B["morning"],(1.55,.30,0),"CONSTANT")
    snap(m,B["router_slam"]-6,ArmL=(-120,-17,0),Torso=(-7,0,-8))
    snap(m,B["router_slam"],ArmL=(-66,-14,0),Torso=(12,0,0))
    snap(m,B["router_slam"]+17,ArmL=(-28,-16,0),Torso=(4,0,0))
    snap(k,at("L07",.25),ArmR=(-89,27,-4),Head=(-7,0,18),Torso=(11,0,2))
    loc(golem,B["burst"]-1,(.26,5.30,-3.6),"CONSTANT")
    loc(golem,B["burst"]+28,(.26,5.30,.04),"BEZIER")
    loc(golem,B["burst"]+42,(.26,5.30,.02),"CONSTANT")
    for actor in (k,m,mi):
        snap(actor,B["burst"]+5,Head=(-15,0,0),Torso=(-14,0,0),ArmR=(-57,28,0),ArmL=(-60,-26,0))
    # Clear the front of the table before Mir's visible dive to the side.
    placement(m,at("L08"),(3.15,.10),-6,z=.016,ArmL=(-61,-15,0),Head=(7,0,-9))
    arc(m["Root"],at("L08")+4,B["papers"]+32,(3.15,.10,.016),(3.35,1.95,-.17),.30)
    snap(m,B["papers"]+22,Torso=(29,0,6),LegR=(-71,0,0),LegL=(-64,0,0),ArmR=(-93,19,0),ArmL=(-87,-16,0))
    placement(k,at("L08"),(-1.95,.28),ArmR=(-39,24,0),Head=(3,0,12),**sitting)
    placement(mi,at("L08"),(.0,.28),ArmR=(-66,17,0),Head=(5,0,6),**sitting)
    snap(mi,at("L09",.22),Torso=(15,0,9),Head=(1,0,12),ArmR=(-117,-32,3))
    snap(mi,at("L09",.67),ArmR=(-82,17,-13),Torso=(16,0,-9))
    for j,arm in enumerate(arms):
        rot(arm,B["guide"]-18,(-61,8,(-1)**j*22))
        rot(arm,B["guide"]+12,(-11,0,(-1)**j*8))
    fight(scene,actors,golem,arms)
    placement(w,B["wayne_back"],(3.90,4.20),-60,ArmL=(-61,-17,0),ArmR=(-26,14,0))
    walk(w,B["wayne_back"],B["wayne_back"]+42,((3.90,4.20),(3.30,3.9),(2.95,3.75)),yaw=-15,carry=("L",))
    snap(w,at("L10",.49),ArmR=(-78,35,9),Head=(-4,0,-17),Torso=(8,0,9))
    snap(k,at("L10",.79),Head=(5,0,18),ArmL=(-58,-22,8))
    placement(k,at("L11"),(-.67,2.95),0,Head=(3,0,14),ArmR=(-62,12,0),ArmL=(-18,-18,0))
    pickup=Vector(S.COFFEE)+Vector((0,0,.25))
    reach(scene,k,B["coffee_pickup"],"R",pickup)
    scene.frame_set(B["coffee_pickup"])
    depart=k["Root"].location.copy()
    loc(k["Root"],B["coffee_pickup"]+4,depart,"CONSTANT")
    snap(k,B["coffee_pickup"]+7,ArmR=(-120,14,0))
    arc(k["Root"],B["coffee_pickup"]+9,B["leap"]-11,depart,(-1.65,3.30,.016),.06)
    arc(k["Root"],B["leap"]-10,B["leap"]-6,(-1.65,3.30,.016),(-1.65,3.30,.62),0)
    arc(k["Root"],B["leap"]-5,B["leap"],(-1.65,3.30,.62),(-2.30,3.30,.42),0)
    snap(k,B["leap"]-6,LegR=(0,0,0),LegL=(0,0,0),Torso=(10,0,0),ArmR=(-120,14,0))
    snap(k,B["leap"],LegR=(0,0,0),LegL=(0,0,0))
    snap(k,B["leap"]+5,LegR=(-29,0,0),LegL=(-21,0,0))
    # Jump goes around the west end of the table and lands in the open aisle.
    arc(k["Root"],B["leap"],B["splash"]-5,(-2.30,3.30,.42),(-2.66,4.1,.61),.49)
    rot(k["Root"],B["leap"],(0,0,0))
    rot(k["Root"],B["splash"]-11,(0,0,142),"CONSTANT")
    snap(k,B["splash"]-5,ArmR=(-125,24,0),ArmL=(-84,-29,0),Torso=(17,0,-8))
    loc(k["Root"],B["splash"]+20,(-2.60,4.10,.016),"CONSTANT")
    rot(k["Root"],B["splash"]+30,(0,0,-10),"CONSTANT")
    snap(k,B["splash"]+21,LegR=(0,0,0),LegL=(0,0,0),Torso=(6,0,0),ArmR=(-53,26,0))
    for f,amount in ((B["splash"],1),(B["dissolve"]+10,.72),(B["dissolve"]+33,.02)):
        A.key(golem,"scale",f,(amount,)*3)
    placement(de,B["dean"]-12,(0,10.88),0,ArmR=(-12,17,0),Head=(-8,0,0))
    snap(de,B["doors"]+3,LegR=(-76,0,0),Torso=(-10,0,0))
    snap(de,B["dean"]-2,LegR=(0,0,0),Torso=(13,0,0))
    for i,hinge in enumerate(hinges):
        rot(hinge,B["doors"]-1,(0,0,0))
        rot(hinge,B["doors"]+8,(0,0,-108*(-1)**i),"CONSTANT")
    walk(de,B["dean"]+1,B["dean"]+44,((0,10.88),(0,8.50),(0,6.8)),yaw=0)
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
    carry_upright(code,scene,mi,'R',B['table'],B['morning']-1,(0,0,0))
    show(code.root,(B["table"],B["morning"]))
    textbook=book(c,"KC's 800-page Business Law","74283A",("BUSINESS","LAW"))
    textbook.rest(1,(-1.55,1.77,1.01),(math.pi/2,0,-.15))
    show(textbook.root,(B["table"],END))
    router=S.router(c)
    reach(scene,m,B["router_slam"],"L",Vector(S.ROUTER)+Vector((0,0,.20)))
    scene.frame_set(B['router_slam'])
    contact=m['Root'].location.copy()
    loc(m['Root'],B['router_slam']+3,contact,'BEZIER')
    loc(m['Root'],B['router_slam']+8,contact+Vector((0,-.45,0)),'CONSTANT')
    snap(m,B['router_slam']+4,seconds=.067,ArmL=(-115,-14,0))
    carry_upright(router,scene,m,"L",at("L06"),B["router_slam"],(0,0,.20))
    router.rest(B["router_slam"],S.ROUTER)
    show(router.root,(at("L06"),END))
    coffee=S.coffee(c)
    reach(scene,ch,B["coffee_down"],"L",Vector(S.COFFEE)+Vector((0,0,.25)))
    carry_upright(coffee,scene,ch,"L",B["girls"],B["coffee_down"],(0,0,.25))
    coffee.rest(B["coffee_down"],S.COFFEE)
    carry_upright(coffee,scene,k,"R",B["coffee_pickup"],B["morning"]-1,(0,0,.25))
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
    # The same maroon book becomes KC's shield, then returns on the morning cut.
    carry_upright(textbook,scene,k,"R",B["fight"],B["wayne_back"]-1,(0,0,-.04))
    textbook.rest(B["wayne_back"],(-1.55,1.77,1.01),(math.pi/2,0,-.15))
    return {name:prop.root for name,prop in dict(code=code,textbook=textbook,router=router,coffee=coffee,
            soda=soda,takeout=takeout,wing=wing,water=water).items()}|dict(guide=guide,fine=fine)


def fight(scene,actors,golem,arms):
    """Three exchanged attacks and a duck; all movement stays in the clear center aisle."""
    k,mi,m=(actors[n] for n in ('KC','Michael','Mir'))
    a=B['fight'];block=B['block'];counter=B['counter'];volley=B['volley'];stomp=B['stomp']
    placement(k,a,(-1.10,3.45),180,ArmR=(-105,0,0),ArmL=(-35,-23,0),Head=(-10,0,0))
    placement(mi,a,(.78,3.45),180,ArmR=(-105,0,0),ArmL=(-38,-24,0),Head=(-8,0,0))
    loc(golem,a,(.26,5.20,.02),'CONSTANT')
    # Wind-up, book block, recoil and a second strike against Michael's RA Code.
    for arm,delay in zip(arms,(0,41)):
        hit=block+delay
        rot(arm,hit-20,(24,0,(-1 if delay==0 else 1)*18))
        rot(arm,hit-4,(-64,0,0),'LINEAR')
        rot(arm,hit,(-64,0,0),'CONSTANT')
        rot(arm,hit+3,(-64,0,0),'BEZIER')
        rot(arm,hit+15,(-12,0,0),'CONSTANT')
    snap(k,block+5,Torso=(-13,0,4),ArmR=(-115,0,0),Head=(3,0,-10))
    snap(k,block+17,Torso=(8,0,-7),ArmR=(-87,0,0),Head=(-9,0,8))
    snap(mi,counter+5,Torso=(-11,0,-6),ArmR=(-118,0,0),Head=(-4,0,11))
    snap(mi,counter+17,Torso=(7,0,6),ArmR=(-89,0,0))
    # Mir ducks a three-sheet burst, then springs back into a guarded crouch.
    snap(m,volley-4,Torso=(14,0,0),Head=(-8,0,-14),ArmL=(-88,-20,0))
    snap(m,volley+11,Torso=(34,0,0),Head=(8,0,0),ArmR=(-125,20,0),ArmL=(-120,-20,0))
    snap(m,volley+29,Torso=(21,0,0),Head=(-10,0,-12),ArmR=(-78,20,0),ArmL=(-74,-20,0))
    # Stomp sends the pair into short backward hops, not a static reaction hold.
    loc(golem,stomp-14,(.26,5.20,.02),'BEZIER')
    loc(golem,stomp-5,(.26,5.20,.30),'LINEAR')
    loc(golem,stomp,(.26,5.20,.02),'CONSTANT')
    arc(k['Root'],stomp+1,stomp+19,(-1.10,3.45,.016),(-1.50,3.15,.016),.19)
    arc(mi['Root'],stomp+1,stomp+19,(.78,3.45,.016),(.85,3.10,.016),.17)
    snap(k,stomp+4,Torso=(-13,0,-4),LegR=(-12,0,0),LegL=(-8,0,0),ArmR=(-120,0,0))
    snap(mi,stomp+4,Torso=(-12,0,4),LegR=(-9,0,0),LegL=(-13,0,0),ArmR=(-120,0,0))
    snap(k,stomp+20,Torso=(7,0,0),LegR=(0,0,0),LegL=(0,0,0),ArmR=(-96,0,0))
    snap(mi,stomp+20,Torso=(8,0,0),LegR=(0,0,0),LegL=(0,0,0),ArmR=(-100,0,0))
    loc(golem,B['wayne_back'],(.26,5.30,.02),'CONSTANT')


def effects(scene,c,golem,core,green,props):
    cyan=emit_mat("Cyan Wi-Fi waves",rig.srgb("67EAFF"),1.6)
    white=emit_mat("Exam storm white",rig.srgb("E0FFD6"),.95)
    brown=color("Cold coffee splash","8F582E",rough=.34)
    rng=random.Random(126)
    for i in range(3):
        paper=S.sheet(c,'Fight volley scantron',(0,0,0),size=.85)
        a=B['volley']+i*9
        arc(paper,a,a+12,(.25,5.1,1.85),(3.75,1.95,1.20+i*.08),.12)
        rot(paper,a,(0,0,20+i*12))
        rot(paper,a+12,(15,0,60),'CONSTANT')
        show(paper,(a,a+13))
    for hit in (B['block'],B['counter'],B['stomp']):
        position=(-.66,4.10,1.52) if hit==B['block'] else ((1.16,4.10,1.52) if hit==B['counter'] else (.26,5.20,.15))
        for i in range(8):
            a=i*math.tau/8
            p=Vector(position)
            streak=line_curve('Book block impact star',c,(p+Vector((math.cos(a)*.12,0,math.sin(a)*.12)),
                p+Vector((math.cos(a)*.33,0,math.sin(a)*.33))),white,.018)
            show(streak,(hit,hit+4))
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
    cam=Coverage(scene,shakes=[(B["burst"],.037,6),(B["splash"],.04,3),(B["doors"]+6,.033,6),
                             (B['block'],.045,4),(B['counter'],.045,4),(B['stomp'],.055,6)])
    entries=[
        (1,TRACK,"Cold-open paper chase",(.0,-.7,1.60),(0,4.7,1.68),26),
        (B["table"],OTS,"Michael needs his wings",(-.12,-2.7,1.62),(.03,.43,1.51),39),
        (at("L02",.32),TRACK,"Michael points at the missing wings",(-1.0,-2.3,1.72),(.0,.28,1.45),39),
        (at("L02",.65),ECU,"Wayne has the exact box",(2.1,.05,1.65),(3.20,2.80,1.45),43),
        (at("L03",.46),TRACK,"Wayne exits toward vending",(2.46,-.5,1.72),(3.85,3.55,1.37),35),
        (B["girls"],OTS,"Maya and Chloe arrive",(-4.15,-1.30,1.70),(-2.85,2.85,1.49),29),
        (at("L04",.55),TRACK,"Mir freezes while Maya talks",(1.68,-1.95,1.70),(1.56,.29,1.54),42),
        (at("L05"),ECU,"Mir panics around girls",(1.68,-1.75,1.64),(1.56,.29,1.54),50),
        (B["coffee_down"]-10,TRACK,"Chloe sets down the iced coffee",(-3.90,1.1,1.65),(-1.30,2.40,1.35),32),
        (at("L05",.67),WIDE,"Maya and Chloe leave the table",(-4.10,1.0,1.85),(-1.50,5.0,1.45),27),
        (at("L06"),OTS,"Mir presents the cram router",(.64,-1.70,1.65),(1.53,.38,1.50),39),
        (at("L06",.27),ECU,"Batteries foil and copper fork",(1.10,-2.0,1.62),(1.55,.05,1.38),45),
        (B["router_slam"]-8,TRACK,"Router slams onto oak",(2.60,3.70,1.70),(1.70,1.20,1.35),33),
        (at("L06",.78),OTS,"Mir powers his study shortcut",(2.95,2.8,1.65),(1.75,.50,1.45),39),
        (at("L07"),ECU,"KC tries to stop the router",(-2.10,-1.51,1.62),(-1.95,.32,1.55),45),
        (B["zap"]-4,WIDE,"1974 archive line and paper golem",(-1.21,-1.61,1.82),(.46,4.90,1.73),30),
        (at("L08"),TRACK,"Mir dives behind the desk",(4.30,-.81,1.71),(2.79,1.80,1.25),32),
        (at("L09"),ECU,"Michael defends his name",(.34,-1.71,1.62),(.0,.35,1.49),44),
        (at("L09",.49),TRACK,"Study guide gets eaten",(-1.1,-1.45,1.75),(.14,3.8,1.70),32),
        (B['fight'],WIDE,'Golem winds up against the book shields',(-3.8,2.0,1.80),(-.05,4.25,1.55),26),
        (B['fight']+48,TRACK,'Michael blocks the second paper fist',(3.4,6.15,1.80),(.85,4.18,1.62),32),
        (B['fight']+92,OTS,'Mir ducks the scantron volley',(4.40,.25,1.55),(3.05,2.05,.95),32),
        (B['fight']+136,WIDE,'Golem stomp knocks the book shields back',(-3.7,1.3,1.65),(.0,4.60,1.20),24),
        (B["wayne_back"],OTS,"Wayne knows the caffeine lore",(2.90,.13,1.68),(3.05,3.75,1.49),37),
        (at("L10",.34),ECU,"Wayne points out the lab ink",(2.00,.78,1.73),(2.95,3.75,1.48),40),
        (at("L10",.73),OTS,"KC spots the cold coffee",(-2.85,1.0,1.78),(-1.05,3.04,1.44),33),
        (at("L11"),TRACK,"KC grabs the iced coffee",(-3.29,.90,1.64),(-.86,2.58,1.39),34),
        (B["leap"]-5,WIDE,"Liquidate the assets",(-4.36,.0,1.89),(-.80,3.86,1.67),27),
        (B["dissolve"]+24,OTS,"Golem dissolves into wet paper",(-4.40,1.0,1.63),(-1.20,4.75,1.40),29),
        (B["doors"]-4,WIDE,"Dean kicks open the library doors",(.69,4.39,1.38),(0,8.92,1.55),32),
        (at("L12",.49),ECU,"Dean fires the crew",(.63,4.82,1.70),(0,6.80,1.70),43),
        (B["morning"],OTS,"Morning cleanup fee",(-.15,-5.40,1.75),(-.15,.40,1.35),26),
        (at("L13",.35),TRACK,"The exhausted crew stare at their bill",(-1.8,-2.3,1.70),(-.1,.32,1.4),32),
        (at("L13",.65),ECU,"Five hundred dollar bill",(.16,.32,2.17),(0,1.58,1.01),40),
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
