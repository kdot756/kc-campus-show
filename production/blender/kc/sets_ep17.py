"""Three connected-looking locations for The Shadow League Controller."""
import math
import random

import bpy

from . import props, sets
from .rig import srgb, torus
from .sets_ep04 import color, light, solid
from .sets_ep06 import label
from .sets_ep14 import board, floor
from .sets_ep16 import wire
from .util import box, coll, cyl, emit_mat, empty, sphere

NAMES={"dorm":"01 Miller Hall game night","quad":"02 Oakridge night quad","void":"03 Shadow League diamond"}
FRONT=(math.pi/2,0,0)
DOOR_Y=3.10
DOOR_LEFT,DOOR_RIGHT=2.69,4.68
SCREEN=(.96,2.16,1.54)
PORTAL=(.96,2.025,1.54)
JACK=(1.30,2.130,.741)
WALL_HIT=(-2.94,2.986,1.53)
MIR_DESK=(-2.88,.826,.80)
COUCH_KC=(-.70,-.472)
COUCH_MICHAEL=(1.15,-.46)
MIR_DORM=(-2.21,1.95)
WAYNE_DORM=(3.66,2.28)
QUAD_KC=(25.12,1.30)
QUAD_SHADOW=(26.57,1.86)
QUAD_REVEAL=(27.31,3.45)
FIELD_X=-29.
BATTER=(FIELD_X-.71,.46)
MOUND=(FIELD_X+.27,5.91)
FIRST=(FIELD_X+4.02,4.58)
SECOND=(FIELD_X-.15,9.05)
ROOF=(FIELD_X-.25,8.50,6.40)


