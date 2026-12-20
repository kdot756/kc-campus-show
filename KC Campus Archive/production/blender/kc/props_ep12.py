"""Snow Day hero props. Each handoff uses one visible object and a timed constraint."""

import math

from mathutils import Matrix

from . import anim as A
from .props_ep09 import ribbon, textbook
from .rig import srgb, torus
from .sets_ep04 import color as paint
from .sets_ep06 import label
from .util import box, cyl, emit_mat, empty, mat, sphere


class Carried:
    def __init__(self, root):
        self.root = root

    def hand(self, actor, side, frame, until=None, *, offset=(0,0,0), rotation=(0,0,0)):
        return self.attach(actor.hand(side),frame,until,offset=offset,rotation=rotation,
                           name=f"{actor.name} {side} grip")

    def attach(self, target, frame, until=None, *, offset=(0,0,0), rotation=(0,0,0),name="Attached prop"):
        prop = self.root
        grip = empty(prop.name + " grip", prop.users_collection[0], offset, target, size=.05)
        grip.rotation_euler = A.rad(rotation)
        link = prop.constraints.new("CHILD_OF")
        link.name = name
        link.target = grip
        link.inverse_matrix=Matrix.Identity(4)
        link.set_inverse_pending=False
        for f,v in ((1,0.),(frame-1,0.),(frame,1.)):
            if f >= 1:
                link.influence=v
                link.keyframe_insert("influence",frame=f)
        if until is not None:
            for f,v in ((until-1,1.),(until,0.)):
                link.influence=v
                link.keyframe_insert("influence",frame=f)
        for curve in A.fcurves(prop):
            if curve.data_path.endswith(".influence"):
                for point in curve.keyframe_points:
                    point.interpolation="CONSTANT"
        self.at(frame,(0,0,0))
        return grip

    def at(self, frame, position, rotation=(0,0,0), interpolation="CONSTANT"):
        A.key(self.root,"location",frame,position,interpolation)
        A.key(self.root,"rotation_euler",frame,rotation,interpolation)

    def visible(self, start, stop):
        if start > 1:
            A.hide(self.root,1,True)
        A.hide(self.root,start,False)
        A.hide(self.root,stop,True)


def shovel(col,name,tone):
    root=empty(name,col)
    plastic=paint(name+" molded plastic",tone,rough=.35)
    shade=paint(name+" reinforced blade", "2C4B75" if tone=="427FBF" else "AA5237",rough=.40)
    shaft=paint("Shovel aluminum shafts","BBC5C8",rough=.35,metal=.52)
    black=paint("Shovel grip dark rubber","2B3441",rough=.54)
    cyl("Aluminum shovel shaft",col,.031,1.09,(0,0,-.48),shaft,root,verts=16)
    box("Shovel blade scooped face",col,(.46,.095,.343),(0,0,-1.121),plastic,root,bevel=.035,rot=(.09,0,0))
    box("Shovel leading wear edge",col,(.463,.043,.046),(0,-.037,-1.293),shade,root,bevel=.012)
    for x in (-.157,-.079,0,.079,.157):
        box("Shovel molded blade rib",col,(.021,.025,.233),(x,-.055,-1.108),shade,root,bevel=.007)
    for x in (-.087,.087):
        box("Snow shovel D grip side",col,(.033,.058,.133),(x,0,.055),plastic,root,bevel=.012,rot=(0,x*3.0,0))
    cyl("Snow shovel hand grip",col,.031,.178,(0,0,.122),black,root,axis="X",verts=16)
    return Carried(root)


def drone(col):
    root=empty("Meteorology club heat drone",col)
    gold=paint("Drone warning yellow molded housing","F4AD20",rough=.33)
    carbon=paint("Drone matte graphite","242D37",rough=.37)
    brass=paint("Aircraft motor aluminum","718B98",rough=.26,metal=.63)
    ice=emit_mat("Drone magnetic coils blue",srgb("31BBFF"),3.4)
    red=emit_mat("Receiver overload amber red",srgb("FF412E"),3.8)
    paper=paint("Weather drone lettering","233648")
    box("Yellow thermal drone fuselage",col,(.64,.49,.22),(0,0,0),gold,root,bevel=.058)
    box("Drone graphite underbody",col,(.63,.41,.108),(0,0,-.139),carbon,root,bevel=.027)
    box("Drone receiver housing",col,(.23,.175,.148),(0,-.216,.103),carbon,root,bevel=.031)
    vents=[]
    for x in (-.070,0,.070):
        lamp=box("Receiver red diagnostic",col,(.031,.011,.051),(x,-.311,.120),red,root,bevel=.005)
        vents.append(lamp)
    label(col,"Thermal drone case lettering","MET / 74",(0,.055,.119),.089,paper,root)
    for side in (-1,1):
        for i in range(3):
            torus("Neon blue thermal coil",col,.082,.011,(side*(.177+.034*i),-.097,-.185),
                  ice,root,rot=(0,math.pi/2,0),seg=18,rseg=5)
    rotors=[]
    for side in (-1,1):
        for fore in (-1,1):
            box("Drone graphite outrigger",col,(.523,.104,.063),(side*.38,fore*.196,.011),carbon,root,
                bevel=.020,rot=(0,0,side*fore*.46))
            cyl("Weather drone motor",col,.083,.092,(side*.66,fore*.34,.071),brass,root,verts=16,bevel=.009)
            pivot=empty("Rotor spinning pivot",col,(side*.66,fore*.34,.134),root,size=.06)
            cyl("Rotor spinner cap",col,.038,.028,(0,0,0),gold,pivot,verts=12)
            for a in (0,math.pi/2):
                box("Rotor blade",col,(.088,.419,.017),(0,0,-.013),carbon,pivot,
                    bevel=.007,rot=(0,0,a))
            rotors.append((pivot,side*fore))
    return Carried(root),rotors,vents


