
"""Frame-locked R6 performance and single-instance practical prop tracks."""

import math

import bpy
from mathutils import Euler, Matrix, Vector

from . import anim as A, walk_ep11 as W
from .acting_ep12 import aim_hand, evaluated, snap
from .acting_ep13 import cast_assets as laundry_cast, mark
from .effects_ep12 import show
from .rig import CAST, SKIN, build, srgb
from .sets_ep04 import color
from .sets_ep14 import (
    CHEF, CINNAMON, COOKER, IRON, KEYS, KITCHEN_DOOR, LOUNGE_DOOR, LOUNGE_X,
    OUTLET, PITCHER, PLATE, PLUG_REST, WRAPPER,
)
from .util import box, cyl, mat, sphere

LOUNGE_MARKS = {
    "Mir": (-1.96,.85,16), "Michael": (-.43,.95,12),
    "KC": (1.08,1.010,-29), "Wayne": (2.62,1.11,-17),
}
KITCHEN_MARKS = {
    "Mir": (-3.126,.256,164), "Michael": (-1.99,-1.26,8),
    "KC": (-.55,-.37,-13), "Wayne": (2.14,.37,-25),
}
CHEF_LEVEL = .068


def cast_assets():
    actors = laundry_cast()
    # The unused returning rig is discarded before adding episode-specific cast.
    maya = actors.pop("Maya")
    for obj in (*maya["Root"].children_recursive, maya["Root"]):
        bpy.data.objects.remove(obj, do_unlink=True)
    actors["MrM"] = build("MrM")
    CAST["Barnaby"] = dict(face="dean", hair="bald", hair_col=srgb("286E55"), shirt=srgb("8BC6A5"),
                            sleeves="long", pants=srgb("508F79"), pants_kind="canvas",
                            pants_len="long", shoes=srgb("487B68"), sole=srgb("317260"),
                            heavy=True, tall=1.38)
    SKIN["Barnaby"] = srgb("5DCB84")
    chef = actors["Barnaby"] = build("Barnaby",seed=1974)
    root, head, torso = (chef[k] for k in ("Root","Head","Torso"))
    col = root.users_collection[0]
    for material in bpy.data.materials:
        if not material.name.startswith("Barnaby_") or material in (chef["EyesMat"],chef["MouthMat"]):
            continue
        if material.use_nodes and (shader := material.node_tree.nodes.get("Principled BSDF")):
            shader.inputs["Emission Color"].default_value = (*srgb("32DB86"),1)
            shader.inputs["Emission Strength"].default_value = .19
            shader.inputs["Alpha"].default_value = .70
            material.surface_render_method = "BLENDED"
            material.use_transparency_overlap = False
    white = mat("Barnaby spectral ivory toque",srgb("B9E8C7"),emission=srgb("7EFFB7"),strength=.34,alpha=.87)
    apron = mat("Barnaby spectral flour-dusted apron",srgb("B4D8BD"),emission=srgb("5BDE9C"),strength=.27,alpha=.79)
    trim = color("Barnaby jade apron trim","4D9578",emission=srgb("62BF98"),strength=.20)
    stain = color("Barnaby apron stains of 1974","748C5B",rough=.67)
    mustache = color("Barnaby squared dark green mustache","256A4F",rough=.49)
    cyl("Barnaby chef hat pleat band",col,.211,.117,(0,0,.415),trim,head,verts=25,bevel=.012)
    cyl("Barnaby chef hat rolled band",col,.223,.080,(0,0,.446),white,head,verts=25,bevel=.012)
    cyl("Barnaby tall white chef toque body",col,.214,.279,(0,0,.578),white,head,
        r2=.273,verts=26,bevel=.033)
    for i in range(9):
        angle=i*math.tau/9
        sphere("Barnaby chef hat raised pleat",col,.089,(math.cos(angle)*.175,math.sin(angle)*.175,.695),
               white,head,scale=(1,1,.84),segs=10)
    box("Barnaby bib apron",col,(.498,.023,.487),(0,-.227,.281),apron,torso,bevel=.025)
    box("Barnaby apron lower folded panel",col,(.665,.029,.258),(0,-.235,.098),apron,torso,bevel=.023)
    box("Barnaby apron pocket",col,(.241,.018,.134),(.105,-.253,.143),trim,torso,bevel=.016)
    for x,z,r in ((-.156,.254,.055),(-.112,.214,.032),(.176,.351,.034)):
        sphere("Old cinnamon stain on the chef apron",col,r,(x,-.243,z),stain,torso,
               scale=(1,.079,.67),segs=9)
    for side in (-1,1):
        box("Handlebar mustache",col,(.105,.019,.025),(side*.050,-.202,.139),mustache,head,
            bevel=.009,rot=(0,side*.17,0))
        box("Chef double-breasted coat button",col,(.030,.016,.030),(side*.241,-.216,.490),trim,torso,bevel=.009)
    return actors


