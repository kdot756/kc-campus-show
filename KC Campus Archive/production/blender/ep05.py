"""Build the timed Episode 5 Blender scene from the finished Adam dialogue."""
import json
import math
import sys
import traceback
from pathlib import Path

import bpy
from mathutils import Euler, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
AUD = ROOT / "Audio" / "EP05"
sys.path.insert(0, str(HERE))

from kc import anim as A, fx_ep05 as FX, props, props_ep03, props_ep05 as P, rig, sets, sets_ep05 as S
from kc.anim import hide, key, place, pose, pose_to, turn, walk
from kc.sets_ep04 import color
from kc.util import box, coll, empty, face_material

T = A.t2f
MIX = json.loads((AUD / "timeline.json").read_text(encoding="utf-8"))
LINES = {int(line["id"][1:]):line for line in MIX["lines"]}
B = {name:T(sec) for name,sec in MIX["beats"].items()}
END = round(MIX["duration"]*30)


def line(n, progress=0.0):
    entry=LINES[n]
    return T(entry["start"]+progress*(entry["end"]-entry["start"]))


def move(ob, frame, loc, rotation=None, mode='BEZIER'):
    key(ob,"location",frame,loc,mode)
    if rotation is not None:
        key(ob,"rotation_euler",frame,A.rad(rotation),mode)


def rotate(ob, frame, rotation, mode='BEZIER'):
    key(ob,"rotation_euler",frame,A.rad(rotation),mode)


def hide_until(ob, start, end=None):
    hide(ob,1,True)
    hide(ob,start,False)
    if end is not None:
        hide(ob,end,True)


def gesture(a, start, peak, end, **parts):
    pose_to(a, peak, dur=max(2,peak-start), **parts)
    pose_to(a, end, dur=min(10,max(2,end-peak)))


def grip_reach(scene, a, side, frame, target, attached=(0,-0.02,-0.55)):
    """Aim one rigid R6 arm at a prop contact point from its evaluated shoulder."""
    scene.frame_set(frame)
    arm=a["Arm"+side]
    desired=arm.parent.matrix_world.inverted() @ Vector(target) - arm.location
    angle=Vector(attached).rotation_difference(desired).to_euler('XYZ')
    key(arm,"rotation_euler",frame,angle,'BEZIER')


def attach(prop, socket, xyz, angles=(0,0,0)):
    prop.parent=socket
    prop.location=xyz
    prop.rotation_euler=A.rad(angles)
    return prop


def hold_pose_then_reach(scene, a, side, start, end, position, attached=(0,-0.02,-0.55)):
    arm=a["Arm"+side]
    key(arm,"rotation_euler",start,A.cur(arm,"rotation_euler",start))
    grip_reach(scene,a,side,end,position,attached)


def cframe(scene, frame, ob):
    scene.frame_set(frame)
    return ob.matrix_world.copy()


