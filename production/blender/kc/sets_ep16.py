"""The Miller Hall double room and a continuous Oakridge State ballfield."""
import math

import bpy
from mathutils import Vector

from . import props, sets
from .rig import srgb
from .sets_ep04 import color, light, solid
from .sets_ep06 import label
from .sets_ep14 import board, floor
from .util import box, coll, cyl, emit_mat, empty, sphere

DORM_NAME = "01 Miller Hall double and corridor"
FIELD_NAME = "02 Oakridge State baseball diamond"
DORM_X=34.0
DOOR_Y=3.20
DOOR_EDGES=(2.35,4.32)
BENCH=(-7.38,4.36,.47)
DUGOUT_EDGE=-4.40
DESK=(DORM_X-.86,1.18,.83)
PLATE=(DORM_X-1.18,1.00,.854)
WORK=(DORM_X-.68,1.22,.90)
BATTER=(-.84,.08)
PITCHER=(-.42,6.70)
CATCHER=(.48,-1.39)
SCORE_Y=17.75
FRONT=(math.pi/2,0,0)


def dorm():
    col=coll(DORM_NAME)
    plaster=color("Double room ivory plaster","E4D4B7")
    trim=color("Miller Hall cool white trim","F8ECD4")
    navy=color("Dorm indigo painted wood","233A54")
    steel=color("Door satin bronze","8E7356",metal=.43)
    oak=props.wood("Miller Hall warm oak",srgb("A67948"))
    planks=sets.floor_mat("Miller Hall oak dorm floor",srgb("A07954"),srgb("CBAD87"),kind="planks")
    floor(col,"Room and corridor floor",(DORM_X-4.7,DORM_X+4.53,-3.7,6.45),.15,0,planks)
    floor(col,"Indigo woven rug",(DORM_X-2.8,DORM_X+1.96,-1.18,.71),.018,.015,
          color("Dorm textured indigo rug","40627E"))
    for x in (-4.63,4.45):
        solid("Room side wall",col,(.16,7.82,3.20),(DORM_X+x,1.16,1.60),plaster)
    for lo,hi in ((-4.62,DOOR_EDGES[0]),(DOOR_EDGES[1],4.45)):
        solid("Dressed wall along dorm opening",col,(hi-lo,.17,3.19),
              (DORM_X+(lo+hi)/2,DOOR_Y,1.59),plaster)
        box("Dorm painted base rail",col,(hi-lo,.025,.15),
            (DORM_X+(lo+hi)/2,DOOR_Y-.100,.086),navy,bevel=.004)
    box("Room dry plaster ceiling",col,(9.1,6.9,.08),(DORM_X,-.26,3.20),trim)
    solid("Last wall behind dorm exit",col,(9.0,.14,3.19),(DORM_X,6.15,1.59),plaster)
    left,right=DOOR_EDGES
    middle=(left+right)/2
    solid("Dorm exit lintel",col,(right-left,.18,.68),(DORM_X+middle,DOOR_Y,2.85),plaster)
    for x in (left,right):
        box("Scuffed bronze door trim",col,(.088,.23,2.49),(DORM_X+x,DOOR_Y,1.25),steel)
    hinge=empty("EP16 dorm exit hinge",col,(DORM_X+left+.05,DOOR_Y,.012))
    solid("Animated Miller Hall dorm door",col,(1.84,.081,2.43),(.92,.012,1.22),oak,hinge,bevel=.023)
    cyl("Dorm lever spindle",col,.04,.15,(1.57,-.06,1.03),steel,hinge,axis="Y",verts=12)
    box("Dorm lever handle",col,(.23,.068,.048),(1.47,-.125,1.03),steel,hinge,bevel=.018)
    board(col,"Back-to-the-hall marker","MILLER HALL","SECOND FLOOR",(DORM_X+middle,6.052,1.98),1.52,navy,trim)
    board(col,"Room number plate","214","KC & MIR",(DORM_X+middle,3.086,2.72),.95,navy,trim)

    for x,name,tone in ((-3.33,"KC loft","35557C"),(2.14,"Mir loft","CC8C44")):
        y=2.39
        loft=empty(name,col,(DORM_X+x,y,0))
        for px in (-.62,.62):
            for py in (-.69,.69):
                support_x=.36 if name=="Mir loft" and px>0 and py>0 else px
                solid("Lofted bed support",col,(.105,.105,2.52),(support_x,py,1.26),oak,loft)
        solid("Raised college bed frame",col,(1.37,1.51,.20),(0,0,2.17),oak,loft)
        solid("College mattress above desk",col,(1.21,1.42,.16),(0,-.03,2.34),trim,loft,bevel=.060)
        box("Top blanket",col,(1.21,1.08,.065),(0,-.21,2.445),color(name+" blanket",tone),loft,bevel=.024)
        box("Pillow on upper bunk",col,(.82,.38,.10),(0,.42,2.48),trim,loft,bevel=.047)
        for height in (.29,.60,.91,1.22,1.53,1.84,2.15):
            box("Loft ladder rung",col,(.37,.082,.063),(.40,-.73,height),oak,loft)
    desk_dark=color("Engineering desk legs","2D4658",metal=.16)
    for name,x,y,w in (("Mir's engineering desk",DESK[0],DESK[1],1.60),("KC's study desk",DORM_X-3.19,1.07,1.06)):
        solid(name+" top",col,(w,.68,.082),(x,y,DESK[2]-.041),oak,bevel=.018)
        for side in (-1,1):
            box(name+" leg",col,(.075,.52,.78),(x+side*(w/2-.072),y,.389),desk_dark,bevel=.013)
    box("KC desk closed maroon casebook",col,(.33,.26,.072),(DORM_X-3.30,1.07,.878),
        color("Business Law burgundy","743732"),bevel=.016,rot=(0,0,.16))
    box("Study chair in front of KC's desk",col,(.56,.56,.12),(DORM_X-2.79,-.12,.451),navy,bevel=.040)
    box("Chair fabric back",col,(.51,.10,.62),(DORM_X-2.79,-.39,.80),navy,bevel=.035)
    for x in (-.19,.19):
        for y in (-.19,.19):
            box("Chair square tube support",col,(.060,.060,.43),(DORM_X-2.79+x,-.12+y,.22),desk_dark,bevel=.008)
    for i,shade in enumerate(("DFA972","82AAAB","B8C4D5")):
        box("Notes from physics lab pinned to wall",col,(.24,.025,.30),(DORM_X-.58+.31*i,3.096,1.86),
            color("Engineering note "+shade,shade),bevel=.005,rot=(0,.1-.07*i,0))
    box("Practical ceiling panel",col,(1.75,.45,.055),(DORM_X,-.51,3.112),
        emit_mat("Frosted dorm ceiling diffuser",srgb("FFF4D2"),2.0))
    light(col,"Miller Hall bright front key",(DORM_X+.30,-3.20,2.85),(DORM_X-.64,1.42,1.14),
          395,4.30,(1.,.92,.80),True)
    light(col,"Dorm warm overhead bounce",(DORM_X-.86,2.42,2.95),(DORM_X-.86,.80,1.14),
          260,2.97,(1.,.90,.75))
    light(col,"Open dorm hall bounce",(DORM_X+3.30,4.93,2.75),(DORM_X+3.24,2.50,1.07),
          218,2.24,(.76,.89,1.))
    return hinge


