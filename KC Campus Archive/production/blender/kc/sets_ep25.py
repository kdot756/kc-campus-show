"""Blackwood Hall, the haunted wardrobe, and Episode 25 hero props."""
import math
import random

import bpy

from . import rig, sets
from .props_ep18 import Hero
from .sets_ep04 import color, light, solid
from .sets_ep06 import label
from .util import box, coll, cyl, emit_mat, empty, mat, sphere

FRONT = (math.pi/2, 0, 0)
CHEST = (.91, 4.30, .0)
WALL = -2.23


def lanterns(collection, oak, gold):
    sconces = []
    amber = emit_mat("Blackwood amber lantern glass", rig.srgb("FFD890"), 2.1)
    for y in (-6.6,-2.55,1.10,4.49,8.25,11.95):
        x = 2.11 if y in (-2.55,4.49,11.95) else -2.11
        side = 1 if x < 0 else -1
        box("Cast iron sconce mount", collection, (.10,.27,.47), (x,y,2.60), oak, bevel=.03)
        stem = x + .16*side
        box("Lantern bracket", collection, (.35,.058,.07), (stem,y,2.53), gold, bevel=.012)
        box("Boxed amber glass", collection, (.22,.23,.32), (stem,y,2.73), amber, bevel=.024)
        for h in (2.54,2.92):
            box("Lantern iron cap", collection, (.28,.30,.058), (stem,y,h), oak, bevel=.012)
        for dx in (-.103,.103):
            for dy in (-.11,.11):
                box("Lantern iron mullion",collection,(.024,.024,.34),(stem+dx,y+dy,2.73),oak,bevel=.005)
        lamp = sets.point(collection, "Blackwood tungsten sconce", (stem+side*.12,y,2.73),
                          energy=54, color=(1,.44,.17), radius=.34)
        sconces.append(lamp)
    return sconces