def animate_vending(scene, snack, boss, lamps):
    core, face=snack["core"],boss["face"]
    wake, stand, unplug, down = (B[name] for name in ("zap","stand","unplug","down"))
    start_boss = 1
    rewind=B["rewind"]
    # The cabinet itself changes height and attitude. The other parts extend
    # from inside the shell and fold back with the same pivots.
    core_states=[
        (start_boss,(0,-0.13,0.72),(1.13,)*3,(0,0,0),'BEZIER'),
        (B["cold_launch"]-3,(0,-0.12,0.72),(1.13,)*3,(-5,0,0),'BEZIER'),
        (B["cold_launch"]+4,(0,-0.21,0.74),(1.13,)*3,(4,0,-1),'BEZIER'),
        (rewind-1,(0,-0.13,0.72),(1.13,)*3,(0,0,0),'CONSTANT'),
        (rewind,(0,0,0),(1.0,)*3,(0,0,0),'CONSTANT'),
        (wake,(0,0,0),(1.0,)*3,(0,0,0),'BEZIER'),
        (wake+8,(0,0.019,0.027),(1.0,)*3,(2,-2,0),'BEZIER'),
        (wake+20,(0,-0.033,0.21),(1.03,1.03,1.07),(-5,3,0),'BEZIER'),
        (stand-9,(0,-0.11,0.51),(1.08,1.08,1.13),(2,-4,-1),'BEZIER'),
        (stand,(0,-0.13,0.72),(1.13,)*3,(0,0,0),'BEZIER'),
        (stand+7,(0,-0.13,0.68),(1.13,)*3,(1,0,0),'BEZIER'),
    ]
    for at in (B["launch"],B["roof_launch"]):
        core_states += [
            (at-13,(0,-0.13,0.71),(1.13,)*3,(0,0,0),'BEZIER'),
            (at-4,(0,-0.081,0.735),(1.13,)*3,(-9,0,0),'BEZIER'),
            (at+3,(0,-0.19,0.70),(1.13,)*3,(4,-1,0),'BEZIER'),
            (at+15,(0,-0.13,0.72),(1.13,)*3,(0,0,0),'BEZIER'),
        ]
    core_states += [
        (unplug-8,(0,-0.13,0.72),(1.13,)*3,(0,0,0),'BEZIER'),
        (unplug+5,(0,-0.15,0.70),(1.13,)*3,(-2,-5,-1),'BEZIER'),
        (unplug+15,(0,-0.07,0.47),(1.09,1.09,1.09),(3,3,0),'BEZIER'),
        (down-9,(0,0.012,0.12),(1.025,1.025,1.025),(-3,-1,0),'BEZIER'),
        (down,(0,0,0),(1.0,)*3,(0,0,0),'CONSTANT'),
    ]
    for frame,loc,scale,angle,interp in core_states:
        move(core,frame,loc,angle,interp)
        key(core,"scale",frame,scale,interp)

    hide(snack["marquee"],1,True)
    hide(snack["marquee"],rewind,False)
    hide(snack["marquee"],wake+16,True)
    hide(snack["marquee"],down,False)
    hide(face,1,False)
    hide(face,rewind,True)
    hide(face,wake+16,False)
    hide(face,unplug+4,True)

    for side in (-1,1):
        sh,el,feet=(boss[label][side] for label in ("shoulders","elbows","legs"))
        for pivot in (sh,feet):
            hide(pivot,1,False)
            hide(pivot,rewind,True)
            hide(pivot,wake+5,False)
            hide(pivot,down-2,True)
        for f, scale, s, e in (
            (1,1,(-30,side*-9,0),(-19,side*7,0)),
            (rewind-1,1,(-18,side*-9,0),(-4,side*5,0)),
            (rewind,0.12,(0,side*53,0),(0,0,0)),
            (wake+6,0.12,(0,side*53,0),(0,0,0)),
            (stand-12,0.77,(-25,side*13,0),(-11,side*9,0)),
            (stand,1.0,(-18,side*-12,0),(-11,side*2,0)),
            (unplug+9,1.0,(6,side*-14,0),(-14,side*18,0)),
            (down-2,0.10,(0,side*51,0),(0,0,0)),
        ):
            key(sh,"scale",f,(scale,)*3,'BEZIER' if f != rewind-1 else 'CONSTANT')
            key(feet,"scale",f,(max(scale,0.5),max(scale,0.5),scale))
            rotate(sh,f,s)
            rotate(el,f,e)
        for launch in (B["cold_launch"],B["launch"],B["roof_launch"]):
            for offset,ta,tb in ((-8,-27,-23),(3,1,-5),(16,-11,-10)):
                rotate(sh,max(2,launch+offset),(ta,side*-12,side*3))
                rotate(el,max(2,launch+offset),(tb,side*4,0))
        for f in range(stand+24,unplug-25,13):
            if any(a-14 <= f <= a+18 for a in (B["launch"],B["roof_launch"])):
                continue
            v=(f-stand)/30
            rotate(sh,f,(-16+11*math.sin(v*3.77+side),side*(-10+7*math.cos(3*v)),side*3))
            rotate(el,f,(-14+8*math.sin(4.1*v+side),side*3,0))

    cool, hot, zap = lamps["overhead"], lamps["red"], lamps["zap"]
    for f,e in ((1,61),(rewind-1,61),(rewind,0),(wake,0),(wake+19,41),(stand,72),
                (unplug-2,69),(unplug+4,27),(unplug+11,0)):
        A.light_key(hot,f,e,'CONSTANT' if f==rewind-1 else 'BEZIER')
    for f,e in ((1,182),(rewind-1,182),(rewind,230),(wake-3,230),(wake+4,112),
                (stand,182),(unplug,182),(down+10,230)):
        A.light_key(cool,f,e,'CONSTANT' if f==rewind-1 else 'BEZIER')
    for f,e in ((1,0),(wake-1,0),(wake+2,92),(wake+7,24),(wake+17,0),(unplug-1,0),
                (unplug+1,54),(unplug+6,13),(unplug+11,0)):
        A.light_key(zap,f,e)
    glow=snack["neutral"].node_tree.nodes["Emission"]
    for f,amount in ((1,1.65),(unplug-1,1.65),(unplug+5,0.025)):
        glow.inputs["Strength"].default_value=amount
        glow.inputs["Strength"].keyframe_insert("default_value",frame=f)


