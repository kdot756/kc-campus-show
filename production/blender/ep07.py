"""Build the measured Episode 7 edit on the Miller Hall sets."""

import json
import math
import random
import sys
import traceback
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
AUD = HERE.parents[1]/"Audio"/"EP07"
LOGS = HERE/"renders"/"EP07"
sys.path.insert(0,str(HERE))
from kc import anim as A, props, props_ep03, props_ep07 as P, rig, sets, sets_ep07 as S
from kc.util import box, coll, emit_mat, empty

MIX=json.loads((AUD/"timeline.json").read_text(encoding="utf-8"))
LINES={int(row["id"][1:]):row for row in MIX["lines"]}
B={name:A.t2f(t) for name,t in MIX["beats"].items()}
END=round(MIX["duration"]*A.FPS)
KC=(-1.35,-.81)
MIR=(1.43,-1.01)
MIKE=(-1.49,.46)
TERRY=(1.41,1.47)
WAYNE=(.35,-3.83)
DEAN=(.35,-2.48)
MX=(2.28,-1.34)


def line(n,p=0.):
    row=LINES[n]
    return A.t2f(row["start"]+(row["end"]-row["start"])*p)


def location(obj, f, xyz, interpolation="BEZIER"):
    A.key(obj,"location",f,xyz,interpolation)


def rotate(obj, f, xyz, interpolation="BEZIER"):
    A.key(obj,"rotation_euler",f,A.rad(xyz),interpolation)


def pose(who,f,**parts):
    A.pose_to(who,f,dur=8,**parts)


def activity(ob, start, finish):
    A.hide(ob,1,True)
    A.hide(ob,start,False)
    A.hide(ob,finish,True)


def aim(scene,actor,side,frame,target,approach=6):
    arm=actor["Arm"+side]
    A.key(arm,"rotation_euler",frame-approach,A.cur(arm,"rotation_euler",frame-approach))
    scene.frame_set(frame)
    vector=arm.parent.matrix_world.inverted() @ Vector(target) - arm.location
    A.key(arm,"rotation_euler",frame,Vector((0,-.02,-.55)).rotation_difference(vector).to_euler())


