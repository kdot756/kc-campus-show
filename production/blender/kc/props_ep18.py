"""Readable handhelds, candy, cans and one-world-transform grip transfers."""
import math

import bpy
from mathutils import Matrix, Vector

from . import anim as A
from .rig import srgb
from .sets_ep04 import color
from .sets_ep06 import label
from .sets_ep18 import CHARGE, FRONT, TABLE
from .util import box, coll, cyl, emit_mat, empty, sphere

CAN_SPOTS = ((1.49,-.23,TABLE[2]+.111),(1.15,-.25,TABLE[2]+.111))
SWITCH_DOCK = (2.88,1.66,CHARGE[2]+.044)
PHONE_DOCK = (2.985,1.94,CHARGE[2]+.018)
PORT = (3.13,2.009,CHARGE[2]+.043)


def world(scene, obj, frame):
    scene.frame_set(frame)
    return obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.copy()


def keyed_transform(obj, frame, matrix, interpolation="CONSTANT"):
    loc, rot, scale = matrix.decompose()
    A.key(obj,"location",frame,loc,interpolation)
    A.key(obj,"rotation_euler",frame,rot.to_euler("XYZ"),interpolation)
    A.key(obj,"scale",frame,scale,interpolation)


def line_curve(name, col, points, tint, radius, parent=None):
    data = bpy.data.curves.new(name,"CURVE")
    data.dimensions, data.resolution_u = "3D", 6
    data.bevel_depth, data.bevel_resolution = radius, 3
    spline = data.splines.new("BEZIER")
    spline.bezier_points.add(len(points)-1)
    for item, coordinates in zip(spline.bezier_points,points):
        item.co = coordinates
        item.handle_left_type = item.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name,data)
    col.objects.link(obj)
    obj.parent = parent
    data.materials.append(tint)
    return obj


class Hero:
    def __init__(self, name, col, loc=(0,0,0), rot=(0,0,0)):
        self.root = empty(name,col,loc)
        self.root.rotation_euler = rot
        self.history = []

    def rest(self, f, pos, rot=(0,0,0), interpolation="CONSTANT"):
        A.key(self.root,"location",f,pos,interpolation)
        A.key(self.root,"rotation_euler",f,rot,interpolation)
        A.key(self.root,"scale",f,(1,1,1),interpolation)

    def _influence(self, link, frame, value):
        link.influence = value
        link.keyframe_insert("influence",frame=frame)
        A.set_interp(self.root,link.path_from_id("influence"),frame,"CONSTANT")

    def attach(self, scene, target, frame, *, matrix=None, notes="pickup"):
        """Switch a resting or released prop to a socket with no change of world matrix."""
        current = matrix if matrix is not None else world(scene,self.root,frame)
        socket = world(scene,target,frame)
        keyed_transform(self.root,frame,current)
        link=self.root.constraints.new("CHILD_OF")
        link.name, link.target = target.name, target
        link.inverse_matrix = socket.inverted()
        link.set_inverse_pending = False
        if frame>1:
            self._influence(link,1,0.)
            self._influence(link,frame-1,0.)
        self._influence(link,frame,1.)
        self.history.append(dict(action=notes,f=frame,target=target.name,constraint=link.name,
                                 grip_error=round((current.translation-socket.translation).length,5)))
        return link

    def release(self, scene, link, frame, *, interpolation="BEZIER"):
        """Keep the evaluated transform from the held state at the release frame."""
        current = world(scene,self.root,frame)
        self._influence(link,frame-1,1.)
        self._influence(link,frame,0.)
        keyed_transform(self.root,frame,current,interpolation)
        self.history.append(dict(action="release",f=frame,target=link.target.name,constraint=link.name))
        return current

    def held(self, scene, actor, side, f, offset=(0,0,0), orient=(0,0,0)):
        socket = actor.hand(side)
        pose = world(scene,socket,f)
        loc = pose @ Vector(offset)
        # Start at the requested world orientation. Subsequent motion follows the hand.
        matrix = Matrix.Translation(loc)
        matrix @= Matrix.Rotation(math.radians(orient[2]),4,"Z")
        matrix @= Matrix.Rotation(math.radians(orient[1]),4,"Y")
        matrix @= Matrix.Rotation(math.radians(orient[0]),4,"X")
        return self.attach(scene,socket,f,matrix=matrix,notes="held from entry")


