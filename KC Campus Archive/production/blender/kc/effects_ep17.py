"""Motivated effects for the game, pitch, and return to Miller Hall."""
import math
import random

from mathutils import Vector

from . import anim as A, rig
from .acting_ep12 import evaluated
from .effects_ep12 import show
from .sets_ep04 import color, light
from .sets_ep06 import label
from .sets_ep16 import wire
from .sets_ep17 import FRONT, JACK, PORTAL, ROOF, WALL_HIT
from .util import box, cyl, emit_mat, empty, plane, sphere


def colored_light(col, name, at, target, rgb, keys):
    lamp = light(col,name,at,target,0,1.45,rgb)
    for f,energy in ((1,0),*keys):
        A.light_key(lamp,f,energy)
    return lamp


def fragments(col, name, origin, first, last, material, count, speed, *, from_wall=False, floor=False):
    rng = random.Random(first)
    origin = Vector(origin)
    for i in range(count):
        f = first+i%3
        shard = cyl(name,col,rng.uniform(.015,.053),rng.uniform(.025,.096),origin,material,
                    verts=4+i%3,r2=.005)
        u = Vector((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(.28,1.4))).normalized()
        if from_wall:
            u.y = -abs(u.y)-.12
        p = origin+u*speed*rng.uniform(.60,1.30)
        q = p+u*.31+Vector((0,0,-.48 if not floor else .28))
        if floor:
            q.z = max(q.z,.131)
        for frame,xyz,scale in ((f,origin+u*.056,1.),((f+last)//2,p,1.),
                                 (last-1,q,.05)):
            A.key(shard,"location",frame,xyz,"BEZIER")
            A.key(shard,"rotation_euler",frame,A.rad((i*23,8*(frame-f),i*32-7*frame)),"LINEAR")
            A.key(shard,"scale",frame,(scale,)*3,"BEZIER")
        show(shard,(f,last))


def vortex(scene, col, b, p):
    purple = emit_mat("Off-axis glow along the TV rift",rig.srgb("CE7BFF"),3.3)
    cyan = emit_mat("Icy outer sparks",rig.srgb("74D6ED"),2.65)
    tunnel = color("Darkest part of the Shadow League TV gate","180E30",rough=.36)
    rim = empty("Animated gate into the console",col,PORTAL)
    cyl("Deep purple center filling the TV",col,.62,.038,(0,.012,0),tunnel,rim,axis="Y",verts=44,bevel=.011)
    rng = random.Random(17)
    for n,(radius,width,skew) in enumerate(((.676,.028,.037),(.563,.019,-.19),
                                            (.449,.016,.213),(.342,.011,-.288),(.22,.009,.39))):
        ring = rig.torus("Magnetic eddy around the screen",col,radius,width,(0,-.024*n,0),
                         purple if n%2==0 else cyan,rim,rot=(math.pi/2,0,skew),seg=42,rseg=5)
        ring.scale.x = 1.18
    for i in range(21):
        theta = rng.uniform(0,math.tau)
        radius = rng.uniform(.31,1.48)
        mote = box("Vortex sweep pixels",col,(.035,.036,.071),PORTAL,purple if i%3 else cyan,bevel=.006)
        start = b["portal_open"]+i%9
        for f in range(start,1128,3):
            t=(f-start)/(1128-start)
            turn=theta+t*5.8
            r=radius*(1-t)**.69
            A.key(mote,"location",f,(PORTAL[0]+r*math.cos(turn),PORTAL[1]-.10-r*.78,
                                      PORTAL[2]+r*math.sin(turn)),"LINEAR")
            A.key(mote,"rotation_euler",f,(0,-turn,0),"LINEAR")
        show(mote,(start,1128))
    for f,scale,rot in ((b["portal_open"],.035,0),(1098,.76,-.37),(1105,1.26,-.79),
                        (1119,1.13,-2.2),(1127,.31,-3.25)):
        A.key(rim,"scale",f,(scale,)*3)
        A.key(rim,"rotation_euler",f,(0,rot,0))
    show(rim,(b["portal_open"],1128))
    colored_light(col,"Violet light reflected off the carpet",(.96,1.75,1.50),(.33,.40,1.01),
                  (.59,.15,1.),[(1088,0),(1093,170),(1107,420),(1124,140),(1128,0)])

    dark = color("Braided controller lead","28243C",rough=.57)
    lead = [cyl("Flexible plug lead segment",col,.014,1.,JACK,dark,verts=8) for _ in range(8)]
    start, stop = b["plug"], 1107
    for f in range(start,stop):
        socket = evaluated(scene,p["shadow_pad"].root,f)@Vector((0,-.128,.012))
        route = []
        for n in range(len(lead)+1):
            t = n/len(lead)
            q = Vector(JACK).lerp(socket,t)
            q.z -= .29*math.sin(math.pi*t)
            q.x += .085*math.sin(math.tau*t)
            route.append(q)
        for segment,a,z in zip(lead,route,route[1:]):
            A.key(segment,"location",f,(a+z)*.5,"LINEAR")
            A.key(segment,"rotation_euler",f,(z-a).to_track_quat("Z","Y").to_euler(),"LINEAR")
            A.key(segment,"scale",f,(1,1,(z-a).length*1.075),"LINEAR")
    for segment in lead:
        show(segment,(start,stop))
    colored_light(col,"Obsidian buttons pulse after Start",(.95,1.83,1.10),(.59,1.05,1.26),
                  (.73,.17,1.),[(b["start_button"]-1,0),(b["start_button"],100),(1091,0)])


def trails(scene, col, prop, spans, rgb, trail, count=4):
    palette=[emit_mat("Pitch flame grade "+str(i),rig.srgb(rgb[i]),.90+1.30*(1-i/count)) for i in range(count)]
    for first,last in spans:
        for i,mat in enumerate(palette):
            lag=i+1
            mote=sphere("Purple pitch afterimage",col,.100/(1+lag*.24),(0,0,0),mat,segs=10)
            for f in range(first+lag,last+1):
                now=evaluated(scene,prop.root,f-lag)
                p=now.translation
                p+=Vector((.025*math.sin(f+i),0,.047*math.cos(f/2+i)))
                A.key(mote,"location",f,p,"LINEAR")
                A.key(mote,"scale",f,(1.,1.4*(1+lag*.11),1.),"LINEAR")
            show(mote,(first+lag,last+1))


def impact_star(col, name, at, first, end):
    at=Vector(at)
    amber=emit_mat("Cartoon hit warm yellow",rig.srgb("F9CF71"),2.1)
    mark=empty(name,col,at)
    for i in range(5):
        angle=math.tau*i/5
        p=(math.cos(angle)*.155,0,math.sin(angle)*.135)
        box("Short star-shaped tap ray",col,(.044,.025,.149),p,amber,mark,bevel=.012,
            rot=(0,math.pi/2-angle,0))
    for f,scale in ((first,.50),(first+2,1.34),(end-1,.13)):
        A.key(mark,"scale",f,(scale,)*3)
    show(mark,(first,end))


def build(scene,col,p,b,hit,game):
    rock=color("Pale chalk from the drywall", "D5C7B5",rough=.87)
    plaster=emit_mat("Paper signs visible in the wall scuff",rig.srgb("766578"),.75)
    # Mark the drywall at the exact place the white controller bounces.
    x,y,z=WALL_HIT
    crack=wire(col,"Drywall hairline",[[ (x-.115,y-.010,z+.109),(x-.020,y-.010,z+.036),
        (x-.035,y-.010,z),(x+.043,y-.010,z-.029),(x+.105,y-.010,z-.133)]],plaster,.009)
    show(crack,(b["wall_hit"],b["shade_reveal"]-44),(b["dorm_return"],1128),(b["rug_drop"],b["black"]))
    fragments(col,"Drywall flakes",WALL_HIT,b["wall_hit"],b["wall_hit"]+20,rock,13,.54,from_wall=True)
    dust=color("Crumbled obsidian controller", "272130", rough=.84)
    fragments(col,"Falling controller fragments",hit["crumble"],b["crumble"],b["dust_end"],dust,24,.34,floor=True)
    finger=scene.objects[hit["dust_socket"]]
    for i in range(5):
        sphere("Orange Cheetos dust on Wayne's hand",col,.014,((i-2)*.026,.021,-.008*(i%2)),
               p["crumb"],finger,segs=8)
    show(finger,(b["snack_reveal"],b["snack_bite"]+22))
    fragments(col,"Cheetos crumbs shaken from Wayne's bite",
              evaluated(scene,finger,b["snack_bite"]).translation,b["snack_bite"],b["snack_bite"]+12,
              p["crumb"],6,.16,floor=True)
    show(game,(148,b["portal_open"]),(b["rug_drop"]+7,b["black"]))
    vortex(scene,col,b,p)
    trails(scene,col,p["ball"],((b["pitch_fire"],b["pitch_gone"]-1),(b["final_pitch"],b["roof_hit"])),
           ("F5B4FF","DB81F2","9D54EF","6536A7"),.18)
    roof=b["roof_hit"]
    glass=emit_mat("Bright roof shatter edges",rig.srgb("D8BFFF"),3.2)
    fragments(col,"Shards fall away from the roof of the void",ROOF,roof,1655,glass,22,2.40)
    broken=empty("Violet roof shock ring",col,ROOF)
    rig.torus("Displaced outline in the roof",col,1.,.025,(0,0,0),glass,broken,
              rot=(.31,.17,.63),seg=40,rseg=5)
    for f,s in ((roof,.46),(roof+4,1.80),(1654,3.17)):
        A.key(broken,"scale",f,(s,)*3)
    show(broken,(roof,1655))
    impact_star(col,"Single controller bonk",Vector(hit["bonk"])+Vector((0,-.135,.12)),
                b["bonk_kc"],b["bonk_kc"]+8)
    for xy in hit["double_bonk"]:
        impact_star(col,"Double bonk on Mir",Vector(xy)+Vector((0,-.11,.11)),
                    b["double_bonk"],b["double_bonk"]+8)


def screen_graphics(col, rewind_cam, white_cam, b):
    tint=emit_mat("Pale print used in the rewind",rig.srgb("DBF9FF"),1.8)
    accent=emit_mat("Violet rewind sweep",rig.srgb("A675FD"),2.3)
    control=empty("Camera-fixed rewind icon",col,(0,0,-1.08),rewind_cam,.035)
    label(col,"Rewind word in the arcade overlay","REWIND",(.025,.304,-.002),.040,tint,control)
    for i in range(2):
        x=-.097+i*.029
        glyph=wire(col,"Two rewind chevrons",[[ (x+.017,.341,0),(x,.323,0),(x+.017,.307,0)]],tint,.0030)
        glyph.parent=control
    for i in range(3):
        line=box("Rewind horizontal scanline",col,(.42-i*.035,.007,.008),(0,.19-i*.14,0),
                 accent,control,bevel=0)
        A.key(line,"location",130,(0,.19-i*.14,0),"LINEAR")
        A.key(line,"location",147,(0,-.23-i*.105,0),"LINEAR")
    show(control,(b["rewind"],148))
    flash=plane("Single bright roof break frame",col,3.2,3.2,(0,0,-.90),
              emit_mat("Pale violet roof flash",rig.srgb("FFF8FF"),2.2),white_cam,rot=(0,0,0))
    show(flash,(b["white_flash"],b["white_flash"]+2))