def animate_people(sc, cast):
    kc,mir,mi,way,dean = (cast[name] for name in ("KC","Mir","Michael","Wayne","Dean"))
    for who,state in {
        "KC":(-1.77,-1.06,16), "Mir":(0.055,0.24,179), "Michael":(-3.76,-0.09,16),
        "Wayne":(-4.69,-2.39,90), "Dean":(11.40,S.HALL_Y,-94),
    }.items():
        place(cast[who],1,*state)
        pose(cast[who],1)
    hide_until(mir["Root"],B["rewind"])
    hide_until(mi["Root"],B["rewind"])
    hide_until(way["Root"],line(11)-15)
    hide_until(dean["Root"],line(14)-7)

    # Cold-open duck. It returns to neutral when the rewind cuts to the setup.
    pose(kc,1,"lean_back",Head=(-11,0,16),ArmR=(-15,9,0),ArmL=(-20,-8,0))
    pose_to(kc,B["cold_launch"]+8,dur=7,Torso=(35,0,-11),Head=(-21,0,9),ArmR=(-35,16,7))
    pose_to(kc,B["cold_hit"]+15,dur=9,Torso=(8,0,0),Head=(5,0,12))
    pose(kc,B["rewind"],"neutral")
    gesture(kc,line(2)+7,line(2,0.54),line(2,0.93),Head=(-5,0,15),ArmL=(-18,-8,0))

    # Payment: Mir turns towards us on the joke, then turns back for the insert.
    turn(mir,B["bill_in"]+4,line(3)-3,179,351)
    gesture(mir,line(3)-2,line(3,0.43),line(3,0.91),ArmR=(-53,11,0),Head=(3,0,-9))
    turn(mir,line(5,0.45),B["clip_in"]-4,351,179)
    mir_escape0=B["clip_in"]+3
    mir_escape1=line(6,0.54)
    mir_shelter=(2.64,0.12)
    walk(mir,mir_escape0,mir_escape1,(0.055,0.24),(1.28,-0.46),cycle=14,swing=27)
    exit_yaw=walk(mir,mir_escape1+4,line(6,0.96),(1.28,-0.46), mir_shelter,cycle=13,swing=29)
    turn(mir,line(6,0.96)+3,B["zap"]+3,exit_yaw,-20)
    gesture(mir,line(9)-5,line(9,0.46),line(9,0.98),ArmL=(-43,-11,0),Torso=(-6,0,0),Head=(0,0,-9))
    gesture(mir,line(15)-5,line(15,0.32),line(15,1)+7,ArmL=(-64,5,-11),Head=(15,0,5))

    pose_to(mi,line(4)+4,dur=8,ArmR=(-52,-13,-9),Head=(11,0,6))
    pose_to(mi,line(4,0.50),dur=9,ArmR=(-51,-13,-9),ArmL=(-34,-15,0),Head=(4,0,10))
    pose_to(mi,line(5)-2,dur=8,ArmR=(-52,-13,-9),Head=(0,0,9))
    pose_to(mi,line(6,0.25),dur=7,Torso=(6,0,0),ArmR=(-57,-7,-8),ArmL=(-41,-19,0),Head=(-5,0,12))
    pose_to(mi,line(6,0.86),dur=11,ArmR=(-45,-4,0),Head=(0,0,7))
    pose_to(mi,B["stand"]+6,"lean_back",dur=9,ArmR=(-47,6,0),ArmL=(-18,-7,0),Head=(-18,0,8))

    gesture(kc,line(8)-5,line(8,0.53),line(8,1)+4,ArmL=(-68,-15,5),Head=(-16,0,13))
    pose_to(kc,B["roof_launch"]+9,dur=10,Torso=(29,0,-14),Head=(-14,0,12),ArmL=(-30,-16,0))
    pose_to(kc,B["roof_hit"]+10,dur=10,Head=(-11,0,9))
    gesture(kc,line(16)-4,line(16,0.37),line(16,0.64),Torso=(16,0,0),ArmR=(-38,11,0),Head=(2,0,5))

    way_start=line(11)-15
    wy=walk(way,way_start+1,line(11,0.34),(-4.69,-2.39),(-3.23,-2.48),cycle=19,swing=24)
    turn(way,line(11,0.34)+3,line(11,0.53),wy,31)
    for start,hit,end in ((line(11,0.48),line(11,0.64),line(11,0.95)),(line(13)-4,line(13,0.48),line(13,1)+6)):
        gesture(way,start,hit,end,ArmL=(-41,-18,6),Head=(-4,0,12))
    walk(way,line(13,1)+3,line(14,0.38),(-3.23,-2.48),(-4.69,-2.48),cycle=16,swing=22)
    hide(way["Root"],line(14,0.29),True)

    # KC takes the open lane to the left of the boss and rounds the cabinet.
    r0=line(16,0.65)
    r1=line(16,1)+13
    r2=r1+36
    r3=line(17,0.22)
    walk(kc,r0,r1,(-1.77,-1.06),(-2.35,-0.13),cycle=14,swing=30)
    walk(kc,r1+1,r2,(-2.35,-0.13),(-2.36,2.56),cycle=14,swing=32)
    yaw=walk(kc,r2+1,r3,(-2.36,2.55),(-1.37,2.57),cycle=14,swing=28)
    turn(kc,r3+3,r3+10,yaw,178)
    pose_to(kc,B["grab"]-7,dur=8,Torso=(3,0,0),Head=(9,0,-5))
    pose_to(kc,B["unplug"]+11,dur=8,Torso=(-11,0,0),ArmR=(-22,24,0),Head=(8,0,0))
    pose_to(kc,B["down"]+4,dur=10,Torso=(5,0,0),ArmR=(-29,6,0))
    turn(kc,B["down"]+9,line(18)-6,178,33)
    gesture(kc,line(19)-5,line(19,0.39),line(19,1)+5,ArmL=(-32,-18,0),Head=(0,0,15))
    walk(kc,line(21,0.73),END-2,(-1.37,2.57),(-3.18,2.50),cycle=18,swing=22)

    # Dean's walk starts in the main hall. The same open passage is used in
    # the reveal, so the camera can cut back to the alcove mid-approach.
    d1=line(14,0.85)
    walk(dean,line(14)-5,d1,(11.40,S.HALL_Y),(8.0,S.HALL_Y),cycle=16,swing=20,z=0)
    walk(dean,line(18)-56,line(18)-16,(8.0,S.HALL_Y),(2.64,S.HALL_Y),cycle=14,swing=22)
    turn(dean,line(18)-16,line(18)-5,-90,-13)
    pose_to(dean,line(18,0.40),dur=8,ArmL=(-34,-21,0),Head=(-21,0,4),Torso=(-5,0,0))
    pose_to(dean,line(18,0.88),dur=12,Head=(-8,0,-12),ArmR=(-22,12,0))
    pose_to(dean,line(19,0.72),dur=8,Head=(1,0,-21))
    return (r0,r1,r2,r3), mir_shelter


