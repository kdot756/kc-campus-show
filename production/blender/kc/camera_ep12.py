"""Vertical shot coverage with one marker-bound camera for each cut."""

import math

import bpy
from mathutils import Euler, Vector

from . import anim as A, motion_ep09 as M
from .acting_ep12 import DRONE_HOVER, evaluated
from .util import coll, emit_mat, plane

WIDE, OTS, ECU, TRACK = "LOW_ANGLE_WIDE", "OTS_DIALOGUE", "ECU_FACE_REACTION", "DYNAMIC_TRACKING"
NAMES = {WIDE:"CAM_WIDE", OTS:"CAM_OTS", ECU:"CAM_ECU", TRACK:"CAM_TRACK", "BLACK":"CAM_BLACK"}


class Coverage:
    def __init__(self,scene,beats=None,*,shakes=None):
        self.scene=scene
        self.collection=coll("05 Marker-bound cameras")
        self.shakes=shakes if shakes is not None else [
            (14,.026),(beats["shovel_land"],.035),(beats["launch"],.043),(beats["dome_slam"],.079),
            (beats["desk_slam"],.045),(beats["icicle_break"]+12,.030),(beats["dean_point"],.034),
            (beats["book_release"],.041),(beats["receiver_hit"],.067),(beats["book_catch"],.040),
            (beats["shovel_slap"]-3,.043)]
        self.shots=[]

    def shot(self,start,end,preset,context,pos,target,lens,*,to=None,aim=None,last_lens=None,track=None):
        if start>=end or (self.shots and self.shots[-1]["f1"]!=start):
            raise ValueError(f"Non-contiguous coverage at {start} ({context}).")
        if self.shots and self.shots[-1]["style"]==preset:
            raise ValueError(f"Two consecutive {preset} presets at {context}.")
        index=len(self.shots)+1
        data=bpy.data.cameras.new(f"Miller Hall lens {index:02d}")
        data.sensor_fit="VERTICAL"
        data.sensor_height=36
        data.clip_start=.055
        data.clip_end=187
        cam=bpy.data.objects.new(f"{NAMES[preset]}_{index:02d} · {context}",data)
        self.collection.objects.link(cam)
        a,b=Vector(pos),Vector(pos if to is None else to)
        c,d=Vector(target),Vector(target if aim is None else aim)
        last_lens=lens if last_lens is None else last_lens
        prior=Euler((math.pi*.5,0,0))
        sweep=range(start,end,2)
        for f in sorted(set((*sweep,end-1))):
            t=(f-start)/max(1,end-start-1)
            eased=M.ease(t)
            p,q=(a.lerp(b,eased),c.lerp(d,eased)) if track is None else track(f,t)
            p,q=Vector(p),Vector(q)
            roll=(q-p).to_track_quat("-Z","Y").to_euler("XYZ",prior)
            prior=roll.copy()
            A.key(cam,"location",f,p,"LINEAR")
            A.key(cam,"rotation_euler",f,roll,"LINEAR")
            if f in (start,end-1):
                A.key(data,"lens",f,lens+(last_lens-lens)*eased,"LINEAR")
        for f,amplitude,*duration in self.shakes:
            if not start <= f < end:
                continue
            for i,curve in enumerate(A.fcurves(cam)):
                if curve.data_path not in ("location","rotation_euler"):
                    continue
                scale = amplitude if curve.data_path=="location" else amplitude*.49
                modifier=curve.modifiers.new("NOISE")
                modifier.blend_type="ADD"
                modifier.scale=1.25
                modifier.strength=scale*(1.0 if curve.array_index!=1 else .46)
                modifier.phase=f+i*9.13
                modifier.use_restricted_range=True
                modifier.frame_start=f
                modifier.frame_end=min(end-1,f+(duration[0] if duration else 6))
                modifier.blend_out=min(5.,max(0.,modifier.frame_end-f-1))
        marker=self.scene.timeline_markers.new(f"{context} · {preset}",frame=start)
        marker.camera=cam
        self.shots.append(dict(f0=start,f1=end,style=preset,context=context,camera=cam.name))
        return cam


