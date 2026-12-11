"""Track the baseball, bat, and practicals through the physical edits in EP16."""
import math

import bpy
from mathutils import Euler, Matrix, Vector

from . import anim as A, motion_ep09 as M
from .acting_ep12 import aim_hand, evaluated, snap
from .acting_ep16 import DESK_GRIP
from .acting_ep15 import bind_world
from .effects_ep12 import show
from .props_ep09 import ribbon
from .props_ep16 import SPLIT, SWEET_SPOT
from .rig import srgb
from .sets_ep06 import label
from .sets_ep16 import FRONT, SCORE_Y
from .util import emit_mat, sphere

BAT_DESK_ROT = (0,-math.pi/2,0)


def matrix(position, rotation):
    return Matrix.Translation(Vector(position)) @ rotation.to_matrix().to_4x4()


def orientation(direction):
    return Vector(direction).normalized().to_track_quat("Z","Y")


def grab(prop,scene,actor,side,first,last,direction,offset=(0,0,0)):
    hand = actor.hand(side)
    world = evaluated(scene,hand,first)
    return bind_world(prop,scene,hand,first,last,matrix(world@Vector(offset),orientation(direction)),
                      f"{actor.name} {side} grip")


def lean_prop(scene,socket,keys):
    prior=socket.rotation_euler.copy()
    for frame,tilt in keys:
        hand=evaluated(scene,socket.parent,frame)
        local=hand.to_quaternion().inverted()@orientation(tilt)
        prior=local.to_euler("XYZ",prior)
        A.key(socket,"rotation_euler",frame,prior,"BEZIER")


def pitch_path(prop,scene,cast,drives,rewind,freeze):
    ball=prop["ball"]
    bat=prop["bat"]
    hit_points=[]
    for index,(start,pitch,outside,turn,hit,homer) in enumerate(drives):
        hitter=cast["Michael"]
        pitcher=cast["Pitcher"]
        until=rewind if index==0 else homer+2
        socket=grab(bat,scene,hitter,"R",start,until,(-.58,-.54,.75))
        lean_prop(scene,socket,(
            (start,(-.58,-.54,.75)),(turn,(-.74,-.10,.64)),(hit-3,(.12,-.43,.94)),
            (hit,(1.,.03,.092)),(hit+5,(.62,.76,.28)),
            (min(hit+15,homer),(-.45,.66,.60)),
        ))
        if index==0:
            reverse=grab(bat,scene,hitter,"R",rewind,rewind+15,(-.45,.66,.60))
            cached=[A.cur(socket,"rotation_euler",round(freeze*(1-(f-rewind)/14)))
                    for f in range(rewind,rewind+15)]
            for f,angle in zip(range(rewind,rewind+15),cached):
                A.key(reverse,"rotation_euler",f,angle,"LINEAR")
        # The ball's skin meets the barrel, with its center one radius beyond the metal.
        impact=evaluated(scene,bat.root,hit) @ Vector(SWEET_SPOT)
        impact += Vector((0,.152,0))
        hit_points.append(impact.copy())
        grab(ball,scene,pitcher,"R",start,pitch,(0,0,1),offset=(0,-.006,-.038))
        release=evaluated(scene,ball.root,pitch-1).translation
        outside_x=.85
        outside_point=Vector((outside_x,1.90,1.34))
        k=Vector((outside_x,impact.y+.024,impact.z+.017))
        gate=Vector((outside_x,impact.y+.22,impact.z+.023))
        # A near-straight outside pitch followed by the single comic kink back across the plate.
        airborne=[
            (pitch,release),(outside,outside_point),(turn-1,gate),(turn,k),
            (min(turn+2,hit-1),k.lerp(impact,.38)),(hit,impact),
        ]
        for i in range(1,homer-hit+1):
            t=i/(homer-hit)
            x=impact.x+(.17+index*.29)*t+.87*math.sin(math.pi*t)
            y=impact.y+(20.86-impact.y)*t
            z=impact.z+(4.93-impact.z)*t+1.17*math.sin(math.pi*t)
            airborne.append((hit+i,Vector((x,y,z))))
        for f,position in airborne:
            progress=(f-pitch)/max(1,homer-pitch)
            ball.at(f,position,(progress*20,progress*11,progress*3),"LINEAR")
        if not index:
            pose=evaluated(scene,ball.root,freeze-2)
            ball.at(freeze,pose.translation,pose.to_euler())
            samples=[evaluated(scene,ball.root,round(freeze*(1-(f-rewind)/14)))
                     for f in range(rewind,rewind+15)]
            for f,pose in zip(range(rewind,rewind+15),samples):
                ball.at(f,pose.translation,pose.to_euler(),"LINEAR")
    return hit_points


