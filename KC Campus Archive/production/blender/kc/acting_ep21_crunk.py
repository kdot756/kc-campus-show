"""Timing, expression and physical continuity for the Crunk Mir cut."""
import math

from mathutils import Euler, Matrix, Vector

from . import anim as A, walk_ep11
from .acting_ep12 import aim_hand, snap
from .acting_ep13 import mark
from .acting_ep19 import finalize_stable, sit
from .effects_ep12 import show
from .props_ep18 import keyed_transform, world
from .assets_ep21_crunk import BOTTLE_REST, CUP_REST, DOOR, FRIDGE, MILK_REST

KC=(-1.49,1.55)
MIR=(-.39,.57)
MICHAEL=(-2.40,.09)
WAYNE=(3.08,-.32)
ZOE=(3.60,2.48)
FLIRT=(3.48,1.56)
TABLE_FRONT=(1.51,.52)
SOFA_MIR=(-.30,1.51)
SOFA_KC=(-1.46,.86)
MILK_MARK=(.76,.61)
COLD={"Mir":(.69,-.14,.606,180), "KC":(-.59,1.03,.026,17), "Michael":(-1.96,-.35,.026,54),
      "Wayne":(2.58,-1.35,.026,-26), "Zoe":(2.99,1.45,.026,-30)}


def yaw(a,z):
    return A.face_toward(*a[:2],*z[:2])


def stand(a,f,xy,ang,**pose):
    mark(a,f,*xy,ang,z=.027,**pose)


def move(a,start,finish,route,target=None,carry=(),stride=.52):
    first_yaw=math.degrees(A.cur(a["Root"],"rotation_euler",start-1)[2])
    walk_ep11.animate(a,start,finish,route,stride=stride,swing=21,lift=.091,carry=carry,
                      first_yaw=first_yaw,end_yaw=None if target is None else yaw(route[-1],target),
                      ground=lambda x,y:.027)


def pose_pos(a,f0,f1,pos,ang):
    root=a["Root"]
    A.key(root,"location",f0,A.cur(root,"location",f0),"BEZIER")
    A.key(root,"rotation_euler",f0,A.cur(root,"rotation_euler",f0),"BEZIER")
    A.key(root,"location",f1,pos,"CONSTANT")
    A.key(root,"rotation_euler",f1,A.rad((0,0,ang)),"CONSTANT")


def dance(a,start,stop,phase,holding_cup=False):
    for i,f in enumerate(range(start+3,stop-3,12)):
        side=1 if (i+phase)%2 else -1
        snap(a,f,seconds=.17,Torso=(-4,side*7,side*6),Head=(-7+3*side,0,side*10),
             ArmR=(-90-side*25,43,0),ArmL=(-57,-19,1) if holding_cup else (-90+side*25,-42,0),LegR=(-8*side,0,0),LegL=(8*side,0,0))


def reach(scene,actor,frame,side,point,seconds=.32):
    arm=actor["Arm"+side]
    local=world(scene,arm.parent,frame).inverted()@Vector(point)-arm.location
    orient=actor.hand(side).location.rotation_difference(local).to_euler()
    snap(actor,frame,seconds=seconds,**{"Arm"+side:tuple(math.degrees(a) for a in orient)})


def soften_turns(actor,parts):
    # Keep equivalent Euler angles on the same revolution. Near a grip this prevents
    # a paw from taking the long way around between two legal poses.
    for part in parts:
        for curve in A.fcurves(actor[part]):
            if curve.data_path!="rotation_euler":
                continue
            previous=None
            for key in sorted(curve.keyframe_points,key=lambda k:k.co.x):
                if previous is not None:
                    unwrapped=previous+(key.co.y-previous+math.pi)%math.tau-math.pi
                    offset=unwrapped-key.co.y
                    key.co.y=unwrapped
                    key.handle_left.y+=offset
                    key.handle_right.y+=offset
                previous=key.co.y
            curve.update()


def at_head(scene,actor,f,offset):
    return world(scene,actor["Head"],f)@Vector(offset)


def turn_door(obj,windows):
    A.key(obj,"rotation_euler",1,(0,0,0),"CONSTANT")
    for opened,closing,angle in windows:
        A.door(obj,opened,closing,angle=angle,dur=12)


