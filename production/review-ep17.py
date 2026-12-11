"""Assemble the director's full-speed EP17 samples from the audited frame revision."""
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import subprocess

ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/"production"/"blender"
REPORTS=HERE/"renders"/"EP17"
MOTION=REPORTS/"motion-review"
AUDIO=ROOT/"Audio"/"EP17"
STAGED=Path("C:/Users/kenda/OpenBot/Shared/KC Campus Show/EP17 Shadow League/Director Review")
TOOLS=runpy.run_path(str(ROOT/"production"/"assemble-ep05.py"))
FONT,HIGHLIGHT=TOOLS["EPISODES"]["EP17"][1::2]
FF=TOOLS["ff"]


def caption_groups():
    groups=[]
    for line in (AUDIO/"captions-timings.tsv").read_text(encoding="utf-8").splitlines():
        tag,time,value=line.split("\t")
        if tag=="G":
            groups.append((float(time),float(value),[]))
        else:
            groups[-1][2].append((float(time),value))
    return groups


def clip(segment,index,groups,source_time):
    first,until=segment["first"],segment["until"]
    frames=MOTION/f"{index:02d}"
    assert all((frames/f"f{f:04d}.jpg").stat().st_mtime_ns>=source_time for f in range(first,until))
    start=(first-1)/30
    end=(until-1)/30
    length=(until-first)/30
    tsv=MOTION/f"{index:02d}-captions.tsv"
    lines=[]
    for a,b,words in groups:
        if a<end and b>start:
            lines.append(f"G\t{max(a-start,0):.6f}\t{min(b,end)-start:.6f}")
            lines.extend(f"W\t{max(t-start,0):.6f}\t{word}" for t,word in words if t<end)
    tsv.write_text("\n".join(lines)+"\n",encoding="utf-8")
    cap=subprocess.Popen([str(TOOLS["CAPTION_BIN"]),str(tsv),"-",f"{length+.14:.6f}","30",
                          FONT,"0","540","240","41",HIGHLIGHT],stdout=subprocess.PIPE)
    path=MOTION/f"{index:02d}.mp4"
    try:
        FF("-framerate","30","-start_number",first,"-i",frames/"f%04d.jpg",
           "-thread_queue_size","16","-f","rawvideo","-pixel_format","bgra",
           "-video_size","540x240","-framerate","30","-i","-",
           "-ss",f"{start:.6f}","-i",AUDIO/"EP17-mix.wav",
           "-filter_complex_threads","2","-filter_complex",
           "[0:v]scale=540:960:flags=lanczos,setsar=1[bg];[bg][1:v]overlay=0:475:eof_action=pass,format=yuv420p[v]",
           "-map","[v]","-map","2:a","-t",f"{length:.6f}",
           "-c:v","libx264","-preset","veryfast","-crf","23","-threads","4",
           "-c:a","aac","-b:a","128k","-movflags","+faststart",path,stdin=cap.stdout)
    finally:
        cap.stdout.close()
        cap.wait()
    return path


def main():
    scene=HERE/"ep17.blend"
    source_hash=hashlib.sha256(scene.read_bytes()).hexdigest()
    audit=json.loads((REPORTS/"continuity.json").read_text(encoding="utf-8"))
    assert audit["source_sha256"]==source_hash and audit["sample_step"]==1
    assert audit["contact_pass"] and audit["exit_pass"] and not audit["intersections"]
    assert (MOTION/"scene.sha256").read_text(encoding="utf-8").strip()==source_hash
    segments=json.loads((MOTION/"clips.json").read_text(encoding="utf-8"))
    assert all(row["sample_fps"]==30 for row in segments)
    groups=caption_groups()
    paths=[clip(row,index,groups,scene.stat().st_mtime_ns) for index,row in enumerate(segments,1)]
    sequence=MOTION/"preview.ffconcat"
    sequence.write_text("ffconcat version 1.0\n"+"".join(f"file '{path.name}'\n" for path in paths),encoding="utf-8")
    STAGED.mkdir(exist_ok=True,parents=True)
    preview=STAGED/"EP17 Director motion preview.mp4"
    FF("-f","concat","-safe","0","-i",sequence,"-c","copy","-movflags","+faststart",preview)
    FF("-xerror","-i",preview,"-f","null","NUL")
    sheets=runpy.run_path(str(REPORTS.parent/"EP15"/"review-ep15.py"))["sheets"]
    anchors=[]
    accumulated=0
    entries=[]
    for index,row in enumerate(segments,1):
        a,z=row["first"],row["until"]
        anchors.extend(MOTION/f"{index:02d}"/f"f{min(z-1,a+round((z-a)*(k+1)/5)):04d}.jpg" for k in range(4))
        entries.append(f"- {(a-1)/30:05.2f}–{(z-1)/30:05.2f}s in episode. "
                       f"{row['label']} begins at {accumulated/30:.2f}s in preview.")
        accumulated+=z-a
    sheets(anchors,STAGED,"EP17 shot atlas")
    shutil.copy2(REPORTS/"continuity.json",STAGED/"EP17 continuity.json")
    content="\n".join([
        "EP17 — The Ultrasonic Home Run Bat",
        "Director review",
        "",
        f"The {accumulated/30:.2f}-second preview plays the selected beats at 30 fps with the locked dialogue, mix and captions.",
        "The full program runs 67.167 seconds before the eight-frame cover. The shot atlas uses original episode frames.",
        "",
        *entries,
        "",
        "The original 17-line script contains no Urkel nickname. Wayne addresses KC in L04.",
        "Check the controller throw and handoff, arrivals through the TV and onto the diamond, "
        "Michael's slide, the ball and roof contacts, and both cartoon gags.",
        f"The Blender audit sampled all {audit['program_frames']:,} frames and checked {audit['line_cuts']} dialogue boundaries.",
        "",
        f"Scene SHA-256 {source_hash}",
    ])
    (STAGED/"EP17 Director review.txt").write_text(content+"\n",encoding="utf-8")
    print(f"EP17 Director motion preview: {accumulated/30:.2f} seconds, {len(segments)} clips.")


if __name__=="__main__":
    main()