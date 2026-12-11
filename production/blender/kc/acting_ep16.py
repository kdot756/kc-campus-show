"""Perform Kendal's locked EP16 dialogue on the original R6 rigs."""
import math

import bpy
from mathutils import Vector

from . import anim as A, rig, walk_ep11 as W
from .acting_ep12 import aim_hand, evaluated, snap
from .acting_ep13 import cast_assets as returning_cast, mark
from .acting_ep15 import pose_look
from .effects_ep12 import show
from .props_ep15 import sweat
from .sets_ep06 import label
from .sets_ep16 import BATTER, BENCH, CATCHER, DOOR_Y, FRONT, PITCHER, PLATE, WORK
from .util import box, mat, sphere

DORM = {"KC": (31.21,-.12,113), "Mir": (33.10,2.15,2),
        "Michael": (34.55,.45,-138), "Wayne": (37.41,2.32,-54)}
COACH_BENCH = (-6.72,3.47)
BENCH_PLAYER = (-8.08,3.64)
RAIL = {"KC": (-8.74,2.84,-17), "Mir": (-6.25,2.83,-16),
        "Michael": (-6.82,.98,94), "Terry": (-5.89,.45,-99)}
COACH_FIELD = (-3.16,.88)
CONFESSION = (-4.17,.80)
SPRINT_MARK = (-4.84,.63)
DAP = (-6.30,.72,1.13)
HANDOFF = (-3.66,1.34,1.14)
DESK_GRIP = (33.65,1.55,.987)
DORM_PASS = (34.40,2.10,1.09)
WALK = ((37.41,2.32),(37.40,DOOR_Y+.16),(37.36,4.25),(37.36,4.83))


def cast_assets():
    actors = returning_cast()
    for name in ("Maya","Dean"):
        unused = actors.pop(name)["Root"]
        for obj in (*unused.children_recursive, unused):
            bpy.data.objects.remove(obj, do_unlink=True)
    actors["Terry"] = rig.build("Terry")
    rig.SKIN["Coach"] = rig.srgb("AB7351")
    rig.CAST["Coach"] = {
        **rig.CAST["MrM"], "heavy":True, "shirt":rig.srgb("E6D5BB"),
        "jacket":rig.srgb("1A3555"), "jacket_trim":rig.srgb("263A53"),
        "pants":rig.srgb("797567"), "shoes":rig.srgb("26313B"),
        "temples":rig.srgb("C0AC96"),
    }
    coach = actors["Coach"] = rig.build("Coach")
    head = coach["Head"]
    col = head.users_collection[0]
    navy = mat("Coach's navy field cap",rig.srgb("233E60"),rough=.78)
    trim = mat("Oakridge amber cap embroidery",rig.srgb("F2C887"),rough=.57)
    sphere("Coach's paneled cap crown",col,1.,(0,.002,.345),navy,head,scale=(.198,.190,.103),segs=18)
    box("Coach's bent navy cap brim",col,(.32,.210,.048),(0,-.179,.335),navy,head,bevel=.022)
    label(col,"Oakridge mark on ball cap","O",(0,-.179,.394),.080,trim,head,rotation=FRONT)
    uniforms = (
        ("Pitcher","toby","lowcut","BA8862","524539","EFE0C8","AA541F"),
        ("Catcher","mir","lowcut","69503D","262326","809BAB","182D44"),
    )
    for index,(name,face,hair,skin,cut,shirt,cap) in enumerate(uniforms):
        rig.SKIN[name] = rig.srgb(skin)
        rig.CAST[name] = dict(face=face,hair=hair,hair_col=rig.srgb(cut),shirt=rig.srgb(shirt),
                              sleeves="long",pants=rig.srgb("B6B8AC"),pants_kind="canvas",
                              pants_len="long",shoes=rig.srgb("2C3940"),sole=rig.srgb("181E24"))
        actor = actors[name] = rig.build(name,seed=1681+index)
        head = actor["Head"]
        color = mat(name+" cap",rig.srgb(cap),rough=.70)
        sphere(name+" cap dome",head.users_collection[0],1.,(0,.005,.344),color,head,
               scale=(.193,.185,.097),segs=16)
        box(name+" cap visor",head.users_collection[0],(.30,.181,.036),(0,-.178,.331),
            color,head,bevel=.015)
    for obj in list(actors["Michael"]["Head"].children):
        if obj.name.startswith("Michael_GlLens"):
            bpy.data.objects.remove(obj,do_unlink=True)
    return actors