def block(scene,cast,room,p,plan):
    rows,b,end=(plan[k] for k in ("lines","beats","end"))
    first=lambda n:rows[n-1]["f0"]
    stop=lambda n:rows[n-1]["f1"]
    def at(n,u):
        return first(n)+round((stop(n)-first(n))*u)

    k,m,x,w,z=(cast[name] for name in ("KC","Mir","Michael","Wayne","Zoe"))
    for i,(name,(xx,yy,height,angle)) in enumerate(COLD.items()):
        mark(cast[name],1,xx,yy,angle,z=height,Torso=(2,0,9),ArmR=(-86,27,11),ArmL=(-65,-32,9))
        dance(cast[name],1,b["cold_freeze"],i)
    mark(m,1,.70,-.14,2,z=.603,ArmR=(-104,22,0),ArmL=(-107,-20,2),Torso=(11,-3,0))
    for f in range(12,b["cold_freeze"]-2,10):
        side=1 if f%20<10 else -1
        snap(m,f,ArmR=(-125+side*19,28,7),ArmL=(-121-side*19,-24,-8),Head=(-8,0,side*16))
    mark(z,b["zoe_entry"],DOOR[0],5.25,0,z=.027,ArmL=(-49,-12,1))
    sit(k,b["normal"],KC,0,z=-.021,ArmR=(-31,15,0),ArmL=(-34,-22,0),Head=(6,0,14))
    stand(m,b["normal"],MIR,10,Head=(7,0,11),ArmL=(-12,-14,0))
    stand(x,b["normal"],MICHAEL,34,Head=(-2,0,13),ArmR=(-37,22,0))
    sit(w,b["normal"],WAYNE,-32,z=-.021,ArmR=(-68,23,0),ArmL=(-35,-16,0),Head=(9,0,-11))
    snap(x,at(2,.25),ArmR=(-91,36,-16),Head=(0,0,35),Torso=(6,0,6))
    snap(x,at(2,.68),ArmR=(-76,39,4),ArmL=(-39,-34,2),Head=(8,0,26))
    snap(w,at(2,.48),Head=(16,0,-6),ArmR=(-91,21,5))
    snap(w,b["phone_up"],ArmL=(-107,-22,8),Head=(-6,0,4))
    snap(w,at(3,.83),ArmL=(-64,-14,0),Head=(4,0,-21))
    snap(m,b["sweat"],ArmR=(-110,16,7),Head=(10,0,-24),Torso=(-11,0,-7))
    snap(m,b["urkel"],Head=(7,0,-52),Torso=(7,0,-19))
    snap(x,b["urkel"]+4,Head=(9,0,30),ArmR=(-40,17,9))
    snap(m,b["cup_grab"]-10,Torso=(37,0,4),ArmL=(-47,-24,11),Head=(19,0,17))
    reach(scene,m,b["cup_grab"],"L",Vector(CUP_REST)+Vector((0,.01,.120)))
    snap(m,b["cup_grab"]+8,Torso=(7,0,2),ArmL=(-54,-21,8),Head=(4,0,5))
    reach(scene,m,b["gulp"],"L",at_head(scene,m,b["gulp"],(.015,-.238,.069)),seconds=.54)
    snap(m,b["gulp"]+3,Head=(-23,0,3),Torso=(-11,0,-4))
    snap(m,b["gulp"]+20,seconds=.48,ArmL=(-51,-15,0),Head=(0,0,2))
    snap(x,at(5,.34),ArmR=(-106,38,-7),Head=(4,0,23))
    snap(k,b["morph"]+4,Torso=(-12,0,-5),Head=(-14,0,38),ArmR=(-101,22,0))
    snap(m,b["morph"],Torso=(26,0,-7),Head=(20,0,-24),ArmR=(-44,39,-2))
    snap(m,b["crunk"],Torso=(-9,0,7),Head=(-11,0,3),ArmR=(-72,39,15))
    snap(w,b["crunk"]+4,Head=(-13,0,-32),ArmL=(-80,-20,-2))
    # The hinged leaf swings into the corridor and passage stays clear for both trips.
    turn_door(room["door"],((b["open_entry"],b["clear"]+2,-94),
                            (b["zoe_peek"]-1,stop(16)-1,-91)))
    move(z,b["zoe_entry"]+2,b["zoe_inside"],[(DOOR[0],5.25),(DOOR[0],3.70),ZOE],FLIRT,carry=("L",))
    walk_in=max(b["approach"],first(6)+24)
    move(m,walk_in,at(7,.31),[MIR,(1.61,.77),(3.23,.83),FLIRT],ZOE,carry=("L",),stride=.54)
    snap(m,b["smooth"],Head=(-9,0,-10),ArmR=(-64,40,-12),Torso=(-7,0,10))
    snap(z,at(7,.67),Head=(-8,0,19),Torso=(-4,0,-5))
    snap(z,b["zoe_laugh"],Head=(-17,0,4),ArmR=(-54,27,3),Torso=(-8,0,4))
    contact=Vector((3.75,2.00,1.13))
    mir_palm=contact+Vector((0,-.107,.042))
    zoe_palm=contact+Vector((.042,.108,0))
    snap(m,b["swap_phone"]-22,seconds=.24,ArmL=(-31,-22,0))
    snap(z,b["swap_phone"]-21,seconds=.24,ArmR=(-26,18,0))
    reach(scene,z,b["swap_phone"],"L",zoe_palm)
    reach(scene,m,b["swap_phone"],"R",mir_palm)
    snap(m,b["swap_phone"]+4,Head=(15,0,-6))
    snap(z,b["swap_phone"]+12,seconds=.31,ArmL=(-31,-16,0))
    reach(scene,m,b["swap_phone"]+14,"R",Vector((3.68,1.84,1.34)),seconds=.31)
    reach(scene,z,b["phone_back"],"L",zoe_palm)
    reach(scene,m,b["phone_back"],"R",mir_palm)

    snap(w,b["swap_phone"]+6,Head=(-15,0,38),Torso=(-11,0,11),ArmR=(-144,26,0))
    turning=b["phone_back"]+1
    exit_start=turning+17
    current=math.degrees(A.cur(z["Root"],"rotation_euler",turning)[2])
    target=yaw(ZOE,DOOR)
    target=current+(target-current+180)%360-180
    pose_pos(z,turning,exit_start-1,(*ZOE,.037),target)
    move(z,exit_start,b["clear"],[ZOE,(DOOR[0],3.57),(DOOR[0],4.42),(4.14,5.24)],
         carry=("L",),stride=.57)
    move(m,first(9)+2,at(9,.93),[FLIRT,(3.29,.83),(2.39,.72),TABLE_FRONT],BOTTLE_REST,
         carry=("L",),stride=.64)
    snap(w,at(9,.19),Head=(12,0,-18),ArmL=(-83,-43,-4),Torso=(11,0,0))
    snap(w,b["wing_drop"],seconds=.33,ArmR=(-35,18,7),Torso=(-8,0,12),Head=(8,0,-26))
    snap(m,b["bottle_grab"]-7,Torso=(21,0,-2),Head=(12,0,1))
    reach(scene,m,b["bottle_grab"],"R",Vector(BOTTLE_REST)+Vector((0,.025,.223)))
    reach(scene,m,b["bottle_chug"],"R",at_head(scene,m,b["bottle_chug"],(.07,-.24,.145)))
    snap(m,b["bottle_chug"]+3,Head=(-28,0,6),Torso=(-13,0,-6))
    snap(m,stop(10)-5,seconds=.40,ArmR=(-62,15,-4),Head=(-3,0,-9))
    # A quick DJ cut masks the stage reset onto the table, then back to an open aisle.
    mark(m,b["table_dj"],.71,-.14,6,z=.602,ArmR=(-105,26,1),ArmL=(-68,-30,4),Torso=(6,0,-7),Head=(-12,0,-18))
    dance(m,b["table_dj"],first(11),0)
    stand(m,first(11),MIR,9,ArmL=(-67,-14,0),ArmR=(-101,27,3),Head=(-9,0,-4))
    dance(m,first(11),first(12)+6,1,holding_cup=True)
    snap(w,b["lore"],ArmR=(-102,27,0),ArmL=(-56,-23,10),Torso=(8,0,8),Head=(-13,0,12))
    snap(k,first(12)+8,ArmR=(-107,28,0),Head=(-8,0,-9),Torso=(9,0,3))
    # Open the fridge before reaching inside, then bring the carton around the table.
    turn_door(room["fridge"],((b["fridge_open"],b["milk_pick"]+15,-97),))
    fridge_mark=(-3.77,-.96)
    move(x,first(12)+2,b["fridge_open"]+4,[MICHAEL,(-3.17,-.31),fridge_mark],MILK_REST,stride=.55)
    snap(x,b["milk_pick"]-4,Torso=(39,0,-6),Head=(16,0,3))
    reach(scene,x,b["milk_pick"],"R",Vector(MILK_REST)+Vector((.01,.012,.123)))

    move(x,b["milk_pick"]+6,b["pour"]-8,[fridge_mark,(-2.55,-1.35),(-.66,-1.58),(2.24,-1.43),(2.29,.62),MILK_MARK],
         SOFA_MIR,carry=("R",),stride=.65)
    # The intervention stays in the lounge comedy: a quick shove onto the cushion and two readable reactions.
    stand(k,b["tackle"]-16,(-1.75,.68),94,ArmR=(-40,18,0),ArmL=(-40,-19,0),Head=(5,0,-8))
    move(k,b["tackle"]-15,b["pin"]-2,[(-1.75,.68),(-1.53,.76),SOFA_KC],SOFA_MIR,
         stride=.44)
    snap(k,b["tackle"]-2,ArmR=(-110,28,0),Torso=(16,0,0),Head=(0,0,-8))
    pose_pos(m,b["tackle"]-3,b["pin"],(*SOFA_MIR,-.031),0)
    snap(m,b["tackle"]+5,seconds=.35,Torso=(-36,0,5),Head=(-14,0,16),ArmR=(-134,32,6),ArmL=(-69,-20,0))
    snap(m,b["pin"]-1,seconds=.31,Torso=(-12,0,0),Head=(-12,0,10),
         ArmR=(-48,17,-3),ArmL=(-69,-20,0))
    sit(m,b["pin"],SOFA_MIR,0,z=-.03,Torso=(-12,0,0),Head=(-12,0,10),
        ArmR=(-48,17,-3),ArmL=(-69,-20,0))
    snap(k,b["pin"]+4,ArmR=(-83,40,6),ArmL=(-27,-20,0),Torso=(16,0,13),Head=(8,0,11))
    cup_point=Vector((.12,1.02,1.02))
    reach(scene,m,b["pour"],"L",cup_point)
    reach(scene,x,b["pour"],"R",cup_point+Vector((.15,-.10,.35)))
    snap(x,b["pour"]+23,seconds=.42,ArmR=(-68,18,7),Head=(9,0,10))
    reach(scene,m,b["milk_drink"],"L",at_head(scene,m,b["milk_drink"],(.04,-.228,.083)))
    snap(m,b["milk_drink"]+3,Head=(-22,0,3),Torso=(-13,0,8))
    snap(m,b["reset"],seconds=.42,Torso=(9,0,0),Head=(17,0,9),ArmR=(-14,10,0),ArmL=(-40,-15,0))
    snap(k,b["reset"],Torso=(1,0,4),Head=(14,0,17),ArmR=(-36,22,0))
    snap(m,at(14,.79),Head=(7,0,44),Torso=(7,0,-8))
    stand(z,b["zoe_peek"],(3.58,4.36),3,ArmR=(-21,16,2),Head=(12,0,-16))
    move(z,b["zoe_peek"]+2,at(15,.54),[(3.58,4.36),(DOOR[0],3.73),(3.67,2.91)],
         SOFA_MIR,carry=("L",),stride=.49)
    snap(z,at(15,.65),ArmR=(-127,34,-8),Head=(-8,0,13))
    snap(m,b["panic"],Torso=(-12,0,-3),Head=(4,0,34),ArmR=(-34,15,0),ArmL=(-40,-22,0))
    snap(m,b["robot"],Head=(5,0,26),ArmR=(-81,11,2),Torso=(-13,0,0))
    snap(m,at(16,.62),Head=(-9,0,23),ArmR=(-121,16,5))
    for j,a in enumerate((k,x,w)):
        for i,f in enumerate(range(b["laughs"]+j*2,b["black"]-3,7)):
            snap(a,f,seconds=.13,Torso=(-10 if i%2 else 15,0,4),Head=(-19 if i%2 else 14,0,3))
    for a in (m,w,x,z):
        soften_turns(a,("ArmL","ArmR","Torso","Head"))
    windows={name:((1,b["black"]),) for name in ("KC","Mir","Michael","Wayne")}
    windows["Zoe"]=((1,b["rewind"]),(b["zoe_entry"],b["clear"]+1),(b["zoe_peek"],b["black"]))
    for who,ranges in windows.items():
        show(cast[who]["Root"],*ranges)
    return windows


