"""Miller Hall common lounge for the original R6 game-night scene."""
import math
import random

import bpy

from . import props, sets
from .rig import srgb
from .sets_ep04 import color, light, solid
from .sets_ep06 import label
from .util import box, coll, cyl, emit_mat, empty, fabric

FRONT = (math.pi/2, 0, 0)
BACK = (math.pi/2, 0, math.pi)
GROUND = .026
DOOR_Y, DOOR_LEFT, DOOR_RIGHT = 3.64, 2.94, 4.76
ENTRY = (3.81, 3.91)
TABLE = (.70, -.45, .602)
CHARGE = (2.98, 1.87, .826)
TV = (.12, -3.12, 1.49)
SEATS = {
    "KC": (-1.95, 1.53, 4),
    "Mir": (.40, 1.53, -7),
    "Michael": (-3.56, 1.53, 25),
    "Wayne": (3.00, -.60, -34),
    "Caldie": (1.64, 1.54, -10),
}


def sign(col, name, top, bottom, at, width, board, lettering):
    x, y, z = at
    box(name, col, (width,.06,.43), at, board, bevel=.018)
    label(col, name+" name", top, (x,y-.037,z+.066), .145, lettering, rotation=FRONT)
    label(col, name+" line", bottom, (x,y-.038,z-.103), .084, lettering, rotation=FRONT)


def sofa(col, name, xy, width, seats, angle, fabrics, foot):
    dark, cushion, piping = fabrics
    root = empty(name,col,(*xy,GROUND))
    root.rotation_euler.z = math.radians(angle)
    solid(name+" base",col,(width,1.015,.267),(0,0,.219),dark,root,bevel=.085)
    solid(name+" back",col,(width,.248,.646),(0,.405,.548),dark,root,bevel=.079)
    for side in (-1,1):
        x = side*(width/2-.125)
        solid(name+" armrest",col,(.248,.925,.404),(x,-.03,.387),dark,root,bevel=.065)
        for y in (-.36,.36):
            box(name+" wood foot",col,(.16,.16,.087),(x,y,.044),foot,root,bevel=.018)
    for index in range(seats):
        w = (width-.47)/seats
        x = (index+.5-seats/2)*w
        box(name+" seat cushion",col,(w-.021,.729,.111),(x,-.060,.352),cushion,root,bevel=.043)
        box(name+" back cushion",col,(w-.022,.210,.415),(x,.32,.651),cushion,root,
            bevel=.076,rot=(-.11,0,0))
        box(name+" stitched seam",col,(w-.076,.015,.018),(x,-.423,.355),piping,root,bevel=.003)
    return root


