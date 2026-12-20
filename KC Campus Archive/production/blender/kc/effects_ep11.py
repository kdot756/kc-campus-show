"""Animate the physical prop exchanges and fountain effects."""

import math
import random

import bpy
from mathutils import Euler, Vector

from . import anim as A, blocking_ep11 as T, motion_ep09 as M, props_ep11 as P, rig, sets_ep11 as S
from .sets_ep04 import color
from .util import box, emit_mat, sphere

B = T.B


def pose(xyz, angles=(0,0,0)):
    return M.world_pose(xyz, Euler(A.rad(angles)).to_quaternion())


def interpolate(obj, frame, transform):
    M.rigid_pose(obj,frame,transform)
    M.set_span(obj,frame,frame,("location","rotation_quaternion"),False)


def move_in_hand(scene, obj, f0, f1, grip, world, picking_up):
    for f in range(f0,f1+1):
        hand = T.matrix(scene,obj.parent,f)
        u = M.ease((f-f0)/max(1,f1-f0))
        transfer = grip.lerp(hand.inverted() @ world, 1-u if picking_up else u)
        interpolate(obj,f,transfer)
    M.set_span(obj,f0,f1,("location","rotation_quaternion"))


def clipboard(scene,col,mir):
    down, up = B["board_down"], B["board_up"]
    arm = mir["ArmR"]
    early, surface, late = (P.board(col,name,parent) for name,parent in
                            (("Mir clipboard in hand",arm),("Mir clipboard on bench",None),
                             ("Mir retrieves same clipboard",arm)))
    carry = pose((-.085,-.178,-.465),(83,12,5))
    rest = pose(S.BOARD_REST,(0,0,-8))
    interpolate(early,B["plaza"],carry)
    interpolate(surface,down,rest)
    contact = Vector(S.BOARD_REST)
    T.aim_hand(scene,mir,"R",down,contact+Vector((-.132,.10,.04)),11)
    T.LOOK(mir,up-12,ArmR=(-74,22,0))
    T.aim_hand(scene,mir,"R",up,contact+Vector((-.135,-.04,.205)),12)
    T.aim_hand(scene,mir,"R",up+8,contact+Vector((-.32,-.24,.35)),7)
    T.LOOK(mir,up+17,ArmR=(-39,16,-5))
    T.LOOK(mir,up+35,ArmR=(-14,12,1))
    move_in_hand(scene,early,down-10,down,carry,rest,False)
    move_in_hand(scene,late,up,up+12,carry,rest,True)
    T.show(early,(B["plaza"],down))
    T.show(surface,(down,up))
    T.show(late,(up,T.END+1))


def contacts(scene,col,cast,cup):
    chloe,terry=(cast[k] for k in ("Chloe","Terry"))
    A.key(cup,"location",B["headphones"]-7,(-.202,-.006,.19))
    A.key(cup,"location",B["headphones"]+4,(-.228,.072,.143),"CONSTANT")
    A.key(cup,"rotation_euler",B["headphones"]-7,(0,0,0))
    A.key(cup,"rotation_euler",B["headphones"]+4,A.rad((15,18,-11)),"CONSTANT")
    both = [P.phone(col,person.name,person["ArmL"]) for person in (terry,chloe)]
    f=B["phones"]
    shoulder=[T.matrix(scene,a["ArmL"],f).translation for a in (terry,chloe)]
    mid=shoulder[0].lerp(shoulder[1],.5)+Vector((0,0,-.112))
    for i,(parent,phone) in enumerate(zip((terry,chloe),both)):
        side=-1 if i==0 else 1
        grip=pose((.043,-.118,-.526),(4,-4,11*side))
        exchange=pose(mid+Vector((0,.019*side,.013)),(0,2*side,4))
        T.aim_hand(scene,parent,"L",f,mid+Vector((0,.067*side,0)),11)
        T.LOOK(parent,f+14,duration=12,ArmL=(-16,-10,0))
        interpolate(phone,f-30,grip)
        move_in_hand(scene,phone,f-6,f,grip,exchange,False)
        move_in_hand(scene,phone,f+2,f+11,grip,exchange,True)
        T.show(phone,(f-27,f+17))
    # A two-frame pairing glint shows the point both phones reach.
    flash=emit_mat("Paired phone glint",rig.srgb("B4F3FD"),1.9)
    blip=sphere("Contact transfer glint",col,.048,mid+Vector((0,0,.092)),flash,segs=11)
    A.key(blip,"scale",f-1,(.25,.25,.25))
    A.key(blip,"scale",f+2,(1.1,1.1,1.1))
    A.key(blip,"scale",f+7,(.02,.02,.02))
    T.show(blip,(f-1,f+8))
    pick=B["bag"]
    floor_bag=P.bag(col,"Chloe backpack on bench")
    held=P.bag(col,"Chloe carries her backpack",chloe["ArmL"])
    rest=pose(S.BAG_REST,(0,0,12))
    hand=pose((.072,-.156,-.566),(-7,6,11))
    interpolate(floor_bag,B["plaza"],rest)
    T.aim_hand(scene,chloe,"L",pick,S.BAG_REST,10)
    T.LOOK(chloe,pick+18,ArmL=(-16,-10,7))
    move_in_hand(scene,held,pick,pick+13,hand,rest,True)
    T.show(floor_bag,(B["plaza"],pick))
    T.show(held,(pick,B["chloe_out"]))


