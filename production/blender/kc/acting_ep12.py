"""Frame-locked R6 performances, hand contacts, and object trajectories."""

import math
import random

import bpy
from mathutils import Euler, Vector

from . import anim as A, effects_ep12 as V, motion_ep09 as M, props_ep12 as P, walk_ep11 as W
from .props_ep11 import chloe
from .rig import CAST, SKIN, build, srgb
from .sets_ep04 import color
from .sets_ep12 import DESK, ENTRY, LANDING, STAIR, floor
from .util import box, empty, mat, sphere

DRONE_HOVER = (.32, 3.08, 6.90)
FIRST_SHOVEL_REST = (-1.01, 5.34, LANDING+1.25)
FIRST_SHOVEL_TILT = A.rad((7.,-14.,-12.))
SHOVEL_GRASP = Vector((0.,0.,-.54))
BOOK_REST = Vector((DESK[0]+.61,DESK[1]-.335,LANDING+.989))
BOOK_TILT = A.rad((0.,0.,-12.))
BOOK_GRASP = Vector((.181,-.143,.015))
BONES = {"Torso":"Torso", "Head":"Head", "ArmR":"RightArm", "ArmL":"LeftArm",
         "LegR":"RightLeg", "LegL":"LeftLeg"}


def evaluated(scene,obj,frame):
    scene.frame_set(frame)
    return obj.matrix_world.copy()


def snap(actor,frame,seconds=.16,**pose):
    start=max(1,frame-round(30*seconds))
    for part,degrees in pose.items():
        pivot=actor[part]
        A.key(pivot,"rotation_euler",start,A.cur(pivot,"rotation_euler",start),"BACK")
        A.key(pivot,"rotation_euler",frame,A.rad(degrees),"CONSTANT")
        for curve in A.fcurves(pivot):
            for point in curve.keyframe_points:
                if point.co.x==start and curve.data_path=="rotation_euler":
                    point.easing="EASE_OUT"
                    point.back=1.12


def aim_hand(scene,actor,frame,side,contact):
    arm=actor["Arm"+side]
    parent=evaluated(scene,arm.parent,frame)
    direction=parent.inverted()@Vector(contact)-arm.location
    rest=actor.hand(side).location
    rotation=rest.rotation_difference(direction).to_euler()
    snap(actor,frame,**{"Arm"+side:tuple(math.degrees(angle) for angle in rotation)})


def mark(actor,frame,x,y,yaw,**pose):
    A.place(actor,frame,x,y,yaw,floor(x,y)+.011)
    for key in ("LegL","LegR"):
        leg=actor[key]
        A.key(leg,"location",frame,(leg.location.x,0.,.60),"CONSTANT")
    A.pose(actor,frame,interp="CONSTANT",**pose)


def stride(actor,first,last,waypoints,carry=(),**kwargs):
    W.animate(actor,first,last,waypoints,ground=floor,carry=carry,**kwargs)


def cast_assets():
    CAST["Mir"]={**CAST["Mir"],"hair":"locs"}
    base=CAST["Wayne"]
    CAST["Wayne"]={**base,"shoes":SKIN["Wayne"],"sole":srgb("B73531"),"shoe_h":.09}
    cast={who:build(who) for who in ("KC","Mir","Michael","Wayne","Dean")}
    CAST["Wayne"]=base
    cast["Chloe"],_=chloe(winter=True)
    for loc in cast["Mir"]["Head"].children:
        if loc.name.startswith("Mir_Loc") and "Bun" not in loc.name:
            loc.scale.z=.72
            loc.location.z+=.041
    flip=color("Wayne's red flip-flop straps","C83834",rough=.39)
    for limb in ("LegL","LegR"):
        leg=cast["Wayne"][limb]
        c=leg.users_collection[0]
        box("Red flip-flop toe and sole",c,(.402,.469,.041),(0,-.03,-.578),flip,leg,bevel=.014)
        for side in (-1,1):
            box("Open-toed red sandal strap",c,(.211,.035,.032),(side*.084,-.230,-.527),
                flip,leg,bevel=.008,rot=(0,0,side*.32))
    return cast


