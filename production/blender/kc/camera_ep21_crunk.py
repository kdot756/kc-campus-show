"""Shot coverage around voice boundaries for game night and the Crunk transformation."""
import math

from mathutils import Vector

from .camera_ep12 import Coverage, ECU, OTS, TRACK, WIDE
from .util import coll, emit_mat, plane

V=Vector
STATIC={
    "dj_intro":((.17,-2.84,1.36),(.78,-.06,1.91),28),
    "dj_wide":((2.64,-2.98,1.49),(.73,.32,1.68),23),
    "deck":((1.18,-1.94,2.52),(.67,-.43,.86),33),
    "rewind":((.61,-2.90,1.59),(.30,.79,1.31),21),
    "wing_box":((3.17,-2.16,1.71),(2.98,-.24,1.27),39),
    "phone":((2.97,-1.82,1.62),(3.31,-.42,1.31),32),
    "michael_address":((-2.56,-2.27,1.51),(-1.40,.37,1.32),27),
    "cup":((.45,-1.87,1.55),(-.14,.36,1.04),35),
    "morph":((.78,-2.46,1.34),(-.38,.67,1.36),34),
    "door":((3.80,1.17,1.68),(3.76,3.61,1.42),25),
    "zoe_pair":((4.93,2.11,1.62),(3.49,2.00,1.36),23),
    "hands":((4.67,2.06,2.53),(3.78,2.03,1.26),40),
    "mir_flirt":((4.89,2.52,1.55),(3.48,1.59,1.43),29),
    "exit":((2.98,1.65,1.52),(3.83,3.85,1.40),24),
    "drop":((3.89,-2.06,1.43),(2.93,-.37,.66),29),
    "bottle":((1.96,-1.90,1.66),(1.33,.49,1.30),32),
    "party":((.92,-2.46,1.26),(.72,.03,1.66),25),
    "fridge":((-4.79,.59,1.56),(-4.06,-1.43,.79),27),
    "catch":((.11,-2.18,1.53),(-.94,1.26,1.23),25),
    "milk":((-.05,-.88,1.73),(.08,1.10,1.16),33),
    "mir_seated":((.06,-.30,1.56),(-.27,1.50,1.33),42),
    "wave":((2.77,1.41,1.63),(3.67,3.38,1.40),28),
    "laugh":((-.75,-2.35,1.67),(-.69,1.36,1.20),22),
}


