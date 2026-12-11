"""Editable EP32 toy-drive, wish-bell and North Pole escape animation."""
import json
import math
import random
import sys
import traceback
from pathlib import Path

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from kc import anim as A, rig, sets
from kc.acting_ep18 import build_cast
from kc.acting_ep12 import snap
from kc.camera_ep12 import Coverage, WIDE, ECU, OTS, TRACK
from kc.effects_ep12 import show
from kc.props_ep18 import line_curve
from kc.sets_ep04 import color, light, solid
from kc.sets_ep06 import label
from kc.util import box, coll, cyl, empty, sphere, emit_mat
from ep12 import scene_audio

ROOT=HERE.parents[1]
AUD=ROOT/'Audio/EP32'
REPORT=HERE/'renders/EP32'
P=json.loads((AUD/'timeline.json').read_text(encoding='utf-8'))
ROWS={r['id']:r for r in P['lines']}
END=P['end']
FRONT=(math.pi/2,0,0)


def at(lid,t=0):
    r=ROWS[lid]
    return r['f0']+round((r['f1']-r['f0'])*t)


def christmas_tree(c,x,y):
    trunk=color('Tree trunk','76503A')
    green=color('Fir needles','23744F')
    gold=emit_mat('Tree fairy lights',rig.srgb('FFD786'),1.4)
    cyl('Fir trunk',c,.15,.5,(x,y,.25),trunk)
    for z,r in ((.8,.9),(1.3,.72),(1.8,.53),(2.2,.32)):
        bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=r,radius2=0,depth=1.15,location=(x,y,z))
        obj=bpy.context.object
        for old in list(obj.users_collection): old.objects.unlink(obj)
        c.objects.link(obj)
        obj.name='Layered Christmas fir';obj.data.materials.append(green)
    for i in range(28):
        theta=i*2.4; z=.4+i*.075; r=.89*(1-z/3)
        sphere('Warm tree lights',c,.042,(x+r*math.cos(theta),y+r*math.sin(theta),z),gold,segs=8)
    sphere('Golden tree topper',c,.12,(x,y,2.78),gold,segs=12)


