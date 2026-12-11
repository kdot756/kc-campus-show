import bpy,json,hashlib,traceback,sys
import numpy as np
from pathlib import Path
from mathutils import Vector
H=Path(__file__).resolve().parent; O=H/'renders/EP22/smooth-review'; S=bpy.context.scene
try:
 old=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
 shots=json.loads(S['shots']); i=next(i for i,r in enumerate(shots) if r['f0']==2023)
 assert shots[i]['f1']==2074 and shots[i+1]['f1']==2111
 head=bpy.data.objects['Wayne_HeadMesh']; cam=bpy.data.objects[shots[i]['camera']]
 S.frame_set(2050); basis=cam.matrix_world.translation-head.matrix_world.translation; basis.z=0; basis.normalize(); side=Vector((-basis.y,basis.x,0))
 positions=[]
 for f in range(2023,2111):S.frame_set(f);positions.append(list(head.matrix_world.translation))
 a=np.array(positions);k=np.exp(-.5*(np.arange(-6,7)/2.2)**2);k/=k.sum();a=np.column_stack([np.convolve(np.pad(a[:,j],6,mode='edge'),k,'valid') for j in range(3)])
 sys.path.insert(0,str(H));from kc.anim import fcurves
 root=bpy.data.objects['Terry_Root'];S.frame_set(2111);visibility={o:o.hide_render for o in [root,*root.children_recursive]}
 for ob,value in visibility.items():
  ob.hide_render=True;ob.keyframe_insert('hide_render',frame=2023);ob.hide_render=value;ob.keyframe_insert('hide_render',frame=2111)
  for fc in fcurves(ob):
   if fc.data_path=='hide_render':
    for point in fc.keyframe_points:point.interpolation='CONSTANT'
 chosen=None
 for height in (1.,1.3,1.6):
  if chosen is not None:break
  for distance in (2.6,3.,3.4):
   if chosen is not None:break
   for lateral in (0,.6,-.6,1.2,-1.2,1.8,-1.8):
    offset=basis*distance+side*lateral+Vector((0,0,height));good=True
    for j,f in enumerate(range(2023,2111)):
     S.frame_set(f);eye=Vector(a[j])+offset;target=head.matrix_world.translation;direction=(target-eye).normalized();origin=eye.copy()
     for attempt in range(30):
      hit,loc,normal,index,ob,mat=S.ray_cast(bpy.context.evaluated_depsgraph_get(),origin,direction,distance=(target-origin).length+.1)
      if not hit:good=False;break
      if ob.hide_render:origin=loc+direction*.005;continue
      if not ob.name.startswith('Wayne_'):good=False
      break
     if not good:break
    if good:chosen=offset;break
 assert chosen is not None,'No clear closing camera candidate'
 cam.constraints.clear();cam.animation_data_clear()
 cam.data=cam.data.copy();cam.data.animation_data_clear();cam.data.type='PERSP';cam.data.lens=55;cam.data.clip_start=.05;cam.data.dof.use_dof=False
 for j,f in enumerate(range(2023,2111)):
  cam.location=Vector(a[j])+chosen;target=Vector(a[j])+Vector((0,0,-.15));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
 shots[i]['f1']=2111;shots.pop(i+1);S['shots']=json.dumps(shots);S.timeline_markers.clear()
 for r in shots:m=S.timeline_markers.new(r['camera'],frame=r['f0']);m.camera=bpy.data.objects[r['camera']]
 S.frame_set(1);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(H/'ep22_smooth.blend'))
 new=hashlib.sha256((H/'ep22_smooth.blend').read_bytes()).hexdigest()
 (O/'retimed-shots.json').write_text(json.dumps([r['f0'] for r in shots]));(O/'picture-provenance.json').write_text(json.dumps(dict(scene_sha256=new,previous_scene_sha256=old,changed_picture_ranges=[[2023,2111]],reason='One steady clear closing camera',selected_camera_offset=list(chosen),tested_frames=88),indent=2));(O/'closing-camera-error.log').unlink(missing_ok=True)
except Exception:
 (O/'closing-camera-error.log').write_text(traceback.format_exc());raise