def mark_set(actors, placements, frame, origin=0.):
    for who,(x,y,yaw) in placements.items():
        mark(actors[who],frame,origin+x,y,yaw)


def swing(hinge, frames):
    for f, angle in frames:
        A.key(hinge,"rotation_euler",f,A.rad((0,0,angle)),"BEZIER")


def blocking(scene, actors, hinges, line, b):
    kc, mir, michael, wayne, chef, mr, dean = (
        actors[name] for name in ("KC","Mir","Michael","Wayne","Barnaby","MrM","Dean")
    )
    mark_set(actors,KITCHEN_MARKS,1)
    mark(mir,1,-2.43,-.31,9,Head=(-3,0,15),Torso=(-9,0,1),ArmR=(-28,10,0))
    mark(kc,1,-.80,-1.62,-21,Head=(-16,0,32),Torso=(-8,0,-6))
    mark(michael,1,1.85,-.88,-63,Head=(-18,5,-18),ArmL=(-44,-12,4))
    mark(chef,1,*CHEF,-4,z=CHEF_LEVEL,ArmR=(-51,17,4),ArmL=(-81,-27,6),Head=(5,0,5))
    show(chef["Root"],(1,line(2)),(b["ghost_rise"],b["ghost_poof"]))
    show(wayne["Root"],(line(2),b["black"]))
    show(mr["Root"],(b["mr_enter"],b["mr_clear"]+1))
    show(dean["Root"],(b["dean_enter"],b["black"]))
    for who in (kc,mir,michael):
        show(who["Root"],(1,b["black"]))

    mark_set(actors,LOUNGE_MARKS,line(2),LOUNGE_X)
    snap(kc,line(2)+17,Torso=(8,0,-7),Head=(11,-4,-14),ArmL=(-22,-12,7))
    snap(kc,b["wrapper"],Head=(14,1,9),ArmL=(-47,-12,9))
    snap(kc,line(2,.73),Torso=(1,0,-8),Head=(1,-6,26),ArmL=(-25,-15,4))
    snap(kc,line(3)+27,Head=(0,-6,28),Torso=(2,0,-6))
    snap(wayne,b["bite"]-17,Head=(6,-5,-8),Torso=(1,0,-3))
    snap(wayne,b["bite"]+13,Head=(2,-5,-24),ArmR=(-25,17,0))
    snap(wayne,line(3, .8),Head=(2,2,-20),ArmL=(-25,-17,-7))
    snap(mir,line(4)+11,Head=(-8,5,3),ArmL=(-30,-18,0),Torso=(-4,1,-4))
    snap(mir,b["iron_show"],ArmR=(-66,18,-10),ArmL=(-45,-17,5),Head=(-10,0,-8))
    snap(mir,line(4,.82),Torso=(-9,0,4),Head=(1,1,18),ArmL=(-21,-21,3))
    snap(mir,line(5,.21),ArmR=(-58,18,-8),ArmL=(-52,-21,-10),Head=(8,0,10))
    snap(mir,line(5,.52),ArmR=(-54,20,-7),ArmL=(-31,-18,7),Head=(-6,3,3))
    snap(mir,line(5,.8),Torso=(-7,0,4),ArmR=(-51,18,-7),ArmL=(-72,-19,-4))
    snap(mir,line(6)+39,Head=(3,3,-7),ArmL=(-10,-9,0),ArmR=(-28,12,1))
    snap(michael,b["glasses"],Torso=(0,0,-3),Head=(3,0,10),ArmL=(-112,-29,-11))
    snap(michael,line(6)+7,Head=(0,0,-23),Torso=(11,0,-7),ArmL=(-43,-17,0))
    snap(michael,line(6,.30),ArmL=(-68,-25,7),Head=(-3,0,-19))
    snap(michael,line(6,.69),ArmL=(-49,-24,5),Torso=(13,0,-7))
    snap(michael,line(6,1)-7,ArmL=(-19,-10,1),Head=(3,0,-14))
    mark(kc,line(6,2/3),LOUNGE_X+1.07,.827,-39,Torso=(2,0,-2),Head=(13,4,-8),ArmR=(-14,11,0),ArmL=(-37,-21,1))

    door = b["lounge_door"]
    for side,hinge in zip((1,-1),hinges["lounge"]):
        swing(hinge,((1,0),(door,0),(door+8,side*88),(line(8),side*88)))
    # Two lanes stagger the four crossings. The route stays in the continuous hallway set.
    for name,x,y,stagger in (("KC",1.61,2.08,0),("Mir",3.42,2.05,2),
                              ("Michael",1.61,.88,8),("Wayne",3.44,.81,10)):
        actor = actors[name]
        arms = {"ArmR":(-32,14,-2)} if name == "Mir" else {"ArmL":(-24,-10,0)} if name == "KC" else {}
        if name == "Michael":
            arms["ArmR"] = (-32,15,4)
        mark(actor,line(7),LOUNGE_X+x,y,173,Head=(2,0,-5),**arms)
        along = LOUNGE_X+x
        W.animate(actor,b["lounge_exit"]+stagger,line(8)-1,
                  ((along,y),(along,LOUNGE_DOOR+.18),(along,5.69 if stagger<4 else 4.57)),
                  stride=.43,carry=("R",) if name in ("Mir","Michael") else ("L",) if name=="KC" else (),
                  end_yaw=180)
    snap(kc,line(7)+13,Head=(-8,0,22))
    snap(kc,line(7)+37,Head=(4,0,-10))

    mark_set(actors,KITCHEN_MARKS,line(8))
    mark(mir,line(8),*KITCHEN_MARKS["Mir"],ArmR=(-48,6,-6),Head=(9,0,-2))
    snap(mir,b["iron_set"]-18,Torso=(5,0,-3),Head=(17,0,4),ArmL=(-24,-13,0))
    snap(mir,b["plug_pick"]-6,Torso=(11,0,5),Head=(17,2,11))
    snap(mir,b["plug_in"]-12,Torso=(4,0,-6),Head=(1,0,19))
    snap(mir,b["surge"]+8,Torso=(-17,0,3),Head=(-14,0,10),ArmR=(-47,18,4),ArmL=(-57,-18,3))
    snap(kc,b["surge"]+8,Head=(-20,1,-22),Torso=(-14,0,-4),ArmR=(-61,27,-4),ArmL=(-78,-24,6))
    snap(michael,b["surge"]+10,Head=(-14,1,18),Torso=(-13,0,5),ArmL=(-63,-19,5))
    snap(wayne,b["surge"]+13,Head=(-13,0,-18),ArmR=(-17,19,0))

    for side,hinge in zip((-1,1),hinges["kitchen"]):
        swing(hinge,((1,0),(line(8)-1,0),(line(8),side*87),
                     (b["surge"]+2,side*87),(b["doors_shut"],0),
                     (b["kitchen_open"],0),(b["kitchen_open"]+12,side*89)))
    rise=b["ghost_rise"]
    mark(chef,rise,CHEF[0],2.69,-4,z=-1.35,ArmL=(-32,-16,-7),ArmR=(-11,15,5),Head=(13,0,3))
    A.key(chef["Root"],"location",rise,(CHEF[0],2.69,-1.35),"BEZIER")
    A.key(chef["Root"],"location",rise+16,(CHEF[0],2.65,-.17),"BEZIER")
    A.key(chef["Root"],"location",line(9)-3,(*CHEF,CHEF_LEVEL+.082),"BEZIER")
    A.key(chef["Root"],"location",line(9)+14,(*CHEF,CHEF_LEVEL),"CONSTANT")
    snap(chef,line(9)+13,Torso=(-5,0,-3),ArmL=(-72,-23,-8),ArmR=(-52,26,10),Head=(6,0,3))
    snap(chef,b["spatula_hit"]-7,Torso=(3,0,-3),ArmL=(-103,-22,6),Head=(-11,2,-10))
    snap(chef,b["spatula_hit"],Torso=(1,0,-3),Head=(9,0,13),ArmR=(-25,17,3))
    snap(chef,b["spatula_hit"]+15,Head=(6,0,-5),ArmR=(-76,19,6))
    snap(chef,line(9,.88),Torso=(-3,0,-2),Head=(-6,0,-24),ArmR=(-20,17,4),ArmL=(-63,-31,4))

    mark(mir,line(10),-2.73,.14,17,Head=(13,0,12),ArmR=(-40,15,-7))
    snap(mir,line(10)+13,Torso=(12,0,-7),Head=(7,-3,-15),ArmL=(-62,-17,8),ArmR=(-63,19,2))
    stomp=b["mir_stomp"]
    leg=mir["LegR"]
    A.key(leg,"location",stomp-10,(leg.location.x,0.,.60),"BEZIER")
    A.key(leg,"location",stomp-5,(leg.location.x,0.,.726),"BEZIER")
    A.key(leg,"location",stomp,(leg.location.x,0.,.60),"CONSTANT")
    snap(mir,stomp,Torso=(17,0,9),Head=(14,3,-12),ArmL=(-15,-18,5),ArmR=(-47,18,-5),LegR=(-3,0,0))
    snap(mir,stomp+16,Torso=(-7,0,1),Head=(1,0,23),ArmL=(-28,-11,0),ArmR=(-16,13,3))
    snap(mir,line(10,.83),Head=(5,1,-14),Torso=(7,0,7),ArmR=(-59,20,-6))
    snap(michael,line(10)+18,Head=(4,0,-16),Torso=(0,0,-5),ArmL=(-22,-14,3))
    snap(michael,line(11)+12,Torso=(8,0,-5),Head=(0,-4,-27),ArmL=(-42,-21,3))
    snap(michael,line(11,.43),ArmL=(-46,-22,5),Head=(0,4,-23))
    glance=line(11,.5)
    mark(kc,glance,.04,-.68,-13,Head=(1,0,-19))
    mark(michael,glance,-1.61,.15,-53,Head=(0,3,-33),ArmR=(-24,12,3))
    mark(mir,glance,-3.10,.16,44,Head=(0,-3,34),ArmR=(-14,9,2))
    snap(michael,b["stare"],Torso=(5,0,4),Head=(3,0,-35),ArmL=(-13,-9,0))
    snap(mir,b["stare"],Torso=(3,0,-4),Head=(0,-6,37),ArmR=(-14,9,0))
    mark(michael,line(12),*KITCHEN_MARKS["Michael"],ArmR=(-18,11,3))
    mark(mir,line(12),-2.83,.11,22,Head=(3,1,17),ArmR=(-18,11,3))
    snap(kc,line(11,.85),Head=(0,3,19),Torso=(1,0,4),ArmL=(-11,-9,0))

    snap(wayne,line(12)+12,Torso=(-7,5,-8),Head=(3,-6,19),ArmR=(-25,28,5))
    snap(wayne,line(12,.35),Torso=(-4,5,1),Head=(-3,2,-9),ArmL=(-48,-28,8))
    snap(wayne,b["lore_menu"],Torso=(5,4,-5),Head=(-13,0,-28),ArmR=(-76,19,12))
    snap(wayne,line(12,.89),Torso=(-7,2,-2),Head=(3,0,16),ArmR=(-15,12,0),ArmL=(-18,-11,0))

    # Snap KC to the prepared station on the line break. The camera motivates the change.
    mark(kc,line(13),-1.35,.160,169,Head=(8,0,-16),Torso=(3,0,-3),ArmL=(-88,-37,3))
    snap(kc,b["pour"]-5,Head=(17,0,-12),Torso=(5,0,-3))
    snap(kc,b["batter_return"]+7,Head=(3,0,-15))
    snap(kc,b["dust"]-3,Head=(12,-5,2))
    snap(kc,b["ding"]-1,Torso=(5,0,3),Head=(13,2,4))
    snap(kc,b["plate_land"]+8,Head=(1,0,-18),Torso=(1,0,1),ArmR=(-23,15,6))
    snap(chef,b["chef_pick"]-7,Torso=(4,0,1),Head=(14,0,-14))
    snap(chef,b["chef_bite"]-3,Torso=(5,0,-2),Head=(8,0,-7),ArmL=(-72,-35,5))
    snap(chef,line(14)+13,Torso=(-7,0,2),Head=(-7,0,8),ArmL=(-58,-25,2),ArmR=(-34,17,4))
    snap(chef,line(14,.68),Torso=(-8,0,-1),Head=(-13,0,0),ArmL=(-107,-21,-5),ArmR=(-60,24,7))
    snap(kc,line(14,.72),Head=(-15,0,-9),Torso=(0,0,1))
    snap(mir,b["ghost_poof"]+10,Head=(-8,0,36),Torso=(-8,0,-5),ArmL=(-8,-3,0))

    mark(kc,line(15),*KITCHEN_MARKS["KC"],Head=(-4,0,27),ArmL=(-16,-10,1))
    mark(mr,line(15),.80,4.88,91,Head=(3,0,-18),ArmR=(-32,20,-7))
    W.animate(mr,line(15)+2,b["mr_clear"],
              ((.80,4.88),(2.98,4.78),(3.48,4.99),(3.72,5.93)),
              carry=("R",),stride=.41,first_yaw=91,end_yaw=174,swing=12)
    snap(mr,line(15,.34),Head=(2,0,-37))
    snap(mr,line(15,.67),Head=(4,0,-17))
    snap(mr,line(15,.79),Head=(-7,0,-15))
    snap(mr,line(15,.92),Head=(3,0,13))

    mark(dean,line(16),2.95,5.88,-7,Head=(6,0,-7))
    W.animate(dean,line(16)+1,line(16)+64,
              ((2.95,5.88),(2.88,KITCHEN_DOOR+.14),(2.90,3.00)),stride=.49,
              first_yaw=-7,end_yaw=-31,swing=22)
    snap(dean,line(16)+72,Head=(5,0,-33),Torso=(13,0,-8),ArmR=(-51,18,3))
    snap(dean,b["dean_point"],Head=(3,0,-18),Torso=(17,0,-7),ArmR=(-85,24,8),ArmL=(-21,-20,0))
    snap(dean,line(16,.92),Head=(-5,0,-15),Torso=(13,0,-9),ArmR=(-88,25,-2),ArmL=(-40,-19,0))
    for idx,actor in enumerate((kc,mir,michael,wayne)):
        snap(actor,line(16)+68+3*idx,Torso=(-10,0,4),Head=(-9,0,31),ArmL=(-29,-15,0))


