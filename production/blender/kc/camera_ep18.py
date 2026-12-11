"""Motivated portrait coverage on the locked speech and action frames."""
import math

import bpy
from mathutils import Vector

from . import anim as A
from .effects_ep18 import camera_art
from .props_ep18 import world
from .sets_ep18 import TV
from .util import coll


LINES = (
    (("BURN_WIDE","Caldie"),("BURN_SWEEP","Caldie"),("BURN_MEDIUM","Caldie")),
    (("LOUNGE_WIDE","KC"),("OTS","KC")),
    (("OTS","Michael"),("CANDY","Wayne")),
    (("CANDY_CLOSE","Wayne"),),
    (("DOOR","Caldie"),("REACTION","Mir")),
    (("MID","KC"),("OVER_TABLE","Caldie")),
    (("GAME_SCREEN","TV"),("MID","Caldie"),("CLOSE","Wayne")),
    (("CLOSE","Caldie"),),
    (("CLOSE","Caldie"),),
    (("EYES","Caldie"),),
    (("OTS","Michael"),("DIVE","Michael"),("CHAOS_WIDE","Caldie")),
    (("MID","Mir"),("OTS","Mir")),
    (("CLOSE","KC"),("PAD","KC")),
    (("CHARGER","Caldie"),),
    (("CANDY_CLOSE","Wayne"),("GROUP_LOOK","Wayne")),
)


