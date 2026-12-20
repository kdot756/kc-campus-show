"""Original Pirate Cove scenery, dorm dressing and the episode's hero props."""
import math
import random

import bpy
from mathutils import Vector

from . import rig, sets, sets_ep17
from .acting_ep13 import cast_assets
from .props_ep09 import textbook
from .props_ep18 import Hero, controller, line_curve
from .sets_ep04 import color, light
from .sets_ep06 import label
from .util import box, coll, cyl, emit_mat, empty, sphere

COVE = 45.
CAGE = (45.75, 2.07)
TOKEN = (45.68, 1.25, 1.48)
SCREEN = (.96,2.099,1.55)
DORM_KC = (-.58,-.56)
DORM_MICHAEL = (.93,-.55)
DESK = (-2.91,.282,.899)
FRONT = (math.pi/2,0,0)


def beam(col,name,a,b,width,tint):
    a,b = Vector(a),Vector(b)
    part = box(name,col,(width,width,(a-b).length),(a+b)/2,tint,bevel=.012)
    part.rotation_euler = (b-a).to_track_quat("Z","Y").to_euler()
    return part


def dorm():
    hinge, old = sets_ep17.dorm()
    for obj in (*old.children_recursive,old):
        bpy.data.objects.remove(obj,do_unlink=True)
    c = bpy.data.collections[sets_ep17.NAMES["dorm"]]
    wood, navy, sheet, steel = [color(n,h) for n,h in (
        ("Dorm loft oak","93674A"),("Worn blue dorm blanket","294D67"),
        ("Dorm twin pillow","E3DFCF"),("Dorm angle iron","374357"))]
    for x in (-4.55,4.56):
        for y in (-2.85,-.55):
            box("Loft bed leg",c,(.12,.12,2.57),(x,y,1.28),wood)
        box("Raised twin bed base",c,(1.15,2.48,.16),(x,-1.70,2.31),wood)
        box("Dorm twin mattress",c,(1.05,2.24,.16),(x,-1.70,2.46),sheet,bevel=.048)
        box("Folded dorm blanket",c,(1.08,1.62,.106),(x,-1.45,2.56),navy,bevel=.04)
        box("Cotton pillow",c,(.72,.41,.15),(x,-2.55,2.60),sheet,bevel=.064)
        for i in range(6):
            box("Loft ladder rung",c,(.34,.10,.058),(x,-.47,.40+i*.32),steel)
    box("Narrow sofa book shelf",c,(.37,.19,.05),(-.87,.04,.71),wood)
    for x in (-1.01,-.73):
        box("Sofa shelf support",c,(.048,.10,.72),(x,.044,.36),steel)
    game = empty("Original Pirate Cove signal",c,SCREEN)
    blue = emit_mat("CRT cobalt water",rig.srgb("1E769D"),1.4)
    tan = emit_mat("CRT sand",rig.srgb("E6B76C"),1.2)
    gold = emit_mat("CRT token",rig.srgb("FFC349"),3)
    for i in range(6):
        box("Cove game horizon",c,(1.95-i*.12,.009,.11),(0,-.008,-.37+i*.12),blue,game,bevel=0)
    box("Pixel beach islet",c,(.98,.016,.23),(.34,-.018,-.20),tan,game,bevel=0)
    box("Pixel token glint",c,(.23,.019,.23),(.35,-.030,.03),gold,game,bevel=.008,rot=(0,.785,0))
    label(c,"Episode's fictional level name","PIRATE COVE",(0,-.037,.38),.149,gold,game,rotation=FRONT)
    capture=empty("Captured avatar on screen",c,SCREEN)
    for dx in (-.32,-.21,-.1,.01,.12):
        box("Pixel cage bars",c,(.022,.02,.36),(dx,-.05,-.10),gold,capture,bevel=0)
    box("Michael pixel sweater",c,(.17,.012,.15),(-.10,-.044,-.14),color("Avatar green","2F824D"),capture,bevel=0)
    box("Michael pixel face",c,(.13,.012,.11),(-.10,-.044,-.004),color("Avatar brown","84573C"),capture,bevel=0)
    for x in (-.132,-.075):
        box("Michael pixel glasses",c,(.032,.012,.028),(x,-.054,.008),blue,capture,bevel=0)
    unplug = empty("Disconnected TV cord and plug",c,(1.62,1.99,.62))
    line_curve("Unplugged mains lead",c,[(.32,.22,.03),(.24,.12,-.31),(.14,.09,-.56),(.02,0,-.55)],steel,.019,unplug)
    box("Two-prong molded plug",c,(.13,.095,.071),(0,-.035,-.55),steel,unplug)
    for x in (-.035,.035):
        box("Plug prong",c,(.016,.068,.019),(x,-.104,-.55),wood,unplug,bevel=.002)
    return c,hinge,game,capture,unplug