def residents(sc,c,door):
    kc,mir,mike,terry,wayne,dean=(c[name] for name in ("KC","Mir","Michael","Terry","Wayne","Dean"))
    rotate(door,1,(0,0,-109),"CONSTANT")
    rotate(door,B["door_shut"]-13,(0,0,-109))
    rotate(door,B["door_shut"],(0,0,0),"CONSTANT")
    A.door(door,B["open"],angle=-109,dur=18)
    for a,xy,yaw in ((kc,KC,-8),(mir,MIR,-11),(mike,MIKE,8),(terry,TERRY,-18),(wayne,WAYNE,180),
                     (dean,(S.DOOR_X,-4.39),180)):
        A.place(a,1,*xy,yaw)
        A.pose(a,1)
    A.place(kc,1,-1.56,-1.20,61)
    A.pose(kc,1,Torso=(9,0,0),ArmL=(-53,-11,0),ArmR=(-49,8,0),Head=(-7,0,4))
    pose(kc,B["freeze"],Torso=(9,0,0),ArmL=(-58,-10,0),ArmR=(-47,9,0),Head=(-9,0,9))
    A.place(kc,B["rewind"],*KC,-8)
    A.pose(kc,B["rewind"],Head=(6,0,17),interp="CONSTANT")
    pose(kc,line(3,.40),ArmL=(-59,-20,0),Head=(12,0,26))
    pose(kc,line(3,.94),Head=(10,0,29))
    pose(kc,B["grow_two"]+14,Torso=(-12,0,-12),ArmR=(-25,19,0),ArmL=(-38,-17,0),Head=(-10,0,-14))
    pose(kc,line(10,.35),ArmL=(-83,-22,0),Head=(6,0,-25))
    pose(kc,line(10,.94),Torso=(15,0,4),ArmL=(-41,-17,0),Head=(10,0,20))
    A.walk(kc,line(10,1)+1,line(12)-12,KC,(-1.64,-1.36),cycle=19,swing=18)
    A.turn(kc,line(12)-12,line(12)+2,3,86)
    pose(kc,line(12,.33),ArmR=(-46,13,0),ArmL=(-19,-11,0),Head=(9,0,-13))
    pose(kc,B["unzip"],Torso=(8,0,0),ArmR=(-52,9,0),Head=(13,0,-6))
    pose(kc,B["unzip"]+10,Torso=(5,0,0),ArmR=(-32,21,0),Head=(12,0,-6))
    pose(kc,B["stuff"]+15,Torso=(7,0,-5),ArmR=(-69,17,0),ArmL=(-30,-22,0),Head=(7,0,-10))
    pose(kc,B["head_in"]+11,Torso=(4,0,-6),ArmR=(-45,13,0),ArmL=(-26,-14,0),Head=(14,0,5))
    pose(kc,B["zip"],Torso=(5,0,5),ArmR=(-31,18,0),ArmL=(-31,-10,0),Head=(10,0,-2))
    pose(kc,B["knock"]+4,Torso=(-5,0,0),ArmR=(-11,8,0),ArmL=(-14,-7,0),Head=(-1,0,-41))
    pose(kc,line(15,.25),ArmR=(-42,16,0),Head=(2,0,-41),Torso=(3,0,-11))
    pose(kc,B["strap"],ArmL=(-69,-10,0),ArmR=(-20,16,0),Head=(6,0,-28),Torso=(6,0,-14))
    pose(kc,line(15,.95),Head=(5,0,-35))

    A.pose(mir,1,Head=(4,0,-20))
    pose(mir,line(5,.25),ArmR=(-43,13,0),Head=(2,0,-21))
    pose(mir,B["phone_on"],ArmR=(-73,7,0),ArmL=(-22,-21,0),Torso=(4,0,-17),Head=(6,0,-14))
    pose(mir,line(5,1)+5,ArmR=(-21,10,0),Head=(10,0,-22))
    pose(mir,B["grow_two"]+10,Torso=(-11,0,12),ArmR=(-22,14,0),ArmL=(-34,-15,0),Head=(-11,0,-32))
    A.walk(mir,line(10)+5,line(11)-8,MIR,MX,cycle=23,swing=20)
    A.turn(mir,line(11)-8,line(11)+7,101,12)
    A.place(mir,line(11)+8,*MX,11,z=-.38)
    A.pose(mir,line(11)+8,"floor_sit",Torso=(10,0,0),ArmL=(-57,6,0),Head=(11,0,-2),interp="CONSTANT")
    A.pose_to(mir,B["screwdriver"],"floor_sit",dur=8,Torso=(10,0,0),ArmL=(-52,-5,0),Head=(8,0,-8))
    A.pose_to(mir,line(11,.94),"floor_sit",dur=7,Torso=(12,0,0),ArmL=(-61,-4,0),Head=(15,0,-3))
    A.pose(mir,line(12)-1,"floor_sit",Torso=(12,0,0),ArmL=(-61,-4,0),Head=(15,0,-3),interp="CONSTANT")
    aim(sc,mir,"L",B["screwdriver"],(2.65,-1.86,.63))
    A.place(mir,line(12),1.69,-1.15,1)
    A.pose(mir,line(12),Head=(-5,0,-24),interp="CONSTANT")

    A.pose(mike,1,ArmR=(-50,17,0),Head=(4,0,7))
    pose(mike,line(4,.18),ArmR=(-72,14,0),ArmL=(-23,-13,0),Head=(6,0,-12))
    pose(mike,line(4,.57),ArmR=(-64,21,0),ArmL=(-59,-14,0),Torso=(5,0,-3),Head=(1,0,29))
    pose(mike,line(4,.94),ArmR=(-54,16,0),Head=(-8,0,31))
    pose(mike,line(5,.20),ArmR=(-48,13,0),Head=(2,0,38))
    pose(mike,line(6,.39),ArmR=(-53,16,0),ArmL=(-84,-13,0),Torso=(7,0,5),Head=(0,0,33))
    pose(mike,line(6,.96),ArmR=(-51,15,0),ArmL=(-31,-14,0),Head=(-12,0,18))
    pose(mike,line(9,.47),ArmR=(-54,12,0),Head=(7,0,19))
    pose(mike,line(14,.66),ArmR=(-45,12,0),Head=(0,0,1))

    A.pose(terry,1,Head=(6,0,-11),ArmR=(-24,9,0))
    pose(terry,line(2,.45),ArmR=(-70,18,0),Head=(9,0,-19),Torso=(8,0,-9))
    pose(terry,line(2,.94),Head=(4,0,-26),ArmR=(-27,18,0))
    pose(terry,B["grow_two"]+9,Torso=(-11,0,0),ArmR=(-35,16,0),ArmL=(-28,-17,0),Head=(-10,0,-19))
    pose(terry,line(8,.26),ArmR=(-57,9,0),ArmL=(-46,-10,0),Head=(9,0,-14))
    pose(terry,line(8,.55),ArmR=(-42,17,0),ArmL=(-57,-16,0),Head=(7,0,-19))
    pose(terry,line(8,.94),Head=(8,0,-34),ArmR=(-20,13,0))

    pose(wayne,line(9,.22),Head=(2,2,12),Torso=(14,0,4),ArmL=(-48,-17,0))
    pose(wayne,line(9,.61),Head=(0,0,23),Torso=(9,0,4),ArmL=(-70,-17,0))
    pose(wayne,line(9,.94),Head=(3,0,8))
    A.walk(wayne,line(10,.19),B["way_out"]+18,WAYNE,(-1.53,-4.37),cycle=18,swing=24)

    pose(dean,B["open"]-6,ArmR=(-75,3,0),Head=(1,0,-3))
    A.walk(dean,B["open"]+4,line(14,.70),(S.DOOR_X,-4.39),DEAN,cycle=20,swing=21)
    pose(dean,line(14,.86),Head=(18,0,-12),ArmR=(-40,9,0),Torso=(8,0,-3))
    pose(dean,line(15,.31),ArmL=(-39,-9,0),Head=(13,0,28),Torso=(4,0,9))
    pose(dean,B["strap"],ArmL=(-64,-7,0),ArmR=(-18,11,0),Head=(13,0,21))
    pivot=B["drag"]+44
    A.walk(dean,B["drag"],pivot,DEAN,(.35,S.HALL_Y),cycle=21,swing=22)
    A.walk(dean,pivot+8,B["corner"],(.35,S.HALL_Y),(-4.60,S.HALL_Y-.03),cycle=25,swing=21)
    A.turn(dean,B["corner"],B["corner"]+9,-90,-121)
    pose(dean,B["corner"]+18,Torso=(16,0,15),Head=(5,0,17),ArmL=(29,-8,0))
    # The pulling arm keeps tension on the strap while the free arm and legs walk.
    for f in range(B["drag"]+3,B["corner"]+1,3):
        angle=18+5*math.sin((f-B["drag"])*.34)
        rotate(dean["ArmL"],f,(angle,12,0),"LINEAR")
    for a,xy,yaw in ((kc,(-.91,-2.59),9),(mir,(.55,-2.60),-8),(mike,(-.92,-1.49),12),
                     (terry,(.61,-1.37),-9)):
        f=B["corner"]+11
        A.place(a,f,*xy,yaw)
        A.pose(a,f,Head=(3,0,-30),interp="CONSTANT")
        pose(a,f+16,Head=(0,0,-44),ArmR=(-15,15,0))