def game_action(scene,cast,drives,rewind):
    player,pitcher,catcher = (cast[name] for name in ("Michael","Pitcher","Catcher"))
    for start,pitch,outside,turn,hit,homer in drives:
        mark(player,start,*BATTER,100,Head=(3,0,57),ArmR=(-88,23,-9),ArmL=(-55,-22,0))
        mark(pitcher,start,*PITCHER,2,Torso=(-4,-5,5),ArmR=(-135,21,-8),ArmL=(-32,-29,0))
        mark(catcher,start,*CATCHER,176,z=-.03,Torso=(18,0,1),Head=(-8,0,-4),
             ArmL=(-53,-21,-2),ArmR=(-29,26,-1),LegL=(-14,-9,0),LegR=(-13,10,0))
        gather = pitch-3
        snap(pitcher,gather,ArmR=(-163,21,-36),Torso=(-11,-6,15),Head=(-3,4,-8))
        snap(pitcher,pitch,ArmR=(-101,18,5),Torso=(12,4,-14),Head=(7,-2,0))
        snap(pitcher,pitch+5,ArmR=(-46,33,9),Torso=(16,1,-31),Head=(7,-2,3))
        snap(pitcher,outside+2,ArmR=(-16,22,4),Torso=(1,2,0))
        snap(player,turn,ArmR=(-90,38,-12),ArmL=(-68,-30,0),Torso=(-9,3,-21),Head=(3,-5,50))
        snap(player,hit,Torso=(10,0,-3),Head=(-6,5,11),ArmL=(-80,-27,4))
        aim_hand(scene,player,hit,"R",(-.40,.045,.87))
        snap(player,hit+5,ArmR=(-115,28,-18),ArmL=(-60,-28,-11),Torso=(7,-5,38),Head=(-11,3,30))
        snap(player,min(hit+14,homer),ArmR=(-122,32,0),ArmL=(-12,-16,-9),Torso=(-6,3,38),Head=(-14,-3,30))
        snap(catcher,min(hit+6,homer),ArmR=(-37,34,6),Head=(-28,0,5),Torso=(-11,0,-7))
    # Rewind the same performance on the fast visual transition.
    for actor in (player,pitcher,catcher):
        for part in ("Torso","Head","ArmR","ArmL"):
            pivot=actor[part]
            reverse = [(f,A.cur(pivot,"rotation_euler",round(141*(1-(f-rewind)/14))))
                       for f in range(rewind,rewind+15)]
            for f,rotation in reverse:
                A.key(pivot,"rotation_euler",f,rotation,"LINEAR")


