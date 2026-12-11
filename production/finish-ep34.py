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
FONT='/opt/kc/fonts/LuckiestGuy-Regular.ttf'
COLOR='#4CC9F0'
TITLE='Catch-Santa-On-Camera'


def covers():
    folder=OUT/'cover';folder.mkdir(parents=True,exist_ok=True)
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
            draw.text((540,1120+i*145),text,font=face,anchor='mm',fill=tint,stroke_width=10,stroke_fill='#10272E')
        image.save(folder/name)
        image.resize((200,356),Image.Resampling.LANCZOS).save(folder/name.replace('.png','-feed200.png'))
    a=Image.open(REPORT/'frame0.png').convert('RGB').resize((360,640))
    b=Image.open(REPORT/'lastframe.png').convert('RGB').resize((360,640))
    pair=Image.new('RGB',(720,640));pair.paste(a,(0,0));pair.paste(b,(360,0));pair.save(REPORT/'loop_compare.png')


def assemble():
    kit=runpy.run_path(str(ROOT/'production/assemble-ep05.py'))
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
        kit['make_master'](program,duration,30,frames,AUD/'EP34-mix.wav',FONT,COLOR,
                           'format=yuv420p,hqdn3d=1.05:0.85:0:0,',encode=encode,intro_punch=False,caption_size=100,video_only=True)
        kit['finish'](final,program,cover,duration,encode=encode,program_audio=program.parent/'mix-14lufs.wav')
    count,lufs,peak,error=kit['verify'](final,duration,cover)
    words=sum(len(r['text'].split()) for r in plan['lines'])
    checks={name:(REPORT/name).read_text(encoding='utf-8').strip().splitlines()[-1]
            for name in ('pacing_report.txt','shots_report.txt','clipping_report.txt','idle_report.txt','look_report.txt')}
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
              decisions=["Kendal authorized script edits for more action. Runtime held at ~64 s (channel audit: 1:06-1:10 episodes average 65.9% viewed vs 41% for 1:15-1:31). Kendal's header word count (284) was wrong; real count 225. New character Gary the mall Santa: Adam pitch 0.82, tempo 1.12, eleven_v3. Michael uses target 210 Hz with minimum_pitch 0.85 honoured by the fixed cut-lines clamp. Caption font Luckiest Guy, highlight #4CC9F0."],
              review=dict(automated='Script, pacing, captions, shot framing, every-frame collision and idle motion, loop camera, luma, stakes changes, encoding and loudness',
                          human_visual='Agent compared the part-1 review contact sheet with reference 01 (match) and 10 (avoid). Covers, feed-200 previews and the final contact sheet are generated by the unattended overnight queue and have NOT been inspected yet.',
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