def act(scene,cast,line,B,end):
    k,m,mi,w,d,c=(cast[who] for who in ("KC","Mir","Michael","Wayne","Dean","Chloe"))
    mark(m,1,2.38,2.93,-145,Torso=(16,0,0),Head=(4,-14,26))
    stride(m,11,line(2)-1,((2.38,2.93),(2.73,2.06),(1.74,.90),(.92,-.95)),
           stride=.65,swing=36,lift=.113,first_yaw=-145)
    for f in range(13,line(2)-5):
        torso=m["Torso"]
        lean=Vector(A.cur(torso,"rotation_euler",f))
        lean.x+=math.radians(12)*min(1.,(f-12)/10,(line(2)-f)/11)
        A.key(torso,"rotation_euler",f,lean,"LINEAR")
    snap(m,29,Head=(1,-13,27))
    snap(m,68,Head=(0,12,-24))
    snap(m,105,Head=(11,9,12))

    mark(k,line(2),-1.13,4.70,67,ArmR=(-103,21,0),ArmL=(-69,-15,9),Head=(5,-10,0),Torso=(11,0,-7))
    mark(m,line(2),.94,4.87,-55,ArmR=(-92,17,4),ArmL=(-68,-18,3),Head=(-5,4,-1))
    mark(mi,line(2),2.39,4.86,-42,ArmL=(-64,-19,7),Torso=(6,0,0),Head=(4,0,0))
    snap(k,line(2,.48),Head=(6,-3,20))
    snap(k,line(3,.16),Head=(-5,-6,-5))
    snap(k,B["shovel_release"]-6,ArmL=(-40,-27,14),Torso=(3,-8,8))
    snap(k,B["shovel_release"],ArmL=(-111,-18,-8),Torso=(10,-3,13),Head=(3,-4,8))
    snap(k,B["shovel_release"]+7,ArmL=(-96,-16,-3))
    snap(k,B["shovel_land"]+3,ArmL=(-12,-12,0),Head=(14,5,2))
    snap(m,B["shovel_land"]+2,Head=(18,5,-6))
    snap(k,line(4,.20),ArmR=(-82,25,7),Head=(7,7,8),Torso=(10,3,0))
    snap(k,line(4,.61),ArmR=(-10,11,-3),Torso=(0,0,-11),Head=(-15,-3,18))
    snap(k,B["warning"]+3,ArmL=(-43,-28,-10),Torso=(-15,0,3),Head=(-31,8,10))
    snap(m,line(4,.12),Head=(-5,1,6),Torso=(4,-7,-3))
    snap(m,B["launch"]-5,ArmL=(-87,-21,9),Head=(13,4,-9))
    snap(m,B["launch"]+6,ArmR=(-133,29,-4),Torso=(12,0,-9),Head=(-26,-7,17))
    snap(m,line(5,.15),ArmR=(-23,15,1),Head=(1,4,-18))
    snap(mi,line(5,.31),ArmR=(-157,-42,-2),Head=(5,5,-9))
    snap(mi,line(5,.53),ArmR=(-26,17,-8),Head=(0,4,9),Torso=(10,0,2))
    snap(mi,B["warning"],Head=(-32,4,0),Torso=(-13,0,0))
    snap(m,line(6,.18),ArmR=(-143,24,-12),Head=(-34,0,-7),Torso=(5,0,2))
    snap(m,B["warning"]+4,ArmR=(-70,39,5),Torso=(-15,3,-8),Head=(-36,0,-9))
    snap(m,B["dome_slam"]+3,ArmR=(-159,27,8),ArmL=(-119,-16,-4),Torso=(-15,1,0))
    snap(k,B["dome_slam"]+3,ArmR=(-136,-16,-6),ArmL=(-127,21,4),Head=(-22,-3,-3))

    mark(k,line(7),-2.35,7.50,86,Head=(3,0,8),ArmR=(-10,7,0))
    mark(m,line(7),.21,7.62,84,ArmL=(-57,-18,0),Head=(1,0,7))
    mark(c,line(7),2.23,8.15,-81,ArmR=(-59,13,0),Head=(3,-6,0))
    stride(c,line(7)+3,line(7,.31),((2.23,8.15),(1.94,7.99)),("R",),stride=.33,first_yaw=-81,end_yaw=-80)
    snap(c,line(7,.55),ArmR=(-97,23,-6),Head=(7,-14,5),Torso=(9,0,4))
    snap(c,line(7,.85),ArmR=(-72,19,-2),Head=(1,6,7))
    snap(m,B["chloe_address"]+2,Torso=(-15,0,0),Head=(8,-10,9),ArmR=(-15,19,0),ArmL=(-62,-20,1))
    snap(m,line(7,.82),Head=(7,5,12))
    for i in range(3):
        snap(m,B["robot_salute"]+i*10,seconds=.14,Torso=(-14,0,3*(-1)**i),
             Head=(2*(-1)**i,-7,9-8*(i%2)),ArmR=(-130+11*i,-12-2*i,8*(-1)**i))
    snap(m,line(8,.68),Head=(8,2,23),ArmR=(-89,31,10),Torso=(-11,0,0))
    snap(m,line(8,.88),Head=(7,3,-18),ArmR=(-16,12,4))
    stride(c,B["chloe_exit"],line(9)-4,((1.94,7.99),(2.76,8.43),(4.34,8.75)),("R",),
           stride=.50,first_yaw=-80,end_yaw=97,lift=.087)
    snap(c,B["chloe_exit"]+12,Head=(1,-3,-19))
    snap(c,line(9)-11,Head=(3,-3,6))

    snap(k,line(9,.25),Head=(1,5,-16))
    snap(k,line(9,.38),Head=(4,-8,16))
    snap(k,line(9,.49),ArmL=(27,15,-4),Torso=(5,0,0))
    snap(k,line(9,.59),Head=(2,0,0),ArmR=(-58,28,10),ArmL=(27,15,-4),Torso=(10,0,0))
    A.turn(k,line(9,.55),line(9,.71),86,180)
    snap(k,B["desk_slam"]-7,ArmR=(-132,14,1),ArmL=(-127,-12,-2),Torso=(10,0,-3),Head=(-16,0,3))
    snap(k,B["desk_slam"],ArmR=(-96,7,0),ArmL=(-96,-7,0),Torso=(19,0,0),Head=(12,-3,2))
    snap(k,line(9,1)-6,Head=(0,-4,-16),Torso=(12,0,0))
    A.turn(m,line(10),line(10)+12,84,179)
    stride(m,line(10)+13,line(10,.75),((.21,7.62),(.32,7.03),(.36,6.34)),("R","L"),
           stride=.39,backward=True,first_yaw=179,end_yaw=178)
    for n,t in enumerate((.18,.37,.56,.76)):
        snap(m,line(10,t),ArmR=(-63-10*(n%2),-12,9),ArmL=(-68+7*(n%2),-13,-11),
             Head=((13 if n!=3 else -11),4*(-1)**n,-10))
    snap(m,line(10,.91),ArmR=(-18,28,3),Torso=(-12,0,-4),Head=(-8,4,25))

    mark(w,line(11),STAIR[0],11.39,3,ArmR=(-66,0,0),Head=(1,5,-6))
    stride(w,B["waynes_entrance"],line(11,.84),((STAIR[0],11.39),(2.43,10.60),(2.29,9.39)),("R",),
           stride=.49,first_yaw=3,end_yaw=-13,lift=.085)
    snap(w,line(11,.77),ArmR=(-66,16,0),Head=(-2,-5,-14))
    snap(w,line(12,.28),ArmL=(-65,-40,4),Head=(-5,1,-24),Torso=(9,0,-8))
    snap(w,line(12,.64),ArmL=(-109,-31,7),Head=(-14,5,8))
    snap(w,line(12,.94),ArmL=(-11,-16,4),Torso=(0,0,0),Head=(0,7,-10))
    mark(k,line(12),-1.52,7.47,104,ArmR=(-12,9,0),Head=(0,0,0))
    snap(k,line(13,.22),Torso=(18,0,1),Head=(3,-4,-4),ArmL=(-48,-23,-4))
    snap(k,B["icicle_break"],ArmL=(-148,-24,-11),Head=(-21,-4,4),Torso=(14,2,-7))
    snap(k,line(13,.92),ArmL=(-35,-20,4),Head=(1,5,-4),Torso=(8,0,-1))
    snap(w,line(14,.29),ArmL=(-93,-25,8),Head=(-12,0,-21))
    snap(w,B["mug_sip"],ArmR=(-133,-45,9),ArmL=(-13,-17,4),Head=(8,0,-1))
    snap(w,B["mug_sip"]+17,ArmR=(-69,17,2),Head=(3,-5,-19))

    mark(d,line(15),-.32,11.09,-3,Head=(4,-2,-9),Torso=(7,0,0))
    stride(d,line(15)+4,line(15,.60),((-.32,11.09),(-.35,9.64),(-.41,8.49)),
           stride=.52,swing=25,first_yaw=-3,end_yaw=-63)
    snap(d,B["dean_point"],Torso=(15,1,-5),ArmR=(-87,10,0),Head=(8,-4,-8))
    snap(k,B["dean_point"]+3,Torso=(-15,0,0),Head=(-7,8,10),ArmL=(-16,-21,0))
    snap(d,line(15,.93),Torso=(11,1,0),ArmR=(-69,22,8),Head=(4,4,-6))
    mark(k,line(16),-1.78,7.70,171,Torso=(9,0,7),Head=(5,-3,-4))
    snap(d,line(16)+4,ArmR=(-10,11,0),Head=(4,-5,-7))
    snap(k,line(16)+9,Head=(6,-3,11))
    aim_hand(scene,k,line(16)+10,"R",BOOK_REST+Euler(BOOK_TILT).to_matrix()@BOOK_GRASP)
    A.turn(k,line(16)+12,B["book_release"]-10,171,34)
    snap(k,B["book_release"]-17,Torso=(-6,-8,-18),ArmR=(-137,-32,6),Head=(0,-9,-13))
    snap(k,B["book_release"]-7,Torso=(-12,0,-23),ArmR=(-160,-25,2),ArmL=(-67,-25,-14),Head=(-6,7,-11))
    snap(k,B["book_release"],Torso=(19,-6,14),ArmR=(-104,-15,-4),ArmL=(-42,-24,-8),Head=(-10,0,7))
    snap(k,B["book_release"]+8,Torso=(17,0,21),ArmR=(-82,-17,2),Head=(-27,0,-8))

    mark(k,line(17),-.84,4.96,57,ArmR=(-132,19,-7),Head=(-29,0,4),Torso=(-8,0,0))
    mark(m,line(17),.96,4.84,-62,Torso=(-15,0,0),Head=(-22,5,7),ArmR=(-24,22,0),ArmL=(-58,-18,4))
    snap(k,B["book_catch"]+4,ArmR=(-109,24,3),Torso=(7,0,5),Head=(-3,-6,1))
    snap(k,B["book_catch"]+17,ArmR=(-63,19,0),Head=(8,7,16),Torso=(0,0,-4))
    snap(m,line(17,.74),Head=(12,-4,-9),Torso=(-3,0,-2),ArmR=(4,1,9))
    mark(d,line(18),-.01,6.06,-28,Head=(6,0,-3),Torso=(2,0,-4))
    snap(k,line(18)+8,ArmL=(9,16,9),Head=(1,-2,17))
    snap(d,B["check_watch"],ArmL=(-79,11,-27),Head=(19,4,13))
    snap(d,line(18,.46),ArmL=(-7,16,7),Head=(2,-5,6))
    snap(d,line(18,.61),Head=(17,-2,5))
    snap(d,line(18,.68),Head=(2,0,2))
    stride(d,line(18,.69),line(19,.60),((-.01,6.06),(-.01,6.69),(-.48,7.02),(-2.52,7.03)),
           ("L",),stride=.49,swing=14,first_yaw=-28,end_yaw=-91)
    snap(m,line(19)+7,Head=(-5,-9,-4),Torso=(2,0,4),ArmR=(-29,36,3))
    snap(m,line(19,.55),Head=(4,-2,-7),ArmR=(-41,31,5),Torso=(8,0,0))
    snap(k,line(19)+7,Head=(0,5,2),Torso=(0,-5,-6))
    aim_hand(scene,k,line(19)+9,"L",Vector(FIRST_SHOVEL_REST)+Euler(FIRST_SHOVEL_TILT).to_matrix()@SHOVEL_GRASP)
    snap(k,B["shovel_slap"]-11,ArmL=(-59,-43,9),Head=(0,3,2),Torso=(-3,0,-8))
    stride(k,B["shovel_slap"]-9,B["shovel_slap"]-1,((-.84,4.96),(-.51,4.96)),("L","R"),
           stride=.24,first_yaw=57,end_yaw=73,lift=.037)
    final=B["shovel_slap"]-1
    snap(k,final,Torso=(18,-5,6),Head=(2,-4,0))
    snap(m,final,Torso=(-17,0,-5),ArmL=(-27,-26,-4),ArmR=(23,10,4),Head=(-11,6,5))
    chest=evaluated(scene,m["Torso"],final)@Vector((-.02,-.167,.305))
    aim_hand(scene,k,final,"L",chest)

    V.show(m["Root"],(1,B["black"]))
    V.show(k["Root"],(line(2),B["climax"]),(line(17),B["black"]))
    V.show(mi["Root"],(line(2),line(7)))
    V.show(c["Root"],(line(7),line(9)))
    V.show(w["Root"],(line(11),B["climax"]))
    V.show(d["Root"],(line(15),B["climax"]),(line(18),line(19,.64)))


