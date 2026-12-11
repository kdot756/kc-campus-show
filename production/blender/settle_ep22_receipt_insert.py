import bpy,json,hashlib
from pathlib import Path
H=Path(__file__).resolve().parent;W=H/'renders/EP22/fix-review';S=bpy.context.scene;old=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest();shots=json.loads(S['shots'])
i=next(i for i,r in enumerate(shots) if 'CAM_ECU_25' in r['camera']);assert shots[i]['f0']==1517;shots[i-1]['f1']=1525;shots[i]['f0']=1525
for m in S.timeline_markers:
 if m.frame==1517:m.frame=1525
S['shots']=json.dumps(shots);(W/'retimed-shots.json').write_text(json.dumps([r['f0'] for r in shots]))
S.frame_set(1);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(H/'ep22_fixed.blend'))
p=json.loads((W/'picture-provenance.json').read_text());p.setdefault('revision_history',[]).append({k:v for k,v in p.items() if k!='revision_history'});p.update(scene_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),previous_scene_sha256=old,changed_picture_ranges=[[1517,1525]],reason='Hold the existing wide view through the receipt handoff, then enter the macro after the hands clear. Geometry and audio unchanged.');p['reused_native_frames']=[];(W/'picture-provenance.json').write_text(json.dumps(p,indent=2))
