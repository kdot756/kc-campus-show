"""Remove safe micro-cutaways; carry the receipt offscreen with Carol."""
import bpy,json,sys,math,traceback,numpy as np
from pathlib import Path
from mathutils import Matrix,Vector
from bpy_extras.object_utils import world_to_camera_view
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from contacts_ep26 import bounds
from kc import anim as A
S=bpy.context.scene;O=H/'renders/EP22/smooth-review';N=S.frame_end
try:
 # The empty actor root can remain enabled after its meshes leave; the receipt must leave too.
 leave=next(r['f0'] for r in json.loads(S['shots']) if 'Terry tied to the oak' in r['camera'])
 root=bpy.data.objects[json.loads(S['props'])['note']]
 for ob in [root,*root.children_recursive]:
  ob.hide_render=True;ob.keyframe_insert('hide_render',frame=leave)
  for fc in A.fcurves(ob):
   if fc.data_path=='hide_render':
    for p in fc.keyframe_points:p.interpolation='CONSTANT'
 shots=json.loads(S['shots']);removed=[];affected=set();heads=[o for o in S.objects if o.type=='MESH' and o.get('actor') and o.name.endswith('HeadMesh')];bodies=[o for o in S.objects if o.type=='MESH' and o.get('actor') and o.name.endswith(('TorsoMesh','HeadMesh','ArmRMesh','ArmLMesh'))]
 for start,side in [(482,'previous'),(741,'previous'),(821,'next'),(1167,'previous'),(1781,'previous'),(1838,'previous')]:
  i=next(i for i,r in enumerate(shots) if r['f0']==start);r=shots[i];target=shots[i-1] if side=='previous' else shots[i+1];cam=bpy.data.objects[target['camera']];safe=True
  for f in range(r['f0'],r['f1']):
   S.frame_set(f);eye=cam.matrix_world.translation;visible=False
   for ob in heads:
    if ob.hide_render:continue
    q=world_to_camera_view(S,cam,ob.matrix_world.translation)
    if -.03<q.x<1.03 and -.03<q.y<1.03 and q.z>0:visible=True
   if not visible:safe=False;break
   for ob in bodies:
    if ob.hide_render:continue
    center,axes,half,_,_=bounds(ob)
    if all(abs((eye-center).dot(a))<h-.01 for a,h in zip(axes,half)):safe=False;break
   if not safe:break
  if not safe:continue
  removed.append(dict(first=r['f0'],end=r['f1'],removed_camera=r['camera'],replacement=cam.name));affected.add(cam.name)
  if side=='previous':target['f1']=r['f1']
  else:target['f0']=r['f0']
  shots.pop(i)
 rows=[]
 for r in shots:
  if r['camera'] not in affected:continue
  cam=bpy.data.objects[r['camera']];mat=[]
  for f in range(r['f0'],r['f1']):S.frame_set(f);mat.append(cam.matrix_world.copy())
  loc=np.array([list(m.translation) for m in mat]);rot=np.unwrap(np.array([list(m.to_euler()) for m in mat]),axis=0);k=np.exp(-.5*(np.arange(-6,7)/2.2)**2);k/=k.sum()
  def filtered(v):return np.column_stack([np.convolve(np.pad(v[:,j],6,mode='edge'),k,'valid') for j in range(3)])
  loc,rot=filtered(loc),filtered(rot)
  for i,f in enumerate(range(r['f0'],r['f1'])):rows.append((cam,f,loc[i],rot[i]))
 for cam,f,loc,rot in rows:cam.location=loc;cam.rotation_euler=rot;cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
 S.timeline_markers.clear()
 for r in shots:m=S.timeline_markers.new(r['camera'],frame=r['f0']);m.camera=bpy.data.objects[r['camera']]
 S['shots']=json.dumps(shots);S['motion_revision']='Smoothed character poses, gait, hand grips and camera tracks; safe micro-cutaways removed'
 (O/'retimed-shots.json').write_text(json.dumps([r['f0'] for r in shots]));(O/'camera-edit-report.json').write_text(json.dumps(dict(shots_before=51,shots_after=len(shots),removed=removed),indent=2))
 S.frame_set(1);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(H/'ep22_smooth.blend'));(O/'camera-finishing-error.log').unlink(missing_ok=True)
except Exception:
 (O/'camera-finishing-error.log').write_text(traceback.format_exc());raise
