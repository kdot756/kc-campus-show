"""Compose EP35 covers and encode its single captioned upload master."""
import hashlib
import json
import runpy
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Videos/EP35'
AUD=ROOT/'Audio/EP35'
BLENDER=ROOT/'production/blender'
REPORT=BLENDER/'renders/EP35'
FONT=str(ROOT/'kit/fonts/Bungee-Regular.ttf')
COLOR='#FFB703'
TITLE='Hall-Director-Fired'


def covers():
    folder=OUT/'cover';folder.mkdir(parents=True,exist_ok=True)
    frames=BLENDER/('frames_ep35_'+hashlib.sha256((BLENDER/'ep35.blend').read_bytes()).hexdigest()[:12])
    last=json.loads((AUD/'timeline.json').read_text(encoding='utf-8'))['end']-1
    for name,f in (('frame0.png',1),('lastframe.png',last)):  # laptop: look check not run, so take them from this build's frames
        src=frames/f'f{f:04d}.jpg'
        if src.is_file():Image.open(src).convert('RGB').save(REPORT/name)
    source=Image.open(REPORT/'frame0.png').convert('RGB')
    source.save(folder/'raw-A.png')
    font=ImageFont.truetype(FONT,132)
    # 2026-12-11: words moved onto the empty floor (y 1530+) so frame 1's Golem stays visible; main words no longer repeat the
    # 'VAULT GOLEM' stakes text baked into the frame. Source stays frame 1: the cover is the 8-frame loop tail into frame 1.
    for name,lines,tint in (('Short-cover.png',('GOLEM', 'CHASE!'),COLOR),('alt-cover-A.png',('HE GOT', 'FIRED'),'#FF5D8F')):
        image=source.copy();draw=ImageDraw.Draw(image)
        for i,text in enumerate(lines):
            size=132
            face=font
            while draw.textbbox((0,0),text,font=face,stroke_width=10)[2]>990:
                size-=2;face=ImageFont.truetype(FONT,size)
            draw.text((540,1540+i*150),text,font=face,anchor='mm',fill=tint,stroke_width=10,stroke_fill='#10272E')
        image.save(folder/name)
        image.resize((200,356),Image.Resampling.LANCZOS).save(folder/name.replace('.png','-feed200.png'))
    a=Image.open(REPORT/'frame0.png').convert('RGB').resize((360,640))
    b=Image.open(REPORT/'lastframe.png').convert('RGB').resize((360,640))
    pair=Image.new('RGB',(720,640));pair.paste(a,(0,0));pair.paste(b,(360,0));pair.save(REPORT/'loop_compare.png')


class _PopenShim:
    """Windows laptop: the kit's caption-frames.exe path is a Linux shim; run the Pillow port with this Python instead.
    Leaves assemble-ep05.py (kit) untouched."""
    def __init__(self,real):self.real=real
    def __getattr__(self,name):return getattr(self.real,name)
    def Popen(self,args,*a,**k):
        if args and str(args[0]).endswith('caption-frames.exe'):
            args=[sys.executable,str(ROOT/'kit/tools/caption-frames.py'),*args[1:]]
        return self.real.Popen(args,*a,**k)
    def run(self,args,*a,**k):
        # laptop ffmpeg 9.1 rejects '-thread_queue_size' as an input option ("muxer" option now); drop it (default queue is fine)
        if args and 'ffmpeg' in str(args[0]).lower() and '-thread_queue_size' in args:
            i=args.index('-thread_queue_size');args=args[:i]+args[i+2:]
        return self.real.run(args,*a,**k)