def align_grip(scene,prop,link,frame,position,angles,ease=9,hold=0):
    # The timed Child Of still drives the hero prop. Map desired world pose to
    # its animation basis so the prop never leaves its hand during a pour.
    before=frame-ease
    scene.frame_set(before)
    keyed_transform(prop.root,before,prop.root.matrix_basis.copy(),"BEZIER")
    desired=Matrix.Translation(Vector(position))@Euler(angles).to_matrix().to_4x4()
    pose=world(scene,link.target,frame)@link.inverse_matrix
    keyed_transform(prop.root,frame,pose.inverted()@desired,"CONSTANT")
    if hold:
        scene.frame_set(frame)
        keyed_transform(prop.root,frame+hold,prop.root.matrix_basis.copy(),"CONSTANT")


def props(scene,cast,p,plan):
    rows,b,end=(plan[k] for k in ("lines","beats","end"))
    k,m,x,w,z=(cast[name] for name in ("KC","Mir","Michael","Wayne","Zoe"))
    normal=b["normal"]
    cup=p["cup"]
    cup.rest(normal,CUP_REST)
    cup_link=cup.attach(scene,m.hand("L"),b["cup_grab"],notes="Mir takes the red cup from the snack table")
    pframe=b["pour"]
    mh=world(scene,m.hand("L"),pframe).translation
    align_grip(scene,cup,cup_link,pframe,mh+Vector((.088,-.050,-.079)),(0,0,.16),ease=14,hold=12)
    for drink in (b["gulp"],b["milk_drink"]):
        mouth=at_head(scene,m,drink,(.008,-.213,.047))
        tilt=Euler((-1.05,0,.08))
        pos=mouth-tilt.to_matrix()@Vector((0,0,.182))+Vector((0,-.032,0))
        align_grip(scene,cup,cup_link,drink,pos,tuple(tilt),ease=10,hold=3)
        recover=drink+15
        grip=world(scene,m.hand("L"),recover).translation
        align_grip(scene,cup,cup_link,recover,grip+Vector((.061,-.049,-.079)),(0,0,.16),ease=8)
    show(cup.root,(normal,b["table_dj"]),(rows[10]["f0"],b["black"]))
    bottle=p["bottle"]
    bottle.rest(normal,BOTTLE_REST)
    b_link=bottle.attach(scene,m.hand("R"),b["bottle_grab"],notes="Mir takes the grape bottle")
    drink=b["bottle_chug"]
    mouth=at_head(scene,m,drink,(.005,-.214,.061))
    tilt=Euler((-1.22,.09,.14))
    pos=mouth-tilt.to_matrix()@Vector((0,0,.456))+Vector((0,-.024,0))
    align_grip(scene,bottle,b_link,drink,pos,tuple(tilt),ease=10,hold=4)
    reset=drink+24
    grip=world(scene,m.hand("R"),reset).translation
    align_grip(scene,bottle,b_link,reset,grip+Vector((.04,-.052,-.168)),(0,0,.02),ease=13)
    hold=bottle.release(scene,b_link,rows[9]["f1"]-3)
    bottle.rest(b["party"]+16,(1.53,-.80,.606),(0,0,.21))
    show(bottle.root,(normal,b["black"]))
    wing=p["wings"]
    wing_link=wing.held(scene,w,"R",normal,(.022,.018,-.043),(2,0,19))
    fall=wing.release(scene,wing_link,b["wing_drop"])
    landing=(2.68,-.90,.044)
    wing.rest(b["wing_land"]-5,fall.translation.lerp(Vector(landing),.65),(1.22,-.14,.61),"BEZIER")
    wing.rest(b["wing_land"],landing,(.10,0,.53))
    show(wing.root,(normal,b["black"]))
    wayne=p["wayne_phone"]
    wayne.held(scene,w,"L",normal,(.05,-.045,-.031),(9,0,6))
    show(wayne.root,(normal,b["wing_drop"]))
    phone=p["zoe_phone"]
    link=phone.held(scene,z,"L",b["zoe_entry"],(.03,-.039,-.035),(17,0,178))
    f=b["swap_phone"]
    palm=world(scene,m.hand("R"),f).translation.lerp(world(scene,z.hand("L"),f).translation,.55)
    align_grip(scene,phone,link,f-1,palm+Vector((.004,-.006,.137)),(-math.pi/2,.018,.22),ease=12)
    keep=phone.release(scene,link,f)
    link=phone.attach(scene,m.hand("R"),f,matrix=keep,notes="Zoe transfers the phone to Mir")
    back=b["phone_back"]
    palm=world(scene,m.hand("R"),back).translation.lerp(world(scene,z.hand("L"),back).translation,.55)
    align_grip(scene,phone,link,back-1,palm+Vector((.004,-.006,.137)),(-math.pi/2,.018,.22),ease=12)
    keep=phone.release(scene,link,back)
    phone.attach(scene,z.hand("L"),back,matrix=keep,notes="Mir returns the phone to Zoe")
    show(phone.root,(b["zoe_entry"],b["clear"]+1),(b["zoe_peek"],b["black"]))
    milk=p["milk"]
    milk.rest(normal,MILK_REST)
    milk_link=milk.attach(scene,x.hand("R"),b["milk_pick"],notes="Michael takes the milk from the open fridge")
    grip=world(scene,x.hand("R"),pframe).translation
    align_grip(scene,milk,milk_link,pframe,grip+Vector((.008,.030,-.084)),(.06,-1.15,.10),ease=13,hold=14)
    reset=pframe+25
    grip=world(scene,x.hand("R"),reset).translation
    align_grip(scene,milk,milk_link,reset,grip+Vector((.031,.035,-.095)),(0,0,.22),ease=8)
    cap=next(ob for ob in milk.root.children if ob.name.startswith("White milk cap"))
    show(cap,(b["fridge_open"],pframe-2))
    show(milk.root,(b["fridge_open"],b["black"]))
    show(p["shades"],(1,b["rewind"]),(b["party"],b["deflate"]))
    show(p["dj"],(1,b["rewind"]),(b["table_dj"],rows[10]["f0"]))