def add_armatures(cast,scene):
    """Expose the existing FK blocking as editable armature tracks on the R6 joints."""
    for actor in cast.values():
        root=actor["Root"]
        data=bpy.data.armatures.new(actor.name+" R6 skeleton")
        arm=bpy.data.objects.new(actor.name+" · R6 animation rig",data)
        root.users_collection[0].objects.link(arm)
        arm.parent=root
        arm.show_in_front=True
        bpy.context.view_layer.objects.active=arm
        bpy.ops.object.mode_set(mode="EDIT")
        for part,name in BONES.items():
            obj=actor[part]
            center=obj.location.copy()
            parent=obj.parent
            if parent==actor["Torso"]:
                center+=Vector((0,0,.60))
            elif part.startswith("Leg"):
                center.z=.60
            bone=data.edit_bones.new(name)
            bone.head=center
            bone.tail=center+Vector((0,.21,0))
            if parent==actor["Torso"]:
                bone.parent=data.edit_bones["Torso"]
        bpy.ops.object.mode_set(mode="OBJECT")
        for part,name in BONES.items():
            pivot=actor[part]
            bone=arm.pose.bones[name]
            bone.rotation_mode="XYZ"
            curves=[curve for curve in A.fcurves(pivot) if curve.data_path=="rotation_euler"]
            meta={}
            for curve in curves:
                axis=curve.array_index
                meta[axis]={float(p.co.x):(p.interpolation,p.easing,p.back) for p in curve.keyframe_points}
                for point in curve.keyframe_points:
                    bone.rotation_euler[axis]=point.co.y
                    bone.keyframe_insert("rotation_euler",index=axis,frame=point.co.x,group=name)
                curve.mute=True
            path=bone.path_from_id("rotation_euler")
            for curve in A.fcurves(arm):
                if curve.data_path==path:
                    for point in curve.keyframe_points:
                        point.interpolation,point.easing,point.back=meta[curve.array_index][float(point.co.x)]
            constraint=pivot.constraints.new("COPY_ROTATION")
            constraint.name="Drive by editable R6 pose bone"
            constraint.target=arm
            constraint.subtarget=name
            constraint.owner_space=constraint.target_space="LOCAL"
        scene.frame_set(1)


