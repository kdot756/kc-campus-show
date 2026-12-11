
"""Editable practicals for the Dining Hall Cook-Off."""

import math
import random

from .props_ep12 import Carried
from .rig import srgb, torus
from .sets_ep04 import color
from .sets_ep06 import label
from .sets_ep08 import wire
from .sets_ep14 import FRONT
from .util import box, cyl, emit_mat, empty, sphere


def iron(col, name, commercial=False):
    root = empty(name,col)
    metal = color("Industrial appliance brushed steel","ADBBC1",rough=.31,metal=.47)
    black = color("Waffle mold nonstick black iron","26303C",rough=.40,metal=.25)
    rubber = color("Waffle iron vulcanized handle","30343D",rough=.63)
    shell = color("Mir's hot lavender enamel","7263A6",rough=.36,metal=.11)
    brass = color("Dorm iron soft copper windings","D58445",rough=.34,metal=.52)
    burnt = color("Dorm iron smoke damage","35282E",rough=.67)
    shine = emit_mat("Working iron amber indicator",srgb("FFC47C"),1.72)
    off = emit_mat("Dorm iron bulb purple",srgb("D3A8FF"),2.23)
    dark = color("Melted iron dead light","3A2E3B",rough=.52)
    case = metal if commercial else shell
    width, depth = (.55,.46) if commercial else (.53,.42)
    box("Lower press rounded housing",col,(width,depth,.092),(0,0,.066),case,root,bevel=.036)
    box("Lower waffle cooking mold",col,(width-.060,depth-.060,.030),(0,-.019,.125),black,root,bevel=.025)
    lid = empty("Waffle press hinge",col,(0,depth/2-.052,.128),root)
    box("Hinged press enamel lid",col,(width,depth,.091),(0,-depth/2+.031,.074),case,lid,bevel=.038)
    box("Heat-resistant top handle",col,(.292,.072,.056),(0,-depth+.051,.098),rubber,lid,bevel=.022)
    box("Handle left metal mounting lug",col,(.045,.096,.041),(-.143,-depth+.078,.071),metal,lid,bevel=.009)
    box("Handle right metal mounting lug",col,(.045,.096,.041),(.143,-depth+.078,.071),metal,lid,bevel=.009)
    box("Upper waffle cooking mold",col,(width-.062,depth-.061,.031),(0,-depth/2+.034,.016),black,lid,bevel=.026)
    for sx in (-1,1):
        cyl("Waffle machine hinge barrel",col,.033,.088,(sx*.192,depth/2-.033,.134),metal,
            root,axis="X",verts=14,bevel=.004)
        for sy in (-1,1):
            box("Waffle iron foot",col,(.080,.065,.025),(sx*(width/2-.061),sy*.129,.021),rubber,root,bevel=.007)
    box("Inset appliance front control strip",col,(width*.63,.020,.048),(.0,-depth/2-.005,.075),rubber,root,bevel=.011)
    indicator = box("Status lamp",col,(.071,.014,.026),(.105,-depth/2-.020,.075),shine if commercial else off,root,bevel=.007)
    damage = []
    if commercial:
        for i in range(6):
            for axis in range(2):
                size = (.340,.013,.014) if axis else (.013,.322,.014)
                pos = (0,-.160+i*.057,.146) if axis else (-.142+i*.057,-.018,.146)
                box("Cast waffle grid ridge",col,size,pos,metal,root,bevel=.003)
        label(col,"Commercial press label","SERVICE 02",(-.049,-depth/2-.017,.074),.022,
              color("Appliance fiber ID","E5DBC6"),root,rotation=FRONT)
    else:
        box("Surplus power brick",col,(.143,.124,.112),(.278,.033,.087),rubber,root,bevel=.015)
        for i in range(4):
            box("Power brick cooling slots",col,(.095,.012,.009),(.282,-.003+i*.032,.146),black,root,bevel=.001)
        for i, y in enumerate((-.128,-.052,.043,.112)):
            wire(col,"Wrapped dorm-appliance copper",[(.253,y,.10),(.234,y,.231),(-.185,y+.038,.243),
                 (-.271,y+.045,.146),(-.235,y+.061,.071)],brass,.012,root)
        for i in range(2):
            cyl("Lucky pennies soldered to iron top",col,.022,.005,(-.07+i*.061,.063,.250),brass,root,verts=19)
        damage = [
            box("Dorm iron soot around power brick",col,(.210,.125,.031),(.214,.048,.222),burnt,root,
                bevel=.016,rot=(.21,.22,-.12)),
            box("Warped brick cover after the surge",col,(.111,.128,.027),(.282,.031,.157),burnt,root,
                bevel=.009,rot=(.19,-.34,.06)),
            box("Darkened indicator face",col,(.073,.013,.029),(.105,-depth/2-.027,.075),dark,root,bevel=.005),
        ]
    return Carried(root), lid, indicator, damage


