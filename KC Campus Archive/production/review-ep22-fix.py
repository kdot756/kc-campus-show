"""Extract the encoded repair at every shot and the corrected handoff/turns."""
from pathlib import Path
import json,subprocess,math
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parent.parent;W=R/'production/blender/renders/EP22/fix-review';O=R/'Videos/EP22/Extended Cut - Final Blocking/Pacing and Clipping Fix'
report=json.loads((O/'render-report.json').read_text());v=O/'KC-Campus-Show-EP22-Carols-Ninja-Ambush-Pacing-and-Clipping-Fix.mp4';cuts=json.loads((W/'retimed-shots.json').read_text());end=report['picture_frames']+1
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
 sheet.save(O/f'EP22 Fixed contact sheet {part}.jpg',quality=92)
(D/'index.json').write_text(json.dumps(dict(video_sha256=report['video_sha256'],sampled_frames=frames),indent=2));print('Extracted',len(frames),'encoded samples for review.')
