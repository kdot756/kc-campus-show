"""Laundry, maintenance, and other practical props for Episode 13."""

import math
import random

import bpy

from .props_ep12 import Carried
from .rig import srgb, torus
from .sets_ep04 import color
from .sets_ep06 import label
from .util import box, cyl, emit_mat, empty


def basket(col,name,shade,contents=True):
    root=empty(name,col)
    plastic=color("Perforated basket "+shade,shade,rough=.35)
    cloth=[color("Laundry contents "+h,h,rough=.72) for h in ("E3DED1","7B8FAE","3D665F","CC9D6F","A93258")]
    box("Basket raised molded bottom",col,(.58,.421,.067),(0,0,.039),plastic,root,bevel=.022)
    for side in (-1,1):
        y=side*.219
        box("Basket top rolled long rail",col,(.650,.055,.056),(0,y,.284),plastic,root,bevel=.016)
        box("Basket bottom long rail",col,(.617,.034,.050),(0,y,.085),plastic,root,bevel=.007)
        for j in range(9):
            box("Molded vertical basket web",col,(.028,.033,.207),((j-4)*.072,y,.184),plastic,root,bevel=.006)
        x=side*.314
        box("Basket upper handhold",col,(.065,.432,.054),(x,0,.285),plastic,root,bevel=.018)
        box("Basket lower short rail",col,(.046,.424,.065),(x,0,.087),plastic,root,bevel=.010)
        for sy in (-1,1):
            box("Basket heavy corner spine",col,(.061,.094,.238),(x,sy*.171,.19),plastic,root,bevel=.018)
            box("Basket handhold support",col,(.045,.032,.095),(x,sy*.064,.131),plastic,root,bevel=.008)
    if contents:
        rng=random.Random(13008)
        for i in range(9):
            box("Carelessly packed dorm laundry",col,(rng.uniform(.217,.318),rng.uniform(.174,.260),.112+.009*(i%3)),
                (rng.uniform(-.17,.15),rng.uniform(-.104,.104),.11+.026*i),cloth[i%5],root,
                bevel=.039,rot=(.06*(i%4),-.085*(i%3),rng.uniform(-.65,.64)))
    return Carried(root)


def detergent(col):
    root=empty("Maya's detergent bottle",col)
    plastic=color("Detergent cream molded housing","E9DCC2",rough=.39)
    lid=color("Detergent maroon cap","93442D",rough=.35)
    dark=color("Detergent dark print","3F5665",rough=.52)
    tone=color("Bottle chartreuse label","A4B752",rough=.58)
    ivory=color("Bottle label ivory type","F6F2E0",rough=.50)
    box("Detergent jug molded bottom",col,(.247,.168,.181),(0,0,.095),plastic,root,bevel=.030)
    box("Wide detergent shoulder",col,(.175,.163,.170),(-.034,0,.234),plastic,root,bevel=.031)
    box("Open grip detergent jug handle",col,(.052,.097,.154),(.105,0,.226),plastic,root,bevel=.020)
    box("Detergent bridge over handle",col,(.149,.095,.036),(.071,0,.292),plastic,root,bevel=.014)
    cyl("Pour-neck thread",col,.058,.067,(-.053,0,.338),plastic,root,verts=18,bevel=.008)
    cyl("Ribbed screw-cap",col,.064,.047,(-.053,0,.388),lid,root,verts=22,bevel=.008)
    box("Detergent bright printed label",col,(.204,.012,.124),(0,-.090,.114),tone,root,bevel=.008)
    label(col,"Laundry jug label","OAK WASH",(0,-.098,.132),.035,ivory,root,rotation=(math.pi/2,0,0))
    label(col,"Laundry jug small print","DETERGENT",(0,-.099,.092),.023,dark,root,rotation=(math.pi/2,0,0))
    return Carried(root)