def blocking(scene,cast,door,rows,b,end,drives):
    k,m,mi,w,t,c = (cast[who] for who in ("KC","Mir","Michael","Wayne","Terry","Coach"))

    def line(number,phase=0):
        row=rows[number-1]
        return row["f0"]+round((row["f1"]-row["f0"])*phase)

    game_action(scene,cast,drives,b["rewind"])
    mark(c,line(2),*COACH_BENCH,-72,z=.021,ArmL=(-72,-16,17),Head=(7,0,-4))
    mark(mi,line(2),*BENCH_PLAYER,71,z=.021,Head=(-2,1,9),ArmR=(-13,17,5))
    snap(c,b["clipboard"]-7,ArmR=(-19,27,8),Head=(8,1,-14),Torso=(6,0,0))
    aim_hand(scene,c,line(2),"L",(-6.98,3.49,.76))
    snap(c,b["clipboard"],Head=(5,-3,3),Torso=(9,2,-2))
    snap(c,b["clipboard"]+8,ArmR=(-25,31,1),Head=(3,-6,-13))
    snap(c,line(2,.53),ArmR=(-77,38,2),Head=(-6,-2,-15),Torso=(2,-2,4))
    snap(c,b["coach_walk"]-3,ArmR=(-18,19,9),Head=(5,0,-1),Torso=(6,0,-1))
    W.animate(c,b["coach_walk"],b["coach_exit"]-1,(COACH_BENCH,(-5.42,3.44),(-3.18,3.35)),
              stride=.62,first_yaw=-72,end_yaw=91,carry=("L",),ground=lambda x,y: .011 if x<-4.38 else 0.)
    snap(mi,line(2,.39),Head=(13,-5,0),Torso=(-4,4,-7))
    A.glide(mi,b["sit"]-20,b["sit"],(BENCH_PLAYER[0],3.945),yaw1=0,z1=-.090)
    snap(mi,b["sit"],seconds=.36,LegR=(-81,0,8),LegL=(-82,1,-7),Torso=(14,0,-6),Head=(24,8,1),
         ArmR=(-17,25,8),ArmL=(-23,-15,6))
    snap(mi,b["coach_exit"]-10,Torso=(17,-4,3),Head=(27,-2,-8))

    for who,(x,y,yaw) in DORM.items():
        mark(cast[who],line(3),x,y,yaw,z=-.095 if who=="KC" else .026)
    snap(k,line(3)+1,LegR=(-86,2,4),LegL=(-87,-4,-4),Head=(4,-4,6),Torso=(9,0,-4))
    pose_look(m,line(3)+6,*DORM["Wayne"][:2])
    snap(m,b["empty_plate"],ArmR=(-58,13,-3),Head=(18,5,4),Torso=(7,0,2))
    snap(m,b["empty_plate"]+16,ArmR=(-16,24,4),Head=(12,-5,2),Torso=(8,1,-5))
    pose_look(m,b["pizza_reveal"]-5,*DORM["Wayne"][:2])
    snap(w,b["pizza_reveal"],ArmR=(-51,12,-5),Head=(5,-1,-9))
    snap(w,b["bite"]-3,ArmR=(-123,32,1),Head=(13,-3,8),Torso=(5,0,0))
    mouth=evaluated(scene,w["Head"],b["bite"]) @ Vector((0,-.198,.14))
    aim_hand(scene,w,b["bite"],"R",mouth+Vector((.072,-.096,-.055)))
    snap(w,b["bite"]+8,ArmR=(-61,20,2),Head=(4,-2,0))
    pose_look(w,b["nick4"]-2,*DORM["Michael"][:2])
    pose_look(mi,b["nick4"]+3,*DORM["Wayne"][:2],5)
    A.door(door,b["pizza_reveal"]-3,angle=98,dur=12)
    snap(w,b["wayne_walk"]-1,ArmL=(-7,-3,0),ArmR=(-49,9,0))
    W.animate(w,b["wayne_walk"],b["wayne_exit"]-1,WALK,stride=.69,lift=.115,
              carry=("R","L"),first_yaw=-54,end_yaw=178)

    pose_look(mi,line(5)+12,*DORM["Mir"][:2])
    snap(mi,b["glasses"],ArmR=(-127,33,0),Head=(8,7,9),Torso=(-5,0,4))
    glass=[ob for ob in mi["Head"].children if ob.name.startswith("Michael_Gl")]
    for obj in glass:
        rest=obj.location.copy()
        for f,push,interp in ((b["glasses"]-4,0,"BEZIER"),(b["glasses"],.051,"CONSTANT"),
                             (b["glasses"]+18,.051,"BEZIER"),(b["glasses"]+29,0,"CONSTANT")):
            A.key(obj,"location",f,rest+Vector((0,-.008 if push else 0,-push)),interp)
    snap(mi,b["glasses"]+7,ArmR=(-36,28,5),Head=(7,1,-3))
    snap(mi,line(5,.82),ArmR=(-46,33,-4),ArmL=(-36,-28,8),Torso=(10,1,-3))
    pose_look(m,b["nick6"]-3,*DORM["Michael"][:2],-2)
    pose_look(mi,b["nick6"]+3,*DORM["Mir"][:2],3)
    snap(m,b["rig_begin"],Head=(21,-5,19),Torso=(11,2,-5),ArmL=(-23,-18,0))
    for i,f in enumerate((b["cap_off"],line(7,.16),line(7,.32),line(7,.54),b["ring_on"])):
        snap(m,f,ArmR=(-70+i%2*8,13+i*2,-6),Head=(17+i%2*4,3,11),Torso=(9,0,1))
        snap(m,f+9,ArmR=(-14,17,1),Head=(7,3,-7),Torso=(7,-3,0))
    pickup=b["mir_pickup"]
    aim_hand(scene,m,pickup,"L",DESK_GRIP)
    snap(m,pickup+5,ArmL=(-31,-10,2),ArmR=(8,4,0),Torso=(6,0,0))
    A.glide(m,pickup+1,pickup+6,(33.10,2.23))
    W.animate(m,pickup+6,b["mir_handoff"]-10,((33.10,2.23),(33.44,2.24),(33.79,2.30)),
              stride=.45,carry=("L","R"),first_yaw=2,end_yaw=47)
    snap(mi,pickup-1,ArmL=(18,-3,1))
    W.animate(mi,pickup+3,b["mir_handoff"]-11,(DORM["Michael"][:2],(34.69,.97),(34.61,1.50)),
              stride=.45,carry=("L",),first_yaw=-138,end_yaw=-119)
    snap(m,b["mir_handoff"]-6,Head=(2,-4,6))
    aim_hand(scene,m,b["mir_handoff"]-1,"L",DORM_PASS)
    aim_hand(scene,mi,b["mir_handoff"],"R",DORM_PASS)
    snap(m,b["mir_handoff"]+6,ArmL=(-17,-15,0),Torso=(1,1,0))
    snap(mi,b["mir_handoff"]+12,ArmR=(-49,17,5),Head=(19,3,9))
    pose_look(k,line(8)+8,*DORM["Michael"][:2],-5)
    snap(k,line(8,.36),Head=(2,-7,15),Torso=(1,-2,9),ArmR=(-57,27,3))
    snap(mi,line(8,.59),Head=(13,2,-15),Torso=(-3,-2,5),ArmR=(-40,14,1))
    for i,f in enumerate(range(b["laugh"]-3,b["laugh"]+14,5)):
        snap(k,f,seconds=.13,Head=(-9+i%2*13,5,-1),Torso=(-4+i%2*8,3,3))

    for who,(x,y,yaw) in RAIL.items():
        mark(cast[who],line(10),x,y,yaw,z=.021 if who in ("KC","Mir") else .010)
    snap(mi,line(10)+3,ArmL=(-22,-16,0),Head=(3,0,5))
    snap(t,line(10)+3,ArmL=(-42,-23,3),Head=(1,-5,-8))
    aim_hand(scene,t,b["dap"],"R",DAP)
    aim_hand(scene,mi,b["dap"],"R",DAP)
    snap(t,b["dap"]+8,ArmR=(-19,21,5),Head=(2,4,-5))
    snap(mi,b["dap"]+8,ArmR=(-13,23,1),Head=(-3,-1,12))
    snap(t,line(10,.73),ArmR=(-21,16,3),Head=(5,-8,12))
    terry_step=(-5.58,.46)
    snap(t,b["dap"]+12,ArmL=(-29,-22,4))
    W.animate(t,b["dap"]+17,b["dap"]+35,(RAIL["Terry"][:2],terry_step),
              stride=.29,carry=("L","R"),first_yaw=-99,end_yaw=-99,backward=True,lift=.057)
    W.animate(t,b["terry_walk"],b["terry_exit"]-1,
              (terry_step,(-5.48,-.25),(-4.30,-.33),(-2.71,-.44),(-.80,-1.05)),
              stride=.72,swing=27,lift=.126,carry=("L",),first_yaw=-99,end_yaw=120)
    snap(mi,b["doubt"],Torso=(11,0,3),Head=(26,-6,28),ArmL=(-51,-17,4))
    actor_face = RAIL["Mir"][:2]
    A.turn(mi,b["nick12"]-18,b["nick12"]-5,94,153)
    pose_look(mi,b["nick12"]-2,*actor_face,-2)
    pose_look(m,b["nick12"]-5,*RAIL["Michael"][:2],5)
    snap(m,b["lean"],Torso=(19,-2,0),ArmR=(-92,14,0),Head=(9,2,-1))
    aim_hand(scene,m,b["lean"],"L",(-5.99,2.31,1.36))
    snap(m,line(13,.68),Torso=(6,5,-5),Head=(4,6,-19),ArmR=(-37,29,0),ArmL=(-24,-15,1))
    snap(mi,b["stalemate"],Head=(8,5,12),ArmL=(-43,-28,4),Torso=(9,-4,-3))
    snap(mi,b["quiet"]+11,seconds=.29,Torso=(16,1,0),Head=(14,1,8),ArmL=(-30,-21,0))

    mark(c,line(14),*COACH_FIELD,-91,ArmL=(-63,-19,-6),Head=(7,0,4))
    W.animate(mi,b["confession_walk"],b["coach_handoff"]-12,
              (RAIL["Michael"][:2],(-5.64,.73),CONFESSION),
              stride=.58,carry=("L",),first_yaw=153,end_yaw=90)
    aim_hand(scene,mi,b["coach_handoff"]-1,"L",HANDOFF)
    aim_hand(scene,c,b["coach_handoff"],"R",HANDOFF)
    snap(mi,b["coach_handoff"]+8,ArmL=(-23,-14,0),Head=(9,-6,0))
    snap(c,b["inspect"],ArmR=(-68,24,5),Head=(25,-7,20),Torso=(8,3,0))
    snap(c,b["nod"]-6,Head=(-8,4,-8),Torso=(1,-3,-5))
    snap(c,b["nod"],Head=(16,6,0))
    snap(c,b["nod"]+8,Head=(4,0,0))
    pose_look(mi,line(15,.54),*COACH_FIELD)
    snap(mi,line(15,.84),ArmR=(-32,21,-5),Torso=(4,0,0),Head=(8,2,-2))

    W.animate(mi,b["nod"]+8,b["nod"]+44,(CONFESSION,SPRINT_MARK),stride=.38,
              first_yaw=90,end_yaw=96,backward=True,lift=.064)
    snap(c,line(16,.34),ArmL=(-46,-30,8),Head=(6,-7,8),Torso=(4,3,-9))
    snap(c,b["whistle"]-33,ArmR=(-27,26,-2))
    A.turn(c,b["whistle"]-30,b["whistle"]-11,-91,-29)
    whistle_point=evaluated(scene,c["Head"],b["whistle"]) @ Vector((0,-.224,.133))
    aim_hand(scene,c,b["whistle"],"L",whistle_point+Vector((-.061,-.049,-.036)))
    snap(c,b["whistle"]+13,ArmL=(-17,-20,4),ArmR=(-17,17,-2),Head=(5,-4,19))
    W.animate(mi,b["sprint"],b["sprint_clear"]-1,
              (SPRINT_MARK,(-4.29,-.84),(-.10,-1.72),(3.24,-.81),(7.10,1.47)),
              stride=.84,swing=36,lift=.183,first_yaw=96,end_yaw=119,rounding=.91)
    # A high knee catches the horizontal bat before the two halves fall.
    snap(c,b["snap"]-12,Torso=(17,0,0),Head=(14,-4,2),LegR=(-45,8,0),ArmR=(-64,21,3))
    snap(c,b["snap"]-1,Torso=(24,0,4),Head=(22,4,-5),LegR=(-72,12,1),ArmR=(-77,30,5))
    snap(c,b["snap"]+6,Torso=(-6,0,-4),Head=(4,-5,19),LegR=(-19,3,-1),ArmR=(-18,29,-3))
    snap(c,b["snap"]+19,Torso=(5,0,6),Head=(15,4,8),LegR=(0,0,0),ArmR=(-10,11,0))
    snap(m,b["snap"]+6,Head=(-12,4,21),Torso=(-5,-4,4),ArmR=(-87,19,0),ArmL=(-78,-20,1))
    snap(m,line(17,.58),ArmR=(-96,18,1),ArmL=(-64,-31,8),Head=(3,-6,17))
    snap(m,line(17,.91),ArmR=(-43,34,9),ArmL=(-34,-35,-2),Head=(11,4,-1),Torso=(14,5,6))
    for f in range(b["last_laugh"]-4,b["black"],5):
        snap(k,f,seconds=.13,Torso=(-5+(f%2)*12,2,-7),Head=(-8+(f%2)*14,-3,11))

    wide_games = ((1,line(2)),(line(9),line(10)))
    visibility = {
        "Michael":((1,b["sprint_clear"]),),
        "Coach":((line(2),b["coach_exit"]),(line(14),b["black"])),
        "Wayne":((line(3),b["wayne_exit"]),),
        "Mir":((line(3),line(9)),(line(10),b["black"])),
        "KC":((line(3),line(9)),(line(10),b["black"])),
        "Terry":((line(10),b["terry_exit"]),),
        "Pitcher":wide_games, "Catcher":wide_games,
    }
    for name,windows in visibility.items():
        show(cast[name]["Root"],*windows)
    return visibility