def faces(cast,plan,audio):
    rows,b,end=(plan[k] for k in ("lines","beats","end"))
    first=lambda n:rows[n-1]["f0"]
    tone=A.Faces(cast,end)
    expressions = {
        "KC":((1,b["rewind"],2,3),(b["morph"],first(12),6,7),(first(12),b["deflate"],5,4),
              (b["reset"],end,2,3)),
        "Michael":((first(2),first(3),5,5),(first(4),first(6),5,4),(b["morph"],first(7),6,7),
                   (first(12),b["deflate"],5,4),(b["reset"],end,2,3)),
        "Wayne":((first(2),first(7),4,3),(b["swap_phone"],first(9),6,7),
                 (first(9),first(10),5,5),(first(11),first(12),6,4),(b["reset"],end,2,3)),
        "Mir":((1,b["rewind"],4,3),(b["sweat"],b["crunk"],6,7),(b["crunk"],b["deflate"],4,3),
               (b["reset"],b["panic"],3,7),(b["panic"],end,6,7)),
        "Zoe":((1,b["rewind"],2,3),(first(7),first(9),2,3),(b["zoe_peek"],end,2,3)),
    }
    for who,keys in expressions.items():
        for a,z,eyes,mouth in keys:
            tone.expr(who,a,z-1,eyes=eyes,mouth=mouth)
    for line in rows:
        who="Mir" if line["speaker"]=="Crunk Mir" else line["speaker"]
        if not line["vo"]:
            tone.lipsync(who,str(audio/line["file"]),line["start"])
    finalize_stable(tone,2124,blink_until=b["black"])
