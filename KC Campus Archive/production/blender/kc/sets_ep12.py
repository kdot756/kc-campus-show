"""Miller Hall's contiguous entrance, 1974 dorm lobby, and snowy Oakridge block."""

import math
import random

import bpy
from mathutils import Vector

from . import sets_ep09 as Q
from .props_ep09 import ribbon
from .rig import srgb
from .sets import area, floor_mat
from .sets_ep04 import color as paint, solid as block
from .sets_ep06 import label
from .util import box, coll, cyl, emit_mat, empty, mat, sphere

LANDING, ENTRY = .56, 5.82
FLIGHT = (.14, .28, .42, LANDING)
STAIRS = (3.42, 3.75, 4.08, 4.41)
DESK = (-2.38, 8.74)
STAIR = (2.42, 10.62)
DOME = (0., 6.68, .04)
RADIUS = (9.10, 9.65, 8.75)


def floor(x, y):
    if abs(x) < 3.1:
        for front, height in reversed(tuple(zip(STAIRS, FLIGHT))):
            if y >= front:
                return height
    return LANDING if ENTRY < y < 11.7 else 0.


def lamp(col, x, y, iron, warm):
    cyl("Cast-iron lamppost base", col, .14, .18, (x, y, .09), iron, verts=10)
    cyl("Cast-iron post", col, .046, 2.75, (x, y, 1.38), iron, r2=.031, verts=10)
    box("Lantern frosted glass", col, (.218,.218,.298), (x,y,2.86), warm, bevel=.022)
    box("Lantern lower cap", col, (.254,.254,.038), (x,y,2.70), iron, bevel=.014)
    cyl("Lantern pagoda cap", col, .183,.113, (x,y,3.05), iron, r2=.053, verts=4,
        rot=(0,0,math.pi/4))
    for sx in (-1,1):
        for sy in (-1,1):
            box("Lantern corner rib", col, (.016,.016,.30), (x+sx*.11,y+sy*.11,2.87), iron, bevel=0)


def city_block(col, snowbanks, stone, brick, iron):
    road = paint("Oakridge wet asphalt", "506173")
    panes = paint("Blue city windows", "617995", rough=.37)
    leaves = paint("Winter spruce blue green", "395F60")
    bark = paint("Winter tree bark", "584739")
    ice = paint("Pine snow crust", "C4DFF0")
    box("City avenue", col, (7.8,55,.09), (13.7,6,-.049), road, bevel=0)
    for y in range(-18, 32, 3):
        box("City avenue lane dashes", col, (.079,1.35,.009), (13.9,y,.003), stone, bevel=0)
    for i,(x,y,w,h) in enumerate(((22,-3,5.6,5.7),(22,4,7,7.1),(22,13,7.7,6.5),
                                   (-14,10,7,5.3),(-13,22,8,7.6),(11,24,7,5.8))):
        box("Neighboring Oakridge brick and stone hall",col,(w,5.4,h),(x,y,h*.5),brick if i%3==0 else stone,bevel=.04)
        box("City parapet",col,(w+.17,5.55,.15),(x,y,h),iron,bevel=.018)
        for z in (1.47,3.40,5.36):
            if z>h-.32:
                continue
            for dx in (-.31,0,.31):
                box("Sidewalk-facing window",col,(w*.208,.054,1.06),(x+w*dx,y-2.73,z),panes,bevel=.015)
            for dy in (-1.62,0,1.62):
                box("Avenue-facing window",col,(.058,1.16,1.06),(x-w*.5-.031,y+dy,z),panes,bevel=.015)
        if x>15 and y in (4,13):
            lane = paint("Corner storefront fascia", "2B6470" if y==4 else "9F593C")
            box("Corner storefront painted fascia",col,(.089,4.82,.48),(x-w*.5-.064,y,2.46),lane,bevel=.019)
            label(col,"Oakridge storefront lettering","CORNER MART" if y==4 else "OAKRIDGE PRINT",
                  (x-w*.5-.114,y,2.48),.247,stone,rotation=(math.pi/2,0,-math.pi/2))
    for i,(x,y,h) in enumerate(((-6.7,2.8,3.1),(6.4,2.2,3.5),(-6.8,7.5,4.1),
                              (7.8,8.5,4.5),(8.8,-1.4,3.1),(-5.8,-1.2,2.9),(-9,0,3.2))):
        cyl("Evergreen trunk",col,.105,h*.76,(x,y,h*.38),bark,verts=8)
        for j in range(3):
            r=.77-.17*j
            z=.5+h*(.26+.18*j)
            cyl("Tiered evergreen",col,r,h*.47,(x,y,z),leaves,verts=8,r2=.07,rot=(0,0,i*.52))
            if i<5:
                cyl("Frost on evergreen tips",snowbanks,r*.53,h*.25,(x,y,z+h*.113),ice,verts=8,r2=.044,rot=(0,0,i*.52))
    haze = [paint("Skyline blue gray "+str(i),tone) for i,tone in enumerate(("8399AF","99A7BC","748FA7"))]
    for i,x in enumerate(range(-34,37,6)):
        h=8.5+(i*6%11)*.81
        box("Distant city profile",col,(4.2,4.8,h),(x,31+i%3*2,h*.5),haze[i%3],bevel=.03)


