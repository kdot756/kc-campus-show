from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess
W=Path('production/blender/renders/EP22/smooth-review');new=W/'motion_4df5b2bb8b26';old=Path('production/blender/frames_ep22_fix_4c93c6154fee');fs=list(range(130,210));assert all((new/f'f{f:04d}.jpg').exists() for f in fs)
out=W/'EP22-Motion-Comparison.mp4';font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',20)
cmd=['C:/Users/kenda/AppData/Local/Programs/Stremio/ffmpeg.exe','-hide_banner','-loglevel','error','-y','-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(out)]
from io import BytesIO
with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
 for _ in range(3):
  for f in fs:
   canvas=Image.new('RGB',(690,654),'#18151d');d=ImageDraw.Draw(canvas)
   d.text((172,20),'PREVIOUS',font=font,fill='white',anchor='mm');d.text((517,20),'SMOOTHED',font=font,fill='#9ef3c4',anchor='mm')
   for x,path in [(0,old/f'f{f:04d}.jpg'),(345,new/f'f{f:04d}.jpg')]:
    with Image.open(path) as im:canvas.paste(im.convert('RGB').resize((345,614),Image.Resampling.LANCZOS),(x,40))
   b=BytesIO();canvas.save(b,format='JPEG',quality=92);p.stdin.write(b.getvalue())
 p.stdin.close();assert p.wait()==0
print(str(out.resolve()))
