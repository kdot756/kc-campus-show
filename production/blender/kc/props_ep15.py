"""The working chip and the practical objects passed through the episode."""
import math

import bpy
from mathutils import Vector

from . import anim as A
from .props_ep09 import textbook
from .props_ep12 import Carried
from .props_ep14 import mug
from .rig import srgb, torus
from .sets_ep04 import color
from .sets_ep06 import label
from .util import box, cyl, emit_mat, empty, sphere

FRONT = (math.pi/2,0,0)


def chip(col):
    root = empty("900Hz chip · one working prop", col, size=.09)
    board = color("Chip purple printed board", "4E2877", rough=.34, metal=.17)
    black = color("Salvaged battery dark purple", "2D213B")
    gold = color("Soldered copper", "DD9C62", metal=.6)
    foil = color("Recycled foil", "BCC6D4", rough=.25, metal=.75)
    violet = emit_mat("900Hz chip active core",srgb("AE31FA"),3.1)
    bright = emit_mat("Chip pale diagnostic hotspot",srgb("ECC3FF"),4.25)
    box("Purple microchip epoxy board",col,(.294,.050,.211),(0,0,0),board,root,bevel=.026)
    box("Scrap aluminum backing",col,(.236,.022,.177),(0,.029,-.011),foil,root,bevel=.010)
    box("Dark battery housing",col,(.121,.027,.119),(.023,-.034,.004),black,root,bevel=.011)
    box("Purple receiver core",col,(.087,.019,.090),(.021,-.052,.002),violet,root,bevel=.016)
    box("Receiver core light",col,(.035,.009,.035),(.020,-.064,.002),bright,root,bevel=.008)
    for x in (-.122,-.085,-.048,.058,.111):
        for z in (-.069,.069):
            box("Hand-soldered copper contact",col,(.019,.013,.023),(x,-.030,z),gold,root,bevel=.005)
    for turn in range(3):
        torus("Reclaimed copper coil",col,.031,.006,(-.080+.015*turn,-.041,.013),gold,root,
              rot=(0,math.pi/2,0),seg=14,rseg=4)
    return Carried(root)


def foil_wrapper(col):
    root = empty("KC's empty sandwich wrapper",col,size=.09)
    silver = color("Crinkled wrapper silver", "DFDAD1", rough=.46, metal=.51)
    crimson = color("Spicy sandwich wrapper red ink", "B83643")
    box("Empty foil wrapper",col,(.334,.252,.010),(0,0,0),silver,root,bevel=.006,rot=(0,0,.17))
    for r in range(5):
        box("Crinkled silver ridge",col,(.048,.219,.007),(-.117+r*.054,.002,.011),silver,root,
            bevel=.004,rot=(-.055+(r%3)*.045,.16*(r%2),.17))
    label(col,"Sandwich wrapper print","SPICY",(0,-.023,.017),.046,crimson,root,rotation=(0,0,.17))
    return root


def sandwich(col):
    root = empty("Half-eaten spicy chicken sandwich",col,size=.08)
    toast = color("Sandwich golden brioche", "BE7436")
    bun = color("Sandwich golden underside", "D69147")
    crust = color("Chicken crunchy paprika breading", "AA4F26")
    pickle = color("Spicy sandwich pickle green", "82954E")
    cyl("Brioche heel",col,.123,.046,(0,0,-.041),bun,root,verts=16,bevel=.016)
    for x,y,h in ((-.064,-.038,.045),(.041,-.044,.048),(.073,.035,.043),(-.041,.052,.045),(0,0,.049)):
        sphere("Cragged chicken crust",col,1,(x,y,-.008),crust,root,scale=(.076,.074,h),segs=8)
    for x in (-.032,.055):
        cyl("Ripple-cut pickle",col,.036,.013,(x,-.027,.034),pickle,root,verts=11,bevel=.003)
    sphere("Toasted sandwich crown",col,1,(0,.005,.048),toast,root,scale=(.133,.124,.051),segs=13)
    bite = empty("Bite track",col,(-.090,-.073,.062),root,.02)
    return Carried(root), bite