def controller(col, name, palette, *, handheld=False, loc=(0,0,0), rot=(0,0,0)):
    hero = Hero(name,col,loc,rot)
    root=hero.root
    shell=color(name+" textured graphite","292535",rough=.41)
    screen=emit_mat(name+" electric screen",srgb("254C73"),1.25)
    colors=[color(name+" side "+tone,tone,rough=.44) for tone in palette]
    bright=color(name+" legends","EADDBF")
    if handheld:
        box(name+" body",col,(.49,.070,.216),(0,0,0),shell,root,bevel=.028)
        box(name+" glass",col,(.337,.014,.169),(0,-.039,0),screen,root,bevel=.012)
        for side, tone in zip((-1,1),colors):
            box(name+" colored grip",col,(.079,.074,.218),(side*.204,0,0),tone,root,bevel=.025)
            cyl(name+" thumbstick",col,.019,.014,(side*.205,-.045,.045*side),shell,root,axis="Y",verts=14)
            for dx,z in ((-.013,.010),(.013,.010),(0,.023),(0,-.003)):
                cyl(name+" input button",col,.006,.009,(side*.206+dx,-.044,z-.049*side),bright,root,axis="Y",verts=9)
        for x,z,colr in ((-.075,-.024,colors[0]),(.070,.03,colors[1])):
            box("Handheld game reflection",col,(.051,.004,.045),(x,-.049,z),colr,root,bevel=.003)
        box("Handheld bright platform",col,(.24,.004,.013),(0,-.048,-.053),bright,root,bevel=0)
    else:
        box(name+" pad main housing",col,(.37,.164,.078),(0,0,0),shell,root,bevel=.035)
        for side,tone in zip((-1,1),colors):
            box(name+" textured grip",col,(.125,.146,.085),(side*.148,-.047,-.007),tone,root,
                bevel=.039,rot=(0,0,side*.19))
        for x in (-.117,.120):
            cyl(name+" analog stick",col,.029,.024,(x,.01,.050),shell,root,verts=14,bevel=.004)
            cyl(name+" analog tip",col,.025,.009,(x,.01,.066),bright,root,verts=14)
        for x in (.073,.098,.123):
            cyl(name+" action button",col,.009,.01,(x,.061,.045),colors[1],root,verts=10)
        box(name+" status light",col,(.067,.013,.008),(0,.04,.043),screen,root,bevel=.003)
    return hero


def can(col, name, loc, tone):
    hero=Hero(name,col,loc)
    root=hero.root
    wrap=color(name+" metallic color",tone,rough=.33,metal=.37)
    silver=color("Clean aluminum pull tab","C5C6D2",rough=.33,metal=.59)
    dark=color("Can logos near-black label","171823")
    white=color("Can lettering","F0E1AB")
    cyl(name+" 12 oz can",col,.055,.213,(0,0,0),wrap,root,verts=24,bevel=.008)
    for z in (-.105,.105):
        cyl(name+" aluminum rim",col,.0492,.012,(0,0,z),silver,root,verts=22,bevel=.003)
    cyl(name+" dark scored aperture",col,.015,.003,(-.016,0,.112),dark,root,verts=18)
    tab=box(name+" pull tab",col,(.017,.041,.005),(.011,0,.115),silver,root,bevel=.006)
    label(col,name+" logo","AMP", (0,-.056,.020),.035,white,root,rotation=FRONT)
    label(col,name+" subline","KICK", (0,-.057,-.025),.022,dark,root,rotation=FRONT)
    return hero,tab


def phone(col):
    hero=Hero("Caldie's phone",col)
    root=hero.root
    black=color("Caldie phone obsidian","252133")
    violet=color("Caldie phone shock case","76539C")
    status=emit_mat("Caldie charge display",srgb("6BF2BA"),1.6)
    box("Lavender phone case",col,(.105,.034,.194),(0,0,0),violet,root,bevel=.019)
    box("Phone front glass",col,(.090,.010,.166),(0,-.016,.001),black,root,bevel=.013)
    diag=box("Green charge icon",col,(.045,.005,.031),(0,-.024,-.004),status,root,bevel=.004)
    box("Camera bump",col,(.033,.013,.041),(-.023,.021,.055),black,root,bevel=.006)
    return hero,diag


