"""Smooth purple party lighting, full-cup effects, and one visible milk stream."""
import math
import random

from mathutils import Vector

from . import anim as A
from .effects_ep12 import burst, show
from .props_ep09 import ribbon
from .props_ep18 import world
from .rig import srgb, torus
from .sets import point
from .sets_ep04 import color, light
from .util import box, coll, emit_mat, empty, sphere


def milk_stream(col,scene,milk,cup,start,until):
    material=color("Milk trajectory off-white","F4F2EC",rough=.48)
    spout=empty("Milk carton pour opening",col,(.032,-.01,.307),milk,.018)
    lip=empty("Red cup pour target",col,(0,0,.177),cup,.018)
    stream=ribbon(col,"Milk falls from carton into red cup",None,[(0,0,0)]*12,.016,material)
    for i in range(12):
        t=i/11
        for axis in range(3):
            fcurve=stream.data.driver_add(f"splines[0].points[{i}].co",axis)
            dr=fcurve.driver
            for name,target in (("spout",spout),("cup",lip)):
                var=dr.variables.new()
                var.name=name
                var.type="TRANSFORMS"
                var.targets[0].id=target
                var.targets[0].transform_type=("LOC_X","LOC_Y","LOC_Z")[axis]
                var.targets[0].transform_space="WORLD_SPACE"
            adjust=.018*math.sin(math.pi*t) if axis==2 else 0


            dr.expression=f"{1-t:.5f}*spout+{t:.5f}*cup+({adjust:.5f})"
    show(stream,(start,until))
    return stream


def build(scene,cast,room,props,plan):
    b,rows,end=(plan[k] for k in ("beats","lines","end"))
    c=coll("21 Purple party and game-night practicals")
    violet=emit_mat("Crunk bright neon violet",srgb("C378FF"),3.7)
    pink=emit_mat("Crunk grapes pink highlights",srgb("FF72C9"),2.7)
    blue=emit_mat("Crunk electric orchid blue",srgb("7C83FF"),3.2)
    milk=color("Painted white milk drops","F3E9EF")
    rng=random.Random(212151)
    mir=cast["Mir"]
    for name,f,palette,n,span in (
        ("Grape lightning entrance",b["morph"],(violet,pink,blue),24,19),
        ("Grape confidence clicks in",b["crunk"]-2,(violet,blue),19,14),
        ("Rave activation lightning",b["party"],(violet,pink,blue),37,26),
        ("Milk resets Mir",b["deflate"],(milk,blue),24,18),
    ):
        center=world(scene,mir["Torso"],f).translation+Vector((0,0,.44))
        burst(c,name,f,center,palette,2120+n,radius=1.07,count=n,length=span)

    aura=empty("Crunk Mir eyeglow",c,(0,0,.0),mir["Head"],.03)
    for x in (-.087,.087):
        sphere("Purple illuminated pupil",c,.021,(x,-.195,.211),violet,aura,scale=(1.14,.35,.69),segs=10)
    show(aura,(b["crunk"],b["party"]),(b["party"],b["deflate"]))

    # Smooth 0.8 Hz, deliberately low contrast pulses. The room never cuts to black.
    for i,(loc,target,tint) in enumerate((
        ((-2.85,.53,3.38),(0,1.08,1.2),(.64,.20,1.)),
        ((2.73,-.72,3.35),(.4,.64,1.2),(.32,.34,1.)),
        ((2.97,2.86,3.30),(0,-.10,1.0),(1.,.24,.64)),
    )):
        lamp=light(c,"Purple game-night wash",loc,target,0,3.28,tint,False)
        for a,z in ((1,b["rewind"]),(b["party"],b["deflate"])):
            for f in range(a,z,13):
                u=f-a
                amount=(320+61*math.sin(u*.153+i*.88))*(.83 if f==1 else 1)
                A.key(lamp.data,"energy",f,amount,"BEZIER")
            A.key(lamp.data,"energy",z,0,"CONSTANT")
        A.key(lamp.data,"energy",b["party"]-1,0,"CONSTANT")
    for base in room["warm_lights"]:
        nominal=base.data.energy
        for f,power in ((1,.29),(b["rewind"],1),(b["party"]-1,1),(b["party"],.31),
                        (b["deflate"]-1,.31),(b["reset"],1)):
            A.key(base.data,"energy",f,nominal*power,"BEZIER" if f>=b["deflate"]-1 else "CONSTANT")

    # Spatial rings cast by the deck, with sufficient separation from the people.
    for j,f in enumerate((b["party"],b["party"]+14,b["party"]+28)):
        obj=torus("Expanding grape party speaker ring",c,.61,.016,(.70,-.41,1.01+.18*j),
                  (violet,pink,blue)[j],None,seg=38,rseg=5)
        show(obj,(f,f+29))
        A.key(obj,"scale",f,(.40,.40,.50),"LINEAR")
        A.key(obj,"scale",f+28,(4.,4.,.17),"LINEAR")
        A.key(obj,"location",f,(.70,-.41,.84+.27*j),"LINEAR")
        A.key(obj,"location",f+28,(.70,-.41,1.92+.25*j),"LINEAR")

    haze=empty("Soft violet DJ booth sparkle",c,(.67,-.32,1.06))
    for i in range(34):
        a=i*math.tau/13
        radius=.57+.58*(i%7)/7
        p=(radius*math.cos(a),radius*math.sin(a),rng.uniform(-.12,1.45))
        ob=box("Spinning purple party glitter",c,(.033,.079,.017),p,(blue,pink,violet)[i%3],haze,
               bevel=.003,rot=(.7,1.1*i,a))
        ob["noclip"]=True
    show(haze,(1,b["rewind"]),(b["table_dj"],b["deflate"]))
    for f in (1,b["freeze"] if "freeze" in b else b["cold_freeze"],b["table_dj"],b["deflate"]):
        A.key(haze,"rotation_euler",f,(0,0,rng.uniform(0,6)),"LINEAR")

    sweat_root=empty("Mir freeze-up cartoon sweat",c,(0,0,0),mir["Head"],.03)
    from .util import cyl
    for j,(x,y,z) in enumerate(((-.190,-.161,.266),(.199,-.155,.248),(.162,-.219,.165),(-.168,-.219,.122))):
        drop=sphere("Big round sweat bead",c,.028,(x,y,z),blue,sweat_root,scale=(.84,.64,1.45),segs=12)
        for a,z0 in ((b["sweat"],rows[4]["f0"]),(b["panic"],b["black"])):
            for i,f in enumerate(range(a+j*2,z0,10)):
                A.key(drop,"location",f,(x,y,z-.056*(i%3)),"LINEAR")
    show(sweat_root,(b["sweat"],rows[4]["f0"]),(b["panic"],b["black"]))
    milk_stream(c,scene,props["milk"].root,props["cup"].root,b["pour"]+2,b["pour"]+15)
    return c