def pose_matrix(position, angles=(0,0,0)):
    return Matrix.Translation(Vector(position)) @ Euler(A.rad(angles)).to_matrix().to_4x4()


def attach(prop, target, frame, world, *, local=None):
    transform = local if local is not None else target.matrix_world.inverted() @ world
    loc, rot, scale = transform.decompose()
    grip = prop.attach(target,frame,offset=loc,rotation=tuple(math.degrees(x) for x in rot.to_euler()),
                       name=f"Hold · {target.name}")
    grip.scale = scale
    return grip, prop.root.constraints[-1]


def redirect(scene, grip, frame, world):
    target = evaluated(scene,grip.parent,frame)
    loc, orient, _ = (target.inverted() @ world).decompose()
    A.key(grip,"location",frame,loc,"BEZIER")
    A.key(grip,"rotation_euler",frame,orient.to_euler(),"BEZIER")


def release(scene, prop, constraint, frame):
    transform = evaluated(scene,prop.root,frame)
    constraint.influence = 0
    constraint.keyframe_insert("influence",frame=frame)
    A.set_interp(prop.root,constraint.path_from_id("influence"),frame,"CONSTANT")
    prop.at(frame,transform.translation,transform.to_euler())
    return transform


def orient_hand(scene, grip, frame, anchor, angles):
    world_to_hand = evaluated(scene,grip.parent,frame)
    rotation = Euler(A.rad(angles)).to_matrix()
    redirect(scene,grip,frame,pose_matrix(world_to_hand.translation-rotation@Vector(anchor),angles))