def environment():
    c=coll('EP32 Miller Hall Christmas Toy Drive')
    cream=color('Lobby warm plaster','F3E1BF'); teal=color('Lobby teal trim','438A83')
    wood=color('Toy tables maple','B97E4D'); red=color('Gift cranberry','CB2F43')
    gold=color('Gift gold ribbon','F7CE62'); snow=color('Fresh snow','F1F8FF')
    solid('Lobby floor',c,(15,15,.15),(0,1,-.09),cream)
    solid('Lobby rear wall',c,(15,.18,4.4),(0,7,2.2),cream)
    box('Lobby ceiling',c,(15,15,.1),(0,1,4.45),cream)
    for x in (-7.4,7.4):
        solid('Lobby side wall',c,(.18,15,4.4),(x,1,2.2),cream)
        box('Lobby dado',c,(.08,15,.75),(x*.986,1,.375),teal)
    box('Rear dado',c,(15,.08,.75),(0,6.88,.375),teal)
    label(c,'Toy drive banner','CAMPUS TOY DRIVE',(0,6.86,3.35),.42,teal,rotation=FRONT)
    label(c,'Miller Hall plaque','MILLER HALL  /  OAKRIDGE STATE',(-3.6,6.85,2.6),.15,teal,rotation=FRONT)
    christmas_tree(c,-5.5,5.7)
    for x in (-4.9,-3.8,-2.7):
        for y in (3.7,4.6):
            solid('Wrapped donation',c,(.65,.55,.5),(x,y,.25),red)
            box('Gift ribbon',c,(.1,.56,.505),(x,y,.25),gold)
    solid('Donation table top',c,(2.6,.85,.1),(-3.7,2.9,.83),wood)
    for x in (-4.7,-2.7):
        for y in (2.6,3.2): solid('Donation table leg',c,(.08,.08,.78),(x,y,.39),teal)
    for obj in c.objects:
        if obj.name.startswith('Donation table'):obj.location.y+=2.5
        if obj.name.startswith(('Wrapped donation','Gift ribbon')):
            obj.location.x-=1.5;obj.location.y+=2
    solid('Toy bin base',c,(1,.8,.1),(2.8,2.9,.05),wood)
    for x in (2.3,3.3): solid('Toy bin side',c,(.06,.8,.65),(x,2.9,.37),red)
    for y in (2.5,3.3): solid('Toy bin end',c,(1,.06,.65),(2.8,y,.37),red)
    label(c,'Toy bin label','DONATIONS',(2.8,2.46,.4),.13,gold,rotation=FRONT)
    for obj in c.objects:
        if obj.name.startswith('Toy bin'):
            obj.location.x+=2.7;obj.location.y+=3.1
    # Doorway is open before the visible arrival. Doors lie beyond the actor paths.
    for x in (-1.7,1.7):
        solid('Door jamb',c,(.15,.25,3.2),(x,6.6,1.6),teal)
        solid('Open entry door',c,(.1,1.5,3),(x,7.3,1.5),wood)
    ext=coll('EP32 snowy Miller Hall front lot')
    solid('Snowy front lot',ext,(35,28,.16),(35,2,-.10),snow)
    brick=color('Campus red brick','AF735F'); navy=color('Car navy paint','173A69')
    for x in (25,45):
        solid('Campus residence building',ext,(6,5,7),(x,12,3.5),brick)
        for z in (1.5,3.5,5.5):
            for dx in (-1.8,0,1.8): box('Warm residence window',ext,(.85,.04,1),(x+dx,9.46,z),gold)
    for x in (28,42): christmas_tree(ext,x,7)
    for x in (30,40):
        solid('Miller Hall front brick wing',ext,(5,.3,5),(x,11,2.5),brick)
        for z in (1.4,3.4):
            box('Miller front blue window',ext,(1.1,.06,1.25),(x,10.8,z),teal)
    solid('Miller Hall entry lintel',ext,(5,.3,1.5),(35,11,4.25),brick)
    label(ext,'Miller Hall exterior name','MILLER HALL',(35,10.8,4.3),.42,cream,rotation=FRONT)
    car=empty('Mr M navy sedan',ext,(35,2.8,.02))
    solid('Sedan body',ext,(2.5,4.5,.65),(0,0,.65),navy,car,bevel=.16)
    solid('Sedan cabin',ext,(2.1,2.3,.8),(0,.05,1.3),navy,car,bevel=.18)
    glass=color('Sedan blue glass','86C7D8')
    box('Sedan windshield',ext,(1.9,.04,.62),(0,-1.13,1.42),glass,car)
    rubber=color('Sedan tires','252B33')
    for x in (-1.22,1.22):
        for y in (-1.4,1.4):
            wheel=cyl('Sedan tire',ext,.40,.22,(x,y,.4),rubber,car,verts=20)
            wheel.rotation_euler.y=math.pi/2
    for x in (-.87,.87): box('Sedan headlight',ext,(.43,.07,.23),(x,-2.28,.72),gold,car)
    light(c,'Lobby soft warm key',(0,-4,6),(0,2,1.3),1800,8,(1,.87,.70))
    light(c,'Lobby ceiling fill',(-4,3,5),(1,2,1),1400,7,(1,.95,.86))
    light(c,'Portal rim',(3,5,4),(0,1,1.7),1000,5,(.65,.86,1))
    light(c,'Bell pickup warm face key',(5.1,6.6,3.4),(5.5,5.1,1.4),280,3,(1,.88,.73))
    light(ext,'Snow lot warm key',(34,-3,7),(35,3,1),2300,9,(1,.9,.78))
    return c,ext,car


