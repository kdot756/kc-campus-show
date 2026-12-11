"""R6 blocking and continuity for Miller Hall's laundry-room incident."""

import math

from mathutils import Euler, Vector

from . import anim as A, effects_ep12 as V, effects_ep13 as FX, motion_ep09 as M, props_ep13 as P
from . import rig, walk_ep11 as W
from .acting_ep12 import add_armatures, aim_hand, evaluated, hold_contact, hold_upright, snap
from .props_ep09 import maya, ribbon, textbook
from .sets_ep04 import color
from .sets_ep13 import BUTTON, HALL_CLIP, PIPE_JACK, TABLE, TABLE_BACK, TABLE_FRONT, VALVE, WASHER, WRENCH_HOME
from .util import box, empty, mat, sphere

BASKET_CARRY=Vector((.94,2.89,.86))
BASKET_REST=Vector((1.018,3.35,TABLE[2]+.003))
BOTTLE_REST=Vector((1.393,3.848,TABLE[2]+.004))
STACK_DRUM=Vector((-.886,5.705,.645))
STACK_TABLE=Vector((-.112,3.791,TABLE[2]+.004))
JACK=Vector(PIPE_JACK)+Vector((.018,-.072,-.042))
WASH_CONTACT=Vector((-.518,5.564,1.24))
PICKUP_TILT=A.rad((0,0,-88))
WRENCH_GRIP=Vector((0,0,-.170))
KC_GRAB_BASKET=Vector((.312,.027,.269))
RELOAD_BASKET_GRIP=Vector((.281,-.205,.292))
KC_GRAB_BOTTLE=Vector((.108,.000,.230))


def cast_assets():
    for who,skin in (("KC","4A2E1B"),("Mir","8D5B4C"),("Michael","4A2E1B"),("Wayne","8D5B4C")):
        rig.SKIN[who]=rig.srgb(skin)
    for who,fields in dict(
        KC=dict(shirt="1A1A1A",pants="C2B280",shoes="F5F0E1"),
        Mir=dict(shirt="008080",jacket="D4AF37",jacket_trim="F5F0E1",pants="2B4C7E"),
        Michael=dict(shirt="2E6F40",pants="6E737B"),
        Wayne=dict(shirt="E66C2C",pants="222428",shoes="C92A2A"),
        Dean=dict(jacket="5C626B"),
    ).items():
        rig.CAST[who].update({field:rig.srgb(value) for field,value in fields.items()})
    rig.CAST["Mir"]["hair"]="locs"
    actors={name:rig.build(name) for name in ("KC","Mir","Michael","Wayne","Dean")}
    actors["Maya"]=maya(laundry=True)
    for loc in actors["Mir"]["Head"].children:
        if loc.name.startswith("Mir_Loc") and "Bun" not in loc.name:
            loc.scale.z=.72
            loc.location.z+=.041
    return actors


def mark(actor,f,x,y,yaw,z=.010,**pose):
    A.place(actor,f,x,y,yaw,z)
    for part in ("LegL","LegR"):
        pivot=actor[part]
        A.key(pivot,"location",f,(pivot.location.x,0,.60),"CONSTANT")
    A.pose(actor,f,interp="CONSTANT",**pose)


