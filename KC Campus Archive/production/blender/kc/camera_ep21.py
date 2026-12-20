"""Portrait coverage driven by the real line cuts and named episode beats."""
import math

from mathutils import Vector

from .camera_ep12 import Coverage, ECU, OTS, TRACK, WIDE
from .effects_ep21 import MID
from .sets_ep21 import SOCKET
from .util import coll, emit_mat, plane

FACE = Vector((0,-.075,.180))
V = Vector
# Portrait lens positions are kept on the inside of the four room walls.
STATIC = {
    "cold": ((2.63,-1.58,1.19),(2.88,2.05,1.78),27),
    "hide": ((.34,-1.96,1.04),(1.06,1.64,1.27),25),
    "boss": ((2.69,-.22,1.37),(3.16,2.60,2.15),33),
    "rewind": ((1.02,-2.75,2.00),(.85,1.01,1.23),22),
    "study": ((-.25,-2.74,1.92),(-.56,.80,1.27),27),
    "book": ((.03,-.95,2.04),(-.55,.67,1.08),43),
    "group": ((-.16,-2.92,1.68),(.05,1.11,1.26),22),
    "terry_wayne": ((1.18,-.71,1.45),(1.15,1.55,1.26),36),
    "wayne_phone": ((2.30,-.34,1.50),(1.67,1.49,1.36),45),
    "arrival": ((3.26,-.14,1.6),(3.79,3.47,1.43),32),
    "gadget": ((4.97,.04,1.69),(4.23,1.60,1.24),37),
    "warning": ((.17,-.87,1.68),(-.67,.86,1.67),45),
    "cross": ((1.41,-2.65,1.73),(2.08,1.31,1.40),21),
    "plug": ((4.91,.53,1.47),(4.99,1.43,1.04),31),
    "tornado": ((2.22,-1.27,1.09),(3.00,2.33,1.67),25),
    "stamp": ((2.72,.24,1.07),(3.65,2.04,1.60),25),
    "paper": ((4.42,-1.72,1.56),(3.56,-.44,1.44),37),
    "peek": ((2.60,4.02,1.53),(3.28,4.68,1.36),22),
    "breaker": ((3.15,5.07,1.66),(3.02,6.37,1.77),48),
    "hall": ((2.83,4.07,1.43),(4.09,4.96,1.40),27),
    "dean": ((4.12,3.91,1.63),(4.12,4.99,1.58),29),
    "ruling": ((.76,-2.60,1.40),(.08,.75,1.46),34),
    "slam": ((1.08,-1.04,1.97),(.28,-.15,.79),40),
    "kc_exit": ((3.69,-.69,1.69),(4.27,1.31,1.33),31),
    "handbook": ((-1.07,-1.24,1.44),(-2.03,.46,.95),37),
    "empty_box": ((2.13,-1.47,1.82),(.82,-.21,1.03),30),
    "pizza": ((1.50,-.46,1.38),(1.79,1.50,1.33),40),
    "reaction": ((.78,-2.18,1.65),(.89,1.02,1.28),23),
}


