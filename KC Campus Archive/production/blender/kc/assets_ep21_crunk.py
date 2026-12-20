"""Returning game-night room and editable new Crunk Mir assets."""
import math
import random

import bpy
from mathutils import Vector

from . import props, rig, sets_ep18
from .acting_ep13 import cast_assets as returning_cast
from .props_ep18 import Hero, controller, line_curve
from .rig import srgb, torus
from .sets_ep04 import color, light, solid
from .sets_ep06 import label
from .util import box, coll, cyl, emit_mat, empty, plane, sphere

FRONT=(math.pi/2,0,0)
TABLE=sets_ep18.TABLE
DOOR=(3.82,sets_ep18.DOOR_Y)
FRIDGE=(-4.03,-1.79)
MILK_REST=(-4.08,-1.47,.561)
CUP_REST=(.25,.011,.606)
BOTTLE_REST=(1.13,.004,.604)
DJ_REST=(.65,-.66,.60)


def wardrobe():
    cast=returning_cast()
    for name in ("Maya","Dean"):
        root=cast.pop(name)["Root"]
        for obj in (*root.children_recursive,root):
            bpy.data.objects.remove(obj,do_unlink=True)
    for obj in list(cast["Michael"]["Head"].children):
        if obj.name.startswith("Michael_GlLens"):
            bpy.data.objects.remove(obj,do_unlink=True)
    rig.SKIN["Zoe"]=srgb("AF7A5C")
    rig.CAST["Zoe"]=dict(face="mir",hair="lowcut",hair_col=srgb("24191A"),shirt=srgb("F7EFE2"),
                        jacket=srgb("4C74A4"),jacket_trim=srgb("648CBC"),sleeves="long",
                        pants=srgb("27292F"),pants_kind="knit",pants_len="long",
                        shoes=srgb("EFE7DD"),sole=srgb("CFC4B3"),shoe_h=.12)
    zoe=cast["Zoe"]=rig.build("Zoe",seed=216)
    head,body=zoe["Head"],zoe["Torso"]
    c=head.users_collection[0]
    hair=color("Zoe dark coily puff","211518")
    crimp=color("Zoe puff warm dark curl tips","342026")
    band=color("Zoe lilac puff band","957AD0")
    skin=color("Zoe visible midriff","AF7A5C",rough=.61)
    canvas=color("Zoe purple canvas backpack","6B5494",rough=.87)
    bag_pocket=color("Zoe dark-purple bag lining","4B3B69",rough=.79)
    gold=color("Zoe little gold hoops","F5B66D",metal=.63)
    # High puff with small overlapping curl clumps. Keep its bottom above her face.
    ell=sphere("Zoe curl puff core",c,.173,(0,.105,.435),hair,head,scale=(1.,1.0,.96),segs=16)
    rng=random.Random(2116)
    for i in range(34):
        yaw=i*2.399963
        height=rng.uniform(.22,1.)
        radius=.157*math.sqrt(1-height*height)
        pos=(radius*math.cos(yaw),.105+radius*math.sin(yaw),.429+.17*height)
        sphere("Zoe compact curl clump",c,rng.uniform(.045,.063),pos,crimp if i%6==0 else hair,head,segs=10)
    torus("Hair-tie at puff base",c,.112,.013,(0,.097,.399),band,head,seg=18,rseg=6)
    box("Zoe cropped tee visible waist",c,(.164,.009,.055),(0,-.161,.044),skin,body,bevel=.003)
    for side in (-1,1):
        torus("Zoe little gold earring",c,.033,.006,(side*.187,-.016,.119),gold,head,
              rot=(0,math.pi/2,0),seg=14,rseg=6)
        box("Zoe canvas shoulder strap",c,(.038,.012,.31),(side*.140,-.173,.340),canvas,body,bevel=.006)
    box("Zoe fabric backpack",c,(.33,.223,.37),(0,.217,.315),canvas,body,bevel=.037)
    box("Zoe canvas backpack pocket",c,(.241,.075,.168),(0,.360,.245),bag_pocket,body,bevel=.017)
    box("Zoe backpack zipper",c,(.18,.017,.017),(0,.400,.295),gold,body,bevel=.006)
    return cast