def hold_upright(prop,scene,actor,side,start,stop,offset,angles):
    hand=evaluated(scene,actor.hand(side),start)
    world=Euler(tuple(angles))
    local=(hand.to_quaternion().inverted() @ world.to_quaternion()).to_euler()
    return prop.hand(actor,side,start,stop,offset=offset,rotation=tuple(math.degrees(a) for a in local))


def hold_contact(prop,scene,actor,side,f,stop,position,angles):
    hand=evaluated(scene,actor.hand(side),f)
    return hold_upright(prop,scene,actor,side,f,stop,hand.inverted()@Vector(position),angles)


def shovels(scene,col,cast,line,B,end):
    k=cast["KC"]
    blue=P.shovel(col,"KC's blue snow shovel","427FBF")
    copper=P.shovel(col,"Spare orange snow shovel","DA7350")
    rest_frame=line(4,.38)
    for prop,side,stop,angle in ((blue,"R",rest_frame,-13),(copper,"L",B["shovel_release"],28)):
        grip=hold_upright(prop,scene,k,side,line(2),stop,(0,-.04,.105),A.rad((7,angle,-12)))
        p=evaluated(scene,grip,stop-1)
        prop.at(stop,p.translation,p.to_euler(),"LINEAR")
    start,finish=B["shovel_release"],B["shovel_land"]
    source_pos=Vector(A.cur(copper.root,"location",start))
    source_rot=Vector(A.cur(copper.root,"rotation_euler",start))
    target=Vector((1.43,4.61,LANDING+.079))
    rot=Vector(A.rad((87.,2.,11.)))
    for f in range(start,finish+1):
        t=(f-start)/(finish-start)
        p=source_pos.lerp(target,t)+Vector((0,-.11*math.sin(math.pi*t),1.48*t*(1-t)))
        copper.at(f,p,source_rot.lerp(rot,t),"LINEAR")
    copper.at(finish+3,target+Vector((.033,0,.052)),rot+Vector((.081,0,.043)),"LINEAR")
    copper.at(finish+7,target+Vector((.049,.005,-.006)),rot,"CONSTANT")
    blue.at(rest_frame+7,FIRST_SHOVEL_REST,FIRST_SHOVEL_TILT)
    grab=line(19)+9
    grip=hold_contact(blue,scene,k,"L",grab,None,FIRST_SHOVEL_REST,FIRST_SHOVEL_TILT)
    aim=B["shovel_slap"]-1
    hand=evaluated(scene,k.hand("L"),aim)
    contact=grip.matrix_basis @ SHOVEL_GRASP
    chest=evaluated(scene,cast["Mir"]["Torso"],aim) @ Vector((-.02,-.167,.305))
    axis=(chest-hand @ contact).normalized()
    facing=hand.to_quaternion().inverted() @ axis.to_track_quat("Z","Y")
    initial=grip.rotation_euler.to_quaternion()
    prior=grip.rotation_euler.copy()
    for frame in range(grab,aim+1):
        t=(frame-grab)/(aim-grab)
        progress=.65*M.ease(min(1,t*1.4))+.35*M.ease(max(0.,(t-.78)/.22))
        q=initial.slerp(facing,progress)
        prior=q.to_euler("XYZ",prior)
        A.key(grip,"location",frame,contact-q@SHOVEL_GRASP,"LINEAR")
        A.key(grip,"rotation_euler",frame,prior,"LINEAR")
    for prop in (blue,copper):
        V.show(prop.root,(line(2),end))


