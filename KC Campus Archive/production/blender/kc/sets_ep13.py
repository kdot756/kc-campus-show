"""Miller Hall's connected basement laundry and residence corridor."""

import math

import bpy
from mathutils import Vector

from . import sets_ep09 as Q
from .props_ep09 import ribbon
from .rig import srgb, torus
from .sets import area, floor_mat, point
from .sets_ep04 import color, solid
from .sets_ep06 import label
from .util import box, coll, cyl, emit_mat, empty, mat

ROOM_NAME = "Collection_Laundry_Room"
HALL_NAME = "Collection_Basement_Corridor"
WASHER = (-1.02,5.65,.747)
RADIUS = .466
BUTTON = (-.665,5.605,1.288)
PIPE_JACK = (.225,6.286,1.338)
VALVE = (.259,6.529,1.953)
TABLE = (.58,3.55,.889)
TABLE_FRONT, TABLE_BACK = 3.150, 3.950
WRENCH_HOME = (5.267,4.388,1.521)
HALL_CLIP = (7.21,1.491,1.57)
EXIT_X = 5.49


def blockpaint(name, a,b,mortar,axis):
    pattern=Q.brick(name,a,b,mortar,axis)
    node=next(n for n in pattern.node_tree.nodes if n.type=="TEX_BRICK")
    node.inputs["Brick Width"].default_value=.63
    node.inputs["Row Height"].default_value=.255
    node.inputs["Mortar Size"].default_value=.009
    return pattern


def steel_ring(col,name,r,thickness,pos,material,parent=None):
    return torus(name,col,r,thickness,pos,material,parent,rot=(math.pi/2,0,0),seg=40,rseg=6)


def fascia(col,x,y,z,ring,material):
    vertex=[]; faces=[]; sides=48
    for i in range(sides):
        a=i*math.tau/sides+math.pi/4
        cx,cz=math.cos(a),math.sin(a)
        d=min(.551/max(.001,abs(cx)), .559/max(.001,abs(cz)))
        vertex.extend(((x+ring*cx,y,z+ring*cz),(x+d*cx,y,z+d*cz)))
    for i in range(sides):
        n=(i+1)%sides
        faces.append((2*i,2*i+1,2*n+1,2*n))
    mesh=bpy.data.meshes.new("Drum front with real access opening")
    mesh.from_pydata(vertex,[],faces)
    mesh.materials.append(material)
    panel=bpy.data.objects.new("Washer Four recessed front enamel",mesh)
    col.objects.link(panel)
    panel["solid"]=True
    return panel