def new_claus():
    rig.SKIN['MrsClaus']=rig.srgb('F3D2C1')
    rig.CAST['MrsClaus']=dict(face='kc',hair='none',hair_col=rig.srgb('DCE2E8'),shirt=rig.srgb('B91C1C'),sleeves='long',
        pants=rig.srgb('B91C1C'),pants_kind='canvas',pants_len='long',shoes=rig.srgb('F8FAFC'),
        sole=rig.srgb('D8DDE4'),glasses=True,wire=True,tall=1.5)
    actor=rig.build('MrsClaus')
    c=actor['Root'].users_collection[0]
    silver=color('Mrs Claus silver bun','DCE2E8'); fur=color('Mrs Claus white fur','F8FAFC')
    sphere('Silver hair cap',c,.205,(0,.02,.31),silver,actor['Head'],scale=(1.03,1,.53))
    sphere('Silver bun',c,.15,(0,.18,.41),silver,actor['Head'])
    box('Coat fur hem',c,(.59,.34,.09),(0,0,.035),fur,actor['Torso'])
    box('Coat fur placket',c,(.06,.015,.48),(0,-.17,.32),fur,actor['Torso'])
    belt=color('Mrs Claus belt','20252A'); gold=color('Mrs Claus buckle','EABD4F')
    box('Coat belt front',c,(.58,.018,.09),(0,-.18,.21),belt,actor['Torso'])
    box('Coat buckle',c,(.13,.02,.10),(0,-.198,.21),gold,actor['Torso'])
    return actor


def handprop(actor,side,name,kind):
    c=coll('EP32 hero props'); root=empty(name,c,(0,0,0),actor.hand(side))
    red=color('Peppermint red','D5223D'); ivory=color('Peppermint cream','FFF4DB')
    gold=color('Wish bell gold','FBD56B',metal=.65)
    if kind=='bell':
        cyl(name+' body',c,.11,.14,(0,0,-.13),gold,root,verts=24)
        cyl(name+' lip',c,.14,.025,(0,0,-.21),gold,root,verts=24)
        cyl(name+' handle',c,.025,.18,(0,0,-.01),gold,root)
        sphere(name+' clapper',c,.04,(0,0,-.23),gold,root,segs=12)
    elif kind=='candy':
        line_curve(name+' hook',c,[(0,0,-.24),(0,0,.10),(.03,0,.17),(.1,0,.18),(.14,0,.12)],ivory,.023,root)
        for z in (-.2,-.12,-.04,.04): cyl(name+' red stripe',c,.025,.035,(0,0,z),red,root)
    elif kind=='book':
        cover=color(name+' binding blue','285EAA') if 'RA Code' in name else red
        box(name+' pages',c,(.3,.09,.4),(0,0,-.12),ivory,root)
        for y in (-.06,.06): box(name+' cover',c,(.33,.025,.43),(0,y,-.12),cover,root)
    elif kind=='phone':
        box(name+' case',c,(.13,.035,.25),(0,0,-.05),red,root)
        box(name+' screen',c,(.11,.01,.21),(0,-.025,-.05),gold,root)
    elif kind=='mug':
        cyl(name+' cup',c,.075,.16,(0,0,-.06),ivory,root)
    elif kind=='staff':
        line_curve(name+' crook',c,[(0,0,-.45),(0,0,.4),(.06,0,.55),(.18,0,.58),(.27,0,.48)],ivory,.035,root)
        for z in (-.4,-.2,0,.2,.35):cyl(name+' stripe',c,.037,.075,(0,0,z),red,root)
    elif kind=='bag':
        box(name+' peppermint bag',c,(.22,.13,.25),(.16,0,-.15),red,root,bevel=.025)
        for dx in (.09,.16,.23):cyl(name+' candy in bag',c,.012,.24,(dx,0,.02),ivory,root)
    elif kind=='tape':
        rig.torus(name+' roll',c,.07,.025,(0,0,0),ivory,root,rot=(math.pi/2,0,0))
    elif kind=='keys':
        rig.torus(name+' ring',c,.028,.006,(0,0,0),gold,root)
        box(name+' key shaft',c,(.018,.07,.009),(0,-.058,0),gold,root,bevel=.003)
        box(name+' key tooth',c,(.035,.012,.01),(.008,-.085,0),gold,root,bevel=.002)
    return root