def remote(col,actor):
    root=empty("Mir thermal drone remote",col,(.012,-.094,.023),actor.hand("L"),.04)
    charcoal=paint("Remote rubberized graphite","25313F",rough=.43)
    silver=paint("Remote panel silver","8599AE",rough=.36,metal=.25)
    led=emit_mat("Remote cyan temperature display",srgb("68D5DF"),1.55)
    button=paint("Remote emergency switch red","E08155",rough=.33)
    box("Meteorology remote body",col,(.25,.078,.329),(0,0,0),charcoal,root,bevel=.026)
    box("Remote stamped control panel",col,(.211,.012,.280),(0,-.043,0),silver,root,bevel=.014)
    box("Remote temperature display",col,(.127,.011,.072),(0,-.051,.074),led,root,bevel=.008)
    for x in (-.054,.054):
        cyl("Remote rubber control thumb stick",col,.025,.025,(x,-.062,-.044),charcoal,root,axis="Y",verts=12)
    cyl("Remote glowing push button",col,.016,.021,(0,-.064,-.098),button,root,axis="Y",verts=12)
    cyl("Remote high gain antenna",col,.013,.137,(.080,.0,.208),charcoal,root,verts=10,rot=(0,-.16,0))
    return root


def drinks(col, cast):
    warm=paint("Wayne's terracotta mug glaze","AF6740",rough=.31)
    coffee=paint("Inside coffee mug","4A2B23",rough=.42)
    mug=empty("Wayne's hot mug",col,(.012,-.095,.025),cast["Wayne"].hand("R"))
    mug.rotation_euler.x=.77
    cyl("Ceramic mug",col,.102,.197,(0,0,.069),warm,mug,verts=24,bevel=.013)
    cyl("Mug hot coffee surface",col,.088,.008,(0,0,.170),coffee,mug,verts=22)
    torus("Mug rounded lip",col,.093,.009,(0,0,.173),warm,mug,seg=24,rseg=7)
    torus("Mug ceramic handle",col,.059,.015,(.123,.0,.078),warm,mug,rot=(math.pi/2,0,0))
    steam=mat("Wayne warm white steam",srgb("D7F2F3"),rough=.9,alpha=.44)
    for x in (-.033,.039):
        ribbon(col,"Steaming coffee curl",mug,
               [(x+math.sin(i*.62)*.026,.003+.023*math.sin(i*.30),.169+i*.017) for i in range(17)],.009,steam)
    frost=paint("Chloe's frozen coffee ice","B7DCE5",rough=.27)
    pale=paint("Frozen latte with milk","CFB99E",rough=.34)
    lid=paint("Iced cup white lid","E8F1F3",rough=.37)
    mint=paint("Iced drink dark teal straw","377879")
    cup=empty("Chloe's frozen iced latte",col,(.008,-.103,.010),cast["Chloe"].hand("R"))
    cup.rotation_euler.x=.86
    cyl("Tapered glazed transparent frozen cup",col,.082,.243,(0,0,.026),frost,cup,r2=.109,verts=20,bevel=.006)
    cyl("Frozen-solid iced latte block",col,.086,.173,(0,-.005,.042),pale,cup,r2=.097,verts=16,bevel=.006)
    cyl("Translucent white plastic iced drink lid",col,.115,.035,(0,0,.156),lid,cup,verts=22,bevel=.009)
    cyl("Green straw sticking out of frozen drink",col,.013,.17,(0,-.006,.229),mint,cup,verts=12,rot=(0,.091,0))
    for i in range(5):
        a=i*math.tau/5
        cyl("Latte rim icicle",col,.002,.08+i*.007,(.10*math.cos(a),.10*math.sin(a),.105-i*.002),
            frost,cup,r2=.015,verts=5)
    return mug,cup


def books(col, cast):
    law=Carried(textbook(col,"Business Law · maroon textbook"))
    code=textbook(col,"Michael's blue RA Code book",(.019,-.124,.021),cast["Michael"].hand("L"),binder=True)
    code.rotation_euler=A.rad((61,3,2))
    return law,code


def watch(col,cast):
    cuff=cast["Dean"]["ArmL"]
    graphite=paint("Dean Vance's dark watch strap","303335")
    bronze=paint("Dean's polished wristwatch bezel","AD8551",metal=.63)
    dial=paint("Dean's cream wristwatch dial","ECE0B7")
    box("Watch band under suit cuff",col,(.306,.317,.045),(0,0,-.501),graphite,cuff,bevel=.011)
    cyl("Director's wristwatch",col,.062,.037,(0,-.167,-.505),bronze,cuff,axis="Y",verts=22,bevel=.004)
    cyl("Wristwatch dial",col,.051,.010,(0,-.192,-.505),dial,cuff,axis="Y",verts=22)
    box("Watch hand",col,(.006,.006,.037),(.004,-.201,-.494),graphite,cuff,bevel=0,rot=(0,-.35,0))