def locker_props(scene,cast,p,rows,b):
    mi,m,w = (cast[name] for name in ("Michael","Mir","Wayne"))
    dorm=rows[2]["f0"]
    bat=p["bat"]
    bat.at(dorm,DESK_GRIP,BAT_DESK_ROT)
    grab_at=b["mir_pickup"]
    in_hand=evaluated(scene,bat.root,grab_at-1)
    socket=bind_world(bat,scene,m.hand("L"),grab_at,b["mir_handoff"],in_hand,"Mir L grip")
    A.key(socket,"rotation_euler",grab_at,socket.rotation_euler.copy(),"BEZIER")
    A.key(socket,"location",grab_at,socket.location.copy(),"BEZIER")
    A.key(socket,"location",grab_at+11,(0.,0.,0.),"CONSTANT")
    lean_prop(scene,socket,((grab_at+14,(-.21,-.14,.97)),(b["mir_handoff"]-1,(.24,-.18,.95))))
    in_hand=evaluated(scene,bat.root,b["mir_handoff"]-1)
    held=bind_world(bat,scene,mi.hand("R"),b["mir_handoff"],rows[8]["f0"],in_hand,"Michael R dorm grip")
    A.key(held,"rotation_euler",b["mir_handoff"],held.rotation_euler.copy(),"BEZIER")
    lean_prop(scene,held,((b["mir_handoff"]+14,(.24,.31,.93)),(rows[7]["f0"]+33,(.18,.31,.96))))
    cap=p["cap"]
    for f,loc,angles,curve in (
        (dorm,(0,0,1.095),(0,0,0),"CONSTANT"),
        (b["cap_off"]-8,(0,0,1.095),(0,0,0),"BEZIER"),
        (b["cap_off"]+1,(.037,.04,1.226),(.44,-.67,2.2),"BEZIER"),
        (b["cap_off"]+12,(.025,-.19,1.017),(-.55,1.52,.67),"CONSTANT"),
        (b["ring_on"]-14,(.025,-.19,1.017),(-.55,1.52,.67),"BEZIER"),
        (b["ring_on"],(0,0,1.095),(0,0,0),"CONSTANT"),
    ):
        A.key(cap,"location",f,loc,curve)
        A.key(cap,"rotation_euler",f,angles,curve)
    # Wayne keeps the slice through his line and all the way into the hall.
    pizza=grab(p["food"],scene,w,"R",b["pizza_reveal"],b["wayne_exit"],(0,0,1),offset=(.016,-.045,-.013))
    lean_prop(scene,pizza,((b["pizza_reveal"],(.06,-.01,1)),
                           (b["bite"],(.12,.29,.91)),(b["bite"]+8,(0,.26,1))))
    # Lower the eaten tip just after contact. The grip and crust stay on the same slice.
    cut=(1,.73,1)
    A.key(p["food"].root,"scale",b["bite"],(1,1,1),"CONSTANT")
    A.key(p["food"].root,"scale",b["bite"]+1,cut,"CONSTANT")
    show(p["food"].root,(b["pizza_reveal"],b["wayne_exit"]))
    for obj in (p["plate"],bpy.data.objects["Paper plate embossed rim"]):
        show(obj,(dorm,rows[8]["f0"]))


