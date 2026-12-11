"""Animated, original platform-fighter graphics seen on the lounge TV."""
import math
import random

from . import anim as A
from .effects_ep12 import show
from .rig import srgb
from .sets_ep06 import label
from .sets_ep18 import FRONT, TV
from .util import box, coll, cyl, emit_mat, empty

ORIGINAL_NAME = "DORM BRAWL"


def text(col, name, content, pos, size, tint, root):
    return label(col,name,content,pos,size,tint,root,rotation=FRONT)


def build(plan):
    col=coll("07 Original arcade TV animation")
    b=plan["beats"]
    root=empty("Original DORM BRAWL game screen",col,TV)
    root.rotation_euler.z=math.pi
    navy=emit_mat("Game midnight navy",srgb("15335E"),1.35)
    horizon=emit_mat("Arcade horizon teal",srgb("28707D"),1.51)
    steel=emit_mat("Arcade blue arena slabs",srgb("4A77A9"),1.36)
    yellow=emit_mat("Arcade golden edge",srgb("FAC975"),1.94)
    white=emit_mat("Pin-white UI glyphs",srgb("D5F7F1"),1.9)
    soft=emit_mat("Arena sky stroke",srgb("82A4C8"),1.18)
    red=emit_mat("Arcade coral fighter",srgb("FD8865"),1.52)
    aqua=emit_mat("Arcade teal fighter",srgb("56E6CB"),1.55)
    violet=emit_mat("Arcade violet pilot",srgb("BF8FFE"),1.59)
    box("Arcade stage lit panel",col,(3.13,.021,1.655),(0,0,0),navy,root,bevel=.014)
    box("Original arena horizon",col,(3.09,.011,.46),(0,-.015,-.559),horizon,root,bevel=0)
    rng=random.Random(180)
    for i in range(16):
        x=-1.46+i*.18
        h=.10+rng.random()*.34
        box("Arcade tiny background tower",col,(.092,.009,h),(x,-.022,-.424+h/2),soft,root,bevel=0)
    for name,x,z,w in (("arena firm stage",0.,-.341,2.03),
                       ("stadium left ledge",-.78,-.025,.69),("stadium right ledge",.81,-.025,.69)):
        box(name,col,(w,.035,.080),(x,-.032,z),steel,root,bevel=.012)
        box(name+" edge",col,(w,.037,.019),(x,-.05,z+.044),yellow,root,bevel=.005)
    text(col,"Lounge original game title",ORIGINAL_NAME,(0,-.048,.684),.144,white,root)
    for name,x,tone in (("Caldie",-.81,violet),("Challenger",.81,aqua)):
        text(col,name+" UI side",name.upper(),(x,-.05,.515),.103,tone,root)
    states=(
        ("ROUND 01",1,b["round_wayne"]), ("WAYNE  /  CALDIE",b["round_wayne"],b["round_mir"]),
        ("MIR  /  CALDIE",b["round_mir"],b["round_michael"]),
        ("MICHAEL  /  CALDIE",b["round_michael"],b["first_round"]),
        ("KC  /  CALDIE",b["first_round"],b["first_game"]),
        ("GAME!",b["first_game"],b["rematch"]),
        ("RUN IT BACK",b["rematch"],b["rematch_ko"]),
        ("KC  WINS",b["rematch_ko"],b["walkoff"]),
        ("FINAL ROUND",b["walkoff"],b["final_game"]),
        ("CALDIE  WINS",b["final_game"],plan["end"]),
    )
    for words,start,end in states:
        if "WINS" in words or words=="GAME!":
            item=empty("Arcade win banner "+words,col,(0,-.071,.190),root)
            box("Arcade result panel",col,(1.97,.009,.32),(0,0,0),navy,item,bevel=.014)
            text(col,"Arcade score text",words,(0,-.011,0),.182,yellow,item)
            show(item,(start,end))
        else:
            show(text(col,"Arcade state "+words,words,(0,-.057,-.691),.105,white,root),(start,end))
    fighters=[]
    for x, tint, helmet, name in ((-.49,violet,red,"Caldie pilot"),(.49,aqua,navy,"Guest fighter")):
        avatar=empty(name,col,(x,-.095,-.14),root)
        box(name+" body",col,(.12,.074,.16),(0,0,0),tint,avatar,bevel=.011)
        box(name+" feet",col,(.146,.071,.045),(0,.003,-.107),helmet,avatar,bevel=.006)
        cyl(name+" helmet",col,.079,.055,(0,0,.134),helmet,avatar,axis="Y",verts=10)
        box(name+" visor",col,(.100,.012,.044),(0,-.034,.139),tint,avatar,bevel=.009)
        box(name+" dash pack",col,(.115,.027,.058),(0,-.048,-.013),white,avatar,bevel=.007)
        fighters.append(avatar)
    defeats=((b["wayne_ko"],1),(b["mir_ko"],1),(b["michael_ko"],1),
             (b["first_hit"],0),(b["second_hit"],0),(b["final_game"]-18,1))
    for event, loser in defeats:
        flare=empty("Arcade KO starburst",col,(0,-.11,.096),root)
        for n in range(6):
            a=math.tau*n/6
            box("Game hit ray",col,(.009,.011,.15),(.128*math.sin(a),0,.128*math.cos(a)),
                yellow,flare,bevel=0,rot=(0,a,0))
        show(flare,(event,event+8))
        A.key(flare,"scale",event,(.24,.24,.24),"BEZIER")
        A.key(flare,"scale",event+7,(1.26,1.26,1.26),"LINEAR")
    for i,actor in enumerate(fighters):
        for frame in range(1,plan["end"],9):
            left=i==0
            t=frame/30
            x=(.56 if not left else -.59)+.34*math.sin(t*4.5+i)+.18*math.sin(t*2.0-i)
            z=-.144+.224*max(0.,math.sin(2.6*t+i))**2
            if b["walkoff"]<=frame<b["final_game"] and i==1:
                u=(frame-b["walkoff"])/(b["final_game"]-b["walkoff"])
                x=.23+1.19*u
                z=-.14 if u<.68 else -.14-2.4*(u-.68)
            for event, loser in defeats:
                if i==loser and event<=frame<event+27:
                    u=(frame-event)/27
                    x+=(-1 if left else 1)*1.19*u
                    z+=.46*math.sin(u*math.pi)-.81*u*u
            A.key(actor,"location",frame,(x,-.095,max(-.73,z)),"LINEAR")
    for player, side in enumerate((-1,1)):
        for life in range(3):
            pip=box("Arcade stock pip",col,(.055,.013,.054),(side*.82+(life-1)*.091,-.063,.39),
                    violet if player==0 else aqua,root,bevel=.009)
            starts=(1,b["round_mir"],b["round_michael"],b["first_round"],b["rematch"],b["walkoff"])
            drops=(b["wayne_ko"],b["mir_ko"],b["michael_ko"],b["first_game"],b["rematch_ko"],b["final_game"])
            windows=[]
            for n,(st,drop) in enumerate(zip(starts,drops)):
                final=starts[n+1] if n+1<len(starts) else plan["end"]
                if player==(1 if n in (0,1,2,5) else 0):
                    final=drop-(2-life)*11
                if final>st:
                    windows.append((st,final))
            show(pip,*windows)
    return root
