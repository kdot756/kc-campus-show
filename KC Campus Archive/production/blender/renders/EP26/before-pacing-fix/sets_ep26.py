"""Oakridge Library, the exam golem and the cramming-router props."""
import math
import random

from . import rig, sets
from .props_ep18 import Hero, line_curve
from .sets_ep04 import color, light, solid
from .sets_ep06 import label
from .util import box, coll, cyl, emit_mat, empty, sphere

FRONT=(math.pi/2,0,0)
TABLE_Z=.94
ROUTER=(1.43,1.44,TABLE_Z+.006)
COFFEE=(-1.12,2.10,TABLE_Z+.015)
PORT=(2.65,2.05,.07)


def library():
    c=coll("01 Oakridge Library study room")
    oak=color("Library honey oak","9B6E45",rough=.61)
    dark=color("Library dark walnut","503C32")
    cream=color("Library warm plaster","D6CEB9")
    teal=color("Library blue-green upholstery","3B6569")
    white=color("Library off-white ceiling","DBDCD5")
    iron=color("Library steel","58626B",metal=.35)
    floor=sets.floor_mat("Library parquet",rig.srgb("927953"),rig.srgb("B69B73"),kind="planks")
    box("Library floor",c,(11.8,21,.16),(0,2,-.08),floor,bevel=0)["noclip"]=True
    solid("Library left wall",c,(.16,21,4.15),(-5.9,2,2.075),cream)
    solid("Library right wall",c,(.16,21,4.15),(5.9,2,2.075),cream)
    for x in (-3.65,3.65):
        solid("Library back wall",c,(4.55,.17,4.15),(x,10.0,2.075),cream)
    solid("Double-door lintel",c,(2.75,.17,1.42),(0,10,3.44),cream)
    box("Library ceiling",c,(11.8,21,.12),(0,2,4.19),white,bevel=0)
    for side in (-1,1):
        for z in (.13,1.03,3.88):
            box("Library wall moulding",c,(.065,21,.10),(side*5.80,2,z),dark,bevel=.01)
    rng=random.Random(26)
    palette=[color("Library book spine "+h,h) for h in ("864A42","355E71","56744E","C2A25C","72567C","AC7649")]
    for side in (-1,1):
        for y in (-3.3,.4,4.1,7.7):
            x=side*4.97
            shelf=empty("Tall oak bookcase",c,(x,y,0))
            for yy in (-1.43,1.43):
                solid("Bookcase upright",c,(.87,.08,3.42),(0,yy,1.71),oak,shelf)
            box("Bookcase backing",c,(.06,2.86,3.42),(side*.43,0,1.71),dark,shelf,bevel=.012)
            for level in range(6):
                z=.13+level*.57
                box("Oak bookshelf",c,(.87,2.94,.063),(0,0,z),oak,shelf,bevel=.012)
                for j in range(11):
                    height=rng.uniform(.28,.46)
                    box("Shelved library volume",c,(.51,.12+.015*(j%3),height),
                        (-side*.11,-1.24+j*.237,z+.034+height/2),palette[(j+level)%6],shelf,bevel=.006,
                        rot=(math.radians((j%3-1)*3),0,0))
    hinges=[]
    for side in (-1,1):
        hinge=empty("Library exit hinge",c,(side*1.35,9.93,0))
        box("Library double door",c,(1.32,.10,2.75),(-side*.66,0,1.375),dark,hinge,bevel=.027)
        box("Exit door vision panel",c,(.87,.035,1.28),(-side*.66,-.068,1.76),
            color("Door blue glass","74999E",rough=.28),hinge,bevel=.018)
        box("Exit door brass pushbar",c,(.93,.066,.065),(-side*.66,-.103,1.04),iron,hinge,bevel=.015)
        hinges.append(hinge)
    label(c,"Library identity","OAKRIDGE LIBRARY",(0,9.82,3.18),.25,dark,rotation=FRONT)
    label(c,"Late study room sign","FINALS WEEK · QUIET STUDY",(-4.38,9.88,2.35),.15,teal,rotation=FRONT)
    for x in (-5.78,5.78):
        for y in (-2.7,2.1,6.5):
            box("Tall library window frame",c,(.08,2.08,2.27),(x,y,2.39),dark,bevel=.02)
            box("Blue city night outside",c,(.029,1.9,2.08),(x+(.06 if x<0 else -.06),y,2.39),
                emit_mat("City night blue",rig.srgb("2F496B"),.38),bevel=0)
    tables=coll("02 Study furniture")
    table=empty("Main oak study table",tables)
    solid("Main tabletop",tables,(4.65,1.34,.095),(0,1.72,TABLE_Z-.0475),oak,table,bevel=.035)
    for x in (-2.08,2.08):
        for y in (1.23,2.20):
            solid("Study table leg",tables,(.095,.095,.85),(x,y,.425),dark,table,bevel=.018)
    for i,(x,y) in enumerate(((-1.46,.30),(.0,.30),(1.55,.30),(-1.46,3.20),(.0,3.20),(1.55,3.20))):
        chair(tables,f"Oak study chair {i}",(x,y,0),180 if y>2 else 0,oak,teal)
    for x in (-2.8,2.8):
        for y in (5.7,8.1):
            solid("Background study table",c,(2.14,.95,.08),(x,y,.90),oak,bevel=.025)
            for dx in (-.87,.87):
                box("Background table leg",c,(.09,.66,.89),(x+dx,y,.445),dark,bevel=.012)
            for j in range(3):
                box("Stacked reference books",c,(.41,.30,.075),(x-.44,y,.98+j*.074),palette[j],bevel=.008)
    neutral=emit_mat("Fluorescent diffusers",rig.srgb("EBF6EC"),1.0)
    for x in (-3.8,0,3.8):
        for y in (-2,3.5,8):
            box("Fluorescent ceiling fixture",c,(.36,1.70,.085),(x,y,4.07),iron,bevel=.02)
            box("Fluorescent milk glass",c,(.29,1.57,.018),(x,y,4.016),neutral,bevel=.009)
    light(c,"Library face key",(0,-2.0,3.65),(0,1.2,1.25),420,5.2,(1,.93,.78),True)
    light(c,"Library cool fill",(-4.2,2.2,3.45),(.3,2.0,1.0),260,5.6,(.64,.83,1))
    light(c,"Book aisle overhead",(0,7.3,3.5),(0,4,1.4),340,5.6,(.86,1,.90))
    morning=sets.point(c,"Morning warm sunlight",(-4,-2,3.5),0,(1,.74,.42),2.2)
    port=box("Archive brass outlet",c,(.26,.26,.035),PORT,color("Archive outlet brass","B4995B"),bevel=.009)
    label(c,"Archive line label","LAB 4 · 1974",(PORT[0],PORT[1]-.04,.094),.040,dark)
    return c,tables,table,hinges,morning


