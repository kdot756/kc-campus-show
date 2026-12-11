"""Scene coverage sized for the vertical frame and bound to the locked lines."""
import math

from mathutils import Vector

from . import anim as A, motion_ep09 as motion
from .camera_ep12 import Coverage, ECU, OTS, TRACK, WIDE
from .sets_ep15 import LX, PLANTER, PORCH_X, TABLE, WRAPPER
from .util import coll, mat, plane


def build(scene, actors, props, rows, b, end):
    cover = Coverage(scene, shakes=[
        (5,.034,6),(b["curb"],.050,6),(b["pulse"],.081,6),
        (b["stomp"],.036,5),(b["smash"],.090,6),(b["point"],.029,5),
    ])
    first_camera = None

    def angle(style, name, position, target, lens, *, to=None, aim=None):
        return dict(preset=style,context=name,pos=position,target=target,lens=lens,to=to,aim=aim)

    def inside(style,name,position,target,lens,*,to=None,aim=None):
        def here(p):
            return (LX+p[0],p[1],p[2]) if p is not None else None
        return angle(style,name,here(position),here(target),lens,to=here(to),aim=here(aim))

    def follow(who,style,name,offset,target,lens,*,move=None,stop_at=None):
        root=actors[who]["Root"]
        origin,focus=Vector(offset),Vector(target)
        destination=Vector(move or offset)

        def track(frame, phase):
            pos=Vector(A.cur(root,"location",frame))
            if stop_at is not None:
                pos.x=min(pos.x,stop_at)
            return pos+origin.lerp(destination,motion.ease(phase)),pos+focus
        shot=angle(style,name,(0,0,0),(0,1,0),lens)
        shot["track"]=track
        return shot

    def pan_to_lounge_door(frame, phase):
        travel=Vector(A.cur(actors["Wayne"]["Root"],"location",frame))
        doorway=Vector((LX+3.09,3.51,1.24))
        settle=motion.ease(min(1.,max(0.,(frame-b["lounge_run"]-25)/19)))
        position=Vector((LX+1.76,-1.62,1.61)).lerp(
            Vector((LX+2.82,-1.08,1.67)),motion.ease(phase))
        target=(travel+Vector((.23,.25,1.03))).lerp(doorway,settle)
        return position,target

    def snatch_closeup(frame, phase):
        scene.frame_set(frame)
        center=props["chip"].root.matrix_world.translation
        position=Vector((LX+1.91,.055,1.16)).lerp(
            Vector((LX+1.65,.18,1.13)),motion.ease(phase))
        offset=position-center
        if offset.length<1.18:
            position=center+offset.normalized()*1.18
        target=center+Vector((.02,.06,-.075))
        return position,target

    def pitch_reveal(frame, phase):
        mir=Vector(A.cur(actors["Mir"]["Root"],"location",frame))
        position=mir+Vector((.37,-2.14,1.58)).lerp(Vector((.50,-2.34,1.63)),motion.ease(phase))
        target=mir+Vector((-.04,-.12,1.25))
        if frame>=b["chip_reveal"]:
            scene.frame_set(frame)
            weight=.46*motion.ease(min(1.,(frame-b["chip_reveal"]+1)/10))
            target=target.lerp(props["chip"].root.matrix_world.translation,weight)
        return position,target

    def insert(key,style,name,offset,lens,*,focus=(0,0,0)):
        prop=props[key].root

        def track(frame,phase):
            scene.frame_set(frame)
            center=prop.matrix_world.translation.copy()
            slide=Vector((.11*motion.ease(phase),0,-.035*phase))
            return center+Vector(offset)+slide,center+Vector(focus)
        shot=angle(style,name,(0,0,0),(0,1,0),lens)
        shot["track"]=track
        return shot

    def add(start,stop,shot,tag):
        nonlocal first_camera
        spec={**shot,"context":f"{tag} · {shot['context']}"}
        camera=cover.shot(start,stop,**spec)
        if first_camera is None:
            first_camera=camera

    def line(number,*shots,cuts=None):
        row=rows[number-1]
        a,z=row["f0"],row["f1"]
        marks=[a,*cuts,z] if cuts is not None else [
            a+round((z-a)*i/len(shots)) for i in range(len(shots)+1)]
        lengths=[c-d for d,c in zip(marks,marks[1:])]
        minimum=9 if cuts is not None else 45 if len(shots)>1 else 1
        if len(lengths)!=len(shots) or any(not minimum<=length<=75 for length in lengths):
            raise ValueError(f"Camera cadence {row['id']}: {lengths}")
        for i,shot in enumerate(shots):
            add(marks[i],marks[i+1],shot,row["id"]+(f".{i+1}" if len(shots)>1 else ""))

    def gap(number, *choices):
        a,z=rows[number-1]["f1"],rows[number]["f0"]
        for stop,shot in choices:
            add(a,z if stop is None else stop,shot,f"After L{number:02d}")
            a=z if stop is None else stop
        if a!=z:
            raise ValueError("Scripted action gap has no last shot.")

    line(1,
         follow("Wayne",WIDE,"Five-person chase outside Miller Hall",(4.56,-3.64,1.03),(-1.43,.54,1.09),26,
                move=(4.28,-3.58,1.16)),
         follow("Wayne",TRACK,"One-second wide gives way to Wayne's profile",(.67,-3.18,1.20),
                (-.47,.10,1.03),36,move=(.77,-3.79,1.38)),
         follow("Wayne",OTS,"Purple eyes close the gap",(3.80,-4.54,1.62),(-1.90,.59,1.21),29,
                move=(3.52,-4.42,1.57)),cuts=(31,92))
    gap(1,(None,follow("Wayne",WIDE,"Hold the cold-open freeze before the rewind",(4.42,-3.69,1.16),(-1.53,.52,1.12),27)))
    line(2,
         inside(OTS,"KC spots the empty sandwich wrapper",(-2.42,-1.86,1.83),(-1.20,.20,1.04),40,
                to=(-2.26,-1.89,1.77),aim=(-.72,.27,.94)),
         inside(TRACK,"Wayne is holding the sandwich beside the couch",(.88,-1.52,1.45),(1.43,1.13,1.16),46,
                to=(.88,-1.47,1.46),aim=(1.49,1.15,1.24)))
    line(3,
         follow("Wayne",ECU,"Wayne takes a bite",(-.41,-2.67,1.57),(.15,-.13,1.31),55,move=(-.36,-2.64,1.57)),
         insert("phone",OTS,"The bio-class photo on his phone",(-.39,-1.00,.46),49,focus=(0,0,.04)),
         follow("Wayne",ECU,"Wayne sells his story",(-.74,-2.18,1.58),(.025,-.07,1.37),68))
    line(4,
         follow("KC",TRACK,"KC points toward the stairwell",(1.59,-2.09,1.55),(0,0,1.18),46,
                move=(1.47,-2.19,1.56)),
         inside(ECU,"Michael adjusts his glasses",(-1.63,-.88,1.56),(-2.24,1.43,1.35),63,
                to=(-1.55,-.84,1.56),aim=(-2.23,1.42,1.38)))
    line(5,
         follow("Michael",OTS,"Michael calls out Wayne",(.92,-2.16,1.61),(0,-.09,1.34),54),
         inside(TRACK,"Michael turns his question to Mir",(-3.75,.31,1.70),(-1.11,1.33,1.36),35,
                to=(-3.65,.46,1.64),aim=(-.65,1.34,1.39)),
         follow("Mir",ECU,"Mir freezes at the phone photo",(.51,-2.04,1.56),(.015,-.11,1.39),66,
                move=(.44,-1.94,1.56)))
    line(6,
         follow("Mir",TRACK,"Mir wipes his temple",(.30,-2.20,1.60),(0,-.10,1.34),54),
         follow("Mir",ECU,"Mir defends himself before turning to Michael",(-.77,-1.90,1.55),
                (0,-.06,1.38),65,move=(-.86,-1.84,1.56)),
         inside(OTS,"Over Mir's shoulder to Michael",(.42,.92,1.52),(-2.21,1.37,1.29),43,
                to=(.44,.84,1.55),aim=(-2.18,1.37,1.31)),
         follow("Michael",ECU,"Michael takes the Urkle jab in three-quarter view",(1.97,-1.17,1.58),
                (.02,-.07,1.30),51,move=(1.82,-1.24,1.57)),
         {**angle(OTS,"Mir gets back to his pitch and pulls the chip",(0,0,0),(0,1,0),46),
          "track":pitch_reveal},
         cuts=(b["nickname"]-27,b["nickname"]-9,b["nickname"],b["nickname"]+27))
    line(7,
         insert("chip",TRACK,"Purple arcs around the homemade chip",(-.52,-1.49,.53),53,focus=(-.008,0,.05)),
         follow("Mir",ECU,"Mir explains his shortcut",(-.41,-2.21,1.53),(0,-.10,1.34),62),
         inside(OTS,"KC watches the board flatly",(-.71,-2.38,1.61),(-1.97,-.63,1.34),55,
                to=(-.77,-2.35,1.64),aim=(-1.98,-.63,1.33)),
         inside(WIDE,"The room watches Mir make his pitch",(-.48,-3.96,1.77),(-.59,1.18,1.17),34,
                to=(-.40,-3.88,1.76),aim=(-.53,1.14,1.20)),
         inside(TRACK,"Mir puts the chip on the table",(.32,-1.34,1.98),(.23,.84,1.05),53,
                to=(.40,-1.28,1.88),aim=(.42,.83,.77)))
    line(8,
         inside(OTS,"KC goes for the chip across the table",(.43,-1.18,1.72),(.15,.98,1.14),40,
                to=(.55,-1.13,1.69),aim=(.61,.91,.93)),
         {**angle(ECU,"Low dolly beside Wayne's shoulder catches the snatch",(0,0,0),(0,1,0),42),
          "track":snatch_closeup},
         {**angle(TRACK,"Pan with Wayne and hold the open lounge doorway",(0,0,0),(0,1,0),33),
          "track":pan_to_lounge_door},
         cuts=(b["snatch"]-12,b["snatch"]+12))
    line(9,
         follow("Wayne",OTS,"Wayne clips the board to his blue lanyard",(1.46,-2.41,1.53),(.015,-.15,1.17),51,
                move=(1.25,-2.19,1.54)),
         follow("Wayne",TRACK,"A low angle follows the can tipping over the lanyard",(.48,-2.06,1.26),
                (0,-.09,1.02),47,move=(.38,-1.98,1.31)),
         insert("chip",ECU,"Soda hits the chip and the receiver glints",(.25,-.98,.28),49,
                focus=(.02,0,-.082)),
         cuts=(rows[8]["f0"]+45,b["spill"]))
    gap(9,(None,angle(TRACK,"The purple pulse expands past the curb",(-3.28,-3.75,.81),(-4.70,1.23,.98),34,
                     to=(-2.77,-3.55,1.08),aim=(-5.84,1.14,1.20))))
    line(10,
         angle(WIDE,"Four heart-eyed students lock onto Wayne",(-3.17,-4.86,1.30),(-7.75,.81,1.21),24,
               to=(-3.24,-4.65,1.38),aim=(-7.79,.89,1.22)),
         follow("Wayne",ECU,"Wayne realizes they are sprinting",(2.07,-2.39,1.51),(-.15,-.01,1.40),57,
                move=(2.06,-2.52,1.45)),
         follow("Wayne",TRACK,"Track Wayne accelerating past the steps",(.63,-3.02,1.27),
                (-.48,.08,1.06),38,move=(.62,-3.75,1.34)),
         cuts=(rows[9]["f0"]+30,b["charge"]))
    line(11,
         follow("Wayne",OTS,"Side profile carries Wayne and the front of the chase",(.47,-3.75,1.30),
                (-.81,.10,1.10),32,move=(.44,-4.41,1.43),stop_at=9.10),
         follow("Wayne",TRACK,"Hold the quad until the last admirer clears right",(-3.78,-3.72,1.43),
                (-.48,.30,1.09),28,move=(-1.79,-3.72,1.42),stop_at=7.20),
         cuts=(rows[10]["f0"]+31,))
    line(12,
         angle(WIDE,"Mr. M steps past the Miller Hall entrance",(PORCH_X+.13,-.27,1.16),(PORCH_X,4.29,1.49),33,
               to=(PORCH_X+.16,-.08,1.18),aim=(PORCH_X,3.76,1.48)),
         follow("MrM",ECU,"Mr. M sips from his empty mug",(-.37,-2.30,1.69),(0,-.11,1.35),64),
         angle(OTS,"Mr. M jokes while the RAs watch",(-.54,-.51,1.48),(PORCH_X+.34,2.85,1.63),37,
               to=(-.47,-.34,1.46),aim=(PORCH_X+.36,2.90,1.63)),
         follow("MrM",TRACK,"Track meet or dating service?",(.72,-2.41,1.57),(-.02,-.08,1.34),57))
    line(13,
         follow("MrM",ECU,"The warning and salute",(-.59,-2.26,1.65),(.03,-.12,1.40),62),
         angle(TRACK,"From the low porch edge, Mr. M clears the doorway",(PORCH_X-.60,.51,1.21),
               (PORCH_X-.19,4.10,1.39),30,to=(PORCH_X-.63,1.00,1.24),aim=(PORCH_X-.20,4.63,1.52)),
         cuts=(b["mr_walk"],))
    line(14,
         angle(WIDE,"Mir stomps on the brick path",(-2.18,-1.79,.69),(-1.16,1.54,.91),34,
               to=(-2.04,-1.71,.79),aim=(-1.13,1.55,1.00)),
         follow("Mir",ECU,"His frequency stabilizer is ruined",(-.61,-2.30,1.62),(.02,-.10,1.38),66))
    line(15,
         follow("Michael",OTS,"Michael roasts Mir and his circuit board",(-.77,-2.57,1.62),
                (.02,-.11,1.33),53),
         angle(ECU,"Mir and Michael lock into a stare",(-.36,-2.48,1.58),(-.37,1.57,1.40),36,
               to=(-.36,-2.45,1.60),aim=(-.37,1.58,1.40)),
         follow("KC",TRACK,"KC sprints past the argument with the textbook",(1.22,-2.63,1.52),(0,-.07,1.13),33,
                move=(1.37,-2.56,1.48)))
    gap(15,(None,insert("law",OTS,"A half-second to see the Business Law book",(-.40,-1.69,.66),48,focus=(0,0,.04))))
    line(16,
         follow("Wayne",TRACK,"KC intercepts Wayne mid-sprint",(-1.80,-3.42,1.49),(-.37,-.10,1.18),32,
                move=(-.80,-3.27,1.43)),
         angle(WIDE,"High angle shows the textbook coming down on the lanyard",(3.30,-.50,3.03),
               (3.64,.80,1.05),41,to=(3.43,-.39,2.85),aim=(3.64,.74,1.09)),
         cuts=(b["smash"]-12,))
    gap(16,
        (b["realize"],angle(ECU,"Elbow-level hit and a held beat on the breaking board",(4.24,-.90,1.18),
                            (3.72,.84,1.08),43,to=(4.21,-.86,1.17),aim=(3.68,.83,1.03))),
        (None,angle(WIDE,"The pulse dies and the four students walk away",(3.32,-4.27,1.73),(7.27,.78,1.15),
                    25,to=(3.58,-4.16,1.84),aim=(7.46,.33,1.12))))
    line(17,
         follow("Dean",TRACK,"Dean Vance storms onto his quad",(-1.26,-2.67,1.19),(-.03,-.10,1.37),37),
         angle(OTS,"Broken electronics at Dean Vance's feet",(2.61,-2.62,1.54),(3.53,.58,.38),45,
               to=(2.70,-2.52,1.54),aim=(3.80,.44,.69)),
         follow("Dean",ECU,"You're all fired!",(-1.49,-2.40,1.78),(.01,-.08,1.53),69))
    gap(17,(None,angle(WIDE,"A quiet beat at the brick planter",(PLANTER[0]+.24,-.07,1.34),
                       (PLANTER[0]+.25,3.33,.99),33)))
    line(18,angle(ECU,"Wayne peeks over the planter", (PLANTER[0]+.40,1.35,1.49),
                  (PLANTER[0]+.25,3.43,1.09),56,to=(PLANTER[0]+.32,1.42,1.50),aim=(PLANTER[0]+.24,3.46,1.17)))
    cover.shot(b["black"],end,"BLACK","Final cut to black",(0,-50,0),(0,-51,0),40)
    plane("Final cut to black surface",coll("Final black frame"),32,32,(0,-51,0),
          mat("Absolute black",(0,0,0),rough=1.),rot=(math.pi/2,0,0))
    scene.camera=first_camera
    return cover.shots