def earpiece(scene,col,cast):
    terry,mir=(cast[k] for k in ("Terry","Mir"))
    a,b=B["ear_hand"],B["ear_on"]
    shared=(-1.215,2.735,1.107)
    old=P.bud(col,"Terry offers the blue earpiece",terry["ArmR"])
    new=P.bud(col,"Mir takes the blue earpiece",mir["ArmL"])
    mount=P.bud(col,"Wireless earbud worn by Mir",mir["Head"])
    near_terry=pose((-.050,-.164,-.549),(11,14,3))
    near_mir=pose((.030,-.161,-.547),(0,0,5))
    handover=pose(shared,(4,9,12))
    mounted_local=pose((.204,-.070,.151),(0,-15,-14))
    interpolate(mount,1,mounted_local)
    T.LOOK(terry,B["ear_out"],ArmR=(9,18,16),Head=(2,-4,17))
    T.aim_hand(scene,terry,"R",a,shared,21)
    T.aim_hand(scene,mir,"L",a,shared,13)
    T.LOOK(terry,a+13,ArmR=(-13,10,2),Head=(-2,-3,6))
    T.LOOK(mir,b-15,Head=(-9,9,-7),ArmL=(-73,-23,6))
    mount_world=T.matrix(scene,mir["Head"],b) @ mounted_local
    offset=Vector((.05,-.34,.17))
    T.aim_hand(scene,mir,"L",b,mount_world.translation+offset,8)
    T.LOOK(mir,b+11,duration=10,ArmL=(-11,-10,0),Head=(4,2,8))
    interpolate(old,B["ear_out"],near_terry)
    move_in_hand(scene,old,a-8,a,near_terry,handover,False)
    move_in_hand(scene,new,a,a+9,near_mir,handover,True)
    move_in_hand(scene,new,b-9,b,near_mir,mount_world,False)
    T.show(old,(B["ear_out"],a))
    T.show(new,(a,b))
    T.show(mount,(b,T.END+1))


def assist(scene,cast):
    mir,kc=(cast[k] for k in ("Mir","KC"))
    catch=B["grip"]
    for f,delta,span in ((catch,0.,10),(catch+9,.02,9)):
        left=T.matrix(scene,mir["ArmL"],f).translation
        right=T.matrix(scene,kc["ArmL"],f).translation
        contact=left.lerp(right,.49)+Vector((-.015,0.,max(.015,delta)))
        T.aim_hand(scene,mir,"L",f,contact+Vector((.054,-.057,.070)),span)
        T.aim_hand(scene,kc,"L",f,contact+Vector((-.053,.057,-.047)),span)
    T.LOOK(mir,catch+23,duration=13,ArmL=(-18,-15,0))
    T.LOOK(kc,catch+21,duration=11,ArmL=(-18,-14,0))


def soaked():
    names=("Mir_Pants","Mir_Jacket","Mir_Trim","Mir_Shirt","Mir_Shoe")
    for name in names:
        material=bpy.data.materials.get(name)
        if not material:
            continue
        nodes,links=material.node_tree.nodes,material.node_tree.links
        surface=nodes.get("Principled BSDF").inputs["Base Color"]
        multiplier=nodes.new("ShaderNodeMixRGB")
        multiplier.label="Soaked fabric"
        multiplier.blend_type="MULTIPLY"
        if surface.is_linked:
            links.new(surface.links[0].from_socket,multiplier.inputs[1])
        else:
            multiplier.inputs[1].default_value=surface.default_value
        multiplier.inputs[2].default_value=(.46,.57,.72,1.)
        links.new(multiplier.outputs[0],surface)
        factor=multiplier.inputs[0]
        for f,level in ((1,0.),(B["cold_splash"]-2,0.),(B["cold_splash"]+8,1.),
                        (B["rewind"]+7,1.),(B["plaza"]-1,0.),(B["splash"]-1,0.),(B["splash"]+13,1.)):
            factor.default_value=level
            factor.keyframe_insert("default_value",frame=f)


