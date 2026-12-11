"""Midterm Sentinel, loose pages, stamp shockwave, and continuous booster cable."""
import math
import random

import bpy
from mathutils import Vector

from . import anim as A
from .effects_ep12 import burst, show
from .props_ep09 import ribbon
from .rig import srgb
from .sets_ep04 import color
from .sets_ep06 import label
from .util import box, coll, cyl, emit_mat, empty, plane
from .sets import point

MID = (3.17, 2.63, .0)
FRONT = (math.pi/2,0,0)


def cable(scene, booster, plug, end):
    col = booster.users_collection[0]
    material = color("Booster black rubber cable","282333")
    cord = ribbon(col,"One loose cable from booster to plug",None,[(0,0,0)]*6,.021,material)
    cord.data.splines.clear()
    spline = cord.data.splines.new("POLY")
    spline.points.add(11)
    for index,p in enumerate(spline.points):
        t = index/11
        for axis in range(3):
            curve = cord.data.driver_add(f"splines[0].points[{index}].co",axis)
            driver = curve.driver
            for name,obj in (("machine",booster),("tip",plug)):
                var = driver.variables.new()
                var.name = name
                var.type = "TRANSFORMS"
                var.targets[0].id = obj
                var.targets[0].transform_space = "WORLD_SPACE"
                var.targets[0].transform_type = ("LOC_X","LOC_Y","LOC_Z")[axis]
            add = (-.04, .10, .075)[axis]*(1-t)
            if axis==2:
                add -= .28*math.sin(math.pi*t)
            driver.expression = f"machine*{1-t:.6f}+tip*{t:.6f}+({add:.6f})"
        p.co[3] = 1
    return cord