def act(scene,cast,line,B):
    k,m,mi,w,d,ma=(cast[who] for who in ("KC","Mir","Michael","Wayne","Dean","Maya"))
    mark(m,1,.64,4.560,1,Head=(5,0,6),Torso=(-5,0,0))
    for side,dx in (("R",-.43),("L",.42)):
        aim_hand(scene,m,1,side,(.64+dx,TABLE_BACK+.103,TABLE[2]+.176))
        for f,lean in ((B["cold_burst"]+5,-8),(B["cold_burst"]+17,-4),(B["cold_burst"]+29,-7),(line(2)-16,-6)):
            snap(m,f,Torso=(lean,0,2),Head=(4,5,-10 if f%2 else 12))
            aim_hand(scene,m,f,side,(.64+dx,TABLE_BACK+.103,TABLE[2]+.176))
    snap(m,line(1,.78),Head=(13,-7,-31),LegR=(-20,4,0))

    mark(k,line(2),.95,2.41,178,Head=(5,-3,-8),Torso=(8,0,0))
    aim_hand(scene,k,line(2),"R",BASKET_CARRY+KC_GRAB_BASKET)
    aim_hand(scene,k,line(2),"L",BASKET_CARRY+Vector((-.309,0,.268)))
    snap(k,line(2,.57),Head=(6,-6,22))
    mark(m,line(2),.36,4.91,133,z=-.036,Head=(7,1,11),Torso=(13,-4,-5),ArmL=(-67,-19,-6),
         ArmR=(-30,15,0),LegR=(5,43,0),LegL=(5,-43,0))
    snap(m,line(2,.67),Head=(14,-7,-24))
    snap(k,line(3,.25),Head=(5,-6,9))
    let_go=B["basket_drop"]-4
    snap(k,let_go-1,ArmR=(-84,-22,10),Torso=(12,0,1),Head=(13,-5,-7))
    snap(k,B["basket_drop"]+4,ArmR=(-7,10,0),ArmL=(-9,-16,0),Head=(0,5,0))
    snap(m,B["basket_drop"]+1,Head=(0,3,18))

    mark(m,line(4),.484,5.49,179,Torso=(10,0,-2),Head=(6,1,-17),ArmL=(-62,-15,4))
    snap(m,line(4,.28),ArmR=(-42,-3,-12),Head=(-5,6,24))
    snap(m,B["clamp"]-1,Torso=(17,0,-2),Head=(10,-7,4))
    aim_hand(scene,m,B["clamp"]-1,"L",JACK+Vector((0,-.075,-.035)))
    snap(m,B["clamp"]+6,Torso=(7,0,3),Head=(-10,4,-13),ArmL=(-18,-22,9))
    snap(m,line(4,.90),ArmR=(-58,-7,7),Head=(-5,9,15))
    mark(mi,line(5),-3.04,4.43,116,ArmL=(-82,-17,-3),Head=(4,-6,-3),Torso=(5,0,-4))
    snap(mi,B["glasses"],ArmR=(-135,-29,4),Head=(11,7,6))
    snap(mi,B["glasses"]+11,ArmR=(-12,13,0),Head=(6,-6,-12))
    snap(mi,line(5,.79),ArmR=(-48,22,7),Head=(-3,8,5),Torso=(12,0,0))

    mark(m,line(6),-.226,4.728,179,Torso=(12,0,0),ArmR=(-17,18,0),Head=(7,1,-18))
    aim_hand(scene,m,B["button"],"L",Vector(BUTTON)+Vector((0,-.162,.144)))
    snap(m,B["button"]+5,ArmL=(25,-14,12),Head=(14,-9,12))
    snap(m,line(6,.78),Torso=(-8,4,0),ArmR=(-32,27,5),Head=(-8,9,-13))
    snap(m,B["portal_blast"]+3,Torso=(-15,1,-4),ArmR=(-60,34,12),ArmL=(-68,-32,0),Head=(-13,8,7))
    mark(m,line(7),-.42,4.95,72,Torso=(2,0,0),ArmL=(-21,-18,2),ArmR=(-17,23,-4),Head=(5,-2,-7))
    mark(ma,line(7),2.137,4.68,-99,Torso=(3,0,0),Head=(9,-6,6),ArmL=(-63,-14,3))
    snap(ma,line(7,.41),ArmL=(-82,-22,-5),Head=(1,-9,9))
    snap(ma,line(7,.76),Head=(9,-13,-6),Torso=(5,0,0),ArmL=(-54,-19,7))
    snap(m,B["maya_address"]+1,Torso=(-15,0,0),Head=(4,-5,8),ArmR=(-21,20,3),ArmL=(-23,-24,-2))
    for index in range(3):
        f=B["thumbs"]+index*10
        snap(m,f,seconds=.134,Torso=(-13,0,2-2*index),Head=(4-2*index,(-1)**index*6,7+index*3),
             ArmR=(-103+4*index,-14,9),ArmL=(-104-2*index,14,-8))
    snap(m,line(8,.77),Head=(3,5,20),ArmR=(-56,21,9),ArmL=(-52,-24,-4))
    snap(m,line(8,.95),Head=(8,3,-24),ArmR=(-21,15,-2),ArmL=(-15,-13,2))
    aim_hand(scene,ma,B["bottle_set"]-4,"L",BOTTLE_REST+KC_GRAB_BOTTLE+Vector((.025,.05,.102)))
    snap(ma,B["bottle_set"],ArmL=(17,-19,4),Head=(6,4,-16))
    W.animate(ma,B["maya_exit"],line(9)-4,((2.137,4.68),(3.05,4.59),(4.71,4.425)),
              stride=.53,swing=17,first_yaw=-99,end_yaw=84)
    snap(ma,line(8,.93),Head=(6,5,-12))

    mark(k,line(9),-1.29,3.22,158,Head=(0,4,-17),ArmL=(-10,-15,0))
    snap(k,line(9,.23),Head=(7,3,22))
    snap(k,line(9,.46),Head=(2,-5,-20),Torso=(7,0,-2),ArmL=(-32,-19,-12))
    snap(k,B["chair_yank"],Torso=(18,0,7),ArmL=(-95,-20,3),Head=(-4,3,14))
    snap(k,line(9,.94),ArmL=(-49,-15,-3),Head=(8,-1,0))

    mark(m,line(10),.54,4.96,156,Torso=(7,0,-4),Head=(7,4,14),ArmR=(-69,-18,-14),ArmL=(-68,11,12))
    W.animate(m,B["pull"]+2,line(10,.71),((.54,4.96),(.535,4.67),(.46,4.37)),carry=("R","L"),
              stride=.355,first_yaw=156,end_yaw=166,backward=True,lift=.071)
    for i,f in enumerate((B["pull"],B["pull"]+11,B["pull"]+23,line(10,.79))):
        snap(m,f,ArmR=(-87+7*(i%2),-21,1),ArmL=(-80-7*(i%2),20,4),Head=(-8+10*(i%2),4,10))
    snap(m,line(10,.93),Head=(7,-6,-17),Torso=(-12,0,2))

    mark(w,line(11),9.12,3.29,-90,ArmR=(-65,19,-5),Head=(3,-1,-15))
    W.animate(w,B["wayne_walk"],line(11,.64),((9.12,3.29),(7.56,3.24),(6.45,3.24)),
              carry=("R",),stride=.53,swing=18,first_yaw=-90,end_yaw=-77)
    snap(w,B["dry_crunch"],ArmR=(-131,-43,3),Head=(12,4,-3),Torso=(3,0,0))
    snap(w,B["dry_crunch"]+15,ArmR=(-66,18,-2),Head=(5,-7,-15))
    mark(k,line(11),4.83,2.86,82,Head=(4,4,8))
    snap(w,line(12,.23),ArmL=(-67,-39,4),Head=(-3,7,-14),Torso=(6,0,4))
    snap(w,line(12,.42),ArmL=(-102,-23,8),Head=(-4,0,-13))
    snap(w,line(12,.63),ArmL=(-62,-22,-6),Head=(4,-9,8),Torso=(8,-1,2))
    snap(w,line(12,.85),ArmL=(-26,-27,4),Head=(1,-2,-14))
    snap(k,line(12,.72),Head=(8,6,-24),Torso=(4,2,0))

    mark(k,line(13),.25,2.402,180,Torso=(16,0,0),Head=(3,-4,12))
    for side,dx in (("R",.45),("L",-.405)):
        aim_hand(scene,k,line(13),side,(.25+dx,TABLE_FRONT-.041,TABLE[2]+.200))
    snap(k,B["chain_wind"],Head=(6,-3,-18))
    snap(k,line(13,.68),Head=(-10,4,14))
    snap(k,line(13,.89),Head=(2,-8,-9))
    mark(w,line(14),2.81,4.425,-76,ArmR=(-67,17,2),Head=(3,-7,-9))
    snap(w,line(14,.23),ArmL=(-89,-28,4),Head=(-11,-4,-22),Torso=(7,0,0))
    snap(w,line(14,.50),Head=(12,0,5),ArmL=(-42,-14,0))
    for i in range(3):
        f=B["cereal_shake"]+i*5
        snap(w,f,seconds=.134,ArmR=(-70+i%2*15,14+6*(i%2),5*(-1)**i),Head=(6,2,4-i*7))
    snap(w,line(14,.96),ArmR=(-64,20,1),Head=(-2,0,9))

    mark(d,line(15),11.02,2.99,-90,Torso=(11,0,0),Head=(8,1,-4))
    W.animate(d,line(15)+4,line(15,.61),((11.02,2.99),(9.07,3.02),(7.77,3.044)),
              stride=.59,swing=21,first_yaw=-90,end_yaw=-96,lift=.099)
    mark(k,line(15),5.954,3.008,92,Head=(4,3,-9),ArmL=(-6,-15,0))
    snap(d,B["dean_point"],Torso=(17,1,-5),ArmR=(-90,5,-7),Head=(8,-5,-7))
    snap(k,B["dean_point"]+2,Torso=(-13,0,3),Head=(-12,6,12))

    grab_mark=Vector((4.56,4.806,.010))
    mark(k,line(16),grab_mark.x,grab_mark.y,90,Head=(5,-4,-8),Torso=(15,0,0))
    aim_hand(scene,k,B["tool_grab"],"R",Vector(WRENCH_HOME)+Euler(PICKUP_TILT).to_matrix()@WRENCH_GRIP)
    launch=line(16,.28)
    land=line(16,.60)
    finish=Vector((3.61,4.592,.010))
    for f in range(launch,land+1):
        t=(f-launch)/(land-launch)
        pos=grab_mark.lerp(finish,M.ease(t))
        pos.z+=.259*math.sin(math.pi*t)
        A.key(k["Root"],"location",f,pos,"LINEAR" if f<land else "CONSTANT")
        A.key(k["Root"],"rotation_euler",f,(0,0,math.radians(90+(242-90)*M.ease(t))),"LINEAR")
    snap(k,launch,LegR=(-30,6,0),LegL=(24,-7,0),Torso=(14,-3,-3),ArmL=(23,-13,-20))
    snap(k,land-8,ArmR=(-152,-27,12),Head=(1,8,18),Torso=(-11,1,-22))
    snap(k,land,LegR=(0,0,0),LegL=(0,0,0),Torso=(14,-3,-8),ArmR=(-142,-19,-6))
    snap(k,B["tool_release"]-1,ArmR=(-99,-12,10),Head=(-9,7,-10),Torso=(19,-1,13))
    snap(k,B["tool_release"]+7,ArmR=(-78,-24,-9),Head=(3,4,16),Torso=(14,0,20))

    mark(k,line(17),-.163,4.865,-159,Torso=(14,0,-7),Head=(11,1,-8))
    aim_hand(scene,k,B["washer_open"],"L",(WASHER[0]+.542,5.343,.841))
    snap(k,B["washer_open"]+4,ArmL=(21,-23,11),Head=(14,-10,2))
    W.animate(k,B["washer_open"]+17,B["warm_lift"]-5,((-.163,4.865),(-.214,5.122)),
              carry=("L","R"),stride=.31,swing=12,first_yaw=-159,end_yaw=-151,lift=.053)
    aim_hand(scene,k,B["warm_lift"],"L",STACK_DRUM+Vector((.120,-.099,.085)))
    snap(k,B["warm_lift"]+7,ArmL=(-66,-13,8),ArmR=(29,-14,-18),Head=(6,7,11),Torso=(4,-3,6))
    W.animate(k,B["warm_lift"]+8,B["stack_down"]-6,((-.214,5.122),(-.19,4.58)),carry=("L","R"),
              stride=.31,swing=15,first_yaw=-151,end_yaw=9,lift=.074)
    aim_hand(scene,k,B["stack_down"]-3,"L",STACK_TABLE+Vector((.08,.09,.097)))
    mark(m,line(17),1.858,4.805,-84,Head=(-7,6,12),Torso=(-15,0,-2),ArmR=(-23,18,0))
    snap(m,line(17,.75),Head=(12,-4,17),Torso=(-8,3,0))

    mark(k,line(18),6.04,2.98,89,Head=(8,-4,-6))
    mark(m,line(18),5.00,2.67,98,Head=(3,6,4))
    mark(d,line(18),7.41,2.22,-4,Head=(8,0,0))
    snap(d,B["dean_check"],Head=(19,4,-17),ArmL=(-34,-12,7),Torso=(12,0,-5))
    snap(d,B["dean_check"]+16,Head=(1,-8,-20),ArmL=(-10,5,-8),Torso=(4,0,2))
    W.animate(d,B["dean_exit"],line(19,.52),((7.41,2.22),(8.64,2.90),(11.35,3.33),(12.24,3.47)),
              stride=.52,swing=17,first_yaw=-4,end_yaw=88)

    mark(k,line(19),2.05,3.458,-92,Torso=(9,0,1),Head=(4,0,-12),ArmR=(-103,12,-7),ArmL=(-99,-11,3))
    mark(m,line(19),3.428,3.139,-94,Head=(1,-8,3),Torso=(4,0,4),ArmL=(-104,-19,7))
    snap(m,B["shirt_up"],ArmL=(-118,-17,12),Head=(-2,-6,-4),Torso=(5,1,-2))
    snap(m,line(19,.31),Head=(6,7,15),ArmR=(-28,24,-6))
    aim_hand(scene,k,B["reload"],"L",BASKET_REST+RELOAD_BASKET_GRIP)
    aim_hand(scene,k,B["reload"],"R",BOTTLE_REST+KC_GRAB_BOTTLE)
    A.turn(k,B["reload"]+5,B["reload"]+22,-92,-273)
    snap(k,B["reload"]+22,ArmL=(-73,-21,13),ArmR=(-85,24,3),Torso=(10,-3,-4),Head=(3,-3,8))
    snap(m,line(19,.83),Torso=(-3,0,0),Head=(6,6,-16),ArmR=(-76,6,-7),ArmL=(-24,-22,5))
    snap(k,B["bundle"]-4,ArmL=(-102,-9,7),ArmR=(-49,21,-13),Torso=(16,-5,6),Head=(3,0,3))
    snap(m,B["bundle"],Torso=(-16,0,-3),ArmR=(-78,-12,5),ArmL=(-77,15,3),Head=(-10,5,1))

    V.show(k["Root"],(line(2),line(6)),(line(9),B["black"]))
    V.show(m["Root"],(1,line(11)),(line(17),B["black"]))
    V.show(mi["Root"],(line(5),line(6)))
    V.show(ma["Root"],(line(7),line(9)))
    V.show(w["Root"],(line(11),line(13)),(line(14),line(15)))
    V.show(d["Root"],(line(15),line(16)),(line(18),line(19,.53)))


