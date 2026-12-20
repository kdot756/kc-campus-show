"""Animated, editable Blender production for Our First Shift in Haunted Blackwood Hall."""
import hashlib
import json
import math
import random
import sys
import traceback
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from ep12 import scene_audio
from kc import anim as A, rig, sets, sets_ep15 as lounge, sets_ep25 as S, walk_ep11 as W
from kc.acting_ep12 import add_armatures, aim_hand, snap
from kc.acting_ep13 import mark
from kc.acting_ep19 import finalize_stable
from kc.camera_ep12 import Coverage, ECU, OTS, TRACK, WIDE
from kc.effects_ep12 import show
from kc.props_ep18 import Hero, line_curve, world
from kc.props_ep19 import astro_book
from kc.sets_ep04 import color, light
from kc.util import box, coll, emit_mat, empty, sphere

ROOT = HERE.parents[1]
AUD = ROOT / "Audio/EP25/production"
REPORT = HERE / "renders/EP25"
PLAN = json.loads((AUD/"timeline.json").read_text(encoding="utf8"))
LINES = {row["id"]:row for row in PLAN["lines"]}
B = PLAN["beats"]
END = PLAN["end"]
LX = lounge.LX


def at(lid, progress=0):
    row = LINES[lid]
    return row["f0"] + round((row["f1"]-row["f0"])*progress)


def loc(item, frame, position, interpolation="LINEAR"):
    A.key(item,"location",frame,position,interpolation)


def rot(item, frame, angles, interpolation="BEZIER"):
    A.key(item,"rotation_euler",frame,A.rad(angles),interpolation)


def scale(item, frame, amount, interpolation="LINEAR"):
    A.key(item,"scale",frame,(amount,)*3,interpolation)


def actor_mark(actor, frame, x, y, yaw=0, z=.016, **pose):
    mark(actor,frame,x,y,yaw,z=z,**pose)


def running(actor, first, last, position, target, carry=()):
    actor_mark(actor,first,*position,0,Torso=(15,0,0))
    W.animate(actor,first,last,(position,target),first_yaw=0,end_yaw=0,
              stride=.73,swing=36,lift=.13,carry=carry,ground=lambda x,y:.016)
    for f in range(first,last,8):
        rot(actor["Torso"],f,(17,0,2 if (f-first)%16 else -2))


def create_cast():
    wardrobe = {
        "KC":("4A2E1B",dict(shirt="1A1A1A",pants="C2B280",shoes="F5F0E1")),
        "Michael":("4A2E1B",dict(shirt="2E6F40",pants="6E737B")),
        "Mir":("8D5B4C",dict(shirt="008080",jacket="D4AF37",jacket_trim="F5F0E1",pants="2B4C7E")),
        "Wayne":("8D5B4C",dict(shirt="E66C2C",pants="222428",shoes="C92A2A")),
    }
    for name,(skin, clothes) in wardrobe.items():
        rig.SKIN[name] = rig.srgb(skin)
        rig.CAST[name].update({k:rig.srgb(v) for k,v in clothes.items()})
    rig.CAST["Mir"]["hair"] = "locs"
    actors = {name:rig.build(name) for name in (*wardrobe,"Terry")}
    for lock in actors["Mir"]["Head"].children:
        if lock.name.startswith("Mir_Loc") and "Bun" not in lock.name:
            lock.scale.z *= .72
            lock.location.z += .041
    actors["Ms. Gable"] = S.build_gable()
    return actors