def build(scene,cast,plan):
    b,rows,end=(plan[k] for k in ("beats","lines","end"))
    shakes=[(b[n],x,6) for n,x in (("morph",.061),("party",.072),("wing_land",.025),
                                   ("tackle",.055),("deflate",.051),("panic",.020))]
    shots=Coverage(scene,shakes=shakes)
    coverage={
      1:((WIDE,"dj_intro"),(ECU,"Mir"),(TRACK,"dj_wide")),
      2:((OTS,"Michael"),(TRACK,"wing_box"),(ECU,"Michael")),
      3:((ECU,"Wayne"),(OTS,"phone"),(TRACK,"Mir")),
      4:((OTS,"michael_address"),(TRACK,"cup"),(ECU,"Mir")),
      5:((ECU,"Michael"),(TRACK,"Mir"),(OTS,"cup")),
      6:((ECU,"Mir"),(WIDE,"door"),(TRACK,"Mir")),
      7:((WIDE,"zoe_pair"),(OTS,"mir_flirt"),(ECU,"Zoe")),
      8:((ECU,"Zoe"),(OTS,"hands"),(TRACK,"zoe_pair")),
      9:((ECU,"Wayne"),(TRACK,"drop"),(OTS,"bottle")),
      10:((TRACK,"bottle"),(OTS,"Mir"),(ECU,"Mir")),
      11:((OTS,"Wayne"),(ECU,"Wayne"),(WIDE,"party"),(TRACK,"Wayne")),
      12:((TRACK,"fridge"),(OTS,"catch"),(ECU,"KC")),
      13:((ECU,"mir_seated"),(TRACK,"milk"),(OTS,"milk")),
      14:((OTS,"michael_address"),(ECU,"mir_seated"),(TRACK,"wave")),
      15:((OTS,"wave"),(ECU,"mir_seated"),(TRACK,"Zoe")),
      16:((ECU,"mir_seated"),(TRACK,"Mir"),(OTS,"laugh")),
    }
    inserts={
        1:(WIDE,"rewind"),3:(ECU,"Mir"),4:(OTS,"cup"),5:(WIDE,"morph"),6:(OTS,"door"),
        7:(TRACK,"zoe_pair"),8:(TRACK,"exit"),9:(WIDE,"drop"),10:(WIDE,"party"),11:(TRACK,"Wayne"),
        12:(ECU,"mir_seated"),13:(WIDE,"catch"),14:(TRACK,"wave"),15:(ECU,"mir_seated"),16:(WIDE,"laugh")
    }

    def follow(name,style,f,u):
        scene.frame_set(f)
        root=cast[name]["Root"].matrix_world
        q=cast[name]["Head"].matrix_world@V((0,-.055,.20))
        if name=="Zoe":
            p=q+V((.82-u*.08,-1.15,.02))
            p.y=min(3.41,p.y)
            p.x=min(4.91,p.x)
        elif name=="Mir" and b["approach"]<f<rows[7]["f1"]:
            p=q+V((-.83-u*.16,-1.71,-.12))
        else:
            p=q+V((.57-u*.16,-1.52 if style==ECU else -2.05,-.15))
        p.y=max(-3.04,p.y)
        q.z-=.09 if style==ECU else .24
        return p,q

    last=None
    def add(a,z,intended,tag,label):
        nonlocal last
        style=intended if intended!=last else (TRACK if last!=TRACK else OTS)
        if tag in STATIC:
            p,q,lens=STATIC[tag]
            shots.shot(a,z,style,label,p,q,lens,to=V(p).lerp(V(q),.025))
        else:
            lens=49 if style==ECU else 35
            shots.shot(a,z,style,label,(0,0,0),(0,1,0),lens,track=lambda f,u:follow(tag,style,f,u))
        last=style

    for i,line in enumerate(rows,1):
        a,z=(line[k] for k in ("f0","f1"))
        n=max(1,math.ceil((z-a)/75))
        cuts=[a+round(k*(z-a)/n) for k in range(n+1)]
        for index,(f0,f1) in enumerate(zip(cuts,cuts[1:])):
            style,tag=coverage[i][index%len(coverage[i])]
            if i==8 and n==2 and index==1:
                style,tag=TRACK,"hands"
            if i==12:
                style,tag=(TRACK,"fridge") if (f0+f1)//2<b["milk_pick"]+5 else (TRACK,"catch")
            if i==13 and f0<=b["pour"]<f1:
                style,tag=OTS,"milk"
            if i==14 and (f0+f1)//2>=b["zoe_peek"]-2:
                style,tag=TRACK,"wave"
            add(f0,f1,style,tag,f"{line['id']} {tag}")
        next_f=rows[i]["f0"] if i<len(rows) else b["black"]
        if next_f>z:
            if i==10 and z<b["table_dj"]<next_f:
                add(z,b["table_dj"],TRACK,"bottle","Party activation from bottle")
                add(b["table_dj"],next_f,WIDE,"party","Mir takes the deck")
            else:
                style,tag=inserts[i]
                add(z,next_f,style,tag,f"Beat after {line['id']} {tag}")
    p,q=(30,-11,1.5),(30,-8,1.5)
    plane("Cut to black",coll("21 End card blackout"),6,8,q,emit_mat("End card black",(0,0,0),0.))
    shots.shot(b["black"],end,"BLACK","End on black",p,q,33)
    scene.camera=scene.timeline_markers[0].camera
    return shots.shots
