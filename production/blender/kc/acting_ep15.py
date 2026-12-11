"""R6 character performances and world-space prop handoffs for EP15."""
import math

import bpy
from mathutils import Euler, Matrix, Vector

from . import anim as A, props_ep15 as P, rig, walk_ep11 as W
from .acting_ep12 import aim_hand, evaluated, snap
from .acting_ep13 import cast_assets as returning_cast, mark
from .effects_ep12 import show
from .sets_ep15 import (
    CHIP_TABLE, LX, PLANTER, PORCH_DOOR, PORCH_X, SANDWICH_TABLE, WRAPPER, quad_floor,
)
from .util import empty, mat, sphere

STUDENTS = tuple(f"Admirer{i}" for i in range(1,5))
LOUNGE_MARKS = {
    "KC":(-2.01,-.68,48), "Mir":(-.47,1.36,2),
    "Michael":(-2.24,1.45,23), "Wayne":(1.48,1.24,-21),
}
QUAD_MARKS = {
    "KC":(-3.91,1.58,-8), "Mir":(-1.36,1.56,-21), "Michael":(.57,1.62,-18),
}
CLIP_OFFSET = (0,-.229,.286)


def cast_assets():
    actors = returning_cast()
    maya = actors.pop("Maya")
    for obj in (*maya["Root"].children_recursive, maya["Root"]):
        bpy.data.objects.remove(obj, do_unlink=True)
    actors["MrM"] = rig.build("MrM")
    looks = (
        ("mir","lowcut","5C3827","403030","A25D78","6B7186","E1DBCF"),
        ("kc","locs","875749","251819","335D93","766B61","F4DFAC"),
        ("toby","tousled","D39B78","68442B","59875C","2D3B5A","D7A985"),
        ("mir","locs_up","623B35","281E21","D58764","384964","E0E9EA"),
    )
    for index,(who,look) in enumerate(zip(STUDENTS,looks)):
        face,hair,skin,hair_color,shirt,pants,shoes = look
        rig.SKIN[who] = rig.srgb(skin)
        rig.CAST[who] = dict(
            face=face,hair=hair,hair_col=rig.srgb(hair_color),shirt=rig.srgb(shirt),
            sleeves="long" if index%2 == 0 else "short",pants=rig.srgb(pants),
            pants_kind="denim",pants_len="long",shoes=rig.srgb(shoes),sole=rig.srgb("E9E1D4"),
            headband=rig.srgb("DCB68E"),
        )
        actor = rig.build(who,seed=1510+index)
        if index == 0:
            head = actor["Head"]
            sphere("High puff silhouette",head.users_collection[0],1,(0,.036,.429),
                   mat("Admirer high puff",rig.srgb(hair_color)),head,scale=(.148,.122,.117),segs=13)
        actors[who] = actor
    return actors


def swing(pair, frames):
    for index,hinge in enumerate(pair):
        direction = 1 if index == 0 else -1
        for frame,angle in frames:
            A.key(hinge,"rotation_euler",frame,A.rad((0,0,angle*direction)),"BEZIER")


def move(actor, first, last, path, *, pace=.57, yaw=None, carry=(), ground=lambda x,y:0., lift=.096):
    W.animate(actor,first,last,path,stride=pace,swing=29 if pace>.6 else 18,
              carry=carry,ground=ground,lift=lift,rounding=.55,end_yaw=yaw)


def pose_look(actor, frame, x, y, pitch=0):
    px,py,_ = A.cur(actor["Root"],"location",frame)
    root_yaw = math.degrees(A.cur(actor["Root"],"rotation_euler",frame)[2])
    relative = (A.face_toward(px,py,x,y)-root_yaw+180)%360-180
    snap(actor,frame,Head=(pitch,0,max(-70,min(70,relative))))


