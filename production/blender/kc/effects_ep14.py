
"""Green flame, legacy power surge, rewind, and practical cooking effects."""

import math
import random

import bpy
from mathutils import Vector

from . import anim as A
from .acting_ep12 import evaluated
from .effects_ep12 import show
from .rig import srgb
from .sets import point
from .sets_ep04 import color
from .sets_ep08 import wire
from .sets_ep14 import CHEF, COOKER, IRON, KITCHEN_DOOR, OUTLET, PLATE
from .util import box, cyl, emit_mat, empty, mat, sphere


def face_mesh(col, name, coordinates, material, parent=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(coordinates,[],[tuple(range(len(coordinates)))])
    obj = bpy.data.objects.new(name,mesh)
    col.objects.link(obj)
    obj.parent = parent
    mesh.materials.append(material)
    return obj


def flames(col, beats, line):
    jade = emit_mat("Sealed door flames outer jade",srgb("10A96B"),1.62)
    mint = emit_mat("Sealed door flames long fresh green",srgb("74F6A7"),2.01)
    white = emit_mat("Sealed door flames yellow-green core",srgb("C3FFBA"),2.62)
    intervals=((1,line(2)),(beats["doors_shut"]-2,beats["ghost_poof"]+1))
    rng = random.Random(140097)
    for index in range(17):
        x=1.51+index*.164
        h=rng.uniform(.88,1.69)
        if index%4==1:
            h+=.35
        leaf = empty("Green fire lick on the exit",col,(x,KITCHEN_DOOR-.267,.024),size=.05)
        for layer,(material,height,width,offset) in enumerate(((jade,1.,.125,0),(mint,.82,.091,-.016),(white,.48,.066,-.031))):
            z=h*height
            bend=.092*math.sin(index+layer)
            face_mesh(col,"Coherent rising green flame",
                      [(-width,offset,0),(-width*.72,offset,z*.37),(-width*.71+bend,offset,z*.65),
                       (bend-.055,offset,z*.76),(bend+.041,offset,z),
                       (bend+.073,offset,z*.60),(width*.90,offset,z*.32),(width,offset,0)],material,leaf)
        show(leaf,*intervals)
        for start,stop in intervals:
            for frame in range(start,stop,15):
                phase=math.tau*(frame-start)/74+index*.75
                A.key(leaf,"scale",frame,(1+.14*math.sin(phase+.4),1,.87+.22*math.sin(phase)),"BEZIER")
                A.key(leaf,"rotation_euler",frame,(.07*math.cos(phase),.16*math.sin(phase+1),0),"BEZIER")
        if index%2==0:
            ember=sphere("Floating exit-fire ember",col,.020,(0,0,0),white,segs=10)
            show(ember,*intervals)
            for start,stop in intervals:
                for frame in range(start,stop,11):
                    phase=((frame-start+index*13)%58)/58
                    A.key(ember,"location",frame,(x+.055*math.sin(phase*8+index),KITCHEN_DOOR-.405,1.23+phase*1.16),
                          "LINEAR")
                    A.key(ember,"scale",frame,((1-phase)*1.3,)*3,"LINEAR")


def streaks(col, name, start, stop, center, count, color_, seed, reach, upward=.25):
    rng=random.Random(seed)
    for index in range(count):
        root = empty(name,col,center,size=.03)
        speed = Vector((rng.uniform(-1,1),rng.uniform(-.7,.7),rng.uniform(-.55,1)))
        speed = speed.normalized()*rng.uniform(reach*.4,reach)
        end=stop-rng.randrange(0,max(1,min(8,(stop-start)//3)))
        width = rng.uniform(.010,.022)
        box(name+" crystal",col,(width,width,rng.uniform(.035,.125)),(0,0,0),color_,root,bevel=.007)
        turn = speed.to_track_quat("Z","Y").to_euler()
        A.key(root,"rotation_euler",start,turn)
        A.key(root,"location",start,center,"BEZIER")
        A.key(root,"location",end,Vector(center)+speed+Vector((0,0,upward)),"BEZIER")
        A.key(root,"scale",start,(1.15,1.15,1.15),"BEZIER")
        A.key(root,"scale",end,(.13,.13,.13),"LINEAR")
        show(root,(start,end+1))


def surge(col, b, line, props, scene):
    green = emit_mat("1974 circuit lime core",srgb("AEFFC2"),3.1)
    chalk = emit_mat("1974 circuit mint resplendence",srgb("66FFD8"),2.4)
    glow=point(col,"Green fire practical under EXIT",(2.87,3.14,1.34),0,(.12,1.,.46),radius=1.02)
    chef=point(col,"Jade bounce under ghost",(.25,1.45,1.44),0,(.18,1.,.54),radius=.91)
    plug=point(col,"Power iron reaction bounce",(-2.8,1.13,1.60),0,(.43,1.,.49),radius=.50)
    for lamp,amount in ((glow,138),(chef,129)):
        for f,power in ((1,amount),(b["rewind"]-2,amount),(line(2),0),(b["surge"]-1,0),
                        (b["surge"]+7,amount*2.05),(b["ghost_rise"]+12,amount),
                        (b["ghost_poof"]-3,amount),(b["ghost_poof"]+5,0)):
            A.light_key(lamp,f,power)
    for f,power in ((1,0),(b["plug_in"]-1,0),(b["plug_in"]+3,115),(b["plug_in"]+10,0),
                    (b["surge"]-1,0),(b["surge"]+2,225),(b["surge"]+14,0)):
        A.light_key(plug,f,power)
    paths=[
        [(-2.49,1.01,1.21),(-2.86,1.17,1.43),(-3.06,1.51,1.24),(-3.21,1.42,1.86),
         (-3.03,1.65,2.17),(-3.24,1.50,2.53),(-3.08,1.44,3.09),(-2.62,1.54,3.16),
         (-2.00,1.51,2.92),(-1.40,1.62,3.17),(-.81,1.51,3.01)],
        [(-.83,1.56,3.06),(-.55,1.54,2.76),(-.59,1.77,2.51),(-.05,1.60,2.23),
         (-.13,1.58,1.80),(.28,1.56,1.47)],
        [(-.88,1.65,3.05),(.14,2.08,3.12),(.53,2.50,2.74),(1.22,2.90,2.96),
         (1.91,3.13,2.59),(2.70,3.54,2.26),(2.88,3.56,1.29)],
    ]
    for idx, nodes in enumerate(paths):
        if idx == 0:
            nodes=[(x-.238 if x<-2.9 else x,y,z) for x,y,z in nodes]
        arc=wire(col,"Bolt travels the old Lab 4 conduit",nodes,green,.018)
        spline=arc.data.splines[0]
        for knot in spline.bezier_points:
            knot.handle_left_type=knot.handle_right_type="VECTOR"
        f = b["surge"]+idx*3
        show(arc,(f,f+8))
    for name,start,stop,at,count,reach in (
        ("Dorm iron small violet sparks",b["iron_show"],b["iron_show"]+16, None,10,.37),
        ("Dorm iron struggles under load",b["coil_hum"],b["coil_hum"]+15,None,11,.36),
        ("Contact in the power socket",b["plug_in"],b["plug_in"]+13,OUTLET,11,.36),
        ("Breakout surge sparks",b["surge"],b["surge"]+30,(-2.78,1.39,1.42),25,.95),
        ("Spatula slag at the steel worktop",b["spatula_hit"],b["spatula_hit"]+17,(.69,1.64,1.00),16,.63),
        ("Crash-out impact flakes",b["mir_stomp"],b["mir_stomp"]+14,(-2.96,-.05,.025),9,.42),
        ("Old breaker spits embers",b["stare"]-16,b["stare"]+18,(-3.12,1.52,2.63),14,.63),
        ("Green puff on Order Up",b["ghost_poof"],b["ghost_poof"]+26,(.13,1.95,1.61),23,1.07),
    ):
        at = evaluated(scene,props["iron"].root,start).translation+Vector((.195,.02,.217)) if at is None else at
        streaks(col,name,start,stop,at,count,chalk,seed=start,reach=reach)
    for damage in props["damage"]:
        # Child visibility uses the same one-shot transitions as the main appliance.
        for curve in A.fcurves(damage):
            if curve.data_path.startswith("hide"):
                for key in curve.keyframe_points:
                    key.interpolation="CONSTANT"


def cooking(col, state, beats, scene):
    warm=emit_mat("Batter stream gold creme",srgb("FFD992"),.73)
    sugar=color("Fine cinnamon sugar dust","D4A76F",rough=.69)
    steam=mat("Waffle steam translucent vanilla",srgb("FFF1CD"),emission=srgb("FFE9C8"),strength=.18,alpha=.24)
    stream=cyl("Visible waffle batter stream",col,.022,1.0,(0,0,0),warm,verts=12,bevel=.005,r2=.029)
    form=cyl("Waffle batter spreads on grid",col,.151,.017,Vector(COOKER)+Vector((0,0,.165)),sugar,verts=28,bevel=.005)
    pour,first,finish=beats["pour"],beats["pour"]-2,beats["pour"]+14
    show(stream,(first,finish))
    show(form,(pour+4,beats["waffle_out"]))
    for f in range(first,finish,2):
        spout=evaluated(scene,state["pitcher"].root,f)@Vector((0,-.130,.204))
        dest=Vector(COOKER)+Vector((0,0,.175))
        delta=spout-dest
        A.key(stream,"location",f,spout.lerp(dest,.5),"LINEAR")
        A.key(stream,"rotation_euler",f,delta.to_track_quat("Z","Y").to_euler(),"LINEAR")
        A.key(stream,"scale",f,(1.,1.,delta.length),"LINEAR")
    A.key(form,"scale",pour+4,(.38,.38,1),"BEZIER")
    A.key(form,"scale",finish,(1,1,1),"CONSTANT")
    jar=evaluated(scene,state["cinnamon"].root,beats["dust"])@Vector((0,0,.191))
    rng=random.Random(1411)
    for i in range(20):
        start=beats["dust"]+rng.randrange(-2,7)
        offset=Vector((rng.uniform(-.14,.14),rng.uniform(-.12,.12),0))
        particle=sphere("Cinnamon sugar speck falls into iron",col,rng.uniform(.005,.015),(0,0,0),sugar,segs=8)
        A.key(particle,"location",start,Vector(jar)+offset*.35,"BEZIER")
        A.key(particle,"location",start+11,Vector(COOKER)+Vector((0,0,.167))+offset,"LINEAR")
        show(particle,(start,start+12))
    for i in range(7):
        start=beats["lid_open"]-3+i*2
        puff=sphere("Gentle hot waffle steam",col,.088,(0,0,0),steam,segs=10)
        heel=Vector(COOKER)+Vector((rng.uniform(-.11,.11),rng.uniform(-.13,.10),.23))
        A.key(puff,"location",start,heel,"BEZIER")
        A.key(puff,"location",start+24,heel+Vector((-.07,.06,.57+i*.018)),"BEZIER")
        A.key(puff,"scale",start,(.5,.5,.4),"BEZIER")
        A.key(puff,"scale",start+19,(1.2,1.05,1.36),"BEZIER")
        A.key(puff,"scale",start+25,(.18,.17,.16),"BEZIER")
        show(puff,(start,start+26))


def apparitions(col, b, line):
    smoke=mat("Chef Barnaby light jade mist",srgb("80EFAD"),emission=srgb("5CDC91"),strength=.52,alpha=.29)
    dark=mat("Iron smoke blue-gray",srgb("6C7583"),emission=srgb("96A6B9"),strength=.05,alpha=.24)
    rng=random.Random(1974)
    for i in range(11):
        obj=sphere("Barnaby rolling low spectral fog",col,.18,(0,0,0),smoke,segs=10)
        for start,stop in ((1,line(2)),(b["ghost_rise"],b["ghost_poof"]+23)):
            for frame in range(start,stop,16):
                phase=math.tau*(frame-start)/103+i*.79
                d = (i%4)*.062+.34
                hi = 1.14 if frame < b["ghost_poof"] else 1.14+(frame-b["ghost_poof"])*.032
                A.key(obj,"location",frame,(CHEF[0]+math.cos(phase)*d,CHEF[1]-.43+math.sin(phase)*d,
                                           hi+.24*(i%3)+.08*math.sin(phase*.67)),"BEZIER")
                A.key(obj,"scale",frame,(1.2,.88,1.35+.40*math.sin(phase)),"BEZIER")
        show(obj,(1,line(2)),(b["ghost_rise"],b["ghost_poof"]+23))
    for i in range(6):
        obj=sphere("Smoking shorted-out power brick",col,.082,(0,0,0),dark,segs=10)
        show(obj,(b["surge"]+14,b["black"]))
        for f in range(b["surge"]+14,b["black"],13):
            phase=((f-b["surge"]+i*8)%61)/61
            A.key(obj,"location",f,(IRON[0]+.262+phase*.13,
                                  IRON[1]+.044+math.sin(phase*4+i)*.067,IRON[2]+.21+phase*.68),"LINEAR")
            A.key(obj,"scale",f,(.49+phase*1.13,.65+phase*.90,.43+phase*.50),"LINEAR")


def build(col, scene, b, line, props):
    flames(col,b,line)
    surge(col,b,line,props,scene)
    cooking(col,props,b,scene)
    apparitions(col,b,line)
    cable = wire(col,"Dorm iron cable at the kitchen counter",
                 [(-2.25,1.0,1.08),(-2.45,1.21,1.038),(-2.82,1.15,1.044),(-3.08,1.27,1.24)],
                 color("Waffle iron cable rubber","383644",rough=.6),.015)
    points=cable.data.splines[0].bezier_points
    for f in range(b["iron_set"],b["plug_in"]+1,3):
        end=evaluated(scene,props["plug"].root,f)@Vector((0,-.077,0))
        for index, pos in ((2,Vector((-2.68,1.11,1.004)).lerp(end,.37)),(3,end)):
            points[index].co=pos
            points[index].keyframe_insert("co",frame=f)
    show(cable,(b["iron_set"],b["black"]))