def about_hand(prop,scene,actor,side,a,b,grip,tilt):
    hand=evaluated(scene,actor.hand(side),a)
    loc=hand.translation-Euler(tuple(tilt)).to_matrix() @ Vector(grip)
    return hold_contact(prop,scene,actor,side,a,b,loc,tilt)


def release(prop,scene,socket,frame):
    matrix=evaluated(scene,socket,frame-1)
    prop.at(frame,matrix.translation,matrix.to_euler(),"LINEAR")
    return matrix


def basket_and_bottle(scene,col,cast,line,B):
    k,m,ma=(cast[name] for name in ("KC","Mir","Maya"))
    basket=P.basket(col,"KC's perforated laundry basket","54819E")
    detergent=P.detergent(col)
    first_drop=B["basket_drop"]-4
    socket=hold_contact(basket,scene,k,"R",line(2),first_drop,BASKET_CARRY,A.rad((2,0,0)))
    release(basket,scene,socket,first_drop)
    basket.at(B["basket_drop"],BASKET_REST,A.rad((0,0,0)))
    V.show(basket.root,(line(2),B["black"]))
    tilt=A.rad((0,0,-28))
    bottle_drop=B["bottle_set"]-4
    hand=about_hand(detergent,scene,ma,"L",line(7),bottle_drop,KC_GRAB_BOTTLE,tilt)
    release(detergent,scene,hand,bottle_drop)
    detergent.at(B["bottle_set"],BOTTLE_REST,A.rad((0,0,0)))
    V.show(detergent.root,(line(7),B["black"]))

    send=B["bundle"]-5
    grip=hold_contact(basket,scene,k,"L",B["reload"],send,BASKET_REST,(0,0,0))
    carried=release(basket,scene,grip,send)
    falling=B["bundle"]-7
    bottle=hold_contact(detergent,scene,k,"R",B["reload"],falling,BOTTLE_REST,(0,0,0))
    start=release(detergent,scene,bottle,falling)
    finish=B["bundle"]
    aim=Vector((2.943,3.230,.873))
    hold_contact(basket,scene,m,"R",finish,None,aim,A.rad((4,-8,-13)))
    for f in range(send+1,finish):
        t=(f-send)/(finish-send)
        pos=carried.translation.lerp(aim,t)+Vector((0,0,.14*t*(1-t)))
        basket.at(f,pos,Vector(carried.to_euler()).lerp(Vector(A.rad((4,-8,-13))),t),"LINEAR")
    target=aim+Vector((.087,0,.250))
    for f in range(falling+1,finish):
        t=(f-falling)/(finish-falling)
        pos=start.translation.lerp(target,t)+Vector((.02,.014,.33*t*(1-t)))
        detergent.at(f,pos,Vector(start.to_euler()).lerp(Vector(A.rad((0,-9,14))),t),"LINEAR")
    detergent.attach(basket.root,finish,offset=(.092,-.018,.25),rotation=(0,-7,12),name="Bottle lands in basket")
    return basket.root,detergent.root


