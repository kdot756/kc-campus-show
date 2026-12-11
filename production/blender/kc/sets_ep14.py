
"""Miller Hall's lounge and Oakridge State's after-hours campus kitchen."""

import math
import random

from . import props, sets
from .rig import srgb
from .sets_ep04 import color, light, solid
from .sets_ep06 import label
from .util import box, coll, cyl, emit_mat, empty

LOUNGE_NAME = "01 Miller Hall lounge and connecting hall"
KITCHEN_NAME = "01 Oakridge dining hall and service corridor"
LOUNGE_X = 24.0
LOUNGE_DOOR = 3.20
KITCHEN_DOOR = 3.80
LOUNGE_OPENING = (.71, 4.39)
KITCHEN_OPENING = (1.52, 4.22)
KEYS = (LOUNGE_X + 1.29, -.070, 1.206)
WRAPPER = (LOUNGE_X + 1.67, -.310, .923)
IRON = (-2.49, 1.04, .979)
PLUG_REST = (-3.488, .782, 1.005)
OUTLET = (-3.318, 1.42, 1.28)
COOKER = (-1.31, 1.16, .979)
PITCHER = (-2.02, .885, .979)
CINNAMON = (-.57, .965, 1.313)
PLATE = (-.31, 1.64, .979)
MENU = (.56, 3.612, 2.00)
CHEF = (.12, 2.30)
LIVING_LEVEL = .010
FRONT = (math.pi/2, 0., 0.)


def board(col, name, heading, detail, loc, width, paint, ink):
    x, y, z = loc
    box(name, col, (width, .045, .36), loc, paint, bevel=.025)
    label(col, name+" heading", heading, (x,y-.027,z+.056), .101, ink, rotation=FRONT)
    label(col, name+" detail", detail, (x,y-.028,z-.069), .049, ink, rotation=FRONT)


def back_wall(col, origin, y, limits, opening, paint, base, trim, door_color, steel):
    left, right = opening
    for low, high in ((limits[0],left),(right,limits[1])):
        center = origin+(low+high)/2
        solid("Wall at service entrance", col, (high-low,.19,3.46), (center,y,1.73), paint)
        box("Door wall wainscot", col, (high-low,.036,1.18), (center,y-.109,.59),base,bevel=.004)
        box("Wall cap rail", col, (high-low,.07,.048), (center,y-.118,1.20),trim,bevel=.006)
    width = right-left
    center = origin+(left+right)/2
    solid("Door lintel", col, (width,.19,1.05),(center,y,2.952),paint,bevel=.014)
    for side in (left,right):
        box("Rounded metal door jamb",col,(.092,.235,2.45),(origin+side,y,1.225),steel,bevel=.014)
    box("Metal header",col,(width+.10,.238,.10),(center,y,2.44),steel,bevel=.014)
    hinges = []
    for side,sign in ((left,1),(right,-1)):
        hinge = empty("Swing-door hinge",col,(origin+side+.048*sign,y,.018))
        width_panel = width/2-.062
        door = solid("Balanced commercial door leaf",col,(width_panel,.088,2.36),
                     (sign*width_panel/2,0.,1.18),door_color,hinge,bevel=.022)
        door["ep14_door"] = True
        for face in (-1,1):
            box("Door kick plate",col,(width_panel-.11,.013,.253),
                (sign*width_panel/2,face*.050,.235),steel,hinge,bevel=.009)
            box("Door push rail",col,(width_panel-.23,.054,.060),
                (sign*width_panel/2,face*.091,1.03),steel,hinge,bevel=.017)
            box("Small safety glass inset",col,(.225,.026,.395),
                (sign*(width_panel*.72),face*.048,1.767),trim,hinge,bevel=.034)
        hinges.append(hinge)
    return tuple(hinges)


def floor(col, name, bounds, depth, top, shades):
    x0,x1,y0,y1 = bounds
    box(name,col,(x1-x0,y1-y0,depth),((x0+x1)/2,(y0+y1)/2,top-depth/2),shades,bevel=0)
    