def blocking(scene, actors, set_doors, line, b):
    kc,mir,michael,wayne,mrm,dean = (actors[who] for who in ("KC","Mir","Michael","Wayne","MrM","Dean"))
    girls = [actors[who] for who in STUDENTS]
    chase_cast = [wayne,*girls]
    cold_lanes = ((0,.54),(-1.47,1.13),(-2.94,-.26),(-4.41,1.58),(-5.88,.31))
    for i,(actor,(offset,y)) in enumerate(zip(chase_cast,cold_lanes)):
        start = (-2.41+offset,y)
        mark(actor,1,*start,75,ArmL=(-22,-8,0),ArmR=(-46,8,0),Head=(-4,0,0))
        move(actor,2,b["cold_stop"],[start,(1.50+offset,y-.14),(5.15+offset,y)],pace=.82,yaw=73,lift=.147)
        snap(actor,b["cold_stop"]+1,Torso=(14,0,-2),ArmL=(-45,-9,10),ArmR=(24,12,-8),Head=(-4,0,-16 if i==0 else 0))

    for who,(x,y,yaw) in LOUNGE_MARKS.items():
        mark(actors[who],line(2),LX+x,y,yaw)
    snap(kc,b["wrapper"],Head=(23,0,3),ArmR=(-39,26,3),Torso=(3,-4,0))
    snap(kc,line(2,.60),Head=(3,0,15),ArmR=(-19,12,1))
    snap(wayne,b["bite"],ArmL=(-119,-27,8),Head=(17,0,-6),Torso=(8,2,-4))
    mouth=evaluated(scene,wayne["Head"],b["bite"]) @ Vector((0,-.174,.122))
    aim_hand(scene,wayne,b["bite"],"L",mouth+Vector((.116,-.105,-.039)))
    snap(wayne,b["bite"]+9,ArmL=(-68,-17,3),Head=(1,2,0))
    snap(wayne,b["phone"],ArmR=(-86,15,-5),Head=(1,0,-9),Torso=(5,-4,4))
    snap(wayne,line(3,.81),ArmR=(-75,25,-6),Head=(9,-3,3))
    snap(kc,line(4,.45),ArmR=(-75,25,-9),ArmL=(-96,-23,9),Torso=(7,3,0),Head=(5,0,14))
    snap(kc,line(4,.79),ArmR=(-16,11,3),ArmL=(-18,-11,3))
    snap(michael,b["glasses"],ArmR=(-126,37,7),Head=(7,2,22))
    snap(michael,b["glasses"]+10,ArmR=(-11,11,-5),Head=(1,0,27))
    pose_look(michael,line(5,.24),LX+1.48,1.24,4)
    pose_look(michael,b["panic"]-5,LX-.47,1.36,0)
    snap(mir,b["panic"],Head=(9,4,42),ArmL=(-4,-4,0),ArmR=(-6,3,0),Torso=(-11,3,3))
    snap(mir,b["wipe"],ArmR=(-135,42,11),Head=(9,-4,23))
    snap(mir,b["wipe"]+10,ArmR=(-13,12,4),Torso=(-4,3,-3))
    # Face Michael before the phonetic nickname and sustain the line of sight through its final consonant.
    A.turn(mir,b["nickname"]-15,b["nickname"]-5,2,-49)
    snap(mir,b["nickname"]-12,ArmL=(32,-9,0))
    snap(mir,b["nickname"]-4,Head=(2,0,-35),Torso=(1,0,-1),ArmR=(-15,11,0),ArmL=(31,-9,0))
    pose_look(michael,b["nickname"]+3,LX-.47,1.36,2)
    snap(michael,b["nickname"]+9,ArmR=(-34,19,1),Torso=(-8,1,-3))
    A.turn(mir,b["nickname"]+10,b["chip_reveal"]-3,-49,2)
    snap(mir,b["chip_reveal"]-8,ArmL=(-18,-8,19),Head=(17,0,-9))
    snap(mir,b["chip_reveal"]+5,ArmL=(-82,-16,-6),Head=(2,0,-12),Torso=(7,-2,1))
    for phase,gesture in ((.26,(-40,37,0)),(.50,(-73,19,-4)),(.73,(-49,22,9))):
        snap(mir,line(7,phase),ArmR=gesture,Head=(1,2,-8 if phase==.50 else 16))
    snap(mir,b["chip_set"]-4,Torso=(13,0,1),Head=(18,0,7),ArmR=(-16,28,4))
    aim_hand(scene,mir,b["chip_set"]-1,"L",Vector(CHIP_TABLE)+Vector((-.016,.047,.085)))
    snap(mir,b["chip_set"]+7,ArmL=(-15,-10,0),Torso=(2,0,0))
    snap(wayne,line(7,.73),ArmR=(-12,11,0))
    aim_hand(scene,wayne,line(7,.88),"L",SANDWICH_TABLE)
    snap(wayne,line(7,1)-9,ArmL=(-10,-15,0))
    snap(kc,line(8,.29),ArmR=(-72,13,2),Head=(9,1,-10),Torso=(13,0,0))
    snap(wayne,b["snatch"]-16,ArmL=(33,-20,0))
    move(wayne,b["snatch"]-13,b["snatch"]-2,[(1.48+LX,1.24),(1.14+LX,1.36)],
         pace=.34,yaw=8,carry=("R","L"),lift=.057)
    snap(wayne,b["snatch"]-2,Torso=(7,0,-1),Head=(19,2,-15))
    aim_hand(scene,wayne,b["snatch"],"R",Vector(CHIP_TABLE)+Vector((.021,.047,.155)))
    snap(wayne,b["snatch"]+6,ArmR=(-60,11,-9),Torso=(10,0,1),Head=(5,0,10))
    snap(kc,b["snatch"]+8,ArmR=(-27,16,3),Torso=(-6,0,8),Head=(0,-2,35))
    swing(set_doors["lounge"],((1,0),(b["lounge_open"],0),(b["lounge_open"]+11,102),
                              (b["lounge_clear"]+1,102),(line(9),93)))
    move(wayne,b["lounge_run"],b["lounge_clear"],
         [(LX+1.14,1.36),(LX+2.97,1.76),(LX+3.16,3.36),(LX+3.12,4.96),(LX+.77,5.16)],
         pace=.72,yaw=-91,carry=("R",),lift=.13)

    mark(wayne,line(9),-5.26,1.36,37,ArmR=(-47,5,-9),ArmL=(-54,-17,1))
    snap(wayne,b["clip"],ArmR=(-66,-13,18),Head=(20,1,-5))
    snap(wayne,b["clip"]+8,ArmR=(-12,9,6),Head=(3,0,14))
    move(wayne,b["clip"]+12,b["curb"]-4,[(-5.26,1.36),(-4.68,1.57),(-4.11,1.70)],
         pace=.47,yaw=23,carry=("L",),lift=.09)
    snap(wayne,b["curb"],Torso=(23,-10,-10),Head=(6,5,16),ArmR=(-87,28,-12),
         ArmL=(-108,-26,6),LegL=(-13,3,5))
    snap(wayne,b["spill"],Torso=(8,-6,-6),Head=(22,-4,9),ArmR=(-61,27,3),ArmL=(-140,-41,16))
    snap(wayne,b["pulse"]+3,Torso=(-15,8,3),Head=(6,-4,0),ArmR=(-84,25,1),
         ArmL=(-53,-28,-9),LegL=(0,0,0))
    snap(wayne,line(10,.25),Torso=(2,0,0),Head=(1,-3,-37),ArmR=(-23,7,-8))
    snap(wayne,b["charge"]-5,Torso=(-10,0,5),Head=(9,0,-39),ArmR=(-58,28,0))
    charge_lanes = ((-4.11,1.70),(-5.60,1.13),(-7.09,-.21),(-8.58,.99),(-10.07,.35))
    for i,actor in enumerate(girls,1):
        x,y = charge_lanes[i]
        mark(actor,b["pulse"],x,y,76,Head=(1,0,0))
        snap(actor,b["hearts"]+2*i,Torso=(-6,0,0),Head=(4,0,-2),ArmR=(-16,9,4))
        snap(actor,b["charge"]+i,Torso=(12,1,0),ArmL=(-40,-15,0))
    for i,(actor,(x,y)) in enumerate(zip(chase_cast,charge_lanes)):
        curb_avoid = .55 if i==0 else .0
        move(actor,b["charge"],b["chase_end"],
             [(x,y),(x+6.6,y-.22-curb_avoid),(x+12.3,y-.25-curb_avoid),(x+21.15,y-.20-curb_avoid)],
             pace=.85,yaw=89,lift=.14)

    for who,(x,y,yaw) in QUAD_MARKS.items():
        mark(actors[who],line(12),x,y,yaw)
    mark(mrm,1,PORCH_X,5.87,0,z=quad_floor(PORCH_X,5.87)+.01,ArmL=(-52,-16,8))
    swing(set_doors["porch"],((1,0),(b["porch_open"]-14,0),(b["porch_open"]+3,125),
                             (b["mr_clear"]+1,125),(line(14)+10,0)))
    move(mrm,b["mr_step"],line(12,.30),[(PORCH_X,5.87),(PORCH_X,4.66),(PORCH_X,3.72)],
         pace=.41,yaw=-7,carry=("L",),ground=quad_floor)
    snap(mrm,b["mr_sip"],ArmL=(-123,-27,6),Head=(13,1,-7),Torso=(-3,0,1))
    snap(mrm,b["mr_sip"]+12,ArmL=(-57,-17,9),Head=(0,-1,7))
    snap(mrm,line(12,.78),ArmR=(-39,21,-8),Head=(-5,1,-13))
    snap(mrm,b["salute"],ArmR=(-138,30,-3),Head=(-7,0,5))
    snap(mrm,b["mr_walk"]-2,ArmL=(9,23,0))
    move(mrm,b["mr_walk"],b["mr_clear"],
         [(PORCH_X,3.72),(PORCH_X,4.96),(PORCH_X,5.84),(PORCH_X-.20,6.08),(PORCH_X-2.20,6.12)],
         pace=.43,yaw=-89,carry=("L",),ground=quad_floor)
    snap(mir,b["stomp"]-4,LegR=(-14,0,0),ArmR=(-52,25,4),ArmL=(-59,-22,-3),Head=(13,0,4))
    snap(mir,b["stomp"],LegR=(0,0,0),Torso=(16,0,0),Head=(11,0,0))
    snap(mir,b["stomp"]+10,Torso=(2,0,-7),Head=(2,-3,18))
    snap(mir,line(14,.67),ArmR=(-73,31,-5),ArmL=(-33,-18,1),Head=(8,0,-5))
    pose_look(michael,line(15,.29),-1.36,1.56,3)
    pose_look(mir,b["stare"],.57,1.62,0)
    snap(michael,line(15,.57),ArmR=(-37,27,1),Torso=(0,-2,-2))
    snap(kc,b["runup"]-5,ArmL=(-73,-12,0),Torso=(9,-1,2))
    move(kc,b["runup"],b["smash"]-10,
         [(-3.91,1.58),(-2.19,-.10),(.31,-.52),(2.85,.04)],
         pace=.76,yaw=46,carry=("L",),lift=.135)
    mark(wayne,line(16),7.86,.56,-77,ArmR=(-45,16,5),Head=(0,0,-10))
    move(wayne,line(16)+1,b["smash"]-8,[(7.86,.56),(6.53,.68),(4.42,.96),(3.78,.99)],
         pace=.73,yaw=6,lift=.13)
    snap(wayne,b["smash"]-6,ArmR=(44,-22,12),ArmL=(-18,-20,2))
    snap(wayne,b["smash"]+1,Torso=(-12,4,2),ArmR=(36,-16,7),ArmL=(-49,-26,7),Head=(-9,0,9))
    snap(wayne,b["smash"]+11,Torso=(-3,0,2),ArmR=(22,-27,4),ArmL=(-21,19,4))
    snap(kc,b["smash"]-8,ArmL=(-104,-37,-14),Torso=(13,-1,6),Head=(7,0,2))
    snap(kc,b["smash"]+1,Torso=(7,0,8),Head=(10,0,12),ArmR=(-31,19,-8))
    snap(kc,b["smash"]+5,ArmL=(-57,-30,-6))
    snap(kc,b["smash"]+14,ArmL=(-44,-20,0),Torso=(1,-2,1),Head=(7,0,0))
    for i,actor in enumerate(girls):
        x,y = (5.02+1.51*i,.58+.15*(i%2))
        mark(actor,b["realize"],x,y,-83,Head=(-6,0,-10),ArmR=(-36,14,0))
        snap(actor,b["realize"]+7,Torso=(-5,-3,0),Head=(9,0,24),ArmR=(-18,15,0),ArmL=(-13,-14,0))
        depart = b["walk_away"]+i*2
        move(actor,depart,line(17)-1,[(x,y),(x+.17,-.07),(x+.37,-1.32)],pace=.48,yaw=155)

    move(wayne,b["dean_entry"]+12,line(17,.84),
         [(3.78,.99),(4.65,.82),(6.62,.56),(7.83,.75),(7.89,1.76),(7.89,3.47),(PLANTER[0]+.26,3.47)],
         pace=.61,yaw=0,carry=("R","L"),lift=.10)
    mark(wayne,line(18),PLANTER[0]+.26,3.48,-3,z=-.29,Head=(-5,0,-5))
    for frame,z in ((line(18),-.44),(line(18)+6,-.26),(line(18)+12,-.18),(b["black"]-1,-.21)):
        A.key(wayne["Root"],"location",frame,(PLANTER[0]+.26,3.48,z))
    snap(wayne,line(18)+15,Head=(9,-4,9),ArmR=(-32,12,1))
    mark(dean,line(17),7.13,-.71,-77,ArmR=(-45,18,-4))
    move(dean,line(17)+1,line(17,.39),[(7.13,-.71),(5.90,-.82),(4.38,-.71)],pace=.64,yaw=-28)
    snap(dean,b["point"],ArmR=(-94,19,-9),Torso=(15,0,9),Head=(14,3,-16))
    snap(dean,b["point"]+16,ArmR=(-123,31,5),Head=(2,2,13))

    # Shared visibility keys also drive the cast-limit and clearance audit.
    windows = {
        **{who:((line(2),line(9)),(line(12),b["realize"]),(line(17),line(18))) for who in ("KC","Mir","Michael")},
        "Wayne":((1,line(2)),(line(2),b["lounge_clear"]+1),(line(9),line(12)),(line(16),b["realize"]),(line(17),b["black"])),
        "MrM":((b["mr_step"],b["mr_clear"]+1),),
        "Dean":((line(17),line(18)),),
    }
    for i,who in enumerate(STUDENTS):
        windows[who]=((1,line(2)),(b["hearts"]+i*2,line(12)),(b["realize"],line(17)))
    for who,visible in windows.items():
        show(actors[who]["Root"],*visible)
    return windows