def build(scene,cast,rows,b,end):
    cut=Coverage(scene,shakes=[(b[name],amount,6) for name,amount in
        (("freeze",.031),("surge",.060),("born",.027),("stamp_hit",.067),("book_slam",.043),
         ("unplug",.044),("burst",.063))])
    rigs={
        1:[(WIDE,"cold"),(ECU,"boss"),(TRACK,"hide")],
        2:[(ECU,"KC"),(TRACK,"book")],
        3:[(OTS,"Michael"),(ECU,"Michael")],
        4:[(TRACK,"terry_wayne"),(OTS,"Terry")],
        5:[(ECU,"Wayne"),(OTS,"terry_wayne"),(TRACK,"wayne_phone")],
        6:[(WIDE,"arrival"),(TRACK,"Mir"),(ECU,"Mir"),(OTS,"gadget")],
        7:[(ECU,"warning"),(OTS,"gadget"),(TRACK,"warning")],
        8:[(WIDE,"cross"),(ECU,"plug")],
        9:[(WIDE,"tornado"),(ECU,"Michael")],
        10:[(ECU,"boss"),(TRACK,"stamp")],
        11:[(ECU,"paper")],
        12:[(OTS,"Wayne"),(ECU,"Wayne"),(WIDE,"tornado")],
        13:[(OTS,"peek"),(ECU,"MrM"),(TRACK,"MrM")],
        14:[(TRACK,"Dean"),(ECU,"dean"),(WIDE,"hall")],
        15:[(WIDE,"ruling"),(TRACK,"slam"),(OTS,"boss")],
        16:[(TRACK,"run")],
        17:[(OTS,"handbook"),(ECU,"Michael")],
        18:[(OTS,"empty_box")],
        19:[(ECU,"pizza"),(OTS,"wayne_phone")],
    }
    gaps={
        1:(WIDE,"rewind"),5:(OTS,"arrival"),6:(WIDE,"gadget"),8:(TRACK,"tornado"),
        9:(TRACK,"boss"),10:(WIDE,"stamp"),12:(ECU,"breaker"),13:(WIDE,"hall"),
        14:(OTS,"ruling"),15:(ECU,"boss"),16:(WIDE,"kc_exit"),17:(TRACK,"empty_box"),
        19:(TRACK,"reaction")
    }

    def lens_for(style):
        return {WIDE:24,OTS:37,ECU:51,TRACK:29}[style]

    def face_track(name,style,start,stop):
        def camera(f,t):
            scene.frame_set(f)
            head=cast[name]["Head"]
            q=head.matrix_world @ FACE
            if name=="Mir" and f < b["mir_at_wall"]+4:
                p=V((3.54,max(.21,q.y-2.27),1.55))
            elif name=="Dean":
                p=V((min(4.92,q.x+1.68),max(4.12,q.y-.55),1.55))
            elif name=="MrM":
                x=max(1.22,q.x+.30)
                tuck=min(1.,max(0.,(f-b["mrm_retreat"])/16))
                x=x*(1-tuck)+min(2.66,x)*tuck
                p=V((x,max(3.88+.43*tuck,q.y-1.28),1.55))
            else:
                drift = .27 if style == ECU else .56
                p=q+V((drift-t*.17,-(1.47 if style==ECU else 2.03),-.15 if style==ECU else -.09))
            q.z -= .09 if style==ECU else .26
            p.y=max(-3.08,min(6.20,p.y))
            return p,q
        return camera

    def running(f,t):
        scene.frame_set(f)
        k=cast["KC"]["Root"].matrix_world.translation
        move=max(0.,min(1.,(f-b["kc_wall"]+5)/21))
        p=V((min(4.51,k.x+.59),k.y-1.92,1.47+.08*move))
        q=V((k.x,k.y,1.18)).lerp(V((4.86,1.39,1.04)),move*.72)
        return p,q

    prev=None
    for row in rows:
        number=int(row["id"][1:])
        a,z=row["f0"],row["f1"]
        n=max(1,math.ceil((z-a)/75))
        if n != len(rigs[number]):
            raise ValueError(f"Camera beats for {row['id']}: expected {n}, found {len(rigs[number])}.")
        boundaries=[a+round(i*(z-a)/n) for i in range(n+1)]
        for i,(style,tag) in enumerate(rigs[number]):
            if style==prev:
                style=next(x for x in (OTS,TRACK,ECU,WIDE) if x != prev and (i+1==n or x!=rigs[number][i+1][0]))
            f0,f1=boundaries[i:i+2]
            title=f"{row['id']} {tag}"
            if tag in STATIC:
                p,q,lens=STATIC[tag]
                cut.shot(f0,f1,style,title,p,q,lens,to=V(p).lerp(V(q),.035))
            elif tag=="run":
                cut.shot(f0,f1,style,title,(0,0,0),(0,1,0),26,track=running)
            else:
                cut.shot(f0,f1,style,title,(0,0,0),(0,1,0),(34 if style==ECU else 23) if tag=="MrM" else lens_for(style),track=face_track(tag,style,f0,f1))
            prev=style
        next_f=rows[number]["f0"] if number<len(rows) else b["black"]
        if next_f>z:
            style,tag=gaps[number]
            if style==prev:
                style=TRACK if prev!=TRACK else OTS
            p,q,lens=STATIC[tag]
            cut.shot(z,next_f,style,f"Beat after {row['id']} - {tag}",p,q,lens,to=V(p).lerp(V(q),.029))
            prev=style

    # A hard, silent four-frame black cut separates the sitcom button from the cover tail.
    p=(30,-11,1.6)
    q=(30,-8,1.6)
    plane("Black button plate",coll("21 End card blackout"),6,8,q,emit_mat("Hard black",(0,0,0),0.))
    cut.shot(b["black"],end,"BLACK","End on black",p,q,33)
    scene.camera=scene.timeline_markers[0].camera
    return cut.shots