def chair(c,name,at,yaw,oak,teal):
    root=empty(name,c,at)
    root.rotation_euler.z=math.radians(yaw)
    box(name+" seat",c,(.65,.61,.08),(0,0,.48),teal,root,bevel=.035)
    for x in (-.25,.25):
        for y in (-.22,.22):
            box(name+" leg",c,(.05,.05,.46),(x,y,.23),oak,root,bevel=.01)
    box(name+" back",c,(.65,.075,.55),(0,.30,.82),oak,root,bevel=.02)
    return root


def router(c):
    item=Hero("Mir's Neural Cramming Router",c)
    black=color("Broken router charcoal","202B37")
    foil=color("Router aluminium foil","BBC9D4",rough=.33,metal=.60)
    copper=color("Router copper fork","CB854C",rough=.28,metal=.55)
    blue=emit_mat("Router status cyan",rig.srgb("47EDFF"),1.5)
    box("Broken Wi-Fi router",c,(.46,.29,.11),(0,0,.065),black,item.root,bevel=.026)
    for x in (-.18,.18):
        box("Router antenna",c,(.029,.029,.37),(x,.10,.28),black,item.root,bevel=.013,rot=(0,x*.7,0))
    box("Wrinkled foil patch",c,(.26,.27,.018),(.025,0,.13),foil,item.root,bevel=.016,rot=(.07,.08,.04))
    for x in (-.12,-.04):
        cyl("Double-A battery",c,.034,.20,(x,.01,.17),foil,item.root,axis="Y",verts=12)
    box("Copper fork handle",c,(.032,.024,.25),(.12,-.04,.28),copper,item.root,bevel=.008)
    box("Fork crosspiece",c,(.15,.025,.038),(.12,-.04,.42),copper,item.root,bevel=.006)
    for dx in (-.06,-.02,.02,.06):
        box("Fork tine",c,(.016,.022,.10),(.12+dx,-.04,.474),copper,item.root,bevel=.005)
    for x in (-.13,-.06,.01,.08):
        box("Router cyan indicator",c,(.022,.016,.018),(x,-.153,.067),blue,item.root,bevel=.005)
    return item


