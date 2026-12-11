"""EP33 action adaptation with frame-baked stunts and marker-bound coverage."""
import json, math, random, sys, traceback
from pathlib import Path
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import ep32 as previous
from kc import anim as A, rig, sets
from kc.acting_ep18 import build_cast
from kc.camera_ep12 import Coverage, WIDE, ECU, TRACK, OTS
from kc.effects_ep12 import show
from kc.util import box, coll, cyl, sphere, empty, emit_mat
from kc.sets_ep04 import color, light, solid
from kc.sets_ep06 import label
from kc.props_ep18 import line_curve
from ep12 import scene_audio
ROOT=HERE.parents[1];AUD=ROOT/'Audio/EP33';REPORT=HERE/'renders/EP33'
P=json.loads((AUD/'timeline.json').read_text(encoding='utf-8'));END=P['end']
ROWS={r['id']:r for r in P['lines']}
def at(lid,t=0):
 r=ROWS[lid];return r['f0']+round((r['f1']-r['f0'])*t)
def visible(root,a,b):show(root,(a,b))
def custom_cast():
 cast,_=build_cast();cast['Terry']=rig.build('Terry');cast['MrsClaus']=previous.new_claus()
 rig.SKIN['Santa']=rig.srgb('F5D0B5')
 rig.CAST['Santa']=dict(rig.CAST['Wayne'],face='dean',hair='none',hair_col=rig.srgb('FFFFFF'),shirt=rig.srgb('DC2626'),pants=rig.srgb('DC2626'),shoes=rig.srgb('171C26'),sole=rig.srgb('171C26'),lanyard=False,sleeves='long',tall=1.2)
 rig.CAST['Santa'].pop('cuffs',None)
 santa=cast['Santa']=rig.build('Santa');c=santa['Root'].users_collection[0]
 fur=color('Santa white fur','FFF7E5');red=color('Santa hat red','DC2626')
 belt=color('Santa black belt','171C26');gold=color('Santa belt buckle','EBC85B',metal=.65)
 box('Santa belt front',c,(.75,.025,.1),(0,-.21,.2),belt,santa['Torso'])
 box('Santa buckle',c,(.14,.035,.12),(0,-.23,.2),gold,santa['Torso'])
 sphere('Santa beard',c,.21,(0,-.16,-.04),fur,santa['Head'],scale=(1,.5,.5))
 cyl('Santa hat crown',c,.19,.25,(0,0,.48),red,santa['Head'])
 cyl('Santa hat rim',c,.205,.055,(0,0,.37),fur,santa['Head'])
 sphere('Santa pompom',c,.07,(.13,0,.64),fur,santa['Head'])
 for side in ('R','L'):
  gun=previous.handprop(santa,side,'Santa peppermint blaster '+side,'phone')
  box('Blaster barrel '+side,c,(.08,.30,.08),(0,-.18,-.04),red,gun)
  for y in (-.1,-.18,-.26):box('Blaster white stripe',c,(.083,.035,.083),(0,y,-.04),fur,gun)
 for i in range(2):
  name='Elf'+str(i+1);rig.SKIN[name]=rig.srgb('D6A579')
  rig.CAST[name]=dict(rig.CAST['Toby'],hair='waves',shirt=rig.srgb('23966F' if i==0 else 'A92D47'),pants=rig.srgb('36516D'),stripes=None,checks=None,slippers=False,tall=.75)
  cast[name]=rig.build(name)
 return cast
