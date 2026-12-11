"""Camera markers for the frame-locked Laundry Portal cut."""

from mathutils import Vector

from . import anim as A, motion_ep09 as M
from .acting_ep12 import evaluated
from .camera_ep12 import Coverage, ECU, OTS, TRACK, WIDE
from .sets_ep13 import VALVE
from .util import coll, emit_mat, plane


def build(scene,actors,line,rows,B,end,props):
    cam=Coverage(scene,shakes=[
        (B["cold_burst"],.071,6),(B["basket_drop"],.035,5),(B["clamp"],.027,4),
        (B["button"],.032,4),(B["portal_blast"],.079,6),(B["chair_yank"],.034,5),
        (B["pull"],.027,4),(B["dean_point"],.047,4),(B["tool_release"],.034,5),
        (B["valve_hit"],.081,6),(B["bundle"]-3,.047,4)])

    def bounds(n,count):
        row=rows[n-1]
        a,b=row["f0"],row["f1"]
        marks=[a+round((b-a)*i/count) for i in range(count+1)]
        assert all(45<=v-u<=75 for u,v in zip(marks,marks[1:])),row["id"]
        return marks

    def moving(a,b,preset,name,lens,track):
        cam.shot(a,b,preset,name,(0,0,0),(0,1,0),lens,track=track)

    def follow(name,offset,focus,*,to=None,aim=None):
        p=Vector(offset); q=Vector(focus)
        def track(f,t):
            root=Vector(A.cur(actors[name]["Root"],"location",f))
            eased=M.ease(t)
            return root+p.lerp(Vector(to or offset),eased),root+q.lerp(Vector(aim or focus),eased)
        return track

    def portrait(name,first,last,down=.027):
        head=actors[name]["Head"]
        def track(f,t):
            target=evaluated(scene,head,f)@Vector((0.,-.172,.191))
            return Vector(first).lerp(Vector(last),M.ease(t)),target+Vector((0,0,-down))
        return track

    def close_prop(name,actor,first,last,weight):
        obj=props[name]
        def track(f,t):
            hand=evaluated(scene,obj,f).translation
            face=actors[actor]["Head"].matrix_world @ Vector((0.,-.162,.175))
            return Vector(first).lerp(Vector(last),M.ease(t)),hand.lerp(face,weight)
        return track

    a,m,b=bounds(1,2)
    def cold(f,t):
        whip=M.ease(min(1.,max(0.,(f-5)/25)))
        pos=Vector((-2.23,4.15,.262)).lerp(Vector((-1.85,4.17,.31)),M.ease(t))
        target=Vector((-2.16,5.62,.853)).lerp(Vector((-1.016,5.56,1.047)),whip)
        return pos,target
    first=cam.shot(a,m,WIDE,"L01 · Washer Four breaks open",(0,0,0),(0,1,0),28,track=cold)
    cam.shot(m,b,TRACK,"L01b · Mir clings to the table as baskets fly",(1.77,1.83,1.55),(.49,4.44,1.27),37,
             to=(1.44,1.82,1.63),aim=(.22,4.52,1.30))
    a,m,b=bounds(2,2)
    cam.shot(a,m,OTS,"L02 · Sunday night in the laundry room",(-3.53,1.54,1.75),(.64,2.87,1.11),45,
             to=(-3.35,1.57,1.72),aim=(.66,3.04,1.09))
    moving(m,b,ECU,"L02b · Mir already has a jumper",75,
           portrait("Mir",(2.45,5.23,1.48),(2.33,5.14,1.44),.159))
    a,b=bounds(3,1)
    cam.shot(a,b,OTS,"L03 · The laundry basket hits the table",(1.73,4.90,1.84),(.96,2.85,1.19),50,
             to=(1.64,4.98,1.82),aim=(1.01,3.17,1.12))
    a,m,n,b=bounds(4,3)
    cam.shot(a,m,WIDE,"L04 · Mir works beside the 1974 pipe",(-1.72,4.22,.45),(.38,5.78,1.38),32,
             to=(-1.58,4.24,.48),aim=(.37,5.75,1.49))
    cam.shot(m,n,ECU,"L04b · Copper clamp engages",(-.71,4.40,1.68),(.27,6.20,1.352),78,
             to=(-.53,4.33,1.65),aim=(.27,6.254,1.368))
    cam.shot(n,b,TRACK,"L04c · Blue sparks spread across the row",(-2.56,3.90,1.24),(-.57,5.85,1.39),39,
             to=(-2.75,4.05,1.23),aim=(-.97,5.72,1.25))
    a,m,n,b=bounds(5,3)
    moving(a,m,ECU,"L05 · Michael pushes up his glasses",80,portrait("Michael",(-.99,5.13,1.68),(-1.14,5.13,1.72)))
    moving(m,n,OTS,"L05b · The blue RA Code book",50,
           close_prop("code","Michael",(-.83,4.64,1.85),(-.92,4.52,1.76),.40))
    moving(n,b,ECU,"L05c · Michael's eviction warning",76,
           portrait("Michael",(-.95,3.74,1.63),(-1.02,3.68,1.70)))
    a,m,b=bounds(6,2)
    cam.shot(a,m,WIDE,"L06 · Mir slams the start button",(-2.09,3.78,.431),(-.57,5.29,1.24),28,
             to=(-1.94,3.92,.38),aim=(-.68,5.55,1.24))
    cam.shot(m,b,TRACK,"L06b · The drum hits warp speed",(-2.47,4.19,.60),(-.99,5.62,.81),38,
             to=(-2.26,4.23,.56),aim=(-1.02,5.59,.759))
    cam.shot(b,line(7),WIDE,"Impact · The Spin Rift blasts open",(-1.85,3.75,.255),(-1.02,5.58,1.03),28,
             to=(-1.89,3.72,.27),aim=(-1.02,5.59,1.07))
    a,m,n,b=bounds(7,3)
    moving(a,m,ECU,"L07 · Maya asks Mir about the lab coat",75,portrait("Maya",(-.35,4.08,1.68),(-.19,4.11,1.72),.111))
    cam.shot(m,n,OTS,"L07b · Mir freezes when Maya speaks",(3.00,4.02,1.88),(-.41,4.74,1.28),50,
             to=(2.87,3.99,1.84),aim=(-.42,4.73,1.31))
    moving(n,b,ECU,"L07c · Vintage lab coat and detergent",75,
           close_prop("bottle","Maya",(-.35,4.06,1.77),(-.23,4.11,1.80),.53))
    a,m,n,b=bounds(8,3)
    cam.shot(a,m,TRACK,"L08 · The awkward double thumbs-up",(1.91,3.72,1.62),(-.29,4.68,1.22),37,
             to=(1.81,3.79,1.63),aim=(-.37,4.73,1.22))
    moving(m,n,ECU,"L08b · Mir blue-screens",85,portrait("Mir",(1.78,4.17,1.64),(1.70,4.22,1.66)))
    cam.shot(n,b,TRACK,"L08c · Maya walks clear",(.62,1.84,1.71),(2.44,4.60,1.12),37,
             to=(.69,1.97,1.69),aim=(2.39,4.59,1.16))
    a,m,b=bounds(9,2)
    cam.shot(a,m,OTS,"L09 · KC calls out the blue screen",(.29,4.64,1.65),(-1.22,3.22,1.29),50,
             to=(.13,4.60,1.71),aim=(-1.26,3.26,1.34))
    cam.shot(m,b,WIDE,"L09b · Washer Four pulls the chairs",(-3.92,2.85,.428),(-1.13,4.80,1.04),30,
             to=(-3.53,2.75,.47),aim=(-1.14,5.29,1.10))
    a,m,b=bounds(10,2)
    moving(a,m,TRACK,"L10 · Mir fights the fused cable",40,
           follow("Mir",(1.70,.50,1.59),(-.095,.15,1.11),to=(1.57,.47,1.51),aim=(-.103,.19,1.16)))
    moving(m,b,ECU,"L10b · The cable yanks back",77,
           portrait("Mir",(-.76,5.43,1.94),(-.72,5.41,1.97),.109))
    a,m,b=bounds(11,2)
    moving(a,m,OTS,"L11 · Wayne strolls past the laundry room",45,
           follow("Wayne",(-2.18,-1.09,1.53),(0,0,1.05),to=(-2.16,-1.07,1.49)))
    moving(m,b,TRACK,"L11b · Wayne eats cereal from a cup",38,
           close_prop("cup","Wayne",(4.86,2.10,1.72),(4.88,2.11,1.70),.65))
    a,m,n,b=bounds(12,3)
    cam.shot(a,m,OTS,"L12 · The Sub-Level Four Spin Rift",(4.29,2.072,1.86),(6.46,3.24,1.26),50,
             to=(4.34,2.11,1.81),aim=(6.45,3.24,1.30))
    cam.shot(m,n,WIDE,"L12b · Wayne points through the glowing doorway",(9.57,1.81,.496),(5.27,3.02,1.40),32,
             to=(9.42,1.84,.53),aim=(5.38,3.05,1.44))
    cam.shot(n,b,TRACK,"L12c · Lab washers tested zero gravity",(4.64,3.87,1.66),(6.48,3.24,1.287),40,
             to=(4.86,3.81,1.65),aim=(6.44,3.24,1.30))
    a,m,b=bounds(13,2)
    moving(a,m,ECU,"L13 · KC braces for the portal wind",80,
           portrait("KC",(.91,4.26,1.64),(.86,4.22,1.68),.081))
    cam.shot(m,b,TRACK,"L13b · Portal wind kicks the gold chain",(-1.01,4.19,1.63),(.27,2.46,1.13),39,
             to=(-.85,4.14,1.58),aim=(.26,2.49,1.14))
    a,m,b=bounds(14,2)
    moving(a,m,ECU,"L14 · Wayne knows the valve fix",79,portrait("Wayne",(.32,4.12,1.73),(.53,4.14,1.72),.080))
    moving(m,b,OTS,"L14b · Wayne shakes the cereal cup",50,
           close_prop("cup","Wayne",(.71,3.52,1.62),(.80,3.55,1.60),.58))
    a,m,b=bounds(15,2)
    moving(a,m,WIDE,"L15 · Dean Vance storms down the hall",30,
           follow("Dean",(-2.36,-.87,.42),(0,0,1.26),to=(-2.26,-.87,.44)))
    moving(m,b,ECU,"L15b · Dean Vance points at KC",78,
           portrait("Dean",(5.66,2.12,1.92),(5.74,2.12,1.93),.087))
    a,m,b=bounds(16,2)
    def pickup(f,t):
        prop=evaluated(scene,props["wrench"],f).translation
        head=actors["KC"]["Head"].matrix_world@Vector((0,-.12,.16))
        return Vector((4.77,2.60,1.82)).lerp(Vector((4.23,2.74,1.88)),M.ease(t)),prop.lerp(head,.52)
    moving(a,m,TRACK,"L16 · KC grabs the wrench and leaps",35,pickup)
    def throw(f,t):
        obj=evaluated(scene,props["wrench"],f).translation
        p=Vector((4.81,3.44,1.94)).lerp(Vector((4.22,3.22,2.04)),M.ease(t))
        target=obj.lerp(Vector((2.82,4.85,1.42)),.22 if f<B["tool_release"] else .06)
        return p,target
    moving(m,b,OTS,"L16b · KC hurls the wrench",50,throw)
    def climax(f,t):
        prop=evaluated(scene,props["wrench"],f).translation
        u=M.ease(max(0.,(f-B["valve_hit"]+1)/8))
        center=prop.lerp(Vector(VALVE),.46).lerp(Vector((-1.00,5.67,1.21)),u*.88)
        return Vector((1.63,4.41,2.11)).lerp(Vector((1.24,4.16,1.96)),u),center
    moving(b,line(17),TRACK,"Climax · Wrench hits the intake and the rift implodes",35,climax)
    a,b=bounds(17,1)
    cam.shot(a,b,WIDE,"L17 · Quiet washer and a folded stack",(-2.63,3.68,1.99),(-.74,5.33,1.02),32,
             to=(-2.28,3.81,2.03),aim=(-.26,4.72,1.04))
    a,m,b=bounds(18,2)
    cam.shot(a,m,OTS,"L18 · Dean checks the hallway clipboard",(4.91,3.75,1.91),(7.30,2.17,1.37),50,
             to=(4.98,3.78,1.90),aim=(7.29,2.05,1.43))
    cam.shot(m,b,WIDE,"L18b · Dean pivots toward the stairwell",(6.32,1.82,.68),(7.55,2.64,1.24),31,
             to=(6.57,1.83,.73),aim=(9.03,3.01,1.32))
    a,m,b=bounds(19,2)
    cam.shot(a,m,ECU,"L19 · Mir shows his dry shirt",(-1.60,.05,2.14),(2.91,3.24,1.26),80,
             to=(-1.53,.09,2.06),aim=(2.98,3.26,1.28))
    cam.shot(m,b,TRACK,"L19b · KC hands back the load",(2.63,.29,1.77),(2.68,3.34,1.19),38,
             to=(2.65,.36,1.73),aim=(2.80,3.31,1.17))
    blackout=coll("Blackout")
    plane("Punch-line cut to black",blackout,9,9,(0,-98,1),emit_mat("Matte black blackout",(0,0,0),1))
    cam.shot(b,end,"BLACK","Button · Hard cut to black",(0,-101,1),(0,-98,1),46)
    scene.camera=first
    return cam.shots