def build():
    setcol = coll("01 Miller Hall common lounge")
    outside = coll("02 Oakridge State through the windows")
    furniture = coll("03 Lounge movable furniture")
    lights = coll("04 Lodge lights")
    matte = color("Lounge limestone paint","C6ADA1")
    navy = color("Lounge blue-black teal paint","214657")
    teal = color("Lounge hall enamel teal","376472")
    brass = color("Lounge antique metal","AD8554",rough=.43,metal=.55)
    ivory = color("Lounge glazed parchment","EBDEBE")
    honey = props.wood("Lounge wood and veneer",srgb("77513F"))
    dark = color("Lounge electronics graphite","20242F",rough=.38)
    slate = color("Lounge painted window mullions","243144",rough=.46)
    plaster = color("Lounge plaster ceiling","D8C9BA")
    rug = fabric("Lounge marled carpet",srgb("2D465A"),"knit",rough=.85)

    box("Miller lounge and corridor floor",setcol,(10.42,11.1,.14),(0,1.14,-.07),
        sets.floor_mat("Lounge maple parquet",srgb("A47251"),srgb("C19573")),bevel=0)
    box("Lounge navy wool rug",setcol,(7.64,4.48,.025),(.08,.13,.0125),rug,bevel=.008)
    for x in (-3.66,3.82):
        box("Carpet double saddle border",setcol,(.055,4.34,.007),(x,.13,.029),brass,bevel=0)
    for y in (-2.008,2.268):
        box("Carpet end stripe",setcol,(7.49,.055,.007),(.08,y,.029),brass,bevel=0)
    for x in (-5.25,5.25):
        solid("Common lounge side partition",setcol,(.16,7.92,3.76),(x,-.26,1.88),matte,bevel=0)
        box("Common lounge side wainscoting",setcol,(.06,7.83,.91),(x*.987,-.26,.455),navy)
    box("Ceiling panels",setcol,(10.5,7.95,.09),(0,-.27,3.82),plaster,bevel=0)
    solid("TV wall",setcol,(10.5,.16,3.80),(0,-4.21,1.90),navy,bevel=0)
    for x in (-3.75,-3.51,-3.27,-3.03,3.0,3.24,3.48,3.72):
        box("Vertical walnut acoustic slat",setcol,(.085,.08,3.15),(x,-4.08,1.68),honey,bevel=.008)
    window_lo,window_hi = -4.82,-.47
    for lo,hi in ((-5.3,window_lo),(window_hi,DOOR_LEFT),(DOOR_RIGHT,5.3)):
        solid("North lounge wall pier",setcol,(hi-lo,.16,3.8),((lo+hi)/2,DOOR_Y,1.90),matte,bevel=0)
    for z,height in ((.57,1.14),(3.50,.60)):
        solid("Window wall fill",setcol,(window_hi-window_lo,.16,height),
              ((window_lo+window_hi)/2,DOOR_Y,z),navy if z<1 else matte,bevel=0)
    solid("Hall entry header",setcol,(DOOR_RIGHT-DOOR_LEFT,.16,1.17),
          ((DOOR_LEFT+DOOR_RIGHT)/2,DOOR_Y,3.215),matte,bevel=0)
    for x in (window_lo,window_hi,-3.73,-2.65,-1.56):
        box("Lounge window mullion",setcol,(.082,.21,2.06),(x,DOOR_Y,2.18),slate,bevel=.012)
    for z in (1.15,2.06,3.20):
        box("Lounge window rail",setcol,(window_hi-window_lo+.13,.28,.087),
            ((window_lo+window_hi)/2,DOOR_Y,z),slate,bevel=.013)
    box("Deep walnut window sill",setcol,(window_hi-window_lo+.14,.38,.086),
        ((window_lo+window_hi)/2,DOOR_Y-.085,1.115),honey,bevel=.019)

    for x in (DOOR_LEFT,DOOR_RIGHT):
        box("Fire door frame",setcol,(.087,.27,2.65),(x,DOOR_Y,1.325),slate,bevel=.013)
    box("Fire door header trim",setcol,(1.91,.27,.09),(3.85,DOOR_Y,2.65),slate,bevel=.013)
    door = empty("Lounge door right hinge",furniture,(DOOR_RIGHT-.06,DOOR_Y,.024))
    solid("Lounge oak swing door",furniture,(1.695,.106,2.59),(-.843,0,1.301),honey,door,bevel=.027)
    box("Door push plate",furniture,(.36,.014,.19),(-1.36,-.06,1.13),brass,door,bevel=.016)
    box("Door lever",furniture,(.21,.113,.057),(-1.43,-.10,1.14),slate,door,bevel=.016)
    sign(setcol,"Miller Hall lounge sign","MILLER HALL","COMMON LOUNGE",
         (1.45,DOOR_Y-.107,2.70),2.35,navy,ivory)
    sign(setcol,"Residence quiet hours","QUIET HOURS","SUN–THU  10 PM",
         (1.43,DOOR_Y-.108,1.75),1.51,teal,ivory)
    sign(setcol,"Entry room number","LOUNGE","1 0 8", (3.80,DOOR_Y-.11,2.98),1.30,navy,ivory)
    solid("Corridor far wall",setcol,(5.9,.14,3.8),(2.55,6.60,1.90),teal)
    box("Corridor wall dado",setcol,(5.9,.10,.18),(2.55,6.47,.96),ivory)
    for x in (2.36,4.99):
        box("Corridor display case",setcol,(.58,.09,.83),(x,6.49,1.67),honey,bevel=.021)
        box("Hall blue display print",setcol,(.48,.03,.71),(x,6.43,1.67),navy)
    sign(setcol,"Hall exit marker","OAKRIDGE STATE","RESIDENCE LIFE",(3.72,6.46,2.26),1.81,slate,ivory)

    campus_shadow = color("Quad blue hour shadow","253454")
    brick = color("Oakridge State evening brick","654851")
    stone = color("Oakridge State evening limestone","7F8294")
    pane = emit_mat("Warm lit campus study windows",srgb("C99555"),1.15)
    neon = emit_mat("Lounge honey practical",srgb("F8D38F"),2.0)
    rng = random.Random(18)
    for index, x in enumerate((-11.0,-6.4,-1.8,2.3)):
        w, h = (3.5,3.15,3.60,2.9)[index], (6.75,4.98,7.94,5.72)[index]
        y = 10.8 + (index%2)*1.74
        box("Oakridge residence brick mass",outside,(w,2.0,h),(x,y,h/2-.19),brick,bevel=.028)
        box("Limestone campus parapet",outside,(w+.22,2.12,.24),(x,y,h-.11),stone,bevel=.02)
        for floor_index in range(4):
            z = 1.65+floor_index*h*.175
            box("Residence horizontal window course",outside,(w,.09,.074),(x,y-1.023,z-.33),stone)
            for column in (-1,0,1):
                wx=x+column*w*.28
                box("Deep campus window",outside,(.59,.055,.80),(wx,y-1.065,z),campus_shadow)
                if rng.random()<.63:
                    box("Occupied campus window",outside,(.46,.031,.64),(wx,y-1.103,z),pane)
        box("Campus sidewalk apron",outside,(4.26,3.9,.11),(x,y-2.3,-.09),stone,bevel=0)
    for x in (-6.74,-3.32,.64):
        cyl("Quad lamp post",outside,.035,3.1,(x,8.3,1.49),slate)
        box("Quad lamp glass",outside,(.25,.25,.30),(x,8.3,3.13),neon,bevel=.033)
        box("Quad lamp cap",outside,(.33,.33,.075),(x,8.3,3.31),slate)
    city = color("Campus city skyline silhouettes","161D3A")
    for i in range(13):
        x = -24+i*2.65
        h = 4.0+rng.random()*6.3
        box("Distant Oakridge city apartment block",outside,(1.94,2.5,h),(x,23.0,h/2-1),city,bevel=0)

    woods = (honey,brass,navy)
    main = sofa(furniture,"Teal common-room sectional",(-.10,1.81),5.17,4,0,
                (fabric("Petrol linen sofa",srgb("264957"),"knit"),fabric("Petrol seat weave",srgb("386478"),"knit"),brass),honey)
    side = sofa(furniture,"Left section loveseat",(-3.57,1.81),1.48,1,25,
                (fabric("Warm terracotta chair",srgb("743E4D"),"knit"),fabric("Red velvet seat",srgb("965368"),"knit"),ivory),honey)
    chair = sofa(furniture,"Wayne's student lounge recliner",(3.15,-.37),1.55,1,-34,
                 (fabric("Copper recliner fabric",srgb("775242"),"knit"),fabric("Warm brick cushion",srgb("9D694E"),"knit"),ivory),honey)
    pillow = box("Foremost gold couch cushion",furniture,(.45,.26,.333),(-.64,2.01,.775),
                 fabric("Square SGA accent cushion",srgb("D4A46A"),"canvas"),bevel=.074,rot=(.17,.09,-.09))
    spare_pillow = box("Geometric extra cushion",furniture,(.45,.25,.34),(1.59,2.02,.788),
                       fabric("Lavender accent cushion",srgb("765598"),"knit"),bevel=.073,rot=(.17,.22,.08))
    table = empty("Walnut coffee and snack table",furniture,(TABLE[0],TABLE[1],GROUND))
    solid("Snack table top",furniture,(2.21,1.03,.088),(0,0,.532),honey,table,bevel=.055)
    for x in (-.90,.90):
        for y in (-.382,.382):
            box("Snack table steel legs",furniture,(.080,.080,.50),(x,y,.270),slate,table,bevel=.018)
    box("Snack table lower rack",furniture,(1.90,.83,.061),(0,0,.117),navy,table,bevel=.018)
    for x in (2.69,3.27):
        box("Charging station leg",setcol,(.076,.58,.78),(x,CHARGE[1],.39),slate)
    solid("Narrow charging table",setcol,(.62,.61,.065),(CHARGE[0],CHARGE[1],.791),honey)
    box("USB power block",setcol,(.22,.12,.05),(3.16,2.060,.849),dark,bevel=.015)
    label(setcol,"Charge station label","USB",(3.16,2.061,.878),.055,ivory)

    box("Walnut media console",setcol,(3.74,.62,.60),(.12,-3.60,.322),honey,bevel=.049)
    for x in (-1.04,.12,1.28):
        box("Media cabinet doors",setcol,(.98,.049,.46),(x,-3.263,.322),navy,bevel=.023)
        box("Media cabinet handle",setcol,(.31,.039,.041),(x,-3.229,.43),brass,bevel=.010)
    for x in (-1.11,1.37):
        box("TV standing feet",setcol,(.32,.37,.15),(x,-3.49,.698),dark,bevel=.030)
    box("Wide television back and bezel",setcol,(3.30,.193,1.83),(.12,-3.25,1.49),dark,bevel=.041)
    box("Television standby indicator",setcol,(.07,.014,.019),(1.55,-3.154,.61),neon,bevel=.005)
    for x,z in ((-3.04,2.01),(2.82,2.01)):
        box("Wall mount cone shade",setcol,(.39,.27,.21),(x,-3.97,z),neon,bevel=.047)
        box("Wall mount bronze base",setcol,(.21,.093,.31),(x,-4.08,z-.05),brass,bevel=.022)
    for x in (-2.84,1.74):
        box("Warm rectangular ceiling lamp",setcol,(1.78,.59,.045),(x,.02,3.755),neon,bevel=.028)
    mainlight = light(lights,"Honey game night key",(-.67,-1.35,3.61),(.3,.90,1.19),418,4.30,(1.,.83,.66),True)
    bounce = light(lights,"Soft warm corner fill",(-3.91,2.21,2.97),(-1.,1.0,1.1),128,2.13,(1.,.85,.75))
    light(lights,"TV blue bounce",(.12,-2.64,1.62),(.12,1.38,1.21),106,2.30,(.43,.70,1.0))
    light(lights,"Hallway practical",(3.76,5.75,3.25),(3.81,3.31,1.),179,2.21,(1.,.78,.62))
    light(lights,"Cool residence window wash",(-3.40,3.71,2.74),(-1.28,.25,.97),145,3.22,(.35,.54,1.))
    return dict(door=door, sectional=main, loveseat=side, recliner=chair, table=table,
                cushion=pillow, spare=spare_pillow, warm_lights=(mainlight,bounce))
