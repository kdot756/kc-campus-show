"""Stylized Burna flames, floating furniture, room light, and camera graphics."""
import math
import random

import bpy
from mathutils import Vector

from . import anim as A, sets
from .effects_ep12 import show
from .rig import srgb, torus
from .sets_ep06 import label
from .util import box, coll, emit_mat, empty, sphere


def mesh_tongue(col, name, parent, tint, z, s, offset):
    # Layered silhouette gives the tapered flames a warm core and a saturated red edge.
    points = [(-.24,0),(-.46,.21),(-.43,.54),(-.26,.86),(-.39,1.08),(-.17,1.34),
              (-.15,1.78),(.10,1.59),(.25,1.36),(.27,1.10),(.47,.86),(.43,.39),(.28,.07)]
    data=bpy.data.meshes.new(name)
    data.from_pydata([(x*s,0,z+y*s) for x,y in points],[],[tuple(range(len(points)))])
    data.materials.append(tint)
    obj=bpy.data.objects.new(name,data)
    col.objects.link(obj)
    obj.parent=parent
    obj.location.y=offset
    return obj


def flutter(obj, start, end, index, height, phase):
    for f in range(start,end+1,6):
        t=(f+phase)/30
        d=.5+.5*math.sin(t*17.3+index*.82)
        mult=height*(.86+.27*d+.081*math.sin(t*28+index))
        A.key(obj,"scale",f,(.85+.19*d,1.,mult),"BEZIER")
        A.key(obj,"rotation_euler",f,A.rad((4*math.sin(t*7+index),13*math.sin(t*12+index),7*math.cos(t*14+index))),
              "BEZIER")


def room_shift(room, b, first):
    for i, lamp in enumerate(room["warm_lights"]):
        energy=lamp.data.energy
        for f,x in ((1,energy*.75),(first(2),energy),(b["ignite"]-3,energy),
                    (b["ignite"]+9,energy*.56),(b["final_game"],energy*.56),(b["calm"],energy)):
            A.light_key(lamp,f,x,"CONSTANT" if f in (1,first(2),b["calm"]) else "BEZIER")


def orbit(obj, b, first, body_height, horizontal, phase, angle, low_shift=0):
    home=tuple(obj.location)
    rotation=tuple(obj.rotation_euler)

    def pose(f,power,alpha):
        a=(f/30)*1.5+phase
        shift=Vector((horizontal*math.sin(a),.42*math.cos(a),body_height+.28*math.sin(a+phase)))
        if low_shift:
            shift.y-=low_shift
        A.key(obj,"location",f,Vector(home)+power*shift,"BEZIER")
        A.key(obj,"rotation_euler",f,Vector(rotation)+Vector(A.rad(
            (power*angle*math.cos(a),power*angle*math.sin(a),power*angle*.95*math.sin(a+1.4)))),"BEZIER")

    for f in range(1,b["cold_freeze"],9):
        pose(f,1,f)
    pose(b["cold_freeze"],1.,0)
    # The rewind cuts back to the real room before any furniture lifts.
    A.key(obj,"location",b["rewind"],A.cur(obj,"location",b["cold_freeze"]),"CONSTANT")
    A.key(obj,"rotation_euler",b["rewind"],A.cur(obj,"rotation_euler",b["cold_freeze"]),"CONSTANT")
    for f in (first(2),b["lift"]-9):
        A.key(obj,"location",f,home,"CONSTANT" if f==first(2) else "BEZIER")
        A.key(obj,"rotation_euler",f,rotation,"CONSTANT" if f==first(2) else "BEZIER")
    pose(b["lift"]+10,.22,0)
    pose(b["quake"]+7,.72,0)
    for f in range(b["quake"]+19,b["final_game"],12):
        pose(f,1,f)
    pose(b["final_game"],1.,0)
    A.key(obj,"location",b["furniture_home"]-6,home,"BEZIER")
    A.key(obj,"rotation_euler",b["furniture_home"]-6,rotation,"BEZIER")
    A.key(obj,"location",b["furniture_home"],home,"CONSTANT")
    A.key(obj,"rotation_euler",b["furniture_home"],rotation,"CONSTANT")
    return home