def animate(cast,car):
    groups={
      'L01':['MrsClaus','Wayne','KC','Mir'], 'L02':['Caldie','Wayne','Terry','KC'],
      'L03':['Wayne','Caldie','Terry','StudentA','StudentB'], 'L04':['Terry','Wayne','Caldie','StudentA','StudentB'],
      'L05':['Wayne','KC','Mir','Michael','Terry'], 'L06a':['Mir','Michael','Wayne'],
      'L06b':['Michael','Mir','Wayne'], 'L07':['Wayne','KC','Mir','Michael'],
      'L08':['MrsClaus','Wayne','KC','Mir'], 'L09':['MrsClaus','Wayne','KC','Michael'],
      'L10':['MrM','KC','Mir','Michael','Terry'],
      'L11':['KC','Mir','Michael','Terry','Caldie'], 'L12':['KC','Mir','Michael','Terry','Caldie']}
    shots=Coverage(bpy.context.scene,shakes=[(P['beats']['bell'],.035),(P['beats']['portal_close'],.04)])
    slots=[(0,1.5),(2.1,2.8),(-2.3,3.2),(4.4,4),(-4.4,4.2)]
    segments=[]
    for row in P['lines']:
        first=row['f0']; last=next((r['f0'] for r in P['lines'] if r['f0']>=row['f1']),END)
        segments.append((first,last,row))
        group=groups[row['id']]
        if row['id']=='L12':group=[]
        speaker={'Mrs. Claus':'MrsClaus','Mr. M':'MrM'}.get(row['speaker'],row['speaker'])
        if row['vo']: speaker='MrsClaus' if row['id']=='L01' else 'KC'
        order=([speaker]+[n for n in group if n!=speaker]) if group else []
        exterior=row['id'] in ('L11','L12')
        for name,actor in cast.items():
            for ob in (actor['Root'],*actor['Root'].children_recursive):
                A.key(ob,'hide_render',first,name not in group,'CONSTANT')
                A.key(ob,'hide_viewport',first,name not in group,'CONSTANT')
                if ob.type=='MESH':ob['actor']=name
            if name not in group: continue
            i=order.index(name);x,y=slots[i]; x+=35 if exterior else 0
            if name.startswith('Student'):x,y=(-1.5 if name=='StudentA' else 1.5),5.6
            if exterior: y-=2.5
            A.place(actor,first,x,y,0,z=.025)
            A.pose(actor,first,interp='CONSTANT',ArmR=(-18,10,0),ArmL=(-12,-10,0))
            # Continuing active reactions, keyed at six-frame intervals.
            for f in range(first,last,6):
                t=(f-first)/30; phase=i*1.7
                A.key(actor['Head'],'rotation_euler',f,A.rad((3*math.sin(t*4+phase),0,6*math.sin(t*3+phase))))
                A.key(actor['Torso'],'rotation_euler',f,A.rad((3*math.sin(t*3+phase),0,2*math.cos(t*4+phase))))
                for side,sign in (('R',1),('L',-1)):
                    reach=(-48 if name==speaker else -17)+12*math.sin(t*5+phase+sign)
                    A.key(actor['Arm'+side],'rotation_euler',f,A.rad((reach,sign*15,sign*3)))
        if row['id'] in ('L01','L08','L09'):
            mr,wa=cast['MrsClaus'],cast['Wayne']
            lift=first if row['id']!='L08' else at('L08',.48)
            for f in range(first,last,3):
                t=(f-first)/max(1,last-first)
                if row['id']=='L09':
                    pos=Vector((0,1.5+4*t,.025+.15*math.sin(t*math.pi)))
                    A.key(mr['Root'],'location',f,pos)
                else: pos=Vector((0,1.5,.025))
                if f>=lift:
                    A.key(wa['Root'],'location',f,pos+Vector((.6,.5,2.35)))
                    A.key(wa['Root'],'rotation_euler',f,(0,math.radians(73),0))
                elif row['id']=='L08':
                    u=max(0,(f-(lift-15))/15)
                    A.key(wa['Root'],'location',f,Vector((2.1,2.8,.025)).lerp(pos+Vector((.6,.5,2.35)),u))
                    A.key(wa['Root'],'rotation_euler',f,(0,math.radians(73*u),0))
        if exterior:
            A.key(car,'location',first,(35,3.6,.02),'CONSTANT')
            if row['id']=='L12':
                A.key(car,'location',last-4,(35,15,.02),'CONSTANT')
                A.set_interp(car,'location',first,'BEZIER')
        count=max(1,round((last-first)/60))
        for j in range(count):
            a=first+round((last-first)*j/count);b=first+round((last-first)*(j+1)/count)
            style=ECU if j%2==0 and row['id'] not in ('L01','L08','L09','L12') else (WIDE if j%2==0 else TRACK)
            if shots.shots and shots.shots[-1]['style']==style: style=OTS
            x=35 if exterior else 0
            if style==ECU:
                pos=(x,-.55,1.55);target=(x,1.5-(2.5 if exterior else 0),1.43)
                if exterior: pos=(x,-3.1,1.55)
                lens=75
            elif row['id'] in ('L01','L08','L09'):
                pos=(-.1,-3.1,.85);target=(.7,1.9,1.78);lens=30
            elif row['id']=='L12':
                pos=(31,-3.5,1.5);target=(35,6,1);lens=32
            else:
                pos=(x-.45,-1.6 if not exterior else -4.0,1.5)
                target=(x,1.8 if not exterior else -1,1.1);lens=45
            cam=shots.shot(a,b,style,row['id']+' '+str(j+1),pos,target,lens,
                to=tuple(Vector(pos)+Vector((.06,.08,0))))
            shots.shots[-1].update(subject=speaker if group else None,ots=True)
    # The second bell shot shows the pickup at the donation bin.
    pickup_shot=next(s for s in shots.shots if s['context']=='L05 2')
    a,b=pickup_shot['f0'],pickup_shot['f1']
    A.place(cast['Wayne'],a,5.5,5.1,180,z=.025)
    A.place(cast['Wayne'],b-1,5.5,5.1,180,z=.025)
    for frame in range(a,b):
        A.key(cast['Wayne']['ArmR'],'rotation_euler',frame,A.rad((-90,5,0)))
    camera=bpy.data.objects[pickup_shot['camera']]
    camera.animation_data_clear();camera.data.animation_data_clear()
    camera.location=(5.9,6.9,1.75)
    camera.rotation_euler=(Vector((5.6,5.1,1.15))-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.lens=28
    # Explicit end match, with the opening's blocking and lens.
    last=END-1
    firstcam=bpy.data.objects[shots.shots[0]['camera']]
    finalcam=bpy.data.objects[shots.shots[-1]['camera']]
    bpy.context.scene.frame_set(1)
    position=firstcam.location.copy();rotation=firstcam.rotation_euler.copy();lens=firstcam.data.lens
    # The final three-frame loop image recalls the opening after the punchline.
    cut=END-3
    for frame in (cut,END-1):
        A.key(finalcam,'location',frame,position,'CONSTANT')
        A.key(finalcam,'rotation_euler',frame,rotation,'CONSTANT')
        A.key(finalcam.data,'lens',frame,lens,'CONSTANT')
    for name,actor in cast.items():
        for ob in (actor['Root'],*actor['Root'].children_recursive):
            A.key(ob,'hide_render',cut,name not in groups['L01'],'CONSTANT')
            A.key(ob,'hide_viewport',cut,name not in groups['L01'],'CONSTANT')
        bpy.context.scene.frame_set(1)
        for part in ('Root','Torso','Head','ArmR','ArmL','LegR','LegL'):
            for prop in ('location','rotation_euler'):
                value=getattr(actor[part],prop).copy()
                A.key(actor[part],prop,cut,value,'CONSTANT')
    return shots.shots


def stakes(shots):
    c=coll('EP32 progressive stakes labels')
    ink=emit_mat('HUD cream',rig.srgb('FFF0B8'),1)
    backing=emit_mat('HUD dark teal',rig.srgb('173C43'),1)
    panels=[(1,at('L05'),'BLIZZARD PORTAL OPEN'),(at('L05'),at('L08'),'WISH BELL  /  RING 1'),
            (at('L08'),at('L11'),'BLIZZARD PORTAL OPEN'),(at('L11'),at('L12'),'NORTH POLE EXPRESS'),
            (at('L12'),END,'COOKIE DEBT  $200')]
    for i,shot in enumerate(shots):
        camera=bpy.data.objects[shot['camera']]
        for j,(a,b,text) in enumerate(panels):
            first,last=max(a,shot['f0']),min(b,shot['f1'])
            if first>=last:continue
            bpy.context.scene.frame_set(first)
            factor=32/camera.data.lens
            obj=label(c,f'STAKES_LABEL_{i}_{j}',text,(0,.82*factor,-2),.065*factor,ink,camera)
            panel=box(f'Stakes backing {i}_{j}',c,(1.04*factor,.11*factor,.002),(0,.82*factor,-2.01),backing,camera,bevel=.01)
            show(panel,(first,last))
            show(obj,(first,last))
            A.key(obj,'scale',first,(.85,.85,.85))
            A.key(obj,'scale',min(first+6,last-1),(1,1,1))


def prop_windows(root,*windows):
    for ob in (root,*root.children_recursive):
        for curve in list(A.fcurves(ob)):
            if curve.data_path in ('hide_render','hide_viewport'):
                for layer in ob.animation_data.action.layers:
                    for strip in layer.strips:
                        for bag in strip.channelbags:
                            if curve in list(bag.fcurves):bag.fcurves.remove(curve)
    show(root,*windows)


def key_handoff(cast):
    scene=bpy.context.scene
    release,catch=at('L10',.75),at('L10',.95)
    held=handprop(cast['MrM'],'L','Mr M car keys','keys')
    received=handprop(cast['KC'],'R','KC received car keys','keys')
    flying=handprop(cast['MrM'],'L','Flying car keys','keys')
    held.location=received.location=(0,0,-.08)
    flying.parent=None
    for obj in flying.children_recursive:
        if obj.type=='MESH':obj['solid']=True
    for f in range(release-12,release+9):
        progress=(f-release+12)/12 if f<=release else (f-release)/8
        angle=-40-40*progress if f<=release else -80+65*progress
        A.key(cast['MrM']['ArmL'],'rotation_euler',f,A.rad((angle,-15,70)))
    scene.frame_set(release)
    start=cast['MrM'].hand('L').matrix_world@Vector((0,0,-.08))
    start_rotation=cast['MrM'].hand('L').matrix_world.to_quaternion()
    scene.frame_set(catch)
    finish=cast['KC'].hand('R').matrix_world@Vector((0,0,-.08))
    finish_rotation=cast['KC'].hand('R').matrix_world.to_quaternion()
    for f in range(release,catch+1):
        t=(f-release)/(catch-release)
        position=start.lerp(finish,t)+Vector((0,0,.22*math.sin(math.pi*t)))
        A.key(flying,'location',f,position,'LINEAR')
        rotation=start_rotation.slerp(finish_rotation,t).to_euler()
        rotation.z+=t*math.tau
        A.key(flying,'rotation_euler',f,rotation,'LINEAR')
    prop_windows(held,(at('L10'),release))
    prop_windows(flying,(release,catch))
    prop_windows(received,(catch,at('L12')))


def main():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene
    scene.frame_start=1;scene.frame_end=END-1
    sets.world_and_render(scene)
    scene.eevee.use_raytracing=False;scene.eevee.use_fast_gi=False;scene.eevee.taa_render_samples=16
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.26
    scene.render.dither_intensity=0
    lobby,exterior,car=environment()
    cast,_=build_cast();cast['Terry']=rig.build('Terry');cast['MrM']=rig.build('MrM');cast['MrsClaus']=new_claus()
    for name,shirt,pants,hair in (('StudentA','355FA2','E2D2AA','waves'),('StudentB','94364C','25344A','tousled')):
        rig.SKIN[name]=rig.srgb('A97052')
        rig.CAST[name]=dict(rig.CAST['Toby'],shirt=rig.srgb(shirt),pants=rig.srgb(pants),hair=hair,stripes=None,checks=None,slippers=False)
        cast[name]=rig.build(name)
    candy=handprop(cast['Wayne'],'L','Wayne stolen peppermint','candy')
    phone=handprop(cast['Wayne'],'R','Wayne photo phone','phone')
    pocket_phone=handprop(cast['Wayne'],'R','Wayne pocketed phone','phone')
    pocket_phone.parent=cast['Wayne']['Torso'];pocket_phone.location=(.28,-.21,.15)
    bell=handprop(cast['Wayne'],'R','Golden Wish Bell','bell')
    handprop(cast['Mir'],'R','Mir scanner','phone')
    handprop(cast['Michael'],'L','Michael RA Code','book')
    handprop(cast['KC'],'L','Business Law 800 pages','book')
    handprop(cast['MrM'],'R','Mr M coffee','mug')
    handprop(cast['MrsClaus'],'R','Mrs Claus peppermint staff','staff')
    handprop(cast['Terry'],'R','Terry tape','tape')
    bag=handprop(cast['Wayne'],'L','Caldie missing candy bag','bag')
    shots=animate(cast,car)
    stakes(shots)
    prop_windows(candy,(at('L02'),at('L05')));prop_windows(phone,(at('L03'),at('L05')))
    prop_windows(pocket_phone,(at('L05'),at('L10')))
    pickup=next(s['f0']+12 for s in shots if s['context']=='L05 2')
    prop_windows(bell,(1,at('L02')),(pickup,at('L10')),(END-3,END))
    prop_windows(bag,(1,at('L10')),(END-3,END))
    key_handoff(cast)
    fx=coll('EP32 blizzard and candy cane portal')
    red=emit_mat('Portal red',rig.srgb('F14A65'),1.5);white=emit_mat('Portal ice',rig.srgb('CDEFFF'),1.4)
    portal=empty('North Pole portal ring',fx,(0,5.7,2.3))
    for i in range(48):
        a=i*math.tau/48
        sphere('Candy cane portal segment',fx,.15,(1.8*math.cos(a),0,2*math.sin(a)),red if i%2 else white,portal,segs=10)
    show(portal,(1,at('L02')),(at('L07',1),at('L10')),(END-3,END))
    rng=random.Random(32)
    for i in range(85):
        x,y,z=rng.uniform(-3.5,3.5),rng.uniform(-.5,5),rng.uniform(.3,4)
        flake=sphere('Blizzard snow',fx,.022,(x,y,z),white,segs=6)
        show(flake,(1,at('L02')),(at('L07',1),at('L10')),(END-3,END))
        for f in range(1,END,12): A.key(flake,'location',f,(x+.12*math.sin(f/15+i),y,(z-f*.016)%4),'LINEAR')
    for name,frame in P['beats'].items():scene.timeline_markers.new(name,frame=frame)
    faces=A.Faces(cast,END)
    for row in P['lines']:
        who={'Mrs. Claus':'MrsClaus','Mr. M':'MrM'}.get(row['speaker'],row['speaker'])
        faces.expr(who,row['f0'],row['f1'],eyes=4 if who in ('Caldie','Michael') else 0,mouth=3)
        faces.lipsync(who,str(AUD/row['file']),row['start'])
    for who,lid,eyes in (('Wayne','L03',7),('Terry','L04',7),('Mir','L06a',5),('Michael','L06b',4),('Wayne','L07',7),('MrM','L10',3),('KC','L11',4)):
        faces.expr(who,at(lid),at(lid,1)-1,eyes=eyes)
    faces.expr('Wayne',1,at('L02')-1,eyes=5,mouth=5)
    faces.expr('Wayne',at('L08'),at('L10')-1,eyes=5,mouth=5)
    faces.finalize()
    from kc.sets_ep08 import smooth_materials
    smooth_materials()
    scene_audio(scene,P,AUD,'EP32')
    scene['episode']='EP32';scene['shots']=json.dumps(shots);scene['program_end']=END
    bpy.data.objects[shots[0]['camera']]['shots']=json.dumps(shots)
    scene['review_frames']=json.dumps([s['f0'] for s in shots])
    scene.frame_set(1);scene.camera=bpy.data.objects[shots[0]['camera']]
    scene.render.image_settings.file_format='PNG'
    bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'ep32.blend'))
    (REPORT/'build.log').write_text(f'Built {END-1} frames, {len(shots)} shots',encoding='utf-8')


if __name__=='__main__':
    REPORT.mkdir(exist_ok=True,parents=True)
    try:main()
    except Exception:
        (REPORT/'build.log').write_text(traceback.format_exc(),encoding='utf-8')
        raise