def build():
    outer, interior = coll("01 Miller Hall · Oakridge State"), coll("02 Miller Hall · main lobby")
    winter = coll("03 Snowbanks")
    stone = paint("Miller warm limestone", "EAE2CD", rough=.61)
    edge = paint("Miller stair and stone footing", "B9B7AC", rough=.62)
    iron = paint("Dark blue cast metal", "324455", rough=.31, metal=.37)
    snow = paint("Powder snow", "E5F3FF", rough=.43)
    warm = emit_mat("Lantern warm frosted glass", srgb("FFE0A6"), 1.9)
    bricks = Q.brick("Miller Hall red brick face","994943","AE5D50","D8AE91","XZ")
    brick_side = Q.brick("Miller Hall red brick side","8D4641","AA5D53","D2A686")
    glass = paint("Miller dorm window blue", "53728B", rough=.29, metal=.19)
    bronze = paint("Miller heritage plaque brass", "AC773B", rough=.37, metal=.41)
    ink = paint("Miller heritage plaque inset lettering", "302725", rough=.58)
    lawn = paint("Winter campus grass", "657F64", rough=.88)
    pavement = floor_mat("Miller broad plaza slabs",srgb("A3AEB7"),srgb("8996A1"),"tiles")
    box("Oakridge sloping lawns", outer, (97,91,.12), (0,9,-.085), lawn, bevel=0)
    box("Front plaza concrete pavers", outer,(7.2,18,.084),(0,-4.7,-.042),pavement,bevel=0)
    box("East-west campus pathway",outer,(26,2.8,.07),(0,.32,-.030),edge,bevel=.009)
    box("Miller Hall raised stone base",outer,(11.82,6.32,.58),(0,8.98,.222),edge,bevel=.016)
    for front,height in zip(STAIRS,FLIGHT):
        length = ENTRY - front + .035
        block("Broad entrance steps",outer,(6.10,length,height),
              (0,front+length*.5,height*.5),edge,bevel=.017)
        box("Limestone nosing",outer,(6.11,.065,.057),(0,front+.023,height-.029),stone,bevel=.004)
    for s in (-1,1):
        for y,z in ((3.46,.14),(4.12,.42),(4.81,LANDING),(5.55,LANDING)):
            cyl("Stair rail baluster",outer,.024,.77,(s*2.66,y,z+.38),iron,verts=12)
        ribbon(outer,"Snow-stair handrail",None,[(s*2.66,3.35,.85),(s*2.66,4.45,1.31),
                (s*2.66,5.64,1.31)],.042,iron)
        x=s*3.68
        block("Red-brick entrance wing",outer,(4.24,.30,6.02),(x,ENTRY+.10,3.58),bricks,bevel=.016)
        box("Miller side wall",outer,(.34,6.26,6.02),(s*5.84,9.01,3.58),brick_side,bevel=0)
        block("Entrance portal pale pilaster",outer,(.23,.38,2.75),(s*1.53,ENTRY-.10,1.94),stone,bevel=.023)
        for xx in (s*2.33,s*3.61,s*4.91):
            for z in (1.88,3.76,5.29):
                box("Deep limestone window surround",outer,(.99,.134,1.19),(xx,ENTRY-.121,z),stone,bevel=.025)
                box("Dawn blue glazing",outer,(.78,.052,.98),(xx,ENTRY-.217,z),glass,bevel=.016)
                for offset in (-.19,.19):
                    box("Double-hung window vertical",outer,(.022,.030,.96),(xx+offset,ENTRY-.254,z),iron,bevel=.004)
                box("Window meeting rail",outer,(.81,.038,.044),(xx,ENTRY-.259,z),iron,bevel=.004)
                box("Projecting stone sill",outer,(1.08,.21,.10),(xx,ENTRY-.183,z-.608),stone,bevel=.009)
        for yy in (7.4,9.4,11.0):
            for z in (3.76,5.29):
                box("Side stone sash",outer,(.103,.89,1.14),(s*6.028,yy,z),stone,bevel=.012)
                box("Side blue glazing",outer,(.049,.73,.945),(s*6.103,yy,z),glass,bevel=.012)
        lamp(outer,s*3.9,1.99,iron,warm)
        Q.bench(outer,s*4.47,3.12,0)
    box("Miller Hall rear brick wall",outer,(11.7,.28,6.0),(0,12.15,3.55),brick_side,bevel=0)
    box("Upper portal solid brick",outer,(3.13,.302,3.57),(0,ENTRY+.106,4.79),bricks,bevel=0)
    box("Dorm limestone fascia",outer,(11.96,.30,.143),(0,ENTRY-.106,6.04),stone,bevel=.018)
    box("Dorm limestone stringcourse",outer,(12,.28,.135),(0,ENTRY-.091,3.23),stone,bevel=.014)
    box("Miller slab parapet",outer,(12.13,6.84,.26),(0,8.96,6.66),stone,bevel=.032)
    box("Miller roof flashing",outer,(11.87,6.64,.20),(0,8.96,6.81),iron,bevel=.019)
    box("Roofline sign carved limestone",outer,(3.50,.338,.59),(0,ENTRY-.187,3.63),stone,bevel=.025)
    Q.text(outer,"Stone lintel lettering","MILLER HALL",(0,ENTRY-.363,3.66),.370,ink)
    Q.text(outer,"Miller State University lintel subhead","OAKRIDGE STATE  •  RESIDENCE LIFE",
           (0,ENTRY-.363,3.44),.098,ink)
    box("1974 brass plaque",outer,(1.004,.076,.46),(1.96,ENTRY-.208,2.52),bronze,bevel=.020)
    Q.text(outer,"Historic plaque title","MILLER HALL",(1.96,ENTRY-.252,2.63),.109,ink)
    Q.text(outer,"Historic plaque year","BUILT 1974 OVER",(1.96,ENTRY-.252,2.50),.066,ink)
    Q.text(outer,"Historic plaque laboratory","SUB-LEVEL LAB 4",(1.96,ENTRY-.252,2.41),.079,ink)
    for x in (2.389,1.534):
        for z in (2.346,2.695):
            cyl("Cast brass plaque rivet",outer,.018,.018,(x,ENTRY-.254,z),ink,axis="Y",verts=12)
    doors = Q.double_doors(outer,"Miller Hall entrance door",0,ENTRY,LANDING,-1)
    city_block(outer,winter,stone,bricks,iron)

    clay = paint("Lobby pale warm plaster", "DBBE9C", rough=.57)
    bottom = paint("Lobby glazed sage wainscot", "537578", rough=.48)
    walnut = paint("Desk waxed walnut", "69412E",rough=.38)
    rib = paint("Desk warm slatted walnut", "83573C",rough=.44)
    porcelain = paint("Miller lobby white enamel", "F0EBDC",rough=.35)
    tile = floor_mat("Miller terrazzo tiles",srgb("9C998B"),srgb("85867B"),"tiles")
    box("Miller lobby terrazzo floor",interior,(10.95,5.99,.12),(0,8.82,LANDING-.06),tile,bevel=0)
    box("Miller lobby plaster ceiling",interior,(11.63,6.08,.12),(0,8.98,3.77),porcelain,bevel=0)
    for s in (-1,1):
        box("Interior side plaster",interior,(.22,5.89,3.22),(s*5.32,8.99,2.17),clay,bevel=0)
        box("Side sage wall band",interior,(.15,5.94,1.03),(s*5.19,8.95,1.075),bottom,bevel=.014)
        box("Entrance wall warm return",interior,(3.88,.13,3.19),(s*3.5,6.064,2.16),clay,bevel=0)
        box("Wall return wainscot",interior,(3.88,.04,1.06),(s*3.51,6.145,1.093),bottom,bevel=.009)
    for xmin,xmax in ((-5.38,-1.19),(.49,1.65),(3.19,5.39)):
        box("Lobby plaster corridor wall",interior,(xmax-xmin,.16,3.13),((xmin+xmax)/2,10.64,2.13),clay,bevel=0)
    box("Lobby corridor lintel plaster",interior,(10.7,.16,.84),(0,10.64,3.35),clay,bevel=0)
    box("Upper doorway wall return",interior,(3.02,.14,.70),(0,6.052,3.37),clay,bevel=0)
    rx,ry=DESK
    for x in (rx-.85,rx+.85):
        block("RA desk wood cheek",interior,(.09,.71,.83),(x,ry,LANDING+.416),walnut,bevel=.022)
    block("RA check-in desk solid counter",interior,(1.87,.785,.084),(rx,ry,LANDING+.867),walnut,bevel=.025)
    block("RA check-in desk front board",interior,(1.77,.082,.76),(rx,ry-.316,LANDING+.423),rib,bevel=.02)
    for j in range(14):
        box("Counter fluted timber face",interior,(.034,.040,.634),(rx-.814+.125*j,ry-.370,LANDING+.421),walnut,bevel=.008)
    box("Check-in brass counter plaque",interior,(.774,.031,.18),(rx,ry-.402,LANDING+.638),bronze,bevel=.009)
    Q.text(interior,"Check-in desk sign","RESIDENCE CHECK-IN",(rx,ry-.422,LANDING+.644),.112,ink)
    box("Lobby oak bulletin board field",interior,(1.41,.089,.86),(-2.14,10.531,2.32),walnut,bevel=.021)
    for j,shade in enumerate(("FFE3AC","C9E7E4","DAA07E","F4EBDD")):
        p=paint("Notice paper "+shade,shade)
        x=-2.61+.306*j
        box("Pinned dorm notice",interior,(.253,.009,.338),(x,10.477,2.335-.09*(j%2)),p,bevel=.003,rot=(0,.07*(-1)**j,0))
        for i in range(4):
            box("Dorm notice printed rows",interior,(.161-.027*(i%3),.005,.008),(x,10.469,2.425-.09*(j%2)-.047*i),ink,bevel=0)
    box("Recessed lobby welcome mat",interior,(2.58,1.29,.018),(0,6.67,LANDING+.012),bottom,bevel=.021)
    label(interior,"Lobby entrance mat lettering","OAKRIDGE STATE",(0,6.46,LANDING+.023),.182,porcelain)
    for x in (-1.1,1.1):
        box("Welcome mat warm border",interior,(.021,1.17,.006),(x,6.67,LANDING+.023),stone,bevel=0)
    sx,sy=STAIR
    stair_door=empty("Stairwell door hinge",interior,(sx-.759,sy,LANDING))
    block("Blue stairwell fire door",interior,(1.48,.095,2.12),(.744,0,1.07),bottom,stair_door,bevel=.02)
    box("Fire door lever",interior,(.22,.092,.059),(1.24,-.088,1.03),iron,stair_door,bevel=.012)
    box("Fire door vision pane",interior,(.323,.022,.46),(.744,-.064,1.65),glass,stair_door,bevel=.016)
    stair_door.rotation_euler.z=math.radians(94)
    for x in (sx-.80,sx+.80):
        box("Stairwell pale jamb",interior,(.113,.231,2.25),(x,sy,LANDING+1.13),stone,bevel=.010)
    box("Stairwell sign panel",interior,(1.285,.079,.29),(sx,sy-.135,3.03),bottom,bevel=.017)
    Q.text(interior,"Stairwell Sub-Level 4 signage","STAIRS / SUB-LEVEL 4",(sx,sy-.183,3.04),.139,porcelain)
    box("Old hall thermostat",interior,(.34,.133,.29),(-1.25,10.51,2.66),porcelain,bevel=.04)
    box("Thermostat dark digital panel",interior,(.231,.021,.116),(-1.25,10.425,2.68),iron,bevel=.011)
    Q.text(interior,"Below freezing thermostat display","−08°F",(-1.25,10.409,2.683),.083,warm)
    for x,y in ((-2.50,7.65),(2.45,7.65),(-1.9,9.66),(2.25,10.06)):
        box("Warm hall square ceiling fixture",interior,(.65,.48,.051),(x,y,3.689),warm,bevel=.03)
        area(interior,"Warm ceiling fill",(x,y,3.58),(0,0,0),49,1.12,(1,.78,.61),size_y=.80).data.use_shadow=False
    entrance_fill=area(interior,"Snow reflected entry light",(0.,6.00,2.48),(0,0,0),92,3.1,(.43,.72,1))
    Q.aim(entrance_fill,(0,9.1,1.32))
    entrance_fill.data.use_shadow=False
    direct=area(interior,"Lobby warm face fill",(.40,7.1,2.67),(0,0,0),82,3.0,(1,.89,.77))
    Q.aim(direct,(-1.58,8.17,1.57))
    direct.data.use_shadow=False
    rng=random.Random(1204)
    for side in (-1,1):
        for ymin,ymax in ((-12.8,-1.09),(1.69,16.37)):
            box("Deep all-over snow on the campus lawn",winter,(5.64,ymax-ymin,.082),
                (side*6.06,(ymin+ymax)/2,.003),snow,bevel=.016)
    for i in range(45):
        x=rng.uniform(-8.6,8.6)
        y=rng.uniform(-1.25,6.0)
        if abs(x)<2.35 and 3.35<y<5.95:
            continue
        z=floor(x,y)
        sphere("Soft scalloped snowbank",winter,1,(x,y,z-.025),snow,scale=(rng.uniform(.45,1.52),
               rng.uniform(.38,.94),rng.uniform(.118,.39)),segs=13)
    for side in (-1,1):
        for i,front in enumerate(STAIRS):
            sphere("Snow drift stair edge",winter,1,(side*2.41,front+.18,FLIGHT[i]),snow,
                   scale=(.57,.49,.24+i*.034),segs=16)
    for i in range(16):
        x,y=rng.uniform(-1.44,1.44),rng.uniform(5.71,7.14)
        sphere("Blown snow by welcome mat",winter,1,(x,y,LANDING+.018),snow,
               scale=(rng.uniform(.10,.44),rng.uniform(.086,.31),rng.uniform(.032,.12)),segs=12)
    sphere("Miller fresh snowy roof",winter,1,(0,8.96,6.91),snow,scale=(5.76,3.22,.20),segs=24)
    return outer,interior,winter,doors


def lighting(scene):
    lights=coll("04 Blue-hour and sun lighting")
    sky=scene.world
    nodes=sky.node_tree.nodes
    bg=nodes.get("Background")
    bg.inputs["Color"].default_value=(*srgb("89A6D2"),1)
    bg.inputs["Strength"].default_value=.55
    data=bpy.data.lights.new("Winter sunrise sun","SUN")
    data.energy=1.62
    data.color=(1,.84,.72)
    data.angle=math.radians(9)
    sun=bpy.data.objects.new("Winter sunrise sun",data)
    lights.objects.link(sun)
    sun.rotation_euler=(.50,-.61,-.27)
    fill=area(lights,"Open blue snow bounce",(1,-6,5.4),(0,0,0),270,10,(.55,.76,1))
    Q.aim(fill,(0,5,1))
    fill.data.use_shadow=False
    rim=area(lights,"Low winter sunrise fill on the stairs",(5.14,1.37,3.74),(0,0,0),428,5.0,(1,.84,.74))
    Q.aim(rim,(-.38,4.96,1.66))
    rim.data.use_shadow=False
    return sun,bg
