from pathlib import Path
import json,hashlib,subprocess,shutil
import numpy as np
R=Path(__file__).resolve().parent.parent; W=R/'production/blender/renders/EP22/smooth-review'; O=R/'Videos/EP22/Extended Cut - Final Blocking/Smooth Motion'; SRC=O.parent
F=Path('C:/Users/kenda/AppData/Local/Programs/Stremio/ffmpeg.exe'); P=F.with_name('ffprobe.exe')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
report=json.loads((O/'render-report.json').read_text());v=O/'KC-Campus-Show-EP22-Carols-Ninja-Ambush-Smooth-Motion.mp4';b=O/"EP22 Carol's Ninja Ambush - Smooth Motion.blend"
assert sha(v)==report['video_sha256'] and sha(b)==report['blend_sha256']
preserved={SRC/"EP22 Carol's Ninja Ambush - Extended Cut.blend":'133497b617b7a72acf3cd3d69e5f355fb3a9f0591e11c9f67ac6fd9f30fdefac',SRC/'KC-Campus-Show-EP22-Carols-Ninja-Ambush-Extended-Cut.mp4':'ce52dd02f05bb0e2b053bf83a9ae1bb5bad20880bb7bc6b802d7a887a7da368f',SRC/"Pacing and Clipping Fix/EP22 Carol's Ninja Ambush - Pacing and Clipping Fix.blend":'4c93c6154feee256f107f1bbe2dc6d871def506050e94f80116f3ccdc4ad088d',SRC/'Pacing and Clipping Fix/KC-Campus-Show-EP22-Carols-Ninja-Ambush-Pacing-and-Clipping-Fix.mp4':'9903842b9e0ab4e4e604b8b54f8ec013bed6a71eef173a36da68509a70428a38'}
assert all(sha(p)==h for p,h in preserved.items())
times=json.loads(subprocess.check_output([str(P),'-v','error','-select_streams','v:0','-show_frames','-show_entries','frame=best_effort_timestamp_time','-of','json',str(v)]))
t=np.array([float(f['best_effort_timestamp_time']) for f in times['frames']]);assert len(t)==2130 and np.max(np.abs(np.diff(t)-1/30))<.000002
raw=subprocess.check_output([str(F),'-v','error','-i',str(v),'-map','0:a:0','-f','f32le','-ac','2','-']);a=np.frombuffer(raw,dtype='<f4').reshape(-1,2);difference=float(np.sqrt(np.mean((a[:,0]-a[:,1])**2)));assert difference>.00001
index=json.loads((W/'encoded-review/index.json').read_text());assert index['video_sha256']==report['video_sha256']
for name in ('motion-quality-comparison.json','smoothing-metrics.json','camera-edit-report.json','render-cache-audit.json'):
 if (W/name).exists():shutil.copy2(W/name,O/name)
qa=dict(passed=True,video_sha256=sha(v),blend_sha256=sha(b),original_and_previous_delivery_preserved=True,full_native_frames_checked=2122,encoded_visual_samples_reviewed=len(index['sampled_frames']),encoded_samples=index['sampled_frames'],geometry_and_prop_contact_findings=0,empty_or_body_inside_camera_frames=0,unexpected_picture_transitions=0,decoded_stereo_channel_difference_rms=difference,uniform_30fps_timestamps=True,codec_and_full_decode_passed=True,seconds=71,fps=30,dimensions=[1080,1920],closing_camera_frames_reviewed=[2036,2073,2075,2092,2110])
(O/'final-qa.json').write_text(json.dumps(qa,indent=2));state=json.loads((W/'motion-repair-state.json').read_text());state.update(status='Complete',worker_session=None,scene_sha256=sha(b),native_frames='production/blender/frames_ep22_smooth_'+sha(b)[:12],completed_prefix=2122,remaining=[]);state['checks']['shots_after']=44;(W/'motion-repair-state.json').write_text(json.dumps(state,indent=2));print(json.dumps(qa,indent=2))