def drone_flight(scene,col,cast,line,B,end):
    m=cast["Mir"]
    drone,rotors,red=P.drone(col)
    root=drone.root
    for f in range(1,line(2)):
        loc=Vector(A.cur(m["Root"],"location",min(f,line(2)-1)))
        theta=math.tau*(f-1)/91
        drone.at(f,loc+Vector((.59+.25*math.sin(theta),.86,2.09+.26*math.sin(theta*1.3))),
                 A.rad((11*math.cos(theta),-13*math.sin(theta),-25+14*math.sin(theta))),"LINEAR")
    grip=hold_upright(drone,scene,m,"R",line(2),B["launch"],(.03,-.17,-.105),A.rad((4,-4,9)))
    launch=evaluated(scene,grip,B["launch"]-1)
    pos=launch.translation
    hover=Vector(DRONE_HOVER)
    frames=29
    for i in range(frames+1):
        f=B["launch"]+i
        u=i/frames
        point=M.bezier(pos,pos+Vector((.035,-.25,.45)),hover-Vector((.22,-.19,1.65)),hover,u)
        angles=Vector(launch.to_euler()).lerp(Vector(A.rad((7,-3,-10))),u)
        drone.at(f,point,angles,"LINEAR")
    settle=B["launch"]+frames
    for f in range(settle+10,B["receiver_hit"],10):
        a=(f-settle)/24
        point=hover+Vector((.055*math.sin(a),.074*math.cos(a),.078*math.sin(a*.83)))
        drone.at(f,point,A.rad((5+5*math.cos(a*.78),4*math.sin(a),-10+5*math.sin(a*.69))),"LINEAR")
    drone.at(B["receiver_hit"],hover,A.rad((8,-5,-10)),"LINEAR")
    drone.at(B["receiver_hit"]+4,hover+Vector((.27,.18,-.030)),A.rad((21,4,-37)),"LINEAR")
    drone.at(B["dome_clear"]+7,hover+Vector((1.59,.77,-1.55)),A.rad((165,48,-104)),"LINEAR")
    drone.at(line(17,.45),(4.73,4.21,.17),A.rad((26,49,-139)),"CONSTANT")
    for rotor,direction in rotors:
        A.key(rotor,"rotation_euler",1,(0,0,0),"LINEAR")
        A.key(rotor,"rotation_euler",line(2)-1,(0,0,53*direction),"LINEAR")
        A.key(rotor,"rotation_euler",line(2),(0,0,0),"CONSTANT")
        A.key(rotor,"rotation_euler",B["launch"]-5,(0,0,0),"LINEAR")
        A.key(rotor,"rotation_euler",B["receiver_hit"],(0,0,8.1*(B["receiver_hit"]-B["launch"])*direction),"CONSTANT")
    for led in red:
        V.show(led,(1,line(2)),(B["warning"],B["receiver_hit"]+3))
    V.arcs(col,root,B,line(2))
    V.streaks(col,"Cold open drone speed lines",root,((10,line(2)),),(0,1,0),417,length=.84)
    V.streaks(col,"Launching drone speed lines",root,((B["launch"],B["launch"]+19),),(0,0,-1),418,length=1.28)
    return root