def hero_props(scene, actors, p, line, b):
    kc,mir,michael,wayne,chef,mr = (actors[n] for n in ("KC","Mir","Michael","Wayne","Barnaby","MrM"))
    iron,plug,bun,keys,spatula,mug,pitcher,jar,plate,waffle,code = (
        p[n] for n in ("iron","plug","bun","keys","spatula","mug","pitcher","cinnamon","plate","waffle","code")
    )
    A.key(p["wrapper"],"location",1,WRAPPER,"CONSTANT")
    show(p["wrapper"],(line(2),line(8)))
    iron.at(1,IRON)
    show(iron.root,(1,line(2)),(line(2),b["black"]))
    for d in p["damage"]:
        show(d,(1,line(2)),(b["surge"]+6,b["black"]))
    A.hide(p["iron_lamp"],1,True)
    A.hide(p["iron_lamp"],line(2),False)
    A.hide(p["iron_lamp"],b["surge"]+6,True)
    drop=b["iron_set"]
    aim_hand(scene,mir,drop,"R",Vector(IRON)+Vector((0,-.344,.247)))
    hand_at_drop = evaluated(scene,mir.hand("R"),drop)
    grip, hold = attach(iron,mir.hand("R"),line(2),None,local=hand_at_drop.inverted()@pose_matrix(IRON))
    release(scene,iron,hold,drop)
    # The power brick stays with the iron through its scorch and the final scene.
    plug.at(1,OUTLET)
    plug.at(line(8),PLUG_REST,(0,0,13))
    show(plug.root,(line(8),b["black"]))
    snap(mir,drop+9,ArmR=(-14,17,5))
    aim_hand(scene,mir,b["plug_pick"],"L",Vector(PLUG_REST)+Vector((-.077,-.110,.116)))
    frame=b["plug_pick"]
    evaluated(scene,mir.hand("L"),frame)
    plug_grip, plug_hold = attach(plug,mir.hand("L"),frame,pose_matrix(PLUG_REST,(0,0,13)))
    redirect(scene,plug_grip,frame,pose_matrix(PLUG_REST,(0,0,13)))
    aim_hand(scene,mir,b["plug_in"],"L",Vector(OUTLET)+Vector((-.052,-.247,.085)))
    redirect(scene,plug_grip,b["plug_in"]-7,pose_matrix(Vector(OUTLET)+Vector((.018,-.273,.033)),(0,-10,4)))
    redirect(scene,plug_grip,b["plug_in"],pose_matrix(Vector(OUTLET)+Vector((0,-.118,0))))
    release(scene,plug,plug_hold,b["plug_in"])
    snap(mir,b["plug_in"]+7,ArmL=(-43,-14,8),Head=(-3,0,10))

    begin=line(2)
    bun_pose=pose_matrix(evaluated(scene,wayne.hand("R"),begin).translation+Vector((0,-.048,.033)),(-18,0,8))
    bun_grip,_=attach(bun,wayne.hand("R"),begin,bun_pose)
    redirect(scene,bun_grip,begin,bun_pose)
    bite=b["bite"]
    bite_target=evaluated(scene,wayne["Head"],bite)@Vector((0,-.209,.111))
    aim_hand(scene,wayne,bite,"R",bite_target+Vector((-.208,-.163,-.148)))
    redirect(scene,bun_grip,bite-6,pose_matrix(bite_target+Vector((-.073,-.154,-.038)),(-35,0,11)))
    redirect(scene,bun_grip,bite,pose_matrix(bite_target+Vector((-.052,-.115,-.035)),(-62,-9,6)))
    show(bun.root,(begin,bite+5))

    keys.at(1,KEYS)
    show(keys.root,(line(2),line(8)))
    aim_hand(scene,kc,b["keys"],"L",Vector(KEYS)+Vector((-.008,.056,.119)))
    evaluated(scene,kc.hand("L"),b["keys"])
    attach(keys,kc.hand("L"),b["keys"],pose_matrix(KEYS))
    snap(kc,b["keys"]+8,ArmL=(-19,-20,6),Head=(-3,0,11))

    for start,stop in ((1,line(2)),(b["ghost_rise"],b["ghost_poof"])):
        hand = evaluated(scene,chef.hand("L"),start)
        world = pose_matrix(hand.translation,(10,42,12))
        g, link=attach(spatula,chef.hand("L"),start,world)
        redirect(scene,g,start,world)
        if start > 1:
            orient_hand(scene,g,b["spatula_hit"]-8,(0,0,0),(11,29,22))
            hit=(.69,1.64,1.597)
            aim_hand(scene,chef,b["spatula_hit"],"L",hit)
            redirect(scene,g,b["spatula_hit"],pose_matrix(hit,(0,0,-12)))
            aim_hand(scene,chef,b["spatula_hit"]+12,"L",(.88,1.78,1.67))
            orient_hand(scene,g,b["spatula_hit"]+12,(0,0,0),(8,26,19))
        release(scene,spatula,link,stop)
    show(spatula.root,(1,line(2)),(b["ghost_rise"],b["ghost_poof"]))

    hand = evaluated(scene,michael.hand("R"),1)
    attach(code,michael.hand("R"),1,pose_matrix(hand.translation+Vector((-.035,-.08,.065)),(9,4,2)))
    show(code.root,(1,b["black"]))

    hand = evaluated(scene,mr.hand("R"),line(15))
    mug_world = pose_matrix(hand.translation-Vector((.109,0,.059)),(0,0,-4))
    mug_grip,_=attach(mug,mr.hand("R"),line(15),mug_world)
    redirect(scene,mug_grip,line(15),mug_world)
    sip=b["mug_sip"]
    sip_target = evaluated(scene,mr["Head"],sip) @ Vector((0,-.223,.121))
    sip_yaw=evaluated(scene,mr["Root"],sip).to_quaternion()
    aim_hand(scene,mr,sip-5,"R",sip_target+sip_yaw@Vector((-.296,-.178,-.217)))
    aim_hand(scene,mr,sip,"R",sip_target+sip_yaw@Vector((-.288,-.193,-.205)))
    redirect(scene,mug_grip,sip-8,pose_matrix(sip_target+Vector((-.05,-.165,-.145)),(19,-7,19)))
    redirect(scene,mug_grip,sip,pose_matrix(sip_target+Vector((-.033,-.119,-.081)),(38,-5,17)))
    redirect(scene,mug_grip,sip+17,pose_matrix(evaluated(scene,mr.hand("R"),sip+17).translation-Vector((.109,0,.06))))
    snap(mr,sip+17,ArmR=(-37,15,1))
    show(mug.root,(line(15),b["mr_clear"]+1))

    p["cooker"].at(1,COOKER)
    lid=p["cook_lid"]
    for frame,angle in ((1,0),(line(13)-1,0),(line(13)+7,-75),(b["dust"]+1,-75),
                        (line(13,1)+7,0),(b["lid_open"]-6,0),(b["lid_open"]+4,-78)):
        A.key(lid,"rotation_euler",frame,A.rad((angle,0,0)),"BEZIER")
    pitcher.at(1,PITCHER)
    a,toss,finish=b["batter_pick"],b["pour"],b["batter_return"]
    aim_hand(scene,kc,a,"L",Vector(PITCHER)+Vector((.127,-.123,.302)))
    raised=A.cur(kc["ArmL"],"rotation_euler",a)
    for f in (line(13),a-5):
        A.key(kc["ArmL"],"rotation_euler",f,raised,"CONSTANT")
    evaluated(scene,kc.hand("L"),a)
    pitcher_grip,pitcher_hold=attach(pitcher,kc.hand("L"),a,pose_matrix(PITCHER))
    redirect(scene,pitcher_grip,a,pose_matrix(PITCHER))
    aim_hand(scene,kc,toss,"L",(-1.94,.859,1.43))
    redirect(scene,pitcher_grip,toss-5,pose_matrix((-1.62,.98,1.275),(-30,-14,43)))
    redirect(scene,pitcher_grip,toss+6,pose_matrix((-1.52,1.00,1.285),(-64,0,55)))
    redirect(scene,pitcher_grip,finish-8,pose_matrix((-1.79,.91,1.134),(-12,4,13)))
    aim_hand(scene,kc,finish,"L",Vector(PITCHER)+Vector((.127,-.123,.302)))
    redirect(scene,pitcher_grip,finish,pose_matrix(PITCHER))
    release(scene,pitcher,pitcher_hold,finish)
    # The insert cuts away before the supporting arm changes to its next mark.
    A.key(kc["ArmL"],"rotation_euler",line(13,1),A.rad((-12,-18,0)),"CONSTANT")

    jar.at(1,CINNAMON)
    a,dust,finish=b["jar_pick"],b["dust"],line(13,1)+6
    aim_hand(scene,kc,a,"R",Vector(CINNAMON)+Vector((-.185,-.146,.139)))
    evaluated(scene,kc.hand("R"),a)
    jar_grip,jar_hold=attach(jar,kc.hand("R"),a,pose_matrix(CINNAMON))
    redirect(scene,jar_grip,a,pose_matrix(CINNAMON))
    aim_hand(scene,kc,dust,"R",(-.995,.825,1.493))
    redirect(scene,jar_grip,dust-5,pose_matrix((-1.23,1.045,1.49),(109,17,-26)))
    redirect(scene,jar_grip,dust+4,pose_matrix((-1.32,1.070,1.45),(135,6,-23)))
    aim_hand(scene,kc,finish,"R",Vector(CINNAMON)+Vector((-.177,-.156,.144)))
    redirect(scene,jar_grip,finish,pose_matrix(CINNAMON))
    release(scene,jar,jar_hold,finish)
    snap(kc,finish+8,ArmR=(-30,18,8))

    # The same waffle comes off the griddle and lands in the plate, then passes into Barnaby's hand.
    plate.at(1,PLATE)
    out,land=b["waffle_out"],b["plate_land"]
    start=Vector(COOKER)+Vector((0,0,.161))
    target=Vector(PLATE)+Vector((0,0,.046))
    waffle.at(1,start)
    waffle.at(out,start,(0,0,0),"BEZIER")
    waffle.at(out+6,start.lerp(target,.46)+Vector((0,-.045,.097)),A.rad((2,-7,12)),"BEZIER")
    waffle.at(land,target,A.rad((0,0,16)))
    aim_hand(scene,kc,out+2,"R",(-.944,.667,1.300))
    aim_hand(scene,kc,land-1,"R",(-.715,.664,1.25))
    turner=p["turner"]
    hand=kc.hand("R")
    first=out-2
    from_pose=pose_matrix(start+Vector((-.015,0,-.007)),(3,0,17))
    evaluated(scene,hand,first)
    turner_grip,turner_hold=attach(turner,hand,first,from_pose)
    redirect(scene,turner_grip,first,from_pose)
    mid=out+6
    redirect(scene,turner_grip,mid,pose_matrix(start.lerp(target,.46)+Vector((0,-.049,.094)),(2,-7,-16)))
    redirect(scene,turner_grip,land,pose_matrix(target+Vector((-.098,0,-.005)),(0,0,-44)))
    redirect(scene,turner_grip,land+5,pose_matrix(target+Vector((-.242,-.30,.045)),(2,-10,-25)))
    release(scene,turner,turner_hold,land+7)
    show(turner.root,(first,land+8))
    pick,chew=b["chef_pick"],b["chef_bite"]
    aim_hand(scene,chef,pick,"R",target+Vector((-.111,.064,.290)))
    evaluated(scene,chef.hand("R"),pick)
    waffle_grip,_=attach(waffle,chef.hand("R"),pick,pose_matrix(target,(0,0,16)))
    redirect(scene,waffle_grip,pick,pose_matrix(target,(0,0,16)))
    mouth=evaluated(scene,chef["Head"],chew)@Vector((0,-.195,.120))
    aim_hand(scene,chef,chew,"R",mouth+Vector((-.323,-.161,-.249)))
    redirect(scene,waffle_grip,chew-5,pose_matrix(mouth+Vector((-.112,-.211,-.104)),(46,-12,13)))
    redirect(scene,waffle_grip,chew,pose_matrix(mouth+Vector((-.055,-.103,-.069)),(63,-4,10)))
    show(waffle.root,(b["lid_open"]+4,chew+5))