def dorm():
    col=coll(NAMES["dorm"])
    plaster=color("Cream Miller dorm drywall","D7C3A7")
    blue=color("Faded blue Miller College paint","4A6579")
    carpet=color("Woven navy gaming rug","465C71")
    gold=color("Seam and vent steel","9B8568",metal=.44)
    wood=props.wood("Desk walnut for room 214",srgb("99674A"))
    planks=sets.floor_mat("Warm room 214 floorboards",srgb("9E704E"),srgb("C4A47D"),kind="planks")
    floor(col,"Room 214 floor and corridor",(-5.3,5.31,-4.0,6.45),.15,0,planks)
    floor(col,"Navy rug under the console",(-2.30,2.39,-1.23,2.045),.032,.026,carpet)
    for i in range(2):
        end=(i-.5)*4.51
        box("Rug stitched ochre border",col,(.031,3.19,.011),(end,.405,.044),
            color("Rug decorative threads","C49B6F"),bevel=.005)
    for x in (-5.26,5.23):
        solid("College bedroom side wall",col,(.18,8.4,3.56),(x,1.14,1.78),plaster)
    for lo,hi in ((-5.31,DOOR_LEFT),(DOOR_RIGHT,5.25)):
        solid("Miller Hall interior drywall",col,(hi-lo,.18,3.56),((lo+hi)/2,DOOR_Y,1.78),plaster)
        box("Baseboard at drywall",col,(hi-lo,.04,.13),((lo+hi)/2,DOOR_Y-.112,.066),blue,bevel=.006)
    solid("Open dorm door lintel",col,(DOOR_RIGHT-DOOR_LEFT,.21,.87),
          ((DOOR_RIGHT+DOOR_LEFT)/2,DOOR_Y,3.075),plaster)
    solid("Game-night wall behind sofa",col,(10.42,.18,3.54),(0,-3.98,1.77),blue)
    box("Dorm ceiling",col,(10.45,7.17,.12),(0,-.43,3.52),plaster,bevel=0)
    box("Dorm white chair rail",col,(10.40,.049,.095),(0,-3.872,.98),plaster,bevel=.009)
    pennant=color("Indigo campus pennant","293B62")
    box("Miller Hall intramural schedule",col,(2.05,.06,.52),(-.77,-3.854,2.06),pennant,bevel=.028)
    label(col,"Miller Hall on the schedule","OAKRIDGE STATE",(-.77,-3.818,2.14),.16,plaster,rotation=(math.pi/2,0,math.pi))
    label(col,"Intramural baseball schedule","WEEKEND BASEBALL",(-.77,-3.818,1.98),.105,plaster,
          rotation=(math.pi/2,0,math.pi))
    for x in (1.14,1.84,2.54):
        box("Warm painted photo frames",col,(.49,.056,.64),(x,-3.844,1.96),wood,bevel=.032)
        box("Muted blue photo mat",col,(.373,.024,.50),(x,-3.809,1.96),blue,bevel=.008)
    solid("Hall side of room 214",col,(10.49,.17,3.58),(0,6.31,1.79),plaster)
    for x in (DOOR_LEFT,DOOR_RIGHT):
        box("Brushed dorm frame",col,(.085,.23,2.60),(x,DOOR_Y,1.30),gold,bevel=.016)
    hinge=empty("Room 214 front door hinge",col,(DOOR_LEFT+.057,DOOR_Y,.016))
    solid("Room 214 swinging oak door",col,(1.845,.10,2.51),(.912,.009,1.255),wood,hinge)
    box("Main door push lever",col,(.25,.093,.06),(1.52,-.10,1.09),gold,hinge,bevel=.018)
    board(col,"Miller Hall second floor sign","MILLER HALL","SECOND FLOOR",
          (3.69,6.207,2.17),1.58,blue,plaster)

    upholstery=color("Dorm sofa indigo","334A66")
    cushion=color("Dorm sofa denim cushions","58718C")
    solid("Sofa back and channel seam",col,(3.34,.27,.75),(.24,-1.05,.71),upholstery,bevel=.090)
    box("Low sofa frame",col,(3.30,.91,.32),(.24,-.58,.205),upholstery,bevel=.07)
    for x in (-.51,.98):
        box("Sofa cushion",col,(1.47,.760,.11),(x,-.55,.363),cushion,bevel=.053)
    for x in (-1.48,1.97):
        solid("Sloped sofa arm",col,(.21,.87,.45),(x,-.54,.35),upholstery,bevel=.065)
    box("Burgundy throw pillow",col,(.42,.27,.35),(1.75,-.87,.68),
        color("College sofa throw pillow","8D514A"),bevel=.088,rot=(.04,.08,.18))

    dark=color("Matte TV and console graphite","222632")
    led=emit_mat("Cold CRT light",srgb("83D6F0"),2.2)
    solid("Walnut media stand",col,(2.11,.56,.57),(.96,2.48,.321),wood,bevel=.04)
    for x in (.21,1.69):
        box("Console slatted door",col,(.52,.039,.36),(x,2.183,.321),blue,bevel=.019)
    box("Console gray cartridge deck",col,(.56,.30,.13),(1.31,2.286,.655),dark,bevel=.036)
    box("Console plug socket",col,(.11,.014,.060),JACK,color("Rubber socket trim","0B1020"),bevel=.010)
    box("OLED bezel",col,(2.18,.22,1.31),(.96,2.286,1.55),dark,bevel=.043)
    box("TV baseball game pixels",col,(2.044,.014,1.147),SCREEN,
        emit_mat("Videogame blue night sky",srgb("24405C"),1.5),bevel=.020)
    game=empty("Normal on-screen baseball scoreboard",col,(.96,SCREEN[1]-.027,1.55))
    box("CRT arcade pixel field",col,(1.92,.009,.596),(0,0,-.225),
        emit_mat("Videogame turf pixel green",srgb("2D795D"),1.7),game,bevel=0)
    shape=((-0.51,0,-.17),(0,0,.05),(.51,0,-.17),(0,0,-.47),(-0.51,0,-.17))
    wire(col,"Arcade diamond baseline",[shape],led,.009).parent=game
    for n,(x,z) in enumerate(((.0,-.30),(-.50,-.15),(.50,-.15),(.0,.05))):
        box("Pixel base "+str(n),col,(.076,.006,.05),(x,-.005,z),led,game,bevel=0)
    label(col,"On-screen league name","OAKRIDGE BASEBALL",(0,-.016,.35),.13,led,game,rotation=FRONT)
    score=label(col,"Game score after the strikeout","12   -   0",(0,-.016,.17),.138,led,game,rotation=FRONT)
    label(col,"Game inning","3 OUT",(.69,-.017,-.40),.085,led,game,rotation=FRONT)
    tvstand=color("Matte television feet","30353B")
    for x in (.23,1.70):
        box("Television stand foot",col,(.23,.39,.12),(x,2.44,.838),tvstand,bevel=.025)
    box("Tidy cartridge case",col,(.28,.18,.063),(.44,2.390,.641),dark,bevel=.018)

    solid("Mir's engineering desk top",col,(1.54,.64,.080),(MIR_DESK[0],MIR_DESK[1],MIR_DESK[2]),wood)
    for x in (-3.58,-2.18):
        box("Mir bench square leg",col,(.08,.6,.78),(x,.826,.390),dark,bevel=.014)
    for i,tone in enumerate(("CBB185","9ED0CF","6C8CB2")):
        box("Physics notes on the room's back wall",col,(.27,.019,.30),(-2.57+i*.34,2.985,1.85),
            color("Dorm sticky note "+tone,tone),bevel=.010,rot=(0,.15-.15*i,0))
    box("Mir's blue notebook",col,(.22,.27,.055),(-3.21,.906,.867),blue,bevel=.019,rot=(0,0,.15))
    box("Tool tray on desk",col,(.26,.18,.069),(-3.40,1.016,.865),dark,bevel=.034)
    for i in range(4):
        cyl("Lab screwdriver",col,.023,.12,(-3.44+.024*i,1.016,.909),gold,axis="Y",
            verts=10,bevel=.008)
    box("Plaster shelf for dorm photographs",col,(1.36,.24,.075),(-1.89,2.957,2.50),wood,bevel=.02)
    for j,tone in enumerate(("8DBAB4","A36D58","D8B387")):
        box("Miller Hall photo frame",col,(.27,.039,.23),(-2.30+j*.30,2.884,2.64),
            color("Dorm photo "+tone,tone),bevel=.019,rot=(.07,0,.04*j))

    lamp=color("Desk lamp brass", "AF8F64",metal=.63)
    shade=emit_mat("Dorm lamp shade amber",srgb("FFE0A6"),2.3)
    cyl("Warm dorm lamp stem",col,.031,1.81,(-3.92,2.19,.90),lamp,verts=14)
    cyl("Cone lamp shade",col,.26,.300,(-3.92,2.19,1.87),shade,verts=18,r2=.15)
    box("Room blue campus poster",col,(.63,.032,.46),(2.41,3.001,2.42),blue)
    label(col,"Miller room door poster","ROOM 214",(2.41,2.979,2.43),.115,plaster,rotation=FRONT)
    light(col,"Warm game night key",(1.45,.03,3.48),(.15,-.50,.95),450,4.12,(1.,.84,.67),True)
    light(col,"TV blue spill onto couch",(.92,2.07,1.71),(.23,-.54,1.12),119,1.28,(.36,.66,1.0))
    light(col,"Lamp bounce beside Mir",(-3.56,1.57,2.26),(-2.24,1.81,1.11),170,1.75,(1.,.76,.58))
    light(col,"Hallway practical", (3.40,4.81,3.21),(3.68,2.54,.96),205,1.81,(1.,.87,.70))
    return hinge,game


