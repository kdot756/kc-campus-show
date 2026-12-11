"""Daylit Miller Hall and the brick quad where Wayne's chase plays out."""
import math

import bpy

from . import props, sets, sets_ep09 as campus
from .rig import srgb
from .sets_ep04 import color, light, solid
from .sets_ep06 import label
from .sets_ep14 import back_wall, board, floor
from .util import box, coll, cyl, emit_mat, empty, sphere

LOUNGE_NAME = "01 Miller Hall daytime lounge"
QUAD_NAME = "02 Miller Hall and Oakridge quad"
LX = 27.0
LOUNGE_DOOR = 3.23
LOUNGE_OPENING = (2.06, 4.20)
TABLE = (LX + .07, .49, .548)
CHIP_TABLE = (LX + .40, .83, .724)
WRAPPER = (LX - .43, .24, .564)
SANDWICH_TABLE = (LX + .66, .45, .618)

PORCH_X, PORCH_DOOR = -2.45, 4.42
STEPS = (2.70, 3.03, 3.36)
STEP_HEIGHT = .128
PLANTER = (5.68, 2.25)
CURB_X = -4.23


def quad_floor(x, y):
    if y >= PORCH_DOOR and abs(x-PORCH_X) <= 2.48:
        return STEP_HEIGHT*3
    if abs(x - PORCH_X) > 1.75:
        return 0.
    return sum(y >= step for step in STEPS) * STEP_HEIGHT