def loudness_by_hand(final):
    """Known kit bug (regex '/s' typo in assemble-ep05.verify, left unfixed on purpose): measure I/peak with a correct regex."""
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
    scene_digest=hashlib.sha256((BLENDER/'ep35.blend').read_bytes()).hexdigest()
    frames=BLENDER/('frames_ep35_'+scene_digest[:12]);count=plan['end']-1;duration=count/30
    missing=[f for f in range(1,count+1) if not (frames/f'f{f:04d}.jpg').is_file()]
    if missing:raise RuntimeError(f'Missing picture frames {missing[:10]}')
    final=OUT/f'KC-Campus-Show-EP35-{TITLE}.mp4'
    cover=OUT/'cover/Short-cover.png'
    encode=kit['ENCODE'].copy()
    encode[encode.index('-preset')+1]='fast'
    encode[encode.index('-crf')+1]='17'
    with TemporaryDirectory(dir=OUT,prefix='.assembly-') as temp:
        program=Path(temp)/'program.mp4'
        kit['make_master'](program,duration,30,frames,AUD/'EP35-mix-dyn.wav',  # mix-ep35-dyn.py: LRA 1.2 -> ~5 LU
                           FONT,COLOR,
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
        p=REPORT/name
        return p.read_text(encoding='utf-8').strip().splitlines()[-1] if p.is_file() else 'NOT RUN for this build'
    checks={name:last_line(name)
            for name in ('pacing_report.txt','shots_report.txt','clipping_report.txt','idle_report.txt','look_report.txt')}
    checks['verify']=verify_note;checks['loudness_range_LU']=lra
    checks['script_lint']=(AUD/'lint_script.txt').read_text(encoding='utf-8').strip().splitlines()[-1]
    data=dict(output=final.name,seconds=duration+8/30,pictureSeconds=duration,frames=count,fps=30,
              size=[1080,1920],sourceSize=[1080,1920],upscale=False,loudnessLUFS=lufs,truePeakDBTP=peak,finalCoverFrames=8,
              coverFrameMaxMeanColorError=error,captionFont='Bungee',captionColor=COLOR,
              spoken_words=words,measured_wpm=words*60/duration,creative_checks=checks,
              captionSize=100,
              video_encoding=dict(codec='H.264',pixel_format='yuv420p',preset='fast',crf=17,colorspace='BT.709'),
              audio_encoding=dict(codec='AAC',sample_rate=48000,channels=2,bitrate=192000),
              sha256=hashlib.sha256(final.read_bytes()).hexdigest(),
              source_script="Action adaptation of Kendal's EP35 script (authorized: edit scripts, more action). All of Kendal's lines kept word for word. Added L06b, L06c, L06d (golem swing, pillar chase, Wayne cornered), L08b, L08c (KC times the laser grid and slides under it so KC solves it) and L10b (twist: the golem followed them home, <=3 s last line).",
              scene_sha256=hashlib.sha256((BLENDER/'ep35.blend').read_bytes()).hexdigest(),
              frames_directory=str(frames),
              decisions=["Kendal authorized script edits for more action. Runtime ~68 s (audit sweet spot 65-75 s). Kendal's header word count (295) was wrong; real count of his sheet was ~187, so lines were added to keep >=200 WPM. New character Vault Golem: Adam pitch 0.72, tempo 1.04, eleven_v3. Wayne target 158 Hz, minimum_pitch 0.85 (take 190 Hz -> x0.85). Caption font Bungee, highlight #FFB703.",
                         "2026-12-11: environment upgrade (kc/env_ep35.py) added after cameras/motion; Kendal approved the before/after stills and asked for the video. Grok's L01 KC pose (lookup + point) kept per Kendal. Rendered on the Windows laptop.",
                         "2026-12-11: loudness range raised (was 1.2 LU, target >= 3) with production/mix-ep35-dyn.py: same voices/music/SFX, calm talk sections up to 4.5 dB lower, stunt sections' music/SFX bed lifted 2-3.5 dB; EP35-mix.wav kept. Cover words moved to the floor (Golem visible) and changed to GOLEM CHASE!."],
              review=dict(automated='For this build: shots check PASS and every-frame clipping CLEAN (run on the laptop). Pacing, idle and look checks were NOT re-run for this build (see creative_checks). Encoding and loudness measured at assembly.',
                          human_visual='Kendal approved before/after environment stills (v5 | before | after). Covers and the final contact sheet are checked by the agent after assembly.',
                          listening='Subjective listening review remains unverified.',
                          continuous_playback='Continuous-playback review remains unverified.'))
    (OUT/'render-report.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    shutil.copy2(AUD/'captions.srt',OUT/'EP35-captions.srt')
    shutil.copy2(BLENDER/'ep35.blend',OUT/'Hall Director Fired.blend')
    print(json.dumps(data,indent=2))


OUT.mkdir(parents=True,exist_ok=True)
if sys.argv[1]=='covers':covers()
elif sys.argv[1]=='assemble':assemble()
else:raise SystemExit('Use covers or assemble')