def release(prop,scene,frame, *, prior=None):
    world = evaluated(scene,prop.root,frame-1 if prior is None else prior)
    prop.at(frame,world.translation,world.to_euler())
    return world


def bind_world(prop,scene,target,frame,until,world,name):
    local = evaluated(scene,target,frame).inverted() @ world
    angles = tuple(math.degrees(angle) for angle in local.to_euler())
    grip = prop.attach(target,frame,until,offset=local.translation,rotation=angles,name=name)
    grip.scale = local.to_scale()
    return grip


def props(scene,actors,p,line,b):
    kc,mir,michael,wayne,mrm = (actors[who] for who in ("KC","Mir","Michael","Wayne","MrM"))
    p["wrapper"].location = WRAPPER
    show(p["wrapper"],(line(2),line(9)))
    soda,snack,phone,chip = (p[key] for key in ("soda","sandwich","phone","chip"))
    rest = line(7,.88)
    snack.hand(wayne,"L",line(2),rest,offset=(.005,-.042,-.113),rotation=(18,8,11))
    release(snack,scene,rest)
    snack.at(rest+4,SANDWICH_TABLE,(0,0,.14))
    A.set_interp(snack.root,"location",rest,"BEZIER")
    A.set_interp(snack.root,"rotation_euler",rest,"BEZIER")
    show(snack.root,(line(2),line(9)))
    phone.hand(wayne,"R",line(2),line(7,.78),offset=(.018,-.042,-.135),rotation=(68,-3,-15))
    show(phone.root,(line(2),line(7,.78)))

    # The board first becomes visible as the left hand emerges from Mir's jacket.
    badge = empty("Rizz chip lanyard clip",wayne["Root"].users_collection[0],CLIP_OFFSET,wayne["Torso"],.045)
    badge.rotation_euler.z=.04
    chip.attach(badge,1,line(2),name="Cold open lanyard")
    chip.hand(mir,"L",b["chip_reveal"],b["chip_set"],offset=(.012,-.056,-.018),
              rotation=(66,7,4))
    show(chip.root,(1,line(2)),(b["chip_reveal"],line(12)),(line(16),b["smash"]+1))
    chip_release=release(chip,scene,b["chip_set"])
    rest_rotation = Euler(A.rad((90,0,7)))
    chip.at(b["chip_set"]+4,CHIP_TABLE,rest_rotation)
    A.set_interp(chip.root,"location",b["chip_set"],"BEZIER")
    A.set_interp(chip.root,"rotation_euler",b["chip_set"],"BEZIER")
    rest_pose = Matrix.LocRotScale(Vector(CHIP_TABLE),rest_rotation,None)
    bind_world(chip,scene,wayne.hand("R"),b["snatch"],b["clip"],rest_pose,"Wayne takes chip from table")
    clip_world = release(chip,scene,b["clip"])
    attached = bind_world(chip,scene,badge,b["clip"],None,clip_world,"Wayne's blue lanyard")
    A.key(attached,"location",b["clip"],attached.location,"BEZIER")
    A.key(attached,"rotation_euler",b["clip"],attached.rotation_euler,"BEZIER")
    A.key(attached,"location",b["clip"]+6,(0,0,0))
    A.key(attached,"rotation_euler",b["clip"]+6,(0,0,0))

    # A single can is carried and falls into the grass after the spill.
    can_drop=b["pulse"]+4
    can_grip=soda.hand(wayne,"L",line(9),can_drop,offset=(.004,-.073,.012),rotation=(42,10,0))
    A.key(can_grip,"rotation_euler",b["curb"],A.rad((42,10,0)))
    A.key(can_grip,"rotation_euler",b["spill"],A.rad((215,35,12)))
    can_world=release(soda,scene,can_drop)
    soda.at(can_drop+9,(-4.53,1.54,.095),A.rad((72,21,27)),"BEZIER")
    soda.at(can_drop+16,(-4.81,1.28,.071),A.rad((86,9,62)))
    A.set_interp(soda.root,"location",can_drop,"BEZIER")
    show(soda.root,(line(9),b["black"]))

    p["mug"].hand(mrm,"L",b["mr_step"],b["mr_clear"]+2,offset=(-.082,-.066,-.058),rotation=(63,9,5))
    show(p["mug"].root,(b["mr_step"],b["mr_clear"]+1))
    p["code"].hand(michael,"L",line(2),None,offset=(-.016,-.031,-.058),rotation=(80,-12,9))
    show(p["code"].root,(line(2),line(9)),(line(12),line(18)))
    law = p["law"]
    law_grip = law.hand(kc,"L",line(14),None,offset=(.044,-.061,-.041),rotation=(38,-5,9))
    show(law.root,(line(14),line(18)))
    smash=b["smash"]
    chip_matrix=evaluated(scene,chip.root,smash)
    face_normal=chip_matrix.to_quaternion() @ Vector((0,-1,0))
    center=chip_matrix.translation + face_normal*.174
    palm=center + Vector((-.211,-.040,.024))
    aim_hand(scene,kc,smash,"L",palm)
    A.set_interp(kc["ArmL"],"rotation_euler",smash-5,"BEZIER")
    pose=Matrix.LocRotScale(center,Euler((math.pi/2,0,chip_matrix.to_euler().z)),None)
    local=evaluated(scene,kc.hand("L"),smash).inverted() @ pose
    A.key(law_grip,"location",smash-6,(.044,-.061,-.041),"BACK")
    A.key(law_grip,"rotation_euler",smash-6,A.rad((38,-5,9)),"BACK")
    A.key(law_grip,"location",smash,local.translation,"CONSTANT")
    A.key(law_grip,"rotation_euler",smash,local.to_euler(),"CONSTANT")
    A.key(law_grip,"location",smash+9,(.044,-.061,-.041))
    A.key(law_grip,"rotation_euler",smash+9,A.rad((44,-5,9)))
    return dict(badge=badge,chip_release=chip_release.translation,impact=center,can_drop=can_world.translation)


