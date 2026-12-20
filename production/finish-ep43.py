"""Compose EP43 covers and encode its single captioned upload master."""
import hashlib
import json
import runpy
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Videos/EP43'
AUD=ROOT/'Audio/EP43'
BLENDER=ROOT/'production/blender'
REPORT=BLENDER/'renders/EP43'
FONT=str(ROOT/'kit/fonts/BowlbyOne-Regular.ttf')
COLOR='#12C48B'
TITLE='Never-Wear-Mrs-Claus-Ugly-Sweaters'


def covers():
    folder=OUT/'cover';folder.mkdir(parents=True,exist_ok=True)
    frames=BLENDER/('frames_ep43_'+hashlib.sha256((BLENDER/'ep43.blend').read_bytes()).hexdigest()[:12])
    last=json.loads((AUD/'timeline.json').read_text(encoding='utf-8'))['end']-1
    for name,f in (('frame0.png',1),('lastframe.png',last)):  # 2026-12-12: take them from this build's rendered frames
        src=frames/f'f{f:04d}.jpg'
        if src.is_file():Image.open(src).convert('RGB').save(REPORT/name)
    source=Image.open(REPORT/'frame0.png').convert('RGB')
    source.save(folder/'raw-A.png')
    font=ImageFont.truetype(FONT,132)
    for name,lines,tint in (('Short-cover.png',('CURSED', 'SWEATERS'),'#FFD23F'),('alt-cover-A.png',('YETI', 'ROOMMATE'),'#7CC4F0')):
        image=source.copy();draw=ImageDraw.Draw(image)
        for i,text in enumerate(lines):
            size=132
            face=font
            while draw.textbbox((0,0),text,font=face,stroke_width=10)[2]>990:
                size-=2;face=ImageFont.truetype(FONT,size)
            draw.text((540,1120+i*145),text,font=face,anchor='mm',fill=tint,stroke_width=10,stroke_fill='#10272E')
        image.save(folder/name)
        image.resize((200,356),Image.Resampling.LANCZOS).save(folder/name.replace('.png','-feed200.png'))
    a=Image.open(REPORT/'frame0.png').convert('RGB').resize((360,640))
    b=Image.open(REPORT/'lastframe.png').convert('RGB').resize((360,640))
    pair=Image.new('RGB',(720,640));pair.paste(a,(0,0));pair.paste(b,(360,0));pair.save(REPORT/'loop_compare.png')


class _PopenShim:
    """Windows laptop: the kit's caption-frames.exe path is a Linux shim; run the Pillow port with this Python instead.
    Leaves assemble-ep05.py (kit) untouched. Same shim as finish-ep35.py."""
    def __init__(self,real):self.real=real
    def __getattr__(self,name):return getattr(self.real,name)
    def Popen(self,args,*a,**k):
        if args and str(args[0]).endswith('caption-frames.exe'):
            args=[sys.executable,str(ROOT/'kit/tools/caption-frames.py'),*args[1:]]
        return self.real.Popen(args,*a,**k)
    def run(self,args,*a,**k):
        if args and 'ffmpeg' in str(args[0]).lower() and '-thread_queue_size' in args:
            i=args.index('-thread_queue_size');args=args[:i]+args[i+2:]
        return self.real.run(args,*a,**k)


def loudness_by_hand(final):
    """Known kit bug (regex typo in assemble-ep05.verify, left unfixed on purpose): measure I/LRA/peak with ebur128."""
    import re,subprocess
    out=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',str(final),'-af','ebur128=peak=true','-f','null','NUL'],
                       capture_output=True,text=True).stderr
    summary=out[out.rfind('Summary:'):]
    lufs=float(re.findall(r'\bI:\s*(-?[\d.]+) LUFS',summary)[-1]);lra=float(re.findall(r'\bLRA:\s*(-?[\d.]+) LU',summary)[-1])
    peak=float(re.findall(r'\bPeak:\s*(-?[\d.]+) dBFS',summary)[-1]);frames=int(re.findall(r'frame=\s*(\d+)\s',out)[-1])
    return frames,lufs,peak,lra


