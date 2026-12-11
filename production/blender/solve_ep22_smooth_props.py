"""Find smooth whole-window prop offsets; avoid framewise collision push oscillation."""
import bpy,json,sys,math,traceback,numpy as np
from pathlib import Path
from mathutils import Matrix,Vector
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from kc import anim as A
from repair_ep22_fix import key_vectors,moved
from contacts_ep26 import bounds,penetration
S=bpy.context.scene;O=H/'renders/EP22/smooth-review';C=np.load(O/'delivered-motion.npz');P=json.loads((H/'renders/EP22/fix-review/fixed-timeline.json').read_text());OLD=json.loads((H/'renders/EP22/fix-review/original-ownership.json').read_text());props={k:bpy.data.objects[v] for k,v in json.loads(S['props']).items() if k!='flap'};N=S.frame_end

def sample(ob):
 cs={c.array_index:c for c in A.fcurves(ob) if c.data_path=='location'};return np.array([[cs[i].evaluate(f) if i in cs else ob.location[i] for i in range(3)] for f in range(1,N+1)])
def hidekeys(ob,values):
 ob.hide_render=bool(values[0]);ob.keyframe_insert('hide_render',frame=1);fc=next(c for c in A.fcurves(ob) if c.data_path=='hide_render');fc.keyframe_points.clear();keep=[0]+[i for i in range(1,N) if values[i]!=values[i-1]];fc.keyframe_points.add(len(keep));fc.keyframe_points.foreach_set('co',[v for i in keep for v in (i+1,int(values[i]))])
 for pt in fc.keyframe_points:pt.interpolation='CONSTANT'
 fc.update()
try:
 pos={k:sample(ob) for k,ob in props.items()};live={};meshes={}
 for k,root in props.items():
  held=[OLD['holders'][k][f-1] for f in P['keep_frames']];hidden=np.array([bool(h) and not C['visible|'+h.rsplit('_Hand',1)[0]][i] for i,h in enumerate(held)])
  meshes[k]=[o for o in root.children_recursive if o.type=='MESH']
  for ob in [root,*root.children_recursive]:
   cs=[c for c in A.fcurves(ob) if c.data_path=='hide_render'];v=np.array([bool(round(cs[0].evaluate(f))) if cs else ob.hide_render for f in range(1,N+1)])|hidden;hidekeys(ob,v)
   if ob==root:live[k]=~v
 solids=[o for o in S.objects if o.type=='MESH' and o.get('solid')];body=[o for o in S.objects if o.type=='MESH' and o.get('actor') and o.name.endswith(('TorsoMesh','HeadMesh'))]
 groups=[('sword2',21,21),('sword1',27,27),('note',151,152),('football',494,494),('sword1',821,822),('sword2',1283,1284)];dirs=[]
 for x in (-1,0,1):
  for y in (-1,0,1):
   for z in (0,1):
    if x or y or z:dirs.append(Vector((x,y,z)).normalized())
 for j in range(24):dirs.append(Vector((math.cos(j*math.tau/24),math.sin(j*math.tau/24),0)))
 results=[]
 for key,a,z in groups:
  root=props[key];lo=max(1,a-7);hi=min(N,z+7);context={};weights={}
  for f in range(lo,hi+1):
   if not live[key][f-1]:continue
   if f<a:w=.5-.5*math.cos(math.pi*(f-lo)/(a-lo))
   elif f>z:w=.5+.5*math.cos(math.pi*(f-z)/(hi-z))
   else:w=1
   S.frame_set(f);root.location=pos[key][f-1];bpy.context.view_layer.update();aa=[bounds(o) for o in meshes[key] if not o.hide_render];bs=[]
   if not aa:continue
   lower=Vector(tuple(min(b[3][i] for b in aa)-.55 for i in range(3)));upper=Vector(tuple(max(b[4][i] for b in aa)+.55 for i in range(3)))
   for other in solids+body:
    if other.hide_render:continue
    bb=bounds(other)
    if all(upper[i]>=bb[3][i] and lower[i]<=bb[4][i] for i in range(3)):bs.append(bb)
   context[f]=(aa,bs);weights[f]=w
  order=sorted(context,key=lambda f:0 if a<=f<=z else 1)
  def clear(d):
   for f in order:
    aa,bs=context[f];dd=d*weights[f]
    for bb in aa:
     mv=moved(bb,dd)
     if mv[3].z<min(bb[3].z,.01)-1e-5:return False
     for other in bs:
      if penetration(mv,other):return False
   return True
  choice=Vector()
  if not clear(choice):
   found=False
   for radius in np.arange(.012,.51,.012):
    for direction in dirs:
     d=direction*float(radius)
     if clear(d):choice=d;found=True;break
    if found:break
   assert found,(key,a,z)
  for f in context:pos[key][f-1]+=np.array(choice)*weights[f]
  results.append(dict(prop=key,first=a,last=z,offset=list(choice),distance=choice.length,window=[lo,hi]));(O/'prop-window-clearance.json').write_text(json.dumps(results,indent=2))
 for k,root in props.items():key_vectors(root,'location',pos[k])
 for shot in json.loads(S['shots']):
  cam=bpy.data.objects[shot['camera']]
  if cam.data.type!='ORTHO':continue
  for f in range(shot['f0'],shot['f1']):
   S.frame_set(f);m=props['note'].matrix_world;normal=m.to_quaternion()@Vector((0,0,1));cam.location=m.translation+normal*.04;cam.rotation_euler=(-normal).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
 S['motion_revision']='Smoothed poses, gait, paths, grips and shot tracking; continuous-window clearance'
 S.frame_set(1);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(H/'ep22_smooth.blend'));(O/'window-clearance-error.log').unlink(missing_ok=True)
except Exception:
 (O/'window-clearance-error.log').write_text(traceback.format_exc());raise
