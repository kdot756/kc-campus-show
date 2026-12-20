"""Editable midterm props on the same sockets as the returning show assets."""
import math

from . import props
from .props_ep09 import textbook
from .props_ep12 import Carried
from .props_ep14 import mug
from .props_ep20 import phone
from .rig import srgb
from .sets_ep04 import color
from .sets_ep06 import label
from .util import box, cyl, emit_mat, empty, sphere

PIZZA = (1.17,-.56,.604)
BOOK_REST = (.22,-.28,.677)
CODE_REST = (-1.78,.05,.056)


def two_tone_book(col, name, title, hue):
    root = empty(name,col)
    cover = color(name+" enamel",hue)
    pages = color(name+" paper","E3D4B2")
    ink = color(name+" gold","F6D58B")
    box(name+" page block",col,(.395,.31,.051),(0,0,0),pages,root,bevel=.007)
    for z in (-.033,.033):
        box(name+" hardcover",col,(.426,.34,.016),(0,0,z),cover,root,bevel=.007)
    box(name+" spine",col,(.024,.34,.063),(-.203,0,0),cover,root,bevel=.006)
    label(col,name+" title",title,(0,.045,.043),.040,ink,root)
    return Carried(root)


def open_law(col):
    normal = textbook(col,"KC maroon Business Law textbook")
    open_root = empty("Business Law opened on desk",col)
    maroon = color("Open Business Law maroon cloth","5A2535")
    ivory = color("Open Business Law cream paper","E6D3AD")
    brown = color("Open Business Law print","654F57")
    box("Open book maroon covers",col,(.83,.41,.024),(0,0,-.053),maroon,open_root,bevel=.009)
    for side in (-1,1):
        x = .207*side
        box("Book bound half",col,(.406,.377,.098),(x,0,0),ivory,open_root,bevel=.011,
            rot=(0,side*-.055,0))
        for y in (-.102,-.073,-.044,-.015,.014):
            box("Fine Business Law print",col,(.279,.004,.002),(x,y,.057),brown,open_root,bevel=0)
    label(col,"Read from the handbook","NOTICE POLICY",(.207,.104,.057),.033,brown,open_root)
    label(col,"Business Law open section","CHAPTER 11",(-.207,.104,.057),.032,brown,open_root)
    return Carried(normal), open_root


def booster(col):
    root = empty("Mir Flash-Cram Brain-Wave Booster",col)
    deck = color("Booster brushed case","283440",metal=.45)
    edge = color("Booster transformer copper","C77333",metal=.50)
    tape = color("Booster duct tape","B5ABB4",metal=.16)
    can_mats = (color("Energy can blue","315DF7",metal=.37),color("Energy can coral","D43561",metal=.37))
    cyan = emit_mat("Booster active blue lens",srgb("46D6FF"),2.1)
    box("Booster scuffed base",col,(.53,.33,.072),(0,0,.04),deck,root,bevel=.019)
    box("Sealed salvaged transformer",col,(.23,.24,.205),(-.106,.018,.17),deck,root,bevel=.022)
    for ix in range(5):
        box("Visible burnt copper bands",col,(.021,.135,.177),(-.184+ix*.036,-.103,.161),edge,root,bevel=.007)
    for i,m in enumerate(can_mats):
        x = .075+i*.122
        cyl("Energy drink cell",col,.048,.225,(x,-.072,.175),m,root,verts=16)
        cyl("Can silver rim",col,.048,.018,(x,-.072,.292),tape,root,verts=16)
        box("Duct tape bridge",col,(.126,.026,.05),(x,-.124,.195),tape,root,bevel=.005)
    cyl("Recycled desk lamp stem",col,.021,.43,(0,.124,.275),edge,root,verts=12,rot=(0,.19,0))
    cyl("Booster lamp shade",col,.117,.117,(.075,.122,.482),deck,root,verts=14,r2=.074,rot=(0,.42,0))
    cyl("Lamp aperture",col,.087,.012,(.052,.122,.428),cyan,root,verts=14,rot=(0,.42,0))
    label(col,"Booster tape label","FLASH-CRAM",(-.07,-.132,.274),.038,tape,root,rotation=(math.pi/2,0,0))
    return Carried(root)


def slice_mesh(col,name):
    root = empty(name,col)
    crust = color("Baked pizza end crust","B97636")
    cheese = color("Pizza warm mozzarella","F9BB45")
    pepperoni = color("Pizza baked pepperoni","C24238")
    # Tapered layered slice, tip faces forward.
    import bpy
    w = .112
    verts = [(-w,.12,0),(w,.12,0),(0,-.19,0),(-w,.12,.042),(w,.12,.042),(0,-.19,.030)]
    mesh = bpy.data.meshes.new(name+" wedge")
    mesh.from_pydata(verts,[],[(2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)])
    mesh.update()
    body = bpy.data.objects.new(name+" triangular base",mesh)
    col.objects.link(body)
    body.parent = root
    mesh.materials.append(cheese)
    box(name+" crust lip",col,(.229,.052,.058),(0,.120,.021),crust,root,bevel=.020)
    for x,y,r in ((-.045,.068,.026),(.048,.066,.027),(.008,-.035,.025),(0,-.105,.018)):
        cyl(name+" pepperoni",col,r,.008,(x,y,.048),pepperoni,root,verts=12)
    return Carried(root)


def build(col, cast):
    law, opened = open_law(col)
    pizza = props.pizza_box(col,"Campus Slice pizza carton",PIZZA,rot=-.12,open_=True)
    import bpy
    for child in list(pizza.children):
        if "_Slice" in child.name or "_Pep" in child.name:
            bpy.data.objects.remove(child,do_unlink=True)
    pizza.scale.x = 1.44
    pizza.scale.y = 1.20
    mug_root = mug(col)
    plug = empty("Lab 4 cable plug",col)
    rubber = color("Bakelite plug","252C34")
    gold = color("Plug terminal brass","C1A370",metal=.55)
    box("Plug body",col,(.127,.119,.139),(0,0,0),rubber,plug,bevel=.019)
    for y in (-.037,.037):
        box("Plug prong",col,(.085,.020,.039),(.085,y,.005),gold,plug,bevel=.003)
    highlighter = empty("KC yellow highlighter",col)
    fluorescent = color("Highlighter yellow","FFE872")
    box("Highlighter pen",col,(.043,.165,.042),(0,0,0),fluorescent,highlighter,bevel=.010)
    return dict(law=law,opened=opened,code=Carried(textbook(col,"Michael blue RA Code",binder=True)),
                astro=two_tone_book(col,"Terry astrophysics hardcover","ASTROPHYSICS","273E7C"),
                syllabus=two_tone_book(col,"Wayne chemistry syllabus binder","CHEM 101","40544B"),
                phone=phone(col,"Wayne phone - same chem class profile","wayne_chem.png","B45A51"),
                booster=booster(col),pizza=pizza,mug=mug_root,plug=Carried(plug),highlighter=Carried(highlighter),
                slice_a=slice_mesh(col,"Pepperoni slice A"),slice_b=slice_mesh(col,"Pepperoni slice B"))