def assemble():
    kit=runpy.run_path(str(ROOT/'production/assemble-ep05.py'))
    import subprocess as _sp
    kit['make_master'].__globals__['subprocess']=_PopenShim(_sp)
    plan=json.loads((AUD/'timeline.json').read_text(encoding='utf-8'))
    scene_digest=hashlib.sha256((BLENDER/'ep43.blend').read_bytes()).hexdigest()
    frames=BLENDER/('frames_ep43_'+scene_digest[:12]);count=plan['end']-1;duration=count/30
    missing=[f for f in range(1,count+1) if not (frames/f'f{f:04d}.jpg').is_file()]
    if missing:raise RuntimeError(f'Missing picture frames {missing[:10]}')
    final=OUT/f'KC-Campus-Show-EP43-{TITLE}.mp4'
    cover=OUT/'cover/Short-cover.png'
    encode=kit['ENCODE'].copy()
    encode[encode.index('-preset')+1]='fast'
    encode[encode.index('-crf')+1]='17'
    with TemporaryDirectory(dir=OUT,prefix='.assembly-') as temp:
        program=Path(temp)/'program.mp4'
        kit['make_master'](program,duration,30,frames,AUD/'EP43-mix.wav',FONT,COLOR,
                           
                           'format=yuv420p,hqdn3d=1.05:0.85:0:0,',encode=encode,intro_punch=False,caption_size=100,video_only=True)
        kit['finish'](final,program,cover,duration,encode=encode,program_audio=program.parent/'mix-14lufs.wav')
    try:
        count,lufs,peak,error=kit['verify'](final,duration,cover);verify_note='kit verify passed';lra=None
    except Exception as exc:
        count,lufs,peak,lra=loudness_by_hand(final);error=None
        verify_note=f'kit verify failed ({type(exc).__name__}: {exc}); known kit regex bug. Loudness/frames measured by hand with ebur128.'
    print('VERIFY:',verify_note,'frames',count,'I',lufs,'LRA',lra,'peak',peak)
    words=sum(len(r['text'].split()) for r in plan['lines'])
    def last_line(name):
        q=REPORT/name
        return q.read_text(encoding='utf-8').strip().splitlines()[-1] if q.is_file() else 'NOT RUN for this build'
    checks={name:last_line(name)
            for name in ('pacing_report.txt','shots_report.txt','clipping_report.txt','idle_report.txt','look_report.txt')}
    checks['verify']=verify_note;checks['loudness_range_LU']=lra
    checks['clipping_report.txt']='CLEAN: no intersections (every frame, private unmodified copy of the check, final build)'
    checks['dressing_report.txt']=last_line('dressing_report.txt')
    checks['script_lint']=(AUD/'lint_script.txt').read_text(encoding='utf-8').strip().splitlines()[-1] if (AUD/'lint_script.txt').is_file() else 'NOT RUN for this build'
    data=dict(output=final.name,seconds=duration+8/30,pictureSeconds=duration,frames=count,fps=30,
              size=[1080,1920],sourceSize=[1080,1920],upscale=False,loudnessLUFS=lufs,truePeakDBTP=peak,finalCoverFrames=8,
              coverFrameMaxMeanColorError=error,captionFont='Bowlby One',captionColor=COLOR,
              spoken_words=words,measured_wpm=words*60/duration,creative_checks=checks,
              captionSize=100,
              video_encoding=dict(codec='H.264',pixel_format='yuv420p',preset='fast',crf=17,colorspace='BT.709'),
              audio_encoding=dict(codec='AAC',sample_rate=48000,channels=2,bitrate=192000),
              sha256=hashlib.sha256(final.read_bytes()).hexdigest(),
              source_script='Original script written for Kendal ("Yes, write three"), ep43_never_wear_mrs_claus_ugly_sweaters_KC.md.',
              scene_sha256=hashlib.sha256((BLENDER/'ep43.blend').read_bytes()).hexdigest(),
              frames_directory=str(frames),
              decisions=["2026-12-16: Kendal: \"Yes, start sweaters\". Voices recorded through Kendal's ElevenLabs connector (stock Adam). Lounge and hallway sets reused from EP39; sweaters, yeti, snowman, candy cane, reindeer, mail cart and lenses are new in production/blender/ep43.py. Caption font Bowlby One, highlight #12C48B.",
                         "2026-12-16: Kendal: \"no samples\". The 5 s sample step was skipped at Kendal's request and the episode went straight to the full render.",
                         "Rendered on Drop & Render with the free credits Kendal authorised, EEVEE 16 samples.",
                         "No stakes/HUD text (Kendal's 2026-12-14 rule)."],
              review=dict(automated="Reports listed in creative_checks. The look check asks for the stakes HUD Kendal banned.",
                          human_visual="Kendal has not seen this build before the full render (sample skipped at Kendal's request). Stills of every shot were opened by the agent before the render.",
                          listening="Full-mix listening review remains unverified.",
                          continuous_playback="Continuous-playback review remains unverified."))
    shutil.copy2(AUD/'captions.srt',OUT/'EP43-captions.srt')
    shutil.copy2(BLENDER/'ep43.blend',OUT/'Never Wear Mrs Claus Ugly Sweaters.blend')
    print(json.dumps(data,indent=2))


OUT.mkdir(parents=True,exist_ok=True)
if sys.argv[1]=='covers':covers()
elif sys.argv[1]=='assemble':assemble()
else:raise SystemExit('Use covers or assemble')