def scenery():
 lobby,lot,car=previous.environment()
 for obj in list(lobby.objects):bpy.data.objects.remove(obj,do_unlink=True)
 for obj in list(lot.objects):
  if 'Miller' in obj.name and obj.type=='FONT':obj.data.body='SANTA WORKSHOP'
 c=coll('EP33 workshop action props');snow=color('North Pole snow','E5F6FF');green=color('Workshop green','267755');red=color('Workshop red','BE2944')
 for x,y in ((27,1),(43,2),(27,7),(43,7)):
  bank=sphere('Snowbank cover',c,1,(x,y,.35),snow,scale=(1.5,1,.5));bank['solid']=True
 solid('Toy conveyor belt',c,(1.2,4,.18),(31,3,1.1),green)
 for y in (1.4,2.1,2.8,3.5,4.2):solid('Toy conveyor roller',c,(1.3,.10,.10),(31,y,1.22),red)
 for x in (33.8,36.2):solid('Open window jamb',c,(.12,.15,2.6),(x,7.8,2.05),green)
 for z in (.8,3.3):solid('Open window rail',c,(2.5,.15,.12),(35,7.8,z),green)
 for x in (32.8,37.2):box('Workshop door pillar',c,(.2,.3,3.3),(x,7.8,1.65),green)
 label(c,'Workshop sign','NORTH POLE TOY WORKS',(35,7.85,3.9),.25,red,rotation=(math.pi/2,0,0))
 light(c,'Courtyard warm face key',(35,-5,6),(35,3,1.5),1900,9,(1,.89,.77))
 light(c,'Workshop warm window fill',(35,8,4),(35,3,1.5),1100,7,(1,.86,.67))
 light(c,'Workshop rescue face key',(35,6,4),(35,10,1.5),1200,6,(1,.9,.78))
 deer=empty('Flying reindeer',c)
 brown=color('Reindeer coat','825235');horn=color('Reindeer antlers','D6BB86')
 box('Reindeer body',c,(.5,1.3,.5),(0,0,.8),brown,deer,bevel=.12)
 box('Reindeer neck',c,(.35,.3,.65),(0,-.55,1.2),brown,deer)
 box('Reindeer head',c,(.42,.6,.36),(0,-.75,1.55),brown,deer,bevel=.08)
 box('Reindeer rear saddle',c,(.5,.08,.36),(0,.24,1.23),red,deer,bevel=.01)
 for x in (-.23,.23):
  for y in (-.4,.4):box('Reindeer leg',c,(.1,.13,.65),(x,y,.35),brown,deer)
  line_curve('Reindeer antler',c,[(x,-.6,1.7),(x,-.55,2.1),(x*2,-.55,2.3)],horn,.025,deer)
 for obj in deer.children_recursive:
  if obj.type=='MESH':obj['solid']=True
 return car,deer,c
