"""Verify the full-size EP21 frame set and the finished audio, picture, and captions."""
import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
BLENDER=ROOT/"production"/"blender"
REPORT=BLENDER/"renders"/"EP21"
FRAMES=BLENDER/"frames_ep21"
AUDIO=ROOT/"Audio"/"EP21"
OUT=ROOT/"Videos"/"EP21"
SHARED=Path("C:/Users/kenda/OpenBot/Shared/KC Campus Show/Episode 21")
VIDEO=OUT/"KC-Campus-Show-EP21-The-Midterm-All-Nighter.mp4"
FF=Path("C:/Users/kenda/AppData/Local/Programs/Stremio/")
PLAN=json.loads((AUDIO/"timeline.json").read_text(encoding="utf-8"))
SIZE=(1080,1920)
COUNT=PLAN["end"]-1
FPS=30


def need(ok,message):
    if not ok:
        raise ValueError(message)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def source_frames():
    audit=json.loads((REPORT/"continuity.json").read_text(encoding="utf-8"))
    scene=BLENDER/"ep21.blend"
    need(audit["passed"] and audit["blend_sha256"]==sha(scene),"Scene changed after its last audit")
    frame_stamp=scene.stat().st_mtime_ns
    for n in range(1,COUNT+1):
        path=FRAMES/f"f{n:04}.jpg"
        need(path.stat().st_mtime_ns>=frame_stamp,f"Source frame {n} predates the audited scene")
        with Image.open(path) as im:
            need(im.size==SIZE and im.format=="JPEG",f"Source frame {n} is not native 1080 by 1920")
        with path.open("rb") as image:
            image.seek(-2,2)
            need(image.read()==b"\xff\xd9",f"Truncated source frame {n}")
    print(f"Verified all {COUNT} native 1080 x 1920 source JPEGs against the audited scene.")
    return audit


def captions():
    groups=[]
    for line in (AUDIO/"captions-timings.tsv").read_text(encoding="utf-8").splitlines():
        kind,*parts=line.split("\t")
        if kind=="G":
            groups.append((float(parts[0]),float(parts[1]),[]))
        elif kind=="W":
            start=float(parts[0])
            groups[-1][2].append((start,parts[1]))
    need(all(1<=len(words)<=3 for _,__,words in groups),"Caption group with invalid word count")
    need(all(z-a>=.4499 for a,z,_ in groups),"Caption group shorter than 0.45 s")
    need(all(x[1]<=y[0] for x,y in zip(groups,groups[1:])),"Caption groups overlap")
    need(all(any(l["start"]-.002<=a<z<=l["end"]+.002 for l in PLAN["lines"]) for a,z,_ in groups),
         "Caption group extends past a dialogue cut")
    need(all(a-.003<=t<=z+.003 for a,z,words in groups for t,_ in words),"A highlight extends past its group")
    srt=(AUDIO/"captions.srt").read_text(encoding="utf-8").strip().split("\n\n")
    matching=[block.splitlines()[-1].split() for block in srt]
    need(len(matching)==len(groups),"SRT and baked caption group counts differ")
    need(all([w for _,w in words]==text for text,(_,__,words) in zip(matching,groups)),
         "SRT and burned caption text differ")
    return dict(groups=len(groups),words=sum(len(w) for _,__,w in groups),
                shortestGroupSeconds=round(min(z-a for a,z,_ in groups),3))