def cup(col):
    root=empty("Wayne's red dry-cereal cup",col)
    red=color("Red gloss molded cup","B83140",rough=.33)
    lip=color("Red plastic rolled rim","CF4350",rough=.38)
    cereal=color("Dry toasted cereal","C8934E",rough=.65)
    shade=color("Cereal flakes dark toasted edges","8F653C",rough=.59)
    cyl("Tapered red plastic cup",col,.076,.229,(0,0,.116),red,root,r2=.111,verts=26,bevel=.007)
    torus("Rolled red cup mouth",col,.106,.009,(0,0,.232),lip,root,seg=27,rseg=6)
    for i in range(14):
        s=.058*(.5+i%3*.24)
        a=i*2.39996
        box("Dry cereal flakes in cup",col,(.039,.032,.014),(s*math.cos(a),s*math.sin(a),.236+.007*(i%3)),
            shade if i%5==0 else cereal,root,bevel=.005,rot=(.12*(i%3),.23,a))
    return Carried(root)


def wrench(col):
    root=empty("Wall mounted silver pipe wrench",col)
    steel=color("Pipe wrench brushed silver steel","ACB9C2",rough=.28,metal=.61)
    dark=color("Pipe wrench jaw dark steel","556977",rough=.32,metal=.5)
    rubber=color("Tool dark navy textured grip","344652",rough=.49)
    box("Heavy pipe wrench tapered body",col,(.096,.078,.493),(0,0,-.042),steel,root,bevel=.021)
    box("Ridged rubber pipe wrench handle",col,(.106,.088,.309),(0,-.002,-.128),rubber,root,bevel=.021)
    box("Large wrench fixed jaw",col,(.243,.104,.071),(.066,0,.248),steel,root,bevel=.015)
    box("Wrench stationary hook shoulder",col,(.105,.104,.144),(-.006,0,.207),steel,root,bevel=.013)
    box("Wrench movable tooth carrier",col,(.213,.092,.060),(.054,0,.126),dark,root,bevel=.014)
    for i in range(4):
        box("Pipe wrench gripping teeth",col,(.023,.086,.031),(.039+i*.033,0,.166),dark,root,bevel=.004)
        box("Pipe wrench handle ridge",col,(.107,.089,.011),(0,0,-.229+i*.045),steel,root,bevel=.004)
    cyl("Wrench round knurled adjuster",col,.052,.114,(-.058,0,.153),steel,root,axis="Y",verts=16,bevel=.006)
    return Carried(root)


def clamp(col,name):
    root=empty(name,col)
    brass=color("Jumper copper jaw","CE8C41",rough=.34,metal=.56)
    grip=color("Jumper paprika insulated grip","9F4E37",rough=.48)
    shine=emit_mat("Energized jumper joining pin",srgb("F9BD64"),1.32)
    for y in (-.025,.025):
        box("Twin clip copper jaws",col,(.104,.032,.101),(0,y,.058),brass,root,bevel=.014)
        box("Insulated clip narrow handles",col,(.075,.055,.141),(0,y,-.061),grip,root,
            bevel=.013,rot=(-y*3.2,0,0))
    cyl("Torsion spring pin",col,.019,.112,(0,0,.019),shine,root,axis="X",verts=12)
    return Carried(root)


def flex_copper(col):
    name="Single continuous copper jumper cable"
    curve=bpy.data.curves.new(name,"CURVE")
    curve.dimensions="3D"
    curve.resolution_u=9
    curve.bevel_depth=.027
    curve.bevel_resolution=2
    strand=curve.splines.new("BEZIER")
    strand.bezier_points.add(4)
    for p in strand.bezier_points:
        p.handle_left_type=p.handle_right_type="AUTO"
    obj=bpy.data.objects.new(name,curve)
    col.objects.link(obj)
    curve.materials.append(color("Jumper cable warm wrapped copper","C2783D",rough=.41,metal=.44))
    return obj


def folded(col):
    wool=[color("Fold stack textile "+h,h,rough=.73) for h in ("8898B5","DFCDB1","788F86","B45F75")]
    root=empty("Neatly folded warm laundry stack",col)
    for i,(w,d) in enumerate(((.339,.265),(.355,.282),(.328,.248))):
        box("Folded warm laundry",col,(w,d,.047),(0,0,.029+i*.042),wool[i],root,bevel=.017,
            rot=(0,0,.029*(i-1)))
        box("Stack folded cloth double edge",col,(w*.83,.011,.007),(0,-d*.494,.040+i*.042),
            wool[(i+1)%3],root,bevel=.002)
    return Carried(root)