def law_flight(scene,col,cast,line,B):
    law,code=P.books(col,cast)
    k=cast["KC"]
    f0,release,hit,catch=line(16),B["book_release"],B["receiver_hit"],B["book_catch"]
    law.at(line(7),BOOK_REST,BOOK_TILT)
    hold=hold_contact(law,scene,k,"R",f0+10,release,BOOK_REST,BOOK_TILT)
    throw=evaluated(scene,hold,release-1)
    flying=throw.translation
    r0=throw.to_euler()
    through=Vector((-.18,5.42,2.16))
    hover_approach=Vector((-.073,4.18,4.95))
    receiver=Vector(DRONE_HOVER)+Vector((0,-.26,.05))
    climax=B["climax"]
    doorway_exit=climax-4
    motion_rate=.4
    for f in range(release,hit+1):
        if f<doorway_exit:
            t=(f-release)/(doorway_exit-release)
            pos=M.bezier(flying,flying+Vector((.83,-.65,.17)),through+Vector((-.18,.88,-.21)),through,t)
        elif f<climax:
            t=(f-doorway_exit)/(climax-doorway_exit)
            pos=M.bezier(through,through+Vector((.03,-.40,.16)),hover_approach+Vector((0,.12,-.46)),hover_approach,t)
        else:
            t=(f-climax)/(hit-climax)
            pos=M.bezier(hover_approach,hover_approach+Vector((.15,-.60,.62)),
                         receiver+Vector((-.16,.13,-.38)),receiver,t)
        turn=(min(f,climax)-release+max(0,f-climax)*motion_rate)*.29
        law.at(f,pos,Vector(r0)+Vector((.33*turn,.15*turn,turn)),"LINEAR")
    landing_grip=hold_upright(law,scene,k,"R",catch,None,(0,-.12,.075),A.rad((65,-10,13)))
    center=evaluated(scene,landing_grip,catch).translation
    ricochet=Vector((-.21,3.82,6.36))
    for f in range(hit+1,catch):
        t=(f-hit)/(catch-hit)
        pos=M.bezier(receiver,ricochet+Vector((.05,0,.88)),center+Vector((.09,-.19,1.21)),center,t)
        accelerated=max(0,f-climax-18)
        turn=(climax-release+(f-climax-accelerated)*motion_rate+accelerated)*.29
        rot=(Vector(r0)+Vector((.33*turn,.15*turn,turn))).lerp(Vector(A.rad((65,-10,13))),M.ease(t))
        law.at(f,pos,rot,"LINEAR")
    V.show(law.root,(line(7),line(20)))
    V.show(code,(line(2),line(7)))
    trail=empty("Book world-locked speed-line tracker",col)
    copy=trail.constraints.new("COPY_LOCATION")
    copy.target=law.root
    V.streaks(col,"Maroon textbook white flight trails",trail,((release,hit),),(0,.50,-.43),455,length=.82)
    law.root["climax_time_scale"]=motion_rate
    law.root["slow_motion_frames"]=(climax,climax+18)
    return law.root,code


