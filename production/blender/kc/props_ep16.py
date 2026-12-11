"""One tracked bat, one tracked baseball, and the smaller episode practicals."""
import math

import bpy

from .props_ep09 import ribbon
from .props_ep12 import Carried
from .rig import srgb, torus
from .sets_ep04 import color
from .sets_ep06 import label
from .sets_ep16 import FRONT, PLATE, WORK, wire
from .util import box, cyl, emit_mat, empty, sphere

BAT_NAME = "Michael's aluminum bat"
BALL_NAME = "White stitched baseball"
SWEET_SPOT = (0.,0.,.825)
SPLIT = .525
TIP = 1.095


def bat(col):
    metal=color("Satin aluminum bat barrel","BFCFD0",metal=.68,rough=.27)
    grip=color("Knurled deep blue bat grip","253B4D",rough=.64)
    tape=color("Matte charcoal electronics tape","252E34",rough=.69)
    blue=emit_mat("The cartoon cyan pulse band",srgb("70F1FF"),3.1)
    ash=color("Dull electronics after break","376478",metal=.24,rough=.70)
    copper=color("Old copper illustration","A97044",metal=.37)

    def handle(root):
        cyl("Bat rubber grip and handle",col,.040,.355,(0,0,.039),grip,root,verts=14,bevel=.006)
        cyl("Bat knob",col,.066,.036,(0,0,-.153),metal,root,verts=16,bevel=.009)
        cyl("Bat taper to aluminum",col,.040,.302,(0,0,.373),metal,root,verts=18,r2=.066)
        for i in range(5):
            torus("Fine grooves in bat grip",col,.041,.003,(0,0,-.092+i*.061),tape,root,seg=12,rseg=4)

    def barrel(root,offset=0):
        cyl("Bat aluminum barrel",col,.066,TIP-SPLIT,(0,0,(TIP+SPLIT)/2-offset),metal,root,verts=20,bevel=.015)
        for z in (.64,.98):
            cyl("Machined blue accent near sweet spot",col,.067,.018,(0,0,z-offset),grip,root,verts=20)

    root=empty(BAT_NAME,col,size=.07)
    handle(root)
    barrel(root)
    cap=empty("Removable aluminum bat cap",col,(0,0,TIP),root,.045)
    cyl("Machined end cap",col,.066,.047,(0,0,.018),metal,cap,verts=18,bevel=.012)
    box("Black slot across cap",col,(.071,.015,.004),(0,0,.042),tape,cap,bevel=.002)
    rig=empty("Mir's taped pulse collar",col,(0,0,.81),root,.05)
    cyl("Electronics collar wrapped in tape",col,.079,.13,(0,0,0),tape,rig,verts=21,bevel=.011)
    for z in (-.053,.046):
        torus("Cyan ultrasonic collar trim",col,.080,.010,(0,0,z),blue,rig,seg=22,rseg=5)
    label(col,"Collar label","PULSE",(0,-.085,.001),.035,blue,rig,rotation=FRONT)
    lower=empty("Broken handle half",col,size=.06)
    upper=empty("Broken barrel half",col,size=.06)
    handle(lower)
    barrel(upper,SPLIT)
    cyl("Dented magnetron motif after the break",col,.072,.075,(0,0,.81-SPLIT),ash,upper,verts=14,bevel=.012)
    for i in range(3):
        box("Exposed fictional coil scrap",col,(.021,.033,.053),
            (.028*math.cos(i*2.1),.028*math.sin(i*2.1),-.019),copper,upper,bevel=.004)
    return Carried(root), cap, rig, lower, upper


def baseball(col):
    root=empty(BALL_NAME,col,size=.042)
    bone=color("Baseball stitched bone leather","FFF0D4",rough=.58)
    red=color("Baseball curved red stitching","9F3736",rough=.52)
    sphere("Baseball leather skin",col,.088,(0,0,0),bone,root,segs=24)
    for offset in (0,math.pi):
        points=[]
        for j in range(41):
            t=math.tau*j/40
            latitude=.71*math.sin(t+offset)
            points.append((.089*math.cos(t)*math.cos(latitude),.089*math.sin(t)*math.cos(latitude),
                           .089*math.sin(latitude)))
        ribbon(col,"Wound red baseball stitches",root,points,.0033,red)
    return Carried(root)


def triangle(col,name,shape,h,mat,root,offset=0):
    vertices=[(x,y,z+offset) for z in (0,h) for x,y in shape]
    me=bpy.data.meshes.new(name)
    me.from_pydata(vertices,[],((2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)))
    me.materials.append(mat)
    obj=bpy.data.objects.new(name,me)
    col.objects.link(obj)
    obj.parent=root
    return obj