def plug(col):
    root = empty("Mir's single connector",col)
    rubber = color("Retro connector rubber","353645",rough=.61)
    yellow = color("Rubber plug molded stripe","DD8B56",rough=.50)
    box("Connector ribbed handle",col,(.115,.134,.062),(0,0,0),rubber,root,bevel=.018)
    box("Connector orange seal",col,(.101,.023,.053),(0,.059,0),yellow,root,bevel=.009)
    for x in (-.024,.025):
        box("Fictional legacy connector pin",col,(.013,.050,.019),(x,.090,0),yellow,root,bevel=.003)
    return Carried(root)


def bun(col):
    root = empty("Wayne's half-eaten honey bun",col)
    dough = color("Honey bun glazed crust","D68D43",rough=.40)
    amber = color("Honey bun caramel spiral","9C522C",rough=.43)
    torn = color("Honey bun torn crumb","F3CA8C",rough=.66)
    box("Honey bun bitten main roll",col,(.234,.207,.112),(0,0,.016),dough,root,bevel=.055)
    box("Misshapen bread crumb at the bite",col,(.073,.112,.075),(.104,.012,.011),torn,root,
        bevel=.023,rot=(0,0,.16))
    points = []
    for i in range(26):
        t = i/25
        angle = t*math.tau*1.55
        r = .011+.079*t
        points.append((r*math.sin(angle),r*math.cos(angle),.073-.011*t))
    wire(col,"Sticky honey cinnamon spiral",points,amber,.008,root)
    return Carried(root)


def wrapper(col):
    root = empty("KC's crumpled empty wrapper",col)
    gold = color("Honey bun wrapper amber foil","E9B358",rough=.47,metal=.23)
    red = color("Honey bun wrapper red printed seam","AD4D43",rough=.48)
    box("Flattened empty snack wrapper",col,(.29,.18,.018),(0,0,.014),gold,root,bevel=.017,rot=(0,0,.20))
    for x in (-.111,.111):
        box("Crumpled wrapper heat-sealed ends",col,(.065,.158,.012),(x,0,.021),red,
            root,bevel=.009,rot=(.11,.19,.21))
    label(col,"Empty wrapper label","HONEY BUN",(0,0,.030),.044,red,root,rotation=(0,0,.20))
    return root


def keys(col):
    root = empty("KC's residence hall keys",col)
    steel = color("Residence key steel","D2D7D3",rough=.27,metal=.52)
    brass = color("Residence key brass","DBA45B",rough=.31,metal=.52)
    blue = color("Miller Hall polymer key tag","408EAB",rough=.47)
    torus("Residence keys ring",col,.041,.008,(0,0,.017),steel,root,seg=18,rseg=6)
    for i,x in enumerate((-.025,.026)):
        box("Residence key bow",col,(.042,.053,.013),(x,-.037,.016),brass if i else steel,
            root,bevel=.013,rot=(0,0,x*7))
        box("Residence key cut blade",col,(.024,.094,.013),(x*1.24,-.095,.016),brass if i else steel,root,
            bevel=.006,rot=(0,0,x*7))
    box("Blue Miller Hall key tag",col,(.056,.089,.019),(.042,.046,.021),blue,root,bevel=.018,rot=(0,0,.37))
    return Carried(root)