def faces(cast,plan,audio):
    b,rows,end = (plan[key] for key in ("beats","lines","end"))
    tone=A.Faces(cast,end)

    def expr(who,first,until,eyes,mouth):
        tone.expr(who,first,until-1,eyes=eyes,mouth=mouth)

    start=lambda n:rows[n-1]["f0"]
    expr("Michael",1,start(2),4,3)
    expr("Michael",start(2),start(3),3,3)
    expr("Michael",start(5),b["mir_handoff"],3,3)
    expr("Michael",b["mir_handoff"],start(9),5,3)
    expr("Michael",b["doubt"],b["nick12"],5,3)
    expr("Michael",b["nick12"],b["quiet"],4,3)
    expr("Michael",start(14),start(16),3,3)
    expr("Michael",b["whistle"],b["sprint_clear"],5,5)
    expr("Coach",start(2),b["coach_exit"],4,3)
    expr("Coach",start(14),b["nod"],4,3)
    expr("Coach",b["nod"],b["black"],2,3)
    expr("Mir",start(3),start(5),4,3)
    expr("Mir",b["glasses"]+8,start(8),2,4)
    expr("Mir",start(12),start(13),2,4)
    expr("Mir",b["stalemate"],start(14),4,3)
    expr("Mir",start(17),b["black"],5,5)
    expr("Wayne",start(3),b["wayne_exit"],4,0)
    expr("Terry",start(10),b["terry_exit"],4,0)
    expr("KC",start(8),start(9),7,0)
    expr("KC",b["last_laugh"]-4,b["black"],7,0)
    for row in rows:
        if not row["vo"]:
            tone.lipsync(row["speaker"],str(audio/row["file"]),row["start"])
    tone.finalize(seed=1601)
    show(sweat(cast["Michael"]),(b["doubt"],start(12)),(b["whistle"],b["sprint_clear"]))