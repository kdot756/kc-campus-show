"""Compose EP33 covers and encode its single captioned upload master."""
import hashlib
import json
import runpy
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Videos/EP33'
AUD=ROOT/'Audio/EP33'
BLENDER=ROOT/'production/blender'
REPORT=BLENDER/'renders/EP33'
FONT='/opt/kc/fonts/arialbd.ttf'
COLOR='#FF73B8'
TITLE='Santa-Laser-Shootout'


def covers():
    folder=OUT/'cover';folder.mkdir(parents=True,exist_ok=True)
    source=Image.open(REPORT/'frame0.png').convert('RGB')
    source.save(folder/'raw-A.png')
    font=ImageFont.truetype(FONT,132)
    for name,lines,tint in (('Short-cover.png',('SANTA','OPENED FIRE'),COLOR),('alt-cover-A.png',('NAUGHTY','LIST'),'#FFD16C')):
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


def assemble():
    kit=runpy.run_path(str(ROOT/'production/assemble-ep05.py'))
    plan=json.loads((AUD/'timeline.json').read_text(encoding='utf-8'))
    scene_digest=hashlib.sha256((BLENDER/'ep33.blend').read_bytes()).hexdigest()
    frames=BLENDER/('frames_ep33_'+scene_digest[:12]);count=plan['end']-1;duration=count/30
    missing=[f for f in range(1,count+1) if not (frames/f'f{f:04d}.jpg').is_file()]
    if missing:raise RuntimeError(f'Missing picture frames {missing[:10]}')
    final=OUT/f'KC-Campus-Show-EP33-{TITLE}.mp4'
    cover=OUT/'cover/Short-cover.png'
    encode=kit['ENCODE'].copy()
    encode[encode.index('-preset')+1]='fast'
    encode[encode.index('-crf')+1]='17'
    with TemporaryDirectory(dir=OUT,prefix='.assembly-') as temp:
        program=Path(temp)/'program.mp4'
        kit['make_master'](program,duration,30,frames,AUD/'EP33-mix.wav',FONT,COLOR,
                           'format=yuv420p,hqdn3d=1.05:0.85:0:0,',encode=encode,intro_punch=False,caption_size=82,video_only=True)
        kit['finish'](final,program,cover,duration,encode=encode,program_audio=program.parent/'mix-14lufs.wav')
    count,lufs,peak,error=kit['verify'](final,duration,cover)
    words=sum(len(r['text'].split()) for r in plan['lines'])
    checks={name:(REPORT/name).read_text(encoding='utf-8').strip().splitlines()[-1]
            for name in ('pacing_report.txt','shots_report.txt','clipping_report.txt','idle_report.txt','look_report.txt')}
    checks['script_lint']=(AUD/'lint_script.txt').read_text(encoding='utf-8').strip().splitlines()[-1]
    data=dict(output=final.name,seconds=duration+8/30,pictureSeconds=duration,frames=count,fps=30,
              size=[1080,1920],sourceSize=[1080,1920],upscale=False,loudnessLUFS=lufs,truePeakDBTP=peak,finalCoverFrames=8,
              coverFrameMaxMeanColorError=error,captionFont='Arial Bold',captionColor=COLOR,
              spoken_words=words,measured_wpm=words*60/duration,creative_checks=checks,
              captionSize=82,
              video_encoding=dict(codec='H.264',pixel_format='yuv420p',preset='fast',crf=17,colorspace='BT.709'),
              audio_encoding=dict(codec='AAC',sample_rate=48000,channels=2,bitrate=192000),
              sha256=hashlib.sha256(final.read_bytes()).hexdigest(),
              source_script='Action adaptation of supplied EP33 script authorized by Kendal. Added action commands and cookie button. Dean threat moved into the battle.',
              scene_sha256=hashlib.sha256((BLENDER/'ep33.blend').read_bytes()).hexdigest(),
              frames_directory=str(frames),
              picture_provenance=json.loads((REPORT/'reused-prefix.json').read_text(encoding='utf-8')),
              decisions=['Kendal authorized script changes for additional action. Dean threat moved into battle. Cookie button added. Santa uses Adam, pitch 0.91 and tempo 1.22. Michael targets 210 Hz and Terry targets 300 Hz for pitch separation. Empty pauses over 220 ms were shortened to 90 ms.'],
              review=dict(automated='Script, pacing, captions, shot framing, every-frame collision and idle motion, loop camera, luma, stakes changes, encoding and loudness',
                          human_visual='Poster, loop comparison, 26-shot source contact sheet, longest-caption font probe and both 200-pixel cover previews inspected.',
                          listening='Subjective listening review remains unverified.',
                          continuous_playback='Continuous-playback review remains unverified.'))
    (OUT/'render-report.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    shutil.copy2(AUD/'captions.srt',OUT/'EP33-captions.srt')
    shutil.copy2(BLENDER/'ep33.blend',OUT/'Santa Laser Shootout.blend')
    print(json.dumps(data,indent=2))


OUT.mkdir(parents=True,exist_ok=True)
if sys.argv[1]=='covers':covers()
elif sys.argv[1]=='assemble':assemble()
else:raise SystemExit('Use covers or assemble')