def lounge():
    collection = coll(LOUNGE_NAME)
    cream = color("Miller Hall warm ivory plaster", "E9DABB")
    pine = props.wood("Daytime lounge oak", srgb("9A643F"), scale=3.8)
    teal = color("Miller lounge sea glass wainscot", "316879")
    trim = color("Dorm white trim", "F7E9D9")
    metal = color("Door brushed bronze", "8A7463", metal=.48)
    sofa = color("Lounge blue-gray woven upholstery", "526D81")
    pillow = color("Sofa burnt orange pillow", "D7764F")
    accent = color("Sofa sage pillow", "AAB487")
    rug = color("Common room heather teal", "527A78")
    rug_dark = color("Rug bordered bands", "3D565E")
    wood_floor = sets.floor_mat("Daytime warm oak floor", srgb("99714F"), srgb("C2A077"), kind="planks")
    floor(collection, "Lounge and continuous dorm hall floor", (LX-4.55,LX+4.55,-4.,6.15),.16,0,wood_floor)
    solid("Warm plaster side wall",collection,(.18,7.30,3.36),(LX-4.47,-.38,1.68),cream)
    solid("Right dorm lounge side wall",collection,(.18,10.04,3.36),(LX+4.46,1.12,1.68),cream)
    box("Room ceiling",collection,(9.0,7.36,.095),(LX,-.32,3.40),trim,bevel=.008)
    hinges = back_wall(collection,LX,LOUNGE_DOOR,(-4.40,4.38),LOUNGE_OPENING,cream,teal,trim,pine,metal)
    solid("Long hall rear wall",collection,(9.00,.15,3.36),(LX,6.13,1.68),cream)
    board(collection,"Door number","EAST LOUNGE","MILLER HALL", (LX+3.10,3.088,2.66),1.39,teal,trim)
    board(collection,"Hallway wayfinding","QUAD →","OAKRIDGE STATE", (LX+3.05,6.020,1.85),1.72,teal,trim)

    for x in (LX-2.80, LX-.62):
        box("Oak sun window casing",collection,(1.95,.101,1.82),(x,3.08,2.05),pine,bevel=.021)
        glass = emit_mat("Clear pale turquoise daylight",srgb("A5D8E3"),.46)
        box("Daytime sky through lounge window",collection,(1.79,.021,1.65),(x,3.020,2.05),glass,bevel=.011)
        for offset, width, height in ((-.65,.31,.63),(-.19,.43,.43),(.42,.51,.75),(.71,.22,.46)):
            skyline = color("Daytime city silhouette", "7EA6AE")
            box("Apartments past campus",collection,(width,.014,height),(x+offset,2.998,1.23+height/2),skyline,bevel=.003)
        for offset in (-.57,.02,.59):
            box("Window mullion",collection,(.038,.05,1.67),(x+offset,2.980,2.05),trim,bevel=.004)
        box("Window transom",collection,(1.79,.047,.042),(x,2.966,2.21),trim,bevel=.004)
        box("Oak window sill",collection,(2.0,.27,.058),(x,2.93,1.145),pine,bevel=.012)

    floor(collection,"Flat weave common room rug",(LX-2.44,LX+2.18,-.98,1.19),.016,.011,rug)
    for y in (-.92,-.82,1.04,1.13):
        box("Rug border",collection,(4.58,.034,.004),(LX-.13,y,.013),rug_dark,bevel=0)
    for x,y,z_angle in ((LX+.91,2.53,0),(LX-3.41,.01,math.pi/2)):
        seat = empty("Lounge couch", collection, (x,y,0))
        seat.rotation_euler.z = z_angle
        solid("Couch low oak base",collection,(1.94,.75,.39),(0,0,.28),sofa,seat,bevel=.057)
        solid("Couch upholstered back",collection,(1.92,.18,.68),(0,.32,.62),sofa,seat,bevel=.064)
        for dx, shade in ((-.49,pillow),(.49,accent)):
            box("Couch upholstered cushion",collection,(.83,.58,.156),(dx,-.047,.48),sofa,seat,bevel=.055)
            box("Knit scatter cushion",collection,(.36,.18,.31),(dx,.21,.67),shade,seat,bevel=.053,rot=(.18,.16,dx*.24))
        for dx in (-.92,.92):
            box("Couch arm",collection,(.17,.74,.31),(dx,-.030,.53),sofa,seat,bevel=.063)

    solid("Low solid oak coffee table top",collection,(1.69,.84,.075),(*TABLE[:2],TABLE[2]-.038),pine,bevel=.045)
    for dx in (-.73,.73):
        for dy in (-.32,.32):
            solid("Coffee table legs",collection,(.072,.071,.48),(TABLE[0]+dx,TABLE[1]+dy,.243),metal,bevel=.011)
    box("Campus newspaper on coffee table",collection,(.31,.22,.019),(LX-.44,.73,.559),trim,bevel=.008,rot=(0,0,.22))
    label(collection,"Oakridge Daily masthead","THE OAKRIDGE DAILY",(LX-.44,.78,.570),.026,teal,rotation=(0,0,.22))
    box("Closed engineering notebook under the Rizz board",collection,(.313,.25,.133),
        (CHIP_TABLE[0]-.045,CHIP_TABLE[1]-.08,.6145),teal,bevel=.011)
    board(collection,"Dorm notice board","RESIDENCE LIFE","STUDY NIGHT  /  THU 7 PM", (LX+1.28,3.076,2.10),1.32,teal,trim)
    for i, shade in enumerate(("D5A874","EDD8A6","A0B7B2","D58D79")):
        box("Residence board pinned flyer",collection,(.18,.021,.25),(LX+.96+.21*i,3.084,1.70+(i%2)*.065),
            color("Lounge note "+shade,shade),bevel=.004,rot=(0,-.09+.06*i,0))
    for x,y in ((LX-3.90,2.58),(LX-2.98,2.67),(LX+4.03,-1.0)):
        cyl("Stoneware lounge plant pot",collection,.20,.329,(x,y,.166),trim,verts=12,r2=.225,bevel=.021)
        for j in range(6):
            angle = j * math.tau/6
            blade = color("Houseplant leaf "+str(j%2),("4B7751","689668")[j%2])
            leaf = sphere("Rubber plant broad leaf",collection,1,(x+.12*math.cos(angle),y+.12*math.sin(angle),.44+j*.039),
                          blade,scale=(.20,.073,.106),segs=8)
            leaf.rotation_euler.z = angle

    light(collection,"Daytime window key",(LX-1.85,2.67,2.90),(LX-.26,.66,1.06),381,3.82,(1.,.90,.69))
    light(collection,"Warm soft front key",(LX+.2,-2.83,2.82),(LX+.14,.92,1.19),351,4.39,(1.,.94,.83),True)
    light(collection,"Cool wall bounce",(LX-3.3,.40,2.75),(LX+.4,1.24,1.32),148,2.7,(.73,.86,1.))
    light(collection,"Dorm hall daylight",(LX+3.12,4.90,2.89),(LX+3.14,3.36,.95),218,2.50,(.79,.92,1.))
    return hinges