def snow_fx(col,cast,line,lines,B,end,doors,remote):
    _,blue,glint=V.dome(col,B,end)
    snow,ice=V.storm(col,B,lines)
    V.frost_doors(doors,B,lines)
    cold=V.lobby_ice(col,B,lines)
    V.burst(col,"Spare shovel landing powder burst",B["shovel_land"],(1.49,4.85,LANDING),(snow,ice),71,
            radius=.72,length=19)
    for i,(x,y) in enumerate(((-5,-1.25),(0,-2.81),(5,-1.25),(-8,2.10),(8,2.1))):
        V.burst(col,"Heavy dome contact snow plume",B["dome_slam"],(x,y,.19),(snow,ice),127+i,radius=2.1,length=22)
    V.burst(col,"Dry frost knocked loose from the desk",B["desk_slam"],(DESK[0],DESK[1]-.21,LANDING+.921),
            (snow,ice),161,radius=.44,length=13)
    V.burst(col,"Falling icicle little chips",B["icicle_break"]+12,(-1.14,9.64,2.47),(cold,snow),185,radius=.37,length=15)
    sparks=color("Receiver copper spark","FD991A",rough=.36)
    V.burst(col,"Broken receiver sparks",B["receiver_hit"],DRONE_HOVER,(glint,blue,sparks),148,radius=1.34,length=19)
    rng=random.Random(114)
    chunks=[]
    for i in range(83):
        a,b=rng.uniform(0,math.tau),rng.uniform(0,1.4)
        chunks.append((9.10*math.cos(a)*math.cos(b),9.65*math.sin(a)*math.cos(b),8.75*math.sin(b)))
    V.burst(col,"Dome disintegrating luminous pixels",B["dome_clear"],(0,6.68,.04),
            (blue,ice,glint),255,radius=2.1,count=len(chunks),length=21,positions=chunks)
    V.streaks(col,"Mir's cold-open sprint lines",cast["Mir"]["Root"],((14,line(2)-4),),(0,1,.014),237,length=.62)
    hot=empty("Remote overheating smoke",col,(0.,.014,.19),remote)
    milk=mat("Soft translucent electric smoke",srgb("AFBEC4"),rough=.8,alpha=.25)
    for i in range(5):
        sphere("Curl of blue-gray remote smoke",col,.074,(.054*math.sin(i*1.6),.033*i,i*.085),
               milk,hot,scale=(.77+i*.14,.68+i*.17,.93),segs=12)
    V.show(hot,(B["remote_smoke"],line(10,.77)))

    def door_key(f,opening,interp="BEZIER"):
        for pivot,direction in doors:
            A.key(pivot,"rotation_euler",f,(0,0,math.radians(opening*direction)),interp)
    door_key(1,0,"CONSTANT")
    door_key(line(16),0)
    door_key(line(16)+16,1,"CONSTANT")