def wire(col,name,paths,mat,radius):
    mesh=bpy.data.curves.new(name,"CURVE")
    mesh.dimensions="3D"
    mesh.resolution_u=1
    mesh.bevel_depth=radius
    mesh.bevel_resolution=1
    mesh.materials.append(mat)
    for route in paths:
        spline=mesh.splines.new("POLY")
        spline.points.add(len(route)-1)
        for point,xyz in zip(spline.points,route):
            point.co=(*xyz,1.)
    obj=bpy.data.objects.new(name,mesh)
    col.objects.link(obj)
    return obj


def chain_link(col,lo,hi,y,height,steel):
    lines=[]
    for sign in (1,-1):
        for i in range(math.ceil((hi-lo+height)/.164)):
            anchor=lo-height+i*.164 if sign==1 else lo+i*.164
            start=max(0.,(lo-anchor)*sign) if sign==1 else max(0.,anchor-hi)
            stop=min(height,hi-anchor if sign==1 else anchor-lo)
            if stop>start+.01:
                lines.append(((anchor+sign*start,y+(sign+1)*.004,start+.10),
                              (anchor+sign*stop,y+(sign+1)*.004,stop+.10)))
    wire(col,"Galvanized chain link weave",lines,steel,.0075)


def field():
    col=coll(FIELD_NAME)
    pale=color("Stadium concrete","CED1CD",rough=.85)
    navy=color("Diamond bleacher navy","233E60")
    ink=color("Chalk and scoreboard ivory","F2E8CC")
    orange=color("Oakridge baseball oxblood","AA541F")
    clay=color("Clay first-base paths","B2764C",rough=.91)
    metal=color("Diamond silver galvanized fence","74909C",metal=.42,rough=.39)
    dark=color("Oakridge lumber scoreboard","1B3443")

    for i in range(16):
        floor(col,"Alternating mown turf stripe",(-28.,28.,-8.+i*2.3,-8.+(i+1)*2.3),.12,-.026,
              color("Sports turf shade "+str(i%2),("669A54","588B48")[i%2],rough=.86))
    cyl("Cut clay circle around home plate",col,2.00,.037,(0,0,-.021),clay,verts=52,bevel=.002)
    cyl("Low clay pitcher's mound",col,1.16,.092,(*PITCHER,-.050),clay,verts=40,r2=1.07,bevel=.007)
    box("Pitcher rubber white stripe",col,(.45,.13,.035),(PITCHER[0],PITCHER[1]+.16,.017),ink,bevel=.004)
    box("White home plate",col,(.44,.40,.040),(0.,.026,.020),ink,bevel=.058,rot=(0,0,.78))
    paths=[]
    for x in (-.90,.90):
        paths.append(((x-.44,-.67,.004),(x+.44,-.67,.004),(x+.44,.79,.004),
                      (x-.44,.79,.004),(x-.44,-.67,.004)))
    for sign in (-1,1):
        paths.append(((0,0,.003),(sign*7.8,8.4,.003),(0,16.7,.003)))
        box("Stitched infield white base",col,(.40,.43,.10),(sign*7.8,8.4,.029),ink,bevel=.042,rot=(0,0,.79))
    wire(col,"Foul lines and batter's boxes",paths,ink,.026)

    floor(col,"Dugout concrete apron",(-10.16,-4.38,1.85,5.21),.105,.011,pale)
    solid("Blue dugout back wall",col,(5.75,.19,2.39),(-7.27,5.20,1.20),navy)
    box("Dugout roof fascia",col,(5.91,3.72,.21),(-7.28,3.53,2.52),dark,bevel=.025)
    box("Oakridge stripe on dugout roof",col,(5.86,.038,.090),(-7.28,1.654,2.514),orange)
    label(col,"Dugout front name","OAKRIDGE STATE",(-7.26,1.629,2.526),.139,ink,rotation=FRONT)
    solid("South aluminum bench top",col,(4.32,.49,.071),BENCH,metal,bevel=.023)
    for x in (-9.12,-5.64):
        box("Bolted dugout bench tube",col,(.13,.26,.44),(x,BENCH[1],.24),metal,bevel=.014)
    solid("Chain link rail between players and dugout",col,(5.53,.060,.070),(-7.34,1.91,1.16),metal,bevel=.022)
    for x in (-10.12,-8.68,-7.25,-5.82,-4.56):
        cyl("Dugout rail post",col,.051,1.19,(x,1.91,.599),metal,verts=12,bevel=.010)
    chain_link(col,-10.13,-4.55,1.91,1.04,metal)
    board(col,"Dugout internal placard","HOME DUGOUT","MILLER FIELD",(-7.20,5.085,1.93),1.75,dark,ink)
    for x,shade in ((-9.24,"E9CAB3"),(-9.62,"A7BCCC"),(-5.24,"CD8C65")):
        box("Field equipment duffel",col,(.52,.37,.27),(x,4.91,.169),color("Dugout bag "+shade,shade),bevel=.082)

    for x in (-17,-12,-7,-2,3,8,13,18):
        box("Outfield blue padded boundary",col,(4.91,.36,1.62),(x,16.72,.803),navy,bevel=.030)
        box("Outfield orange cap line",col,(4.96,.43,.088),(x,16.70,1.63),orange,bevel=.015)
    for x in (-2.27,2.27):
        box("Scoreboard structural leg",col,(.23,.24,2.73),(x,SCORE_Y,1.36),metal,bevel=.027)
    box("Scoreboard cabinet",col,(5.96,.34,2.18),(0,SCORE_Y,2.81),dark,bevel=.067)
    box("Scoreboard field border",col,(5.78,.04,.22),(0,SCORE_Y-.193,1.88),orange,bevel=.017)
    label(col,"Scoreboard team","OAKRIDGE STATE",(0,SCORE_Y-.189,3.48),.365,ink,rotation=FRONT)
    label(col,"Scoreboard field","MILLER FIELD",(0,SCORE_Y-.191,3.08),.18,ink,rotation=FRONT)
    label(col,"Scoreboard lanes","BALLS     STRIKES     OUTS",(0,SCORE_Y-.191,2.70),.157,ink,rotation=FRONT)
    amber=emit_mat("Amber stadium pixels",srgb("F9CA6F"),1.5)
    label(col,"Scoreboard count","0        0        0",(0,SCORE_Y-.191,2.32),.240,amber,rotation=FRONT)
    for x in (-17.2,-13.,10.4,15.6):
        for tier in range(4):
            box("Open empty grandstand seat deck",col,(3.42,.73,.15),(x,17.82+tier*.57,.31+tier*.32),navy,bevel=.033)
    for x,w,z in ((-19,4.03,4.2),(-11.6,3.2,4.7),(-7.8,3.85,3.8),(7.3,3.09,5.6),(12.0,3.69,4.8),(17.3,4.37,5.4)):
        box("Oakridge academic skyline block",col,(w,2.77,z),(x,25.1,z/2),
            color("Academic skyline limestone","A3B0A8"),bevel=.026)
        for j in range(3):
            box("Skyline banded blue windows",col,(w*.82,.036,.27),(x,23.70,1.41+j*.86),
                color("Skyline slate glass","76989F"),bevel=.013)
    for x in (-13.3,5.5,13.6):
        for y in (14.40,21.22):
            cyl("Outfield maple trunk",col,.124,1.89,(x,y,.90),color("Shade tree bark","654D3C"),verts=10)
            sphere("Faceted shade tree crown",col,1.,(x,y,1.88),color("Outfield maple leaves","52804F"),
                   scale=(1.13,.88,1.11),segs=9)
    light(col,"Afternoon at home plate",(2.3,-4.6,6.74),(-.45,2.5,.99),1360,7.60,(1.,.919,.78),True)
    light(col,"Open dugout soft bounce",(-7.25,-2.50,4.10),(-7.25,3.55,1.13),590,4.20,(.84,.92,1.))
    light(col,"Outfield warm light",(6.20,9.20,7.16),(0,16.,2.7),980,6.40,(1.,.90,.77))