def spatula(col):
    root = empty("Barnaby's green spatula",col)
    grip = color("Ghost spatula dark jade grip","4CAE81",emission=srgb("4AEA91"),strength=.72)
    silver = color("Ghost spatula luminous nickel","A1FFD0",metal=.25,emission=srgb("51F5A0"),strength=.93)
    box("Rounded translucent grip",col,(.082,.079,.292),(0,0,0),grip,root,bevel=.027)
    cyl("Long spectral spatula shank",col,.024,.36,(0,0,-.249),silver,root,verts=13,bevel=.006)
    for x in (-.118,.118):
        box("Spatula head side rail",col,(.041,.054,.223),(x,0,-.486),silver,root,bevel=.017)
    for z in (-.598,-.376):
        box("Spatula head horizontal rail",col,(.257,.038,.043),(0,0,z),silver,root,bevel=.013)
    for x in (-.065,0,.065):
        box("Spatula head slot rib",col,(.022,.035,.197),(x,0,-.487),silver,root,bevel=.008)
    return Carried(root)


def cup_shell(col, root, material, inside, radius, height, handle, tint):
    cyl("Ceramic circular base",col,radius*.89,.025,(0,0,.019),material,root,verts=28,bevel=.005)
    torus("Ceramic soft rolled lip",col,radius-.006,.009,(0,0,height),material,root,seg=28,rseg=6)
    for depth, palette in ((0,material),(.005,inside)):
        outer = radius-depth
        for i in range(24):
            angle = i*math.tau/24
            box("Open hollow ceramic vessel wall",col,(.023,2*outer*math.tan(math.pi/24)+.003,height-.022),
                (outer*math.cos(angle),outer*math.sin(angle),height*.52),palette,root,bevel=.004,rot=(0,0,angle))
    if handle:
        torus("Open ceramic vessel handle",col,radius*.65,.013,(radius+.036,0,height*.55),tint,root,
              rot=(math.pi/2,0,0),seg=16,rseg=7)


def mug(col):
    root = empty("Mr. M's visibly empty white mug",col)
    porcelain = color("Mr M off-white porcelain","EBE5D9",rough=.31)
    bottom = color("Unfilled mug inner shadow","B6B4AC",rough=.47)
    cup_shell(col,root,porcelain,bottom,.076,.123,True,porcelain)
    return Carried(root)


def pitcher(col):
    root = empty("KC's waffle batter pitcher",col)
    cream = color("Batter cream pitcher body","D9DBCE",rough=.41)
    blue = color("Batter pitcher blue handle and detail","4B778E",rough=.43)
    batter = color("Waffle batter warm custard","F2CC84",rough=.51)
    cup_shell(col,root,cream,cream,.102,.209,True,blue)
    cyl("Waffle batter in pitcher",col,.091,.027,(0,0,.165),batter,root,verts=24,bevel=.006)
    box("Small formed pour lip",col,(.061,.056,.028),(0,-.103,.204),cream,root,
        bevel=.013,rot=(-.20,0,0))
    return Carried(root)


def cinnamon(col):
    root = empty("Cinnamon-sugar shaker from the top rack",col)
    brown = color("Ground cinnamon sugar","9E5E45",rough=.63)
    cream = color("Cinnamon shaker brushed cap","DDD5B8",rough=.38,metal=.20)
    label_paper = color("Cinnamon shaker ivory paper","F0DDAC",rough=.75)
    cyl("Cinnamon shaker copper-brown container",col,.065,.157,(0,0,.080),brown,root,verts=24,bevel=.012)
    cyl("Cinnamon shaker perforated cap",col,.067,.040,(0,0,.178),cream,root,verts=24,bevel=.005)
    box("Cinnamon jar paper label",col,(.104,.016,.092),(0,-.059,.081),label_paper,root,bevel=.009)
    label(col,"Cinnamon line one","CINNAMON",(0,-.070,.090),.022,brown,root,rotation=FRONT)
    label(col,"Cinnamon line two","SUGAR",(0,-.071,.060),.020,brown,root,rotation=FRONT)
    for i in range(6):
        ang=i*math.tau/6
        cyl("Shaker perforation",col,.005,.002,(.037*math.cos(ang),.037*math.sin(ang),.199),brown,root,verts=8)
    return Carried(root)


