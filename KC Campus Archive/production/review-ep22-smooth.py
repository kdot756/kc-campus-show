"""Extract the encoded repair at every shot and the corrected handoff/turns."""
from pathlib import Path
import json,subprocess,math
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parent.parent;W=R/'production/blender/renders/EP22/smooth-review';O=R/'Videos/EP22/Extended Cut - Final Blocking/Smooth Motion'
report=json.loads((O/'render-report.json').read_text());v=O/'KC-Campus-Show-EP22-Carols-Ninja-Ambush-Smooth-Motion.mp4';cuts=json.loads((W/'retimed-shots.json').read_text());end=report['picture_frames']+1
frames=sorted({1,161,162,163,1525,1550,end,report['frames']}|{(a+b)//2 for a,b in zip(cuts,cuts[1:]+[end])})
D=W/'encoded-review';D.mkdir(exist_ok=True)
select='+'.join(f'eq(n\\,{f-1})' for f in frames)
cmd=['C:/Users/kenda/AppData/Local/Programs/Stremio/ffmpeg.exe','-hide_banner','-loglevel','error','-y','-i',str(v),'-vf',f'select={select},scale=270:480','-fps_mode','passthrough','-q:v','2',str(D/'shot-%03d.jpg')]
subprocess.run(cmd,check=True)
ps=sorted(D.glob('shot-*.jpg'));assert len(ps)==len(frames)
for part,a in enumerate(range(0,len(ps),30),1):
 chunk=ps[a:a+30];sheet=Image.new('RGB',(1200,380*math.ceil(len(chunk)/6)),'#211c25');draw=ImageDraw.Draw(sheet)
 for i,p in enumerate(chunk):
  im=Image.open(p).convert('RGB').resize((195,347));x=i%6*200;y=i//6*380;sheet.paste(im,(x,y));f=frames[a+i];draw.text((x+3,y+350),f'{(f-1)/30:.2f}s | {f}',fill='white')
 sheet.save(O/f'EP22 Smooth contact sheet {part}.jpg',quality=92)
(D/'index.json').write_text(json.dumps(dict(video_sha256=report['video_sha256'],sampled_frames=frames),indent=2));print('Extracted',len(frames),'encoded samples for review.')
for label,start,stop in [('turn',155,175),('closing',2064,2084)]:
 folder=D/label;folder.mkdir(exist_ok=True)
 subprocess.run(['C:/Users/kenda/AppData/Local/Programs/Stremio/ffmpeg.exe','-hide_banner','-loglevel','error','-y','-i',str(v),'-vf',f'select=between(n\\,{start-1}\\,{stop-2}),scale=162:288','-fps_mode','passthrough','-q:v','2',str(folder/'f-%03d.jpg')],check=True)
 sheet=Image.new('RGB',(1650,620),'#211c25');draw=ImageDraw.Draw(sheet)
 for i,p in enumerate(sorted(folder.glob('f-*.jpg'))):
  x=i%10*165;y=i//10*310;sheet.paste(Image.open(p),(x,y));draw.text((x,y+288),str(start+i),fill='white')
 sheet.save(O/f'EP22 {label} continuous review.jpg',quality=92)

