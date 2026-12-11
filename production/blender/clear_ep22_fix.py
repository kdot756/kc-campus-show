"""Final visible prop clearance and camera composition pass."""
import bpy,sys,json,traceback
from pathlib import Path
from mathutils import Vector
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from repair_ep22_fix import mtv,key_vectors
from contacts_ep26 import bounds
S=bpy.context.scene;O=H/'renders/EP22/fix-review'
meta=json.loads((O/'original-ownership.json').read_text())
props={k:bpy.data.objects[v] for k,v in json.loads(S['props']).items() if k!='flap'}
solid=[o for o in S.objects if o.type=='MESH' and o.get('solid')]
body=[o for o in S.objects if o.type=='MESH' and o.name.endswith(('TorsoMesh','HeadMesh'))]
rows={k:[] for k in props}
try:
 for f in range(1,S.frame_end+1):
  S.frame_set(f)
  for k,root in props.items():
   loc=root.location.copy()
   if k=='note' and 152<=f<=193:root.location.z+=.25
   if k=='note' and f>=1590:
    holder=meta['holders'][k][f-1]
    if holder:
     actor=bpy.data.objects[holder.rsplit('_Hand',1)[0]+'_Root']
     forward=actor.rotation_euler.to_matrix()@Vector((0,-1,0))
     root.location+=forward*.3
   bpy.context.view_layer.update()
   meshes=[o for o in root.children_recursive if o.type=='MESH' and not o.hide_render]
   if not root.hide_render:
    for _ in range(10):
     shifts=[]
     for ob in meshes:
      a=bounds(ob)
      for other in solid+body:
       if other.hide_render:continue
       d=mtv(a,bounds(other),.012)
       if d is not None:shifts.append(d)
     if not shifts:break
     root.location+=min(shifts,key=lambda v:v.length);bpy.context.view_layer.update()
   rows[k].append(list(root.location))
 for k,root in props.items():key_vectors(root,'location',rows[k])
 for f in range(136,189):
  S.frame_set(f);cam=bpy.data.objects[meta['cameras'][f-1]]
  aim=bpy.data.objects['Brianna_Head'].matrix_world.translation
  cam.location=aim+Vector((1.3,-2.4,.25));cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
  cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
  cam.data.lens=48;cam.data.keyframe_insert('lens',frame=f)
 for f in range(1588,1642):
  S.frame_set(f);cam=bpy.data.objects[meta['cameras'][f-1]];note=props['note']
  aim=note.matrix_world.translation;normal=note.matrix_world.to_quaternion()@Vector((0,0,1))
  cam.location=aim+normal*.6;cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
  cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
  cam.data.clip_start=.01;cam.data.dof.use_dof=False;cam.data.lens=60;cam.data.keyframe_insert('lens',frame=f)
 S.frame_set(1);bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(H/'ep22_fix_clear.blend'))
 (O/'clear-error.log').unlink(missing_ok=True)
except Exception:
 (O/'clear-error.log').write_text(traceback.format_exc());raise