def animate_small_props(sc, collection, snack, cast, mir_shelter):
    mir,mi = cast["Mir"],cast["Michael"]
    reader, coin, tray = (snack["slots"][p] for p in ("BillReader","CoinSlot","CoinReturn"))
    first_contact, last_contact = B["bill_in"],B["dollar_again"]
    grip = (0,-0.052,-0.595)
    letter_offset=(0,-0.032,-0.045)
    hand_bill=attach(P.bill(collection),mir.hand("R"),letter_offset,(18,0,4))
    tray_bill=P.bill(collection)
    hide(hand_bill,1,True)
    hide(hand_bill,B["rewind"],False)
    hide(hand_bill,first_contact,True)
    hide(hand_bill,B["dollar_pickup"],False)
    hide(hand_bill,last_contact,True)
    hide(tray_bill,1,True)
    def insert_bill(f, length, goes_dark):
        point=cframe(sc,f,reader).translation
        hold_pose_then_reach(sc,mir,"R",f-13,f,point+Vector((-0.010,-0.059,0)),grip)
        world=cframe(sc,f,mir.hand("R")) @ hand_bill.matrix_basis
        hide(tray_bill,f,False)
        key(tray_bill,"location",f,world.translation,'BEZIER')
        key(tray_bill,"rotation_euler",f,world.to_euler(),'BEZIER')
        move(tray_bill,f+length,point+Vector((0,0.085 if goes_dark else -0.024,0)),(0,0,0),'CONSTANT')
        key(tray_bill,"scale",f,(1,1,1),'CONSTANT' if not goes_dark else 'LINEAR')
        key(tray_bill,"scale",f+length,(1,0.18,0.42) if goes_dark else (1,1,1),'CONSTANT')
        if goes_dark:
            hide(tray_bill,f+length+1,True)
        pose_to(mir,f+12,dur=8,Head=(7,0,0))

    insert_bill(first_contact,10,True)

    clip = attach(P.paperclip(collection),mir.hand("R"),(0,-0.10,-0.066),(0,0,15))
    clip_at=P.paperclip(collection)
    clip_at.name="SetPaperclipInSlot"
    clip_in=B["clip_in"]
    hide_until(clip,line(3,0.63),clip_in)
    hide_until(clip_at,clip_in,B["zap"]+20)
    clip_slot=cframe(sc,clip_in,coin).translation
    hold_pose_then_reach(sc,mir,"R",clip_in-10,clip_in,clip_slot+Vector((0.02,-0.086,0.011)),(0,-0.12,-0.616))
    world=cframe(sc,clip_in,mir.hand("R")) @ clip.matrix_basis
    key(clip_at,"location",clip_in,world.translation)
    key(clip_at,"rotation_euler",clip_in,world.to_euler())
    move(clip_at,clip_in+3,clip_slot+Vector((0.018,-0.028,-0.009)),(70,0,9),'CONSTANT')

    # Michael carries exactly one binder; the right cover and its pages share a hinge.
    book = props_ep03.code_book(collection,"MichaelCodeBook",mi.hand("R"),(0.071,-0.103,-0.056))
    book.rotation_euler.x=0.91
    hinge=empty("MichaelBinderHinge",collection,(0,0,0),book)
    for child in tuple(book.children):
        if child.name.startswith(("MichaelCodeBook_Cover1","MichaelCodeBook_Pages1","MichaelCodeBook_PageEdge1","MichaelCodeBook_Tab")):
            child.parent=hinge
    for fr,angle in ((1,-177),(line(4)-8,-177),(line(4,0.35),0),(line(6,0.35),0),(line(6,0.49),-177)):
        rotate(hinge,fr,(0,angle,0))

    phone=props.smartphone(collection,"MirPhone",mir.hand("L"),(0.015,-0.046,-0.052),A.rad((97,-7,0)))
    hide_until(phone,line(15)+1,line(15,1)+10)
    restart=line(19,0.19)
    move_end=B["dollar_pickup"]-9
    final=(0.058,0.255)
    m_yaw=walk(mir,restart,move_end,mir_shelter,final,cycle=15,swing=27)
    turn(mir,move_end+2,move_end+8,m_yaw,181)
    return_pos=cframe(sc, B["dollar_return"],tray).translation
    f=B["dollar_return"]
    move(tray_bill,f,return_pos+Vector((0,0.037,-0.059)),(63,0,5))
    move(tray_bill,f+9,return_pos+Vector((0,-0.061,-0.033)),(63,0,4),'CONSTANT')
    key(tray_bill,"scale",f,(1,1,1),'CONSTANT')
    hide(tray_bill,f,False)
    hide(tray_bill,B["dollar_pickup"],True)
    pick=B["dollar_pickup"]
    pose_to(mir,pick-5,dur=8,Torso=(27,0,0),Head=(4,0,-6))
    hold_pose_then_reach(sc,mir,"R",pick-9,pick,return_pos+Vector((-0.02,-0.10,-0.04)),grip)
    world=cframe(sc,pick,mir.hand("R")) @ hand_bill.matrix_basis
    key(tray_bill,"location",pick,world.translation)
    key(tray_bill,"rotation_euler",pick,world.to_euler())
    pose_to(mir,pick+18,dur=13,Torso=(0,0,0),ArmR=(-62,-12,10),Head=(0,0,-8))
    turn(mir,pick+12,pick+25,181,116)
    turn(mir,last_contact-20,last_contact-10,116,179)
    showing=pick+27
    palm=cframe(sc,showing,mir.hand("R"))
    facing=A.face_toward(palm.translation.x,palm.translation.y,1.67,0.94)
    world_rot=Euler(A.rad((0,0,facing))).to_quaternion()
    local_rot=(palm.to_quaternion().inverted() @ world_rot).to_euler()
    original=A.rad((18,0,4))
    key(hand_bill,"rotation_euler",1,original,'CONSTANT')
    key(hand_bill,"rotation_euler",pick+11,original)
    key(hand_bill,"rotation_euler",showing,local_rot)
    key(hand_bill,"rotation_euler",last_contact-20,local_rot)
    key(hand_bill,"rotation_euler",last_contact-6,original,'CONSTANT')
    insert_bill(last_contact,9,False)