def wire(scene,col,cast,line,B):
    m=cast["Mir"]
    zero=P.clamp(col,"Washer end of copper jumper")
    free=P.clamp(col,"Mir's copper jumper clip")
    zero.at(line(2),WASH_CONTACT,A.rad((-75,15,16)))
    temp=about_hand(free,scene,m,"L",line(2),B["clamp"],(0,0,-.091),A.rad((18,-23,4)))
    release(free,scene,temp,B["clamp"])
    free.at(B["clamp"],JACK,A.rad((62,2,-5)))
    cord=P.flex_copper(col)
    for ob in (zero.root,free.root,cord):
        V.show(ob,(line(2),B["black"]))
    spline=cord.data.splines[0]
    seen=range(line(2),line(17),4)
    events=sorted({*seen,line(4),B["clamp"]-1,B["clamp"],B["pull"]-1,B["pull"],line(10,.75),line(17)})
    for f in events:
        end=evaluated(scene,free.root,f)@Vector((0,0,-.125))
        source=WASH_CONTACT+Vector((-.013,-.108,-.048))
        if B["pull"] <= f < line(10,.77):
            p=evaluated(scene,m.hand("R"),f)@Vector((.042,-.01,-.019))
            tension=.9
        else:
            p=source.lerp(end,.52)+Vector((.05,-.40,-.38))
            tension=.0
        points=(source,source.lerp(p,.53)+Vector((0,-.036,-.083+.05*tension)),
                p,p.lerp(end,.58)+Vector((0,-.042,-.142+.12*tension)),end)
        for knot,point in zip(spline.bezier_points,points):
            knot.co=point
            knot.keyframe_insert("co",frame=f)
        # Between samples the curve follows the hands without changing its topology.
    return free.root