def partition(start,last,number):
    return [start + (last-start)*n//number for n in range(number+1)]


def schedule(plan):
    b=plan["beats"]
    lines=plan["lines"]
    finish=lambda n:lines[n-1]["f1"]
    g=lambda n:lines[n]["f0"] if n<len(lines) else b["black"]
    # Silent pieces have separately marked action landings, reveals, and gameplay results.
    silent = {
        1: [(finish(1),"REWIND","Caldie")],
        2: [(finish(2),"GAME_SCREEN","TV")],
        4: [(finish(4),"DOOR_HOLD","Caldie")],
        5: [(finish(5),"ENTER_TRACK","Caldie"),(finish(5)+70,"ENTRY_WIDE","Caldie"),
            (b["switch_set"]-20,"CHARGER","Caldie"),(b["phone_plug"]+18,"MID","Caldie")],
        6: [(finish(6),"OVER_TABLE","Caldie"),(b["can_one"]-2,"CAN_RISE","Caldie"),
            (b["can_one_sip"]-7,"SIP","Caldie"),(b["mir_scoot"]+3,"SCOOT","Mir"),
            (b["can_two"]-3,"CAN_RISE","Caldie"),(b["can_two_sip"]-6,"SIP_SIDE","Caldie"),
            (b["can_two_down"]-5,"OVER_TABLE","Caldie"),(b["switch_take"]-8,"CHARGER","Caldie"),(b["switch_take"]+16,"SIT_TRACK","Caldie"),(b["sit"]+7,"MID","Caldie")],
        7: [(finish(7),"GAME_SCREEN","TV"),(b["wayne_ko"]+11,"MID","Wayne"),
            (b["round_mir"]+18,"PAD","Mir"),(b["mir_ko"]-26,"GAME_SCREEN","TV"),
            (b["mir_ko"]+14,"REACTION","Mir"),(b["round_michael"]+8,"MID","Michael"),
            (b["michael_ko"]-32,"GAME_SCREEN","TV"),(b["michael_ko"]+12,"CLOSE","Caldie")],
        8: [(finish(8),"PAD","KC"),(b["first_hit"]-24,"GAME_SCREEN","TV"),
            (b["first_hit"]+19,"REACTION","Caldie"),(b["first_game"]-2,"GAME_SCORE","TV"),
            (b["first_game"]+40,"MID","KC")],
        9: [(finish(9),"GAME_SCREEN","TV"),(b["rematch"]+45,"PAD","Caldie"),
            (b["rematch"]+91,"OTS","KC"),(b["second_hit"]-24,"GAME_SCREEN","TV"),
            (b["rematch_ko"]+8,"MID","Caldie")],
        10: [(finish(10),"STEAM","Caldie"),(b["ignite"]-1,"BURN_WIDE","Caldie"),
             (b["lift"]+24,"TABLE_LIFT","Table"),(b["ceiling"]-30,"BURN_MEDIUM","Caldie"),
             (b["ceiling"]+26,"CHAOS_WIDE","Caldie"),(g(10)-62,"REACTION","Michael")],
        11: [(finish(11),"DIVE","Michael"),(b["shelter"]+17,"BURN_SWEEP","Caldie")],
        12: [(finish(12),"SMACK_PAIR","Mir")],
        13: [(finish(13),"GAME_SCORE","TV"),(b["walkoff"]+32,"CLOSE","KC"),
             (b["final_game"]-16,"GAME_SCORE","TV"),(b["silence"],"DROP_WIDE","Caldie")],
        14: [(finish(14),"HALL_TRACK","Caldie"),(b["exit_open"]+9,"EXIT","Caldie"),
             (b["exit_clear"],"DOOR_TAIL","Caldie")],
        15: [(finish(15),"GROUP_LOOK","Wayne")],
    }
    jobs=[]
    for index,(row,coverage) in enumerate(zip(lines,LINES),start=1):
        start,stop=row["f0"],row["f1"]
        cuts=partition(start,stop,max(1,math.ceil((stop-start)/75)))
        if index==11 and len(cuts)==4:
            cuts[2]=min(stop-45,max(cuts[2],b["cushion_pass"]+4))
        for i,(a,z) in enumerate(zip(cuts,cuts[1:])):
            preset,person=coverage[min(i,len(coverage)-1)]
            jobs.append((a,z,preset,person,row["id"]))
        if index not in silent:
            continue
        cuts=[v for v in silent[index] if v[0]<g(index)]
        for (a,preset,person),(z,_,_) in zip(cuts, cuts[1:]+[(g(index),None,None)]):
            if z>a:
                jobs.append((a,z,preset,person,""))
    jobs.append((b["black"],plan["end"],"BLACK","", ""))
    return jobs


def front(scene, actor, frame, distance, angle, height, down):
    root = world(scene,actor["Root"],frame)
    head = world(scene,actor["Head"],frame) @ Vector((0,-.04,.20))
    yaw = root.to_euler().z+math.radians(angle)
    subject=head+Vector((0,0,down))
    d=Vector((math.sin(yaw),-math.cos(yaw),height))
    pos=subject+d*distance
    pos.x=min(5.00,max(-5.00,pos.x))
    pos.y=min(3.40,max(-2.77,pos.y))
    return pos,subject


def aim(scene, actors, room, f, preset, person, alternate=0):
    active=actors.get(person)
    d=(1 if not alternate else -1)
    if preset in ("BURN_WIDE","REWIND"):
        return ((.43,-2.63,1.07),(.61,.81,1.99),29)
    if preset=="BURN_SWEEP":
        return ((-1.63,-1.46,1.17),(.68,.97,1.99),32)
    if preset=="BURN_MEDIUM":
        root=world(scene,actors["Caldie"]["Root"],f).translation
        return ((root.x+.78,-1.73,1.28),(root.x,root.y,root.z+1.08),39)
    if preset in ("CHAOS_WIDE","DROP_WIDE"):
        return ((4.47,-2.16,2.40),(-.35,1.24,1.08 if preset=="DROP_WIDE" else 1.54),27)
    if preset=="TABLE_LIFT":
        table=world(scene,room["table"],f).translation
        return ((-3.38,-2.66,2.94),(table.x,table.y,table.z+.42),29)
    if preset=="LOUNGE_WIDE":
        return ((-4.66,-2.55,2.24),(-.34,1.36,.94),27)
    if preset=="ENTRY_WIDE":
        return ((-1.18,-1.22,2.08),(2.28,1.55,1.09),30)
    if preset in ("DOOR","DOOR_HOLD","DOOR_TAIL","EXIT"):
        if preset=="EXIT":
            return ((2.35,2.01,1.77),(3.84,3.85,1.35),38)
        return ((3.43,1.45,1.53),(3.83,3.97,1.38),42 if preset=="DOOR" else 36)
    if preset in ("ENTER_TRACK","HALL_TRACK","SIT_TRACK"):
        mark=world(scene,active["Root"],f).translation
        if preset=="HALL_TRACK":
            return ((2.06,.16,1.73),(mark.x,mark.y,mark.z+.91),36)
        return ((mark.x-1.52,max(-.28,mark.y-2.55),1.65),
                (mark.x,mark.y,mark.z+.91),35)
    if preset in ("GAME_SCREEN","GAME_SCORE"):
        pos=(.14,.87,1.74) if preset=="GAME_SCREEN" else (.12,-2.43,1.53)
        return pos,(TV[0],TV[1],TV[2]),27 if preset=="GAME_SCREEN" else 7.5
    if preset=="CHARGER":
        root=world(scene,actors["Caldie"]["Root"],f).translation
        return ((2.32,3.38,1.57),(root.x*.55+2.98*.45,root.y*.45+1.88*.55,max(.94,root.z+1.02)),32)
    if preset in ("OVER_TABLE","CAN_RISE"):
        z=.73 if preset=="CAN_RISE" else .91
        return ((.42,-1.71,1.45),(1.44,-.105,z),49 if preset=="CAN_RISE" else 32)
    if preset=="SCOOT":
        return ((-.23,-1.77,1.03),(-.05,1.48,.92),34)
    if preset=="SMACK_PAIR":
        return ((-2.74,-1.10,1.80),(-1.21,.81,1.44),41)
    if preset=="DIVE":
        root=world(scene,actors["Michael"]["Root"],f).translation
        return ((-2.49,-.10,1.86),(root.x,root.y,root.z+.94),38)
    if preset=="GROUP_LOOK":
        return ((3.85,-2.42,1.74),(.08,1.03,1.03),27)
    if preset=="BLACK":
        return ((0,0,2.20),(0,1.,2.20),35)
    if preset=="PAD":
        names={"KC":"KC blue graphite game controller","Mir":"Mir brass game controller",
               "Caldie":"Caldie's violet and mint handheld"}
        prop=world(scene,bpy.data.objects[names[person]],f).translation
        root=world(scene,active["Root"],f)
        heading=root.to_euler().z+.22
        pos=prop+Vector((1.48*math.sin(heading),-1.48*math.cos(heading),.66))
        return pos,prop+Vector((0,0,.044)),57
    if preset in ("CANDY","CANDY_CLOSE"):
        pos,face=front(scene,active,f,2.48,14 if not alternate else -19,.073,-.16)
        bag=world(scene,bpy.data.objects["Michael's neon sour gummy worms"],f).translation
        tgt=face.lerp(bag,.31 if preset=="CANDY" else .24)
        return pos,tgt,47 if preset=="CANDY" else 52
    specs={
        "CANDY":(2.58,21,.185,-.44,56),
        "CANDY_CLOSE":(2.19,22,.192,-.29,61),
        "SIP":(2.24,59,.145,-.09,50),
        "SIP_SIDE":(2.31,68,.159,-.11,50),
        "MID":(2.62,-14,.078,-.30,49),
        "OTS":(2.68,25,.08,-.29,53),
        "REACTION":(2.31,-16,.089,-.14,62),
        "CLOSE":(2.22,11,.066,-.15,67),
        "EYES":(1.91,-7,.038,.014,71),
        "STEAM":(2.27,-19,.039,.068,59),
        "PAD":(2.27,13,.471,-.66,60),
    }
    distance,offset,elev,down,lens=specs[preset]
    return (*front(scene,active,f,distance,offset*d,elev,down),lens)


def build(scene,actors,room,plan):
    col=coll("10 Locked camera cuts")
    jobs=schedule(plan)
    previous=None
    records=[]
    for n,(first,last,preset,person,line) in enumerate(jobs,1):
        alternate=previous==preset
        data=bpy.data.cameras.new(f"EP18 {n:02d} {preset}")
        data.sensor_width=36
        data.clip_start=.065
        data.clip_end=80
        cam=bpy.data.objects.new(data.name,data)
        col.objects.link(cam)
        # Camera tracks the actor's full motion on the walking and dive paths.
        if preset in ("ENTER_TRACK","HALL_TRACK","SIT_TRACK","DIVE","BURN_MEDIUM"):
            p0,t0,lens=aim(scene,actors,room,first,preset,person,alternate)
            p1,t1,_=aim(scene,actors,room,last-1,preset,person,alternate)
            operator=A.Camera(cam)
            operator.shot(first,last,p0,t0,lens,p1,t1,lens,subject=person)
        else:
            p0,t0,lens=aim(scene,actors,room,(first+last-1)//2,preset,person,alternate)
            p1=Vector(p0).lerp(Vector(t0),.022 if preset not in ("REWIND","BLACK","GAME_SCREEN") else 0.)
            operator=A.Camera(cam)
            operator.shot(first,last,p0,t0,lens,p1,t0,lens,subject=person)
        if preset=="REWIND":
            camera_art(scene,cam,plan,rewind=True)
        if preset=="BLACK":
            camera_art(scene,cam,plan,black=True)
        for event in ("ignite","first_hit","second_hit","cushion_pass","smack","furniture_home"):
            f=plan["beats"][event]
            if first<=f<last-4:
                operator.shake(f,min(f+6,last-1),amp=.042 if event=="ignite" else .025,seed=f)
        marker=scene.timeline_markers.new(f"{n:02d}  {line or 'Action'}  {preset.replace('_',' ').title()}",
                                          frame=first)
        marker.camera=cam
        records.append(dict(f0=first,f1=last,preset=preset+("_REVERSE" if alternate else ""),
                            subject=person,line=line,camera=cam.name))
        previous=preset
    scene.camera=bpy.data.objects[records[0]["camera"]]
    return records
