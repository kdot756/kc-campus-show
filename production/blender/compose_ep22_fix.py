import bpy,json,math
from pathlib import Path
from mathutils import Vector
H=Path(__file__).resolve().parent;S=bpy.context.scene;M=json.loads((H/'renders/EP22/fix-review/original-ownership.json').read_text())
for f in range(136,189):
 S.frame_set(f);cam=bpy.data.objects[M['cameras'][f-1]];root=bpy.data.objects['Brianna_Root'];aim=bpy.data.objects['Brianna_Head'].matrix_world.translation
 offset=root.matrix_world.to_quaternion()@Vector((.9,-2.7,.25))
 cam.location=aim+offset;cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
for name in ('Receipt itemized header','Receipt line item bonnet','Receipt line item dinner'):
 ob=bpy.data.objects[name];ob.location.y=-ob.location.y
for f in range(1588,1642):
 S.frame_set(f);cam=bpy.data.objects[M['cameras'][f-1]];note=bpy.data.objects['Single pink receipt'];aim=note.matrix_world.translation;normal=note.matrix_world.to_quaternion()@Vector((0,0,1))
 cam.location=aim+normal*.8;cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
 cam.data.lens=52;cam.data.keyframe_insert('lens',frame=f)
S.frame_set(1);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(H/'ep22_fix_composed.blend'))