def candy(col, scene):
    hero=Hero("Michael's neon sour gummy worms",col)
    pouch=color("Lime crinkled gummy pouch","A7EE43",rough=.47,metal=.08)
    black=color("Gummy worm wrapper ink","20302C")
    pink=color("Sour worm candy fuchsia","D55A86",rough=.36)
    orange=color("Sour worm candy tangerine","F78E4D",rough=.36)
    root=hero.root
    box("Crimped lime bag body",col,(.265,.145,.33),(0,0,0),pouch,root,bevel=.032)
    for z in (-.163,.161):
        box("Bag pressed end seam",col,(.272,.080,.025),(0,0,z),pouch,root,bevel=.008)
    box("Open black interior of pouch",col,(.202,.059,.012),(0,0,.175),black,root,bevel=.005)
    box("Dark ink front panel",col,(.213,.006,.189),(0,-.074,.013),black,root,bevel=.008)
    label(col,"Sour worms wrapper brand","SOUR",(0,-.082,.05),.058,pouch,root,rotation=FRONT)
    label(col,"Sour worms name","WORMS",(0,-.082,-.032),.052,pouch,root,rotation=FRONT)
    worm=empty("Gummy worms showing above bag",col,(0,0,.15),root)
    for index, shade in enumerate((pink,orange,pink)):
        x=-.067+.061*index
        line_curve("Visible sour worm",col,((x,-.004,.025),(x+.013,-.004,.059),(x+.037,-.003,.066),
                   (x+.044,-.001,.037)),shade,.009,worm)
    return hero,worm


def build(scene):
    col=coll("06 Controllers, charger, drinks and candy")
    switch=controller(col,"Caldie's violet and mint handheld",("9760DA","58E3CB"),handheld=True)
    kc=controller(col,"KC blue graphite game controller",("4673C1","5D9FE9"))
    mir=controller(col,"Mir brass game controller",("8F682C","E1B466"))
    michael=controller(col,"Michael green game controller",("399472","81CDB0"))
    wayne=controller(col,"Wayne burnt orange game controller",("995B37","E39A4F"),loc=(3.55,-.26,.58))
    cans=[]
    for index,(spot,tone) in enumerate(zip(CAN_SPOTS,("38AEB3","D16B60")),start=1):
        drink,tab=can(col,f"Caldie drink {index}",spot,tone)
        cans.append((drink,tab))
    for n,(x,y,tone) in enumerate(((.97,-.61,"7699C2"),(.16,-.66,"A06585"),(.28,-.12,"B6A546"))):
        can(col,f"Table drink {n}",(x,y,TABLE[2]+.111),tone)
    bag,worms=candy(col,scene)
    mobile,charge_icon=phone(col)
    cable=color("Charger insulation polished ivory","F3EDE6",rough=.38)
    dock=Vector(PHONE_DOCK)
    endpin=tuple(dock+Vector((-.020,.097,.007)))
    cable_in=line_curve("White charging cable connected",col,(PORT,(3.12,2.070,.842),
                          (3.04,2.113,.845),(2.97,2.122,.84),endpin),cable,.0074)
    cable_out=line_curve("White cable loose at end of charge",col,(PORT,(3.12,2.070,.842),
                           (3.035,2.132,.839),(2.931,2.106,.835),(2.901,2.031,.831)),cable,.0074)
    for name,root in (("Charge connector USB-C",cable_in),("Loose USB-C plug",cable_out)):
        tip = endpin if root==cable_in else (2.901,2.031,.831)
        box(name,col,(.038,.049,.019),tip,cable,root,bevel=.005)
    return dict(switch=switch, kc=kc, mir=mir, michael=michael, wayne=wayne, cans=cans, bag=bag,
                worms=worms, phone=mobile, charge_icon=charge_icon,
                cable_connected=cable_in, cable_loose=cable_out, col=col)
