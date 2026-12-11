"""Package the verified All Day, Every Day picture sequence, metadata, and editable Blender scene."""
import argparse
import hashlib
import json
import runpy
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
ENGINE=HERE/"blender"
AUDIO=ROOT/"Audio"/"EP23"
OUT=ROOT/"Videos"/"EP23"
REPORT=ENGINE/"renders"/"EP23"
SHARED=Path("C:/Users/kenda/OpenBot/Shared/KC Campus Show/Episode 23")
with (ENGINE/"ep23.blend").open("rb") as scene_file:
    FRAMES = ENGINE / ("frames_ep23_" + hashlib.file_digest(scene_file, "sha256").hexdigest()[:12])
BLEND=ENGINE/"ep23.blend"
FILENAME="KC-Campus-Show-EP23-All-Day-Every-Day.mp4"
FONT="/opt/kc/fonts/ARLRDBD.TTF"
HIGHLIGHT="#D5F66E"
TITLE="All Day, Every Day"


def need(ok,text):
    if not ok:
        raise ValueError(text)


def sha(p):
    with p.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def covers():
    folder = OUT / "cover"
    folder.mkdir(parents=True, exist_ok=True)
    for letter, frame in (("A", 37), ("B", 1783)):
        with Image.open(FRAMES / f"f{frame:04}.jpg") as still:
            still.save(folder / f"raw-{letter}.png")
    design=runpy.run_path(str(HERE/"cover-ep12.py"))["design"]
    for letter,slug,title,ink in (
        ("A","Short-cover","TRAPPED IN THE GAME","#1D1638"),
        ("B","alt-cover-token-strike","BREAK THE TOKEN","#271337"),
    ):
        design(f"raw-{letter}.png",slug,title,1410,"#F5FFE0",folder=OUT/"cover",
               glow_color="#3DBEA7",ink=ink)
        for stem in (slug,slug+"-feed200"):
            need((OUT/"cover"/(stem+".png")).stat().st_size>1000,"Missing cover "+stem)


def sources(plan,audit):
    n=plan["end"]-1
    need(audit["passed"] and audit["scene_sha256"]==sha(BLEND),"The saved scene changed after its audit.")
    need(audit["frames"]==n and len(plan["lines"])==16 and audit["sound_strips"]==17,"Audit coverage is incomplete.")
    need(n+8<=5100,"Program and cover exceed 2:50.")
    stamp=BLEND.stat().st_mtime_ns
    for i in range(1,n+1):
        path=FRAMES/f"f{i:04}.jpg"
        need(path.stat().st_mtime_ns>=stamp,f"Frame {i} predates the checked scene.")
        with Image.open(path) as im:
            need(im.size==(1080,1920),f"Frame {i} is not native 1080x1920.")
        with path.open("rb") as fp:
            fp.seek(-2,2)
            need(fp.read(2)==b"\xff\xd9",f"Frame {i} is incomplete.")
    groups=[]
    for line in (AUDIO/"captions-timings.tsv").read_text(encoding="utf8").splitlines():
        typ,*values=line.split("\t")
        if typ=="G":
            groups.append((float(values[0]),float(values[1]),[]))
        if typ=="W":
            groups[-1][2].append(values[1])
    texts=[s.splitlines()[-1].split() for s in (AUDIO/"captions.srt").read_text(encoding="utf8").strip().split("\n\n")]
    need(len(texts)==len(groups),"Caption groups differ between text and picture")
    need(all(1<=len(x)<=3 and x==text for (_,__,x),text in zip(groups,texts)),"Caption group or text mismatch.")
    need(all(z-a>=.4499 for a,z,_ in groups),"Caption shorter than 0.45 seconds.")
    need(all(x[1]<=y[0] for x,y in zip(groups,groups[1:])),"Two caption groups overlap.")
    need(all(any(line["start"]-.002<=a<z<=line["end"]+.002 for line in plan["lines"]) for a,z,_ in groups),
         "At least one caption crosses its line ending.")
    return n,len(groups),round(min(z-a for a,z,_ in groups),3)


