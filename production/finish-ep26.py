"""Compose the library cover and verify one captioned Shorts master."""
import argparse
import hashlib
import json
import runpy
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageStat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
AUD = ROOT/"Audio/EP26"
ENGINE = HERE/"blender"
REPORT = ENGINE/"renders/EP26"
OUT = ROOT/"Videos/EP26"
COVER = OUT/"cover"
BLEND = ENGINE/"ep26.blend"
TITLE = "The Neural Cramming Router"
FILENAME = "KC-Campus-Show-EP26-"+TITLE.replace(" ","-")+".mp4"
FONT = "/opt/kc/fonts/FRADM.TTF"
FONT_NAME = "Franklin Gothic Demi"
HIGHLIGHT = "#8FEAFF"


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def cover_set():
    for source,stem,lines in (
        ("raw-A.png","Short-cover",("FINALS","FOUGHT BACK!")),
        ("raw-B.png","alt-cover-exam-golem",("STUDY","SHORTCUT FAIL!")),
    ):
        with Image.open(COVER/source) as raw:
            canvas = raw.convert("RGB").filter(ImageFilter.MedianFilter(3))
        draw = ImageDraw.Draw(canvas)
        for i,text in enumerate(lines):
            for size in range(154,62,-2):
                font = ImageFont.truetype("/opt/kc/fonts/impact.ttf",size)
                if draw.textlength(text,font=font) < 948:
                    break
            y = 1200+i*132
            draw.text((540,y+9),text,font=font,anchor="mm",fill="#101012",
                      stroke_width=17,stroke_fill="#101012")
            draw.text((540,y),text,font=font,anchor="mm",fill=("#FFE34B","#F9F5FF")[i],
                      stroke_width=10,stroke_fill="#13121B")
        canvas.save(COVER/(stem+".png"))
        canvas.crop((0,285,1080,1635)).resize((200,250),Image.Resampling.LANCZOS).save(COVER/(stem+"-feed200.png"))