def island():
    c=coll("02 Pirate Cove • Original island")
    palette = (("Beach ochre","EAC78C"),("Dune sandstone","AA7651"),("Ocean turquoise","197D92"),
               ("Deep ocean blue","135976"),("Galleon cedar","623C30"),("Deck plank cinnamon","A66B43"),
               ("Brass fittings","C7893D"),("Storm sail","B64247"),("Palm frond jade","29795F"),("Basalt","352C49"))
    sand,stone,reef,sea,hull,deck,brass,sail,leaf,obsidian=[color(n,h) for n,h in palette]
    sheen=emit_mat("Seafoam jade",rig.srgb("9BDDD1"),.35)
    gold=emit_mat("Cursed gold hot core",rig.srgb("FFC149"),3.1)
    blue=emit_mat("Boss shield cyan",rig.srgb("39CDEC"),2.75)
    box("Blue bay",c,(35,32,.07),(COVE,5,-.44),sea,bevel=.01)
    box("Tropical shallows",c,(17,17,.07),(COVE,3,-.32),reef,bevel=.35)
    box("Raised low-poly island",c,(12.5,12.4,.46),(COVE-.65,1,-.26),sand,bevel=.20)
    box("Palm ridge across the bay",c,(13.8,1.89,.65),(COVE,10.9,-.16),stone,bevel=.26)
    rng=random.Random(231)
    for i in range(45):
        x=COVE+rng.uniform(-11,11)
        y=rng.uniform(-7,13)
        if abs(x-COVE+.65)<6.1 and -5<y<7.15:
            continue
        box("Ocean surface ripple",c,(rng.uniform(.22,1.2),.035,.012),(x,y,-.261 if abs(x-COVE)<8 and abs(y-3)<7.8 else -.394),sheen,bevel=.004)
    for x,y,height in ((39.4,3.95,3.2),(40.4,6.05,3.6),(49.7,5.9,3.9),(51.1,3.8,3.1),(51.8,9.8,3.7),(40,10.4,4.3)):
        beam(c,"Angled palm trunk",(x,y,-.04),(x+.38,y+.12,height),.15,hull)
        for j in range(7):
            a=j*math.tau/7 + .2
            ob=box("Fan palm frond",c,(.38,1.17,.069),(x+.38+.51*math.sin(a),y+.12+.51*math.cos(a),height-.03),leaf,
                   bevel=.034,rot=(.18,.07,a))
        for dx in (-.23,.23):
            sphere("Angular sandstone rock",c,.49,(x+dx,y-.24,.08),stone,scale=(1,.59,.63),segs=8)
    for i in range(28):
        x=COVE+rng.uniform(-5.9,5.3)
        y=rng.uniform(-5,7)
        if 41.8<x<48.5 and -3<y<5.2:
            continue
        box("Scattered beach stone",c,(.13,.104,.064),(x,y,.001),stone,bevel=.027,rot=(.07,.03,rng.random()*3))
    shipx=46.45
    box("Galleon lower hull",c,(4.30,7.20,1.34),(shipx,6.95,.36),hull,bevel=.61)
    box("Raised galleon gun deck",c,(4.78,7.18,.34),(shipx,6.97,.97),deck,bevel=.16)
    for i in range(9):
        box("Galleon oak deck board",c,(.47,6.97,.075),(shipx+(i-4)*.50,6.97,1.17),deck,bevel=.014)
    for side in (-1,1):
        x=shipx+side*2.21
        box("Galleon cedar railing",c,(.14,6.59,.106),(x,7,1.75),hull,bevel=.026)
        for y in (4.02,5.05,6.10,7.2,8.3,9.37,10.10):
            box("Timber railing upright",c,(.11,.11,.58),(x,y,1.47),hull)
        for y in (5.12,6.45,7.78,9.05):
            box("Cannon port gold surround",c,(.064,.43,.36),(x+side*.11,y,.63),brass)
            cyl("Cannon barrel",c,.10,.32,(x+side*.25,y,.64),obsidian,axis="X",verts=12,bevel=.022)
    beam(c,"Gangway to Captain's landing",(47.1,1.05,.02),(47.1,3.61,1.17),.12,hull)
    ramp=box("Wide cedar gangplank",c,(1.05,2.87,.052),(47.1,2.33,.56),deck,rot=(.423,0,0))
    for j in range(9):
        t=j/9
        box("Gangplank cleat",c,(.97,.066,.058),(47.1,1.06+2.53*t,.064+1.13*t),hull,bevel=.009)
    for j,y in enumerate((5.72,8.48)):
        h=(6.72,5.82)[j]
        cyl("Cedar mast",c,.106,h-1.10,(shipx,y,(h+1.10)/2),hull,verts=12)
        for z,w in ((h-.25,3.17),(h-2.04,4.04)):
            beam(c,"Rigged sail spar",(shipx-w/2,y,z),(shipx+w/2,y,z),.093,hull)
        for i in range(7):
            x=shipx+(i-3)*.53
            box("Seven panels of the original crimson sail",c,(.536,.060,1.77-.079*abs(i-3)),
                (x,y-.22+.047*abs(i-3),h-1.15),sail,bevel=.025,rot=(0,0,.085*(i-3)))
        box("Brass compass sail emblem",c,(.55,.052,.55),(shipx,y-.277,h-1.13),brass,
            bevel=.03,rot=(0,math.pi/4,0))
    cage=empty("Cursed obsidian cage",c,(CAGE[0],CAGE[1],0))
    box("Obsidian cage foundation",c,(1.29,1.29,.14),(0,0,.011),obsidian,cage,bevel=.035)
    box("Cage lintel",c,(1.27,1.17,.13),(0,0,2.20),obsidian,cage,bevel=.038)
    for x,y in ((-.55,-.54),(.55,-.54),(-.55,.54),(.55,.54),(-.55,0),(.55,0),(0,.54)):
        box("Cage upright for clearly visible prisoner",c,(.09,.09,2.18),(x,y,1.107),obsidian,cage,bevel=.012)
    for x in (-.34,.34):
        box("Slender gold lock beam",c,(.043,.055,2.06),(x,-.57,1.11),gold,cage,bevel=.005)
    for z in (.17,2.09):
        box("Cage glowing front crossrail",c,(1.15,.070,.05),(0,-.55,z),gold,cage,bevel=.011)
    token=empty("Floating cursed Pirate Token",c,TOKEN)
    cyl("Gold faceted token body",c,.216,.09,(0,0,0),brass,token,axis="Y",verts=10,bevel=.019)
    cyl("Glowing token face",c,.175,.107,(0,0,0),gold,token,axis="Y",verts=10,bevel=.010)
    box("Obsidian compass on the token",c,(.156,.020,.156),(0,-.063,0),obsidian,token,bevel=.008,rot=(0,.785,0))
    cyl("Cove light beacon",c,.09,.54,(50.42,4.13,.24),hull,verts=8)
    sphere("Shore lantern",c,.16,(50.42,4.13,.59),gold,segs=10)
    light(c,"High amber coastal sun",(39,-3,9),(45,1,0),1450,6.0,(1,.79,.53),True)
    light(c,"Bright sea bounce",(50,-2,5),(45,4,1),900,5.7,(.52,.90,1))
    light(c,"Sunset sail separation",(48,9,8),(45,3,1.2),1250,4,(1,.55,.39))
    return c,cage,token,gold,blue