def corridor():
    c = coll("02 Blackwood Hall · east corridor")
    oak = color("Blackwood smoked oak", "684233", rough=.62)
    raised = color("Blackwood raised panel oak", "573223", rough=.58)
    trim = color("Blackwood dark oak moulding", "40251D", rough=.51)
    beams = color("Blackwood beam edges", "35221D", rough=.66)
    brass = color("Blackwood tarnished brass", "B98848", rough=.45, metal=.45)
    ceiling = color("Blackwood ceiling plaster", "7F675C", rough=.82)
    wood = sets.floor_mat("Blackwood worn floorboards", rig.srgb("523427"), rig.srgb("815637"),
                         kind="planks")
    floor = box("Creaking oak floor",c,(4.48,25,.16),(0,3,-.084),wood,bevel=0)
    floor["noclip"] = True
    solid("Blackwood end wall",c,(4.55,.16,3.75),(0,15.5,1.875),oak)
    box("Stained ceiling",c,(4.5,25,.14),(0,3,3.81),ceiling,bevel=0)
    for x in (WALL, -WALL):
        sign = -1 if x > 0 else 1
        solid("Solid oak corridor wall",c,(.16,25,3.75),(x,3,1.875),oak)
        for z,h in ((.095,.18),(.98,.09),(3.40,.13)):
            box("Continuous oak trim",c,(.12,25,h),(x+.12*sign,3,z),trim,bevel=.015)
        for bay in range(-8,15,2):
            box("Wainscot inset",c,(.039,1.83,.66),(x+.092*sign,bay,.56),raised,bevel=.032)
            box("Wall pilaster",c,(.11,.14,3.25),(x+.102*sign,bay+1,1.76),trim,bevel=.018)
            if bay % 4 == 0:
                box("Ceiling cross timber",c,(4.54,.22,.21),(0,bay,3.60),beams,bevel=.025)
    for y in (-5.3,-.15,6.65,10.52):
        solid("Dorm door",c,(.07,1.04,2.10),(2.112,y,1.08),trim,bevel=.025)
        for z in (.60,1.59):
            box("Recessed door panel",c,(.032,.77,.65),(2.065,y,z),raised,bevel=.019)
        sphere("Brass knob",c,.056,(2.008,y-.36,1.01),brass,segs=10)

    portrait_root = empty("Founders' portrait",c,(-2.103,1.90,1.93))
    portrait_root.rotation_euler.z = math.pi/2
    canvas = color("Dusty olive portrait canvas", "4A4A3A", rough=.88)
    paint = color("Portrait umber cloth", "764F38")
    skin = color("Portrait ochre paint", "BB8C59")
    eyes = emit_mat("Unnatural painted eye glint", rig.srgb("CEFF88"), .86)
    pupil = color("Portrait pupils", "192213")
    box("Bronze portrait frame",c,(.87,.105,1.10),(0,0,0),brass,portrait_root,bevel=.032)
    box("Painted canvas",c,(.75,.021,.97),(0,-.065,0),canvas,portrait_root,bevel=.010)
    sphere("Painted jacket",c,1,(0,-.084,-.22),paint,portrait_root,scale=(.29,.014,.26),segs=12)
    sphere("Painted portrait face",c,1,(0,-.088,.09),skin,portrait_root,scale=(.18,.017,.24),segs=12)
    orbit = empty("Tracking painted pupils",c,(0,0,0),portrait_root)
    for x in (-.069,.069):
        sphere("Painted eye",c,1,(x,-.113,.119),eyes,portrait_root,scale=(.050,.007,.029),segs=12)
        sphere("Painted pupil",c,1,(x,-.123,.119),pupil,orbit,scale=(.020,.006,.024),segs=12)
    for y in (5.50,8.82,12.75):
        box("Dusty framed class portrait",c,(.081,.86,1.03),(-2.102,y,2.03),brass,bevel=.021)
        box("Portrait painted backing",c,(.022,.73,.90),(-2.05,y,2.03),canvas,bevel=.008)
        for i in range(3):
            sphere("Class silhouette",c,1,(-2.032,y+(i-1)*.18,1.91+.21*(i%2)),paint,
                   scale=(.014,.09,.22),segs=8)

    box("Blackwood Hall wayfinding sign",c,(1.59,.08,.33),(0,15.395,2.36),trim,bevel=.026)
    label(c,"Hall name","BLACKWOOD HALL",(0,15.346,2.36),.13,brass,rotation=FRONT)
    chest = empty("Lost-and-found chest",c,CHEST)
    for x in (-.62,.62):
        box("Wood chest side",c,(.084,.76,.54),(x,0,.30),raised,chest,bevel=.018)
    for y in (-.375,.375):
        box("Wood chest wall",c,(1.29,.08,.54),(0,y,.30),oak,chest,bevel=.019)
        for z in (.12,.49):
            box("Chest iron band",c,(1.31,.028,.05),(0,y*1.123,z),trim,chest,bevel=.007)
    box("Lost-and-found brass faceplate",c,(.52,.023,.126),(0,-.429,.34),brass,chest,bevel=.011)
    label(c,"Chest faceplate letters","LOST & FOUND",(0,-.445,.341),.052,trim,chest,rotation=FRONT)
    box("Chest dark oak bottom",c,(1.24,.73,.09),(0,0,.073),trim,chest,bevel=.015)
    lid = empty("Chest hinge",c,(0,.407,.59),chest)
    box("Hinged oak chest lid",c,(1.44,.86,.094),(0,-.425,.026),oak,lid,bevel=.032)
    for x in (-.44,.44):
        box("Chest lid straps",c,(.091,.87,.037),(x,-.425,.080),trim,lid,bevel=.009)
    plate = (1.77,3.30,1.05)
    box("Campus service panel support",c,(.29,.46,.65),(2.01,3.30,1.04),trim,bevel=.015)
    box("Campus service brass plate",c,(.057,.28,.32),(1.81,3.30,1.04),brass,bevel=.013)
    sphere("Scanner ground terminal",c,.045,plate,brass,segs=12)

    sconces = lanterns(c,trim,brass)
    light(c,"Cool corridor fill",(0,-3.2,3.26),(0,2.1,1.40),185,3.6,(.48,.64,1.0))
    light(c,"Warm oak face key",(-.75,-.44,3.28),(.3,2.8,1.29),240,3.85,(1,.77,.58),True)
    light(c,"Cold hall depth",(.51,9.8,3.11),(.17,1.0,1.45),218,3.2,(.36,.63,1.0))
    mist_light = sets.point(c,"Green chest light",(.9,3.79,1.15),energy=0,color=(.29,1,.09),radius=.44)
    return c, lid, orbit, sconces, mist_light, plate


def book(collection, name, hex_color, words):
    item = Hero(name,collection)
    cover = color(name+" cover",hex_color)
    pages = color(name+" paper","E7CFA7")
    ink = color(name+" gold leaf","FFD782")
    box("Binding and covers",collection,(.34,.103,.43),(0,0,.07),cover,item.root,bevel=.018)
    box("Exposed page block",collection,(.317,.076,.393),(.013,0,.07),pages,item.root,bevel=.008)
    for y in (-.050,.050):
        box("Hardcover panel",collection,(.337,.015,.425),(0,y,.07),cover,item.root,bevel=.006)
    for i, word in enumerate(words):
        label(collection,name+" title",word,(0,-.060,.16-i*.072),.055,ink,item.root,rotation=FRONT)
    return item