def dorm_front(collection, brick, stone, dark, glass):
    y = PORCH_DOOR
    left, right = PORCH_X-1.10, PORCH_X+1.10
    for a,b in ((-8.20,left),(right,8.55)):
        solid("Miller Hall brick facade",collection,(b-a,.34,6.24),((a+b)/2,y+.14,3.12),brick,bevel=.015)
        box("Limestone building foot",collection,(b-a,.33,.21),((a+b)/2,y-.049,.15),stone,bevel=.018)
    solid("Residence entrance lintel",collection,(2.28,.34,3.02),(PORCH_X,y+.11,4.71),brick,bevel=.016)
    for x in (-7.02,-5.40,-.49,1.12,2.75,4.38,6.01,7.58):
        for z in (1.97,4.48):
            box("Residence limestone sash",collection,(.99,.158,1.49),(x,y-.076,z),stone,bevel=.018)
            box("Residence glass pane",collection,(.81,.040,1.29),(x,y-.166,z),glass,bevel=.015)
            box("Residence window divider",collection,(.042,.029,1.26),(x,y-.190,z),dark,bevel=.003)
            box("Residence window transom",collection,(.81,.029,.043),(x,y-.191,z+.28),dark,bevel=.004)
        box("Miller Hall band sill",collection,(.99,.27,.083),(x,y-.135,1.201),stone,bevel=.012)
    box("Cornice under Miller Hall roof",collection,(17.02,.55,.32),(.19,y,6.06),stone,bevel=.026)
    box("Miller Hall sign backing",collection,(3.20,.11,.47),(PORCH_X,y-.25,3.42),dark,bevel=.029)
    label(collection,"Dorm facade name","MILLER HALL",(PORCH_X,y-.313,3.43),.275,stone,rotation=(math.pi/2,0,0))
    hinges = []
    for side, x in ((1,left),(-1,right)):
        solid("Limestone door side return",collection,(.21,.37,2.56),(x-side*.071,y-.04,1.666),stone,bevel=.014)
        hinge = empty("Porch door pivot",collection,(x+side*.071,y,STEP_HEIGHT*3),size=.08)
        panel = solid("Dorm porch door leaf",collection,(1.01,.10,2.43),(side*.505,0,1.214),dark,hinge,bevel=.024)
        panel["check_door"] = True
        box("Entrance blue inset window",collection,(.73,.034,1.14),(side*.505,-.062,1.48),glass,hinge,bevel=.016)
        box("Porch door brass pushplate",collection,(.34,.039,.075),(side*.617,-.073,.94),stone,hinge,bevel=.013)
        hinges.append(hinge)
    for index, low in enumerate(STEPS,1):
        high=PORCH_DOOR+1.66
        box("Miller steps limestone tread",collection,(3.50,high-low,STEP_HEIGHT),
            (PORCH_X,(low+high)/2,STEP_HEIGHT*(index-.5)),stone,bevel=.006)
        box("Rounded stair contrast edge",collection,(3.52,.075,.032),(PORCH_X,low+.029,STEP_HEIGHT*index-.022),dark,bevel=.006)
    floor(collection,"Residence vestibule side passage",(PORCH_X-2.48,PORCH_X+2.48,4.72,6.60),.10,STEP_HEIGHT*3,stone)
    box("Entrance interior back wall",collection,(5.02,.13,2.65),(PORCH_X,6.65,1.70),dark,bevel=.013)
    for x in (left-.39,right+.39):
        box("Weather canopy support",collection,(.13,.17,2.55),(x,y-.53,1.68),stone,bevel=.018)
    box("Slate rain canopy",collection,(3.38,.82,.17),(PORCH_X,y-.34,3.045),dark,bevel=.035)
    return tuple(hinges)


