"""Track the same props through each throw, handoff, and return."""
import math
from mathutils import Vector

from . import anim as A
from .acting_ep12 import aim_hand, evaluated, snap
from .acting_ep15 import bind_world, release
from .effects_ep12 import show
from .props_ep17 import BAT_POINT, BALL_RADIUS
from .sets_ep17 import FIRST, JACK, ROOF, WALL_HIT
from .util import empty


def flight(prop, first, last, origin, target, spin, bump=0.):
    origin,target = Vector(origin),Vector(target)
    for f in range(first,last+1):
        t = (f-first)/max(last-first,1)
        p = origin.lerp(target,t)
        p.z += 4*bump*t*(1-t)
        tilt = Vector(A.cur(prop.root,"rotation_euler",first)) if f==first else tilt
        prop.at(f,p,tilt+Vector(spin)*t,"LINEAR" if f<last else "CONSTANT")


def build(scene, cast, p, rows, b, end, helmet):
    k, m, g, w, shade, pitcher = (cast[name] for name in
                                 ("KC","Mir","Michael","Wayne","Shadow Figure","Shadow Pitcher"))
    line = lambda n:rows[n-1]["f0"]
    black = b["black"]
    a, white, dark, bag, phone, bat, ball = (p[name] for name in
                              ("kc_pad","michael_pad","shadow_pad","bag","phone","bat","ball"))

    a.hand(k,"R",line(2),b["throw"],offset=(.055,-.025,-.045),rotation=(89,-12,11))
    white.hand(g,"R",line(2),black,offset=(.049,-.026,-.018),rotation=(88,-9,-9))
    bag.hand(w,"L",line(2),b["wayne_clear"],offset=(-.048,-.061,-.029),rotation=(84,0,22))
    thrown = release(a,scene,b["throw"])
    flight(a,b["throw"],b["wall_hit"],thrown.translation,WALL_HIT,(.84,1.38,-2.94),.13)
    flight(a,b["wall_hit"],b["controller_land"],WALL_HIT,(-3.55,2.33,.105),(2.96,-2.65,.17),.09)
    a.at(b["controller_land"],(-3.55,2.33,.105),A.rad((175,0,19)),"CONSTANT")

    f = b["snatch"]
    dark.hand(shade,"L",b["shade_reveal"],f,offset=(-.073,-.022,-.028),rotation=(88,0,26))
    before = evaluated(scene,dark.root,f-1)
    aim_hand(scene,k,f,"R",before.translation+Vector((-.092,-.037,-.058)))
    bind_world(dark,scene,k.hand("R"),f,1107,before,"KC takes the same obsidian controller")
    aim_hand(scene,k,b["start_button"],"R",(1.455,1.903,.882))
    fall = release(dark,scene,1107)
    ruin = (.69,.43,.107)
    flight(dark,1107,1122,fall.translation,ruin,(1.95,-1.13,1.27),0.)
    dark.at(1122,ruin,A.rad((5,-5,-17)))

    phone.hand(m,"L",b["phone"],1538,offset=(-.041,-.047,-.053),rotation=(97,0,-29))
    show(phone.root,(b["phone"],1538))
    show(a.root,(line(2),line(8)),(line(10),line(11)),(line(15),black))
    show(white.root,(line(2),line(8)),(line(10),1123),(line(15),black))
    show(bag.root,(line(2),b["wayne_clear"]))
    show(dark.root,(b["shade_reveal"],line(11)),(line(15),b["crumble"]))

    # The two heroes keep their original objects across all closeups.
    bat.hand(k,"R",1,line(2),offset=(.035,-.037,-.028),rotation=(101,8,16))
    bat.hand(k,"R",b["bat_grip"],line(15),offset=(.035,-.037,-.028),rotation=(101,8,16))
    show(bat.root,(1,line(2)),(b["bat_grip"],line(15)))
    ball.hand(pitcher,"R",1,line(2),offset=(.0,-.042,-.055),rotation=(0,0,0))
    fire, miss, gone = (b[name] for name in ("pitch_fire","pitch_miss","pitch_gone"))
    ball.hand(pitcher,"R",line(12),fire,offset=(.0,-.042,-.055))
    first_flight = release(ball,scene,fire)
    brim = evaluated(scene,helmet,miss) @ Vector((.0,-.048,.401))
    miss_point = brim + Vector((.080,-.405,.105))
    fly = (miss_point-first_flight.translation).normalized()
    flight(ball,fire,miss,first_flight.translation,miss_point,(1.3,.9,.6),.02)
    flight(ball,miss,gone,miss_point,miss_point+fly*3.5,(1.19,1.31,.88),-.025)

    launch, hit, roof = (b[name] for name in ("final_pitch","grand_slam","roof_hit"))
    ball.hand(pitcher,"R",b["batter_set"]+1,launch,offset=(.0,-.042,-.055))
    final_flight = release(ball,scene,launch)
    barrel = evaluated(scene,bat.root,hit)@Vector(BAT_POINT)
    impact = barrel+Vector((.023,.083,.162))
    flight(ball,launch,hit,final_flight.translation,impact,(2.55,-.89,.96),.013)
    flight(ball,hit,roof,impact,ROOF,(1.5,3.8,3.2),.47)
    show(ball.root,(1,line(2)),(line(12),gone),(b["batter_set"]+1,roof+1))

    # The red snack crumbs stay on Wayne's fingertips through his bite.
    red = empty("Wayne's Cheetos-dusted fingers",w["Root"].users_collection[0],(.0,-.115,-.065),w.hand("R"),.05)
    duck = tuple(miss_point)
    bonk = evaluated(scene,k["Head"],b["bonk_kc"]).translation+Vector((.146,-.171,.245))
    aim_hand(scene,g,b["bonk_kc"],"R",bonk+Vector((.065,-.048,.022)))
    both = []
    for actor,side,hand_x in ((k,"L",-.253),(g,"R",.253)):
        point = evaluated(scene,m["Head"],b["double_bonk"])@Vector((hand_x,.206,.301))
        aim_hand(scene,actor,b["double_bonk"],side,point)
        both.append(tuple(point))
    # Keep the three short gestures clear of the poses they pass on the way in.
    for handle in ("location","rotation_euler"):
        root = g["Root"]
        A.key(root,handle,b["bonk_kc"]-15,A.cur(root,handle,b["bonk_kc"]-14),"LINEAR")
    arm = g["ArmR"]
    prep = b["bonk_kc"]-3
    A.key(arm,"rotation_euler",prep,A.cur(arm,"rotation_euler",prep+1),"BEZIER")
    prep = b["double_bonk"]-3
    for actor,side in ((k,"L"),(g,"R")):
        tracks = ((actor["Root"],"location"),(actor["Root"],"rotation_euler"),
                  (actor["Arm"+side],"rotation_euler"))
        for obj,path in tracks:
            approach = {frame:A.cur(obj,path,frame) for frame in range(prep-7,b["black"]+1)}
            approach[prep]=approach[prep+1]
            for f,value in approach.items():
                A.key(obj,path,f,value,"LINEAR")

    button = next(obj for obj in dark.root.children if obj.name.startswith("Center start button"))
    untouched = button.location.copy()
    pressed = untouched.copy()
    pressed.z -= .012
    start = b["start_button"]
    A.key(button,"location",start-2,untouched,"LINEAR")
    A.key(button,"location",start,pressed,"CONSTANT")
    A.key(button,"location",start+2,pressed,"LINEAR")
    A.key(button,"location",start+5,untouched,"CONSTANT")

    return {"wall":WALL_HIT,"near_helmet":duck,"hit":tuple(impact),"roof":ROOF,"crumble":ruin,
            "bonk":tuple(bonk),"double_bonk":both,"dust_socket":red.name}
