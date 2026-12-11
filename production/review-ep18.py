"""Review the episode shot atlas and audio-synced motion excerpts."""
import argparse
import json
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
REPORTS=HERE/"blender"/"renders"/"EP18"
FFMPEG=Path(r"ffmpeg")
AUDIO=ROOT/"Audio"/"EP18"
FONT=Path(r"/opt/kc/fonts/corbelb.ttf")
CAPTION_BIN = ROOT.parents[1] / "Reddit Stories" / "_scraper" / "caption-frames.exe"


def atlas(folder, basename, per_page=25):
    revision_time = (HERE/"blender"/"ep18.blend").stat().st_mtime_ns
    pictures=sorted(p for p in folder.glob("f*.jpg") if p.stat().st_mtime_ns>=revision_time)
    if not pictures:
        raise ValueError(f"No review pictures in {folder}.")
    font=ImageFont.truetype(str(FONT),17)
    width,height=178,316
    for page in range(math.ceil(len(pictures)/per_page)):
        block=pictures[page*per_page:(page+1)*per_page]
        h=math.ceil(len(block)/5)*(height+30)+8
        sheet=Image.new("RGB",(5*(width+12)+10,h),"#131923")
        draw=ImageDraw.Draw(sheet)
        for i,file in enumerate(block):
            x,y=10+(i%5)*(width+12),7+(i//5)*(height+30)
            with Image.open(file) as picture:
                sheet.paste(picture.convert("RGB").resize((width,height),Image.Resampling.LANCZOS),(x,y))
            n=int(file.stem[1:])
            draw.text((x,y+height+4),f"F{n:04d}   {(n-1)/30:.2f}s","#F2F0E9",font=font)
        sheet.save(REPORTS/f"{basename}-{page+1}.jpg",quality=92)
    print(f"{len(pictures)} stills on {math.ceil(len(pictures)/per_page)} sheets.")


def ff(*args, stdin=None):
    subprocess.run([str(FFMPEG),"-nostdin","-hide_banner","-loglevel","error","-y",*map(str,args)],check=True,stdin=stdin)


def concat_path(path):
    return path.resolve().as_posix().replace("'","'\\''")


def cut_captions(path,start,length):
    subset=[]
    active=False
    for line in (AUDIO/"captions-timings.tsv").read_text(encoding="utf-8").splitlines():
        kind,time,last=line.split("\t")
        t=float(time)-start
        if kind=="G":
            end=float(last)-start
            active=end>0 and t<length
            if active:
                subset.append(f"G\t{max(0,t):.4f}\t{min(length,end):.4f}")
        elif active:
            subset.append(f"W\t{max(0,t):.4f}\t{last}")
    path.write_text("\n".join(subset)+"\n",encoding="utf-8")


def preview(folder, out_name):
    spans=json.loads((folder/"spans.json").read_text(encoding="utf-8"))
    reels=[]
    review=[]
    elapsed=0.
    for i,(name,first,last,step) in enumerate(spans,1):
        cadence=list(range(first,last+1,step))
        length=len(cadence)*step/30
        sequence=[]
        for frame in cadence:
            path=folder/f"f{frame:04d}.jpg"
            if not path.is_file():
                raise ValueError(f"Missing review frame {frame} in {name}.")
            sequence += [f"file '{concat_path(path)}'",f"duration {step/30:.8f}"]
        sequence.append(f"file '{concat_path(path)}'")
        listing=folder/f"clip-{i:02d}.ffconcat"
        listing.write_text("ffconcat version 1.0\n"+"\n".join(sequence)+"\n",encoding="utf-8")
        out=folder/f"clip-{i:02d}.mp4"
        start=(first-1)/30
        tsv=folder/f"clip-{i:02d}-captions.tsv"
        cut_captions(tsv,start,length)
        cap=subprocess.Popen([str(CAPTION_BIN),str(tsv),"-",f"{length+.1:.6f}","30",
                              str(FONT),"0","432","192","33","#83EFEF"],stdout=subprocess.PIPE)
        graph=("[0:v]fps=30,scale=432:768:flags=lanczos,setsar=1[bg];"
               "[bg][2:v]overlay=0:380:format=auto:eof_action=pass[v]")
        try:
            ff("-safe",0,"-f","concat","-i",listing,"-ss",f"{start:.8f}",
               "-i",AUDIO/"EP18-mix.wav","-f","rawvideo","-pixel_format","bgra",
               "-video_size","432x192","-framerate","30","-i","-",
               "-filter_complex",graph,"-map","[v]","-map","1:a","-t",f"{length:.8f}",
               "-c:v","libx264","-preset","veryfast","-crf",20,"-pix_fmt","yuv420p",
               "-c:a","aac","-b:a","128k",out,stdin=cap.stdout)
        finally:
            cap.stdout.close()
            cap.wait()
        reels.append(out)
        review.append({"action":name,"preview_seconds":round(elapsed,3),"episode_seconds":round((first-1)/30,3),
                       "sample_step":step,"frames":[first,cadence[-1]]})
        elapsed+=length
    combine=folder/"clips.ffconcat"
    combine.write_text("ffconcat version 1.0\n"+"\n".join(f"file '{concat_path(x)}'" for x in reels)+"\n",encoding="utf-8")
    ff("-safe",0,"-f","concat","-i",combine,"-c","copy","-movflags","+faststart",REPORTS/f"{out_name}.mp4")
    (REPORTS/f"{out_name} timings.json").write_text(json.dumps(review,indent=2)+"\n",encoding="utf-8")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("mode",choices=("atlas","motion"))
    parser.add_argument("--folder",type=Path)
    parser.add_argument("--name")
    args=parser.parse_args()
    if args.mode=="atlas":
        atlas(args.folder or REPORTS/"review",args.name or "EP18 shot sheet")
    else:
        preview(args.folder or REPORTS/"motion-review",args.name or "EP18 motion review")


if __name__=="__main__":
    main()