def pretzels(collection):
    item = Hero("Mir's orange pretzel bag",collection)
    orange = color("Pretzel orange foil","F26F20",rough=.36,metal=.17)
    cream = color("Pretzel cream packaging","FFF0BF")
    brown = color("Roasted pretzel","A34C27")
    box("Puffed snack bag",collection,(.27,.135,.33),(0,0,.160),orange,item.root,bevel=.038)
    for z in (.022,.314):
        box("Crimped foil seam",collection,(.286,.13,.029),(0,.010,z),cream,item.root,bevel=.007)
    box("Pretzel label panel",collection,(.215,.013,.116),(0,-.068,.205),cream,item.root,bevel=.016)
    label(collection,"Pretzel label","PRETZELS",(0,-.079,.216),.044,brown,item.root,rotation=FRONT)
    rig.torus("Pretzel loop",collection,.040,.011,(0,-.073,.121),brown,item.root,rot=FRONT)
    return item


def scanner(collection):
    item = Hero("Mir's clock-radio EMF scanner",collection)
    black = color("Clock radio Bakelite","25303E",rough=.38)
    silver = color("Wrinkled aluminium tape","AEB9C9",rough=.36,metal=.52)
    copper = color("Scanner copper windings","CF7E39",rough=.29,metal=.61)
    green = emit_mat("Clock radio green status",rig.srgb("79ECA5"),.74)
    box("Scavenged clock radio",collection,(.31,.159,.153),(0,0,.016),black,item.root,bevel=.025)
    box("Scanner glowing dial",collection,(.134,.014,.062),(-.054,-.079,.025),green,item.root,bevel=.009)
    for x in (.043,.071,.099,.127):
        box("Radio speaker grille",collection,(.012,.012,.063),(x,-.082,.018),silver,item.root,bevel=.003)
    box("Old handheld-console battery",collection,(.10,.11,.035),(.095,.007,.109),silver,item.root,bevel=.008,
        rot=(0,0,.13))
    for x in range(9):
        rig.torus("Wound copper scanner coil",collection,.048,.009,(-.113+x*.027,-.005,.111),
                  copper,item.root,rot=(0,math.pi/2,0),seg=12,rseg=5)
    return item, copper


def build_gable():
    name = "Ms. Gable"
    rig.SKIN[name] = rig.srgb("B4DCFF")
    rig.CAST[name] = dict(rig.CAST["MrM"], face="toby", hair="none", temples=None,
                          shirt=rig.srgb("CCE6EC"), jacket=rig.srgb("7E9BAF"),
                          jacket_trim=rig.srgb("A6C8D8"), pants=rig.srgb("71829D"),
                          shoes=rig.srgb("485770"))
    actor = rig.build(name,seed=25)
    h = actor["Head"]
    c = h.users_collection[0]
    hair = color("Gable silver hair","BED9E7",rough=.62)
    sphere("Gable brushed-back silver waves",c,1,(0,.048,.382),hair,h,scale=(.184,.170,.120),segs=16)
    sphere("Gable's silver bun",c,1,(0,.146,.444),hair,h,scale=(.109,.099,.097),segs=14)
    skirt = color("Gable long slate skirt","8296B5",rough=.85)
    for key in ("LegL","LegR"):
        for ob in list(actor[key].children):
            if ob.type == "MESH":
                bpy.data.objects.remove(ob, do_unlink=True)
    box("Gable knee-length paneled skirt",c,(.60,.316,.558),(0,.007,.334),skirt,actor["Root"],bevel=.024)
    for x in (-.143,.143):
        box("Gable court shoe",c,(.24,.29,.095),(x,-.033,.081),skirt,actor["Root"],bevel=.023)
    for mesh in actor["Root"].children_recursive:
        if mesh.type != "MESH":
            continue
        for material in mesh.data.materials:
            if material is None or material in (actor["EyesMat"],actor["MouthMat"]):
                continue
            shader = material.node_tree.nodes.get("Principled BSDF")
            if shader and "Alpha" in shader.inputs:
                shader.inputs["Alpha"].default_value = .66
                shader.inputs["Emission Color"].default_value = (.04,.30,.87,1)
                shader.inputs["Emission Strength"].default_value = .26
                material.surface_render_method = "DITHERED"
    return actor