def plate(col):
    root = empty("Cinnamon waffle's white plate",col)
    cream = color("Waffle plate white porcelain","FFF4DD",rough=.30)
    gold = color("Thin Oakridge plate gold band","D8A967",rough=.32,metal=.36)
    cyl("Ceramic dish footring",col,.146,.017,(0,0,.014),cream,root,verts=36,bevel=.006)
    cyl("Flat white waffle plate",col,.216,.022,(0,0,.032),cream,root,verts=44,bevel=.007)
    torus("Rolled plate rim",col,.201,.014,(0,0,.047),cream,root,seg=40,rseg=7)
    torus("Painted amber plate pinstripe",col,.200,.004,(0,0,.061),gold,root,seg=40,rseg=6)
    return Carried(root)


def waffle(col):
    root = empty("The single finished cinnamon-sugar waffle",col)
    gold = color("Waffle caramel-amber crust","CB833B",rough=.55)
    edge = color("Waffle crispy raised gold grid","E3A34D",rough=.60)
    sugar = color("Cinnamon sugar crystals","EFD498",rough=.54)
    box("Belgian waffle browned wafer",col,(.318,.318,.037),(0,0,.023),gold,root,bevel=.028)
    for x in (-.145,-.090,-.032,.026,.087,.145):
        box("Raised Belgian waffle grid rib",col,(.018,.300,.028),(x,0,.045),edge,root,bevel=.006)
        box("Cross Belgian waffle grid rib",col,(.300,.018,.028),(0,x,.046),edge,root,bevel=.006)
    rng = random.Random(1474)
    for i in range(26):
        size=.008+rng.random()*.008
        box("Baked-on cinnamon sugar",col,(size,size,.006),(rng.uniform(-.143,.143),rng.uniform(-.143,.143),.060),
            sugar if i%4 else gold,root,bevel=.002,rot=(0,0,rng.random()*math.tau))
    return Carried(root)


def turner(col):
    root=empty("KC's flat commercial waffle turner",col)
    steel=color("Thin commercial waffle turner stainless","B6CBCB",rough=.29,metal=.5)
    brick=color("Commercial waffle turner paprika handle","B75448",rough=.48)
    box("Flat commercial waffle paddle",col,(.170,.190,.014),(0,0,0),steel,root,bevel=.010)
    box("Slender stainless waffle spatula shaft",col,(.039,.265,.019),(0,-.206,.020),steel,root,bevel=.006)
    box("Waffle turner insulated grip",col,(.086,.174,.058),(0,-.390,.061),brick,root,bevel=.017)
    return Carried(root)


def book(col):
    root = empty("Michael's blue RA Code handbook",col)
    blue = color("RA Code cobalt binding","346B9C",rough=.54)
    paper = color("RA Code book warm paper","F2E9D7",rough=.83)
    box("RA Code blue book hardcover",col,(.204,.061,.274),(0,0,0),blue,root,bevel=.011)
    box("RA Code thumbed page edges",col,(.195,.048,.251),(.012,0,0),paper,root,bevel=.003)
    box("Blue front cover",col,(.207,.010,.272),(0,-.033,0),blue,root,bevel=.006)
    label(col,"RA Code cover text","RA CODE",(0,-.040,.050),.034,paper,root,rotation=FRONT)
    return Carried(root)


def build(col):
    modded, modded_lid, lamp, damage = iron(col,"Mir's dorm waffle iron")
    cook, commercial_lid, _, _ = iron(col,"Working commercial waffle press",commercial=True)
    return dict(iron=modded, iron_lid=modded_lid, iron_lamp=lamp, damage=damage,
                cooker=cook, cook_lid=commercial_lid, plug=plug(col), bun=bun(col), wrapper=wrapper(col),
                keys=keys(col), spatula=spatula(col), mug=mug(col), pitcher=pitcher(col),
                cinnamon=cinnamon(col), plate=plate(col), waffle=waffle(col), turner=turner(col), code=book(col))