def drake(p, light):
    r=p["root"]
    for f,s,mode in ((1,1.,"CONSTANT"),(B["rewind"],.114,"CONSTANT"),
                     (B["grow_one"]-1,.114,"BEZIER"),(B["grow_one"]+7,.390,"BEZIER"),
                     (B["grow_one"]+15,.357,"CONSTANT"),(B["grow_two"]-1,.357,"BEZIER"),
                     (B["grow_two"]+10,1.025,"BEZIER"),(B["grow_two"]+19,1.,"CONSTANT")):
        A.key(r,"scale",f,(s,s,s),mode)
    location(r,1,S.DRAKE,"CONSTANT")
    location(r,B["stuff"],S.DRAKE)
    # Lift the front feet above the side, then lower the folded Drake through the opening.
    location(r,B["head_in"],(-.17,-.46,.59))
    location(r,B["head_in"]+12,(-.23,-.87,.60))
    location(r,B["tail_in"]-10,(-.27,-1.49,.59))
    location(r,B["tail_in"]+2,(-.27,-1.49,.185),"CONSTANT")
    A.key(r,"scale",B["stuff"],(1.,1.,1.))
    A.key(r,"scale",B["head_in"],(.62,.63,.61))
    A.key(r,"scale",B["head_in"]+12,(.47,.44,.46))
    A.key(r,"scale",B["tail_in"]-10,(.20,.17,.20))
    A.key(r,"scale",B["tail_in"]+2,(.16,.15,.14),"CONSTANT")
    rotate(r,1,(0,0,0),"CONSTANT")
    rotate(r,B["stuff"],(0,0,0))
    rotate(r,B["head_in"],(12,0,-6))
    rotate(r,B["tail_in"]-12,(8,0,-9))
    rotate(r,B["tail_in"]+1,(7,0,-10),"CONSTANT")
    for f,value in ((1,-4),(B["freeze"],-7),(B["rewind"],0),(B["sneeze"]-2,7),(B["sneeze"]+5,-13),
                    (B["sneeze"]+11,-2),(B["grow_one"]+10,-11),(B["phone_smoke"]+6,-8),(B["grow_two"]+14,-5),
                    (line(7,.61),4),(line(9,.43),-7),(B["stuff"],0),(B["head_in"],22),(B["tail_in"],18)):
        rotate(p["head"],f,(value,0,round(math.sin(f*.12)*7)))
    for f in range(1,B["tail_in"],17):
        rotate(p["tail"],f,(2,0,13*math.sin(f*.103)))
    for i,side in enumerate(("R","L")):
        sg=-1 if i==0 else 1
        for f,x,y,z in ((1,-1,-9,0),(B["freeze"],8,3,-sg*7),(B["rewind"],2,-5,sg*-4),
                        (B["grow_one"]+12,-4,5,sg*11),(B["grow_two"]+9,4,-10,-sg*8),
                        (B["grow_two"]+20,0,0,0),(B["stuff"]-4,0,0,0),(B["head_in"]+14,-16,sg*23,sg*47),
                        (B["tail_in"],-24,sg*28,sg*72)):
            rotate(p["wing"+side],f,(x,y,z))
        for f in range(68+i,B["tail_in"],100):
            A.key(p["eye"+side],"scale",f,(1,1,1))
            A.key(p["eye"+side],"scale",f+2,(1,1,.06))
            A.key(p["eye"+side],"scale",f+6,(1,1,1))
    for f in (B["freeze"]-13,B["sneeze"],B["grow_one"]+6,B["phone_smoke"],B["grow_two"]+9,B["head_in"]-9):
        rotate(p["jaw"],max(1,f-4),(0,0,0))
        rotate(p["jaw"],f+3,(20,0,0))
        rotate(p["jaw"],f+13,(1,0,0))
    A.light_key(light,1,25,"CONSTANT")
    A.light_key(light,B["rewind"],0)
    for f,energy in ((B["sneeze"],15),(B["grow_one"]+8,48),(B["grow_two"]+10,79)):
        A.light_key(light,f-4,0)
        A.light_key(light,f,energy)
        A.light_key(light,f+11,8 if energy>20 else 0)
    A.light_key(light,B["tail_in"],0)


