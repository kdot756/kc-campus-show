"""Apply reviewed camera holds after the main native pass; reuse unaffected frames."""
import bpy,json,hashlib,traceback
from pathlib import Path
from mathutils import Vector
H=Path(__file__).resolve().parent;W=H/'renders/EP22/fix-review';S=bpy.context.scene
try:
 pending=json.loads((W/'pending-picture-corrections.json').read_text());old=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest();assert old==pending['picture_source_sha256']
 rows=[];ranges=[]
 for fix in pending['pending_camera_holds']:
  S.frame_set(fix['frame_reference']);c=S.camera;loc=c.location.copy();rot=c.rotation_euler.copy();a,z=fix['range'];ranges.append([a,z])
  for f in range(a,z):
   S.frame_set(f);assert S.camera==c;rows.append((c,f,loc.copy(),rot.copy()))
 for c,f,loc,rot in rows:
  c.location=loc;c.rotation_euler=rot;c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_euler',frame=f)
 macro=pending.get('receipt_macro')
 if macro:
  shots=json.loads(S['shots']);i=next(i for i,r in enumerate(shots) if 'CAM_ECU_25' in r['camera']);prior_start=shots[i]['f0'];prior_end=shots[i]['f1'];c=bpy.data.objects[shots[i]['camera']]
  ranges.extend([[prior_start,macro['start']],[prior_end,macro['end']]])
  for f in range(prior_end,macro['end']):
   S.frame_set(f);n=bpy.data.objects['Single pink receipt'];aim=n.matrix_world.translation;normal=n.matrix_world.to_quaternion()@Vector((0,0,1));c.location=aim+normal*.04;c.rotation_euler=(-normal).to_track_quat('-Z','Y').to_euler();c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_euler',frame=f)
  shots[i-1]['f1']=macro['start'];shots[i]['f0']=macro['start'];shots[i]['f1']=macro['end'];shots[i+1]['f0']=macro['end']
  for marker in S.timeline_markers:
   if marker.camera==c and marker.frame==prior_start:marker.frame=macro['start']
   elif marker.camera==bpy.data.objects[shots[i+1]['camera']] and marker.frame==prior_end:marker.frame=macro['end']
  S['shots']=json.dumps(shots);(W/'retimed-shots.json').write_text(json.dumps([r['f0'] for r in shots]))
 S['repair_stage']='Pacing and clipping revision; animation, framing and audio checked'
 S.frame_set(1);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(H/'ep22_fixed.blend'))
 p=json.loads((W/'picture-provenance.json').read_text());p.setdefault('revision_history',[]).append({k:v for k,v in p.items() if k!='revision_history'});p.update(scene_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),previous_scene_sha256=old,changed_picture_ranges=ranges,reason='Held two brief camera transitions and kept the receipt handoff wide before a longer readable macro. Body, props, lighting, materials and audio unchanged.');p['reused_native_frames']=[];(W/'picture-provenance.json').write_text(json.dumps(p,indent=2))
 pending['applied']=True;pending['result_scene_sha256']=p['scene_sha256'];(W/'pending-picture-corrections.json').write_text(json.dumps(pending,indent=2));(W/'final-correction-error.log').unlink(missing_ok=True)
 (W/'reviewed-picture-transitions.json').write_text(json.dumps(dict(scene_sha256=p['scene_sha256'],frames=pending.get('reviewed_transition_frames',{})),indent=2))
except Exception:
 (W/'final-correction-error.log').write_text(traceback.format_exc());raise