def build(scene, room, actors, props, plan):
    col=coll("08 B u r n a - fire, steam and flying lounge")
    b=plan["beats"]
    first=lambda n:plan["lines"][n-1]["f0"]
    caldie=actors["Caldie"]
    hot=emit_mat("Burna hot creamy core",srgb("FFCE63"),2.95)
    amber=emit_mat("Burna gold and orange",srgb("FF783B"),2.40)
    red=emit_mat("Burna red saturated edges",srgb("EA342D"),1.64)
    contour=emit_mat("Burna deep rose sparks",srgb("FF4669"),1.50)
    silver=emit_mat("Subtle pale steam wisps",srgb("D3D6D2"),1.14)
    white=emit_mat("Light cel drawn movement lines",srgb("FFE5C1"),1.60)
    warm=(1,b["rewind"]+1)
    rage=(b["ignite"],b["calm"])
    aura=empty("Caldie's low-profile flame aura",col,(0,0,-.19),caldie["Root"])
    for i,(x,y,z,h,s) in enumerate(((-.90,.37,.14,1.40,.92),(-.58,.55,.10,1.47,.92),
                     (-.24,.63,.28,1.61,.92),(.14,.68,.22,1.64,1.06),
                     (.52,.55,.25,1.62,.97),(.88,.44,.20,1.48,.94),
                     (-.88,-.02,-.26,.80,.72),(.91,-.025,-.26,.81,.76),
                     (-.49,-.39,-.18,.68,.57),(.48,-.39,-.22,.62,.55))):
        root=empty("Burna flame blade",col,(x,y,z),aura)
        mesh_tongue(col,"Crimson flame silhouette",root,red,0,s,0.)
        mesh_tongue(col,"Amber tongue inside rim",root,amber,.033,s*.77,-.008)
        mesh_tongue(col,"Yellow flame core",root,hot,.028,s*.48,-.017)
        show(root,warm,rage)
        flutter(root,1,b["cold_freeze"],i,h,0)
        flutter(root,b["ignite"],b["final_game"],i,h,239)
        A.key(root,"scale",b["ignite"],(.15,1.,.10),"BEZIER")
        A.key(root,"scale",b["calm"]-1,(.06,1.,.07),"BEZIER")
    sparkroot=empty("Floating fire embers",col,(0,0,0),aura)
    rng=random.Random(39)
    for i in range(26):
        t0=rng.uniform(0,math.tau)
        ember=box("Burna warm ember",col,(.028,.034,.061),(0,0,0),
                  (amber,red,hot,contour)[i%4],sparkroot,bevel=.006)
        show(ember,warm,rage)
        for start,end in ((1,b["cold_freeze"]),(b["ignite"],b["final_game"]+6)):
            for f in range(start,end+1,11):
                t=f/30
                a=t0+t*(.86+.024*i)
                height=((f+(i+4)*17)%102)/102
                x=(.89+.45*height)*math.cos(a)
                y=(.65+.31*height)*math.sin(a)
                A.key(ember,"location",f,(x,y,-.18+2.37*height),"LINEAR")
                A.key(ember,"rotation_euler",f,A.rad((t*100+i*5,t*119,t*91)),"LINEAR")
                if height>.84:
                    A.key(ember,"scale",f,(.38,.38,.38),"LINEAR")
                else:
                    A.key(ember,"scale",f,(.9,.9,.9),"LINEAR")
    for side in (-1,1):
        for i in range(5):
            wisp=sphere("Rising illustrated steam puff",col,.052,(side*.181,.012,.207),silver,caldie["Head"],
                        scale=(1.4,.69,.74),segs=12)
            a=b["steam"]+i*5
            z=b["ignite"]-1
            show(wisp,(a,z))
            A.key(wisp,"location",a,(side*.174,.02,.210),"LINEAR")
            A.key(wisp,"location",z-1,(side*(.39+i*.022),.08,.46+i*.083),"BEZIER")
            A.key(wisp,"scale",z-1,(1.88,.85,1.51),"BEZIER")
    skin=bpy.data.materials["Caldie_Skin"].node_tree
    shade=skin.nodes["Principled BSDF"].inputs["Base Color"]
    for f,tone in ((1,"AD262C"),(first(2),"754A3D"),(first(9),"C1616F"),(b["steam"],"A72A3C"),
                   (b["ignite"],"CB302F"),(b["calm"],"754A3D")):
        shade.default_value=(*srgb(tone),1.)
        shade.keyframe_insert("default_value",frame=f)
        A.set_interp(skin,shade.path_from_id("default_value"),f,"CONSTANT")

    room_shift(room,b,first)
    for index,(name,pos,power) in enumerate((("Red flames left rim",(-.91,.85,1.08),119),
                         ("Orange hot right spill",(1.64,.63,1.40),164),("Fire bounce on walls",(.32,2.15,1.86),106))):
        light=sets.point(col,name,pos,power,(1.,.13+.04*index,.09),radius=.72)
        light.data.use_shadow=False
        for f in (first(2),b["ignite"]-3,b["calm"]+4):
            A.light_key(light,f,0.,"CONSTANT")
        for start,end in ((1,b["cold_freeze"]),(b["ignite"],b["final_game"])):
            for frame in range(start,end+1,8):
                A.light_key(light,frame,power*(.78+.35*math.sin(frame*.26+index)**2),"BEZIER")

    for key,vertical,side,phase,angle,shift in (
        ("sectional",1.62,.36,.2,19,-.14),("loveseat",1.29,.76,2.1,44,-.20),
        ("table",1.04,.27,-1.4,14,.04),("spare",1.61,.84,.83,43,.29),
    ):
        orbit(room[key],b,first,vertical,side,phase,angle,shift)
        if key=="table":
            table=room[key]
            for frame in (*range(1,b["cold_freeze"],9),b["cold_freeze"],b["rewind"]):
                at=A.cur(table,"location",frame)
                A.key(table,"location",frame,(at[0]+1.44,at[1]+.37,at[2]+.24),"CONSTANT" if frame==b["rewind"] else "BEZIER")
            for frame in (b["lift"]+10,b["quake"]+7,*range(b["quake"]+19,b["final_game"],12),b["final_game"]):
                at=A.cur(table,"location",frame)
                drift=min(1.,max(0.,(frame-b["lift"])/64.))
                A.key(table,"location",frame,(at[0]+.56*drift,at[1]-.38*drift,at[2]+1.20*drift),"BEZIER")
    cushion=room["cushion"]
    home=orbit(cushion,b,first,1.62,.44,-.19,28,.4)
    f=b["cushion_throw"]
    p=b["cushion_pass"]
    for frame,loc,yaw in ((f,(-.63,1.2,2.42),19),(p,(-3.58,1.29,1.74),-69),
                          (p+14,(-4.66,1.91,.43),-168),(p+39,(-4.31,1.83,.199),-199)):
        A.key(cushion,"location",frame,loc,"LINEAR")
        A.key(cushion,"rotation_euler",frame,A.rad((50,19,yaw)),"LINEAR")
    for curve in A.fcurves(cushion):
        for point in list(curve.keyframe_points):
            if p+39<point.co.x<b["final_game"]-7:
                curve.keyframe_points.remove(point)
        curve.update()
    flame_tip = empty("Short burning trail behind cushion",col,(.227,.025,.025),cushion)
    for i in range(3):
        tongue=mesh_tongue(col,"Cushion shortly burning gold",flame_tip,(red,amber,hot)[i],0,.40-.084*i,-.009*i)
        tongue.rotation_euler.y=-.62
    show(flame_tip,(f,p+15))
    for i in range(11):
        chip=box("Vending snack bits in the updraft",col,(.064,.047,.042),(0,0,0),
                 amber if i%2 else contour,bevel=.010)
        for start,stop in ((1,b["cold_freeze"]),(b["lift"],b["final_game"])):
            for frame in range(start,stop+1,14):
                t=frame/30
                a=t*1.5+i*math.tau/11
                A.key(chip,"location",frame,(.78+1.56*math.cos(a),.64+1.13*math.sin(a),
                      .84+1.6*(.5+.5*math.sin(a+i*.18))),"LINEAR")
                A.key(chip,"rotation_euler",frame,A.rad((t*130,i*13+t*110,i*60+t*43)),"LINEAR")
        show(chip,warm,(b["lift"],b["final_game"]))

    hit=empty("Burna-style comic smack accent",col,(-.78,.17,1.69))
    for j in range(7):
        a=(j+.2)*math.tau/7
        box("Quick cream impact ray",col,(.017,.018,.145),(.24*math.sin(a),0,.24*math.cos(a)),
            white,hit,bevel=0,rot=(0,a,0))
    show(hit,(b["smack"],b["smack"]+6))
    A.key(hit,"scale",b["smack"],(.58,)*3,"BEZIER")
    A.key(hit,"scale",b["smack"]+5,(1.61,)*3,"BEZIER")