def shirt(col):
    root=empty("Mir's warm dry shirt",col)
    cloth=color("Mir warm coral club shirt","B96173",rough=.77)
    seam=color("Warm shirt collar and seam","794456",rough=.77)
    box("Small draped shirt body",col,(.358,.024,.384),(0,0,-.140),cloth,root,bevel=.013)
    for side in (-1,1):
        box("Short cotton shirt sleeve",col,(.156,.027,.128),(side*.221,-.003,-.029),cloth,root,
            bevel=.012,rot=(0,-side*.36,0))
    box("Tee collar ribbing",col,(.123,.029,.022),(0,-.014,.041),seam,root,bevel=.009)
    box("Tee subtle pocket",col,(.074,.016,.081),(.079,-.022,-.060),seam,root,bevel=.006)
    return Carried(root)


def chair(col,name):
    root=empty(name,col)
    teal=color("Laundry chair blue molded seat","547A93",rough=.43)
    chrome=color("Laundry chair steel frame","75838C",rough=.34,metal=.59)
    box("Laundry waiting seat",col,(.459,.438,.049),(0,0,.445),teal,root,bevel=.025)
    box("Laundry waiting chair back",col,(.450,.073,.270),(0,.192,.756),teal,root,bevel=.026)
    for x in (-.177,.177):
        for y in (-.165,.164):
            cyl("Seat metal tube",col,.020,.406 if y<0 else .739,(x,y,.22 if y<0 else .385),chrome,root,verts=10)
        box("Seat horizontal brace",col,(.037,.385,.035),(x,0,.21 if abs(x)<.2 else .30),chrome,root,bevel=.007)
    return root


def lab_coat(col,name):
    root=empty(name,col)
    ivory=color("Old physics lab coat ivory","DFD9C6",rough=.76)
    shade=color("Physics coat unlit seam","A9B5AD",rough=.74)
    red=color("Lab 4 tag brown script","824E46",rough=.63)
    for side in (-1,1):
        box("Split open floating lab coat panel",col,(.196,.083,.606),(side*.107,0,-.115),ivory,root,
            bevel=.033,rot=(0,-side*.12,0))
        box("Floating empty lab coat sleeve",col,(.132,.096,.483),(side*.269,.015,-.154),ivory,root,
            bevel=.022,rot=(.16,side*.47,0))
        box("Fold-over lab coat lapel",col,(.085,.014,.203),(side*.108,-.055,.104),shade,root,bevel=.009,
            rot=(0,side*.29,0))
    box("Old lab coat pocket",col,(.097,.012,.092),(.141,-.048,-.150),shade,root,bevel=.010)
    label(col,"Embroidered 1974 badge","LAB 4",(.140,-.057,-.130),.030,red,root,rotation=(math.pi/2,0,0))
    return root


def vintage_board(col,name):
    root=empty(name,col)
    fiber=color("Old clipboard dark aged fiberboard","936747",rough=.59)
    paper=color("Sun-faded 1974 lab sheet","D8C590",rough=.77)
    ink=color("Old blue typewriter ink","334B64",rough=.53)
    clip=color("Brushed vintage clipboard alloy","A6B0B5",rough=.37,metal=.4)
    box("Clipboard brown plate",col,(.284,.025,.385),(0,0,0),fiber,root,bevel=.010)
    box("Old lab paper",col,(.242,.009,.342),(0,-.018,-.003),paper,root,bevel=.004)
    box("Oxidized clipboard spring",col,(.104,.045,.046),(0,-.027,.165),clip,root,bevel=.011)
    label(col,"Vintage clipboard date","LAB 4 / 1974",(0,-.024,.108),.024,ink,root,rotation=(math.pi/2,0,0))
    for i in range(5):
        box("Vintage notes printed rules",col,(.171-.018*(i%3),.003,.006),(0,-.025,.059-i*.035),ink,root,bevel=0)
    return root
