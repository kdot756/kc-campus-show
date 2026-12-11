import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
H=Path(__file__).resolve().parent;W=H/'renders/EP22/fix-review';S=bpy.context.scene;old=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest();ranges=[(488,495),(590,601),(815,821)];rows=[]
for a,z in ranges:
 S.frame_set(a);c=S.camera;m0=c.matrix_world.copy();S.frame_set(z-1);assert S.camera==c;m1=c.matrix_world.copy()
 for f in range(a,z):
  t=(f-a)/(z-a-1);rows.append((c,f,m0.translation.lerp(m1.translation,t),m0.to_quaternion().slerp(m1.to_quaternion(),t).to_euler()))
for c,f,loc,rot in rows:
 c.location=loc;c.rotation_euler=rot;c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_euler',frame=f)
S.frame_set(1);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(H/'ep22_fixed.blend'))
p=json.loads((W/'picture-provenance.json').read_text());p.setdefault('revision_history',[]).append({k:v for k,v in p.items() if k!='revision_history'})
p.update(scene_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),previous_scene_sha256=old,changed_picture_ranges=ranges,reason='Smoothed three camera tracking position changes; geometry, lighting, materials and audio unchanged.')
p.pop('changed_picture_frames',None);p['reused_native_frames']=[];(W/'picture-provenance.json').write_text(json.dumps(p,indent=2))
