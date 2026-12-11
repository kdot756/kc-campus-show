"""Assemble and verify the isolated EP22 repair delivery."""
import hashlib,json,runpy,shutil,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image,ImageStat,ImageChops
H=Path(__file__).resolve().parent;R=H.parent;E=H/'blender';W=E/'renders/EP22/smooth-review'
SRC=R/'Videos/EP22/Extended Cut - Final Blocking';OUT=SRC/'Smooth Motion';B=E/'ep22_smooth.blend'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 assert sha(SRC/"EP22 Carol's Ninja Ambush - Extended Cut.blend")=='133497b617b7a72acf3cd3d69e5f355fb3a9f0591e11c9f67ac6fd9f30fdefac'
 digest=sha(B);plan=json.loads((W/'fixed-timeline.json').read_text());audit=json.loads((W/'geometry-audit.json').read_text())
 assert audit['scene_sha256']==digest and audit['step']==1
 assert all(not audit[k] for k in ('body_static','floor','body_body','prop_static','prop_body')), 'Unresolved geometry contacts'
 framing=json.loads((W/'camera-framing-audit.json').read_text())
 assert framing['scene_sha256']==digest and not framing['empty'] and not framing['inside']
 scene=json.loads((W/'scene-check.json').read_text())
 assert scene['passed'] and scene['scene_sha256']==digest
 assert json.loads((W/'timing-audio-check.json').read_text())['passed']
 frames=E/('frames_ep22_smooth_'+digest[:12]);n=plan['frames'];cuts=set(json.loads((W/'retimed-shots.json').read_text()))
 previous=None;changes=[];reviewed_changes=[];reviewed={}
 if (W/'reviewed-picture-transitions.json').exists():
  r=json.loads((W/'reviewed-picture-transitions.json').read_text())
  if r['scene_sha256']==digest:reviewed={int(k):v for k,v in r['frames'].items()}
 for f in range(1,n+1):
  path=frames/f'f{f:04d}.jpg'
  with Image.open(path) as im:
   assert im.size==(1080,1920)
   im.load();thumb=im.convert('L').resize((54,96));assert ImageStat.Stat(thumb).stddev[0]>3,f'Blank frame {f}'
   if previous is not None and f not in cuts:
    d=ImageStat.Stat(ImageChops.difference(previous,thumb)).mean[0]
    if d>24:
     row={'frame':f,'luma_change':round(d,2)}
     if f in reviewed:row['review']=reviewed[f];reviewed_changes.append(row)
     else:changes.append(row)
   previous=thumb
  assert path.read_bytes()[-2:]==b'\xff\xd9'
 (W/'native-picture-scan.json').write_text(json.dumps({'frames':n,'unexpected_changes':changes,'reviewed_changes':reviewed_changes},indent=2))
 assert not changes, 'Inspect unexpected picture transitions before encoding'
 OUT.mkdir(exist_ok=True);shutil.copytree(SRC/'cover',OUT/'cover',dirs_exist_ok=True)
 kit=runpy.run_path(str(H/'assemble-ep05.py'));enc=kit['ENCODE'].copy();enc[enc.index('-crf')+1]='17'
 def stereo_master(audio,mix,duration,peak_filter='',mastering_filter=None):
  af=kit['loudnorm'](audio,'')+peak_filter+',aresample=48000'
  kit['ff']('-i',audio,'-af',af,'-t',f'{duration:.7f}','-ac','2','-c:a','pcm_s24le',mix)
 kit['make_master'].__globals__['write_master_mix']=stereo_master
 name='KC-Campus-Show-EP22-Carols-Ninja-Ambush-Smooth-Motion.mp4'
 with TemporaryDirectory(dir=OUT,prefix='.encoding-') as temp:
  t=Path(temp);program=t/'program.mp4';final=t/name
  kit['make_master'](program,n/30,30,frames,W/'audio/EP22-fixed-mix.wav','/opt/kc/fonts/ROCKB.TTF','#FFAEBD','format=yuv420p,hqdn3d=.9:.8:0:0,',enc,intro_punch=False,caption_size=82,video_only=True)
  kit['finish'](final,program,OUT/'cover/Short-cover.png',n/30,enc,program_audio=t/'mix-14lufs.wav')
  total,lufs,peak,delta=kit['verify'](final,n/30,OUT/'cover/Short-cover.png')
  probe=json.loads(subprocess.check_output([str(kit['FFMPEG'].with_name('ffprobe.exe')),'-v','error','-show_streams','-show_format','-of','json',str(final)],text=True))
  v=next(s for s in probe['streams'] if s['codec_type']=='video');a=next(s for s in probe['streams'] if s['codec_type']=='audio')
  assert (v['width'],v['height'],v['avg_frame_rate'],v['codec_name'],int(v['nb_frames']))==(1080,1920,'30/1','h264',n+8)
  assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','48000',2)
  assert -15<lufs<-13 and -2.6<peak<-.7
  kit['ff']('-xerror','-i',final,'-map','0:v','-map','0:a','-f','null','NUL')
  shutil.copytree(t/'cover-verify',OUT/'cover-verify',dirs_exist_ok=True);final.replace(OUT/name)
 shutil.copy2(B,OUT/"EP22 Carol's Ninja Ambush - Smooth Motion.blend")
 shutil.copy2(W/'audio/captions.srt',OUT/'EP22 Fixed captions.srt')
 for p in ('geometry-audit.json','fixed-timeline.json','native-picture-scan.json'):shutil.copy2(W/p,OUT/p)
 for p in SRC.glob('*tag research*'):shutil.copy2(p,OUT/p.name)
 notes=(SRC/"UPLOAD - EP22 Carol's Ninja Ambush.md").read_text(encoding='utf-8-sig').replace('Planned runtime with cover is 1:08.17.', 'Revised measured runtime with cover is 1:11.00.')
 (OUT/"UPLOAD - EP22 Carol's Ninja Ambush.md").write_text(notes,encoding='utf8')
 for p in ('scene-check.json','timing-audio-check.json','camera-framing-audit.json'):shutil.copy2(W/p,OUT/p)
 if (W/'picture-provenance.json').exists():shutil.copy2(W/'picture-provenance.json',OUT/'picture-provenance.json')
 report=dict(episode='EP22',revision='Smooth character and camera motion',source_scene_sha256=plan['source_scene_sha256'],blend_sha256=digest,video_sha256=sha(OUT/name),seconds=total/30,frames=total,picture_frames=n,cover_frames=8,source_size=[1080,1920],delivered_size=[1080,1920],fps=30,samples=16,engine='EEVEE / OpenGL',loudness_lufs=lufs,true_peak_dbtp=peak,cover_readback_error=delta,removed_seconds=plan['removed_seconds'],preserved_dialogue_lines=15,preserved_rematch_seconds=6,caption_font='Rockwell Bold',highlight='#FFAEBD')
 (OUT/'render-report.json').write_text(json.dumps(report,indent=2))
 (OUT/'Revision notes.txt').write_text('EP22 smooth motion revision\nOriginal extended-cut files preserved in the parent folder.\nRemoved 95 frames of idle gaps, preserving all dialogue and the full six-second rematch.\nSmoothed character turns, gait, pose transitions, hand grips and camera movement; rechecked body and prop clearance.\nNative 1080x1920, 30 fps, original voices, caption style and covers.\nNo publishing performed.\n')
 print(json.dumps(report,indent=2))
if __name__=='__main__':main()


