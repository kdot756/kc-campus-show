from pathlib import Path
import subprocess
import wave
from tempfile import TemporaryDirectory
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
REVIEW = HERE / "renders/EP22/motion"
SHARED = Path("C:/Users/kenda/OpenBot/Shared/KC Campus Show/Episode 22/Review")
FFMPEG = Path("C:/Users/kenda/AppData/Local/Programs/Stremio/ffmpeg.exe")
RANGES = ((1,36),(160,200),(490,545),(780,820),(1110,1150),(1455,1530),(1670,1745))
frames = [f for first,stop in RANGES for f in range(first,stop)]
source = PROJECT / "Audio/EP22/EP22-mix.wav"
with TemporaryDirectory(dir=REVIEW) as tmp:
    audio_file = Path(tmp) / "motion.wav"
    with wave.open(str(source),'rb') as audio, wave.open(str(audio_file),'wb') as output:
        output.setparams(audio.getparams())
        for first, stop in RANGES:
            audio.setpos((first-1)*audio.getframerate()//30)
            output.writeframes(audio.readframes((stop-first)*audio.getframerate()//30))
    with subprocess.Popen([str(FFMPEG),'-hide_banner','-loglevel','error','-y','-f','image2pipe',
            '-framerate','30','-vcodec','mjpeg','-i','pipe:0','-i',str(audio_file),'-c:v','libx264',
            '-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',
            str(SHARED/'EP22-motion-review.mp4')],stdin=subprocess.PIPE) as proc:
        for f in frames:
            proc.stdin.write((REVIEW/f'f{f:04d}.jpg').read_bytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError('Motion preview encode failed.')
sheet = Image.new('RGB',(5*140,len(RANGES)*255),'#21212c')
draw = ImageDraw.Draw(sheet)
for row,(first, stop) in enumerate(RANGES):
    for col in range(5):
        f = first + (stop-first-1)*col//4
        with Image.open(REVIEW/f'f{f:04d}.jpg') as im:
            im.thumbnail((136,232))
            sheet.paste(im,(col*140,row*255))
        draw.text((col*140,row*255+233),str(f),fill='white')
sheet.save(REVIEW/'motion-sheet.jpg')