def main():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 scene=bpy.context.scene;scene.frame_start=1;scene.frame_end=END-1
 sets.world_and_render(scene);scene.eevee.use_raytracing=False;scene.eevee.use_fast_gi=False;scene.eevee.taa_render_samples=12
 scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.26;scene.render.dither_intensity=0
 car,deer,c=scenery();car.location=(31,-3.5,.02);cast=custom_cast()
 book=previous.handprop(cast['KC'],'L','KC Business Law shield','book')
 code=previous.handprop(cast['Michael'],'L','Michael RA Code','book')
 bell=previous.handprop(cast['Michael'],'R','Recovered Wish Bell','bell')
 phone=previous.handprop(cast['KC'],'R','Dean phone call','phone')
 visible(bell,at('L08b'),at('L10a'));visible(phone,at('L11'),at('L08a'))
 groups={'L01':['Santa','KC','Mir','Michael','Caldie'],'L02':['Wayne','KC','Santa'],'L03':['Santa','KC','Mir','Michael'],'L04a':['KC','Mir','Santa'],'L04b':['Mir','Santa','KC'],'L05':['Michael','Santa','KC'],'L06':['Santa','KC','Mir','Michael'],'L06a':['KC','Mir','Michael','Santa'],'L07':['Caldie','Elf1','Elf2','Santa','Mir'],'L07a':['Mir','Caldie','KC','Michael'],'L11':['KC','Mir','Michael','Caldie'],'L08a':['KC','Mir','Michael','Santa'],'L08b':['Michael','MrsClaus','Wayne'],'L09':['MrsClaus','Santa','Wayne'],'L10a':['Wayne','KC','Terry'],'L10b':['Terry','Wayne','KC'],'L12':['Wayne','Santa','KC']}
 coverage=Coverage(scene,shakes=[(at('L06'),.045),(at('L08b',1),.06)])
 action={'L01','L05','L06','L06a','L07','L07a','L08a','L08b','L12'}
 motions=[];deer_windows=[]
 for index,row in enumerate(P['lines']):
  a=row['f0'];b=P['lines'][index+1]['f0'] if index+1<len(P['lines']) else END
  who={'Santa Claus':'Santa','Mrs. Claus':'MrsClaus','Dean Vance':'KC'}.get(row['speaker'],row['speaker'])
  group=groups[row['id']];order=[who]+[n for n in group if n!=who]
  if row['id']=='L01':order=['Santa','KC','Mir','Michael','Caldie']
  for name,actor in cast.items():
   for obj in (actor['Root'],*actor['Root'].children_recursive):
    A.key(obj,'hide_render',a,name not in group,'CONSTANT');A.key(obj,'hide_viewport',a,name not in group,'CONSTANT')
    if obj.type=='MESH':obj['actor']=name
   if name not in group:continue
   i=order.index(name);x,y=((35,1),(32.6,2.5),(37.5,3.2),(30,6.8),(40,5))[i]
   if row['id']=='L02' and name=='Wayne':x,y=35,9
   if row['id']=='L08b':x,y={'Michael':(35,9.5),'MrsClaus':(37.5,9.5),'Wayne':(32.6,9.5)}[name]
   A.place(actor,a,x,y,0,z=.025)
   for f in range(a,b,3):
    t=(f-a)/max(1,b-a-1);phase=f/30+i
    A.key(actor['Head'],'rotation_euler',f,A.rad((4*math.sin(phase*4),0,5*math.sin(phase*3))),'LINEAR')
    A.key(actor['Torso'],'rotation_euler',f,A.rad((4*math.sin(phase*4),0,3*math.cos(phase*3))),'LINEAR')
    for side,sign in (('R',1),('L',-1)):
     A.key(actor['Arm'+side],'rotation_euler',f,A.rad((-40+15*math.sin(phase*5+sign),sign*12,0)),'LINEAR')
    if row['id'] in action and name in ('KC','Mir','Michael','Caldie'):
     position=Vector((x+1.0*math.sin(t*math.pi),y+2.8*t,.025))
     stunt='run'
     if row['id']=='L06a':
      position.z+=.65*math.sin(math.pi*t);stunt='dive'
      A.key(actor['Torso'],'rotation_euler',f,A.rad((65*math.sin(math.pi*t),0,100*math.sin(math.pi*t))),'LINEAR')
      if name=='KC':position=Vector((35-2*t,1-2*t,.025+.65*math.sin(math.pi*t)))
      if name=='Mir':
       position=Vector((32.6-1.6*math.sin(math.pi*t),2.5+2.8*t,.025))
       slide=min(1,t/.12,(1-t)/.12)
       A.key(actor['Torso'],'rotation_euler',f,A.rad((-90*slide,0,0)),'LINEAR')
       for side,sign in (('R',1),('L',-1)):A.key(actor['Arm'+side],'rotation_euler',f,A.rad((60,sign*10,0)),'LINEAR')
     elif row['id']=='L07a' and name=='Mir':
      stunt='slide'
      A.key(actor['Torso'],'rotation_euler',f,A.rad((-65*math.sin(math.pi*t),0,0)),'LINEAR')
     elif row['id']=='L08a':
      position.z+=1.3*math.sin(math.pi*t);stunt='boost and vault'
      if name=='Michael':position=Vector((35,4.3+5.2*t,.025+1.5*math.sin(math.pi*t)))
     elif row['id']=='L08b' and name=='Michael':
      position=Vector((35,9.5,.025));stunt='ring recovered bell'
     A.key(actor['Root'],'location',f,position,'LINEAR')
     for side,sign in (('R',1),('L',-1)):
      A.key(actor['Leg'+side],'rotation_euler',f,A.rad((sign*28*math.sin(phase*9),0,0)),'LINEAR')
   if row['id'] in action and name in ('KC','Mir','Michael','Caldie'):motions.append(dict(line=row['id'],actor=name,action=stunt))
  santa=cast['Santa']
  airborne=row['id'] in ('L01','L05','L06','L06a','L07')
  if airborne:deer_windows.append((a,b))
  for f in range(a,b,3):
   t=(f-a)/max(1,b-a-1)
   if airborne:
    pos=Vector((35+3*math.sin(t*math.pi*2),6,1.0+.2*math.sin(f/9)))
    A.key(deer,'location',f,pos,'LINEAR');A.key(santa['Root'],'location',f,pos+Vector((0,0,.7)),'LINEAR')
    A.key(santa['Torso'],'rotation_euler',f,(0,0,0),'LINEAR')
    A.key(santa['LegR'],'rotation_euler',f,A.rad((-80,0,-35)),'LINEAR');A.key(santa['LegL'],'rotation_euler',f,A.rad((-80,0,35)),'LINEAR')
  for name in group:
   for prop in ('location','rotation_euler'):
    A.key(cast[name]['Root'],prop,b-1,A.cur(cast[name]['Root'],prop,b-1),'CONSTANT')
  if airborne:A.key(deer,'location',b-1,A.cur(deer,'location',b-1),'CONSTANT')
  count=max(1,math.ceil((b-a)/65))
  for j in range(count):
   first=a+round((b-a)*j/count);last=a+round((b-a)*(j+1)/count)
   hero=who if row['id']!='L01' else 'Santa'
   is_action=row['id'] in action
   style=TRACK if is_action else (ECU if j%2==0 else OTS)
   if coverage.shots and coverage.shots[-1]['style']==style:style=WIDE if is_action else TRACK
   lens=30 if is_action else (75 if style==ECU else 44)
   def follow(f,t,actor=cast[hero],active=is_action):
    pos=Vector(A.cur(actor['Root'],'location',f));height=2.05 if hero=='MrsClaus' else (1.7 if hero=='Santa' else 1.35)
    camera_height=height+.2 if not active else 1.0
    return pos+Vector((-.6,-5 if active else -1.9,camera_height)),pos+Vector((0,0,height))
   cam=coverage.shot(first,last,style,row['id']+' action '+str(j+1),(0,0,0),(0,1,0),lens,track=follow)
   coverage.shots[-1].update(subject=hero,ots=style==OTS,stunt=is_action)
 # Every beam is a visible moving projectile with an impact window.
 glow=emit_mat('North Pole laser red',rig.srgb('FF374D'),2);white=emit_mat('Snowball white',rig.srgb('D7F4FF'),1)
 rng=random.Random(33)
 for i in range(48):
  first=at('L06')+i*max(3,(at('L08b')-at('L06'))//48);last=min(first+18,at('L08b',1))
  if first>=last:continue
  bolt=box('Laser bolt',c,(.035,.6,.035),(0,0,0),glow);bolt['noclip']=True;visible(bolt,first,last)
  x=31+rng.random()*8
  A.key(bolt,'location',first,(x,7,2.2),'LINEAR');A.key(bolt,'location',last-1,(x,-2,.6),'LINEAR')
 for i in range(8):
  first=1+i*12
  bolt=box('Hook laser bolt',c,(.04,.8,.04),(0,0,0),glow);bolt['noclip']=True;visible(bolt,first,first+18)
  A.key(bolt,'location',first,(34.5+i%2,5,2.4),'LINEAR');A.key(bolt,'location',first+17,(34+i%2,-1,.8),'LINEAR')
 fire=emit_mat('Burna flame orange',rig.srgb('FF862E'),2)
 for i in range(12):
  flame=sphere('Caldie Burna flame',c,.12,(.5*math.cos(i*math.tau/12),.35*math.sin(i*math.tau/12),.7),fire,cast['Caldie']['Root'],scale=(.5,.5,3),segs=8)
  flame['noclip']=True;visible(flame,at('L07'),at('L09'))
 for i in range(2):
  first=at('L07',.25+i*.35);last=first+18
  snowball=sphere('Caldie thrown snowball',c,.24,(0,0,0),white);snowball['noclip']=True;visible(snowball,first,last)
  scene.frame_set(first);origin=cast['Caldie'].hand('R').matrix_world.translation.copy()
  scene.frame_set(last-1);target=cast['Elf'+str(i+1)].hand('R').matrix_world.translation.copy()
  for f in range(first,last):
   t=(f-first)/17;A.key(snowball,'location',f,origin.lerp(target,t)+Vector((0,0,.6*math.sin(math.pi*t))),'LINEAR')
  gun=previous.handprop(cast['Elf'+str(i+1)],'R','Elf blaster '+str(i),'phone')
  previous.prop_windows(gun,(at('L07'),last))
  dropped=previous.handprop(cast['Elf'+str(i+1)],'R','Knocked blaster '+str(i),'phone');dropped.parent=None
  for obj in dropped.children_recursive:
   if obj.type=='MESH':obj['solid']=True
  visible(dropped,last,at('L07a'))
  for f in range(last,at('L07a'),3):
   t=min(1,(f-last)/24)
   A.key(dropped,'location',f,target+Vector(((i*2-1)*2*t,-.3-1.5*t,.4*math.sin(math.pi*t))),'LINEAR')
   A.key(dropped,'rotation_euler',f,(t*math.tau,0,t*3),'LINEAR')
 for i in range(12):
  spark=sphere('Bell shockwave spark',c,.08,(0,0,0),white,segs=8);spark['noclip']=True
  first=at('L08b',1);visible(spark,first,min(first+18,END))
  angle=i*math.tau/12
  A.key(spark,'location',first,(35,3,1.4),'LINEAR');A.key(spark,'location',first+17,(35+4*math.cos(angle),3+4*math.sin(angle),1.4),'LINEAR')
 # Progressive camera-space stakes cards.
 ink=emit_mat('EP33 HUD lettering',rig.srgb('FFF1BA'),1);back=emit_mat('EP33 HUD background',rig.srgb('193946'),1)
 for i,s in enumerate(coverage.shots):
  cam=bpy.data.objects[s['camera']];scene.frame_set(s['f0']);factor=32/cam.data.lens
  text='SANTA RAGE 100%' if s['f0']<at('L06') else ('LASER CROSSFIRE MAX' if s['f0']<at('L07') else ('BURNA MODE ACTIVE' if s['f0']<at('L08b',1) else 'WISH REVERSED'))
  hud=label(c,'STAKES_LABEL_'+str(i),text,(0,.82*factor,-2),.065*factor,ink,cam)
  panel=box('HUD panel',c,(1.04*factor,.11*factor,.002),(0,.82*factor,-2.01),back,cam)
  visible(hud,s['f0'],s['f1']);visible(panel,s['f0'],s['f1'])
 previous.prop_windows(bell,(at('L08b'),at('L10a')))
 previous.prop_windows(phone,(at('L11'),at('L08a')))
 # Bind the closing loop to the opening camera and body poses.
 scene.frame_set(1)
 opening=bpy.data.objects[coverage.shots[0]['camera']]
 pose={name:{part:(actor[part].location.copy(),actor[part].rotation_euler.copy()) for part in ('Root','Torso','Head','ArmR','ArmL','LegR','LegL')} for name,actor in cast.items()}
 camera_pose=(opening.location.copy(),opening.rotation_euler.copy(),opening.data.lens)
 deer_pose=deer.location.copy()
 ending=bpy.data.objects[coverage.shots[-1]['camera']]
 for f in range(END-3,END):
  for name,actor in cast.items():
   for obj in (actor['Root'],*actor['Root'].children_recursive):
    A.key(obj,'hide_render',f,name not in groups['L01'],'CONSTANT');A.key(obj,'hide_viewport',f,name not in groups['L01'],'CONSTANT')
   for part,(loc,rot) in pose[name].items():
    A.key(actor[part],'location',f,loc,'CONSTANT');A.key(actor[part],'rotation_euler',f,rot,'CONSTANT')
  A.key(ending,'location',f,camera_pose[0],'CONSTANT');A.key(ending,'rotation_euler',f,camera_pose[1],'CONSTANT');A.key(ending.data,'lens',f,camera_pose[2],'CONSTANT')
  A.key(deer,'location',f,deer_pose,'CONSTANT')
 show(deer,*deer_windows,(END-3,END))
 coverage.shots[-1]['f1']=END-3
 loop_camera=opening.copy();loop_camera.data=opening.data.copy();loop_camera.animation_data_clear();loop_camera.data.animation_data_clear()
 scene.collection.objects.link(loop_camera);loop_camera.name='CAM_LOOP'
 loop_camera.location=camera_pose[0];loop_camera.rotation_euler=camera_pose[1];loop_camera.data.lens=camera_pose[2]
 marker=scene.timeline_markers.new('Opening match',frame=END-3);marker.camera=loop_camera
 coverage.shots.append(dict(f0=END-3,f1=END,style=WIDE,context='LOOP',camera=loop_camera.name,subject='Santa',stunt=True))
 faces=A.Faces(cast,END)
 for row in P['lines']:
  who={'Santa Claus':'Santa','Mrs. Claus':'MrsClaus','Dean Vance':None}.get(row['speaker'],row['speaker'])
  if who:
   faces.expr(who,row['f0'],row['f1'],eyes=4 if row['id'] in action else 0,mouth=3)
   faces.lipsync(who,str(AUD/row['file']),row['start'])
 faces.finalize();scene_audio(scene,P,AUD,'EP33')
 from kc.sets_ep08 import smooth_materials
 smooth_materials()
 for name,frame in P['beats'].items():scene.timeline_markers.new(name,frame=frame)
 scene['episode']='EP33';scene['shots']=json.dumps(coverage.shots);scene['action_manifest']=json.dumps(motions)
 scene.frame_set(1);scene.camera=bpy.data.objects[coverage.shots[0]['camera']]
 bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'ep33.blend'))
 (REPORT/'build.log').write_text(f'Built {END-1} frames, {len(coverage.shots)} shots, {len(motions)} stunt performances',encoding='utf-8')
if __name__=='__main__':
 try:main()
 except Exception:
  (REPORT/'build.log').write_text(traceback.format_exc(),encoding='utf-8');raise