def camera_art(scene, camera, plan, rewind=False, black=False):
    col=coll("09 Rewind and last cut")
    b=plan["beats"]
    if rewind:
        ink=emit_mat("Rewind white typography",srgb("F7E5D0"),1.8)
        backing=emit_mat("Rewind coffee backing",srgb("211A30"),1.0)
        parent=empty("Rewind picture overlay",col,(0,0,-2.06),camera)
        label(col,"Rewind label","<<  REWIND",(0,.59,.008),.074,ink,parent)
        rng=random.Random(19)
        for i in range(9):
            y=.65-i*.158
            x=-.40+rng.uniform(-.17,.32)
            line=box("Rewind frame streak",col,(rng.uniform(.24,.86),.008,.005),(x,y,0),ink,parent,bevel=0)
            start=b["rewind"]
            A.key(line,"location",start,(x-.34,y,0),"LINEAR")
            A.key(line,"location",start+14,(x+.65,y,0),"LINEAR")
            A.key(line,"location",start+30,(x+.94,y,0),"LINEAR")
        show(parent,(b["rewind"],plan["lines"][1]["f0"]))
    if black:
        dark=emit_mat("Last picture black stop",srgb("000000"),0.)
        overlay=box("Black picture cut",col,(50,50,.015),(0,0,-.31),dark,camera,bevel=0)
        show(overlay,(b["black"],plan["end"]))