def animate_power(sc, fx, snack, kc):
    wall=Vector((-0.905,S.BACK-0.357,0.990))
    plug,cable=P.power(fx,wall)
    grab,unplug,down = (B[k] for k in ("grab","unplug","down"))
    # Switch to the hand-mounted plug at the pull. The cable follows the
    # active plug housing until KC lets go.
    hand=kc.hand("R")
    hold_pose_then_reach(sc,kc,"R",grab-12,grab,wall+Vector((-0.007,-0.061,-0.028)),(0,-0.04,-0.583))
    hold_pose_then_reach(sc,kc,"R",grab+2,unplug,wall+Vector((-0.070,-0.246,-0.27)),(0,-0.04,-0.571))
    move(plug,1,wall,(0,0,0),'CONSTANT')
    move(plug,grab,wall,(0,0,0),'BEZIER')
    move(plug,unplug,wall+Vector((-0.076,-0.229,-0.229)),(23,0,10),'LINEAR')
    held=empty("SnackPlugInKCsHand",fx,(0,0,0),hand)
    for mesh in plug.children:
        child=mesh.copy()
        fx.objects.link(child)
        child.parent=held
    sc.frame_set(unplug)
    held.matrix_world=plug.matrix_world.copy()
    drop=down+4
    floor=Vector((-1.13,2.39,0.090))
    resting=cframe(sc,drop,hand) @ held.matrix_basis
    key(plug,"location",drop,resting.translation)
    key(plug,"rotation_euler",drop,resting.to_euler())
    move(plug,drop+9,floor,(5,0,141),'CONSTANT')
    hide_until(held,unplug,drop)
    hide(plug,1,False)
    hide(plug,unplug,True)
    hide(plug,drop,False)
    data=cable.data
    points=data.splines[0].points
    for f in sorted({1,B["rewind"],B["zap"],B["stand"],grab,unplug,drop+9,
                     *range(B["zap"]-3,B["stand"]+12,2),*range(grab,drop+11,2)}):
        sc.frame_set(f)
        anchor=snack["dock"].matrix_world.translation.copy()
        end=(held if unplug <= f < drop else plug).matrix_world.translation.copy()
        # Floor run behind the chassis with slack between the two sides.
        track=[
            anchor, anchor+Vector((-0.18,0.15,-0.094)), (-0.81,2.05,0.095),
            (-1.13,2.17,0.033), (-1.27,2.28,0.031), (-1.22,2.48,0.048),
            end.lerp(Vector((-1.28,2.61,0.11)),0.46),end.lerp(Vector((-1.18,2.75,0.19)),0.18),end,
        ]
        for i,(p,xyz) in enumerate(zip(points,track)):
            p.co=(*xyz,1.0)
            data.keyframe_insert(f"splines[0].points[{i}].co",frame=f)
    FX.sparks(fx,"PowerPullSparks",unplug,wall,duration=15)