def faces(actors, plan, audio):
    b = plan["beats"]
    lines = plan["lines"]
    end = plan["end"]
    face=A.Faces(actors,end)
    def span(who,first,until,eyes,mouth):
        face.expr(who,first,until-1,eyes=eyes,mouth=mouth)

    span("Mir",1,lines[1]["f0"],5,3)
    span("Mir",lines[3]["f0"],lines[5]["f0"],3,4)
    span("Mir",b["surge"],lines[9]["f0"],5,5)
    span("Mir",lines[9]["f0"],b["stare"],4,3)
    span("Mir",b["stare"],lines[11]["f0"],7,0)
    span("Mir",b["ghost_poof"],b["black"],5,0)
    span("Michael",lines[4]["f0"],lines[6]["f0"],4,3)
    span("Michael",b["surge"],lines[9]["f0"],5,3)
    span("Michael",lines[9]["f0"],b["stare"],3,4)
    span("Michael",b["stare"],lines[11]["f0"],7,0)
    span("KC",lines[1]["f0"],lines[2]["f1"],7,0)
    span("KC",b["surge"],lines[8]["f1"],5,3)
    span("KC",lines[12]["f0"],b["ghost_poof"],3,4)
    span("KC",b["dean_point"],b["black"],7,0)
    span("Wayne",lines[1]["f0"],lines[3]["f0"],2,4)
    span("Wayne",lines[11]["f0"],lines[12]["f0"],3,4)
    span("Barnaby",1,b["chef_bite"],4,3)
    span("Barnaby",b["chef_bite"],lines[13]["f0"],5,3)
    span("Barnaby",lines[13]["f0"],b["ghost_poof"],2,4)
    span("MrM",1,end,2,4)
    span("Dean",1,end,4,3)
    aliases={"Chef Barnaby":"Barnaby","Dean Vance":"Dean","Mr. M":"MrM"}
    for row in lines:
        if not row["vo"]:
            face.lipsync(aliases.get(row["speaker"],row["speaker"]),str(audio/row["file"]),row["start"])
    face.finalize(seed=1401)