def strike_valve(scene,col,cast,line,B):
    k=cast["KC"]
    tool=P.wrench(col)
    tool.at(1,WRENCH_HOME,PICKUP_TILT)
    grip=hold_contact(tool,scene,k,"R",B["tool_grab"],B["tool_release"],WRENCH_HOME,PICKUP_TILT)
    toss=B["tool_release"]
    start=release(tool,scene,grip,toss)
    impact=B["valve_hit"]
    climax=B["climax"]
    rate=.4
    near=Vector((.944,6.155,2.079))
    center=Vector(VALVE)+Vector((.008,-.071,.019))
    hand_rot=Vector(start.to_euler())

    def spin(frame):
        t=(min(frame,climax)-toss)+max(0,frame-climax)*rate
        return hand_rot+Vector((.138*t,.23*t,.066*t))

    jaw=Vector((.098,-.023,.241))
    hit_rot=Euler(spin(impact))
    final=center-hit_rot.to_matrix()@jaw
    for f in range(toss,impact+1):
        if f<climax:
            t=(f-toss)/(climax-toss)
            p=M.bezier(start.translation,start.translation+Vector((-.65,.50,.55)),
                       near+Vector((.615,-.26,.335)),near,t)
        else:
            t=(f-climax)/(impact-climax)
            p=M.bezier(near,near+Vector((-.18,.11,.083)),final+Vector((.13,-.07,.051)),final,t)
        tool.at(f,p,spin(f),"LINEAR")
    landing=Vector((.776,6.24,.117))
    for f in range(impact+1,impact+24):
        t=(f-impact)/23
        point=M.bezier(final,final+Vector((.20,-.43,.32)),landing+Vector((.28,.17,.52)),landing,t)
        rotation=Vector(hit_rot).lerp(Vector(A.rad((88,6,69))),t)
        tool.at(f,point,rotation,"LINEAR")
    tool.root["registered_hit"]=[impact,*center]
    tool.root["climax_time_scale"]=rate
    trail=empty("Wrench flight world tracking reference",col)
    constraint=trail.constraints.new("COPY_LOCATION")
    constraint.target=tool.root
    V.streaks(col,"White wrench throw speed lines",trail,((toss,impact),),(1,-.45,-.14),13783,
              length=.62,width=.245,count=7)
    return tool.root