def lounge():
    col = coll(LOUNGE_NAME)
    origin = LOUNGE_X
    wall = color("Lounge • warm cream plaster","D1B99E",rough=.76)
    navy = color("Lounge • midnight blue wall paint","2D4563",rough=.69)
    oak = props.wood("Lounge • honeyed walnut",srgb("906849"),scale=3.0)
    metal = color("Lounge • muted dark bronze", "4F4F55", metal=.25)
    cream = color("Lounge • linen signs","F2E6D1")
    rug = color("Lounge • rust herringbone rug","8E5247",rough=.88)
    rug_trim = color("Lounge • rug stripes","B77664",rough=.92)
    couch = color("Lounge • petrol upholstery","496C72",rough=.88)
    pillow = color("Lounge • gold knit pillows","D69B5A",rough=.85)
    ceramic = color("Lounge • midnight porcelain","1E3449",rough=.42)
    paper = color("Lounge • bulletin cards","CEB991",rough=.74)
    cool = emit_mat("Lounge • moonlit glass",srgb("40699E"),.93)
    amber = emit_mat("Lounge • amber vending interior",srgb("FFBA61"),1.5)
    hall = sets.floor_mat("Miller lounge vinyl",srgb("72665D"),srgb("998476"),kind="planks")
    floor(col,"Lounge continuous floor", (origin-4.75,origin+4.75,-4.05,6.85),.18,0.,hall)
    solid("Lounge curtain-side wall",col,(.18,7.30,3.45),(origin-4.69,-.48,1.725),wall)
    solid("Lounge right wall",col,(.17,9.83,3.45),(origin+4.67,1.40,1.725),navy)
    solid("Lounge hall back wall",col,(9.46,.18,3.45),(origin,6.76,1.725),wall)
    box("Lounge overhead drywall",col,(9.46,7.28,.11),(origin,-.45,3.48),navy,bevel=.004)
    doors = back_wall(col,origin,LOUNGE_DOOR,(-4.68,4.67),LOUNGE_OPENING,wall,navy,cream,oak,metal)

    x = origin-1.46
    box("Tall dorm window frame",col,(2.71,.105,1.88),(x,3.061,2.019),oak,bevel=.027)
    box("Blue night view through dorm window",col,(2.54,.024,1.69),(x,2.995,2.013),cool,bevel=.008)
    for i, h in enumerate((.31,.62,.87,.47,1.04,.86,.41)):
        p = (x-1.08+i*.36,2.975,1.16+h/2)
        box("Oakridge city silhouettes at two fifty",col,(.28,.008,h),p,navy,bevel=.003)
        for j in range(1,int(h/.135)+1):
            for ox in (-.068,.065):
                if (j+i+int(ox>0))%3:
                    box("Lit apartment beyond the blinds",col,(.039,.006,.030),
                        (p[0]+ox,2.968,1.17+j*.126),amber,bevel=0)
    for i in range(9):
        box("Angled slat catches moonlight",col,(2.57,.11,.049),(x,2.931,1.285+i*.178),
            cream,bevel=.006,rot=(-.14,0,0))
    box("Continuous oak window sill",col,(2.83,.25,.066),(x,2.9,1.085),oak,bevel=.013)

    floor(col,"Bound lounge rug", (origin-4.25,origin-1.16,-2.80,-.58),.019,.012,rug)
    for y in (-2.71,-2.59,-.78,-.66):
        box("Woven rug border",col,(2.995,.021,.004),(origin-2.705,y,.014),rug_trim,bevel=0)
    for loc, angle in (((origin-3.32,-1.12),.03),((origin-3.85,-2.24),math.pi/2)):
        seat=empty("Miller lounge sofa",col,(*loc,0))
        seat.rotation_euler.z=angle
        solid("Sofa upholstered base",col,(1.64,.72,.405),(0,0,.27),couch,seat,bevel=.065)
        solid("Sofa upholstered back",col,(1.65,.185,.67),(0,.318,.58),couch,seat,bevel=.080)
        for offset in (-.39,.39):
            box("Sofa seat cushion",col,(.746,.573,.148),(offset,-.035,.51),couch,seat,bevel=.063)
        for offset in (-.785,.785):
            box("Sofa rounded arm",col,(.177,.75,.305),(offset,0,.50),couch,seat,bevel=.045)
        box("Sofa contrasting pillow",col,(.435,.20,.345),(.48,.2,.70),pillow,seat,bevel=.047,rot=(.16,-.2,.08))
        for offset in (-.64,.64):
            for y in (-.24,.24):
                box("Sofa tapered walnut leg",col,(.097,.10,.13),(offset,y,.083),oak,seat,bevel=.011)

    solid("Snack counter top",col,(1.71,.58,.075),(origin+1.67,-.339,.879),oak,bevel=.027)
    solid("Snack counter planked cabinet",col,(1.60,.53,.792),(origin+1.67,-.339,.436),navy,bevel=.021)
    for i in range(21):
        box("Snack counter vertical oak fluting",col,(.039,.024,.60),(origin+.92+i*.075,-.618,.45),oak,bevel=.004)
    cyl("Brass stand for the hall keys",col,.016,.275,(origin+1.30,-.087,1.051),metal,verts=12)
    box("Small horizontal key rack lip",col,(.159,.114,.023),(origin+1.305,-.080,1.192),metal,bevel=.007)
    board(col,"Resident life placard","MILLER HALL","RESIDENCE LIFE  /  QUIET HOURS",
          (origin+.45,3.077,2.190),1.74,navy,cream)
    board(col,"Lounge exit placard","EXIT","OAKRIDGE STATE", (origin+2.77,3.051,2.696),1.235,navy,cream)
    board(col,"Lounge clock panel","2:50 AM","", (origin+.48,3.075,1.76),.59,metal,cream)

    cabinet = empty("Campus late-night snack machine",col,(origin-3.94,2.49,0.))
    solid("Vending machine enamel housing",col,(.90,.708,1.935),(0,0,1.02),navy,cabinet,bevel=.069)
    box("Vending warm display glass",col,(.648,.039,1.122),(-.073,-.365,1.186),amber,cabinet,bevel=.025)
    box("Vending cap",col,(.775,.045,.250),(0,-.362,1.803),metal,cabinet,bevel=.019)
    label(col,"Vending sign","LATE BITES",(0.,-.392,1.808),.102,cream,cabinet,rotation=FRONT)
    rng = random.Random(140)
    packs = [color("Vending package "+shade,shade,rough=.5) for shade in ("A45443","E9C16C","62A287","786694","D78257")]
    for row in range(4):
        z=.744+row*.236
        box("Vending display ledge",col,(.631,.10,.030),(-.077,-.395,z-.075),metal,cabinet,bevel=.004)
        for i in range(4):
            box("Dorm snack packet",col,(.116,.035,.132),(-.308+i*.151,-.419,z),packs[rng.randrange(5)],
                cabinet,bevel=.017,rot=(0,.071*(i-1),.05))
    box("Vending dispenser slot",col,(.57,.05,.2),(0,-.366,.375),metal,cabinet,bevel=.030)
    box("Vending tap-to-pay panel",col,(.12,.028,.34),(.33,-.379,1.15),cream,cabinet,bevel=.012)
    for index, z in enumerate((.98,1.035,1.09,1.147)):
        box("Vending selection button",col,(.062,.018,.029),(.332,-.398,z),ceramic,cabinet,bevel=.006)
    for i in range(3):
        box("Lounge notice paper",col,(.21,.010,.25),(origin+.04+i*.24,3.053,1.22+(i%2)*.09),paper,bevel=.006,rot=(0,0,.06))
    box("Hall wayfinding strip",col,(2.6,.045,.33),(origin+2.88,6.642,2.03),navy,bevel=.015)
    label(col,"Dorm hallway direction","DINING HALL  →",(origin+2.88,6.612,2.03),.128,cream,rotation=FRONT)
    lamp = emit_mat("Lounge neutral pendants",srgb("FCE0B8"),2.1)
    for x,y in ((origin-1.7,-1.15),(origin+1.9,.82),(origin+2.77,5.31)):
        cyl("Walnut pendant stem",col,.024,.32,(x,y,3.29),metal,verts=12)
        cyl("Pendant flared housing",col,.25,.12,(x,y,3.085),metal,r2=.11,verts=26)
        cyl("Pendant luminous diffuser",col,.242,.020,(x,y,3.016),lamp,verts=26)
    light(col,"Lounge blue window bounce",(origin-1.75,2.76,2.71),(origin+.03,.62,1.20),
          218,3.1,(.58,.76,1.))
    light(col,"Lounge soft moonlit frontal key",(origin+.59,-2.28,3.06),(origin+.53,.82,1.06),
          418,4.5,(1.,.90,.78),True)
    light(col,"Lounge vending amber bounce",(origin-3.8,2.05,1.54),(origin-.53,.42,1.12),
          81,1.81,(1.,.59,.25))
    light(col,"Hallway practical spill",(origin+2.8,5.46,2.84),(origin+2.6,3.66,.65),
          165,2.4,(.74,.84,1.))
    return doors