def phone(col):
    root = empty("Wayne's phone", col, size=.075)
    case = color("Wayne phone matte charcoal", "303A55", rough=.37)
    frame = color("Wayne phone satin metal lip", "8897B7", metal=.43)
    back = color("Photo card muted sea green", "67A4A8")
    skin = color("Phone portrait amber-brown skin", "A87358")
    hair = color("Phone portrait black waves", "352A39")
    shirt = color("Phone portrait berry sweatshirt", "A4608D")
    white = emit_mat("Phone bright LCD symbols", srgb("E5F8F4"),.7)
    box("Phone shell",col,(.163,.036,.296),(0,0,0),case,root,bevel=.021)
    box("Phone thin satin bezel",col,(.151,.017,.278),(0,-.019,0),frame,root,bevel=.016)
    box("Phone photo card",col,(.133,.008,.242),(0,-.030,-.009),back,root,bevel=.011)
    box("Phone portrait neck and shoulders",col,(.093,.006,.057),(0,-.036,-.073),shirt,root,bevel=.015)
    sphere("Phone portrait dark hair",col,1,(0,-.036,.025),hair,root,scale=(.049,.005,.057),segs=12)
    sphere("Phone portrait face",col,1,(.006,-.041,.015),skin,root,scale=(.033,.004,.041),segs=12)
    for x in (-.006,.019):
        box("Photo eyes",col,(.005,.002,.003),(x,-.046,.019),hair,root,bevel=0)
    label(col,"Phone gallery label","BIO LAB",(0,-.039,.101),.016,white,root,rotation=FRONT)
    return Carried(root)


def soda(col):
    root = empty("Wayne's Diet Dr. Kelp can",col,size=.075)
    metal = color("Diet Dr. Kelp aluminum", "E3E0C8", rough=.28, metal=.53)
    teal = color("Diet Dr. Kelp sea green can", "389484", rough=.31, metal=.26)
    navy = color("Diet Dr. Kelp dark ink", "194647")
    cream = color("Diet Dr. Kelp bright cream type", "ECECC1")
    cyl("Sea green printed soda can",col,.068,.201,(0,0,0),teal,root,verts=20,bevel=.013)
    for z in (-.102,.101):
        torus("Soda can rolled aluminum rim",col,.061,.006,(0,0,z),metal,root,seg=20,rseg=5)
    cyl("Open can aluminum top",col,.060,.011,(0,0,.097),metal,root,verts=22)
    sphere("Open can black mouth",col,1,(0,-.026,.105),navy,root,scale=(.020,.015,.003),segs=10)
    torus("Popped soda pull tab",col,.023,.003,(0,.018,.108),metal,root,seg=16,rseg=4)
    box("Soda print panel",col,(.114,.005,.111),(0,-.068,.006),navy,root,bevel=.018)
    for words,z,size in (("DIET",.038,.020),("DR. KELP",.009,.019),("ZERO SUGAR",-.028,.010)):
        label(col,"Soda ink "+words,words,(0,-.073,z),size,cream,root,rotation=FRONT)
    return Carried(root)


def heart(name, col, parent, center, scale, mat):
    mx,my,mz = center
    vertices = []
    for i in range(36):
        a = math.tau * i / 36
        x = math.sin(a)**3
        z = (13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))/17
        vertices.append((mx+scale*x,my,mz+scale*z))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],[tuple(reversed(range(len(vertices))))])
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name,mesh)
    col.objects.link(obj)
    obj.parent = parent
    return obj


def eyes(actor):
    head = actor["Head"]
    collection = head.users_collection[0]
    violet = emit_mat("Purple heart-eye decal",srgb("B94DFF"),2.2)
    edge = emit_mat("Pink inlay on heart-eye decal",srgb("F3B3FC"),1.9)
    root = empty(actor.name+" two-dimensional heart eyes",collection,(0,0,0),head,.04)
    for index,x in enumerate((-.076,.076)):
        heart(f"{actor.name} purple eye {index+1}",collection,root,(x,-.191,.210),.058,violet)
        sphere("Small heart reflection",collection,1,(x-.016,-.193,.234),edge,root,scale=(.011,.003,.008),segs=8)
    return root


def sweat(actor):
    collection = actor["Head"].users_collection[0]
    root = empty(actor.name+" visible cartoon sweat",collection,(.156,-.137,.269),actor["Head"],.025)
    blue = emit_mat("Light blue panic sweat",srgb("59C4FB"),1.0)
    for x,z,size in ((0,0,.031),(.018,-.067,.019)):
        sphere("Panic sweat streak",collection,1,(x,0,z),blue,root,scale=(size,.012,size*1.59),segs=8)
    return root


def build(col):
    snack, snip = sandwich(col)
    return dict(
        chip=chip(col), wrapper=foil_wrapper(col), sandwich=snack, bite_mark=snip, phone=phone(col),
        soda=soda(col), mug=mug(col), law=Carried(textbook(col,"KC's 800-page Business Law textbook")),
        code=Carried(textbook(col,"Michael's blue RA Code book",binder=True)),
    )