def animate_bag(sc,bag,c):
    root,body,lid,zipper=(bag[k] for k in ("root","body","lid","zipper"))
    for f,x in ((1,126),(B["rewind"],0),(B["unzip"]-1,0),(B["unzip"]+23,148),
                (B["tail_in"]-2,148),(B["zip"]+1,0)):
        rotate(lid,f,(x,0,0),"CONSTANT" if f in (1,B["rewind"],B["zip"]+1) else "BEZIER")
    location(zipper,1,(-.64,-.421,.561),"CONSTANT")
    location(zipper,B["unzip"],(-.64,-.421,.561))
    location(zipper,B["unzip"]+14,(.66,-.421,.561),"CONSTANT")
    location(zipper,B["zip"]-10,(.66,-.421,.561))
    location(zipper,B["zip"]+4,(-.64,-.421,.561),"CONSTANT")
    for f in (B["bag_huff"],line(14,.68),line(16,.63),line(17,.45)):
        A.key(body,"scale",f-5,(1,1,1))
        A.key(body,"scale",f,(1.025,1.04,1.071))
        A.key(body,"scale",f+10,(1,1,1))
        tilt=2.7 if f<B["drag"] else 2.1
        rotate(body,f-4,(0,0,0))
        rotate(body,f,(0,tilt,0))
        rotate(body,f+11,(0,0,0))
    location(root,1,S.BAG,"CONSTANT")
    rotate(root,1,(0,0,0),"CONSTANT")
    kc,dean=c["KC"],c["Dean"]
    entry=Vector((.35,-2.20))
    start=Vector(S.BAG[:2])
    diagonal=(entry-start).length
    hall_length=entry.y-S.HALL_Y
    start_gap=diagonal+entry.y-DEAN[1]
    for f in (*range(B["drag"],END+1,3),END):
        sc.frame_set(f)
        xy=dean["Root"].location
        leader=diagonal+max(0.,entry.y-xy.y)+max(0.,.35-xy.x)
        gap=start_gap+(1.99-start_gap)*min(1.,(f-B["drag"])/42)
        length=max(0.,leader-gap)
        if length<=diagonal:
            xy=start.lerp(entry,length/diagonal)
            yaw=-90*length/diagonal
        elif length<=diagonal+hall_length:
            xy=(.35,entry.y-(length-diagonal))
            yaw=-180+90*min(1.,(xy[1]-S.HALL_Y)/.33)
        else:
            xy=(.35-(length-diagonal-hall_length),S.HALL_Y)
            yaw=-180
        location(root,f,(*xy,0),"LINEAR")
        rotate(root,f,(0,0,yaw),"LINEAR")
    aim(sc,kc,"R",B["unzip"]+1,(-1.14,-1.72,.87))
    aim(sc,kc,"L",B["strap"]-2,(-.82,-1.43,.91))
    aim(sc,dean,"L",B["strap"],(.07,-1.92,1.0))
    points=bag["strap"].splines[0].points
    for fr in sorted({1,B["strap"]-12,B["strap"]-4,B["strap"],*range(B["strap"]+1,END+1,3),END}):
        sc.frame_set(fr)
        anchor=Vector((.54,-.441,.444))
        if fr<B["strap"]-12:
            tip=Vector((.22,-.466,.218))
        else:
            hand=(kc.hand("L") if fr<B["strap"] else dean.hand("L")).matrix_world
            tip=root.matrix_world.inverted() @ (hand @ Vector((0,-.031,-.030)))
        for index,pt in enumerate(points):
            t=index/(len(points)-1)
            point=anchor.lerp(tip,t)
            point.z-=math.sin(math.pi*t)*.065
            pt.co=(*point,1)
            pt.keyframe_insert("co",frame=fr)


