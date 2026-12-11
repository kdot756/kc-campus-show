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
FONT='/opt/kc/fonts/Bungee-Regular.ttf'
COLOR='#FFB703'
TITLE='Hall-Director-Fired'


def covers():
    folder=OUT/'cover';folder.mkdir(parents=True,exist_ok=True)
    source=Image.open(REPORT/'frame0.png').convert('RGB')
    source.save(folder/'raw-A.png')
    font=ImageFont.truetype(FONT,132)
    for name,lines,tint in (('Short-cover.png',('VAULT', 'GOLEM'),COLOR),('alt-cover-A.png',('HE GOT', 'FIRED'),'#FF5D8F')):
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
        kit['make_master'](program,duration,30,frames,AUD/'EP35-mix.wav',FONT,COLOR,
                           'format=yuv420p,hqdn3d=1.05:0.85:0:0,',encode=encode,intro_punch=False,caption_size=100,video_only=True)
        kit['finish'](final,program,cover,duration,encode=encode,program_audio=program.parent/'mix-14lufs.wav')
    count,lufs,peak,error=kit['verify'](final,duration,cover)
    words=sum(len(r['text'].split()) for r in plan['lines'])
    checks={name:(REPORT/name).read_text(encoding='utf-8').strip().splitlines()[-1]
            for name in ('pacing_report.txt','shots_report.txt','clipping_report.txt','idle_report.txt','look_report.txt')}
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
              decisions=["Kendal authorized script edits for more action. Runtime ~68 s (audit sweet spot 65-75 s). Kendal's header word count (295) was wrong; real count of his sheet was ~187, so lines were added to keep >=200 WPM. New character Vault Golem: Adam pitch 0.72, tempo 1.04, eleven_v3. Wayne target 158 Hz, minimum_pitch 0.85 (take 190 Hz -> x0.85). Caption font Bungee, highlight #FFB703."],
              review=dict(automated='Script, pacing, captions, shot framing, every-frame collision and idle motion, loop camera, luma, stakes changes, encoding and loudness',
                          human_visual='Agent compared the part-1 review contact sheet with reference 01 (match) and 10 (avoid). Covers, feed-200 previews and the final contact sheet are generated by the unattended overnight queue and have NOT been inspected yet.',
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
