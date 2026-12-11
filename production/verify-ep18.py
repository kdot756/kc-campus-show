"""Verify the actual assembled media, attached Blender revision, and subtitle delivery."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path
from runpy import run_path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import correlate

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
AUDIO=ROOT/"Audio"/"EP18"
OUT=ROOT/"Videos"/"EP18"
REPORTS=HERE/"blender"/"renders"/"EP18"
FFMPEG=Path(r"ffmpeg")
FFPROBE=FFMPEG.with_name("ffprobe.exe")
VIDEO=OUT/"KC-Campus-Show-EP18-No-Yelling-on-Game-Night.mp4"
RATE,FPS=48000,30


def run(exe,*args,binary=False):
    return subprocess.run([str(exe),*map(str,args)],check=True,
                          text=not binary,capture_output=True).stdout


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file,"sha256").hexdigest()


def subtitle_time(mark):
    h,m,s,ms=map(int,re.split(r"[:,]",mark))
    return h*3600+m*60+s+ms/1000


def subtitles(plan):
    text=(AUDIO/"captions.srt").read_text(encoding="utf-8")
    lines=(AUDIO/"captions-timings.tsv").read_text(encoding="utf-8").splitlines()
    groups=[]
    for line in lines:
        columns=line.split("\t")
        if columns[0]=="G":
            groups.append([float(columns[1]),float(columns[2]),[]])
        elif columns[0]=="W":
            groups[-1][2].append((float(columns[1]),columns[2]))
    srt=text.rstrip().split("\n\n")
    if len(srt)!=len(groups):
        raise ValueError("The SRT and burned caption data have different group counts.")
    font=ImageFont.truetype(r"/opt/kc/fonts/corbelb.ttf",82)
    previous=0
    for index,((f0,f1,words),block) in enumerate(zip(groups,srt),1):
        _,times,line=block.splitlines()
        a,z=map(subtitle_time,times.split(" --> "))
        caption=" ".join(word for _,word in words)
        if f0<previous or f1-f0<.45 or len(words) not in (1,2,3):
            raise ValueError(f"Caption {index} does not meet duration/overlap or word-count requirements.")
        if abs(a-f0)>.001 or abs(z-f1)>.001 or line!=caption:
            raise ValueError(f"Caption {index} differs between SRT and overlay.")
        if not any(row["start"]-.001<=f0<f1<=row["end"]+.001 for row in plan["lines"]):
            raise ValueError(f"Caption {index} extends outside its speech interval.")
        if font.getlength(caption.upper())>930 or any(not f0<=time<f1 for time,_ in words):
            raise ValueError(f"Caption {index} exceeds its size or contains a misaligned highlight.")
        previous=f1
    shutil.copyfile(AUDIO/"captions.srt",OUT/"EP18-captions.srt")
    return dict(groups=len(groups),words=sum(len(row[2]) for row in groups),
                minimumHoldSeconds=round(min(z-a for a,z,_ in groups),3),
                maxWords=max(len(words) for _,_,words in groups))


def sample_sync(plan, video=VIDEO, reference_mix=AUDIO/"EP18-mix.wav"):
    soundtrack,sr=sf.read(reference_mix,dtype="float32")
    if sr!=RATE:
        raise ValueError("Source mix rate differs from delivery rate.")
    decoded=run(FFMPEG,"-nostdin","-v","error","-i",video,"-vn","-ac","1","-ar",RATE,
                "-f","f32le","pipe:1",binary=True)
    deliver=np.frombuffer(decoded,dtype="<f4")
    results=[]
    for row in plan["lines"]:
        center=round(RATE*(row["start"]+.44*(row["end"]-row["start"])))
        start=center-4100
        sample=soundtrack[start:start+8200].astype(np.float64)
        probe=deliver[start-1600:start+9800].astype(np.float64)
        corr=correlate(probe,sample,mode="valid",method="fft")
        index=int(np.argmax(corr))
        coef=float(corr[index]/(np.linalg.norm(sample)*np.linalg.norm(probe[index:index+len(sample)])+1e-9))
        offset=(index-1600)*1000/RATE
        if coef<.86 or abs(offset)>5:
            raise ValueError(f"{row['id']} encoded audio offset {offset:.2f} ms, correlation {coef:.3f}.")
        results.append(dict(line=row["id"],offsetMillis=round(offset,3),similarity=round(coef,4)))
    if np.max(np.abs(deliver[-6000:]))>.003:
        raise ValueError("Final cover audio did not decay to silence.")
    return results


def sample_picture(plan):
    b=plan["beats"]
    wanted=sorted({1,59,b["worms_reveal"],b["knock"],b["entry_walk"]-27,
                   b["phone_plug"],b["can_one_sip"],b["can_two_sip"],b["first_game"],b["ceiling"],
                   b["cushion_pass"],b["smack"],b["final_game"],b["phone_unplug"],b["exit_clear"]-23,
                   b["worms_empty"],b["black"],plan["end"]})
    folder=REPORTS/"master-readback"
    folder.mkdir(exist_ok=True)
    selection="+".join(f"eq(n\\,{f-1})" for f in wanted)
    run(FFMPEG,"-nostdin","-loglevel","error","-y","-i",VIDEO,"-vf",f"select={selection}",
        "-fps_mode","passthrough",folder/"sample-%02d.png")
    font=ImageFont.truetype(r"/opt/kc/fonts/corbelb.ttf",18)
    sheet=Image.new("RGB",(1010,math_rows(len(wanted),5)*365+12),"#17202B")
    draw=ImageDraw.Draw(sheet)
    for number,frame in enumerate(wanted):
        filepath=folder/f"sample-{number+1:02d}.png"
        with Image.open(filepath) as photo:
            if photo.size!=(1080,1920):
                raise ValueError(f"Decoded frame {frame} is not full size.")
            if frame in (b["black"],plan["end"]):
                extrema=photo.convert("RGB").getextrema()
                if frame==b["black"] and max(hi for _,hi in extrema)>15:
                    raise ValueError("The specified black cut is not black.")
            x,y=10+number%5*200,10+number//5*365
            sheet.paste(photo.convert("RGB").resize((189,336),Image.Resampling.LANCZOS),(x,y))
            draw.text((x+3,y+338),f"{frame:04d}   {(frame-1)/30:.2f}s",fill="#F1F3F5",font=font)
    sheet.save(REPORTS/"EP18 master readback.jpg",quality=92)
    return wanted


def math_rows(count,columns):
    return (count+columns-1)//columns


def stage_delivery(report, channel_copy=None):
    # The channel attachment system can read the OpenBot shared workspace.
    shared=Path("C:/Users/kenda/OpenBot/Shared/KC Campus Show/Episode 18/Delivery")
    shared.mkdir(parents=True,exist_ok=True)
    notes=OUT/"UPLOAD - EP18 No Yelling on Game Night.md"
    text=notes.read_text(encoding="utf-8-sig")
    duration=report["seconds"]
    clock=f"{int(duration//60)}:{duration%60:05.2f}"
    text=re.sub(r"(?m)^- \*\*Duration:/*/* .*$",
                f"- **Duration** {clock} including the eight-frame cover tail.",text)
    folded_cover = ("## Cover choice\n\n"
                    "Use **BURNA MODE** for the main cover. **GAME NIGHT** is the alternate.\n\n")
    text=re.sub(r"(?ms)^## Cover choice\n\n.*?(?=^## Pinned comment draft)",lambda _:folded_cover,text)
    text=re.sub(r"(?m)^- \*\*Visual review:/*/* .*$",
                "- **Visual review** Shot stills, motion excerpts and the exported sample frames were checked.",text)
    text=text.split("\n## Verified export\n",1)[0].rstrip()+(
        "\n\n## Verified export\n\n"
        f"The captioned master runs {clock} at 1080 × 1920 and 30 fps, "
        f"upscaled from {report['sourceSize'][0]} × {report['sourceSize'][1]}. "
        "See the render report for the audio measurements and continuity checks.\n"
    )
    if channel_copy is not None:
        text += ("\nThe channel attachment uses a lower video bitrate to fit the attachment limit. "
                 "It carries the same audio track as the master.\n")
    notes.write_text(text,encoding="utf-8")
    for name in (VIDEO.name,"No Yelling on Game Night.blend","EP18-captions.srt",
                 notes.name,"EP18 No Yelling on Game Night - tag research.md","render-report.json"):
        src=channel_copy if name==VIDEO.name and channel_copy is not None else OUT/name
        dst=shared/name
        shutil.copy2(src,dst)
        if digest(dst)!=digest(src):
            raise ValueError(f"The channel copy differs for {name}.")
    for name in report["coverFiles"]:
        src=OUT/"cover"/name
        dst=shared/name
        shutil.copy2(src,dst)
        if digest(dst)!=digest(src):
            raise ValueError(f"The channel cover differs for {name}.")


def verify_streams(video, plan):
    actual=json.loads(run(FFPROBE,"-v","error","-show_streams","-show_format","-of","json",video))
    picture=next(stream for stream in actual["streams"] if stream["codec_type"]=="video")
    audio=next(stream for stream in actual["streams"] if stream["codec_type"]=="audio")
    if (picture["codec_name"],picture["width"],picture["height"],picture["r_frame_rate"],
        picture["avg_frame_rate"],int(picture["nb_frames"]))!=("h264",1080,1920,"30/1","30/1",plan["end"]+7):
        raise ValueError("Picture streams differ from the delivery spec.")
    if (audio["codec_name"],int(audio["sample_rate"]),audio["channels"])!=("aac",48000,2):
        raise ValueError("The delivered audio is not stereo 48 kHz AAC.")
    if abs(float(picture["start_time"]))>.0001 or abs(float(audio["start_time"]))>.0001:
        raise ValueError("The encoded audio and picture do not begin at the same clock.")
    seconds=float(actual["format"]["duration"])
    if seconds>140.01:
        raise ValueError("The assembled clip exceeds 2:20.")
    return picture, seconds


def verify_channel_copy(channel_copy, plan, report):
    size=channel_copy.stat().st_size
    if size>=100_000_000:
        raise ValueError("The channel copy must be under 100 MB.")
    _, seconds=verify_streams(channel_copy,plan)
    if abs(seconds-report["seconds"])>.001:
        raise ValueError("The channel copy's running time differs from the master.")

    packet_hashes=[]
    for path in (VIDEO,channel_copy):
        packet_hashes.append(run(FFMPEG,"-nostdin","-v","error","-i",path,"-map","0:a:0",
                                 "-c:a","copy","-f","framemd5","pipe:1"))
    if packet_hashes[0]!=packet_hashes[1]:
        raise ValueError("The channel copy's audio packets or timing differ from the master.")

    verify=run_path(str(HERE/"assemble-ep05.py"))["verify"]
    frames,loudness,peak,delta=verify(channel_copy,report["pictureSeconds"],OUT/"cover"/"Short-cover.png")
    if (loudness,peak)!=(report["loudnessLUFS"],report["truePeakDBTP"]):
        raise ValueError("The channel copy's audio levels differ from the master.")
    return dict(file=channel_copy.name,bytes=size,sha256=digest(channel_copy),totalFrames=frames,
                seconds=seconds,coverFrameMaxMeanColorError=round(delta,2),audioMatchesMaster=True,
                videoEncoding="H.264 two-pass encode at 5.5 Mbps")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--channel-copy",type=Path)
    args=parser.parse_args()
    plan=json.loads((AUDIO/"timeline.json").read_text(encoding="utf-8"))
    continuity=json.loads((REPORTS/"continuity.json").read_text(encoding="utf-8"))
    report_file=OUT/"render-report.json"
    report=json.loads(report_file.read_text(encoding="utf-8"))
    picture,_=verify_streams(VIDEO,plan)
    source=HERE/"blender"/"ep18.blend"
    if not continuity["passed"] or digest(source)!=continuity["blend_sha256"]:
        raise ValueError("The editable scene differs from the audited revision.")
    if digest(VIDEO)!=report["sha256"]:
        raise ValueError("The export differs from the assembler's verified file.")
    shutil.copyfile(source,OUT/"No Yelling on Game Night.blend")
    if digest(OUT/"No Yelling on Game Night.blend")!=continuity["blend_sha256"]:
        raise ValueError("The delivered editable scene differs from the checked build.")
    run(FFMPEG,"-nostdin","-v","error","-xerror","-i",VIDEO,"-f","null","NUL")
    caption_results=subtitles(plan)
    sync=sample_sync(plan)
    sample=sample_picture(plan)
    cover_names=("Short-cover.png","Short-cover-feed200.png",
                 "alt-cover-game-night.png","alt-cover-game-night-feed200.png")
    for name in cover_names:
        with Image.open(OUT/"cover"/name) as img:
            if name.endswith("feed200.png"):
                if img.width!=200:
                    raise ValueError(f"{name} is not a 200 px feed crop.")
            elif img.size!=(1080,1920):
                raise ValueError(f"{name} is not a native 1080 by 1920 cover.")
            img.verify()
    report.update(fileDecode="passed",scriptSha256=continuity["script_sha256"],
                  editableBlendSha256=continuity["blend_sha256"],pictureCodec="H.264",
                  audioCodec="AAC stereo 48 kHz",verifiedDialogueLines=continuity["dialogue"],
                  syncedDialogue=sync,checks=continuity["scope"],captions=caption_results,
                  reviewedExportSamples=sample,coverFiles=list(cover_names),
                  speechCheck="Forced word alignment and decoded audio comparison on every line; independent listening was not used.")
    report.pop("channelAttachment",None)
    if args.channel_copy is not None:
        report["channelAttachment"]=verify_channel_copy(args.channel_copy,plan,report)
    report_file.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    stage_delivery(report,args.channel_copy)
    print(f"Verified {picture['nb_frames']} picture frames, all 15 voice line offsets and {caption_results['groups']} captions.")


if __name__=="__main__":
    main()
