"""Animated washer vortex, 1974 lab debris, and practical impact cues."""

import math
import random

import bpy
from mathutils import Vector

from . import anim as A, effects_ep12 as V, motion_ep09 as M, props_ep13 as P
from .props_ep09 import ribbon
from .rig import srgb, torus
from .sets_ep04 import color
from .sets_ep13 import PIPE_JACK, VALVE, WASHER
from .util import emit_mat, empty, mat, sphere

ORIGIN = Vector((WASHER[0],WASHER[1]-.084,WASHER[2]))


def annulus(col,root,material,line):
    profile=((.060,.414,0),(.158,.331,1),(.258,.197,2),(.364,.072,3),(.455,.0,3),(.506,-.021,4))
    sides=72
    vertices=[]; faces=[]
    for r,y,_ in profile:
        for i in range(sides):
            a=math.tau*i/sides
            vertices.append((r*math.cos(a),y,r*math.sin(a)))
    for layer in range(len(profile)-1):
        for i in range(sides):
            j=(i+1)%sides
            faces.append((layer*sides+i,(layer+1)*sides+i,(layer+1)*sides+j,layer*sides+j))
    faces.append(tuple(range(sides)))
    mesh=bpy.data.meshes.new("Inward taper of the washer rift")
    mesh.from_pydata(vertices,[],faces)
    for m in material:
        mesh.materials.append(m)
    for i,face in enumerate(mesh.polygons):
        face.material_index=profile[i//sides][2] if i<len(faces)-1 else 0
        face.use_smooth=True
    surface=bpy.data.objects.new("Portal deep cyan well",mesh)
    col.objects.link(surface)
    surface.parent=root
    for i in range(5):
        angle=i*math.tau/5
        points=[]
        for j in range(73):
            t=j/72
            r=.473-.427*t
            y=.404*t*t-.035
            a=angle+t*math.tau*1.1
            points.append((r*math.cos(a),y,r*math.sin(a)))
        ribbon(col,f"Bright electric coil of the rift {i+1}",root,points,.015 if i%2 else .020,line[i%2])
    for i in range(3):
        points=[]
        for j in range(36):
            t=j/35
            a=i*math.tau/3+t*1.60
            r=.51 + .024*math.sin(2.3*t*math.pi)
            points.append((r*math.cos(a),-.044-.015*i,r*math.sin(a)))
        ribbon(col,"Uneven bright corona around the washer opening",root,points,.018,line[i%2])
    return surface


def portal(col,set_,B,line):
    blue=emit_mat("Cold portal outer edge cyan",srgb("55DFFC"),2.85)
    pale=emit_mat("Rift white-blue filament",srgb("A8F4FF"),3.45)
    core=emit_mat("Rift central shadow",srgb("143A64"),.76)
    shades=[core,*[emit_mat("Rift depth "+h,srgb(h),g) for h,g in
                   (("1B5885",1.04),("207F9C",1.10),("1F9BBA",1.15),("49C2DE",1.35))]]
    root=empty("SubLevelPortal",col,ORIGIN)
    annulus(col,root,shades,(blue,pale))
    for r,z in ((.515,-.057),(.465,-.056)):
        torus("Cyan outer portal edge",col,r,.024,(0,z,0),blue,root,rot=(math.pi/2,0,0),seg=56,rseg=6)
    cold,rewind,blast,close=(B[k] for k in ("cold_burst","rewind","portal_blast","portal_close"))
    V.show(root,(cold,rewind),(blast,close))
    for a,b in ((cold,rewind),(blast,close)):
        for f,v in ((a,.40),(a+5,1.08),(a+11,1.),(max(a+12,b-8),1.05),(b-1,.15 if a==blast else 1.)):
            A.key(root,"scale",f,(v,1.,v),"BEZIER")
        A.key(root,"rotation_euler",a,(0,0,0),"LINEAR")
        A.key(root,"rotation_euler",b-1,(0,(b-a)*.152,0),"CONSTANT")
    for lamp,multiplier in ((set_["portal_fill"],1.),(set_["hall_fill"],.34)):
        keys=((1,0),(cold-1,0),(cold,132),(cold+5,180),(cold+11,125),(rewind-1,125),(rewind,0),
              (blast-1,0),(blast,190),(blast+6,148),(blast+11,120),(close-6,120),(close-2,88),(close,0))
        for frame,energy in keys:
            A.light_key(lamp,frame,energy*multiplier,"LINEAR")
    V.show(set_["glass"],(1,cold),(rewind,blast),(close,line(20)))
    door=set_["door"]
    for f,r in ((1,0),(max(2,cold-16),.013),(cold-12,-.017),(cold-8,.016),(cold-4,-.017),(cold,0),
                (rewind,0),(B["button"],0),(B["button"]+5,.016),(B["button"]+10,-.012),
                (blast,0),(B["washer_open"],0),(B["washer_open"]+5,0)):
        A.key(door,"rotation_euler",f,(0,0,r),"LINEAR")
    A.key(door,"rotation_euler",B["washer_open"]+16,(0,0,math.radians(-115)),"CONSTANT")
    drum=set_["drum"]
    for f,v in ((1,0),(cold,13),(rewind-1,23),(rewind,0),(B["button"],0),
                (B["button"]+7,1.2),(blast,17),(blast+7,31),(close-1,91),(close,91)):
        A.key(drum,"rotation_euler",f,(0,v,0),"LINEAR")
    for f,angle in ((1,0),(B["valve_hit"]-1,0),(B["valve_hit"]+3,110),(B["valve_hit"]+7,96)):
        A.key(set_["valve"],"rotation_euler",f,A.rad((0,angle,0)),"CONSTANT" if f==1 else "BEZIER")
    return root,blue,pale


def crackle(col,B,blue,pale):
    rng=random.Random(13450)
    clamp=empty("Copper jumper electrical arc paths",col,PIPE_JACK)
    for i in range(7):
        zs=1.24 if i%2 else .48
        dx=-1.86-.065*i
        points=[(0,0,0)]
        for j in range(1,8):
            t=j/7
            points.append((dx*t,-.69*t + rng.uniform(-.082,.082),
                           .18*math.sin(t*math.pi)+zs*.055*i*t+rng.uniform(-.12,.12)))
        ribbon(col,"Blue static spark across the washers",clamp,points,.013 if i%2 else .022,blue)
        ribbon(col,"Washer arc thin bright core",clamp,points,.007,pale)
    V.show(clamp,(B["clamp"],B["clamp"]+14),(B["pull"]-3,B["pull"]+22))
    for f,v in ((B["clamp"],1.),(B["clamp"]+5,.7),(B["clamp"]+13,1.12),
                (B["pull"]-3,.59),(B["pull"]+4,1.18),(B["pull"]+20,.74)):
        A.key(clamp,"scale",f,(v,.76+v*.21,1.17-v*.19),"LINEAR")
    dry=color("Copper impact orange grit","FFC27C",rough=.45)
    V.burst(col,"Valve closing sparks and copper specks",B["valve_hit"],VALVE,(blue,pale,dry),1316,radius=.67,length=18)
    V.burst(col,"Static from Mir's cable tug",B["pull"],PIPE_JACK,(blue,pale,dry),133,radius=.48,length=14)
    V.burst(col,"Pilot electrical sparks",B["clamp"],PIPE_JACK,(blue,pale),136,radius=.42,length=13)


def parametric(obj,frame,pitch,yaw,loc,roll=0):
    A.key(obj,"location",frame,loc,"LINEAR")
    A.key(obj,"rotation_euler",frame,(pitch,yaw,roll),"LINEAR")


def loose_laundry(col,B,line,blue,pale):
    rng=random.Random(1376)
    goods=[P.lab_coat(col,"Floating 1974 Sub-Level lab coat"),
           P.lab_coat(col,"Second drifting 1974 lab coat"),
           P.vintage_board(col,"Flying 1974 lab clipboard")]
    for i in range(5):
        orb=sphere("Plasma orb from zero-gravity chamber",col,.070+i%3*.016,(0,0,0),pale if i%2 else blue,segs=12)
        goods.append(orb)
    for i,obj in enumerate(goods):
        side=(-1 if i%2 else 1)
        delay=(i%4)*3
        west=((-1.32,4.36,2.18) if i==0 else
              (ORIGIN.x+side*(.85+.338*(i%4)),4.70-.12*(i%3),1.68+.12*(i%5)))
        hover=Vector((-2.01,5.02,2.21) if i==2 else west)
        for a,b in ((B["cold_burst"],B["rewind"]),(B["portal_blast"],B["portal_close"])):
            incoming=a+delay
            if a==B["cold_burst"]:
                V.show(obj,(incoming,b))
            else:
                A.hide(obj,incoming,False)
                A.hide(obj,b,True)
            parametric(obj,incoming,.16*i,-.16*i,ORIGIN+Vector((.041*side,.015,.052*i)),.12*i)
            parametric(obj,incoming+9,.18*i,-.57*i,ORIGIN.lerp(hover,.66)+Vector((.12*side,-.05,.28)),.08*i)
            parametric(obj,incoming+25,.19*i,-.66*i,hover,.37*side)
            for j,f in enumerate(range(incoming+38,max(incoming+39,b-6),15)):
                x,y,z=hover
                delta=(.185*math.sin(j*.88+i),.150*math.cos(j*.69+i),.143*math.sin(j*.73+i))
                parametric(obj,f,.27*math.sin(j*.56+i),.12+j*.28,(x+delta[0],y+delta[1],z+delta[2]),.36*side)
            if a!=B["cold_burst"]:
                parametric(obj,b-2,.52,3.20,ORIGIN+Vector((.032*side,-.03,.12)),1.1)
        obj["noclip"]=True
    snow=mat("Washer windshield glass fragments",srgb("94D8EE"),rough=.25,metal=.15,alpha=.74)
    for cue in ("cold_burst","portal_blast"):
        V.burst(col,"Breakaway washer glass and portal static",B[cue]+1,ORIGIN,(blue,pale,snow),rng.randrange(4000),
                radius=1.19,length=19,count=30)
    for i,(x,y) in enumerate(((-2.18,3.20),(1.94,4.63))):
        b=P.basket(col,"Spare basket dragged into the cold-open rift",("90A4C0","B77975")[i],contents=i==0)
        b.root.scale=(.78,)*3
        t=B["cold_burst"]+11+i*9
        V.show(b.root,(1,B["rewind"]))
        b.at(1,(x,y,.018),A.rad((0,0,20*i)))
        b.at(t,(x,y,.018),A.rad((0,0,20*i)),"BEZIER")
        b.at(t+14,ORIGIN.lerp(Vector((x,y,.05)),.40)+Vector((0,0,.33)),A.rad((14,-21,77*i)),"BEZIER")
        b.at(t+26,ORIGIN+Vector((0,-.048,.053)),A.rad((48,-53,182*i)),"BEZIER")
        A.key(b.root,"scale",t,(.78,)*3,"CONSTANT")
        A.key(b.root,"scale",t+20,(.78,)*3,"BEZIER")
        A.key(b.root,"scale",t+28,(.045,)*3,"CONSTANT")
        A.hide(b.root,t+28,True)
    stay=(((-3.74,3.35,0.),(-2.77,4.24,0.),(-1.91,5.03,.046)),
          ((3.11,4.98,0.),(2.15,5.27,0.),(1.04,5.33,.039)))
    for i,(p1,p2,p3) in enumerate(stay):
        chair=P.chair(col,f"Laundry chair {i+1} pulled across tile")
        t=B["chair_yank"]-7+i*10
        for f,pos,rot,interp in ((1,p1,(0,0,-19+35*i),"CONSTANT"),(t,p1,(0,0,-19+35*i),"BEZIER"),
                                  (t+12,p2,(-13+26*i,6*i,-31+38*i),"BEZIER"),
                                  (t+29,p3,(13-17*i,8,-61+90*i),"CONSTANT"),
                                  (B["portal_close"]+4,p3,(3,1,-61+90*i),"BEZIER"),
                                  (B["portal_close"]+12,(p3[0],p3[1],.007),(0,0,-61+90*i),"CONSTANT")):
            A.key(chair,"location",f,pos,interp)
            A.key(chair,"rotation_euler",f,A.rad(rot),interp)
    root=empty("White portal inflow ribbons",col,ORIGIN)
    for i in range(11):
        a=i*math.tau/11
        r=.57+(i%3)*.063
        pts=[]
        for j in range(7):
            u=j/6
            rad=r+.10*u
            pts.append((rad*math.cos(a-.25*u),-.05-.57*u,rad*math.sin(a-.25*u)))
        ribbon(col,"White wind speed lines toward the washer mouth",root,pts,.012 if i%3 else .019,pale)
    V.show(root,(B["cold_burst"]+2,B["rewind"]),(B["chair_yank"],B["chair_yank"]+30),
           (B["chain_wind"],B["chain_wind"]+21))
