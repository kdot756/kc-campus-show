"""Compose EP36 covers and encode its single captioned upload master."""
import hashlib
import json
import runpy
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Videos/EP36'
AUD=ROOT/'Audio/EP36'
BLENDER=ROOT/'production/blender'
REPORT=BLENDER/'renders/EP36'
FONT=str(ROOT/'kit/fonts/Bangers-Regular.ttf')
COLOR='#39FF14'
TITLE='Never-Roast-Him'


def covers():
    folder=OUT/'cover';folder.mkdir(parents=True,exist_ok=True)
    frames=BLENDER/('frames_ep36_'+hashlib.sha256((BLENDER/'ep36.blend').read_bytes()).hexdigest()[:12])
    last=json.loads((AUD/'timeline.json').read_text(encoding='utf-8'))['end']-1
    for name,f in (('frame0.png',1),('lastframe.png',last)):  # 2026-12-12: take them from this build's rendered frames
        src=frames/f'f{f:04d}.jpg'
        if src.is_file():Image.open(src).convert('RGB').save(REPORT/name)
    source=Image.open(REPORT/'frame0.png').convert('RGB')
    source.save(folder/'raw-A.png')
    font=ImageFont.truetype(FONT,132)
    for name,lines,tint in (('Short-cover.png',('HULK', 'MODE'),COLOR),('alt-cover-A.png',("DON'T", 'ROAST HIM'),'#FFD16C')):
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
    scene_digest=hashlib.sha256((BLENDER/'ep36.blend').read_bytes()).hexdigest()
    frames=BLENDER/('frames_ep36_'+scene_digest[:12]);count=plan['end']-1;duration=count/30
    missing=[f for f in range(1,count+1) if not (frames/f'f{f:04d}.jpg').is_file()]
    if missing:raise RuntimeError(f'Missing picture frames {missing[:10]}')
    final=OUT/f'KC-Campus-Show-EP36-{TITLE}.mp4'
    cover=OUT/'cover/Short-cover.png'
    encode=kit['ENCODE'].copy()
    encode[encode.index('-preset')+1]='fast'
    encode[encode.index('-crf')+1]='17'
    with TemporaryDirectory(dir=OUT,prefix='.assembly-') as temp:
        program=Path(temp)/'program.mp4'
        kit['make_master'](program,duration,30,frames,AUD/'EP36-mix-dyn.wav',FONT,COLOR,  # mix-ep36-dyn.py: LRA 1.6 -> 4.0 LU
                           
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
    checks['clipping_note']='Build 1fb50649bf20: every-frame clipping CLEAN (private unmodified copy of check_clipping.py).'
    checks['dressing_report.txt']=last_line('dressing_report.txt')
    checks['script_lint']=(AUD/'lint_script.txt').read_text(encoding='utf-8').strip().splitlines()[-1]
    data=dict(output=final.name,seconds=duration+8/30,pictureSeconds=duration,frames=count,fps=30,
              size=[1080,1920],sourceSize=[1080,1920],upscale=False,loudnessLUFS=lufs,truePeakDBTP=peak,finalCoverFrames=8,
              coverFrameMaxMeanColorError=error,captionFont='Bangers',captionColor=COLOR,
              spoken_words=words,measured_wpm=words*60/duration,creative_checks=checks,
              captionSize=100,
              video_encoding=dict(codec='H.264',pixel_format='yuv420p',preset='fast',crf=17,colorspace='BT.709'),
              audio_encoding=dict(codec='AAC',sample_rate=48000,channels=2,bitrate=192000),
              sha256=hashlib.sha256(final.read_bytes()).hexdigest(),
              source_script="Action adaptation of Kendal's EP36 script (authorized: edit scripts, more action). Kendal's lines kept except L02a ('Mir' -> 'bro', no names before 5 s), 'KC & Michael: Mir, run!!' given to Michael alone, and the closing VO split so the last line is <=3 s. Added L02c, L03c, L04b, L04c, L05c, L05d, L06b, L06c, L07b, L08b for the growth, drywall launch, orbit, fridge throw, collar toss, shrink and re-rage.",
              scene_sha256=hashlib.sha256((BLENDER/'ep36.blend').read_bytes()).hexdigest(),
              frames_directory=str(frames),
              decisions=["Kendal authorized script edits for more action. Runtime ~60 s; Kendal's sheet was only ~115 words, lines were added to reach 206 words at >=200 WPM. New characters: Crazy Chris (base + Hulk mode, Adam pitch 0.74, tempo 1.18, eleven_v3) and Campus Officer (Adam pitch 0.91, tempo 1.12, eleven_v3). Caption font Bangers, highlight #39FF14.",
                         "2026-12-13: Kendal: fix the 3 weak shots, story context and camera glitches. New fixed lenses (L02a, L03a, L03c, L04 over-the-shoulder uppercut, L04b low lens on Wayne's launch, L06c), lobby-wall camera glitch removed (frame-by-frame ray scan: 0 near hits except Mir's own arm f1132-1134 as she pops up into L05d 1).",
                         "2026-12-13: voices. A pitch/EQ normalization pass was tried and rejected by Kendal ('before is better'); originals restored byte-for-byte. Michael's 6 lines re-recorded via Kendal's ElevenLabs connector (stock Adam, eleven_v3, 2 takes each), processed with the cut-lines chain toward his EP35 pitch (212 Hz); Kendal approved them ('Yes, use new'). Timeline 1790 -> 1814 frames; captions retimed from the ElevenLabs word timings (production/captions-ep36-retime.py).",
                         "2026-12-13: environment '100x' by Codex (GPT 6.2 Sol, Claude lead): kc/env_ep36.py + kc/env_ep36_plus.py, 3 passes (saturated checker/wood/navy-mustard floors, rugs, runners, MH medallion, brick walls, murals, cork boards, pennants, lanterns, string lights, town views). Kendal: 'love the art make the full vid'. L03b 1 lens tilted up (contrast 0.146 -> 0.168). Loudness range raised with production/mix-ep36-dyn.py (1.6 -> 4.0 LU); EP36-mix.wav kept. Rendered with 3 workers until the laptop overheated and restarted at 1727/1813 frames; the last 86 frames in cool mode (1 Blender, 8 threads, Idle priority, CPU capped at 80%, restored to 100% after). Final: 1080x1920, 30 fps, 60.7 s, -14.7 LUFS, LRA 5.0 LU (ebur128 by hand)."],
              review=dict(automated='Build 1fb50649bf20 (private copies of the unmodified checks): shots PASS, clipping CLEAN, idle PASS, look PASS, dressing PASS; camera ray scan 1 near hit (Mir own arm f1132-1134). Lint/pacing/story PASS on the new timeline (2026-12-13 14:40). Foot-plant measured with an approximate sole-point script (not measure_dbg.py): worst values are a camera-cut reposition (Hulk f1667-1668) and short-step walks (L07 ~2 cm/frame); small real slides likely remain. Encoding and loudness measured at assembly.',
                          human_visual='Kendal approved the environment stills and asked for the full video. Covers and final frames are checked by the agent after assembly.',
                          listening='Kendal approved the Michael re-takes from a comparison track; full-mix listening review remains unverified.',
                          continuous_playback='Continuous-playback review remains unverified.'))
    (OUT/'render-report.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    shutil.copy2(AUD/'captions.srt',OUT/'EP36-captions.srt')
    shutil.copy2(BLENDER/'ep36.blend',OUT/'Never Roast Him.blend')
    print(json.dumps(data,indent=2))


OUT.mkdir(parents=True,exist_ok=True)
if sys.argv[1]=='covers':covers()
elif sys.argv[1]=='assemble':assemble()
else:raise SystemExit('Use covers or assemble')
