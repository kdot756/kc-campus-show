import bpy,json
from pathlib import Path
from mathutils import Vector
H=Path(__file__).resolve().parent;S=bpy.context.scene;shots=json.loads(S['shots'])
rows=[]
for shot in shots:
 name=shot['camera'];receipt='CAM_ECU_25' in name;face=any(k in name for k in ('CAM_OTS_26','CAM_ECU_28','CAM_OTS_30'))
 if not(receipt or face):continue
 c=bpy.data.objects[name];c.data.clip_start=.001;c.data.dof.use_dof=False
 if receipt:c.data.type='ORTHO';c.data.ortho_scale=.68
 else:c.data.type='PERSP'
 for f in range(shot['f0'],shot['f1']):
  S.frame_set(f)
  if receipt:
   n=bpy.data.objects['Single pink receipt'];aim=n.matrix_world.translation;normal=n.matrix_world.to_quaternion()@Vector((0,0,1));eye=aim+normal*.04
  else:
   r=bpy.data.objects['Carol_Root'];aim=bpy.data.objects['Carol_Head'].matrix_world.translation;eye=aim+r.matrix_world.to_quaternion()@Vector((.55,-2.3,.2))
  rows.append((c,f,eye.copy(),(aim-eye).to_track_quat('-Z','Y').to_euler()))
for c,f,eye,rot in rows:
 c.location=eye;c.rotation_euler=rot;c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_euler',frame=f)
 if c.data.type=='PERSP':c.data.lens=48;c.data.keyframe_insert('lens',frame=f)
S.frame_set(1);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(H/'ep22_fixed.blend'))