def contact_sheet():
    directory = REPORT/("review_"+sha(BLEND)[:12])
    paths = sorted(directory.glob("f*.jpg"))
    if not paths:
        raise ValueError("Blender has not produced any review stills.")
    sheet = Image.new("RGB",(960,276*((len(paths)+5)//6)),"#1E1627")
    draw = ImageDraw.Draw(sheet)
    for i,path in enumerate(paths):
        with Image.open(path) as picture:
            picture.thumbnail((146,248),Image.Resampling.LANCZOS)
            x,y = 160*(i%6)+8,276*(i//6)+5
            sheet.paste(picture,(x,y))
        draw.text((x,y+249),f"FRAME {path.stem[1:]}",fill="#EADEFA")
    sheet.save(REPORT/"EP26-shot-review.jpg",quality=92)


def verify_picture_inputs(frames, count, plan):
    rows={row["id"]:row for row in plan["lines"]}
    beats=plan["beats"]
    def at(lid,fraction=0):
        row=rows[lid]
        return row["f0"]+round((row["f1"]-row["f0"])*fraction)
    audit=json.loads((REPORT/'continuity.json').read_text(encoding='utf8'))
    cuts={s['f0'] for s in audit['shots']}
    reviewed={}
    review_file=REPORT/'reviewed-picture-transitions.json'
    if review_file.exists():
        review=json.loads(review_file.read_text())
        if review['picture_source_sha256']==audit.get('picture_source_sha256',audit['scene_sha256']):
            reviewed={int(f):reason for f,reason in review['frames'].items()}
    previous=None
    changes=[];reviewed_changes=[]
    for i in range(1,count+1):
        path = frames/f"f{i:04d}.jpg"
        with Image.open(path) as im:
            if im.size!=(842,1497):
                raise ValueError(f"Unexpected source resolution {im.size} for frame {i}.")
            thumbnail = im.resize((54,96),Image.Resampling.BILINEAR).convert("L")
            if ImageStat.Stat(thumbnail).stddev[0] < 3:
                raise ValueError(f"Blank or flat picture at frame {i}.")
            if previous is not None and i not in cuts:
                delta=ImageStat.Stat(ImageChops.difference(previous,thumbnail)).mean[0]
                if delta>24:
                    item=dict(frame=i,luma_change=round(delta,2))
                    if i in reviewed:
                        item['review']=reviewed[i];reviewed_changes.append(item)
                    else:changes.append(item)
            previous=thumbnail
        with path.open("rb") as stream:
            stream.seek(-2,2)
            if stream.read()!=b"\xff\xd9":
                raise ValueError(f"Incomplete JPEG at frame {i}.")
    (REPORT/"native-picture-scan.json").write_text(json.dumps(dict(
        frames=count,unexpected_luminance_changes=changes,reviewed_luminance_changes=reviewed_changes),indent=2)+"\n",encoding="utf8")
    if changes:
        raise ValueError(f"Review unexpected lighting changes at {[c['frame'] for c in changes]}.")


def assemble():
    audit = json.loads((REPORT/"continuity.json").read_text(encoding="utf8"))
    timeline = json.loads((AUD/"timeline.json").read_text(encoding="utf8"))
    digest = sha(BLEND)
    if not audit["passed"] or digest!=audit["scene_sha256"]:
        raise ValueError("The saved Blender revisions and the frame audit must match.")
    contacts=json.loads((REPORT/'body-contacts.json').read_text())
    assert contacts['passed'] and contacts['sampling_step']==1 and contacts['scene_sha256']==digest
    picture_digest=audit.get('picture_source_sha256',digest)
    frames = ENGINE/("frames_ep26_"+picture_digest[:12])
    count = timeline["end"]-1
    verify_picture_inputs(frames,count,timeline)
    kit = runpy.run_path(str(HERE/"assemble-ep05.py"))
    encode = kit["ENCODE"].copy()
    encode[encode.index("-crf")+1] = "17"
    cover = COVER/"Short-cover.png"
    with TemporaryDirectory(dir=OUT,prefix=".ep26-render-") as temp:
        staging = Path(temp)
        program = staging/"program.mp4"
        output = staging/FILENAME
        kit["make_master"](program,count/30,30,frames,AUD/"EP26-mix.wav",FONT,HIGHLIGHT,
                           "format=yuv420p,hqdn3d=.9:.8:0:0,",encode,intro_punch=False,
                           caption_size=77,video_only=True)
        kit["finish"](output,program,cover,count/30,encode,program_audio=staging/"mix-14lufs.wav")
        total,lufs,peak,delta = kit["verify"](output,count/30,cover)
        ffmpeg = kit["FFMPEG"]
        raw = subprocess.run([str(ffmpeg.with_name("ffprobe.exe")),"-v","error","-show_streams",
                              "-show_format","-of","json",str(output)],capture_output=True,text=True,check=True)
        probe = json.loads(raw.stdout)
        streams = {s["codec_type"]:s for s in probe["streams"]}
        v,a = streams["video"],streams["audio"]
        assert (v["width"],v["height"],v["codec_name"],v["avg_frame_rate"]) == (1080,1920,"h264","30/1")
        assert (a["codec_name"],a["sample_rate"],a["channels"]) == ("aac","48000",2)
        assert int(v["nb_frames"]) == count+8 and -15 < lufs < -13 and -2.6 < peak < -.7
        kit["ff"]("-xerror","-i",output,"-map","0:v","-map","0:a","-f","null","NUL")
        shutil.copytree(staging/"cover-verify",OUT/"cover-verify",dirs_exist_ok=True)
        output.replace(OUT/FILENAME)
    # Media can be balanced while the native picture renders. Refresh the packed
    # bed only after those frames are complete, then recheck the saved project.
    for script in ('pack_audio_ep26.py','validate_ep26.py'):
        subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(ENGINE/'run-blender.ps1'),
            '-Blend','ep26.blend','-Script',script,'-Backend','opengl','-TimeoutMin','15'],cwd=ENGINE,check=True)
        error=REPORT/('pack-audio-error.log' if script.startswith('pack_') else 'validation-error.log')
        if error.exists():raise ValueError(error.read_text())
    digest=sha(BLEND)
    audit=json.loads((REPORT/'continuity.json').read_text())
    contacts=json.loads((REPORT/'body-contacts.json').read_text())
    assert audit['passed'] and contacts['passed'] and audit['scene_sha256']==contacts['scene_sha256']==digest
    shutil.copy2(BLEND,OUT/(TITLE+".blend"))
    shutil.copy2(AUD/"captions.srt",OUT/"EP26-captions.srt")
    shutil.copy2(REPORT/"continuity.json",OUT/"continuity.json")
    shutil.copy2(REPORT/'EP26-revised-shot-review.jpg',OUT/'EP26-shot-review.jpg')
    shutil.copy2(REPORT/'body-contacts.json',OUT/'body-contacts.json')
    shutil.copy2(AUD/'pacing-revision.json',OUT/'pacing-revision.json')
    if (REPORT/'picture-provenance.json').exists():
        shutil.copy2(REPORT/'picture-provenance.json',OUT/'picture-provenance.json')
    report = dict(episode="EP26",title=TITLE,output=FILENAME,seconds=round(total/30,3),
                  picture_frames=count,cover_frames=8,frames=total,fps=30,source_size=[842,1497],
                  delivered_size=[1080,1920],engine="EEVEE",samples=12,loudness_lufs=lufs,true_peak_dbtp=peak,
                  cover_readback_error=round(delta,3),caption_font=FONT_NAME,caption_groups=timeline["caption_groups"],
                  highlight=HIGHLIGHT,codec="H.264 / AAC stereo 48 kHz",video_sha256=sha(OUT/FILENAME),
                  blend_sha256=digest,picture_source_sha256=picture_digest,
                  revision='Tighter line cuts, cleared contacts, six-second golem fight',
                  fight_seconds=6.0,complete_geometry_scan=contacts['passed'],
                  audio_mix_sha256=sha(AUD/'EP26-mix.wav'),audio_bed_sha256=sha(AUD/'EP26-bed.wav'))
    (OUT/"render-report.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")
    print(json.dumps(report,indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage",choices=("assemble","covers","sheet"))
    args = parser.parse_args()
    {"assemble":assemble,"covers":cover_set,"sheet":contact_sheet}[args.stage]()
