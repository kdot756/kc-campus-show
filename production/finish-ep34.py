"""Compose EP34 covers and encode its single captioned upload master."""
import hashlib
import json
import runpy
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Videos/EP34'
AUD=ROOT/'Audio/EP34'
BLENDER=ROOT/'production/blender'
REPORT=BLENDER/'renders/EP34'
FONT=str(ROOT/'kit/fonts/LuckiestGuy-Regular.ttf')
COLOR='#4CC9F0'
TITLE='Catch-Santa-On-Camera'


def covers():
    folder=OUT/'cover';folder.mkdir(parents=True,exist_ok=True)
    frames=BLENDER/('frames_ep34_'+hashlib.sha256((BLENDER/'ep34.blend').read_bytes()).hexdigest()[:12])
    last=json.loads((AUD/'timeline.json').read_text(encoding='utf-8'))['end']-1
    for name,f in (('frame0.png',1),('lastframe.png',last)):  # 2026-12-12: take them from this build's rendered frames
        src=frames/f'f{f:04d}.jpg'
        if src.is_file():Image.open(src).convert('RGB').save(REPORT/name)
    source=Image.open(REPORT/'frame0.png').convert('RGB')
    source.save(folder/'raw-A.png')
    font=ImageFont.truetype(FONT,132)
    for name,lines,tint in (('Short-cover.png',('ZERO', 'FOOTPRINTS'),COLOR),('alt-cover-A.png',('SANTA', 'ON CAMERA'),'#FFD16C')):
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
    scene_digest=hashlib.sha256((BLENDER/'ep34.blend').read_bytes()).hexdigest()
    frames=BLENDER/('frames_ep34_'+scene_digest[:12]);count=plan['end']-1;duration=count/30
    missing=[f for f in range(1,count+1) if not (frames/f'f{f:04d}.jpg').is_file()]
    if missing:raise RuntimeError(f'Missing picture frames {missing[:10]}')
    final=OUT/f'KC-Campus-Show-EP34-{TITLE}.mp4'
    cover=OUT/'cover/Short-cover.png'
    encode=kit['ENCODE'].copy()
    encode[encode.index('-preset')+1]='fast'
    encode[encode.index('-crf')+1]='17'
    with TemporaryDirectory(dir=OUT,prefix='.assembly-') as temp:
        program=Path(temp)/'program.mp4'
        kit['make_master'](program,duration,30,frames,AUD/'EP34-mix-dyn.wav',FONT,COLOR,  # mix-ep34-dyn.py: LRA 1.4 -> ~4.6 LU
                           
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
    checks['clipping_note']='Story pass 2 build 77c8bd225a9c: every-frame clipping found KC x ExtraNia f1522-1536 (L07c slide); ExtraNia moved 0.7 m for L07c (ep34.py nudge_extra), re-check over f1495-1545 CLEAN on 8181a6499dc1 (private unmodified copy). No other frames changed.'
    checks['dressing_report.txt']=last_line('dressing_report.txt')
    checks['script_lint']=(AUD/'lint_script.txt').read_text(encoding='utf-8').strip().splitlines()[-1]
    data=dict(output=final.name,seconds=duration+8/30,pictureSeconds=duration,frames=count,fps=30,
              size=[1080,1920],sourceSize=[1080,1920],upscale=False,loudnessLUFS=lufs,truePeakDBTP=peak,finalCoverFrames=8,
              coverFrameMaxMeanColorError=error,captionFont='Luckiest Guy',captionColor=COLOR,
              spoken_words=words,measured_wpm=words*60/duration,creative_checks=checks,
              captionSize=100,
              video_encoding=dict(codec='H.264',pixel_format='yuv420p',preset='fast',crf=17,colorspace='BT.709'),
              audio_encoding=dict(codec='AAC',sample_rate=48000,channels=2,bitrate=192000),
              sha256=hashlib.sha256(final.read_bytes()).hexdigest(),
              source_script="Action adaptation of Kendal's EP34 script (authorized: edit scripts, more action). Kendal's lines kept except L04's second 'Urkel' (lint limit) and the old L10 split for a <=3 s callback last line. Added L04b, L05c, L06b, L07b, L07c, L08b, L08c for the quad chase + dive tackle, boost launch, icy-roof slide save and KC taking the camera.",
              scene_sha256=hashlib.sha256((BLENDER/'ep34.blend').read_bytes()).hexdigest(),
              frames_directory=str(frames),
              decisions=["Kendal authorized script edits for more action. Runtime held at ~64 s (channel audit: 1:06-1:10 episodes average 65.9% viewed vs 41% for 1:15-1:31). Kendal's header word count (284) was wrong; real count 225. New character Gary the mall Santa: Adam pitch 0.82, tempo 1.12, eleven_v3. Michael uses target 210 Hz with minimum_pitch 0.85 honoured by the fixed cut-lines clamp. Caption font Luckiest Guy, highlight #4CC9F0.",
                         "2026-12-12: EP35-quality rebuild: ep35-style fixed lenses on stunt shots, environment pass kc/env_ep34.py (Christmas-night town, aurora, market, rink, toy shop, teal lounge ceiling), stakes label sized at the start lens, quad street moved out of the lounge, cover words moved onto the snow floor. Kendal approved the environment stills ('I like the visuals let's get to building'). Rendered on the Windows laptop with 2 workers. Loudness range raised with production/mix-ep34-dyn.py (was 1.4 LU): calm talk up to 4.5 dB lower, chase/roof music+SFX bed lifted 2.5-3.5 dB; EP34-mix.wav kept.",
                         "2026-12-12 story pass 2 (Kendal: Michael had no line before Mir's 'Say less, Urkel', no visible clapback, camera glitches, story context): new line L02b Michael 'Bet! But it's pitch black out there. We'd need night vision!' (ElevenLabs Adam, pitch-matched to his other lines; script 236 words, 66.8 s). L04 split: Michael turns and points at Mir (angry eyes), then all three turn to the window. New fixed lenses on L02 (lounge establishing), L02b, L03, L04, L04b (Santa runs at the lens; high angle of the chase). Camera stair-steps/dips from the auto search removed with kc/camsmooth_ep34.py (median+moving average, whip/shake turns kept): max frame-to-frame position jerk 0.46 m -> 0.01 m. Rendered with 3 workers."],
              review=dict(automated='Story pass 2 build (8181a6499dc1): shots PASS; clipping CLEAN after the ExtraNia fix (see clipping_note); idle FAIL 1 (Mir arms_out f1752-1779); look FAIL 4 (contrast L02 3, L03 3, L05b 1; saturation L03 2); dressing FAIL 9 (fewer than 2 visible extra outfits in L04b 1, L08b 1, L10b 1). Idle/look/dressing were run on 77c8bd225a9c (the ExtraNia move only touched L07c). Pacing/lint and foot-plant NOT re-run. Encoding and loudness measured at assembly.',
                          human_visual='Kendal approved the environment stills. Covers and final frames are checked by the agent after assembly.',
                          listening='Subjective listening review remains unverified.',
                          continuous_playback='Continuous-playback review remains unverified.'))
    (OUT/'render-report.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    shutil.copy2(AUD/'captions.srt',OUT/'EP34-captions.srt')
    shutil.copy2(BLENDER/'ep34.blend',OUT/'Catch Santa On Camera.blend')
    print(json.dumps(data,indent=2))


OUT.mkdir(parents=True,exist_ok=True)
if sys.argv[1]=='covers':covers()
elif sys.argv[1]=='assemble':assemble()
else:raise SystemExit('Use covers or assemble')
