"""Finish the smoothed grips with gradual prop clearance and owner visibility."""
import bpy,json,sys,traceback,numpy as np
from pathlib import Path
from mathutils import Matrix,Vector
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from kc import anim as A
from repair_ep22_fix import key_vectors,mtv
from contacts_ep26 import bounds
S=bpy.context.scene;O=H/'renders/EP22/smooth-review';C=np.load(O/'delivered-motion.npz');P=json.loads((H/'renders/EP22/fix-review/fixed-timeline.json').read_text());OLD=json.loads((H/'renders/EP22/fix-review/original-ownership.json').read_text());props={k:bpy.data.objects[v] for k,v in json.loads(S['props']).items() if k!='flap'};N=S.frame_end

def sample(ob,path):
 cs={c.array_index:c for c in A.fcurves(ob) if c.data_path==path};return np.array([[cs[i].evaluate(f) if i in cs else getattr(ob,path)[i] for i in range(3)] for f in range(1,N+1)])
def visibility(ob,values):
 ob.hide_render=bool(values[0]);ob.keyframe_insert('hide_render',frame=1);fc=next(c for c in A.fcurves(ob) if c.data_path=='hide_render');fc.keyframe_points.clear();keep=[0]+[i for i in range(1,N) if values[i]!=values[i-1]];fc.keyframe_points.add(len(keep));fc.keyframe_points.foreach_set('co',[v for i in keep for v in (i+1,int(values[i]))])
 for p in fc.keyframe_points:p.interpolation='CONSTANT'
 fc.update()
def spread(v,live):
 pos=np.zeros_like(v);neg=np.zeros_like(v)
 for d,w in [(-5,.08),(-4,.2),(-3,.42),(-2,.7),(-1,.92),(0,1),(1,.92),(2,.7),(3,.42),(4,.2),(5,.08)]:
  a=max(0,-d);z=min(N,N-d);x=v[a:z]*w*(live[a:z]&live[a+d:z+d])[:,None];pos[a+d:z+d]=np.maximum(pos[a+d:z+d],x);neg[a+d:z+d]=np.minimum(neg[a+d:z+d],x)
 return pos+neg
try:
 pos={k:sample(ob,'location') for k,ob in props.items()};live={};meshes={};report=json.loads((O/'geometry-audit.json').read_text());check={k:set() for k in props}
 for kind in ('prop_static','prop_body'):
  for key,row in report[kind].items():check[key.split(':',1)[0]].update(range(max(1,row['first']-12),min(N,row['last']+12)+1))
 for k,root in props.items():
  hold=[OLD['holders'][k][f-1] for f in P['keep_frames']];owner_hidden=np.array([bool(h) and not C['visible|'+h.rsplit('_Hand',1)[0]][i] for i,h in enumerate(hold)])
  nodes=[root,*root.children_recursive];meshes[k]=[o for o in nodes if o.type=='MESH']
  for ob in nodes:
   cs=[c for c in A.fcurves(ob) if c.data_path=='hide_render'];v=np.array([bool(round(cs[0].evaluate(f))) if cs else ob.hide_render for f in range(1,N+1)])|owner_hidden;visibility(ob,v)
   if ob==root:live[k]=~v
 solids=[(o,bounds(o)) for o in S.objects if o.type=='MESH' and o.get('solid')];body=[o for o in S.objects if o.type=='MESH' and o.get('actor') and o.name.endswith(('TorsoMesh','HeadMesh'))];passes=[]
 for step in range(6):
  corr={k:np.zeros((N,3)) for k in props};hits=0
  for f in sorted(set.union(*check.values())):
   S.frame_set(f);others=solids+[(o,bounds(o)) for o in body if not o.hide_render]
   for k,root in props.items():
    if f not in check[k] or not live[k][f-1]:continue
    root.location=pos[k][f-1];bpy.context.view_layer.update();delta=Vector()
    for _ in range(16):
     choices=[d for ob in meshes[k] if not ob.hide_render for other,bb in others if not other.hide_render and (d:=mtv(bounds(ob),bb,.024)) is not None]
     if not choices:break
     d=min(choices,key=lambda x:x.length);root.location+=d;delta+=d;bpy.context.view_layer.update()
    if delta.length: hits+=1;corr[k][f-1]=delta
  passes.append(dict(pass_index=step,contact_frames=hits,max_correction=max(float(np.max(np.linalg.norm(v,axis=1))) for v in corr.values())));(O/'prop-clearance-progress.json').write_text(json.dumps(passes,indent=2))
  if not hits:break
  for k in props:pos[k]+=spread(corr[k],live[k])*1.03
 for k,ob in props.items():key_vectors(ob,'location',pos[k])
 for shot in json.loads(S['shots']):
  c=bpy.data.objects[shot['camera']]
  if c.data.type!='ORTHO':continue
  for f in range(shot['f0'],shot['f1']):
   S.frame_set(f);m=props['note'].matrix_world;normal=m.to_quaternion()@Vector((0,0,1));c.location=m.translation+normal*.04;c.rotation_euler=(-normal).to_track_quat('-Z','Y').to_euler();c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_euler',frame=f)
 S['motion_revision']='Smoothed native joint poses, gait, paths, hand grips and camera tracking; runtime and voices preserved'
 S.frame_set(1);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(H/'ep22_smooth.blend'));(O/'finish-smoothing-error.log').unlink(missing_ok=True)
except Exception:
 (O/'finish-smoothing-error.log').write_text(traceback.format_exc());raise