def room():
    setdata=sets_ep18.build()
    c=coll("21 Game-night revision set dressing")
    navy=color("Night lounge midnight navy","25233B")
    paper=color("Game-night warm ivory paper","E3CFB4")
    lilac=color("Game night accent lilac","927AB6")
    stone=color("Dorm kitchenette faded tile","A997AA")
    gloss=color("Mini-fridge white enamel","D5DDE7",rough=.33)
    dark=color("Mini-fridge black ABS gasket","232131",rough=.62)
    steel=color("Mini refrigerator chrome pull","A799A5",metal=.52)
    warm=emit_mat("Lounge globe bulbs warm",srgb("FFCB86"),2.7)
    purple=emit_mat("Club tube violet-white",srgb("A774FF"),2.8)
    white=emit_mat("Game title screen team ivory",srgb("FDC9FF"),2.0)
    slate=emit_mat("Game screen midnight violet",srgb("241C47"),.9)
    # Leave the kitchenette running along the free wall and keep the return route outside it.
    x,y=FRIDGE
    for side in (-1,1):
        solid("Mini-fridge cabinet side",c,(.055,.62,.790),(x+side*.355,y-.018,.407),gloss,bevel=.015)
    for z0 in (.038,.791):
        solid("Mini-fridge cabinet horizontal",c,(.728,.613,.048),(x,y-.018,z0),gloss,bevel=.010)
    solid("Mini-fridge rear wall",c,(.720,.044,.758),(x,y-.297,.414),gloss,bevel=.012)
    box("Mini-fridge interior dark surface",c,(.645,.017,.65),(x,y-.267,.426),dark,bevel=.026)
    box("Mini-fridge middle shelf",c,(.605,.290,.038),(x,y+.165,.542),gloss,bevel=.006)
    hinge=empty("Game-night fridge hinge",c,(x+.357,y+.318,.032))
    solid("Mini-fridge opening door",c,(.719,.088,.728),(-.352,.01,.379),gloss,hinge,bevel=.025)
    box("Mini-fridge black door seal",c,(.641,.031,.670),(-.352,-.043,.378),dark,hinge,bevel=.014)
    box("Mini-fridge pull",c,(.043,.052,.153),(-.606,.071,.527),steel,hinge,bevel=.012)
    box("Kitchenette counter",c,(1.14,.57,.080),(-4.37,-2.46,.90),stone,bevel=.018)
    solid("Kitchenette cupboard",c,(1.07,.51,.81),(-4.37,-2.48,.462),navy,bevel=.038)
    sets_ep18.sign(c,"Lounge game night flyer","GAME NIGHT","MILLER HALL",(-.02,3.53,2.65),.70,navy,paper)
    for side in (-1,1):
        for i in range(7):
            xx=side*(.2+i*.34)
            zz=3.55-.21*(1-abs(xx)/2.3)**2
            sphere("Small string light globe",c,.044,(xx,3.41,zz),warm,segs=10)
    cord=color("Game-night wire","3D2834")
    line_curve("Curved overhead string-light cord",c,[(x,3.42,3.57-.21*(1-abs(x)/2.3)**2)
        for x in (-2.46,-1.85,-1.21,-.61,0,.61,1.21,1.85,2.46)],cord,.009)
    monitor=plane("Game night TV gameplay face",c,3.06,1.56,(.12,-3.142,1.48),slate,
                  rot=(math.pi/2,0,math.pi))
    label(c,"Game-night TV standby round","GAME NIGHT",(.12,-3.131,1.69),.240,white,
          rotation=(math.pi/2,0,math.pi))
    label(c,"Game-night TV scoreboard title","PRESS START",(.12,-3.130,1.31),.138,white,
          rotation=(math.pi/2,0,math.pi))
    for side in (-1,1):
        box("Mounted violet room tube",c,(.071,.039,1.64),(side*2.71,3.472,2.05),purple,bevel=.008)
    setdata.update(fridge=hinge,static_collection=c)
    return setdata