def expressions(cast,col,line,lines,B,end,audio):
    face=A.Faces(cast,end)
    ids={"Dean Vance":"Dean"}
    for row in lines:
        if not row["vo"]:
            who=ids.get(row["speaker"],row["speaker"])
            face.lipsync(who,str(audio/row["file"]),row["start"],1.10)
    for who,start,stop,eyes,mouth in (
        ("KC",1,end,6,7),("Mir",1,line(2)-1,5,5),("Mir",line(2),line(4)-1,6,4),
        ("Mir",line(4),B["warning"]-1,0,8),("Michael",line(5),line(7)-1,3,6),
        ("Mir",B["warning"],line(7)-1,5,5),("KC",B["warning"],line(7)-1,5,5),
        ("Chloe",line(7),line(8,.35),6,4),("Chloe",line(8,.36),line(9)-1,3,7),
        ("Mir",B["chloe_address"],line(9)-1,5,6),("KC",line(9,.49),line(10)-1,4,4),
        ("Mir",line(10),line(17)-1,3,6),("Mir",B["remote_smoke"],line(10,.72),5,5),
        ("Wayne",line(11),B["climax"],2,0),("KC",line(13),line(14)-1,4,4),
        ("Dean",line(15),end,4,4),("Mir",line(17),line(19)-1,5,5),
        ("Mir",line(19),B["shovel_slap"]-2,0,8),("Mir",B["shovel_slap"]-1,end,5,5),
    ):
        face.expr(who,start,stop,eyes,mouth)
    face.talk["Dean"]=[5 if value==2 else 0 for value in face.talk["Dean"]]
    face.finalize(seed=1205)
    for i in range(3):
        frame=B["robot_salute"]+8*i
        cast["Mir"].set_eyes(frame,1)
        cast["Mir"].set_eyes(frame+2,5)
    head=cast["Mir"]["Head"]
    marks=empty("Mir panic sweat face accent",col,parent=head)
    droplets=color("Panic sweat cartoon blue", "72CFE9", rough=.42)
    for i in range(2):
        sphere("Little sweat drop",col,.021,(.149+i*.016,-.126+i*.023,.219-i*.053),droplets,marks,
               scale=(.76,.62,1.57),segs=10)
    V.show(marks,(B["chloe_address"],line(9)))