def laundry(scene,col,cast,line,B):
    k,m=(cast[name] for name in ("KC","Mir"))
    stack=P.folded(col)
    tee=P.shirt(col)
    stack.at(line(17),STACK_DRUM)
    hold=hold_contact(stack,scene,k,"L",B["warm_lift"],B["stack_down"]-3,STACK_DRUM,(0,0,0))
    release(stack,scene,hold,B["stack_down"]-3)
    stack.at(B["stack_down"],STACK_TABLE,A.rad((0,0,5)))
    V.show(stack.root,(line(17),B["black"]))
    tee.attach(stack.root,line(17),line(19),offset=(.0,-.065,.143),rotation=(90,0,2),name="Folded with the warm stack")
    V.show(tee.root,(line(17),B["black"]))
    A.key(tee.root,"scale",line(17),(.69,.69,.69),"CONSTANT")
    tilt=A.rad((2,0,-79))
    about_hand(tee,scene,m,"L",line(19),B["bundle"]-4,(.003,.011,.031),tilt)
    A.key(tee.root,"scale",line(19),(.94,.94,.94),"CONSTANT")
    # The warm shirt settles back on the load when Mir takes the basket.
    link=next(c for c in tee.root.constraints if "Mir L grip"==c.name)
    scene.frame_set(B["bundle"]-5)
    hand=link.target.matrix_world.copy()
    tee.at(B["bundle"]-4,hand.translation,hand.to_euler(),"LINEAR")
    tee.at(B["bundle"],(2.965,3.23,1.151),A.rad((88,0,2)))
    steam=empty("Heat rising off the dry laundry",col,(0,0,.15),stack.root)
    cloudy=mat("Warm laundry translucent steam",rig.srgb("C9DEE3"),rough=.7,alpha=.32)
    for x in (-.092,.048,.086):
        ribbon(col,"Loose warm white steam wisp",steam,[(x+.037*math.sin(i*.54),.063,.025*i) for i in range(15)],
               .008,cloudy)
    V.show(steam,(B["warm_lift"],B["stack_down"]+5))
    return stack.root,tee.root