def kitchen():
    col = coll(KITCHEN_NAME)
    wall = color("Kitchen • seafoam glazed ceramic","A8BABC",rough=.40)
    blue = color("Kitchen • deep petrol enamel","284D58",rough=.54)
    cream = color("Kitchen • ivory chalk lettering","F9E8C9",rough=.53)
    steel = color("Kitchen • brushed stainless sheet","B7C4C7",rough=.30,metal=.42)
    trim = color("Kitchen • dark utility steel","526471",rough=.36,metal=.40)
    black = color("Kitchen • heatproof graphite","273337",rough=.51)
    copper = color("Kitchen • patinated brass","946D52",rough=.39,metal=.48)
    gold = color("Kitchen • muted amber accents","C39054",rough=.45)
    terracotta = color("Kitchen • smoked terracotta tiles","443D4A",rough=.72)
    green = emit_mat("Kitchen • green Lab 4 indicator",srgb("86FFBC"),2.30)
    glass = emit_mat("Kitchen • service door safety glass",srgb("294656"),.42)
    panel = emit_mat("Kitchen • warm diffuser tubes",srgb("F8E4B3"),2.25)
    red = emit_mat("Kitchen • low red EXIT light",srgb("FC8E7C"),1.19)
    kitchen_floor = sets.floor_mat("Oakridge commercial quarry tile",srgb("656671"),srgb("92868B"),kind="tiles")
    floor(col,"Kitchen and hall tile slab",(-4.90,4.93,-4.24,7.08),.19,0,kitchen_floor)
    solid("Kitchen west wall",col,(.19,8.03,3.70),(-4.83,-.28,1.85),wall)
    solid("Kitchen east wall",col,(.17,11.2,3.70),(4.83,1.48,1.85),blue)
    solid("Service corridor back wall",col,(9.72,.18,3.70),(0.,6.97,1.85),wall)
    box("Kitchen blue-green ceiling",col,(9.70,8.05,.15),(0,-.20,3.71),blue,bevel=0)
    doors = back_wall(col,0,KITCHEN_DOOR,(-4.82,4.82),KITCHEN_OPENING,wall,blue,trim,blue,steel)
    box("Kitchen safety sign housing",col,(1.21,.083,.275),(2.87,3.654,2.717),black,bevel=.028)
    label(col,"Dining hall EXIT","EXIT  /  SERVICE",(2.87,3.604,2.718),.120,red,rotation=FRONT)
    board(col,"Oakridge kitchen nameplate","OAKRIDGE STATE","DINING SERVICES  /  KITCHEN 02",
          (-1.25,3.629,2.73),3.1,blue,cream)
    board(col,"Vintage menu board","'74 MIDNIGHT SHIFT","CINNAMON SUGAR WAFFLE",MENU,1.30,black,cream)
    box("'74 menu gold heading divider",col,(1.11,.011,.012),(MENU[0],3.581,1.999),gold,bevel=.004)

    for i in range(12):
        for j in range(17):
            px=-4.49+j*.34+(i%2)*.17
            if px+.159 >= 1.42:
                continue
            box("Offset subway-tile backsplash",col,(.326,.023,.126),(px,3.690,.345+i*.143),
                wall if (i+j)%11 else glass,bevel=.006)
    for unit,x in enumerate((-3.92,-2.85,-1.78,-.705,.369)):
        solid("Backline stainless equipment",col,(1.04,.58,.87),(x,3.43,.489),trim,bevel=.031)
        box("Stainless worktop rear run",col,(1.058,.67,.074),(x,3.398,.958),steel,bevel=.015)
        box("Recessed stainless equipment door",col,(.865,.022,.628),(x,3.126,.531),steel,bevel=.018)
        box("Welded pull handle",col,(.39,.060,.070),(x,3.092,.73),black,bevel=.017)
    for px in (-3.98,-3.44,-2.88):
        box("Stainless rack cantilever",col,(.030,.45,.408),(px,3.474,1.66),trim,bevel=.013)
    for z in (1.61,2.075):
        box("Kitchen open stainless rack shelf",col,(1.72,.44,.065),(-3.56,3.421,z),steel,bevel=.013)
        for i in range(4):
            x=-4.19+i*.413
            cyl("Inverted prep bowl",col,.132,.119,(x,3.40,z+.101),trim,r2=.166,verts=18,bevel=.008)
            cyl("Prep bowl rolled rim",col,.174,.022,(x,3.40,z+.167),steel,verts=18,bevel=.006)
    for px in (-2.55,-2.30,-.47,-.24):
        box("Utensil rack stainless blade",col,(.075,.035,.19),(px,3.638,1.43),steel,bevel=.026)
        cyl("Utensil rack hanging black handle",col,.017,.239,(px,3.638,1.62),black,verts=10)
    for z in (1.82,1.92):
        box("Kitchen utensil bar",col,(2.57,.067,.036),(-1.48,3.655,z),trim,bevel=.011)

    solid("Central prep counter blade-safe slab",col,(4.12,1.07,.079),(-1.007,1.275,.936),steel,bevel=.039)
    solid("Continuous serving island base",col,(3.93,.87,.785),(-1.007,1.275,.496),trim,bevel=.031)
    for number,x in enumerate((-2.42,-1.48,-.54,.40)):
        box("Enamel prep-station cabinet panel",col,(.84,.033,.606),(x,.819,.523),blue,bevel=.022)
        box("Island recess pull",col,(.300,.045,.046),(x,.791,.762),steel,bevel=.013)
        label(col,"Island locker number",f"0{number+1}",(x,.797,.50),.13,cream,rotation=FRONT)
    box("Island dark kickplate",col,(3.85,.091,.121),(-1.006,.838,.105),black,bevel=.025)
    solid("Spice rack front shelf",col,(.32,.25,.051),(-.484,1.02,1.283),steel,bevel=.015)
    box("Spice rack upright",col,(.048,.05,.349),(-.353,1.12,1.14),trim,bevel=.010)

    old_equipment=set(col.objects)
    box("Small connector parking ledge",col,(.23,.18,.049),(-3.254,.804,.944),trim,bevel=.018)
    cyl("Parking ledge welded steel support",col,.022,.93,(-3.254,.844,.475),trim,verts=12)
    for side in (-1,1):
        x=-3.13+side*.098
        box("Legacy conduit bracket",col,(.049,.127,.108),(x,1.481,1.28),copper,bevel=.013)
    solid("Iron station service pedestal",col,(.274,.257,.737),(-3.105,1.56,1.338),trim,bevel=.032)
    box("Old breaker socket face",col,(.205,.061,.165),(-3.083,1.450,1.278),black,bevel=.017)
    box("Old breaker socket dark inset",col,(.140,.015,.099),(-3.078,1.414,1.280),blue,bevel=.016)
    cyl("Power post long conduit",col,.028,1.28,(-3.13,1.558,2.404),copper,verts=12)
    cyl("Power post outer sleeve",col,.045,.18,(-3.13,1.558,1.854),trim,verts=14,bevel=.005)
    cyl("Legacy conduit over work station",col,.029,2.30,(-2.00,1.558,3.05),copper,axis="X",verts=12)
    box("Lab Four legacy disconnect",col,(.53,.176,.43),(-3.131,1.545,1.94),blue,bevel=.027)
    box("Lab Four soft indicator insert",col,(.099,.018,.027),(-3.295,1.449,1.838),green,bevel=.005)
    label(col,"Lab Four legacy name","LAB 4",(-3.120,1.448,1.985),.121,cream,rotation=FRONT)
    label(col,"Lab Four vintage plate","AUX FEED / 1974",(-3.118,1.447,1.894),.049,cream,rotation=FRONT)

    for ob in set(col.objects)-old_equipment:
        ob.location.x-=.238

    for x in (-3.26,-.68,2.22):
        box("Kitchen hanging shop-light body",col,(2.08,.32,.064),(x,1.60,3.426),trim,bevel=.016)
        for dx in (-.71,.71):
            cyl("Fixture ceiling strut",col,.020,.194,(x+dx,1.598,3.55),black,verts=10)
        box("Kitchen two-tube diffuser",col,(1.945,.226,.019),(x,1.60,3.386),panel,bevel=.008)
    for y in (4.91,6.01):
        box("Service corridor fluorescent slot",col,(2.3,.35,.059),(2.62,y,3.42),panel,bevel=.015)
    board(col,"Service hall staff sign","RECEIVING","STAFF ACCESS   /   02",
          (2.73,6.854,2.133),1.683,blue,cream)
    light(col,"Kitchen key through overhead softbox",(.30,-1.91,3.26),(-.74,1.18,1.25),298,5.1,(.76,.88,1),True)
    light(col,"Kitchen soft tungsten fill",(-3.42,.06,2.96),(-1.19,1.06,1.2),164,3.2,(1.,.78,.56))
    light(col,"Kitchen rear practical",(1.56,2.83,3.16),(.02,1.19,1.53),120,3.4,(.54,.77,1.))
    light(col,"Corridor warm direction from service hall",(2.89,5.43,3.00),(3.01,3.84,1.22),
          267,3.3,(.99,.89,.70))
    return doors


def build():
    return {"lounge": lounge(), "kitchen": kitchen()}