def present_day(scene, cast, hinges, collection):
    k,m,mi,w,t = (cast[key] for key in ("KC","Mir","Michael","Wayne","Terry"))
    sitting = dict(LegR=(-82,6,0),LegL=(-82,-6,0))
    first, last = at("L02"), at("L04")
    for frame in (first,at("L12")):
        actor_mark(w,frame,LX+.81,2.30,-9,z=.035,ArmL=(-68,-8,0),ArmR=(-22,15,0),**sitting)
        actor_mark(t,frame,LX-.55,2.14,0,z=.054,Head=(19,0,6),ArmR=(-70,15,0),ArmL=(-70,-15,0),**sitting)
        actor_mark(m,frame,LX-.96,1.18,21,Torso=(6,0,0),Head=(3,0,1))
        actor_mark(k,frame,LX-2.17,1.93,-3,Torso=(4,0,0),Head=(3,0,8))
        actor_mark(mi,frame,LX-3.20,1.48,15,Torso=(-3,0,0),Head=(4,0,4))
    snap(w,first+9,ArmL=(-123,-7,-6),Head=(14,0,-9))
    snap(w,at("L02",.39),ArmL=(-83,-8,0),Head=(-4,0,-9),Torso=(4,0,-8))
    snap(w,at("L02a",.21),ArmL=(-57,-18,0),Torso=(-7,0,8),Head=(3,0,-18))
    snap(m,at("L02a",.17),Torso=(15,-5,2),ArmL=(-82,2,4),Head=(2,0,12))
    snap(m,at("L02a",.54),Torso=(4,-4,1),ArmL=(-51,-36,9),Head=(-8,0,9))
    snap(w,at("L02b",.49),Torso=(11,0,-7),ArmR=(-51,29,1),Head=(4,0,-21))
    snap(t,at("L02b",.69),ArmL=(-65,-35,5),Head=(-3,-6,14))
    snap(k,at("L03",.35),Torso=(15,0,8),ArmR=(-64,23,7),Head=(-3,0,-9))
    snap(mi,at("L03",.38),Torso=(5,0,4),Head=(5,0,15))
    snap(k,at("L03",.72),ArmR=(-15,13,0),Head=(2,0,7))
    snap(w,at("L12")+3,ArmL=(-95,-4,0),Head=(-10,0,-7))
    snap(w,at("L12",.71),ArmL=(-73,-14,0),Torso=(-6,0,-2))
    snap(w,at("L13",.39),Torso=(13,0,-9),ArmR=(-58,25,0),Head=(-8,0,-8))

    bag = S.pretzels(collection)
    link = bag.held(scene,w,"L",first,orient=(8,0,-9))
    show(bag.root,(first,last),(at("L12"),END))
    closed, book = astro_book(collection)
    for ob in (closed.root,*closed.root.children_recursive):
        bpy.data.objects.remove(ob,do_unlink=True)
    book.hand(t,"R",first,None,offset=(.12,0,.055),rotation=(69,0,-13))
    show(book.root,(first,last),(at("L12"),END))

    release = B["pretzels"]
    left = (LX+.62,1.82,.02)
    loc(w["Root"],release-26,(LX+.81,2.30,.035),"BEZIER")
    loc(w["Root"],release-10,left,"CONSTANT")
    snap(w,release-12,LegR=(0,0,0),LegL=(0,0,0),Torso=(24,0,-11),Head=(8,0,5))
    # The front of the couch clears before Wayne reaches down to the nearby table.
    snack_table = color("Miller Hall side table oak","986343")
    box("Pretzel landing table top",collection,(.81,.54,.052),(LX+.65,1.03,.645),snack_table,bevel=.029)
    for x in (.34,.95):
        for y in (.85,1.22):
            box("Pretzel landing table legs",collection,(.06,.06,.66),(LX+x,y,.33),snack_table,bevel=.016)
    rest = Vector((LX+.72,1.235,.671))
    for f in (release-7,release):
        aim_hand(scene,w,f,"L",rest+Vector((0,0,.035)))
    bag.release(scene,link,release)
    bag.rest(release+3,rest,(0,0,-.12))
    snap(w,release+8,Torso=(5,0,0),ArmL=(-12,-11,0),ArmR=(-9,12,0))
    camera_exit_first = max(release+3,at("L13",1))
    a,z = release+9,B["exit"]
    W.animate(w,a,z,((left[0],left[1]),(LX+1.50,1.69),(LX+3.12,2.14),(LX+3.12,4.57)),
              first_yaw=-9,end_yaw=180,stride=.61,swing=27,lift=.11,ground=lambda x,y:.016)
    for i, hinge in enumerate(hinges):
        rot(hinge,a-6,(0,0,0))
        rot(hinge,a+6,(0,0,-98 if i==0 else 98),"CONSTANT")
    for i, actor in enumerate((k,m,mi,t)):
        f = camera_exit_first+4+i*2
        snap(actor,f,Torso=(-9,4-i*3,4),Head=(-17,0,10),ArmL=(-42,-23,9))
        snap(actor,f+12,Torso=(10,-4+i,3),Head=(9,0,13))
        snap(actor,f+23,Torso=(-8,3,0),Head=(-9,0,10))
    return dict(snack=bag.root, book=book.root, release=release)