def fabric_shape(collection, name, kind, size, tint, root, at=(0,0,0)):
    cloth = empty(name,collection,at,root)
    seam = color("Laundry ribbed cuffs","D1CBB0",rough=.80)
    if kind == "hoodie":
        box("Hoodie body",collection,(size,.27*size,.88*size),(0,0,0),tint,cloth,bevel=.072*size)
        box("Raised hoodie hood",collection,(.49*size,.35*size,.43*size),(0,0,.57*size),tint,cloth,bevel=.095*size)
        box("Hoodie kangaroo pocket",collection,(.65*size,.06*size,.24*size),(0,-.155*size,-.22*size),
            tint,cloth,bevel=.05*size)
        for s in (-1,1):
            box("Floating hoodie sleeve",collection,(.27*size,.25*size,.76*size),(s*.59*size,0,.015*size),
                tint,cloth,bevel=.055*size,rot=(0,-s*.32,0))
            box("Hoodie drawstring tab",collection,(.03*size,.027*size,.26*size),(s*.088*size,-.15*size,.29*size),
                seam,cloth,bevel=.010*size,rot=(0,s*.18,0))
    elif kind == "sock":
        box("Sock ankle",collection,(.23*size,.21*size,.59*size),(0,0,.125*size),tint,cloth,bevel=.055*size)
        box("Sock foot",collection,(.28*size,.42*size,.20*size),(0,-.09*size,-.155*size),tint,cloth,bevel=.056*size)
        box("Sock cuff",collection,(.243*size,.224*size,.079*size),(0,0,.386*size),seam,cloth,bevel=.019*size)
    else:
        box("Folded wet towel",collection,(.62*size,.14*size,.34*size),(0,0,0),tint,cloth,bevel=.046*size)
        for x in (-.219,.219):
            box("Towel border stripe",collection,(.035*size,.018*size,.30*size),
                (x*size,-.076*size,0),seam,cloth,bevel=.007*size)
    return cloth


def monster(collection):
    root = empty("Haunted Laundry Spirit · 10 feet",collection,(0,0,0))
    green = emit_mat("Spectral lime",rig.srgb("86FF45"),2.4)
    yellow = emit_mat("Spectral yellow-white center",rig.srgb("D6FF96"),2.2)
    dark = color("Laundry void","102714",rough=.45)
    core = empty("Laundry spirit impact core",collection,(0,-.46,1.64),root)
    sphere("Layered black-green chest socket",collection,1,(0,.06,0),dark,core,scale=(.35,.20,.32),segs=12)
    sphere("Visible ectoplasm core",collection,1,(0,-.04,0),green,core,scale=(.215,.15,.24),segs=12)
    rig.torus("Bright neon core ring",collection,.207,.032,(0,-.117,0),yellow,core,rot=FRONT,seg=20)
    box("Dark cowl face",collection,(.88,.32,.46),(0,-.21,2.53),dark,root,bevel=.09)
    for side in (-1,1):
        box("Angled ghost eye",collection,(.285,.026,.111),(side*.214,-.389,2.59),green,root,bevel=.032,
            rot=(0,-side*.32,0))
        box("Eye centre",collection,(.172,.02,.048),(side*.206,-.407,2.60),yellow,root,bevel=.012,
            rot=(0,-side*.32,0))
    box("Ragged laughing mouth",collection,(.31,.025,.075),(0,-.39,2.37),green,root,bevel=.018)
    shoulders = [empty("Floating laundry shoulder",collection,(s*.80,-.02,1.98),root) for s in (-1,1)]
    colors = [color("Lost laundry fabric "+h,h,rough=.83) for h in ("523B6D","365C60","453451","574966","496B50","71606D")]
    placements = [
        ("hoodie",.82,(0,.16,2.36),root), ("hoodie",.73,(0,.23,1.72),root),
        ("hoodie",.62,(-.26,.10,.90),root), ("hoodie",.62,(.35,.07,1.04),root),
        ("hoodie",.59,(-.08,.21,.50),root), ("towel",.74,(-.47,-.15,1.29),root),
        ("towel",.81,(.52,-.16,1.54),root), ("sock",.67,(-.63,-.11,2.43),root),
        ("sock",.73,(.64,-.14,2.35),root), ("sock",.67,(.24,-.29,1.10),root),
    ]
    for shoulder, side in zip(shoulders,(-1,1)):
        placements.extend((("hoodie",.62,(side*.22,0,-.20),shoulder),
                           ("towel",.65,(side*.57,0,-.51),shoulder),
                           ("sock",.73,(side*.79,-.03,-.73),shoulder)))
    cloth = []
    randomizer = random.Random(25)
    for i,(kind,size,where,parent) in enumerate(placements):
        piece = fabric_shape(collection,f"Tangled {kind} {i+1}",kind,size,colors[i%len(colors)],parent,where)
        piece.rotation_euler.y = randomizer.uniform(-.65,.65)
        piece.rotation_euler.z = randomizer.uniform(-.35,.35)
        cloth.append(piece)
    return root, core, shoulders, cloth, colors, green
