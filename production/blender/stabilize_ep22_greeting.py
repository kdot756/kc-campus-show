import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
H=Path(__file__).resolve().parent;W=H/'renders/EP22/fix-review';S=bpy.context.scene;oldsha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest();shots=json.loads(S['shots'])
base=bpy.data.objects[next(r['camera'] for r in shots if r['f0']==136)];new=base.copy();new.data=base.data.copy();new.animation_data_clear();new.name='Repair | Brianna turns toward KC';S.collection.objects.link(new)
S.frame_set(152);delta1=base.matrix_world.translation-bpy.data.objects['Brianna_Head'].matrix_world.translation
S.frame_set(179);delta2=base.matrix_world.translation-bpy.data.objects['Brianna_Head'].matrix_world.translation
rows=[]
for f in range(136,181):
 S.frame_set(f);aim=bpy.data.objects['Brianna_Head'].matrix_world.translation;delta=delta1 if f<162 else delta2;cam=base if f<162 else new
 rows.append((cam,f,aim+delta,(-delta).to_track_quat('-Z','Y').to_euler()))
for cam,f,eye,rot in rows:
 cam.location=eye;cam.rotation_euler=rot;cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
new.data.lens=48;new.data.animation_data_clear()
for i,r in enumerate(shots):
 if r['f0']==136:
  end=r['f1'];r['f1']=162;shots.insert(i+1,dict(f0=162,f1=end,camera=new.name,context='Brianna turns toward KC',style='REPAIRED'));break
S['shots']=json.dumps(shots);m=S.timeline_markers.new(new.name,frame=162);m.camera=new
(W/'retimed-shots.json').write_text(json.dumps([r['f0'] for r in shots]))
S.frame_set(1);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(H/'ep22_fixed.blend'))
newsha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
(W/'picture-provenance.json').write_text(json.dumps(dict(scene_sha256=newsha,previous_scene_sha256=oldsha,changed_picture_frames=[136,181],reason='Replaced rapid camera orbit with two stable shot setups. Body, props, lights, materials and audio unchanged.'),indent=2))