def spray(col,materials,tones):
    rng=random.Random(2591)
    base=Vector((*T.POOL_SEAT,S.WATER_Z+.01))
    for hit,last,n in ((B["cold_splash"],B["plaza"],22),(B["splash"],B["splash"]+72,42)):
        for i in range(n):
            f0=hit+i%5
            end=min(last,f0+rng.randint(19,40))
            if hit==B["cold_splash"]:
                end=min(end,B["plaza"]-1)
            width=rng.uniform(.038,.104)
            cube=box("Square fountain splash droplet",col,(width,width*.84,width*.95),material=materials[i%2],bevel=.012)
            angle=rng.uniform(0,math.tau)
            speed=rng.uniform(.50,2.70)
            peak=rng.uniform(.20,1.08)
            offset=Vector((math.cos(angle),math.sin(angle),0.))
            for tick in range(f0,end+1,3):
                u=(tick-f0)/max(1,end-f0)
                position=base+offset*(.18+speed*u)
                position.z+=4*peak*u*(1-u)
                if u>.78:
                    position.z-=.16*M.ease((u-.78)/.22)
                M.linear_keys(cube,tick,location=position,rotation_euler=(2.1*u,2.8*u,angle+1.2*u))
                size=min(1.,.50+4*u, .07+5*(1-u))
                M.linear_keys(cube,tick,scale=(size,size,size))
            M.set_span(cube,f0,end,("location","rotation_euler","scale"))
            T.show(cube,(f0,end))
        rim=rig.torus("Water impact ripple",col,.53,.014,(*S.POOL,S.WATER_Z+.014),materials[1],None,seg=42,rseg=5)
        A.key(rim,"scale",hit,(.22,.22,.90),"LINEAR")
        A.key(rim,"scale",hit+24,(2.23,2.23,.46),"LINEAR")
        A.key(rim,"scale",hit+39,(2.90,2.90,.02))
        T.show(rim,(hit,min(last,hit+38)))

    page=box("Flyer under Mir's shoe",col,(.243,.317,.007),S.FLYER,tones[0],bevel=.002,rot=(0,0,.18))
    for cue,last in ((B["cold_slip"],B["freeze"]),(B["slip"],B["splash"]+17)):
        for i in range(8):
            flyer=box("Loose folding table flyer",col,(.218,.280,.006),material=tones[i%len(tones)],bevel=.001)
            first=cue+i
            end=first+37+i
            start=Vector((S.TABLE[0]-.48+.13*i,S.TABLE[1]-.071,.878+.005*i))
            final=Vector((1.15+rng.uniform(-1.92,1.3),4.12+rng.uniform(-.81,1.52),.018))
            crest=start.lerp(final,.61)+Vector((-.11,.13,.63+rng.random()*.38))
            A.key(flyer,"location",first,start)
            A.key(flyer,"location",first+16,crest)
            A.key(flyer,"location",end,final,"CONSTANT")
            A.key(flyer,"rotation_euler",first,(0,0,.14+.05*i))
            A.key(flyer,"rotation_euler",first+17,(1.4+1.1*i,.90,1.2))
            A.key(flyer,"rotation_euler",end,(0,0,.98-.19*i),"CONSTANT")
            window=(first,B["plaza"]) if cue==B["cold_slip"] else (first,T.END+1)
            T.show(flyer,window)
    return page


def sweat_and_drips(scene,col,mir,water):
    aqua=color("Mir light blue sweat", "83CDF0",rough=.36)
    for first,last in ((T.line(4,.39),T.line(5)),(B["recognize"]+5,T.line(21))):
        for i,(x,y,z) in enumerate(((-.136,-.15,.31),(.153,-.135,.319),(-.164,-.124,.278))):
            ob=sphere("Animated forehead sweat",col,.025,(x,y,z),aqua,mir["Head"],(.65,.55,1.37),10)
            start=first+4*i
            for f in range(start,last,32):
                A.key(ob,"location",f,(x,y,z),"LINEAR")
                A.key(ob,"location",f+21,(x*1.05,y-.015,z-.119),"LINEAR")
            T.show(ob,(start,last))
    for i in range(15):
        f=B["splash"]+24+23*i
        if f>T.END-12:
            break
        shoulder=T.matrix(scene,mir["Torso"],f) @ Vector((.289 if i%2 else -.298,-.103,.49))
        ob=box("Water falling from Mir's soaked cuff",col,(.046,.033,.073),shoulder,water,bevel=.009)
        A.key(ob,"location",f,shoulder)
        A.key(ob,"location",f+16,(shoulder.x+.07*(-1)**i,shoulder.y-.05,max(.02,shoulder.z-.66)))
        A.key(ob,"scale",f+16,(.02,.02,.02))
        T.show(ob,(f,f+17))


def stage(scene,col,cast,cup,water,tones):
    clipboard(scene,col,cast["Mir"])
    contacts(scene,col,cast,cup)
    earpiece(scene,col,cast)
    assist(scene,cast)
    notebook=P.notebook(col,cast["Maya"])
    T.show(notebook,(1,B["plaza"]),(B["maya_in"],B["maya_out"]))
    soaked()
    spray(col,water,tones)
    sweat_and_drips(scene,col,cast["Mir"],water[1])