def arc(obj, first, last, begin, finish, peak, spin=130):
    for frame in range(first,last+1):
        t = (frame-first)/(last-first)
        p = Vector(begin).lerp(Vector(finish),t)
        p.z += peak*4*t*(1-t)
        loc(obj,frame,p)
        if spin:
            rot(obj,frame,(spin*t,.44*spin*t,-.47*spin*t),"LINEAR")


def blackout_act(scene, cast, collection, lid, portraits, lamps, glow, terminal):
    k,m,mi,g = (cast[key] for key in ("KC","Mir","Michael","Ms. Gable"))
    monster,core,arms,clothes,palette,ecto = S.monster(collection)
    rng = random.Random(25)
    rewind = B["rewind"]
    for i,(actor,x,y) in enumerate(((k,-.48,5.0),(m,-.87,7.13),(mi,.79,6.52))):
        running(actor,1,rewind-1,(x,y),(x,y-7.2))
        snap(actor,17+i*5,Head=(3,0,9-i*15))
        snap(actor,43+i*7,Head=(-8,0,13-i*13))
    loc(monster,1,(.25,7.90,.025))
    loc(monster,rewind-1,(.25,.88,.025),"CONSTANT")
    for f in range(10,rewind-1,18):
        for j,arm in enumerate(arms):
            wave = 1 if (f//18+j)%2 else -1
            rot(arm,f,(19*wave,12*wave,9*wave))
    sock_start = (24,57,87)
    for i, first in enumerate(sock_start):
        projectile = S.fabric_shape(collection,"Flying ectoplasm sock", "sock", .47,ecto,None)
        duration = 19
        y = 5.7-7*first/max(1,rewind)
        arc(projectile,first,first+duration,(.56,y+2.1,2.0),(.48-i*.42,y-1.8,.115),.13)
        show(projectile,(first,first+duration+6))

    flash = B["flashback"]
    actor_mark(k,flash,-.98,.36,16,Head=(0,0,5))
    actor_mark(mi,flash,.13,.80,4,Head=(4,0,-9),ArmR=(-51,14,0))
    actor_mark(m,flash,1.30,2.80,33,Head=(2,0,-13),ArmL=(-73,-12,0))
    snap(mi,at("L04",.25),ArmR=(-105,18,-6),Head=(4,2,-10),Torso=(13,0,1))
    snap(mi,at("L04",.70),ArmR=(-74,15,10),Head=(-3,0,14),Torso=(7,0,-9))
    snap(k,at("L05") + 7,Torso=(12,-9,-6),Head=(-10,0,-24),ArmL=(-63,-49,15))
    snap(mi,at("L05") + 10,Head=(-1,0,-26))
    for f in (at("L05")+15,at("L05",.49),at("L05",.85)):
        sleeve = world(scene,mi["ArmR"],f) @ Vector((0,-.15,-.27))
        aim_hand(scene,k,f,"L",sleeve)
    loc(portraits,1,(0,0,0),"CONSTANT")
    loc(portraits,at("L05")+3,(-.020,0,0),"CONSTANT")
    loc(portraits,at("L05")+17,(.019,0,0),"CONSTANT")
    loc(portraits,at("L05",.55),(-.025,0,0),"CONSTANT")

    snap(m,at("L06",.18),Torso=(13,0,-7),Head=(4,0,-24),ArmR=(-64,28,10),ArmL=(-81,-12,5))
    snap(m,at("L06",.48),Torso=(-4,0,6),Head=(-7,0,7),ArmR=(-77,23,-13))
    snap(m,B["scanner"]-7,ArmR=(-48,32,0),Head=(10,0,17),ArmL=(-81,-17,4))
    snap(m,B["burst"]+3,Torso=(-12,0,-11),Head=(-16,0,-12),ArmL=(-119,-26,0),ArmR=(-60,32,12))

    rot(lid,1,(0,0,0),"CONSTANT")
    for f,angle in ((B["scanner"]-4,0),(B["scanner"]+2,6),(B["scanner"]+8,2),
                    (B["burst"]-6,10),(B["burst"]-2,1),(B["burst"]+7,-111),(B["burst"]+15,-104)):
        rot(lid,f,(angle if angle<0 else -angle,0,0))
    loc(monster,B["burst"]-1,(.92,4.30,-2.58))
    loc(monster,B["burst"]+20,(.83,4.06,.045))
    loc(monster,B["burst"]+29,(.74,3.76,.07),"CONSTANT")
    for i,lamp in enumerate(lamps):
        for f,gain in ((1,54),(at("L05")+i*2,54),(at("L05")+i*2+2,18),
                       (at("L05")+i*2+5,46),(at("L05")+i*2+9,54),(B["burst"]-1,54),
                       (B["burst"]+3,23),(B["burst"]+10,54)):
            A.light_key(lamp,f,gain)
    for f,gain in ((1,0),(B["seep"],0),(B["seep"]+20,39),(B["burst"],186),
                   (B["burst"]+17,45),(at("L07"),0)):
        A.light_key(glow,f,gain)

    start,end = at("L07"),at("L08")-1
    for actor,x,y in ((k,-.59,4.9),(m,.86,6.51),(mi,-.61,6.86)):
        running(actor,start,end,(x,y),(x,y-4.24),("R",) if actor is mi else ("L",) if actor is m else ())
    loc(monster,start,(.29,7.79,.06))
    loc(monster,end,(.33,3.38,.03),"CONSTANT")
    towel = S.fabric_shape(collection,"Flying gym towel","towel",.84,palette[2],None)
    f = B["towel"]
    arc(towel,f,f+12,(.25,6.29,1.95),(-1.20,1.02,.102),.18)
    show(towel,(f,f+31))

    first = at("L08")
    actor_mark(k,first,-.71,-.04,11,Head=(-4,0,8))
    actor_mark(mi,first,.27,.84,-7,ArmR=(-65,20,0),Head=(4,0,-9))
    actor_mark(m,first,1.25,1.64,-9,ArmL=(-83,-10,0),Head=(5,0,-10))
    loc(monster,first,(.56,3.43,.035),"CONSTANT")
    snap(mi,B["hoodie"]-5,Torso=(-9,0,-18),Head=(1,0,5),ArmR=(-127,40,-21))
    snap(mi,B["bat"]-1,Torso=(11,0,7),Head=(4,0,9),ArmR=(-75,12,7))
    snap(mi,B["bat"]+8,Torso=(8,0,16),ArmR=(-67,-13,11))
    binder = S.book(collection,"Michael's blue RA Code binder","234B96",("RA","CODE"))
    binder.held(scene,mi,"R",flash,offset=(0,-.01,.015),orient=(36,0,0))
    show(binder.root,(flash,B["present"]))
    target = world(scene,binder.root,B["bat"]) @ Vector((0,-.045,.10))
    hoodie = S.fabric_shape(collection,"Deflected hoodie","hoodie",.51,palette[0],None)
    arc(hoodie,B["hoodie"],B["bat"],(.42,2.94,1.87),target,.16)
    arc(hoodie,B["bat"],B["bat"]+15,target,(-1.60,.72,.14),.15)
    show(hoodie,(B["hoodie"],at("L10a")))

    entry = at("L09")-20
    actor_mark(g,entry,-.40,2.56,-22,z=.075,ArmL=(-72,-13,0),Head=(-5,0,12))
    loc(g["Root"],entry,(-.40,2.56,.075))
    loc(g["Root"],at("L09")+10,(-.57,1.61,.084),"BEZIER")
    snap(g,at("L09")+13,ArmR=(-106,22,0),Head=(-3,0,19))
    snap(g,at("L09",.39),ArmR=(-76,14,0),Head=(11,0,-10))
    snap(m,at("L09")+8,Head=(-9,0,-16),Torso=(-13,0,7))
    actor_mark(k,at("L09"),.21,-.12,-23,Head=(0,0,-19),Torso=(-5,0,8))
    loc(g["Root"],at("L09",.53),(-.59,1.59,.085),"BEZIER")
    loc(g["Root"],B["phase"],(-1.90,1.63,.092),"LINEAR")
    loc(g["Root"],at("L10")-4,(-2.89,1.63,.107),"CONSTANT")
    rot(g["Root"],at("L09",.58),(0,0,-22),"BEZIER")
    rot(g["Root"],at("L09",.73),(0,0,-72),"CONSTANT")
    show(g["Root"],(entry,at("L10")))
    clipboard = Hero("Ms. Gable's wooden clipboard",collection)
    backing = color("Clipboard golden oak","9C8271")
    paper = color("Clipboard duty sheets","E0E7D8")
    box("Wood clipboard board",collection,(.30,.037,.40),(0,0,.06),backing,clipboard.root,bevel=.013)
    box("Blank duty rounds sheet",collection,(.25,.012,.33),(0,-.023,.058),paper,clipboard.root,bevel=.006)
    box("Clipboard clip",collection,(.131,.025,.049),(0,-.034,.213),backing,clipboard.root,bevel=.007)
    clipboard.held(scene,g,"L",entry,orient=(26,0,-11))
    show(clipboard.root,(entry,at("L10")))

    actor_mark(k,at("L10"),-.71,-.04,11,Head=(-4,0,8))
    snap(k,at("L10")+11,Torso=(-15,0,3),ArmR=(-55,29,0),ArmL=(-52,-22,5),Head=(-12,0,-25))
    for j,arm in enumerate(arms):
        rot(arm,at("L10"),(2,0,(-1)**j*6),"BEZIER")
        rot(arm,at("L10",.75),(-42,0,(-1)**j*30),"CONSTANT")
        rot(arm,B["impact"]+5,(36,11,(-1)**j*21))
    textbook = S.book(collection,"KC's maroon Business Law textbook","74283A",("BUSINESS","LAW"))
    side = at("L10a")
    actor_mark(k,side,-.69,.29,61,ArmR=(-49,22,-5),Head=(4,0,4))
    actor_mark(mi,side,-1.28,1.54,-5,ArmR=(-44,9,0),Head=(3,0,12))
    actor_mark(m,side,1.21,1.03,12,ArmL=(-78,-11,0),Head=(3,0,-10))
    loc(monster,side,(.39,2.76,.025),"CONSTANT")
    land = B["impact"]+23
    jump = B["leap"]-6
    loc(k["Root"],jump,(-.69,.29,.016))
    arc(k["Root"],jump,B["impact"],(-.69,.29,.016),(-.09,1.75,.30),.093,0)
    rot(k["Root"],jump,(0,0,61),"LINEAR")
    rot(k["Root"],B["impact"],(0,0,154),"CONSTANT")
    loc(k["Root"],land,(-.24,1.57,.016),"CONSTANT")
    snap(k,jump-4,ArmR=(-123,26,2),Torso=(13,0,-8),LegR=(-15,0,0),LegL=(12,0,0))
    snap(k,jump+4,Torso=(12,0,2),LegR=(-39,0,0),LegL=(32,0,0),ArmL=(-57,-28,0))
    impact = world(scene,core,B["impact"]) @ Vector((0,-.11,0))
    aim_hand(scene,k,B["impact"],"R",impact)
    snap(k,land,Torso=(16,0,0),LegR=(-13,0,0),LegL=(-11,0,0),ArmR=(-47,23,8))
    snap(k,land+8,Torso=(3,0,0),LegR=(0,0,0),LegL=(0,0,0),Head=(3,0,-15))
    textbook.held(scene,k,"R",side,offset=(0,0,.02),orient=(25,5,15))
    show(textbook.root,(side,B["present"]))
    snap(m,B["reverse"],Torso=(12,0,-7),ArmL=(-96,-11,5),ArmR=(-75,18,0),Head=(8,0,-24))

    scan, copper = S.scanner(collection)
    scan.held(scene,m,"L",flash,orient=(6,0,4))
    show(scan.root,(flash,B["present"]))
    scanner_position = world(scene,scan.root,B["scanner"]).translation
    line_curve("Copper ground lead",collection,(scanner_position,(1.54,3.22,.84),terminal),copper,.014)
    lead = bpy.data.objects["Copper ground lead"]
    show(lead,(B["scanner"]-12,B["burst"]+3))
    vortex(scene,collection,scan,monster,core,clothes,palette,impact,rng)
    show(monster,(1,at("L02")),(B["burst"],B["clothes"]-7))
    return dict(monster=monster, core=core, scanner=scan.root, binder=binder.root,
                textbook=textbook.root, hoodie=hoodie, wardrobe=clothes, gable_clipboard=clipboard.root)


def vortex(scene, collection, scan, monster, core, clothes, palette, impact, rng):
    blue = emit_mat("Cyan ectoplasm suction",rig.srgb("67EFFF"),2.1)
    lime = emit_mat("Lime spectral sparks",rig.srgb("A7FF53"),2.9)
    warm = emit_mat("Scanner blue-white sparks",rig.srgb("C6E4FF"),2.2)
    for name,f,contact,tint,count,span in (
        ("Service panel",B["scanner"],(1.77,3.30,1.05),warm,10,14),
        ("Chest blast",B["burst"],(.87,3.90,.78),lime,16,22),
        ("Textbook strike",B["impact"],impact,lime,22,19),
    ):
        for i in range(count):
            star = box(name+" spark",collection,(.024,.028,.17+(.034*(i%3))),contact,tint,bevel=.010)
            end = Vector(contact)+Vector((rng.uniform(-.89,.89),rng.uniform(-.67,.30),rng.uniform(-.45,.76)))
            length = span-2*(i%4)
            arc(star,f,f+length,contact,end,.12,spin=71+i*8)
            scale(star,f,1)
            scale(star,f+length,.13)
            show(star,(f,f+length))
    mist_material = S.mat("Translucent green chest mist",rig.srgb("64CF50"),
                          emission=rig.srgb("46BC35"),strength=.47,alpha=.14)
    for i in range(12):
        w = .13+.026*(i%3)
        x = .92+rng.uniform(-.85,.64)
        puff = sphere("Drifting ectoplasm wisp",collection,1,(x,4.00,.54),mist_material,
                      scale=(w*2.2,w*1.31,w*.55),segs=10)
        f = B["seep"]+i*3
        loc(puff,f,(x,4.00,.53))
        loc(puff,f+37,(x-.40,3.45,.47+i*.020),"BEZIER")
        show(puff,(f,min(f+38,at("L07"))))
    first = B["vortex"]
    endpoint = world(scene,scan.root,first).translation + Vector((-.09,-.033,.12))
    origin = world(scene,core,first).translation
    axis = (endpoint-origin).normalized()
    lateral = axis.cross(Vector((0,0,1))).normalized()
    vertical = lateral.cross(axis).normalized()
    for i in range(5):
        coordinates = []
        for j in range(27):
            t = j/26
            angle = t*math.tau*2.7+i*math.tau/5
            radius = .48*(1-t)+.046
            coordinates.append(origin.lerp(endpoint,t)+radius*(math.cos(angle)*lateral+math.sin(angle)*vertical))
        streak = line_curve("Spiraling cyan ectoplasm",collection,coordinates,blue,.018+i*.002)
        show(streak,(first+2*i,B["clothes"]-6+i))
    for i,part in enumerate(clothes):
        f = B["clothes"]-7
        where = world(scene,part,f).translation
        loose = S.fabric_shape(collection,"Collapsed laundry",("hoodie","sock","towel")[i%3],
                               .46+.05*(i%4),palette[i%len(palette)],None)
        landing = Vector((.46+rng.uniform(-.87,.86),2.78+rng.uniform(-.36,.52),.105))
        arc(loose,f,B["clothes"]+5+(i%7),where,landing,.05,spin=90)
        show(loose,(f,B["present"]))
    loc(monster,B["impact"]+2,(.39,2.76,.025),"BEZIER")
    loc(monster,B["impact"]+14,(.47,2.93,.024),"CONSTANT")
    rot(monster,B["impact"]-1,(0,0,0),"BEZIER")
    rot(monster,B["impact"]+7,(-12,7,11),"BEZIER")
    rot(monster,first-1,(-4,4,3),"BEZIER")
    scale(core,first,1)
    scale(core,B["clothes"]-8,.14)


def faces(actors):
    tone = A.Faces(actors,END)
    angry, happy, shocked, deadpan, worried = 4,2,5,6,3
    expressions = {
        "L01": {"KC":shocked,"Mir":worried,"Michael":angry}, "L02":{"Wayne":deadpan,"Terry":deadpan,"Mir":shocked},
        "L02a":{"Mir":angry,"Wayne":deadpan,"Terry":deadpan}, "L02b":{"Wayne":angry,"Terry":deadpan,"Mir":angry},
        "L03":{"KC":deadpan,"Michael":worried}, "L04":{"Michael":angry,"KC":worried,"Mir":deadpan},
        "L05":{"KC":shocked,"Michael":worried,"Mir":deadpan}, "L06":{"Mir":deadpan,"Michael":angry,"KC":shocked},
        "L07":{"KC":shocked,"Mir":shocked,"Michael":angry}, "L08":{"Michael":angry,"KC":shocked,"Mir":shocked},
        "L09":{"Ms. Gable":happy,"KC":shocked,"Mir":shocked,"Michael":worried}, "L10":{"KC":shocked,"Michael":shocked},
        "L10a":{"KC":angry,"Mir":shocked,"Michael":shocked}, "L11":{"Mir":angry,"KC":shocked,"Michael":shocked},
        "L12":{"Wayne":shocked,"Mir":deadpan,"Terry":deadpan}, "L13":{"Wayne":shocked,"Mir":deadpan,"Terry":deadpan},
    }
    rows = list(LINES.values())
    for i,row in enumerate(rows):
        z = rows[i+1]["f0"] if i+1 < len(rows) else END
        for who,eye in expressions[row["id"]].items():
            tone.expr(who,row["f0"],z-1,eyes=eye)
        for f in row["mouth"]:
            tone.talk[row["speaker"]][f] = 1 if f%4==0 else 2
    for i,who in enumerate(("KC","Mir","Michael","Terry")):
        tone.expr(who,B["laugh"]+i*3,END-1,eyes=happy,mouth=3)
    finalize_stable(tone,25,blink_until=END-3)
    head = actors["KC"]["Head"]
    water = emit_mat("KC pale cyan cartoon sweat",rig.srgb("82D6FE"),.72)
    drop = sphere("KC panic sweat drop", head.users_collection[0],1,(.157,-.143,.33),water,
                  head,scale=(.027,.018,.053),segs=12)
    drop.rotation_euler.y = -.27
    show(drop,(12,B["lounge"]),(at("L05")+8,at("L06")),(at("L07"),at("L07",1)),
         (at("L10")+5,at("L10a")))


def coverage(scene,actors):
    shots = Coverage(scene,shakes=[(B["burst"],.040,6),(B["impact"],.049,6)])
    # Blackwood coverage stays forward of the cast. The ghost and monster each get room above the actors.
    entries = [
        (1, TRACK, "A Cold-open chase",(.11,1.4,1.63),(-.31,5.32,1.81),24),
        (at("L02"), OTS, "B Lounge couch and pretzels",(LX-.24,-2.41,1.59),(LX-.19,1.96,1.33),32),
        (at("L03"), ECU, "C KC starts the flashback",(LX-2.75,-1.16,1.63),(LX-2.68,1.73,1.53),36),
        (at("L04"), OTS, "D Checking the east corridor",(.00,-2.86,1.69),(-.11,.95,1.47),34),
        (at("L05"), ECU, "D Portrait follows KC",(.22,-2.29,1.67),(-.61,.63,1.53),38),
        (at("L06"), OTS, "E Mir presents the scanner",(1.17,.03,1.67),(1.26,2.73,1.45),45),
        (B["burst"]-9, WIDE, "E The chest erupts",(.50,-.91,1.50),(.81,3.63,1.65),32),
        (at("L07"), TRACK, "F Towel down the hall",(.15,1.4,1.68),(-.13,5.5,1.71),26),
        (at("L08"), OTS, "G Michael bats away the hoodie",(.72,-2.74,1.69),(.13,.95,1.60),34),
        (at("L09"), TRACK, "H Ms. Gable walks through oak",(-.38,-2.36,1.56),(-.73,1.46,1.48),33),
        (at("L10"), ECU, "I KC spots the ghost",(-.12,-2.39,1.64),(-.43,.30,1.55),41),
        (at("L10a"), TRACK, "J Business Law makes contact",(1.67,-.17,1.65),(-.28,1.65,1.66),25),
        (at("L11"), OTS, "K Reverse the scanner",(1.55,-1.58,1.69),(.61,1.91,1.51),33),
        (at("L12"), ECU, "L Back to present day",(LX+.14,-1.20,1.49),(LX+.13,2.09,1.35),34),
        (at("L13"), OTS, "M Wayne remembers Blackwood",(LX+.07,-1.81,1.63),(LX+.12,2.03,1.34),35),
        (at("L13",1), WIDE, "M Wayne exits through the open door",(LX+1.29,-3.08,1.77),(LX+1.68,2.81,1.52),33),
        (B["exit"]+3, OTS, "M The crew cracks up",(LX-1.45,-2.24,1.57),(LX-1.24,1.97,1.41),28),
    ]
    for i,(f,preset,name,eye,aim,lens) in enumerate(entries):
        stop = entries[i+1][0] if i+1 < len(entries) else END
        track = None
        if f in (1,at("L07")):
            start = f
            edge = B["rewind"]-1 if f==1 else stop-1
            initial_y = A.cur(actors["KC"]["Root"],"location",start)[1]
            def track(frame,t,eye=eye,aim=aim,edge=edge,initial_y=initial_y):
                sample = min(frame,edge)
                # The last ten frames unwind the chase camera before the lounge cut.
                if frame>edge:
                    sample = edge-2*(frame-edge)
                y = A.cur(actors["KC"]["Root"],"location",sample)[1]-initial_y
                return Vector(eye)+Vector((0,y,0)),Vector(aim)+Vector((0,y,0))
        elif f==at("L09"):
            def track(frame,t,eye=eye,aim=aim):
                x = A.cur(actors["Ms. Gable"]["Root"],"location",frame)[0]
                return eye,Vector(aim)+Vector((min(0,x+.63)*.53,0,0))
        shots.shot(f,stop,preset,name,eye,aim,lens,track=track)
    return shots.shots


def main():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene
    scene.name = "EP25 · Our First Shift in Haunted Blackwood Hall"
    scene["episode_id"] = "EP25"
    scene["timeline_sha256"] = hashlib.sha256((AUD/"timeline.json").read_bytes()).hexdigest()
    scene.frame_start, scene.frame_end = 1,END-1
    sets.world_and_render(scene,30)
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = .37
    scene.render.resolution_x,scene.render.resolution_y = 1080,1920
    scene.render.resolution_percentage = 78
    scene.eevee.use_raytracing = False
    scene.eevee.use_fast_gi = False
    scene.eevee.taa_render_samples = 12
    scene.render.dither_intensity = 0

    hinges = lounge.lounge()
    lounge_col = bpy.data.collections[lounge.LOUNGE_NAME]
    corridor, lid, portraits, lamps, glow, terminal = S.corridor()
    actors = create_cast()
    home = present_day(scene,actors,hinges,lounge_col)
    assets = blackout_act(scene,actors,corridor,lid,portraits,lamps,glow,terminal)
    for who in ("Wayne","Terry"):
        show(actors[who]["Root"],(at("L02"),at("L04")),(at("L12"),B["exit"] if who=="Wayne" else END))
    add_armatures(actors,scene)
    faces(actors)
    shots = coverage(scene,actors)
    scene_audio(scene,PLAN,AUD,"EP25")
    for label, frame in B.items():
        scene.timeline_markers.new("Beat · "+label,frame=frame)
    scene["shots"] = json.dumps(shots)
    scene["actors"] = json.dumps({k:v["Root"].name for k,v in actors.items()})
    scene["props"] = json.dumps({k:v.name for k,v in (home|assets).items() if isinstance(v,bpy.types.Object)})
    scene["review_frames"] = json.dumps(sorted({1,*B.values(),*(s["f0"]+min(20,(s["f1"]-s["f0"])//2) for s in shots)}))
    scene.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.overlay.show_overlays = False
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"ep25.blend"))
    (REPORT/"build.log").write_text(f"Saved {END-1} frames, {len(shots)} cameras, {len(actors)} characters.\n",
                                    encoding="utf8")


if __name__ == "__main__":
    REPORT.mkdir(exist_ok=True,parents=True)
    try:
        main()
    except Exception:
        (REPORT/"build.log").write_text(traceback.format_exc(),encoding="utf8")
        raise