def effects(sc,p,bag,c,fx):
    rng=random.Random(704)
    orange=emit_mat("Drake Hot Spark",(1,.34,.034),3.1)
    amber=emit_mat("Drake Gold Spark",(1,.65,.12),3.45)
    for f,count,origin,radius in ((B["sneeze"],10,(-.04,.43,.17),.25),
        (B["grow_one"]+3,16,(-.04,.55,.55),.64),(B["grow_two"]+4,24,(-.04,.46,1.15),1.06)):
        for i in range(count):
            dt=(i%4)*2
            on,off=f+dt,f+dt+13+(i%7)
            size=rng.uniform(.021,.049)
            spark=box(f"Ember Burst {f}.{i}",fx,(size,size,size),origin,amber if i%3 else orange,
                      bevel=.003,rot=(.22,i*.38,i*.37))
            spark["noclip"]=True
            activity(spark,on,off)
            angle=i*2.399
            dest=Vector(origin)+Vector((math.cos(angle)*radius,math.sin(angle)*radius,
                                       rng.uniform(-.15,.66)*radius))
            dest.z=max(.04,dest.z)
            location(spark,on,origin)
            location(spark,off,dest,"LINEAR")
            A.key(spark,"scale",on,(1,1,1))
            A.key(spark,"scale",off,(.45,.45,.45))
    for i,(f,root,xyz,s) in enumerate(((B["phone_smoke"],None,(.014,.08,.61),.64),
        (line(8,.18),None,(.77,1.08,1.08),.83),(B["bag_huff"],bag["root"],(.28,-.36,.59),.63),
        (line(14,.70),bag["root"],(.31,-.39,.62),.51),
        (line(16,.66),bag["root"],(-.29,-.35,.62),.59),(line(17,.44),bag["root"],(.30,-.33,.58),.49))):
        cloud=P.cloud(fx,f"Ember Puff {i+1}",root,xyz)
        activity(cloud,f,f+31)
        location(cloud,f,xyz)
        location(cloud,f+30,(xyz[0]+.19,xyz[1]-.15,xyz[2]+.48))
        for fr,size in ((f,.20*s),(f+12,s),(f+24,.72*s),(f+30,.07*s)):
            A.key(cloud,"scale",fr,(size,)*3)
    mike,mir=c["Michael"],c["Mir"]
    book=props_ep03.code_book(fx,"Michael Code Book",mike.hand("R"),(.027,-.071,-.134))
    book.rotation_euler=A.rad((16,0,4))
    for ob in [book,*book.children_recursive]:
        ob["actor"]="Michael"
    phone=props.smartphone(fx,"Mir Phone",mir.hand("R"),(0,-.069,-.055),A.rad((56,0,0)))
    activity(phone,line(5)-3,line(5,1)+5)
    torch=box("Mir Phone Flashlight",fx,(.018,.008,.018),(-.02,.009,.06),
              emit_mat("Room Check Phone Light",(.82,.93,1),3.1),phone,bevel=.003)
    activity(torch,B["phone_on"],line(5,1)+5)
    beam=sets.point(fx,"Mir Flashlight Fill",(-.04,-.18,.68),0,(.60,.83,1),.28)
    beam.data.use_shadow=False
    for f,w in ((1,0),(B["phone_on"]-1,0),(B["phone_on"],22),(line(5,1)+4,0)):
        A.light_key(beam,f,w,"CONSTANT")
    tool=P.screwdriver(fx,mir.hand("L"))
    activity(tool,line(11)+8,line(12)-1)