def coffee(c):
    item=Hero("Chloe's giant iced coffee",c)
    cup=color("Iced coffee transparent brown cup","A9774D",rough=.25)
    cream=color("Coffee light tan layer","C99E73")
    lid=color("Iced coffee black lid","263139",rough=.31)
    ice=color("Coffee ice blue white","D5E9E8",rough=.24)
    cyl("Large iced coffee cup",c,.115,.39,(0,0,.20),cup,item.root,verts=20,r2=.151)
    cyl("Milk coffee layer",c,.146,.075,(0,0,.343),cream,item.root,verts=20)
    cyl("Dark coffee lid",c,.158,.025,(0,0,.411),lid,item.root,verts=24)
    box("Coffee drinking straw",c,(.019,.019,.25),(.065,0,.53),ice,item.root,bevel=.007,rot=(0,.10,0))
    for i in range(4):
        box("Visible ice cube",c,(.061,.055,.054),((i%2-.5)*.11,-.122,.25+(i//2)*.072),ice,item.root,bevel=.008)
    return item


def snacks(c):
    takeout=Hero("Michael's Honey BBQ wings box",c)
    white=color("Takeout folded cardboard","E9D9B4")
    red=color("BBQ box ink","9E3026")
    chicken=color("Honey BBQ glazed wing","A95620",rough=.27)
    box("Takeout box",c,(.41,.31,.15),(0,0,.07),white,takeout.root,bevel=.025)
    box("Open takeout lid",c,(.41,.025,.30),(0,.164,.25),white,takeout.root,bevel=.012,rot=(.25,0,0))
    label(c,"Wings box label","HONEY BBQ",(0,-.166,.074),.051,red,takeout.root,rotation=FRONT)
    for x in (-.13,0,.13):
        sphere("Box wing",c,1,(x,0,.164),chicken,takeout.root,scale=(.067,.055,.041),segs=10)
    wing=Hero("Wayne's BBQ wing",c)
    sphere("Glazed chicken wing",c,1,(0,0,.02),chicken,wing.root,scale=(.10,.055,.045),segs=10)
    bone=color("Chicken bone","EEDDC1")
    cyl("Wing bone",c,.017,.19,(0,0,0),bone,wing.root,axis="X",verts=10)
    return takeout,wing


def sheet(c,name,at,parent=None,size=1):
    root=empty(name,c,at,parent)
    paper=color("Exam paper cream","EAE9D7",rough=.83)
    ink=color("Lab Four green ink","2D6454")
    box("Exam packet paper",c,(.31*size,.022,.43*size),(0,0,0),paper,root,bevel=.006)
    for z in range(5):
        box("Printed exam ruling",c,(.22*size,.005,.007*size),(.008,-.014,(.12-z*.054)*size),ink,root,bevel=0)
    return root


def golem(c):
    root=empty("Ten-foot Paper-Mache Exam Golem",c)
    paper=color("Paper mache pale cream","D4DEC6",rough=.85)
    dark=color("Exam golem face ink","194C3D")
    green=emit_mat("Exam golem green ink glow",rig.srgb("73FF7E"),1.7)
    parts=[]
    for name,size,at in (
        ("Golem packet torso",(1.27,.62,1.12),(0,0,1.65)),
        ("Golem exam head",(.94,.60,.64),(0,-.04,2.61)),
        ("Golem left leg",(.47,.48,.84),(-.40,0,.50)),
        ("Golem right leg",(.47,.48,.84),(.40,0,.50))):
        parts.append(box(name,c,size,at,paper,root,bevel=.055))
    arms=[]
    for side in (-1,1):
        pivot=empty("Paper golem shoulder",c,(side*.82,0,2.03),root)
        arms.append(pivot)
        box("Layered packet arm",c,(.44,.55,.90),(side*.08,0,-.35),paper,pivot,bevel=.055)
        box("Paper golem fist",c,(.55,.58,.42),(side*.10,-.08,-.91),paper,pivot,bevel=.045)
    for side in (-1,1):
        box("Exam golem green eyebrow",c,(.33,.025,.11),(side*.23,-.357,2.72),dark,root,bevel=.012,
            rot=(0,-side*.31,0))
        box("Exam golem glowing eye",c,(.28,.024,.11),(side*.23,-.376,2.57),green,root,bevel=.015)
    box("Exam golem teeth",c,(.49,.025,.12),(0,-.359,2.36),dark,root,bevel=.017)
    core=empty("Exam golem caffeine target",c,(0,-.36,1.70),root)
    sphere("Glowing lab ink core",c,1,(0,0,0),green,core,scale=(.31,.14,.29),segs=12)
    rng=random.Random(261)
    for i in range(28):
        x=rng.uniform(-.62,.62)
        z=rng.uniform(1.15,2.22)
        if abs(x)<.34 and abs(z-1.7)<.36:
            continue
        packet=sheet(c,"Swirling midterm packet",(x,-.345-rng.uniform(0,.03),z),root,size=.7)
        packet.rotation_euler.y=rng.uniform(-.43,.43)
    for side in (-1,1):
        for i in range(5):
            packet=sheet(c,"Papier-mache leg layer",(side*.41,-.26,.20+i*.14),root,size=.72)
            packet.rotation_euler.y=side*.08
    return root,core,arms,green