def pizza(col):
    food=empty("Wayne's stolen pepperoni slice",col,size=.06)
    crust=color("Oven baked raised crust","B8753C")
    cheese=color("Pizza golden cheese","DFAD62",rough=.42)
    pepperoni=color("Toasted pepperoni","AA422D",rough=.39)
    shape=((-0.145,-.04),(.145,-.04),(0,.239))
    triangle(col,"Triangular dough",shape,.035,crust,food)
    triangle(col,"Top layer of melted cheese",shape,.012,cheese,food,.035)
    cyl("Raised crust ridge",col,.037,.296,(0,-.043,.038),crust,food,axis="X",verts=14,bevel=.013)
    for x,y,r in ((-.057,.031,.039),(.056,.040,.035),(0,.113,.029)):
        cyl("Pepperoni on stolen slice",col,r,.010,(x,y,.050),pepperoni,food,verts=14,bevel=.003)
    plate=cyl("Empty white paper plate",col,.169,.027,PLATE,
              color("Plate matte paper","F0E9D9"),verts=24,bevel=.008)
    torus("Paper plate embossed rim",col,.151,.009,(*PLATE[:2],PLATE[2]+.015),
          color("Plate rolled rim","E6DDC8"),None,seg=27,rseg=5)
    return Carried(food), plate


def football_helmet(col):
    root=empty("Terry's red football helmet",col,size=.06)
    red=color("Stadium red molded helmet","C94645",rough=.30)
    gray=color("Dark steel football cage","424F55",metal=.50)
    ivory=color("Helmet pinstripe white","F3E8D0")
    sphere("Red helmet exterior",col,.204,(0,.012,.075),red,root,scale=(.95,1.02,.96),segs=18)
    box("Padded black helmet opening",col,(.246,.115,.153),(0,-.156,.025),gray,root,bevel=.044)
    for z in (-.045,.035):
        ribbon(col,"Steel cage crossbars",root,[(-.139,-.123,z),(-.115,-.240,z),(.115,-.240,z),(.139,-.123,z)],.012,gray)
    for x in (-.115,.115):
        ribbon(col,"Football cage side post",root,[(x,-.24,-.051),(x,-.239,.047),(x,-.178,.079)],.012,gray)
    ribbon(col,"Single helmet center stripe",root,[(0,.012+.204*math.cos(t),.075+.199*math.sin(t))
           for t in [n*math.pi/30 for n in range(31)]],.015,ivory)
    return Carried(root)


def gear(col):
    wood=color("Coach's clipboard board","966D47")
    paper=color("Lineup sheet warm ivory","EEE7D2")
    slate=color("Blue roster ink","32485D")
    metal=color("Coach's bright whistle and clip","CEDBD8",metal=.63,rough=.29)
    clipboard=empty("Coach's Oakridge lineup clipboard",col,size=.05)
    box("Clipboard pressed hardboard",col,(.343,.035,.465),(0,0,.071),wood,clipboard,bevel=.022)
    box("Clipped lineup sheet",col,(.276,.009,.354),(0,-.026,.072),paper,clipboard,bevel=.007)
    box("Clipboard spring clip",col,(.103,.032,.049),(0,-.033,.251),metal,clipboard,bevel=.015)
    label(col,"Roster page title","LINEUP",(0,-.034,.201),.052,slate,clipboard,rotation=FRONT)
    for z in (.143,.094,.052,-.001,-.058):
        box("Printed lineup blank",col,(.168,.002,.005),(0,-.033,z),slate,clipboard,bevel=0)
    whistle=empty("Coach's silver whistle",col,size=.04)
    cyl("Small metal whistle barrel",col,.036,.072,(0,0,0),metal,whistle,axis="X",verts=14,bevel=.007)
    box("Whistle mouthpiece",col,(.048,.076,.025),(0,-.046,.009),metal,whistle,bevel=.007)
    box("Carved whistle mouth",col,(.031,.006,.008),(0,-.085,.010),slate,whistle,bevel=0)
    return Carried(clipboard),Carried(whistle)


def bench_tools(col):
    steel=color("Bench tools painted metal","9B9D9E",metal=.41)
    warm=color("Orange flathead handles","C16A38")
    rubber=color("Tool drawer graphite","344852")
    for x in (32.78,33.58):
        box("Padded bat cradle",col,(.125,.196,.098),(x,1.45,.880),rubber,bevel=.014)
    for index,x in enumerate((-.41,-.27,.40)):
        cyl("Ribbed dorm screwdriver",col,.028,.15,(WORK[0]+x,1.41,.874),warm,axis="X",
            verts=12,rot=(0,0,.30-index*.16))
        cyl("Loose steel tool bit",col,.009,.16,(WORK[0]+x+.067,1.43,.874),steel,axis="X",
            verts=9,rot=(0,0,.30-index*.16))
    for i,(dx,dy) in enumerate(((.29,.15),(.37,-.12),(-.18,.28))):
        box("Assorted worn household part",col,(.092,.077,.060),(WORK[0]+dx,WORK[1]+dy,.898),
            steel if i!=2 else rubber,bevel=.009)
    torus("Small ring of spare tape on the dorm desk",col,.083,.014,(WORK[0]+.57,WORK[1]+.1,.856),
          rubber,None,seg=20,rseg=5)


def build(col):
    hero,cap,collar,lower,upper=bat(col)
    food,plate=pizza(col)
    clipboard,whistle=gear(col)
    return dict(bat=hero,cap=cap,collar=collar,lower=lower,upper=upper,ball=baseball(col),
                food=food,plate=plate,helmet=football_helmet(col),clipboard=clipboard,whistle=whistle)
