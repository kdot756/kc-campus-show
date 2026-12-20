"""The existing Miller Hall double and corridor, dressed as Terry's room."""

import math

import bpy

from . import props, props_ep02, sets_ep04 as double
from .rig import srgb
from .sets import point
from .sets_ep04 import color, light, solid
from .sets_ep06 import label
from .util import box, cyl, empty

DOOR_X, HALL_WALL, HALL_Y = double.DOOR_X, double.HALL_WALL, -4.31
FRIDGE = (2.54,-2.30,0)
DRAKE = (-.04,.57,0)
BAG = (-.27,-1.49,0)


def trim_set(room):
    removable = (
        "Brad", "Chad", "RoommateBoundary", "SigningTable", "DormPinboard", "DormCork", "DormNote",
        "NeatFoldedShirt", "Fridge", "SharedMiniFridge", "DormPizza", "CrushedCan", "CrumpledPaper", "MirBag",
    )
    for obj in list(room.objects):
        root = obj
        while root.parent:
            root = root.parent
        if root.name.startswith(removable):
            bpy.data.objects.remove(obj,do_unlink=True)
    for name in ("FridgeFill",):
        lamp = bpy.data.objects.get(name)
        if lamp:
            bpy.data.objects.remove(lamp,do_unlink=True)
    for material_name in ("DoubleWall","DoubleBack","MillerLower","MillerUpper"):
        material = bpy.data.materials[material_name]
        nodes = material.node_tree
        shader = nodes.nodes["Principled BSDF"]
        rgb = tuple(material.diffuse_color)
        for socket in ("Base Color","Normal"):
            for link in list(shader.inputs[socket].links):
                nodes.links.remove(link)
        shader.inputs["Base Color"].default_value = rgb


def wardrobe(room):
    root = empty("Terry Open Closet", room, (-2.49,2.036,0))
    oak = props.wood("Terry Closet Oak",srgb("aa8160"))
    dark = color("Closet Dark Interior","4e5558")
    red = color("Closet Duffel Red","982b33")
    for i,x in enumerate((-.538,.538)):
        solid(f"Closet Side {i}",room,(.062,.77,2.15),(x,0,1.075),oak,root,bevel=.011)
    solid("Closet Back",room,(1.046,.045,2.14),(0,.362,1.07),dark,root,bevel=.005)
    for i,z in enumerate((.055,.51,1.84,2.14)):
        solid(f"Closet Shelf {i}",room,(1.05,.745,.050),(0,0,z),oak,root,bevel=.009)
    door = empty("Closet Open Hinge",room,(-.55,-.36,0),root)
    door.rotation_euler.z = -1.41
    solid("Closet Open Leaf",room,(.52,.062,2.08),(.261,0,1.075),oak,door,bevel=.015)
    cyl("Closet Handle",room,.032,.075,(.433,-.050,1.03),color("Dorm Handle","8c969a",metal=.45),door,axis="Y")
    for j in range(3):
        box(f"Folded Practice Jersey {j}",room,(.37-.016*j,.27,.068),(.23,-.05,.58+.07*j),
            red if j%2 else color("Practice Graphite","343940"),root,bevel=.025)
    for j,x in enumerate((-.245,.125)):
        box(f"Closet Sneaker {j}",room,(.16,.26,.099),(x,-.068,.13),
            color("Closet Shoe Canvas","e4ddd0"),root,bevel=.034)
    cyl("Closet Garment Rail",room,.018,1.01,(0,.02,1.62),color("Closet Rail","909196",metal=.39),root,axis="X")


def banner(room, name, x, mark, width, shade):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(-width/2,0,.21),(width/2,0,.21),(width/2,0,-.13),(0,0,-.25),
                      (-width/2,0,-.13)],[],[(0,1,2,3,4)])
    obj = bpy.data.objects.new(name,mesh)
    room.objects.link(obj)
    obj.location = (x,double.ROOM_BACK-.029,2.18)
    mesh.materials.append(color("Pennant "+shade,shade))
    stripes=color("Pennant Stitch","e8dbb2")
    box(f"{name} Top Hem", room, (width,.015,.029),(0,-.01,.17),stripes,obj,bevel=.003)
    label(room,name+" Lettering",mark,(0,-.022,.015),.110,stripes,obj,(math.pi/2,0,0))


def build():
    room,hall,door,_,_,_ = double.build()
    lamps=bpy.data.collections["Lights"]
    trim_set(room)
    for j,(x,coat) in enumerate(((-2.68,"263c5b"),(2.67,"a04748"))):
        bed=props.loft_bed(room,f"Terry Loft {j+1}",(x,.16,0),math.pi/2 if j else -math.pi/2,srgb(coat))
        for ob in bed.children_recursive:
            if ob.type == "MESH":
                ob["solid"] = True
    wardrobe(room)
    desk=props_ep02.metal_desk(room,"Terry Desk",(1.49,2.11,0),0)
    for ob in desk.children_recursive:
        if ob.type=="MESH":
            ob["solid"]=True
    props.desk_lamp(room,"Terry Desk Lamp",(1.98,2.22,.80),glow=(1.,.53,.25))
    props_ep02.lacrosse_stick(room,"Terry Wall Lacrosse",loc=(.43,2.48,.31),rot_z=.15)
    banner(room,"Miller Lacrosse Pennant",1.51,"MILLER LAX",1.05,"7d293b")
    banner(room,"Friday Practice Pennant",.15,"MILLER",.73,"25496a")
    rug = box("Terry Denim Rug",room,(2.55,2.56,.012),(-.17,.07,.008),
              color("Room Rug Blue","506979",rough=.91),bevel=.010)
    rug["noclip"]=True
    for i,x in enumerate((-1.35,1.01)):
        stripe=box(f"Room Rug Outer Stitch {i}",room,(.030,2.44,.003),(x,.07,.016),
                   color("Room Rug Stitch","86969b"),bevel=.0)
        stripe["noclip"]=True
    fridge=props.mini_fridge(room,"Terry Mini Fridge",FRIDGE,math.pi)
    for obj in fridge.children_recursive:
        if obj.type=="MESH":
            obj["solid"]=True
    trim=color("Room Check Sign Frame","61534a",rough=.59)
    card=color("Room Check Ivory Paper","dedbbc",rough=.78)
    ink=color("Room Check Navy Ink","1f3543",rough=.82)
    sign=empty("Friday Room Checks Notice",hall,(-.89,HALL_WALL-.14,1.96))
    box("Check Notice Frame",hall,(.96,.044,.35),(0,0,0),trim,sign,bevel=.010)
    box("Check Notice Paper",hall,(.90,.014,.291),(0,-.025,0),card,sign,bevel=.005)
    label(hall,"Room Check Header","FRIDAY", (0,-.034,.040),.095,ink,sign,(math.pi/2,0,0))
    label(hall,"Room Check Subhead","ROOM CHECKS",(0,-.034,-.066),.077,ink,sign,(math.pi/2,0,0))
    for lamp in lamps.objects:
        if hasattr(lamp.data,"use_shadow_jitter"):
            lamp.data.use_shadow_jitter=False
    glow=point(lamps,"Drake Ember Bounce",(0,-.31,1.26),0,(1,.22,.047),.39)
    glow.data.use_shadow=False
    light(lamps,"Terry Window Bounce",(-2.22,1.74,2.54),(0,.05,1.21),45,2.55,(.65,.80,1))
    return room,hall,door,glow