def hero(ct,name,*args):
    return Hero(name,ct,*args)


def phones(c):
    graphite=color("Phone graphite baffle","222029",rough=.39)
    gold=color("Zoe champagne phone case","DBA771",metal=.39)
    pink=emit_mat("Wayne pink phone menu",srgb("F3A1DD"),1.21)
    blue=emit_mat("Zoe phone keypad cyan",srgb("9DDFFF"),1.78)
    face=color("Zoe profile warm tan","AF7A5C")
    hair=color("Zoe profile puff","38283B")
    jacket=color("Zoe profile denim blue","5879AE")
    for name,surface,shell in (("Wayne shows Zoe profile",pink,graphite),("Zoe contact phone",blue,gold)):
        item=hero(c,name)
        r=item.root
        box("Phone rounded case",c,(.154,.034,.282),(0,0,0),shell,r,bevel=.014)
        box("Phone black bezel",c,(.138,.006,.265),(0,-.018,0),graphite,r,bevel=.016)
        plane("Phone lit glass display",c,.124,.250,(0,-.023,0),surface,r)
        if name.startswith("Wayne"):
            box("Profile denim shoulders",c,(.079,.005,.038),(0,-.028,-.007),jacket,r,bevel=.005)
            box("Zoe warm tan profile face",c,(.059,.006,.063),(0,-.029,.045),face,r,bevel=.010)
            for x,z in ((0,.093),(-.022,.082),(.026,.089)):
                sphere("Profile Zoe puff",c,.028,(x,-.034,z),hair,r,scale=(.9,.12,.76),segs=8)
            label(c,"Zoe profile text","ZOE",(0,-.031,-.052),.026,graphite,r,FRONT)
            label(c,"Zoe psych class profile","PSYCH",(0,-.031,-.085),.016,graphite,r,FRONT)
        else:
            label(c,"Contact screen prompt","NEW",(0,-.031,.074),.025,graphite,r,FRONT)
            for row in range(3):
                for i in range(3):
                    box("Zoe device keypad key",c,(.014,.003,.013),((i-1)*.026,-.027,.022-row*.031),graphite,r,
                        bevel=.002)
        yield item