def machine(col,x,index,dryer,finish,steel,dark,window,neon,label_white):
    y=6.208
    name=("Dryer" if dryer else "Washer")+f" {index:02d}"
    solid(name+" plinth",col,(1.132,1.087,.119),(x,y,.061),dark,bevel=.021)
    hero=index==4
    if hero:
        for side in (-1,1):
            solid(name+" side shell",col,(.104,1.077,1.294),(x+side*.506,y,.751),finish,bevel=.016)
        solid(name+" base shell",col,(1.096,1.075,.105),(x,y,.15),finish,bevel=.013)
        solid(name+" upper shell",col,(1.10,1.075,.258),(x,y,1.270),finish,bevel=.014)
        box(name+" cavity end",col,(1.091,.11,1.296),(x,y+.49,.748),dark,bevel=.026)
        fascia(col,x,WASHER[1]+.021,WASHER[2],.469,finish)
        steel_ring(col,"Fixed recessed steel throat",.461,.024,(x,5.667,.747),dark)
        steel_ring(col,"Washer Four drum rim",.418,.035,(x,5.717,.747),steel)
        drum=empty("Washer Four spinning drum",col,(x,6.181,.747))
        cyl("Perforated turbine drum backing",col,.419,.056,(0,.258,0),steel,drum,axis="Y",verts=44)
        cyl("Deep drum dark center",col,.337,.051,(0,.218,0),dark,drum,axis="Y",verts=36)
        for i in range(16):
            a=i*math.tau/16
            rib=box("Internal tumbler fin",col,(.089,.51,.032),
                    (.353*math.sin(a),-.045,.353*math.cos(a)),steel,drum,bevel=.011,rot=(0,a,0))
            rib["noclip"]=True
        hinge=empty("Washer Four door hinge",col,(x-.463,5.591,.747))
        center=(.463,0,0)
        steel_ring(col,"Washer Four raised swing-door ring",.445,.057,center,steel,hinge)
        steel_ring(col,"Rubber inner door gasket",.396,.028,(center[0],.024,0),dark,hinge)
        transparent=mat("Washer Four clear acrylic glass",srgb("89ADC1"),rough=.17,metal=.11,alpha=.38)
        glass=cyl("Washer Four breakaway glass",col,.388,.026,(center[0],-.023,0),transparent,hinge,axis="Y",verts=42,bevel=.008)
        box("Washer Four door latch",col,(.151,.102,.115),(.879,-.097,.020),dark,hinge,bevel=.018)
    else:
        solid(name+" entire case",col,(1.112,1.096,1.295),(x,y,.752),finish,bevel=.033)
        z=.746 if not dryer else .785
        steel_ring(col,name+" satin front ring",.426,.047,(x,5.63,z),steel)
        cyl(name+" sunken blue glass door",col,.387,.035,(x,5.603,z),window,axis="Y",verts=32,bevel=.012)
        box(name+" latch",col,(.112,.066,.11),(x+.414,5.557,z),dark,bevel=.019)
    box(name+" control deck",col,(1.001,.053,.164),(x,5.606,1.292),dark,bevel=.013)
    box(name+" digital timer",col,(.238,.016,.073),(x-.090,5.572,1.297),neon,bevel=.009)
    Q.text(col,name+" timer numerals","40:00" if hero else ("BUSY" if dryer else "READY"),
           (x-.090,5.558,1.300),.055,dark)
    button_y=5.508 if hero else 5.578
    cyl(name+" power control button",col,.056,.038,(x+.355,button_y,1.287),steel,axis="Y",verts=18,bevel=.008)
    cyl(name+" button lamp",col,.028,.012,(x+.355,button_y-.028,1.287),neon,axis="Y",verts=12)
    Q.text(col,name+" number",str(index),(x-.436,5.566,1.282),.104,label_white)
    for dz in (-.014,.044):
        box(name+" lower intake vent",col,(.32,.023,.021),(x-.270,5.647,.213+dz),dark,bevel=.004)
    return (hinge,glass,drum) if hero else None