def faces(actors,plan,audio):
    b,rows,end = (plan[key] for key in ("beats","lines","end"))
    tone = A.Faces(actors,end)

    def expr(who,start,stop,eyes,mouth=0):
        tone.expr(who,start,stop-1,eyes=eyes,mouth=mouth)

    start = lambda n: rows[n-1]["f0"]
    expr("Wayne",1,start(2),5,5)
    expr("Wayne",start(2),start(4),2,4)
    expr("Wayne",start(9),b["curb"],3,3)
    expr("Wayne",b["curb"],start(10),5,5)
    expr("Wayne",start(10),b["charge"]-8,3,3)
    expr("Wayne",b["charge"]-8,start(12),5,5)
    expr("Wayne",start(16),b["black"],5,3)
    expr("KC",start(2),start(5),4,3)
    expr("KC",start(7),start(9),7,0)
    expr("KC",b["runup"],b["realize"],4,3)
    expr("Mir",b["panic"],b["chip_reveal"],5,3)
    expr("Mir",b["chip_reveal"],b["chip_set"],3,4)
    expr("Mir",start(14),start(15),4,3)
    expr("Mir",start(15),start(16),7,0)
    expr("Michael",start(4),b["nickname"],3,4)
    expr("Michael",b["nickname"],b["nickname"]+29,4,3)
    expr("Michael",start(15),start(16),3,4)
    expr("MrM",start(12),start(14),2,4)
    expr("Dean",start(17),start(18),4,3)
    for i,who in enumerate(STUDENTS):
        expr(who,1,start(2),2,3)
        expr(who,b["hearts"]+i*2,start(12),2,4)
        expr(who,b["realize"],start(17),5,3)
    aliases = {"Mr. M":"MrM","Dean Vance":"Dean"}
    for row in rows:
        if not row["vo"]:
            tone.lipsync(aliases.get(row["speaker"],row["speaker"]),str(audio/row["file"]),row["start"])
    tone.finalize(seed=1501)

    mir=P.sweat(actors["Mir"])
    A.key(mir,"location",b["panic"],(.156,-.137,.270),"LINEAR")
    A.key(mir,"location",b["panic"]+29,(.164,-.147,.204),"LINEAR")
    show(mir,(b["panic"],b["wipe"]+4))
    show(P.sweat(actors["Wayne"]),(start(18)+9,b["black"]))
    for i,who in enumerate(STUDENTS):
        show(P.eyes(actors[who]),(1,start(2)),(b["hearts"]+i*2,start(12)))
