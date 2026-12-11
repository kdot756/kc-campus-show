
"""Picture cuts for every dialogue boundary and scripted action gap."""

import math

from mathutils import Vector

from . import anim as A, motion_ep09 as M
from .acting_ep12 import evaluated
from .camera_ep12 import Coverage, ECU, OTS, TRACK, WIDE
from .sets_ep14 import CHEF, COOKER, IRON, LOUNGE_X, MENU, OUTLET, PLATE, WRAPPER
from .util import coll, mat, plane


def build(scene, actors, p, rows, b, end):
    coverage = Coverage(scene,shakes=[
        (1,.057,6),(b["iron_set"],.024,4),(b["plug_in"],.028,5),
        (b["surge"],.080,6),(b["doors_shut"],.055,5),(b["spatula_hit"],.064,6),
        (b["mir_stomp"],.037,5),(b["ghost_poof"],.026,5),(b["dean_point"],.032,5),
    ])
    current = None

    def shot(style, label, pos, look, lens, to=None, aim=None, track=None):
        return style,label,pos,look,lens,to,aim,track

    def lpos(position):
        return position[0]+LOUNGE_X,position[1],position[2]

    def place(a, z, setup, label):
        style,name,pos,look,lens,to,aim,track=setup
        camera = coverage.shot(a,z,style,label+" · "+name,pos,look,lens,to=to,aim=aim,track=track)
        return camera

    def set_line(number,*setups):
        nonlocal current
        row=rows[number-1]
        a,z=row["f0"],row["f1"]
        checks = len(setups)
        marks=[a+round((z-a)*i/checks) for i in range(checks+1)]
        assert all(45<=v-u<=75 for u,v in zip(marks,marks[1:])),(row["id"],marks)
        for i,setup in enumerate(setups):
            built = place(marks[i],marks[i+1],setup,row["id"]+("-"+str(i+1) if i else ""))
            if current is None:
                current=built

    def lounge(style,label,pos,look,lens,to=None,aim=None):
        return shot(style,label,lpos(pos),lpos(look),lens,lpos(to) if to else None,lpos(aim) if aim else None)

    def subject(who, style, label, lens, yaw, distance, z, focus=1.35, slide=.10, heavy=False):
        angle=math.radians(yaw)
        angle2=math.radians(yaw+4)
        start=Vector((distance*math.sin(angle),-distance*math.cos(angle),z))
        last=Vector(((distance-slide)*math.sin(angle2),-(distance-slide)*math.cos(angle2),z+.035))
        root=actors[who]["Root"]
        head=actors[who]["Head"]

        def track(frame,t):
            pos=Vector(A.cur(root,"location",frame))
            position=pos+start.lerp(last,M.ease(t))
            if heavy:
                target=evaluated(scene,head,frame) @ Vector((0,-.115,.16))
                target.z -= .08
            else:
                target=pos+Vector((0,0,focus))
            return position,target

        return shot(style,label,(0,0,0),(0,1,0),lens,track=track)

    def close_prop(key, who, style,label,lens, pos, endpos, face_weight, lift=.0, local=(0,0,0)):
        ob=p[key].root
        head=actors[who]["Head"]
        start,last=map(Vector,(pos,endpos))

        def track(frame,t):
            prop=evaluated(scene,ob,frame)@Vector(local)
            face=head.matrix_world@Vector((0,-.175,.144))
            return start.lerp(last,M.ease(t)),prop.lerp(face,face_weight)+Vector((0,0,lift))

        return shot(style,label,(0,0,0),(0,1,0),lens,track=track)

    set_line(1,
        shot(WIDE,"Barnaby towers over the waffle station",(.84,-.95,.98),(.11,2.30,1.67),33,
             (.99,-.86,1.03),(.16,2.32,1.78)),
        shot(TRACK,"The exits fill with green fire",(3.52,-.95,.94),(2.77,3.67,1.38),36,
             (3.35,-.84,.99),(2.94,3.73,1.50)),
        shot(OTS,"Campus crew trapped with a ghost chef",(-3.64,-1.54,1.75),(-.14,1.82,1.49),46,
             (-3.48,-1.50,1.81),(.11,1.97,1.66)))
    place(b["rewind"],rows[1]["f0"],
          shot(TRACK,"Sharp rewind to Miller Hall time",(.75,-1.27,1.55),(.23,2.15,1.68),40,
               (1.00,-1.89,1.61),(.29,2.31,1.65)),"Rewind")
    set_line(2,
        lounge(OTS,"KC finds his wrapper",(2.37,-1.81,1.62),(1.06,.63,1.20),44,
               (2.29,-1.73,1.67),(1.21,.53,1.17)),
        lounge(ECU,"The honey bun is gone",(1.06,-1.69,1.82),(1.68,-.31,.944),64,
               (1.02,-1.56,1.77),(1.65,-.31,.944)))
    set_line(3,
        subject("Wayne",OTS,"Wayne deadpans into the bite",51,-28,3.14,1.55,1.255),
        subject("Wayne",ECU,"Gang. The last bite is gone.",78,-4,2.87,1.55,1.437))
    set_line(4,
        close_prop("iron","Mir",TRACK,"Mir puts the waffle iron on display",39,
                   lpos((-2.87,-1.54,1.27)),lpos((-2.63,-1.37,1.35)),.59,local=(0,0,.13)))
    set_line(5,
        subject("Mir",OTS,"Mir explains the dorm iron",48,18,2.90,1.61,1.30),
        close_prop("iron","Mir",ECU,"Pennies and hot copper windings",61,
                   lpos((-2.71,-1.53,1.42)),lpos((-2.76,-1.32,1.46)),.21,local=(0,0,.12)),
        subject("Mir",TRACK,"Point-four seconds",38,26,2.79,1.44,1.16),
        subject("Michael",ECU,"Michael pushes his glasses up",77,9,2.82,1.63,1.41))
    set_line(6,
        subject("Michael",OTS,"Michael reads the riot act",49,-21,2.78,1.68,1.30),
        lounge(ECU,"Michael has a rule for everything",(-.32,-1.71,1.68),(-.47,.85,1.37),75,
               (-.41,-1.74,1.70),(-.48,.92,1.40)),
        lounge(OTS,"KC grabs his keys",(2.54,-1.75,1.87),(1.24,.08,1.17),45,
               (2.44,-1.70,1.82),(1.24,.06,1.15)))
    set_line(7,
        lounge(TRACK,"Four RAs walk through the open hall doors",(2.17,-1.83,1.86),(2.52,2.65,1.19),26,
               (2.34,-1.01,1.93),(2.54,3.73,1.17)))
    set_line(8,
        shot(WIDE,"After hours in the Oakridge kitchen",(-3.92,-1.78,1.61),(-2.31,1.20,1.47),30,
             (-3.74,-1.64,1.65),(-2.31,1.25,1.51)),
        shot(TRACK,"Mir sets the iron on stainless steel",(-4.14,1.28,1.83),(-2.53,.86,1.22),40,
             (-4.13,1.24,1.82),(-2.49,.98,1.20)),
        shot(ECU,"The connector seats in the Lab Four outlet",(-4.24,-.37,1.64),(-3.28,1.28,1.30),58,
             (-4.20,-.42,1.65),(-3.32,1.36,1.33)))
    start,finish=b["surge"],rows[8]["f0"]
    place(start,start+24,
          shot(TRACK,"Green lightning races along the conduit",(-3.53,-.33,1.50),(-3.11,1.53,1.65),38,
               (-3.73,-.72,1.79),(-1.59,1.58,2.38)),"Surge")
    place(start+24,finish,
          shot(WIDE,"The chef rises as the doors seal",(.85,-1.62,1.09),(.28,2.35,1.38),30,
               (1.01,-1.38,1.14),(.26,2.48,1.72)),"Arrival")
    set_line(9,
        subject("Barnaby",ECU,"Who dares wake Chef Barnaby?",77,-5,4.48,2.43,1.92,heavy=True),
        shot(OTS,"His spatula slams into the counter",(1.85,-.58,1.72),(.59,1.75,1.55),45,
             (1.71,-.51,1.71),(.53,1.71,1.45)),
        shot(WIDE,"Cooking for their lives",(.82,-2.61,1.14),(.28,2.18,1.54),30,
             (.82,-2.48,1.10),(.25,2.19,1.59)),
        shot(TRACK,"The kitchen has one way out",(2.34,-1.47,1.70),(2.72,3.65,1.43),36,
             (2.10,-1.49,1.82),(2.73,3.57,1.53)))
    set_line(10,
        shot(WIDE,"Mir stomps beside the scorched waffle iron",(-4.05,-2.18,.63),(-2.62,.24,.78),31,
             (-3.99,-2.04,.70),(-2.65,.41,.92)),
        subject("Mir",ECU,"The warranty is gone",73,14,2.75,1.62,1.40))
    set_line(11,
        subject("Michael",OTS,"Michael roasts Mir's engineering",50,-2,2.30,1.55,1.30),
        shot(ECU,"Mir and Michael lock into a stare",(-2.34,-3.43,1.70),(-2.36,.18,1.35),39,
             (-2.39,-3.26,1.66),(-2.36,.18,1.37)))
    set_line(12,
        subject("Wayne",OTS,"Wayne remembers the midnight shift",48,-37,2.86,1.64,1.28),
        shot(TRACK,"The original seventy-four midnight menu",(1.97,2.24,2.24),MENU,41,
             (1.76,2.33,2.20),(MENU[0],MENU[1]-.08,MENU[2]-.020)),
        subject("Wayne",ECU,"Real secret-menu seasoning",76,-14,2.80,1.62,1.42))
    place(b["silence"],rows[12]["f0"],
          shot(OTS,"A beat while KC spots the top rack",(-.22,-2.33,1.72),(-.54,-.30,1.35),63,
               (-.17,-2.28,1.73),(-.55,-.33,1.34)),"Pause")
    set_line(13,
        shot(TRACK,"KC pours into the working commercial press",(-2.89,2.15,1.94),(-1.54,.72,1.19),32,
             (-2.78,2.14,1.94),(-1.51,.74,1.20)),
        shot(ECU,"The cinnamon sugar goes in",(-.01,-.03,2.22),(-1.20,1.03,1.32),59,
             (-.17,-.13,2.24),(-1.13,1.02,1.31)))
    start,finish=rows[12]["f1"],rows[13]["f0"]
    place(start,b["plate_land"]+1,
          shot(TRACK,"Ding. The golden waffle slides onto the plate",(.48,.10,2.40),(-1.15,1.12,1.10),39,
               (.59,.12,2.15),(-.50,1.29,1.16)),"Waffle")
    place(b["plate_land"]+1,finish,
          shot(OTS,"Barnaby takes one bite",(1.19,-.28,1.90),(-.13,1.84,1.62),46,
               (1.24,-.22,1.99),(.16,2.03,1.91)),"Taste")
    set_line(14,
        subject("Barnaby",ECU,"Just like nineteen seventy-four",77,-13,4.12,2.31,1.97,heavy=True),
        shot(WIDE,"The chef vanishes and green fire goes out",(-.72,-2.24,1.48),(1.45,2.94,1.65),29,
             (-.60,-2.18,1.54),(1.63,3.08,1.61)))
    set_line(15,
        shot(OTS,"Mr. M strolls past the open service doors",(3.12,1.20,1.66),(2.07,4.77,1.42),48,
             (3.08,1.38,1.66),(2.19,4.79,1.36)),
        shot(ECU,"Mr. M sips the empty white mug",(3.36,2.61,1.73),(2.61,4.80,1.43),63,
             (3.93,2.59,1.68),(3.31,4.88,1.45)),
        shot(TRACK,"Mr. M walks out of the doorway",(2.85,2.16,1.62),(3.36,4.85,1.24),39,
             (2.54,2.80,1.64),(2.29,4.75,1.31)))
    place(rows[14]["f1"],rows[15]["f0"],
          shot(OTS,"The gang waits for the other shoe to drop",(.35,-2.90,1.64),(-1.31,-.19,1.22),45,
               (.38,-2.89,1.67),(-1.35,-.04,1.26)),"Silence")
    set_line(16,
        shot(WIDE,"Dean Vance storms in through the service entrance",(2.25,.37,.62),(2.92,4.06,1.59),31,
             (2.32,.53,.67),(2.89,3.65,1.52)),
        shot(OTS,"The scorched iron gives them away",(-3.44,-.13,1.78),(-.17,1.89,1.40),39,
             (-3.60,-.26,1.84),(-.03,1.99,1.41)),
        subject("Dean",ECU,"You're all fired",78,-33,3.44,1.73,1.58,heavy=True))
    black=coverage.shot(b["black"],end,"BLACK","Hard cut to black",(0,-54,0),(0,-55,0),40)
    plane("Black after the final sentence",coll("Black frame"),32,37,(0,-55,0),
          mat("Absolute black",(0.,0.,0.),rough=1.))
    scene.camera=current
    return coverage.shots