def cast_and_props(dorm_col,cove_col,blue):
    cast=cast_assets()
    for who in ("Dean","Maya"):
        root=cast.pop(who)["Root"]
        for obj in (*root.children_recursive,root):
            bpy.data.objects.remove(obj,do_unlink=True)
    boss="Captain Redbeard"
    rig.CAST[boss]={**rig.CAST["Michael"],"shirt":rig.srgb("922F39"),"pants":rig.srgb("2D2638"),
                    "shoes":rig.srgb("422A27"),"hair":None}
    rig.SKIN[boss]=rig.srgb("E0D3AA")
    captain=cast[boss]=rig.build(boss,seed=23)
    capcol=captain["Root"].users_collection[0]
    for o in list(captain["Head"].children):
        if "Gl" in o.name or "Afro" in o.name:
            bpy.data.objects.remove(o,do_unlink=True)
    red=color("Burnt scarlet captain coat","972B3E")
    bone=color("Captain exposed ivory bones","E2D3AC")
    dark=color("Midnight tricorne felt","292339")
    gold=color("Captain antique gold banding","DFA84A",metal=.45)
    eye=emit_mat("Captain's gold eyepatch",rig.srgb("FFB638"),3.8)
    for dx in (-.16,.16):
        box("Tattered cuff",capcol,(.14,.025,.17),(dx,-.165,.03),red,captain["Torso"],bevel=.009)
    for z in (-.19,-.12,-.05,.02,.09):
        box("Captain's coat buttons",capcol,(.039,.023,.038),(.04,-.174,z),gold,captain["Torso"],bevel=.006)
    for side in ("R","L"):
        box("Ivory reaching hand",capcol,(.29,.29,.107),(0,0,-.552),bone,captain["Arm"+side],bevel=.021)
    cyl("Tricorne crown",capcol,.284,.175,(0,0,.428),dark,captain["Head"],verts=10,bevel=.015)
    for i in range(3):
        a=i*math.tau/3
        box("Folded tricorne brim",capcol,(.64,.13,.13),(.225*math.sin(a),-.225*math.cos(a),.359),
            dark,captain["Head"],bevel=.046,rot=(.17,0,a))
    box("Embroidered tricorne gold rim",capcol,(.43,.032,.044),(0,-.285,.385),gold,captain["Head"],bevel=.010)
    box("Glowing eyepatch",capcol,(.19,.052,.123),(.118,-.238,.127),eye,captain["Head"],bevel=.024)
    box("Eyepatch leather strap",capcol,(.46,.025,.031),(0,-.221,.142),dark,captain["Head"],bevel=.006,rot=(0,.12,0))
    for j in range(4):
        box("Captain's skeletal grin",capcol,(.052,.028,.052),(-.09+.059*j,-.221,-.049),
            bone,captain["Head"],bevel=.007)
    book=Hero("Business Law socket",cove_col)
    textbook(cove_col,"Business Law",parent=book.root)
    cutlass=Hero("Captain Redbeard cutlass grip",cove_col)
    cyl("Cutlass grip wood",cove_col,.065,.268,(0,0,.024),dark,cutlass.root,verts=10,bevel=.015)
    box("Cutlass guard",cove_col,(.32,.095,.06),(0,0,.16),gold,cutlass.root,bevel=.024)
    for k in range(6):
        box("Pixel-stepped cutlass edge",cove_col,(.132-k*.010,.045,.18),(.018*k,0,.24+.14*k),blue,
            cutlass.root,bevel=.012)
    cup=Hero("Wayne's stolen ramen cup",dorm_col)
    cyl("Paprika cup sleeve",dorm_col,.117,.208,(0,0,0),red,cup.root,verts=14,bevel=.013,r2=.143)
    cyl("Yellow ramen rim",dorm_col,.128,.022,(0,0,.109),bone,cup.root,verts=14,bevel=.005)
    cyl("Ramen broth",dorm_col,.116,.024,(0,0,.117),gold,cup.root,verts=14)
    label(dorm_col,"Ramen wrapper lettering","RAMEN",(0,-.123,.016),.042,bone,cup.root,rotation=FRONT)
    for j in range(3):
        line_curve("Curled noodle",dorm_col,[(-.078,-.07+j*.045,.134),(0,-.045+j*.045,.137),(.081,-.069+j*.045,.13)],
                   bone,.008,cup.root)
    rigbox=Hero("Mir reverse-digitizer grip",dorm_col,DESK)
    box("Aluminum foil chassis",dorm_col,(.39,.23,.091),(0,0,0),bone,rigbox.root,bevel=.023)
    box("Old handheld battery",dorm_col,(.18,.104,.058),(.064,0,.076),dark,rigbox.root,bevel=.008)
    box("Battery status strip",dorm_col,(.12,.034,.012),(.064,0,.11),blue,rigbox.root,bevel=.002)
    for j in range(4):
        cyl("Toaster coil winding",dorm_col,.057,.019,(-.115,-.072+j*.045,.073),gold,rigbox.root,axis="Y",verts=12)
    line_curve("Bare copper looping wire",dorm_col,[(-.13,0,.075),(-.16,.17,.104),(.14,.181,.136),(.13,.026,.11)],gold,.019,rigbox.root)
    label(dorm_col,"Battery print","D S",(.05,-.074,.092),.034,bone,rigbox.root,rotation=FRONT)
    p1=controller(dorm_col,"KC graphite controller",("BD745D","D3D4DD"))
    p2=controller(dorm_col,"Michael teal controller",("388C90","B7CC8A"))
    return cast,dict(book=book,cutlass=cutlass,cup=cup,digitizer=rigbox,kc_pad=p1,michael_pad=p2)