def quad():
    collection = coll(QUAD_NAME)
    grass = color("Oakridge spring grass", "689347", rough=.90)
    stone = color("Dorm limestone", "D3C5A7", rough=.75)
    dark = color("Campus slate metal", "335B60", rough=.56, metal=.18)
    glass = color("Dorm blue reflected sky", "648A99", rough=.24, metal=.24)
    brick = campus.brick("Miller Hall red brick", "AF694F", "8F4E3D", "D0AF95", "XZ")
    pavers = campus.brick("Worn red quad brick", "BF8263", "9F634C", "D5B39D")
    shade = color("Bricked curb caps", "D3AA8F", rough=.78)
    floor(collection,"Campus and lawn land",(-28.,28.,-17.,17.),.095,-.018,grass)
    floor(collection,"Main brick chase path",(-17.,17.,-1.57,2.04),.09,0.,pavers)
    floor(collection,"Entrance branch walk",(PORCH_X-1.76,PORCH_X+1.76,1.81,2.77),.09,0.,pavers)
    for i in range(32):
        x = -15.5 + i
        box("Brick path bordering inset",collection,(.99,.13,.037),(x,-1.57,-.002),shade,bevel=.006)
    for i in range(7):
        box("Raised landscaping step at the curb",collection,(.31,.18,.115),(CURB_X+.31*(i-3),1.92,.055),brick,bevel=.012)
    for x,y in (PLANTER,(-6.36,3.26),(8.75,-2.62)):
        solid("Dorm brick planter retaining wall",collection,(2.34,.89,.676),(x,y,.338),brick,bevel=.031)
        solid("Broad brick planter cap",collection,(2.47,1.02,.092),(x,y,.714),stone,bevel=.018)
        box("Planter inset earth and ground cover",collection,(2.12,.65,.062),(x,y,.780),grass,bevel=.032)
        for i,color_code in enumerate(("638E47","769747","80AB5D","638551","699B58")):
            sphere("Planter rounded foliage",collection,1,(x-.91+i*.45,y+.01,.86),
                color("Trimmed shrub "+color_code,color_code),scale=(.31,.28,.21-(i%2)*.045),segs=9)
    campus.bench(collection,-9.11,3.08,5)
    campus.bench(collection,10.57,4.21,-6)
    for i,(x,y,height) in enumerate(((-8.9,3.1,3.8),(8.8,4.8,4.4),(-7.7,-3.9,3.6),
                                     (7.1,-3.8,4.3),(-12.1,3.5,4.8),(13.1,2.5,4.6))):
        campus.oak(collection,150+i,x,y,height,False)
    campus.campus_background(collection,stone,brick)
    for x,y,w,h in ((-18,23,6.4,12),(-11,25,6.1,10),(8,22,6.38,14),(17,26,7.6,13.9)):
        box("Oakridge apartments skyline",collection,(w,4.9,h),(x,y,h/2),color("City high-rise", "A2B2BD"),bevel=.024)
        for z in range(2,int(h),2):
            box("Skyline soft blue window band",collection,(w*.76,.04,.37),(x,y-2.47,z),glass,bevel=.008)

    for x,y in ((-5.28,3.48),(4.10,3.51),(10.93,1.15)):
        cyl("Quad black iron lantern post",collection,.049,2.4,(x,y,1.2),dark,verts=10)
        box("Campus lantern shade",collection,(.24,.24,.33),(x,y,2.57),stone,bevel=.022)
        cyl("Campus lantern top",collection,.18,.12,(x,y,2.76),dark,verts=4,r2=.03)
        box("Green Oakridge banner",collection,(.58,.058,.93),(x+.29,y,1.98),dark,bevel=.022)
        label(collection,"Oakridge banner lettering","OAKRIDGE",(x+.29,y-.035,2.06),.078,stone,rotation=(math.pi/2,0,0))
        label(collection,"Oakridge state lettering","STATE",(x+.29,y-.037,1.90),.078,stone,rotation=(math.pi/2,0,0))

    hinges = dorm_front(collection,brick,stone,dark,glass)
    sun_data = bpy.data.lights.new("Oakridge warm afternoon sun", "SUN")
    sun_data.energy, sun_data.color, sun_data.angle = 2.0, (1.,.91,.80), math.radians(7.)
    sun = bpy.data.objects.new(sun_data.name, sun_data)
    collection.objects.link(sun)
    sun.rotation_euler = (.52,-.60,-.35)
    light(collection,"Quad soft skylight",(0,-5,8.8),(0,1,0),540,13,(.73,.86,1),True)
    light(collection,"Porch soft face fill",(PORCH_X-1.24,.44,2.78),(PORCH_X,3.78,1.81),255,3.25,(1.,.95,.89))
    light(collection,"Soft dorm entrance spill",(PORCH_X,5.46,2.67),(PORCH_X,3.92,1.23),135,2.51,(1.,.83,.65))
    return hinges