def secondary(scene,col,cast,line,B,lines,end,audio):
    mi,w,m,k=(cast[n] for n in ("Michael","Wayne","Mir","KC"))
    code=textbook(col,"Michael's RA Code book",binder=True)
    from .props_ep12 import Carried
    bound=Carried(code)
    about_hand(bound,scene,mi,"L",line(5),None,(.05,-.122,0),A.rad((38,-2,127)))
    V.show(code,(line(5),line(6)))
    cup=P.cup(col)
    about_hand(cup,scene,w,"R",line(11),None,(.041,.054,.118),A.rad((8,-2,24)))
    V.show(cup.root,(line(11),line(13)),(line(14),line(15)))
    gold=rig.srgb("FFD700")
    color("GoldLinks","FFD700").node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(*gold,1)
    for obj in k["Torso"].children:
        if not obj.name.startswith("KC_Link"):
            continue
        rest=obj.location.copy()
        swing=min(1.,max(0.,(.15-abs(rest.x))/.14))
        A.key(obj,"location",1,rest,"CONSTANT")
        for i,f in enumerate(range(B["chain_wind"]-3,line(13,1)-6,4)):
            offset=Vector((.092*swing*(.45+.55*math.sin(i*.53)),0,.037*swing*math.sin(i*.35)))
            A.key(obj,"location",f,rest+offset,"BEZIER")
        A.key(obj,"location",line(13,1)-3,rest,"CONSTANT")
    drops=empty("Mir panic sweat highlights",col,parent=m["Head"])
    blue=color("Mir pale sweat drops","68BBD6",rough=.48)
    for n in range(2):
        sphere("Panic sweat drop",col,.021,(.155+.013*n,-.122+.006*n,.242-.050*n),blue,drops,
               scale=(.75,.60,1.52),segs=10)
    V.show(drops,(B["maya_address"],line(9)))
    thumb=color("Mir thumbs-up skin accents","8D5B4C",rough=.54)
    for side,sign in (("R",-1),("L",1)):
        ob=box("Stiff R6 thumb",col,(.065,.071,.103),(sign*.108,-.130,-.019),thumb,m.hand(side),bevel=.018)
        V.show(ob,(B["thumbs"],line(8,.61)))
    face=A.Faces(cast,end)
    for row in lines:
        if not row["vo"]:
            name="Dean" if row["speaker"]=="Dean Vance" else row["speaker"]
            face.lipsync(name,str(audio/row["file"]),row["start"],1.09)
    for who,f0,f1,eyes,mouth in (
        ("KC",1,end,6,7),("Mir",1,line(2)-1,5,5),("Mir",line(2),B["portal_blast"]-1,0,8),
        ("Mir",B["portal_blast"],line(7)-1,5,5),("Michael",line(5),line(6)-1,3,6),
        ("Maya",line(7),line(8,.43),6,4),("Maya",line(8,.44),line(9)-1,3,7),
        ("Mir",B["maya_address"],line(9)-1,5,6),("Mir",line(10),line(11)-1,5,5),
        ("KC",line(9,.46),line(10)-1,4,4),("KC",line(13),line(14)-1,4,4),
        ("Wayne",line(11),line(15),2,0),("Dean",line(15),end,4,4),
        ("Mir",line(17),line(19)-1,5,5),("Mir",line(19),B["bundle"]-3,0,8),
        ("Mir",B["bundle"]-2,end,5,5),
    ):
        face.expr(who,f0,f1,eyes,mouth)
    face.talk["Dean"]=[5 if n==2 else 0 for n in face.talk["Dean"]]
    face.finalize(seed=1305)
    for f in (B["thumbs"]+3,B["thumbs"]+13):
        m.set_eyes(f,1)
        m.set_eyes(f+2,5)
    return code,cup.root