def annotated_samples():
    folder=OUT/"check"
    folder.mkdir(exist_ok=True)
    all_frames=[1,22,209,494,815,1242,1330,1531,1630,1911,2140,2359,2522,2530,2594,2705,2765,2887]
    select="+".join(f"eq(n\\,{i-1})" for i in all_frames)
    subprocess.run([str(FF/"ffmpeg.exe"),"-y","-hide_banner","-loglevel","error","-i",str(VIDEO),"-an",
                    "-vf","select="+select,"-fps_mode","passthrough",str(folder/"sample-%02d.png")],check=True)
    files=sorted(folder.glob("sample-*.png"))
    need(len(files)==len(all_frames),"Could not decode all final picture examples")
    for page in range(2):
        width,height=200,378
        image=Image.new("RGB",(5*width,2*height),"#181822")
        draw=ImageDraw.Draw(image)
        font=ImageFont.truetype("/opt/kc/fonts/bahnschrift.ttf",17)
        for j,file in enumerate(files[page*10:page*10+10]):
            with Image.open(file) as frame:
                need(frame.size==SIZE,f"Decoded master sample {file.name} lost resolution")
                frame.thumbnail((188,340),Image.Resampling.LANCZOS)
                x,y=(j%5)*width+6,(j//5)*height+7
                image.paste(frame,(x,y))
                f=all_frames[page*10+j]
                draw.text((x,y+347),f"Frame {f}  {(f-1)/30:0.2f}s",font=font,fill="#f0dbc8")
        image.save(OUT/f"EP21-master-sheet-{page+1}.jpg",quality=92)


def verify_master(audit, subtitle):
    probe=json.loads(subprocess.run([str(FF/"ffprobe.exe"),"-v","error","-show_streams","-show_format",
                          "-of","json",str(VIDEO)],capture_output=True,text=True,check=True).stdout)
    v,a=(next(s for s in probe["streams"] if s["codec_type"]==t) for t in ("video","audio"))
    need(v["codec_name"]=="h264" and (v["width"],v["height"])==SIZE and v["avg_frame_rate"]=="30/1",
         "Master picture format is not native 1080x1920, 30 fps, H.264")
    need(v["pix_fmt"]=="yuv420p" and v.get("color_space")=="bt709","Master is missing YouTube-compatible colors")
    need(a["codec_name"]=="aac" and a["sample_rate"]=="48000" and a["channels"]==2,"Master audio format mismatch")
    need(int(v["nb_frames"])==COUNT+8 and float(probe["format"]["duration"])<170,"Master exceeds frame or time limit")
    report_path=OUT/"render-report.json"
    r=json.loads(report_path.read_text(encoding="utf-8"))
    need(r["finalCoverFrames"]==8 and r["coverFrameMaxMeanColorError"]<10,"Master cover does not match eight frames")
    need(abs(r["loudnessLUFS"]+14)<=.6,"Master loudness is outside target")
    need(abs(r["truePeakDBTP"]+1.5)<=1.0,"Master true peak is outside target")
    need(r["sha256"]==sha(VIDEO),"Master file differs from its measured hash")
    need(sha(OUT/"The Midterm All-Nighter.blend")==audit["blend_sha256"],"Packed delivery file did not match audited scene")
    need(sha(OUT/"EP21-captions.srt")==sha(AUDIO/"captions.srt"),"Delivered SRT differs from the frame-locked captions")
    annotated_samples()
    r.update(blendSha256=audit["blend_sha256"],nativeSourceFrames=COUNT,
             auditedScene=audit["passed"],maximumVisibleCast=audit["peak_cast_with_sentinel"],
             minBodyGapMeters=audit["minimum_visible_body_gap_m"],captions=subtitle,
             localRenderSettings=dict(engine="EEVEE",samples=16,batchSize=100),
             verifiedMedia=dict(video=v["codec_name"],audio=a["codec_name"],audioHz=48000,channels=2))
    report_path.write_text(json.dumps(r,indent=2)+"\n",encoding="utf-8")
    shutil.copy2(REPORT/"continuity.json",OUT/"continuity.json")
    for file in (VIDEO,OUT/"The Midterm All-Nighter.blend",OUT/"EP21-captions.srt",report_path,OUT/"continuity.json",
                 OUT/"EP21 The Midterm All-Nighter - tag research.md",OUT/"UPLOAD - EP21 The Midterm All-Nighter.md",
                 OUT/"EP21-master-sheet-1.jpg",OUT/"EP21-master-sheet-2.jpg"):
        shutil.copy2(file,SHARED/file.name)
    covers=SHARED/"cover"
    covers.mkdir(exist_ok=True)
    for path in (OUT/"cover").glob("*.png"):
        if not path.name.startswith("raw-"):
            shutil.copy2(path,covers/path.name)
    print(f"Verified and copied {VIDEO.name}: {r['seconds']} seconds, {r['loudnessLUFS']} LUFS, {r['truePeakDBTP']} dBTP")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--frames-only",action="store_true")
    args=parser.parse_args()
    audit=source_frames()
    subtitle=captions()
    print(subtitle)
    if not args.frames_only:
        verify_master(audit,subtitle)


if __name__=="__main__":
    main()