def set_faces(cast, end):
    dean=cast["Dean"]
    textures=HERE / "tex" / "faces"
    mouths=[str(textures/(f"mouth_ep05_dean_{i}.png" if i in (1,2) else f"mouth_{i}.png")) for i in range(9)]
    mat=face_material("EP05DeanAngryMouth",mouths)
    bpy.data.objects["Dean_FaceMouth"].data.materials[0]=mat
    dean.p["MouthMat"]=mat
    faces=A.Faces(cast,end)
    for n,entry in LINES.items():
        filename=entry["file"]
        if "_VO" not in filename:
            who=Path(filename).stem.split("_")[1]
            faces.lipsync("Dean" if who=="DeanVance" else who,str(AUD/filename),entry["start"])
    faces.expr("KC",1,B["rewind"]-1,eyes=5,mouth=5)
    faces.expr("Mir",line(3)-5,line(5,0.69),eyes=4,mouth=8)
    faces.expr("Mir",line(5,0.15),line(5,0.59),eyes=2,mouth=8)
    faces.expr("Michael",line(4),line(4,1)+8,eyes=3,mouth=7)
    faces.expr("Michael",line(6)-6,line(6,1)+19,eyes=4,mouth=4)
    faces.expr("KC",B["zap"],line(9),eyes=5,mouth=5)
    faces.expr("Mir",B["stand"],line(10),eyes=5,mouth=6)
    faces.expr("Wayne",line(11),line(13,1)+8,eyes=0,mouth=8)
    faces.expr("KC",line(12),line(13),eyes=3,mouth=4)
    faces.expr("KC",line(16),B["unplug"]+8,eyes=4,mouth=7)
    faces.expr("Dean",line(14)-8,END,eyes=4,mouth=4)
    faces.expr("Mir",line(20),END,eyes=2,mouth=8)
    faces.expr("KC",line(21),END,eyes=6,mouth=7)
    faces.finalize()