def faces(c):
    f=A.Faces(c,END)
    for n,who in ((2,"Terry"),(3,"KC"),(4,"Michael"),(5,"Mir"),(6,"Michael"),(8,"Terry"),(9,"Wayne"),
                  (10,"KC"),(11,"Mir"),(12,"KC"),(14,"Dean"),(15,"KC"),(16,"Dean")):
        row=LINES[n]
        f.lipsync(who,str(AUD/row["file"]),row["start"],1.05)
    f.expr("KC",1,B["rewind"]-1,eyes=5,mouth=5)
    f.expr("KC",line(3),line(4),eyes=4,mouth=7)
    f.expr("KC",B["grow_two"],line(10,1),eyes=5)
    f.expr("KC",line(15),line(16),eyes=4,mouth=7)
    f.expr("Mir",line(5),line(6),eyes=5)
    f.expr("Mir",line(11),line(12),eyes=4)
    f.expr("Terry",line(8),line(8,1),eyes=5,mouth=6)
    f.expr("Michael",line(4),line(5),eyes=5)
    f.expr("Michael",line(6),line(7),eyes=2,mouth=3)
    f.expr("Dean",1,END,eyes=2,mouth=7)
    f.finalize(seed=7060)


def cameras(sc,c,p,room,hall):
    obj=bpy.data.objects.new("Episode Camera",bpy.data.cameras.new("Episode 7 portrait lens"))
    sc.collection.objects.link(obj)
    obj.data.clip_start=.040
    sc.camera=obj
    cam=A.Camera(obj)
    four=("KC","Mir","Michael","Terry")
    dr="Drake"
    shots=[
        (1,(.85,-2.96,1.80),(-.41,-.21,1.21),17,("KC",dr),None),
        (B["freeze"]-4,(-.22,-2.79,1.68),(-1.51,-1.19,1.12),25,("KC",dr),"KC"),
        (B["rewind"],(.97,-2.88,1.95),(.20,.71,1.17),20,("Terry",dr),None),
        (line(2)+6,(1.74,-.44,1.59),(1.41,1.44,1.10),29,("Terry",),"Terry"),
        (line(2,.72),(.50,-.13,.38),(-.04,.56,.108),25,(dr,),None),
        (line(3)-2,(-.98,-2.67,1.55),(-1.35,-.82,1.10),29,("KC",),"KC"),
        (B["sneeze"]-4,(.34,-.18,.33),(-.043,.48,.113),23,(dr,),None),
        (line(4)-2,(-1.48,-1.43,1.59),(-1.49,.46,1.15),30,("Michael",),"Michael"),
        (B["grow_one"]-9,(.43,-1.12,.57),(-.048,.51,.44),21,(dr,),None),
        (line(5)-3,(.59,-2.65,1.59),(1.43,-1.03,1.13),29,("Mir",),"Mir"),
        (B["phone_on"]-3,(.71,-1.99,1.48),(1.15,-1.13,1.10),23,("Mir",),None),
        (B["phone_smoke"]+7,(.55,-1.33,1.12),(-.02,.46,.55),24,(dr,),None),
        (line(6)-2,(-1.02,-1.44,1.52),(-1.46,.44,1.12),31,("Michael",),"Michael"),
        (B["grow_two"]-3,(.47,-2.83,1.61),(-.041,.38,1.10),18,(dr,),None),
        (line(7,.48),(-.68,-2.22,1.49),(0,.46,1.14),21,(dr,),None),
        (line(8)-4,(1.48,-.33,1.59),(1.40,1.45,1.11),28,("Terry",),"Terry"),
        (line(9)-4,(.17,-1.83,1.51),(.35,-3.82,1.08),27,("Wayne",),"Wayne"),
        (line(9,.62),(-1.02,-1.28,1.51),(-1.49,.46,1.03),28,("Michael",),None),
        (line(10)-2,(-1.99,-2.76,1.54),(-1.32,-.83,1.06),27,("KC","Wayne",dr),"KC"),
        (B["way_out"],(-2.71,-5.09,1.46),(-.81,-4.18,1.10),21,("Wayne",),None),
        (line(11)-2,(2.99,-2.93,1.47),(2.30,-1.47,.75),23,("Mir",),None),
        (B["screwdriver"]-3,(3.21,-2.62,1.38),(2.65,-1.81,.67),22,("Mir",),None),
        (line(12)-3,(-.75,-2.90,1.56),(-1.62,-1.33,1.06),26,("KC",),"KC"),
        (B["unzip"]-4,(1.19,-1.27,1.43),(-.38,-1.73,.65),26,("KC",),None),
        (B["stuff"]-3,(.91,-2.82,1.95),(-.38,-.58,.91),17,("KC",dr),None),
        (B["head_in"]+10,(.88,-.31,1.79),(-.28,-1.43,.69),21,("KC",dr),None),
        (B["zip"]-8,(1.04,-2.56,1.78),(-.29,-1.53,.63),24,("KC",),None),
        (B["knock"]-3,(-.71,-1.68,1.40),(.35,-3.12,1.31),24,(),None),
        (line(13)-2,(.66,-2.72,1.34),(-.28,-1.50,.54),24,(),None),
        (line(14)-5,(-.91,-1.45,1.68),(.35,-3.12,1.13),21,("Dean",),None),
        (line(14,.58),(.31,-.80,1.54),(.35,-2.65,1.13),26,("Dean",),"Dean"),
        (line(15)-3,(-.54,-2.88,1.51),(-1.59,-1.35,1.13),24,("KC","Dean"),"KC"),
        (B["strap"]-5,(-1.53,-2.76,1.53),(-.04,-1.94,.90),23,("KC","Dean"),None),
        (B["drag"]+5,(-2.05,-4.89,1.41),(.23,-3.54,.82),20,("Dean",),None),
        (line(16,.29),(2.63,-5.01,1.55),(-.18,-4.27,1.04),23,("Dean",),None),
        (line(17)-2,(-4.99,-4.99,1.54),(-2.86,-4.34,1.01),23,("Dean",),None),
        (B["corner"]+11,(-2.01,-2.93,1.61),(-.04,-2.10,1.14),16,four,None),
    ]
    review=[]
    for i,(start,pos,target,lens,visible,name) in enumerate(shots):
        stop=shots[i+1][0] if i+1<len(shots) else END+1
        if stop-start<3 or len(visible)>5:
            raise ValueError(f"Invalid shot at {start}–{stop}: {visible}")
        for who,a in c.items():
            for part in a["Root"].children_recursive:
                if part.get("actor")==who:
                    A.key(part,"hide_render",start,who not in visible,"CONSTANT")
                    A.key(part,"hide_viewport",start,who not in visible,"CONSTANT")
        for ob in p["root"].children_recursive:
            if ob.get("actor")==dr:
                A.key(ob,"hide_render",start,dr not in visible,"CONSTANT")
                A.key(ob,"hide_viewport",start,dr not in visible,"CONSTANT")
        for ob in hall.objects:
            if not ob.name.startswith(("RoomDoor","RoomJamb")):
                A.key(ob,"hide_render",start,start<B["rewind"],"CONSTANT")
        drift=(Vector(target)-Vector(pos)).normalized()*min(.062,(stop-start)*.00125)
        hold=start in (1,B["freeze"]-4)
        cam.shot(start,stop,pos,target,lens,pos1=pos if hold else tuple(Vector(pos)+drift),subject=name)
        review.append((start+stop)//2)
    sc["review_frames"]=json.dumps(review)
    sc["cover_frame"]=line(7,.38)


def main():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob,do_unlink=True)
    sc=bpy.context.scene
    sc["episode_id"]="EP07"
    sets.world_and_render(sc)
    sc.frame_start,sc.frame_end=1,END
    sc.render.resolution_percentage=67
    sc.render.image_settings.file_format="JPEG"
    sc.render.image_settings.quality=94
    sc.render.dither_intensity=0
    sc.render.threads_mode,sc.render.threads="FIXED",4
    sc.eevee.use_raytracing=False
    sc.eevee.use_fast_gi=False
    sc.eevee.taa_render_samples=6
    sc.view_settings.view_transform="AgX"
    sc.view_settings.look="AgX - Medium High Contrast"
    sc.view_settings.exposure=.08
    sc.world.node_tree.nodes["Background"].inputs[1].default_value=.22
    room,hall,door,glow=S.build()
    cast={name:rig.build(name) for name in ("KC","Mir","Michael","Terry","Wayne","Dean")}
    p=P.dragon(coll("Character Ember Drake"))
    fx=coll("Episode 7 Props and Effects")
    bag=P.duffel(fx,S.BAG)
    residents(sc,cast,door)
    drake(p,glow)
    animate_bag(sc,bag,cast)
    effects(sc,p,bag,cast,fx)
    faces(cast)
    cameras(sc,cast,p,room,hall)
    for ob in p["root"].children_recursive:
        if ob.get("actor")=="Drake":
            A.key(ob,"hide_render",B["tail_in"]+4,True,"CONSTANT")
            A.key(ob,"hide_viewport",B["tail_in"]+4,True,"CONSTANT")
    for name,f in B.items():
        sc.timeline_markers.new(name.replace("_"," ").title(),frame=f)
    sc.frame_set(1)
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"ep07.blend"))


LOGS.mkdir(parents=True,exist_ok=True)
try:
    main()
    (LOGS/"build.log").write_text(f"OK, {END} frames\n",encoding="utf-8")
except Exception:
    (LOGS/"build.log").write_text(traceback.format_exc(),encoding="utf-8")
    raise