def quad():
    col=coll(NAMES["quad"])
    brick=sets.floor_mat("Rain-dark quad brick",srgb("493F4D"),srgb("6B5559"),kind="brick")
    grass=color("Miller Hall nighttime ground","192C37")
    stone=color("Dark campus cut stone","4C535D")
    coping=color("Chipped stone molding","6E737F")
    iron=color("Lamppost matte iron","1D2430",metal=.56)
    lamp=emit_mat("Honey campus lamp glass",srgb("FFE5AF"),3.7)
    windows=emit_mat("Oakridge midnight office windows",srgb("DDC09A"),1.19)
    floor(col,"Rain-dark quad path",(20,33,-4.2,8.6),.16,0,brick)
    for x in (20.54,32.52):
        floor(col,"Campus lawn below the pathway",(x-2.7,x+2.7,-4.24,10.2),.15,-.018,grass)
    for x,y in ((23.1,4.01),(27.90,3.76),(30.75,5.44)):
        solid("Quad alley stone column",col,(.76,.78,2.97),(x,y,1.485),stone,bevel=.055)
        for z,d,h in ((.10,.91,.199),(2.73,.84,.15),(3.03,.91,.17)):
            box("Quad limestone pilaster cap",col,(d,d,h),(x,y,z),coping,bevel=.032)
        for z in (.572,1.23,1.889):
            box("Pillar stone seam",col,(.75,.021,.024),(x,y-.401,z),iron,bevel=.003)
    for x,y in ((24.0,2.46),(30.15,3.22),(21.60,6.31)):
        cyl("Oakridge lamppost",col,.050,2.92,(x,y,1.46),iron,verts=14,bevel=.019)
        cyl("Victorian lamp base",col,.113,.16,(x,y,.08),stone,verts=16)
        cyl("Hexagonal glowing lamp housing",col,.156,.25,(x,y,2.99),lamp,verts=6)
        cyl("Lamppost cap cover",col,.196,.062,(x,y,3.144),iron,verts=6)
        cyl("Lamppost top spike",col,.072,.13,(x,y,3.226),iron,verts=6,r2=.018)
        light(col,"Warm pool below quad lamp",(x+.14,y-.16,2.87),(x+.6,y-1.25,.85),
              210,1.58,(1.,.70,.44),True)
    board(col,"Miller Hall courtyard wayfinding","MILLER HALL","OAKRIDGE STATE",
          (23.12,3.605,2.30),1.32,iron,lamp)
    for i,(x,y,h,w) in enumerate(((20.3,9.9,5.0,2.9),(24.4,10.6,5.7,3.6),(28.9,10.6,6.5,2.47),(32.8,10.9,4.8,3.12))):
        box("Campus city silhouette",col,(w,1.43,h),(x,y,h/2),
            color(f"Night campus building tone {i}","2B3243"),bevel=.025)
        for a in range(2):
            for z in (1.93,3.06,4.20):
                box("Warm office window in skyline",col,(.43,.028,.56),(x+(.65 if a else -.62),y-.728,z),
                    windows,bevel=0)
    for i,(x,y,z) in enumerate(((21,3.55,1.67),(28.58,5.53,1.71),(32.31,4.87,1.79))):
        cyl("Quad maple trunk",col,.089,1.70,(x,y,.84),iron,verts=10)
        sphere("Night tree canopy silhouette",col,1.18,(x,y,z),grass,scale=(.90,.82,1.22),segs=9)
    light(col,"Cold rim beyond the pillar",(27.99,4.05,5.55),(26.42,1.71,1.36),460,3.07,(.43,.49,1.))
    light(col,"Fill on path from residence windows",(24.07,-2.06,3.5),(25.07,1.35,1.15),
          167,3.62,(.66,.74,1.0))