def build():
    room,hall=coll(ROOM_NAME),coll(HALL_NAME)
    ws=color("Laundry wall bone paint","C9C5B7",rough=.62)
    block=blockpaint("Painted laundry cinderblocks","C0C7BF","D1D4CA","ABB1A7","XZ")
    hallblock=blockpaint("Basement painted concrete blockwork","B8BCB0","BCBFB3","969D94","XZ")
    sage=color("Basement teal enamel wainscot","557D80",rough=.55)
    trim=color("Laundry deep slate edging","384957",rough=.53)
    floor=floor_mat("Miller chip tiled floor",srgb("899694"),srgb("A9ABA0"),"tiles")
    steel=color("Satin appliance stainless steel","BFC8CB",rough=.31,metal=.47)
    dull=color("Industrial off-white dishwasher enamel","AEBFC4",rough=.40,metal=.16)
    dark=color("Equipment navy powder coat","344955",rough=.55)
    glass=color("Loaded machine tinted glass","698C9F",rough=.24,metal=.28)
    copper=color("1974 tarnished copper pipe","BE7444",rough=.37,metal=.63)
    bronze=color("Pipe collars worn bronze","9B6948",rough=.42,metal=.59)
    amber=color("Basement amber warning plate","CB9C4E",rough=.57)
    red=color("Laundry emergency red enamel","B84043",rough=.42)
    porcelain=color("Ivory small print","F2E8D4",rough=.52)
    cool=emit_mat("Frosted fluorescent fixture",srgb("F1FBFF"),1.70)
    timer=emit_mat("Green laundry timer screen",srgb("B4DDBE"),1.30)
    box("Laundry tiled slab",room,(11.02,7.51,.135),(0,3.49,-.068),floor,bevel=0)
    box("Service basement plaster soffit",room,(11.03,7.54,.16),(0,3.52,3.24),ws,bevel=0)
    for nm,y in (("Main rear block wall",7.193),("Laundry camera-side masonry",-.268)):
        solid(nm,room,(11.15,.217,3.18),(0,y,1.59),block,bevel=0)
        box(nm+" painted lower band",room,(11.14,.025,.87),(0,y+(.123 if y<1 else -.123),.443),sage,bevel=.006)
    west=solid("West laundry painted cinderblock",room,(.19,7.43,3.18),(-5.53,3.45,1.59),block,bevel=0)
    west.rotation_euler.z=0
    for low,high in ((-.29,1.98),(3.99,7.22)):
        solid("Laundry hallway wall return",room,(.203,high-low,3.19),(5.53,(low+high)/2,1.59),block,bevel=0)
        box("Side wall teal lower band",room,(.035,high-low,.891),(5.407,(low+high)/2,.45),sage,bevel=.007)
    solid("Laundry corridor head jamb",room,(.204,2.01,.81),(5.53,2.985,2.785),block,bevel=0)
    for y in (1.99,3.98):
        solid("Corridor portal frame vertical",room,(.255,.093,2.36),(5.54,y,1.184),trim,bevel=.015)
    solid("Corridor portal frame lintel",room,(.26,2.08,.107),(5.54,2.985,2.373),trim,bevel=.014)
    for x in (-5.38,5.36):
        for low,high in ((-.14,1.82),(4.10,6.94)):
            box("Laundry baseboard",room,(.052,high-low,.121),(x,(low+high)/2,.065),trim,bevel=.008)
    for i,x in enumerate((-4.66,-3.43,-2.21,-1.02,1.77,3.00,4.23),1):
        result=machine(room,x,i,i>4,dull,steel,dark,glass,timer,porcelain)
        if result:
            door,shatter,drum=result
    # Door and pipe share Miller Hall's 1974 utility wall.
    for dx in (-.577,.577):
        solid("Lab door iron jamb",room,(.106,.126,2.318),(.33+dx,7.035,1.159),trim,bevel=.011)
    solid("Lab 4 steel personnel door",room,(1.069,.109,2.222),(.33,7.011,1.120),steel,bevel=.032)
    box("Steel door welded kickplate",room,(1.037,.023,.315),(.33,6.943,.202),dark,bevel=.009)
    box("1974 authorization plaque",room,(1.070,.031,.492),(.33,6.937,2.231),amber,bevel=.023)
    Q.text(room,"Lab door stamped name","SUB-LEVEL LAB 4",(.33,6.912,2.339),.142,trim)
    Q.text(room,"Lab authorized personnel only","AUTHORIZED PERSONNEL ONLY",(.33,6.911,2.191),.064,trim)
    Q.text(room,"Lab commissioning year","(1974)",(.33,6.910,2.095),.080,trim)
    box("Steel lever handle",room,(.182,.087,.052),(.70,6.918,1.108),dark,bevel=.010)
    cyl("Long oxidized copper overhead feed",room,.064,4.20,(-1.17,6.832,2.634),copper,axis="X",verts=18,bevel=.006)
    for dx in (-2.65,-1.10,.54):
        cyl("Overhead copper junction union",room,.078,.132,(dx,6.830,2.636),bronze,axis="X",verts=14,bevel=.009)
    cyl("1974 copper pipe vertical drop",room,.069,1.464,(.260,6.771,1.902),copper,verts=20,bevel=.010)
    cyl("Copper pipe front offset branch",room,.053,.505,(.232,6.503,PIPE_JACK[2]),copper,axis="Y",verts=16)
    cyl("Original 1974 copper terminal",room,.083,.104,PIPE_JACK,bronze,axis="Y",verts=16,bevel=.008)
    cyl("Intake valve pressure housing",room,.135,.258,(VALVE[0],6.720,VALVE[2]),bronze,axis="Y",verts=18,bevel=.011)
    valve=empty("1974 intake valve wheel",room,VALVE)
    steel_ring(room,"Red cast-metal intake valve",.162,.024,(0,0,0),red,valve)
    cyl("Valve center spoke bolt",room,.042,.067,(0,.005,0),steel,valve,axis="Y",verts=12)
    for angle in (0,math.tau/3,2*math.tau/3):
        box("Valve three spokes",room,(.037,.032,.141),(.078*math.sin(angle),0,.078*math.cos(angle)),
            red,valve,bevel=.007,rot=(0,angle,0))
    x,y,z=TABLE
    surface=color("Laundry folding table gleaming laminate","DBCFC1",rough=.48)
    solid("Folding table laminate working top",room,(2.04,.80,.061),(x,y,z-.0305),surface,bevel=.022)
    solid("Folding table deep navy skirt",room,(1.99,.743,.061),(x,y,z-.088),dark,bevel=.018)
    for dx in (-.82,.82):
        for dy in (-.294,.294):
            cyl("Folding table steel tube legs",room,.039,.778,(x+dx,y+dy,.394),steel,verts=12)["solid"]=True
            cyl("Folding table black rubber foot",room,.051,.082,(x+dx,y+dy,.045),dark,verts=12)
        box("Folding table lower leg brace",room,(.048,.61,.045),(x+dx,y,.293),steel,bevel=.009)
    # Tool rack is mounted on the sidewall within reach of the throw mark.
    box("Maintenance rack backed coat board",room,(.075,.711,.809),(5.399,WRENCH_HOME[1],1.543),dark,bevel=.027)
    label(room,"Tool rack painted label","TOOLS",(5.352,WRENCH_HOME[1],1.868),.145,porcelain,
          rotation=(math.pi/2,0,-math.pi/2))
    for dy in (-.16,.16):
        box("Wrench rack mounting bracket",room,(.194,.062,.052),(5.328,WRENCH_HOME[1]+dy,1.689),steel,bevel=.009)
    for i,(x,z,text) in enumerate(((-3.96,2.14,"COLD WASH / LOW HEAT"),(2.57,2.11,"EMPTY THE LINT TRAP"),
                                  (4.25,2.32,"OAKRIDGE STATE / RESIDENCE LIFE"))):
        box("Laundry wall safety sign plate",room,(1.740,.038,.268),(x,7.053,z),trim,bevel=.018)
        Q.text(room,"Laundry painted wall rules",text,(x,7.031,z+.006),.094 if i<2 else .081,porcelain)
    for x in (-3.7,-.63,2.32,4.62):
        box("Flush fluorescent housing",room,(1.57,.303,.077),(x,3.60,3.13),dark,bevel=.018)
        box("Pale fluorescent diffuser",room,(1.446,.265,.027),(x,3.60,3.081),cool,bevel=.008)
        area(room,"Fluorescent bounce wash",(x,3.60,2.98),(0,0,0),97,1.45,(.87,.96,1),size_y=.34).data.use_shadow=False
    key=area(room,"Laundry soft character key",(1.27,.91,2.59),(0,0,0),217,4.4,(1,.94,.84))
    Q.aim(key,(-.52,4.63,1.05)); key.data.use_shadow=True
    fill=area(room,"Blue laundry faces fill",(-3.58,4.88,2.58),(0,0,0),112,2.9,(.63,.80,1))
    Q.aim(fill,(.55,3.60,1.35)); fill.data.use_shadow=False
    portal_fill=point(room,"Portal cyan wall bounce",(WASHER[0],WASHER[1]-.40,WASHER[2]+.05),0,(.12,.80,1),.50)
    portal_fill.data.use_shadow=False

    box("Basement corridor tile slab",hall,(9.40,3.25,.139),(10.16,2.988,-.068),floor,bevel=0)
    box("Corridor ceiling I beam",hall,(9.41,3.27,.160),(10.18,2.988,3.235),ws,bevel=0)
    for side,y in ((-1,1.362),(1,4.614)):
        solid("Basement corridor blockwork wall",hall,(9.43,.204,3.18),(10.19,y,1.581),hallblock,bevel=0)
        box("Corridor teal wainscot",hall,(9.41,.032,.906),(10.19,y-side*.121,.458),sage,bevel=.015)
        box("Corridor pushcart rub rail",hall,(9.40,.063,.099),(10.19,y-side*.144,1.010),trim,bevel=.009)
    solid("Far basement stair block return",hall,(.187,3.16,3.17),(14.79,2.986,1.59),hallblock,bevel=0)
    # The north-side stairwell goes out of sight behind the landing jamb.
    for i in range(5):
        box("Low stairwell flight riser",hall,(.36,1.28,.122*(i+1)),
            (12.82+.33*i,3.626,.061*(i+1)),steel,bevel=.012)
    for x in (12.64,14.55):
        box("Stairwell shadow surround",hall,(.118,.132,2.073),(x,4.317,1.363),trim,bevel=.014)
    box("Stairwell EXIT light housing",hall,(.760,.083,.253),(13.58,4.349,2.664),trim,bevel=.018)
    Q.text(hall,"Basement stairwell direction","STAIRWELL",(13.58,4.296,2.67),.105,porcelain)
    box("Basement fire alarm red station",hall,(.258,.147,.281),(8.43,1.549,1.70),red,bevel=.023)
    label(hall,"Fire alarm lettering","FIRE",(8.43,1.631,1.727),.084,porcelain,rotation=(math.pi/2,0,math.pi))
    box("Fire station downward pull",hall,(.15,.031,.058),(8.43,1.643,1.638),dark,bevel=.008)
    box("Laundry lint chute wall surround",hall,(.626,.109,.675),(7.25,4.446,1.174),dark,bevel=.032)
    box("Hinged brushed lint drop",hall,(.518,.075,.409),(7.25,4.367,1.092),steel,bevel=.023)
    Q.text(hall,"Lint chute stamped label","LINT CHUTE",(7.25,4.376,1.453),.098,porcelain)
    box("Clipboard wall mounted oak",hall,(.304,.050,.427),HALL_CLIP,bronze,bevel=.018)
    box("Clipboard dorm inspection sheet",hall,(.254,.009,.349),(HALL_CLIP[0],HALL_CLIP[1]+.030,HALL_CLIP[2]),porcelain,bevel=.006)
    label(hall,"Clipboard check sheet title","BASEMENT CHECK",(HALL_CLIP[0],HALL_CLIP[1]+.037,HALL_CLIP[2]+.119),
          .036,trim,rotation=(math.pi/2,0,math.pi))
    for j in range(6):
        box("Clipboard ruled check rows",hall,(.174,.004,.005),(HALL_CLIP[0],HALL_CLIP[1]+.039,HALL_CLIP[2]+.067-.039*j),dark,bevel=0)
    for x in (6.87,9.52,12.43):
        box("Corridor fluorescent ceiling box",hall,(1.14,.27,.049),(x,2.94,3.119),cool,bevel=.011)
        area(hall,"Corridor overhead fill",(x,2.94,3.02),(0,0,0),97,1.2,(1,.91,.76),size_y=.34).data.use_shadow=False
    night=area(hall,"Stairwell bounce",(8.96,2.42,2.46),(0,0,0),126,3.8,(.91,.93,1))
    Q.aim(night,(6.62,3.38,1.52)); night.data.use_shadow=False
    fog=point(hall,"Cyan laundry spill on the hall threshold",(5.68,3.05,1.19),0,(.12,.71,1),.40)
    fog.data.use_shadow=False
    return dict(room=room,hall=hall,door=door,glass=shatter,drum=drum,valve=valve,
                portal_fill=portal_fill,hall_fill=fog)