def props_for(c,cast):
    flesh=color("Grilled wing gold and lemon flecks","D78946")
    bark=color("Takeout brown kraft carton","CDA777",rough=.83)
    cream=color("Takeout warm old paper inside","EAD4A7",rough=.85)
    red=color("Red party cup enamel","B11D43",rough=.35)
    light=color("Whole milk lidded white carton","E1E2E9")
    dairy=color("Whole milk blue carton stripes","234E91")
    rim=emit_mat("Mystery grape violet liquid",srgb("AC4AF1"),2.1)
    dark=color("Grape reserve black-purple glass","452165",rough=.25,metal=.16)
    gold=color("Grape reserve gold nameplate","E8B55A",metal=.37)
    cup=hero(c,"Mir red party cup",CUP_REST)
    cr=cup.root
    cyl("Red cup tapered body",c,.074,.179,(0,0,.091),red,cr,verts=22,r2=.095)
    torus("Red cup white rolled lip",c,.089,.008,(0,0,.182),light,cr,seg=22,rseg=6)
    cyl("Purple liquid meniscus",c,.083,.010,(0,0,.173),rim,cr,verts=28)
    bottle=hero(c,"Miller Hall mystery grape bottle",BOTTLE_REST)
    br=bottle.root
    cyl("Violet grape glass heavy base",c,.095,.264,(0,0,.132),dark,br,verts=24,bevel=.014)
    cyl("Violet glass sloping shoulder",c,.095,.092,(0,0,.306),dark,br,verts=24,r2=.043)
    cyl("Open bottle neck",c,.043,.110,(0,0,.403),rim,br,verts=22)
    torus("Bottle thick upper lip",c,.040,.011,(0,0,.458),gold,br,seg=22,rseg=6)
    box("Gold paper reserve label",c,(.166,.016,.123),(0,-.093,.155),gold,br,bevel=.005)
    label(c,"Grape Reserve bottle text","MYSTERY", (0,-.103,.178),.033,dark,br,FRONT)
    label(c,"Mystery grape second label line","GRAPE",(0,-.104,.136),.015,dark,br,FRONT)
    rings=torus("Grape light through bottle foot",c,.079,.011,(0,0,.055),rim,br,seg=22,rseg=6)
    wings=hero(c,"Michael lemon-pepper wing box")
    wr=wings.root
    box("Kraft wings box floor",c,(.43,.34,.043),(0,0,.024),bark,wr,bevel=.009)
    for x in (-.209,.209):
        box("Wings carton side",c,(.027,.341,.093),(x,0,.064),bark,wr,bevel=.009)
    for y in (-.166,.166):
        box("Wings box edge",c,(.419,.027,.095),(0,y,.065),cream,wr,bevel=.007)
    box("Open takeout lid",c,(.423,.022,.27),(0,.207,.219),bark,wr,bevel=.012,rot=(-.26,0,0))
    label(c,"Lemon pepper wing box label","LEMON PEPPER",(0,.194,.223),.024,dark,wr,FRONT)
    for i,(x,y,z) in enumerate(((-.132,-.055,.080),(.014,.061,.071),(.117,-.043,.081))):
        sphere("Baked lemon-pepper wing",c,.078,(x,y,z),flesh,wr,scale=(.94,.59,.52),segs=14)
        sphere("Wing bone end",c,.019,(x+.063,y+.021,z),cream,wr,scale=(.95,.96,.81),segs=10)
    milk=hero(c,"Whole milk carton",MILK_REST)
    r=milk.root
    box("Paper milk carton rectangular body",c,(.164,.147,.231),(0,0,.116),light,r,bevel=.008)
    for side in (-1,1):
        box("Milk folded gable roof",c,(.16,.09,.073),(0,side*.036,.253),light,r,
            bevel=.006,rot=(-side*.52,0,0))
    box("Carton blue label band",c,(.167,.008,.123),(0,-.0737,.122),dairy,r,bevel=.002)
    label(c,"Milk carton WHOLE read","WHOLE",(0,-.080,.145),.031,light,r,FRONT)
    label(c,"Milk carton MILK read","MILK",(0,-.080,.102),.041,light,r,FRONT)
    cyl("White milk cap",c,.033,.025,(.032,-.01,.294),light,r,verts=18,bevel=.004)
    opened=empty("Open carton folded spout",c,(0,0,0),r)
    cups=list(phones(c))
    shades=empty("Crunk Mir purple DJ shades",c,(0,0,0),cast["Mir"]["Head"],.05)
    tint=color("DJ violet lens glass","331765",rough=.22,metal=.57)
    trim=emit_mat("Glowing purple DJ shades rim",srgb("AA62FF"),2.4)
    for side in (-1,1):
        xx=side*.099
        box("DJ shades black lens",c,(.164,.017,.096),(xx,-.194,.233),tint,shades,bevel=.014)
        box("DJ shades luminous eyebrow",c,(.158,.024,.018),(xx,-.203,.286),trim,shades,bevel=.004)
        box("DJ shades temple arm",c,(.022,.119,.022),(side*.193,-.135,.251),tint,shades,bevel=.004)
    box("DJ shades bridge",c,(.053,.026,.031),(0,-.201,.249),trim,shades,bevel=.006)
    setup=empty("Temporary DJ board from lounge game setup",c,DJ_REST)
    box("DJ deck violet chassis",c,(.66,.39,.062),(0,0,.026),dark,setup,bevel=.018)
    for side in (-1,1):
        cyl("DJ spinning deck record",c,.126,.024,(side*.168,0,.060),trim,setup,verts=22)
        cyl("DJ deck black inset platter",c,.106,.028,(side*.168,0,.064),tint,setup,verts=22)
    label(c,"DJ deck center badge","MIR",(0,.031,.066),.044,trim,setup)
    return dict(cup=cup,bottle=bottle,wings=wings,milk=milk,wayne_phone=cups[0],zoe_phone=cups[1],
                shades=shades,dj=setup)