def stadium():
    col=coll(NAMES["void"])
    rng=random.Random(1709)
    obsidian=color("Shadow League slate","241B34",metal=.16,rough=.64)
    facet=color("Floating wall basalt facets","392B4D",metal=.13,rough=.68)
    clay=color("Night diamond hematite","51304F",rough=.85)
    cool=emit_mat("Purple league foul-line phosphor",srgb("D871FF"),3.9)
    blue=emit_mat("Neon lock cyan",srgb("6DCCFA"),3.3)
    amber=emit_mat("Shadow League amber digits",srgb("F8CD91"),2.45)
    dim=emit_mat("Muted violet stone fissure",srgb("8C43C3"),2.1)
    field_hex=((-7,-2.2),(7,-2.2),(8,3.8),(5.9,11.9),(.5,14.0),(-5.8,11.7),(-8.2,4.2))
    pts=[(x+FIELD_X,y,z) for z in (-.95,-.05) for x,y in field_hex]
    n=len(field_hex)
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    data=bpy.data.meshes.new("Floating stadium foundation mesh")
    data.from_pydata(pts,[],faces)
    data.materials.append(obsidian)
    foundation=bpy.data.objects.new("Floating seven-sided stadium foundation",data)
    col.objects.link(foundation)
    lines=[[(x+FIELD_X,y,-.024) for x,y in (*field_hex,field_hex[0])]]
    wire(col,"Underlit floating island edge",lines,dim,.030)
    for i,(x,y) in enumerate(field_hex):
        ob=cyl("Downward lithic island spur",col,.72+rng.uniform(0,1.09),1.82+rng.uniform(0,1.58),
               (x+FIELD_X*.999,y,-1.69),facet,verts=5,r2=.36)
        ob.rotation_euler.y=math.pi
    cyl("Shadow plate dust circle",col,1.76,.050,(FIELD_X,.06,-.035),clay,verts=52)
    cyl("Raised crystalline pitching mound",col,1.18,.13,(*MOUND,.005),facet,verts=30,bevel=.028)
    box("Pitcher's illuminated rubber",col,(.62,.15,.050),(MOUND[0],MOUND[1]+.44,.078),blue,bevel=.010)
    plate=(FIELD_X,.14,.004)
    box("Neon home plate",col,(.44,.41,.061),plate,blue,bevel=.050,rot=(0,0,math.pi/4))
    first=(FIRST[0],FIRST[1],.011)
    second=(SECOND[0],SECOND[1],.011)
    third=(FIELD_X-4.11,4.50,.009)
    for x,y,z in (first,second,third):
        box("Fluorescent base plate",col,(.40,.41,.082),(x,y,z),cool,bevel=.047,rot=(0,0,math.pi/4))
    wire(col,"Purple first and third baselines",[[plate,first,second,third,plate]],cool,.034)
    wire(col,"Cyan chalk batter's box",
         [[(FIELD_X+x,y,.009) for x,y in ((-1.25,-.50),(-.30,-.50),(-.30,1.04),(-1.25,1.04),(-1.25,-.50))]],
         blue,.022)
    for side in (-1,1):
        for i in range(3):
            x=FIELD_X+side*(5.65+.63*i)
            box("Shadow crowd bleacher courses",col,(.72,7.26,.27),(x,6.23,.17+.41*i),
                obsidian,bevel=.04)
            box("Neon bleacher ledge",col,(.035,7.26,.038),(x-side*.379,6.23,.31+.41*i),dim,bevel=.011)
            for j in range(7):
                y=3.36+.91*j
                z=.59+.41*i
                # Faceted crowd reliefs are sculpted into the stands.
                cyl("Basalt supporter mask relief",col,.26,.45,(x,y,z),facet,verts=5,r2=.37)
                for dx in (-.062,.043):
                    box("Glow in crowd mask relief",col,(.066,.019,.041),(x+dx,y-.238,z+.058),
                        dim,bevel=.008)
    box("Violet stadium scoreboard",col,(4.96,.26,1.59),(FIELD_X,11.20,2.79),obsidian,bevel=.08)
    box("Scoreboard neon underline",col,(4.52,.029,.055),(FIELD_X,11.047,2.557),dim,bevel=.018)
    label(col,"Title on field scoreboard","SHADOW LEAGUE",(FIELD_X,11.037,3.27),.34,cool,rotation=FRONT)
    label(col,"Inning number","BOTTOM 9  /  BASES LOADED",(FIELD_X,11.032,2.84),.175,amber,rotation=FRONT)
    label(col,"Stadium warning","WIN TO LEAVE",(FIELD_X,11.028,2.34),.192,blue,rotation=FRONT)
    for x in (FIELD_X-1.86,FIELD_X+1.86):
        cyl("Scoreboard steel leg",col,.08,2.03,(x,11.15,1.03),facet,verts=9)
    for j in range(18):
        x=FIELD_X+rng.uniform(-17,17)
        y=rng.uniform(13.7,25.)
        z=rng.uniform(-.95,7.99)
        ob=cyl("Obsidian crystal island beyond stadium",col,rng.uniform(.29,1.61),rng.uniform(1.18,5.03),
               (x,y,z),obsidian if j%2 else facet,verts=5,r2=.16)
        ob.rotation_euler=(rng.uniform(-.32,.32),rng.uniform(-.58,.58),rng.uniform(-.5,.5))
    for i in range(48):
        x=FIELD_X+rng.uniform(-18.,18.)
        y=rng.uniform(12.7,24.0)
        z=rng.uniform(1.05,14.16)
        s=rng.uniform(.024,.083)
        sphere("Faint pinprick in the shadow sky",col,s,(x,y,z),dim if i%3 else blue,
               scale=(.76,.60,1.0),segs=7)
    for r,w in ((3.43,.037),(3.68,.018)):
        torus("Broken arc defining the ceiling boundary",col,r,w,ROOF,dim,None,
              rot=(math.radians(24),0,math.radians(16)),seg=66,rseg=5)
    light(col,"Tungsten stadium strike key",(FIELD_X+3.63,-3.20,4.54),(FIELD_X,.39,1.1),
          630,4.75,(.90,.65,1.),True)
    light(col,"Hot violet rim on the pitching mound",(FIELD_X-3.25,9.15,7.59),(FIELD_X,5.57,1.60),
          1450,5.28,(.60,.20,1.0),True)
    light(col,"Opposing icy rim at home plate",(FIELD_X+5.38,3.75,4.04),(FIELD_X,.39,.96),
          575,4.01,(.33,.53,1.))
    light(col,"Scoreboard blue floodlight",(FIELD_X+1.63,13.41,6.16),(FIELD_X,7.4,.65),
          995,3.45,(.32,.48,1.0))