def sentinel(col, beats, end):
    b = beats
    rng = random.Random(21074)
    root = empty("Midterm Sentinel",col,MID)
    pale = color("Creased exam ivory","F6DFB7",rough=.78)
    cream = color("Clean exam cream","FFF1D6",rough=.73)
    manila = color("Sentinel paper shadows","CD9568")
    scarlet = emit_mat("Sentinel bright scarlet ink",srgb("FF3A61"),2.45)
    eye = emit_mat("Sentinel bright exam gold",srgb("FFD598"),3.5)
    cyan = emit_mat("Sentinel cyan staples",srgb("41BEEF"),1.8)
    ink = color("Sentinel dark stamped ink","89324C")
    shadow = color("Sentinel mouth dark hollow","2A233C")

    # Nested paper wedges frame a recognizable face and broad shoulders.
    chest = empty("Exam page armored torso",col,(0,0,1.86),root)
    for i in range(9):
        x=(i%3-1)*.37
        z=(i//3-1)*.37
        box("Accordion exam chest sheet",col,(.53,.17,.55),(x,-.04-abs(x)*-.18,z),pale if i%2 else cream,
            chest,bevel=.014,rot=(0,(.07,-.09,.14)[i%3], x*.12))
    for j,z in enumerate((-.73,-.59,-.45)):
        box("Paper shingle abdomen",col,(.63+j*.19,.26,.25),(0,.04+j*.035,z),manila,chest,bevel=.026,
            rot=(0,0,j*.12-.18))
    label(col,"Sentinel midterm title","MIDTERM",(0,-.154,.20),.132,ink,chest,FRONT)
    for j in range(3):
        box("Grading line on chest",col,(.43-.045*j,.013,.017),(0,-.163,.07-j*.11),ink,chest,bevel=0)

    head = empty("Sentinel head",col,(0,-.02,2.62),root)
    box("Sentinel face silhouette",col,(.80,.51,.56),(0,0,.06),cream,head,bevel=.046)
    box("Sentinel folded paper crown",col,(.93,.48,.14),(0,.01,.36),pale,head,bevel=.025,rot=(0,.09,0))
    for side in (-1,1):
        box("Sentinel angry eye inset",col,(.245,.055,.095),(side*.193,-.265,.164),eye,head,
            bevel=.014,rot=(0,side*.28,0))
        box("Sentinel red brow",col,(.294,.047,.041),(side*.196,-.275,.245),scarlet,head,
            bevel=.010,rot=(0,side*.25,0))
    lip = box("Sentinel mouth",col,(.365,.042,.084),(0,-.268,-.065),shadow,head,bevel=.012)
    box("Sentinel red mouth edge",col,(.304,.016,.023),(0,-.290,-.101),scarlet,head,bevel=.004)
    for f in range(b["stamp_raise"]-25,b["stamp_hit"]+19,4):
        A.key(lip,"scale",f,(1,1,.67 if (f//4)%2 else 1.78),"CONSTANT")
    A.key(lip,"scale",1,(1,1,.9),"CONSTANT")
    A.key(lip,"scale",b["stamp_hit"]+20,(1,1,.9),"CONSTANT")

    arms=[]
    for side in (-1,1):
        arm=empty("Sentinel paper arm",col,(side*.67,0,2.16),root)
        for i in range(4):
            box("Overlapping exam leaf",col,(.29,.33,.27),(side*(.11+i*.09),0,-i*.233),
                (cream,pale,manila)[i%3],arm,bevel=.018,rot=(0,-side*.25,.14*i))
        block=box("Red F stamp fist",col,(.46,.36,.45),(side*.42,-.03,-.91),ink,arm,bevel=.042)
        label(col,"Glowing F mark","F",(side*.42,-.224,-.91),.321,scarlet,arm,FRONT)
        arms.append(arm)
    slam = arms[1]
    drop = b["stamp_hit"]
    for f,rot in ((1,(-.35,-.55,0)),(b["stamp_raise"]-10,(-.35,-.55,0)),
                  (b["stamp_raise"],(-1.75,-.42,0)),(drop-8,(-1.72,-.42,0)),
                  (drop,(.08,-.12,0)),(drop+12,(-.37,-.50,0))):
        A.key(slam,"rotation_euler",f,rot,"BEZIER")
    for f,pos in ((1,slam.location.copy()),(drop-7,slam.location.copy()),(drop,(.64,-.93,1.12)),(drop+19,(.67,0,2.16))):
        A.key(slam,"location",f,pos,"BEZIER")

    active = ((1,b["rewind"]),(b["born"],b["burst"]))

    for start,stop in ((1,b["freeze"]),(b["born"],b["freeze_sentinel"])):
        for i,f in enumerate(range(start,stop,19)):
            A.key(root,"location",f,(MID[0],MID[1],.075+.075*math.sin(i*.77)),"BEZIER")
            A.key(root,"rotation_euler",f,(.02*math.sin(i*.58),0,.075*math.sin(i*.75)),"BEZIER")
        A.key(root,"location",stop,Vector(A.cur(root,"location",stop-1)),"CONSTANT")
        A.key(root,"rotation_euler",stop,A.cur(root,"rotation_euler",stop-1),"CONSTANT")
    A.key(root,"scale",1,(1,1,1),"CONSTANT")
    A.key(root,"scale",b["born"],(.79,.79,.79),"BEZIER")
    A.key(root,"scale",b["born"]+14,(1,1,1),"CONSTANT")
    # Push the stamp to the floor without dropping the entire head into the players.
    for f,z in ((drop-7,.12),(drop,-.23),(drop+8,.08)):
        A.key(root,"location",f,(MID[0],MID[1],z),"BEZIER")

    pages=empty("Swirling note tornado and red grades",col,MID)
    for i in range(39):
        angle = i*math.tau/17
        z = .39+(i%18)*.155+rng.uniform(-.11,.11)
        radius = .72+.35*math.sin(z*.86)+rng.uniform(-.15,.31)
        pos = (radius*math.cos(angle),radius*math.sin(angle),z)
        paper = plane("Loose folded exam leaf",col,rng.uniform(.11,.29),rng.uniform(.18,.41),
                     pos,(pale,cream,manila)[i%3],pages,rot=(rng.uniform(.45,2.3),rng.uniform(-.6,.7),angle))
        paper["noclip"] = True
        if i%11==2:
            label(col,"Orbiting red failing grade","F",(0,0,.005),.125,scarlet,paper)
    show(pages,(1,b["rewind"]),(b["paper_lift"],b["burst"]))
    for a,z in ((1,b["freeze"]),(b["paper_lift"],b["freeze_sentinel"])):
        for f in range(a,z,14):
            w=(f-a)/FPS
            A.key(pages,"rotation_euler",f,(.05*math.sin(w*2),.04*math.cos(w*3),w*2.15),"LINEAR")
            zoom = min(1,(f-a)/18+.30) if a>1 else 1
            A.key(pages,"scale",f,(zoom,zoom,1),"LINEAR")
        A.key(pages,"rotation_euler",z,A.cur(pages,"rotation_euler",z-1),"CONSTANT")
    # Huge paper stamps and two small curls in the reveal establish a readable silhouette.
    for i,x in enumerate((-.96,1.06)):
        stamp=empty("Floating red F stencil",col,(x,-.43,2.39+.19*i),root)
        plate=box("Detached F grade plaque",col,(.34,.04,.40),(0,0,0),shadow,stamp,bevel=.017,
                  rot=(0,.12*(-1)**i,0))
        label(col,"Detached F grade ink","F",(0,-.027,0),.282,scarlet,stamp,FRONT)
    show(root,*active)
    burst(col,"Red ink stamp splash",drop,(4.,1.50,.27),(scarlet,ink),2110,radius=.75,count=18,length=17)
    scorch=empty("Sentinel scorched F grade on the rug",col,(3.86,1.45,.038))
    plate=box("F-stamp ink edge",col,(.50,.49,.008),(0,0,0),ink,scorch,bevel=.003)
    label(col,"F-stamp floor letter","F",(0,0,.006),.362,scarlet,scorch)
    show(scorch,(drop,b["burst"]))
    rim=point(col,"Sentinel red page rim",(3.16,1.58,2.45),0,(1.,.16,.32),.80)
    rim.data.use_shadow=False
    for f,energy in ((1,88),(b["rewind"]-1,88),(b["rewind"],0),(b["paper_lift"],0),
                     (b["born"],96),(b["stamp_hit"],138),(b["stamp_hit"]+12,89),
                     (b["freeze_sentinel"],35),(b["burst"],159),(b["burst"]+11,0)):
        A.key(rim.data,"energy",f,energy,"BEZIER")
    return root,head,arms


FPS=30


def build(scene, props, b, end, socket):
    col=coll("21 Lab Four practical effects")
    root,head,arms=sentinel(col,b,end)
    cable_link=cable(scene,props["booster"].root,props["plug"].root,end)
    show(cable_link,(b["mir_entry"],end))
    red=emit_mat("Frayed magenta Lab Four arc",srgb("FF4C88"),4.1)
    blue=emit_mat("Frayed icy-blue Lab Four arc",srgb("3BCBFF"),4.7)
    ivory=color("Floor scatter ivory note","F1DEA8")
    for index,(f,center,colours,duration) in enumerate((
        (b["surge"],socket,(blue,red),19),
        (b["plug_in"],socket,(blue,blue,red),12),
        (b["stamp_hit"],(3.75,1.65,.16),(red,ivory),15),
        (b["burst"],(MID[0],MID[1]-.17,1.97),(ivory,blue,red),23),
    )):
        burst(col,"Lab 4 impact dust",f,center,colours,2117+index,radius=.7+(.9 if index==3 else 0),
              count=18 if index <3 else 32,length=duration)
    rng=random.Random(2149)
    for i in range(12):
        paper=plane(f"Settling exam paper {i:02}",col,.22,.32,MID,ivory)
        x=rng.uniform(-2.04,4.45)
        y=rng.uniform(-1.75,2.96)
        if -.48<x<1.90 and -1.04<y<.13:
            y=-1.25
        a=b["burst"]+(i%4)*2
        z=a+21+i%10
        show(paper,(a,end))
        A.key(paper,"location",a,(MID[0]+rng.uniform(-.50,.50),MID[1]-.27,1.7+rng.random()),"BEZIER")
        A.key(paper,"location",z-9,(x*.7+.3*MID[0],y*.8+.2*MID[1],.48+rng.random()*.33),"BEZIER")
        A.key(paper,"location",z,(x,y,.041+.003*(i%2)),"CONSTANT")
        A.key(paper,"rotation_euler",a,(1.0,.52,2.2),"BEZIER")
        A.key(paper,"rotation_euler",z-8,(2.8,2.,rng.uniform(-4.,3.)),"BEZIER")
        A.key(paper,"rotation_euler",z,(0,0,rng.uniform(-3.,3.)),"CONSTANT")
    # A single motivated bounce light keeps specular noise and GPU work low.
    flash=point(col,"Lab 4 cyan and red practical",socket,0,(.27,.63,1.0),.34)
    flash.data.use_shadow=False
    for f,amount in ((1,0),(b["plug_in"]-1,0),(b["plug_in"],125),(b["surge"],235),
                     (b["born"],32),(b["freeze_sentinel"],9),(b["burst"],170),(b["burst"]+10,0)):
        A.key(flash.data,"energy",f,amount,"LINEAR")
    return root,head,arms
