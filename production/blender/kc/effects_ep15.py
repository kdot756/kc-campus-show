"""Stage the soda shockwave, chase trails, and chip fragments around the exact beats."""
import math
import random

import bpy
from mathutils import Vector

from . import anim as A
from .acting_ep12 import evaluated
from .effects_ep12 import burst, show, streaks
from .props_ep09 import ribbon
from .rig import srgb, torus
from .sets import point
from .sets_ep04 import color
from .util import box, emit_mat, empty, sphere


def buildup(col, chip, b, line):
    violet = emit_mat("Microchip arcing violet",srgb("AA43FF"),3.95)
    luminous = emit_mat("Chip near-white core",srgb("E0CCFF"),2.2)
    root = empty("Irregular purple chip arcs",col,parent=chip,size=.06)
    for i in range(6):
        points = []
        for j in range(5):
            dist=.048+.048*j
            theta=i*math.tau/6 + (.18 if j%2 else -.27)
            points.append((dist*math.cos(theta),-.068-j*.012,dist*math.sin(theta)))
        ribbon(col,"Purple discharge",root,points,.009,violet)
        ribbon(col,"White discharge core",root,points,.003,luminous)
    windows=((b["chip_reveal"],b["chip_reveal"]+10),
             (b["chip_spark"],b["chip_spark"]+15),
             (b["chip_spark"]+57,b["chip_spark"]+69),
             (b["spill"],b["pulse"]+22),
             (line(16),b["smash"]+1))
    show(root,*windows)
    for start,stop in windows:
        for frame in range(start,stop,3):
            theta = .26*math.sin(frame*.62)
            A.key(root,"rotation_euler",frame,(.13*math.sin(frame),theta,.22*math.cos(frame)),"LINEAR")
            A.key(root,"scale",frame,(1+.19*math.sin(frame),)*3,"LINEAR")


def spill(col,scene,can,chip,b):
    amber = color("Soda droplet golden caramel","A95127",rough=.23)
    spark = emit_mat("Amber soda spray highlight",srgb("FFD28E"),1.16)
    rng = random.Random(1509)
    frame=b["spill"]
    origin=evaluated(scene,can,frame) @ Vector((0,-.026,.105))
    destination=evaluated(scene,chip,frame+5) @ Vector((0,-.055,.015))
    contact = empty("Soda contacts the lanyard board",col,destination,size=.04)
    contact["contact_frame"]=frame+5
    for index in range(30):
        start = frame + index%5
        spread=Vector((rng.uniform(-.11,.11),rng.uniform(-.03,.035),rng.uniform(-.085,.12)))
        position=origin+spread*.14
        hit=destination+spread*.43
        size=.017+rng.random()*.021
        drop=sphere("Diet Dr. Kelp arcing droplets",col,1,position,amber if index%3 else spark,
                    scale=(size,size,size*1.38),segs=8)
        A.key(drop,"location",start,position,"LINEAR")
        A.key(drop,"location",start+3,position.lerp(hit,.56)+Vector((0,0,.096)),"LINEAR")
        A.key(drop,"location",start+5,hit,"LINEAR")
        A.key(drop,"location",start+15,hit+spread*2.4-Vector((0,-.29,.37)),"BEZIER")
        show(drop,(start,start+16))
    floor=empty("Diet Dr. Kelp soda puddle",col,(destination.x,destination.y-.18,.011),size=.06)
    for index in range(6):
        x,y=(rng.uniform(-.28,.28),rng.uniform(-.15,.15))
        sphere("Flat visible soda splash on pavers",col,1,(x,y,.004+index*.001),amber,floor,
            scale=(.14+rng.random()*.10,.09+rng.random()*.067,.008),segs=12)
    A.key(floor,"scale",frame+11,(.18,.18,1))
    A.key(floor,"scale",frame+23,(1,1,1))
    show(floor,(frame+11,b["black"]))
    flash=point(col,"Two-frame reflection on the lanyard splash",
                destination+Vector((0,-.17,.085)),0,(1.,.73,.40),radius=.15)
    flash.data.use_shadow=False
    hit=b["liquid_hit"]
    for f,energy in ((1,0),(hit,42),(hit+2,0)):
        A.light_key(flash,f,energy,"CONSTANT")
    glint=empty("Three-frame glint on the wet chip",col,(-.087,-.092,.067),chip,size=.025)
    violet=emit_mat("Wet chip core glint",srgb("E7C9FF"),2.75)
    for scale in ((.061,.007,.008),(.008,.007,.061)):
        ray=sphere("Chip glint ray",col,1,(0,0,0),violet,glint,scale=scale,segs=8)
        ray.rotation_euler.y=.25
    show(glint,(b["chip_glint"],b["chip_glint"]+3))
    return destination


