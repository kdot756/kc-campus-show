"""Vertical coverage of the diamond, dorm and dugout with cuts at each line end."""
from mathutils import Vector

from . import anim as A, motion_ep09 as M
from .acting_ep12 import evaluated
from .camera_ep12 import ECU, OTS, TRACK, WIDE, Coverage
from .props_ep16 import SWEET_SPOT
from .sets_ep16 import BATTER, PLATE, SCORE_Y
from .util import coll, emit_mat, plane


def build(scene,cast,prop,rows,b,drives,end):
    cam=Coverage(scene,shakes=[(d[4],.032,5) for d in drives]+[
        (b["clipboard"],.019,5),(b["bite"],.015,4),(b["dap"],.019,4),
        (b["whistle"],.017,5),(b["snap"],.043,6)])
    bat=prop["bat"].root
    ball=prop["ball"].root

    def line(i):
        return rows[i-1]["f0"]

    def cuts(i,count):
        row=rows[i-1]
        a,z=row["f0"],row["f1"]
        return tuple(a+round((z-a)*n/count) for n in range(count+1))

    def moving(a,z,style,description,lens,camera):
        return cam.shot(a,z,style,description,(0,0,0),(0,1,0),lens,track=camera)

    def follow(who,offset,focus,*,other_offset=None,other_focus=None):
        def track(f,t):
            progress=M.ease(t)
            root=Vector(A.cur(cast[who]["Root"],"location",f))
            return (root+Vector(offset).lerp(Vector(other_offset or offset),progress),
                    root+Vector(focus).lerp(Vector(other_focus or focus),progress))
        return track

    def close_bat(offset,tip=.72):
        def track(f,t):
            center=evaluated(scene,bat,f) @ Vector((0,0,tip))
            return center+Vector(offset),center-Vector((0,0,.10))
        return track

    def drive_cam(index,offset,first_aim):
        start,pitch,outside,turn,hit,homer=drives[index]
        def track(f,t):
            q=Vector(first_aim)
            p=Vector(offset)
            v=evaluated(scene,ball,f).translation
            if f<=hit:
                # Hold the batter and the outside edge together as the pitch changes direction.
                mix=.21+.27*M.ease(max(0,min(1,(f-outside+8)/9)))
                q=q.lerp(v,mix)
                p.x+=.24*M.ease(t)
            else:
                climb=M.ease((f-hit)/(homer-hit+1))
                q=q.lerp(v,.42+.53*climb)
                p+=Vector((.28*climb,-.26*climb,.34*climb))
            return p,q
        return track

    first=cam.shot(1,49,WIDE,"L01 - The outside pitch",(2.29,-4.72,1.49),(-.36,3.73,1.47),35,
                   to=(2.53,-4.38,1.52),aim=(-.16,3.20,1.43))
    moving(49,94,TRACK,"L01.2 - The curve into Michael's swing",42,
           drive_cam(0,(2.75,.62,1.52),(-.27,.38,.94)))
    def homer_cam(f,t):
        v=evaluated(scene,ball,f).translation
        old=Vector((-.27,-1.97,2.64))
        p=old.lerp(Vector((-.67,.84,3.2)),M.ease(t))
        return p,v.lerp(Vector((0,SCORE_Y,3.62)),.30)
    moving(94,149,OTS,"L01.3 - The ball clears the scoreboard",51,homer_cam)
    cam.shot(149,line(2),TRACK,"Rewind - Back into the batter's box",(2.31,-2.04,1.88),(-.16,.65,1.16),35,
             to=(1.78,-2.26,1.89),aim=(-.38,.45,1.27))

    a,c,d,z=cuts(2,3)
    cam.shot(a,c,OTS,"L02 - Coach opens the lineup",(-9.08,2.31,1.70),(-6.74,3.50,1.14),49,
             to=(-8.93,2.34,1.72),aim=(-6.73,3.46,1.19))
    cam.shot(c,d,ECU,"L02.2 - The roster warning",(-8.75,2.76,1.60),(-6.78,3.44,1.35),51,
             to=(-8.67,2.79,1.62))
    cam.shot(d,z,WIDE,"L02.3 - Coach marches out and Michael sits",(-7.86,-1.35,1.81),(-6.95,3.60,.98),34,
             to=(-7.38,-1.57,1.92),aim=(-6.89,3.75,.92))
    cam.shot(z,line(3),ECU,"Beat - Michael looks down at his cleats",(-7.70,2.25,1.32),(-8.08,3.97,1.19),56)

    a,z=cuts(3,1)
    cam.shot(a,b["empty_plate"]-1,OTS,"L03 - Mir asks Wayne about his slice",(34.67,-1.72,1.77),
             (33.29,1.45,1.19),43,to=(34.49,-1.63,1.75))
    cam.shot(b["empty_plate"]-1,b["pizza_reveal"],ECU,"L03.2 - The empty plate",(32.42,.34,1.76),
             PLATE,53,to=(32.47,.45,1.70),aim=(32.88,1.02,.845))
    cam.shot(b["pizza_reveal"],z,WIDE,"L03.3 - Wayne is caught in the doorway",(37.03,-.13,1.39),
             (37.39,2.36,1.08),37,to=(37.07,-.03,1.43))
    a,z=cuts(4,1)
    cam.shot(a,z,ECU,"L04 - Wayne takes a bite and calls Michael Urkle",(37.03,.42,1.57),
             (37.37,2.33,1.40),50,to=(37.11,.50,1.55))
    cam.shot(z,line(5),TRACK,"Beat - Wayne clears the Miller Hall door",(37.26,.77,1.70),
             (37.35,3.06,1.12),36,to=(37.24,.91,1.71),aim=(37.37,4.08,1.09))

    a,c,d,z=cuts(5,3)
    cam.shot(a,c,OTS,"L05 - Michael asks Mir for help",(33.27,2.52,1.72),
             (34.53,.48,1.34),42,to=(33.28,2.47,1.71))
    cam.shot(c,d,ECU,"L05.2 - Michael lowers his glasses",(32.73,1.49,1.48),
             (34.53,.48,1.43),46,to=(32.87,1.49,1.48))
    cam.shot(d,z,WIDE,"L05.3 - Mir knows exactly what to build",(34.46,-1.66,1.47),
             (33.70,1.05,1.12),34,to=(34.30,-1.66,1.48))
    a,z=cuts(6,1)
    cam.shot(a,b["rig_begin"],OTS,"L06 - Mir calls Michael Urkle",(34.48,-.53,1.75),
             (33.22,1.81,1.40),45,to=(34.28,-.49,1.73))
    moving(b["rig_begin"],z,ECU,"L06.2 - The cap comes off",54,close_bat((-.34,-.69,.82),1.013))

    a,c,d,e,g,z=cuts(7,5)
    cam.shot(a,c,WIDE,"L07 - Mir's improvised parts on the dorm desk",(31.91,-.63,1.64),
             (33.09,1.46,1.01),38,to=(32.03,-.56,1.71))
    moving(c,d,TRACK,"L07.2 - Electronics from the junk drawer",54,close_bat((-.13,-.68,.80),.69))
    cam.shot(d,e,OTS,"L07.3 - KC watches from his desk chair",(30.83,-.63,1.55),
             (33.14,1.56,1.14),38,to=(31.07,-.82,1.61))
    moving(e,g,ECU,"L07.4 - The cyan ring lights up",60,close_bat((-.29,-.80,.78),.79))
    cam.shot(g,z,TRACK,"L07.5 - Mir passes the humming bat to Michael",(32.94,-.15,1.63),
             (33.84,1.80,1.33),35,to=(33.55,-.19,1.57),aim=(34.18,1.88,1.22))
    a,c,z=cuts(8,2)
    cam.shot(a,c,ECU,"L08 - KC clocks the contradiction",(32.53,.70,1.50),
             (31.23,-.06,1.23),53,to=(32.42,.69,1.50))
    cam.shot(c,b["laugh"]-2,OTS,"L08.2 - The bat hums in Michael's hand",(32.55,.98,1.62),
             (34.43,1.44,1.23),42,to=(32.68,.93,1.59),aim=(34.54,1.46,1.26))

    cam.shot(b["laugh"]-2,z,ECU,"L08.3 - KC cannot keep a straight face",(32.49,1.28,1.54),
             (31.23,-.09,1.26),47,to=(32.42,1.19,1.54))
    for index,style,offset,aim in (
        (1,TRACK,(3.00,.32,1.47),(-.22,.24,.98)),
        (2,WIDE,(-2.86,-2.79,1.63),(-.40,.80,.91)),
        (3,TRACK,(2.46,-.74,1.50),(-.31,.39,.93)),
    ):
        a=drives[index][0]
        z=drives[index+1][0] if index<3 else line(10)
        moving(a,z,style,"L09"+("" if index==1 else f".{index}")+f" - Drive {index} clears the wall",
               37,drive_cam(index,offset,aim))

    a,c,z=cuts(10,2)
    cam.shot(a,c,WIDE,"L10 - Terry gives Michael a dap",(-6.54,-2.28,1.57),
             (-6.37,.95,1.09),36,to=(-6.44,-2.13,1.64),aim=(-6.25,.86,1.11))
    cam.shot(c,z,ECU,"L10.2 - Terry calls Wayne Wallie",(-7.51,-.52,1.63),
             (-5.54,.89,1.43),55,to=(-7.39,-.50,1.69))
    a,c,d,z=cuts(11,3)
    cam.shot(a,c,OTS,"L11 - Michael corrects Terry",(-5.07,-.26,1.71),(-6.76,.98,1.40),57,
             to=(-5.22,-.32,1.69))
    cam.shot(c,d,WIDE,"L11.2 - Terry jogs clear with his helmet",(-7.27,3.16,2.23),
             (-4.30,.09,1.10),32,to=(-6.77,2.95,2.13),aim=(-3.28,-.08,1.09))
    cam.shot(d,z,ECU,"L11.3 - The bat pulled Michael's arms",(-4.88,-.60,1.51),
             (-6.78,.99,1.29),61,to=(-5.05,-.47,1.52))
    a,z=cuts(12,1)
    cam.shot(a,z,OTS,"L12 - Mir calls Michael Urkle over the rail",(-6.48,.37,1.80),
             (-6.30,2.56,1.43),50,to=(-6.24,.51,1.84))
    a,c,z=cuts(13,2)
    cam.shot(a,c,ECU,"L13 - Michael roasts Mir",(-5.97,2.95,1.68),(-6.76,1.02,1.46),57,
             to=(-5.95,2.84,1.66))
    cam.shot(c,z,OTS,"L13.2 - The deadpan stare across the rail",(-8.77,-1.25,1.66),
             (-6.54,1.80,1.42),39,to=(-8.72,-1.16,1.67))
    cam.shot(z,line(14),ECU,"Beat - Michael makes up his mind",(-5.85,2.80,1.61),
             (-6.80,1.04,1.42),64)

    a,z=cuts(14,1)
    moving(a,z,TRACK,"L14 - Michael walks the bat to Coach",40,
           follow("Michael",(.79,-2.53,1.47),(.12,.19,1.14),
                  other_offset=(.22,-2.75,1.65),other_focus=(.50,.21,1.28)))
    a,c,d,z=cuts(15,3)
    cam.shot(a,c,OTS,"L15 - Michael confesses",(-2.88,1.78,1.93),(-4.38,.82,1.45),49,
             to=(-2.92,1.73,1.91))
    moving(c,d,ECU,"L15.2 - Coach inspects the pulsing bat",49,close_bat((.43,-1.64,.93),.61))
    cam.shot(d,z,OTS,"L15.3 - Coach listens and nods",(-4.92,-.42,1.88),(-3.21,.88,1.42),51,
             to=(-4.80,-.38,1.86))
    a,c,d,e,z=cuts(16,4)
    cam.shot(a,c,WIDE,"L16 - Coach gives Michael another chance",(-4.64,-3.00,1.44),
             (-3.94,.86,1.19),33,to=(-4.56,-2.96,1.47))
    cam.shot(c,d,ECU,"L16.2 - The price of another at-bat",(-4.95,-.19,1.61),
             (-3.20,.86,1.44),57,to=(-4.74,-.14,1.64))
    cam.shot(d,e,OTS,"L16.3 - Coach lifts the whistle",(-4.47,-1.17,1.74),
             (-3.20,.88,1.25),52,to=(-4.39,-1.20,1.75))
    moving(e,z,TRACK,"L16.4 - Michael sprints the baseline",37,
           follow("Michael",(-.42,-3.10,1.15),(.27,.10,1.09),
                  other_offset=(-.02,-3.40,1.30),other_focus=(.36,.15,1.13)))
    cam.shot(z,line(17),WIDE,"Beat - The sprint clears the plate",(1.45,-4.83,1.83),
             (4.22,-.18,1.38),42,to=(1.62,-4.66,1.82),aim=(4.25,-.15,1.37))

    a,z=cuts(17,1)
    cam.shot(a,b["scraps"]+7,ECU,"L17 - The bat snaps on Coach's knee",(-5.12,-1.30,1.61),
             (-3.52,.55,.82),40,to=(-4.88,-1.20,1.51),aim=(-3.46,.62,.69))
    mid=b["scraps"]+50
    cam.shot(b["scraps"]+7,mid,OTS,"L17.2 - Mir spots his ruined magnetron",(-5.43,1.10,1.81),
             (-6.28,2.56,1.42),56,to=(-5.52,1.08,1.80))
    cam.shot(mid,z,ECU,"L17.3 - The toothbrush motor is vintage",(-6.87,.93,1.65),
             (-6.26,2.53,1.43),61,to=(-6.85,1.02,1.66))
    cam.shot(z,b["black"],WIDE,"Button - KC laughs behind the fence",(-8.22,-.12,1.57),
             (-8.46,2.79,1.36),51,to=(-8.37,-.11,1.64))
    plane("Episode-end black",coll("Blackout"),9,9,(0,-98,1),emit_mat("Black frame",(0,0,0),1))
    cam.shot(b["black"],end,"BLACK","Button - Cut to black",(0,-101,1),(0,-98,1),46)
    scene.camera=first
    return cam.shots