def make_cameras(sc,routes):
    data=bpy.data.cameras.new("Episode 05 camera")
    data.sensor_fit='VERTICAL'
    data.sensor_height=32
    data.clip_start=0.065
    ob=bpy.data.objects.new("Episode 05 camera",data)
    sc.collection.objects.link(ob)
    sc.camera=ob
    camera=A.Camera(ob)
    r0,r1,r2,r3=routes
    # Every push stays modest at chest or eye level when a person is speaking.
    # Each tuple gives the first frame, camera, aim, lens and optional checked face.
    shots=[
      (1,(-1.35,-3.52,1.82),(-0.77,0.94,1.39),19,None),
      (T(0.60),(-2.61,-3.40,1.86),(-1.94,-0.14,1.10),18,None),
      (B["cold_hit"]-4,(-3.21,-2.79,1.60),(-5.47,-1.73,1.17),24,None),
      (T(1.88),(-1.18,-3.45,1.71),(-0.77,0.94,1.55),19,None),
      (B["rewind"],(1.62,1.04,1.57),(0.30,0.47,1.17),24,None),
      (B["bill_in"]-12,(1.27,0.88,1.44),(0.53,0.80,1.06),22,None),
      (line(3)-4,(0.42,-1.28,1.49),(0.04,0.36,1.11),29,"Mir"),
      (line(3,0.69),(0.65,-1.09,1.60),(0.10,0.34,1.12),25,"Mir"),
      (line(4)-2,(-3.58,-2.02,1.59),(-3.74,-0.09,1.10),31,"Michael"),
      (line(4,0.69),(-3.16,-1.64,1.54),(-3.74,-0.07,1.14),28,"Michael"),
      (line(5)-2,(0.59,-1.26,1.53),(0.06,0.31,1.18),29,None),
      (B["clip_in"]-10,(1.30,0.87,1.32),(0.56,0.82,0.959),24,None),
      (line(6)-3,(-3.38,-1.97,1.61),(-3.75,-0.09,1.14),33,"Michael"),
      (B["zap"]-7,(0.92,-0.19,1.39),(0.51,0.84,0.97),31,None),
      (B["zap"]+11,(-0.22,-3.28,1.76),(0.04,1.07,1.36),24,None),
      (line(7,0.77),(-0.77,-3.38,1.86),(0.02,1.19,1.57),25,None),
      (line(8)-4,(-1.04,-2.76,1.51),(-1.78,-1.05,1.09),29,"KC"),
      (line(9)-3,(2.83,-1.75,1.52),(2.60,0.18,1.10),28,"Mir"),
      (line(10)-3,(0.66,-1.68,1.54),(-0.10,0.83,1.15),27,None),
      (B["launch"]-3,(-0.33,-3.27,1.74),(0.25,1.06,1.49),23,None),
      (B["locker_hit"]-4,(3.53,-1.87,1.61),(4.87,0.91,1.19),26,None),
      (line(11)-5,(-1.66,-3.47,1.52),(-3.59,-2.46,1.05),24,None),
      (line(11,0.32),(-1.94,-3.55,1.59),(-3.22,-2.49,1.12),24,None),
      (line(11,0.59),(0.29,-0.88,1.88),(-0.09,0.83,2.36),38,None),
      (line(11,0.81),(-2.02,-3.54,1.56),(-3.18,-2.48,1.11),25,"Wayne"),
      (line(12)-1,(-0.88,-2.76,1.52),(-1.74,-1.00,1.16),23,"KC"),
      (B["roof_hit"]-5,(1.77,-3.26,2.45),(2.54,-1.33,3.44),26,None),
      (line(13)-4,(-2.15,-3.55,1.59),(-3.22,-2.46,1.11),25,"Wayne"),
      (line(13,1)+2,(-2.63,-3.57,1.55),(-3.68,-2.43,1.11),20,None),
      (line(14)-7,(7.10,-1.98,1.60),(9.74,S.HALL_Y,1.13),22,"Dean"),
      (line(14,0.57),(-0.93,-2.93,1.59),(-1.73,-1.04,1.16),28,"KC"),
      (line(15)-4,(3.12,-1.70,1.55),(2.65,0.13,1.13),29,"Mir"),
      (line(15,0.66),(3.52,-1.30,1.63),(2.50,0.07,1.12),25,"Mir"),
      (line(16)-4,(-1.12,-2.79,1.54),(-1.76,-1.02,1.13),28,None),
      (r0+7,(-4.75,-2.68,2.10),(-1.27,0.37,1.20),24,None),
      (r1+12,(-4.45,1.16,1.58),(-2.27,1.86,1.10),24,None),
      (line(17)-3,(-2.45,2.19,1.61),(-1.28,2.81,1.06),23,None),
      (B["grab"]-4,(-1.98,3.02,1.42),(-1.01,3.10,0.94),22,None),
      (B["unplug"]+12,(-0.40,-3.37,1.82),(0.02,1.12,1.47),24,None),
      (B["down"]+11,(3.42,-2.80,1.68),(5.52,S.HALL_Y,1.18),26,None),
      (line(18)-4,(2.91,-2.95,1.52),(2.64,S.HALL_Y,1.18),27,"Dean"),
      (line(18,0.75),(3.02,-2.60,1.92),(2.64,-1.22,2.45),24,None),
      (line(19)-4,(-0.10,2.43,1.62),(-1.37,2.67,1.11),23,"KC"),
      (B["dollar_return"]-6,(-0.31,0.06,1.48),(0.50,0.82,0.67),31,None),
      (B["dollar_pickup"]+8,(1.67,0.94,1.51),(0.13,0.43,1.12),23,None),
      (line(21)-2,(1.34,0.80,1.41),(0.52,0.80,1.12),22,None),
      (B["dollar_again"]+10,(-2.75,1.95,1.58),(-1.93,2.64,1.13),22,None),
    ]
    for i,(f,pos,look,lens,subject) in enumerate(shots):
        stop=shots[i+1][0] if i+1<len(shots) else END+1
        if stop <= f:
            raise RuntimeError(f"Shot {i} overlaps its successor at frame {f} / {stop}")
        v=Vector(look)-Vector(pos)
        dest=Vector(pos)+v.normalized()*min(0.15,0.050*(stop-f)/30)
        camera.shot(f,stop,pos,look,lens,pos1=tuple(dest),subject=subject)
    sc["review_frames"]=json.dumps([max(f,f+(shots[i+1][0]-f)//2) if i+1<len(shots) else f+4
                                     for i,(f,*_) in enumerate(shots)])
    sc["cover_frame"]=B["launch"]+7


def main():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob,do_unlink=True)
    sc=bpy.context.scene
    sets.world_and_render(sc)
    sc.frame_start,sc.frame_end=1,END
    sc.render.fps=30
    sc.render.resolution_percentage=67
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=91
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=0.12
    sc.world.node_tree.nodes["Background"].inputs[1].default_value=0.18
    sc.render.threads_mode='FIXED'
    sc.render.threads=4
    sc.eevee.use_raytracing=False
    sc.eevee.use_fast_gi=False
    sc.eevee.taa_render_samples=6

    lamps=S.build()
    sn=P.vending(lamps["alcove"],"SnackMachine",S.MACHINE)
    P.vending(lamps["alcove"],"DrinkMachine",S.DRINKS,drink=True)
    fx=coll("Soda_Effects_and_Held_Props")
    boss=P.golem(lamps["alcove"],sn)
    cast={who:rig.build(who) for who in ("KC","Mir","Michael","Wayne","Dean")}
    animate_vending(sc,sn,boss,lamps)
    routes, shelter=animate_people(sc,cast)
    animate_small_props(sc,fx,sn,cast,shelter)
    animate_power(sc,fx,sn,cast["KC"])
    FX.sparks(fx,"CoinSlotZap",B["zap"],(0.513,0.818,0.958))
    for suffix,launch,impact,target,bend,lift,load,ceiling in (
        ("Cold","cold_launch","cold_hit",S.COLD_IMPACT,-0.21,0.73,None,False),
        ("Lockers","launch","locker_hit",S.LOCKER_IMPACT,0.52,0.66,B["load"],False),
        ("Roof","roof_launch","roof_hit",S.ROOF_IMPACT,-2.90,0.37,None,True),
    ):
        FX.projectile(sc,fx,suffix+"RootBeerCan",sn["barrel"],B[launch],B[impact],
                      target,load=load,bend=bend,lift=lift,scale=1.19)
        FX.foam(fx,suffix+"Impact",B[impact],target,
                reset=B["rewind"] if suffix=="Cold" else None,ceiling=ceiling,
                side=-1 if suffix=="Cold" else 1,seed=5 if suffix=="Cold" else 18)
    FX.rain(fx,line(18)-4,line(18,1)+16,S.ROOF_IMPACT,(2.64,S.HALL_Y-0.135,1.23))
    stain=box("BrownSodaOnSuit",fx,(0.13,0.010,0.095),(0.11,-0.157,0.43),
              color("CoatSoda","603723"),cast["Dean"]["Torso"],bevel=0.013,rot=(0,0.23,0))
    hide_until(stain,line(18,0.42))
    set_faces(cast,END)
    make_cameras(sc,routes)
    for label in ("rewind","bill_in","zap","stand","locker_hit","roof_hit","unplug","down","dollar_again"):
        sc.timeline_markers.new(label.replace("_"," ").title(),frame=B[label])
    sc.frame_set(1)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"ep05.blend"))


log=HERE/"renders"/"ep05_build.log"
try:
    main()
    log.write_text(f"OK, {END} frames\n",encoding="utf-8")
except Exception:
    log.write_text(traceback.format_exc(),encoding="utf-8")
    raise
