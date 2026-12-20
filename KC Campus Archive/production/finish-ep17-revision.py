"""Prepare the proven frame reuse or export the revised EP17 master."""
import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path
import runpy

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BLENDER = HERE/"blender"
REPORTS = BLENDER/"renders"/"EP17"/"Revised"
FRAMES = BLENDER/"frames_ep17_revised"
ORIGINAL = BLENDER/"frames_ep17"
AUDIO = ROOT/"Audio"/"Revisions"/"EP17"
OUTPUT = ROOT/"Videos"/"EP17"/"Revised"
TITLE = "The Shadow League Controller"
VIDEO = OUTPUT/"KC-Campus-Show-EP17-The-Shadow-League-Controller-Revised.mp4"
SCENE = BLENDER/"ep17_revised.blend"


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source,"sha256").hexdigest()


def intact(path):
    if not path.is_file() or path.stat().st_size<1000:
        return False
    with path.open("rb") as f:
        if f.read(2)!=b"\xff\xd8":
            return False
        f.seek(-2,2)
        return f.read(2)==b"\xff\xd9"


def prepare():
    plan=json.loads((AUDIO/"timeline.json").read_text(encoding="utf-8"))
    audit=json.loads((REPORTS/"continuity.json").read_text(encoding="utf-8"))
    frame_map=json.loads((REPORTS/"frame-reuse.json").read_text(encoding="utf-8"))
    build=digest(SCENE)
    assert audit["source_sha256"]==build==frame_map["revision_sha256"]
    assert audit["contact_pass"] and audit["exit_pass"] and not audit["intersections"]
    assert audit["program_frames"]==plan["end"]-1 and audit["sample_step"]==1
    assert digest(BLENDER/"ep17.blend")==frame_map["source_sha256"]

    FRAMES.mkdir(parents=True,exist_ok=True)
    marker=FRAMES/"scene-sha256.txt"
    if marker.exists() and marker.read_text(encoding="utf-8").strip()!=build:
        raise ValueError("Existing revision frames are from another scene. Keep them separate before rendering.")
    if not marker.exists() and any(FRAMES.glob("f*.jpg")):
        raise ValueError("Frame cache lacks a matching scene receipt.")
    receipt=REPORTS/"reused-frames.json"
    if receipt.exists():
        saved=json.loads(receipt.read_text(encoding="utf-8"))
        assert saved["scene_sha256"]==build
    else:
        saved={"scene_sha256":build,"count":0,"files":{}}
    marker.write_text(build+"\n",encoding="utf-8")
    for key,source in frame_map["reuse"].items():
        old=ORIGINAL/f"f{source:04d}.jpg"
        new=FRAMES/f"f{int(key):04d}.jpg"
        if intact(new):
            continue
        if not intact(old):
            continue
        with Image.open(old) as im:
            if im.size!=(842,1497):
                raise ValueError(f"Cached source {old.name} has unexpected dimensions.")
        temp=new.with_suffix(".pending")
        shutil.copyfile(old,temp)
        temp.replace(new)
        saved["files"][key]=source
    saved["count"]=len(saved["files"])
    receipt.write_text(json.dumps(saved,indent=2)+"\n",encoding="utf-8")
    print(f"{saved['count']} matching picture frames reused in the revision.")


def finish():
    plan=json.loads((AUDIO/"timeline.json").read_text(encoding="utf-8"))
    frame_count=plan["end"]-1
    absent=[f for f in range(1,frame_count+1) if not intact(FRAMES/f"f{f:04d}.jpg")]
    if absent:
        raise ValueError(f"Can't export before rendering frame {absent[0]}.")
    output_dir=OUTPUT/"cover"
    output_dir.mkdir(parents=True,exist_ok=True)
    art=("Short-cover.png","Short-cover-feed200.png","alt-cover-gamepad.png","alt-cover-gamepad-feed200.png")
    for name in art:
        shutil.copyfile(OUTPUT.parent/"cover"/name,output_dir/name)
    for name in (f"UPLOAD - EP17 {TITLE}.md",f"EP17 {TITLE} - tag research.md"):
        shutil.copyfile(OUTPUT.parent/name,OUTPUT/name)
    steps=runpy.run_path(str(HERE/"assemble-ep05.py"))
    _,font,face,highlight=steps["EPISODES"]["EP17"]
    encode=steps["ENCODE"].copy()
    encode[encode.index("-preset")+1]="fast"
    encode[encode.index("-crf")+1]="17"
    duration=frame_count/30
    cover=output_dir/art[0]
    with tempfile.TemporaryDirectory(dir=OUTPUT,prefix=".assembly-") as staging:
        program=Path(staging)/"program.mp4"
        steps["make_master"](program,duration,30,FRAMES,AUDIO/"EP17-mix.wav",font,highlight,
            "format=yuv420p,hqdn3d=1.05:0.85:0:0,",encode,intro_punch=False,caption_size=82,video_only=True)
        steps["finish"](VIDEO,program,cover,duration,encode,program_audio=program.parent/"mix-14lufs.wav")
    frames,loudness,peak,delta=steps["verify"](VIDEO,duration,cover)
    shutil.copyfile(AUDIO/"captions.srt",OUTPUT/"EP17-captions.srt")
    shutil.copyfile(SCENE,OUTPUT/f"{TITLE} - Revised.blend")
    with Image.open(FRAMES/"f0001.jpg") as image:
        source_size=list(image.size)
    reuse=json.loads((REPORTS/"reused-frames.json").read_text(encoding="utf-8"))
    report=dict(output=VIDEO.name,revision=2,seconds=round(duration+8/30,3),frames=frames,fps=30,
        size=[1080,1920],sourceFps=30,sourceSize=source_size,upscale=source_size!=[1080,1920],
        pictureSeconds=duration,loudnessLUFS=loudness,truePeakDBTP=peak,finalCoverFrames=8,
        coverFrameMaxMeanColorError=round(delta,2),captionFont=face,captionColor=highlight,captionSize=82,
        sha256=digest(VIDEO),audioMux="One AAC stream with a silent cover tail",
        reused_rendered_frames=reuse["count"],videoEncoding={"crf":17,"preset":"fast"})
    (OUTPUT/"render-report.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))


if __name__=="__main__":
    if sys.argv[1:]==["prepare"]:
        prepare()
    elif sys.argv[1:]==["export"]:
        finish()
    else:
        raise SystemExit("Use prepare or export.")