def field_props(scene,cast,p,rows,b):
    c,mi,t=(cast[name] for name in ("Coach","Michael","Terry"))
    lineup,whistle,bat=(p[key] for key in ("clipboard","whistle","bat"))
    coach_start,diamond,confession=rows[1]["f0"],rows[9]["f0"],rows[13]["f0"]
    # Keep the clipboard in his left hand until he sets it down to inspect the bat.
    hand=evaluated(scene,c.hand("L"),coach_start)
    board_pose=matrix(hand.translation+Vector((-.022,.069,-.035)),Euler((-.12,-.06,-.89)).to_quaternion())
    bind_world(lineup,scene,c.hand("L"),coach_start,b["coach_exit"],board_pose,"Coach L clipboard grip")
    tap=b["clipboard"]
    page=evaluated(scene,lineup.root,tap) @ Vector((-.123,-.035,.032))
    aim_hand(scene,c,tap,"R",page)
    grab(lineup,scene,c,"L",confession,b["inspect"]-17,(.03,-.26,1.),offset=(0,-.052,-.018))
    put_down=b["inspect"]-17
    clipboard=evaluated(scene,lineup.root,put_down-1)
    lineup.at(put_down,clipboard.translation,clipboard.to_euler(),"BEZIER")
    lineup.at(put_down+14,(-2.70,1.04,.029),(math.pi/2,0,.29))
    show(lineup.root,(coach_start,b["coach_exit"]),(confession,b["black"]))
    start=b["whistle"]
    # The whistle starts on his jacket, goes to his lips, then hangs at his chest again.
    for first,last in ((coach_start,b["coach_exit"]),(confession,start-6),(start+12,b["black"])):
        whistle.attach(c["Torso"],first,last,offset=(0,-.235,.366),rotation=(17,3,0),name="Coach whistle cord")
    head=evaluated(scene,c["Head"],start)
    lips=head@Vector((0,-.200,.148))
    tilt=head.to_quaternion()@Euler((0,0,math.pi)).to_quaternion()
    tone=matrix(lips-tilt@Vector((0,-.076,.009)),tilt)
    hand=c.hand("L")
    socket_at_lips=evaluated(scene,hand,start).inverted()@tone
    launch=evaluated(scene,whistle.root,start-7)
    grip=bind_world(whistle,scene,hand,start-6,start+12,launch,"Coach raises the whistle")
    for f,pose in ((start-6,grip.matrix_basis.copy()),(start,socket_at_lips),
                   (start+11,evaluated(scene,hand,start+11).inverted()@evaluated(scene,whistle.root,start+12))):
        A.key(grip,"location",f,pose.translation,"BEZIER")
        A.key(grip,"rotation_euler",f,pose.to_euler(),"BEZIER")
    cord=ribbon(c["Torso"].users_collection[0],"Whistle cord on jacket",c["Torso"],
                [(-.135,-.19,.58),(-.121,-.22,.48),(0,-.243,.377),(.122,-.22,.48),(.141,-.19,.58)],
                .008,emit_mat("Whistle dark nylon cord",srgb("4A3D34"),.23))
    if cord:
        show(cord,(coach_start,b["coach_exit"]),(confession,start-6),(start+12,b["black"]))
    show(whistle.root,(coach_start,b["coach_exit"]),(confession,b["black"]))
    grab(p["helmet"],scene,t,"L",diamond,b["terry_exit"],(.04,0,1),offset=(.028,-.035,-.028))
    show(p["helmet"].root,(diamond,b["terry_exit"]))

    held=grab(bat,scene,mi,"L",diamond,b["coach_handoff"],(-.09,-.20,.97))
    lean_prop(scene,held,((b["doubt"],(.13,.18,.97)),(b["lean"]+19,(-.10,-.16,.97)),
                          (b["coach_handoff"]-1,(-.18,-.31,.93))))
    pose=evaluated(scene,bat.root,b["coach_handoff"]-1)
    coach=bind_world(bat,scene,c.hand("R"),b["coach_handoff"],b["snap"],pose,"Coach R grip after confession")
    A.key(coach,"rotation_euler",b["coach_handoff"],coach.rotation_euler.copy(),"BEZIER")
    # He strikes with the taped collar supported at the raised thigh.
    last=b["snap"]-1
    leg=evaluated(scene,c["LegR"],last)
    knee=leg @ Vector((0,-.083,-.355))
    axis=evaluated(scene,c["Root"],last).to_quaternion() @ Vector((1,.02,.12)).normalized()
    desired=knee-axis*SPLIT+Vector((0,0,.066))
    aim_hand(scene,c,last,"R",desired)
    aim_hand(scene,c,last,"L",knee+axis*.33+Vector((0,0,.062)))
    hand=evaluated(scene,c.hand("R"),last)
    snap_pose=matrix(knee-axis*SPLIT+Vector((0,0,.077)),orientation(axis))
    grip_end=hand.inverted()@snap_pose
    lean_prop(scene,coach,((b["inspect"],(.24,.20,.95)),(b["nod"],(.14,-.20,.97)),
                           (start,(-.12,.29,.94)),(last-13,(.24,.35,.91)),(last,axis)))
    A.key(coach,"location",last-13,coach.location.copy(),"BEZIER")
    A.key(coach,"location",last,grip_end.translation,"CONSTANT")
    intact=evaluated(scene,bat.root,last)
    for name,offset,delta in (("lower",0,(-.62,-.28,0)),("upper",SPLIT,(.66,-.42,0))):
        chunk=p[name]
        origin=intact @ Vector((0,0,offset))
        rotation=intact.to_euler()
        final=origin+Vector(delta)
        final.z=.105 if name=="upper" else .086
        for i in range(b["scraps"]-b["snap"]+1):
            f=b["snap"]+i
            t=i/(b["scraps"]-b["snap"])
            loc=origin.lerp(final,t)
            loc.z+=.24*math.sin(math.pi*t) if name=="upper" else .15*math.sin(math.pi*t)
            e=Vector(rotation).lerp(Vector((0,math.pi/2,-.62 if name=="upper" else .67)),M.ease(t))
            A.key(chunk,"location",f,loc,"LINEAR")
            A.key(chunk,"rotation_euler",f,e,"LINEAR")
        show(chunk,(b["snap"],b["black"]))
    return knee