def samples(path,ffmpeg,plan):
    folder=OUT/"check"
    folder.mkdir(exist_ok=True)
    keys=("toss","slurp","suck","spark","beach","slash","dodge","shatter","landing","controller")
    starts=sorted({1,45,plan["end"],*(plan["beats"][k] for k in keys)})
    test="+".join(f"eq(n\\,{f-1})" for f in starts)
    subprocess.run([str(ffmpeg),"-y","-hide_banner","-loglevel","error","-i",str(path),"-an",
                    "-vf","select="+test,"-fps_mode","passthrough",str(folder/"sample-%02d.png")],check=True)
    font=ImageFont.truetype(FONT,17)
    for offset in range(0,len(starts),8):
        end=min(offset+8,len(starts))
        sheet=Image.new("RGB",(800,736),"#191327")
        draw=ImageDraw.Draw(sheet)
        for i in range(offset,end):
            with Image.open(folder/f"sample-{i+1:02}.png") as im:
                need(im.size==(1080,1920),"Decoded master lost image dimensions.")
                im.thumbnail((185,330),Image.Resampling.LANCZOS)
                x,y=((i-offset)%4)*200+7,((i-offset)//4)*368+6
                sheet.paste(im,(x,y))
            draw.text((x,y+333),f"Frame {starts[i]} | {(starts[i]-1)/30:.2f}s",font=font,fill="#F4EDFF")
        sheet.save(OUT/f"EP23-All-Day-Every-Day-master-sheet-{offset//8+1}.jpg",quality=92)


def assemble():
    timeline=json.loads((AUDIO/"timeline.json").read_text(encoding="utf-8"))
    audit=json.loads((REPORT/"continuity.json").read_text(encoding="utf-8"))
    n,count_groups,minimum=sources(timeline,audit)
    covers()
    a=runpy.run_path(str(HERE/"assemble-ep05.py"))
    ffmpeg=a["FFMPEG"]
    enc=a["ENCODE"].copy()
    enc[enc.index("-preset")+1]="fast"
    enc[enc.index("-crf")+1]="17"
    duration=n/30
    with TemporaryDirectory(dir=OUT,prefix=".ep23-export-") as directory:
        staging=Path(directory)
        program=staging/"program.mp4"
        output=staging/FILENAME
        master=OUT/FILENAME
        a["make_master"](program,duration,30,FRAMES,AUDIO/"EP23-mix.wav",FONT,HIGHLIGHT,
                         "format=yuv420p,hqdn3d=.9:.8:0:0,",enc,intro_punch=False,caption_size=82,video_only=True)
        cover=OUT/"cover"/"Short-cover.png"
        a["finish"](output,program,cover,duration,enc,program_audio=staging/"mix-14lufs.wav")
        frames,lufs,peak,delta=a["verify"](output,duration,cover)
        need(abs(lufs+14)<=.65 and abs(peak+1.5)<=1.05,"Check measured AAC loudness or peaks.")
        probe=json.loads(subprocess.run([str(ffmpeg.with_name("ffprobe.exe")),"-v","error","-show_streams",
                           "-show_format","-of","json",str(output)],capture_output=True,text=True,check=True).stdout)
        v,s=(next(x for x in probe["streams"] if x["codec_type"]==kind) for kind in ("video","audio"))
        need(v["codec_name"]=="h264" and v["avg_frame_rate"]=="30/1" and int(v["nb_frames"])==n+8,
             "Incorrect master video codec, frame rate, or count.")
        need((v["width"],v["height"],v["pix_fmt"],v.get("color_space"))==(1080,1920,"yuv420p","bt709"),
             "Incorrect picture dimensions or color settings.")
        need((s["codec_name"],s["sample_rate"],s["channels"])==("aac","48000",2),"Incorrect master audio format.")
        shutil.copytree(staging/"cover-verify",OUT/"cover-verify",dirs_exist_ok=True)
        output.replace(master)
    subprocess.run([str(ffmpeg),"-v","error","-xerror","-i",str(master),"-map","0:v","-map","0:a","-f","null","-"],check=True)
    samples(master,ffmpeg,timeline)
    r=dict(output=FILENAME,runtime_seconds=round((n+8)/30,3),picture_frames=n,cover_frames=8,
           frames=frames,fps=30,source_size=[1080,1920],delivery_size=[1080,1920],upscaled=False,
           loudness_lufs=lufs,true_peak_dbtp=peak,cover_readback_error=round(delta,3),caption_font="Arial Rounded MT Bold",
           highlight=HIGHLIGHT,caption_groups=count_groups,shortest_caption_seconds=minimum,
           sha256=sha(master),blend_sha256=audit["scene_sha256"],checked_cast=audit["max_active_cast"],
           engine="EEVEE",samples=16,video_codec="H.264",audio_codec="48 kHz stereo AAC",episode="EP23",title=TITLE)
    report_file=OUT/"render-report.json"
    report_file.write_text(json.dumps(r,indent=2)+"\n",encoding="utf8")
    shutil.copy2(BLEND,OUT/"All Day, Every Day.blend")
    shutil.copy2(AUDIO/"captions.srt",OUT/"EP23-All-Day-Every-Day-captions.srt")
    shutil.copy2(REPORT/"continuity.json",OUT/"continuity.json")
    SHARED.mkdir(parents=True,exist_ok=True)
    for f in OUT.iterdir():
        if f.is_file():
            shutil.copy2(f,SHARED/f.name)
    for name in ("Short-cover","Short-cover-feed200","alt-cover-token-strike","alt-cover-token-strike-feed200"):
        target=SHARED/"cover"
        target.mkdir(exist_ok=True)
        shutil.copy2(OUT/"cover"/f"{name}.png",target/f"{name}.png")
    print(json.dumps(r,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--covers-only",action="store_true")
    args=parser.parse_args()
    (covers if args.covers_only else assemble)()
