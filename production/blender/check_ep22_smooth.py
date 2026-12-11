import bpy,json,sys,hashlib,traceback
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from kc.anim import fcurves
S=bpy.context.scene;W=H/'renders/EP22/smooth-review';P=json.loads((W/'fixed-timeline.json').read_text());shots=json.loads(S['shots'])
assert S.frame_start==1 and S.frame_end==P['frames'] and S.render.fps==30
assert len(shots)==len([m for m in S.timeline_markers if m.camera])
assert shots[0]['f0']==1 and shots[-1]['f1']==P['end']
assert all(a['f1']==b['f0'] for a,b in zip(shots,shots[1:]))
strips=[s for s in S.sequence_editor.strips_all if s.type=='SOUND'];assert len(strips)==16
assert all(s.sound.packed_file for s in strips)
for r in P['lines']:
 s=next(s for s in strips if s.name.startswith(r['id']+' '));assert s.mute and (s.frame_final_start,s.frame_final_end)==(r['f0'],r['f1']),r['id']
assert len([s for s in strips if not s.mute])==1
mix=next(s for s in strips if not s.mute);assert (mix.frame_final_start,mix.frame_final_end)==(1,P['end'])
(W/'scene-check.json').write_text(json.dumps(dict(passed=True,scene_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),frames=S.frame_end,shots=len(shots),packed_audio_strips=len(strips),active_mix_strips=1),indent=2))