def porch_transition(scene,frame):
    """Dip the picture for nine frames after the actor clears the doorway."""
    tree=bpy.data.node_groups.new("EP15 porch exit dip","CompositorNodeTree")
    scene.compositing_node_group=tree
    scene.render.use_compositing=True
    tree.interface.new_socket(name="Image",in_out="OUTPUT",socket_type="NodeSocketColor")
    render=tree.nodes.new("CompositorNodeRLayers")
    exposure=tree.nodes.new("CompositorNodeExposure")
    output=tree.nodes.new("NodeGroupOutput")
    render.location=(-270,0)
    output.location=(240,0)
    tree.links.new(render.outputs["Image"],exposure.inputs["Image"])
    tree.links.new(exposure.outputs["Image"],output.inputs["Image"])
    control=exposure.inputs["Exposure"]
    for f,value in ((1,0),(frame-1,0),(frame+4,-3.8),(frame+9,0)):
        control.default_value=value
        control.keyframe_insert("default_value",frame=f)


def waves(col,center,b):
    purple=emit_mat("Saturated purple 900Hz wave",srgb("AF45FF"),3.6)
    pink=emit_mat("Pink-white 900Hz wave crest",srgb("E9BAFF"),3.4)
    for index in range(5):
        first=b["pulse"]+index*4
        ring=empty("900Hz expanding quad wave",col,(center.x,center.y,.21+index*.055))
        for offset,mat in ((0,purple),(.029,pink)):
            torus("Neon quad pulse contour",col,1,.013,(0,0,offset),mat,ring,seg=56,rseg=5)
        A.key(ring,"scale",first,(.35,.35,.86),"LINEAR")
        A.key(ring,"scale",first+10,(3.7,3.7,.83),"LINEAR")
        A.key(ring,"scale",first+23,(8.50,8.50,.56),"LINEAR")
        show(ring,(first,first+24))
    projector=point(col,"Purple light from the lanyard board",tuple(center),0,(.55,.13,1.),radius=.44)
    for f, power in ((1,0),(b["pulse"]-1,0),(b["pulse"]+1,203),(b["pulse"]+9,48),(b["pulse"]+25,0)):
        A.light_key(projector,f,power)


def shatter(col,scene,chip,b):
    rng=random.Random(1516)
    purple=color("Broken purple PCB", "623383", rough=.54)
    copper=color("Exposed fractured copper", "BC865C", metal=.42)
    light=emit_mat("Extinguishing chip contact",srgb("DEA7FF"),2.7)
    ash=color("Chip splinter charcoal", "392F46", rough=.69)
    frame=b["smash"]
    world=evaluated(scene,chip,frame)
    center=world.translation
    burst(col,"Chip crack impact flash",frame,center,(purple,light,copper),1516,radius=.66,count=22,length=13)
    for i in range(10):
        offset=(rng.uniform(-.122,.122),rng.uniform(-.033,.033),rng.uniform(-.085,.085))
        start=world @ Vector(offset)
        landing=Vector((center.x+rng.uniform(-.55,.42),center.y+rng.uniform(-.38,.18),.021+i*.002))
        shard=box("Tracked broken 900Hz board piece",col,
                  (.041+rng.random()*.060,.032,.038+rng.random()*.044),start,
                  (purple,ash,copper)[i%3],bevel=.007)
        A.key(shard,"location",frame+1,start,"LINEAR")
        A.key(shard,"location",frame+9,start.lerp(landing,.58)+Vector((0,0,.18)),"LINEAR")
        A.key(shard,"location",frame+20,landing,"BEZIER")
        A.key(shard,"rotation_euler",frame+1,world.to_euler(),"LINEAR")
        A.key(shard,"rotation_euler",frame+20,A.rad((90,0,rng.uniform(-150,150))),"CONSTANT")
        show(shard,(frame+1,b["black"]))
    return center


def build(col,scene,actors,p,line,b):
    chip = p["chip"].root
    buildup(col,chip,b,line)
    center = spill(col,scene,p["soda"].root,chip,b)
    waves(col,center,b)
    shatter(col,scene,chip,b)
    for who in ("Wayne","Admirer1","Admirer2","Admirer3","Admirer4"):
        streaks(col,f"{who} chase speed lines",actors[who]["Torso"],
                ((1,b["cold_stop"]),(b["charge"]+4,line(12))),
                (0,1,.23),1520+len(who),length=1.08 if who=="Wayne" else .56,
                width=.42 if who=="Wayne" else .22,count=9 if who=="Wayne" else 4)
    dust=color("Dried red brick path dust","B48C76",rough=.84)
    burst(col,"Mir stomps up brick dust",b["stomp"],(-1.44,1.40,.017),(dust,),1504,
          radius=.40,count=12,length=10)