def build(scene,cast,line,rows,beats,end,drone,book,cup,code):
    cam=Coverage(scene,beats)

    def bounds(n,count):
        row=rows[n-1]
        first,stop=row["f0"],row["f1"]
        slices=[first+round((stop-first)*i/count) for i in range(count+1)]
        if not all(45<=b-a<=75 for a,b in zip(slices,slices[1:])):
            raise ValueError(f"Coverage for {row['id']} is outside the requested shot cadence.")
        return slices

    def follow(who,offset,focus,*,offset1=None,focus1=None):
        def track(f,t):
            p=Vector(A.cur(cast[who]["Root"],"location",f))
            return p+Vector(offset).lerp(Vector(offset1 or offset),M.ease(t)), p+Vector(focus).lerp(Vector(focus1 or focus),M.ease(t))
        return track

    def moving(first,stop,preset,name,lens,f):
        cam.shot(first,stop,preset,name,(0,0,0),(0,1,0),lens,track=f)

    a,m,b=bounds(1,2)
    first_cam=cam.shot(a,m,WIDE,"L01 · Buried stairs reveal the dome",(-2.26,-5.32,.61),(0,4.38,.78),35,
                       to=(-6.04,-10.54,2.32),aim=(0,5.69,3.84),last_lens=30)
    moving(m,b,TRACK,"L01b · Mir runs from the receiver",37,
           follow("Mir",(-.98,-3.45,1.23),(.26,.37,1.43),offset1=(-.85,-3.32,1.23)))
    a,m,b=bounds(2,2)
    cam.shot(a,m,OTS,"L02 · Before the dome",(.47,.28,1.73),(.039,4.89,1.43),36,
             to=(.58,.53,1.68),aim=(.14,4.86,1.46))
    cam.shot(m,b,ECU,"L02b · KC and the shovel handle",(-.18,3.02,2.51),(-1.13,4.73,1.78),61,
             to=(-.21,3.08,2.46),last_lens=64)
    a,b=bounds(3,1)
    cam.shot(a,b,OTS,"L03 · Throw the spare shovel",(2.77,2.14,2.57),(-.32,4.89,1.31),40,
             to=(2.62,2.43,2.31),aim=(.65,4.83,1.18),last_lens=33)

    a,m,b=bounds(4,2)
    cam.shot(a,m,WIDE,"L04 · Mir shows off the heat drone",(-1.52,1.85,1.19),(.47,4.78,1.55),35,
             to=(-1.39,1.99,1.20),aim=(.48,4.79,1.61))

    def launch(f,t):
        p=Vector((1.43,1.65,1.34))
        placement=Vector((.80,4.81,1.78))
        launch_frame=beats["launch"]
        u=M.ease(min(1.,max(0.,(f-launch_frame+2)/23)))
        new=Vector(A.cur(drone,"location",f)) if f>=launch_frame else placement
        return p+Vector((.35*u,-.45*u,.83*u)),placement.lerp(new,u)

    moving(m,b,TRACK,"L04b · Button press and lift-off",37,launch)
    a,m,b=bounds(5,2)
    cam.shot(a,m,ECU,"L05 · Michael clocks the violation",(.91,3.45,2.07),(2.39,4.86,1.94),70,
             to=(1.01,3.53,2.04),last_lens=73)
    def residence_code(f,t):
        book_eye=evaluated(scene,code,f).translation
        face=Vector((2.39,4.86,1.94))
        p=Vector((.59,2.91,2.35)).lerp(Vector((.76,2.98,2.41)),M.ease(t))
        return p,book_eye.lerp(face,.51)
    moving(m,b,OTS,"L05b · The blue RA Code book",44,residence_code)
    a,m,b=bounds(6,2)
    cam.shot(a,m,WIDE,"L06 · Mir points at the sky",(-1.75,1.51,1.19),(.44,4.80,1.96),37,
             to=(-1.52,1.39,1.27),aim=(.46,4.52,2.48))
    cam.shot(m,b,TRACK,"L06b · Receiver locks onto the old grid",(3.88,-.11,3.23),DRONE_HOVER,56,
             to=(4.89,-1.72,3.42),aim=(0.,4.47,5.26),last_lens=36)
    cam.shot(b,line(7),WIDE,"Impact · Dome hits Miller Hall",(-8.16,-12.61,2.87),(0,5.04,3.34),31,
             to=(-8.22,-12.64,2.91),aim=(0,5.09,3.52))

    a,m,n,b=bounds(7,3)
    moving(a,m,ECU,"L07 · Chloe interrupts Mir",60,follow("Chloe",(-1.93,-.91,1.55),(0,0,1.23)))
    cam.shot(m,n,OTS,"L07b · Mir freezes",(2.77,7.15,2.02),(.21,7.62,1.75),56,
             to=(2.53,7.13,2.07),aim=(.22,7.62,1.77))
    def latte(f,t):
        center=evaluated(scene,cup,f) @ Vector((0,-.031,.13))
        reaction=Vector((1.93,7.98,1.90))
        return Vector((.41,6.70,2.07)).lerp(Vector((.51,6.79,2.10)),M.ease(t)),center.lerp(reaction,.48)
    moving(n,b,TRACK,"L07c · A frozen latte in her hand",41,latte)
    a,m,b=bounds(8,2)
    cam.shot(a,m,ECU,"L08 · Robotic salute and panic sweat",(2.09,7.07,2.10),(.21,7.62,1.81),62,
             to=(1.95,7.08,2.13),last_lens=65)
    cam.shot(m,b,TRACK,"L08b · Chloe clears the frame",(-.21,6.13,2.01),(1.57,7.79,1.61),46,
             to=(-.06,6.21,1.99),aim=(1.26,7.89,1.63))
    a,m,b=bounds(9,2)
    cam.shot(a,m,OTS,"L09 · KC calls Mir out",(1.36,7.04,2.09),(-2.32,7.76,1.75),51,
             to=(1.23,7.02,2.12))
    cam.shot(m,b,WIDE,"L09b · KC hits the check-in desk",(-.37,7.43,1.62),(-2.35,8.18,1.59),37,
             to=(-.46,7.51,1.67))
    a,m,n,b=bounds(10,3)
    moving(a,m,TRACK,"L10 · Mir backs up with the smoking remote",42,
           follow("Mir",(1.81,.86,1.78),(0,.13,1.14),offset1=(1.69,.88,1.71)))
    moving(m,n,ECU,"L10b · Smoldering controller and Mir's reaction",63,
           follow("Mir",(1.36,1.46,1.61),(.0,.20,1.05),focus1=(0,.06,1.26)))
    cam.shot(n,b,OTS,"L10c · Fogged doors stop Mir",(-1.30,8.54,1.97),(.36,6.43,1.61),49,
             to=(-1.24,8.46,1.93))
    a,b=bounds(11,1)
    moving(a,b,TRACK,"L11 · Wayne enters in flip-flops",38,
           follow("Wayne",(-1.11,-2.87,1.03),(.01,0,.90),offset1=(-1.41,-2.62,.80),focus1=(0,0,.79)))
    a,m,b=bounds(12,2)
    cam.shot(a,m,OTS,"L12 · The 1974 Blizzard Dome",(-2.15,7.58,2.12),(2.28,9.41,1.78),53,
             to=(-1.89,7.54,2.11))
    cam.shot(m,b,WIDE,"L12b · Wayne gestures at the snow-packed doors",(4.06,9.88,1.52),(1.80,8.51,1.49),37,
             to=(4.19,9.65,1.61),aim=(1.83,8.31,1.48))
    a,m,b=bounds(13,2)
    cam.shot(a,m,ECU,"L13 · KC cuts the lore",(.38,8.00,2.07),(-1.52,7.47,1.83),71,
             to=(.25,8.01,2.11),last_lens=76)
    cam.shot(m,b,TRACK,"L13b · Icicle breaks above KC",(.23,7.29,2.14),(-1.23,8.94,2.43),41,
             to=(.19,7.37,2.11),aim=(-1.18,9.65,2.52))
    a,m,b=bounds(14,2)
    cam.shot(a,m,ECU,"L14 · The bowling ball solution",(1.04,7.58,2.10),(2.29,9.40,1.83),67,
             to=(1.13,7.62,2.09),last_lens=69)
    cam.shot(m,b,OTS,"L14b · Wayne sips his coffee",(-.20,8.03,2.16),(2.29,9.39,1.72),55,
             to=(-.07,8.07,2.10))
    a,m,b=bounds(15,2)
    cam.shot(a,m,WIDE,"L15 · Dean Vance from the corridor",(1.22,7.63,1.02),(-.34,10.51,1.75),37,
             to=(1.29,7.36,1.18),aim=(-.38,9.13,1.87))
    def dean_close(f,t):
        face=evaluated(scene,cast["Dean"]["Head"],f) @ Vector((0,-.16,.185))
        pos=Vector((-1.39,6.89,2.02)).lerp(Vector((-1.34,6.94,2.04)),M.ease(t))
        return pos,face+Vector((.02,0,-.052))
    moving(m,b,ECU,"L15b · You boys are fired",61,dean_close)
    a,b=bounds(16,1)
    cam.shot(a,b,OTS,"L16 · Business Law through the doors",(.57,7.13,2.04),(-1.73,8.12,1.54),38,
             to=(.68,8.14,2.19),aim=(-.38,6.51,1.83),last_lens=37)

    def impact(f,t):
        if f<beats["receiver_hit"]:
            pos=(2.42-root_time(t),1.35,3.53+1.87*M.ease(min(1,t*1.82)))
            obj=Vector(A.cur(book,"location",f))
            p=obj.lerp(Vector(DRONE_HOVER),M.ease(min(1,.28+t)))
            return Vector(pos),p
        u=M.ease((f-beats["receiver_hit"])/(line(17)-beats["receiver_hit"]))
        return Vector((2.12,1.35,5.38)).lerp(Vector((4.62,-2.8,4.88)),u),Vector(DRONE_HOVER).lerp(Vector((0,5.6,4.47)),u)

    def root_time(t):
        return .30*M.ease(min(1,t*1.82))

    moving(b,line(17),TRACK,"Climax · Textbook hits the receiver",36,impact)
    a,m,b=bounds(17,2)
    cam.shot(a,m,WIDE,"L17 · Sunny steps and a clean catch",(-4.39,-.28,1.63),(-.21,4.96,1.81),36,
             to=(-4.12,.21,1.70),aim=(-.36,4.94,1.72))
    cam.shot(m,b,TRACK,"L17b · KC catches Mir's reaction",(.20,.98,1.99),(-.15,4.93,1.59),36,
             to=(.18,1.13,1.95),aim=(-.08,4.95,1.58))
    a,m,b=bounds(18,2)
    cam.shot(a,m,OTS,"L18 · Dean checks his watch",(-1.31,3.59,1.94),(-.06,5.99,1.83),49,
             to=(-1.18,3.65,1.91),aim=(-.04,6.01,1.89))
    cam.shot(m,b,WIDE,"L18b · Dean heads into the lobby",(2.19,1.93,1.43),(.09,5.55,1.66),37,
             to=(2.27,1.99,1.49),aim=(.12,5.88,1.73))
    a,b=bounds(19,1)
    cam.shot(a,b,ECU,"L19 · The shovel comes back",(-.04,1.24,1.78),(.01,4.92,1.67),35,
             to=(.05,1.33,1.79),aim=(.06,4.95,1.66),last_lens=37)
    black=coll("Blackout")
    plane("Acoustic cut to black",black,9,9,(0,-98,1),emit_mat("Matte black blackout",(0,0,0),1))
    cam.shot(b,end,"BLACK","Button · Hard cut to black",(0,-101,1),(0,-98,1),46)
    scene.camera=first_cam
    return cam.shots