def motion_graphics(scene,col,p,drives,b):
    ball=p["ball"].root
    energy=emit_mat("Stylized cool cyan pitch wake",srgb("7BF6FF"),3.3)
    pale=emit_mat("Stadium warm home run spark",srgb("FFD389"),2.9)
    trail=[sphere("Ultrasonic arc trail %02d"%i,col,1,(0,0,0),energy,segs=10) for i in range(7)]
    ash=[sphere("Cyan specks after the bat breaks",col,.014,(0,0,0),energy,segs=9) for _ in range(11)]
    for i,ob in enumerate(trail):
        windows=[]
        for index,(a,pitch,outside,turn,hit,homer) in enumerate(drives):
            end=b["rewind"] if index==0 else homer+1
            windows.append((turn+i//2,end))
            for f in range(turn+i//2,end):
                old=max(turn, min(f if index else b["cold_freeze"]-2,f-i))
                head=evaluated(scene,ball,old).translation
                tail=evaluated(scene,ball,max(turn,old-1)).translation
                delta=head-tail
                loc=(head+tail)*.5
                width=.032*(1-i/10)
                A.key(ob,"location",f,loc,"LINEAR")
                A.key(ob,"rotation_euler",f,orientation(delta if delta.length>.0001 else (0,1,0)).to_euler(),"LINEAR")
                A.key(ob,"scale",f,(width,width,max(width,delta.length*.63)),"LINEAR")
        show(ob,*windows)
    center=evaluated(scene,p["upper"],b["snap"]).translation
    for i,ob in enumerate(ash):
        angle=i*2.39996
        for f in range(b["snap"],b["snap"]+10):
            u=(f-b["snap"])/9
            loc=center+Vector((.37*math.cos(angle)*u,.37*math.sin(angle)*u,.16*u-.23*u*u))
            A.key(ob,"location",f,loc,"LINEAR")
            A.key(ob,"scale",f,(1-u*.92,)*3,"LINEAR")
        show(ob,(b["snap"],b["snap"]+10))
    home=label(col,"Oakridge scoreboard home-run signal","HOME RUN",
               (0,SCORE_Y-.201,2.09),.206,pale,rotation=FRONT)
    show(home,*[(max(hit+7,homer-8),homer+2) for _,_,_,_,hit,homer in drives])


def build(scene,cast,p,rows,b,drives,col):
    impacts=pitch_path(p,scene,cast,drives,b["rewind"],b["cold_freeze"])
    locker_props(scene,cast,p,rows,b)
    knee=field_props(scene,cast,p,rows,b)
    show(p["bat"].root,(1,rows[1]["f0"]),(rows[2]["f0"],b["snap"]))
    show(p["collar"],(1,rows[1]["f0"]),(b["ring_on"],b["snap"]))
    A.hide(p["collar"],rows[2]["f0"],True)
    show(p["ball"].root,(1,rows[1]["f0"]),(rows[8]["f0"],rows[9]["f0"]))
    motion_graphics(scene,col,p,drives,b)
    return [tuple(v) for v in impacts],tuple(knee)