
"""Validate the EP15 upload master and extract full-size review frames."""

from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
AUDIO=ROOT/"Audio"/"EP15"
VIDEO=ROOT/"Videos"/"EP15"
REVIEW=ROOT/"production"/"blender"/"renders"/"EP15"
TOOLS=Path("C:/Users/kenda/AppData/Local/Programs/Stremio")
MASTER=VIDEO/"KC-Campus-Show-EP15-The-900Hz-Rizz-Chip.mp4"


def call(program,*args):
    return subprocess.run([str(TOOLS/program),*map(str,args)],capture_output=True,check=True,
                          text=True,encoding="utf-8",errors="replace")


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source,"sha256").hexdigest()


def check_caption_timing(timeline):
    groups=[]
    for record in (AUDIO/"captions-timings.tsv").read_text(encoding="utf-8").splitlines():
        cols=record.split("\t")
        if cols[0]=="G":
            groups.append([float(cols[1]),float(cols[2]),[]])
        else:
            groups[-1][2].append((float(cols[1]),cols[2]))
    assert all(.45 <= end-start and 1<=len(words)<=3 and all(start<=when<end for when,_ in words)
               for start,end,words in groups)
    assert all(a[1]<=b[0] for a,b in zip(groups,groups[1:]))
    assert all(any(row["start"]-.001<=start and end<=row["end"]+.001 for row in timeline["lines"])
               for start,end,_ in groups)
    assert all(len(word) for _,_,words in groups for _,word in words)
    assert (AUDIO/"captions.srt").read_bytes()==(VIDEO/"EP15-captions.srt").read_bytes()
    return dict(groups=len(groups),words=sum(len(words) for _,_,words in groups),
                minimum_seconds=round(min(end-start for start,end,_ in groups),3))


def main():
    plan=json.loads((AUDIO/"timeline.json").read_text(encoding="utf-8"))
    audit=json.loads((REVIEW/"continuity.json").read_text(encoding="utf-8"))
    report_path=VIDEO/"render-report.json"
    report=json.loads(report_path.read_text(encoding="utf-8"))
    program=plan["end"]-1
    meta=json.loads(call("ffprobe.exe","-v","error","-show_streams","-show_format","-of","json",MASTER).stdout)
    stream={row["codec_type"]:row for row in meta["streams"]}
    video,audio=(stream[k] for k in ("video","audio"))
    assert (video["codec_name"],video["width"],video["height"],video["pix_fmt"])==("h264",1080,1920,"yuv420p")
    assert Fraction(video["r_frame_rate"])==30
    assert (audio["codec_name"],audio["sample_rate"],audio["channels"])==("aac","48000",2)
    packets=json.loads(call("ffprobe.exe","-v","error","-select_streams","v:0","-show_packets",
                            "-show_entries","packet=pts","-of","json",MASTER).stdout)["packets"]
    tb=Fraction(video["time_base"])
    pts=sorted(int(packet["pts"]) for packet in packets)
    assert len(pts)==program+8
    assert all(abs((b-a)*tb - Fraction(1,30))<=tb for a,b in zip(pts,pts[1:]))
    assert report["seconds"]<=135 and digest(MASTER)==report["sha256"]
    assert digest(VIDEO/"The 900Hz Rizz Chip.blend")==audit["source_sha256"]
    assert audit["sample_step"]==1 and audit["program_frames"]==program and audit["line_cuts"]==18
    assert audit["contact_pass"] and audit["exit_pass"] and not audit["intersections"]
    assert int(max(audit["visible_rigs"],key=int))<=5
    audio_check=call("ffmpeg.exe","-nostdin","-hide_banner","-nostats","-xerror","-i",MASTER,
                     "-af","ebur128=peak=true","-f","null","NUL").stderr
    lufs=float(re.findall(r"\bI:/s*(-?[./d]+) LUFS",audio_check)[-1])
    peak=float(re.findall(r"\bPeak:/s*(-?[./d]+) dBFS",audio_check)[-1])
    assert abs(lufs+14)<=1 and peak<0
    with MASTER.open("rb") as file:
        head=file.read(131072)
        assert 0<head.find(b"moov") and (head.find(b"mdat")<0 or head.find(b"moov")<head.find(b"mdat"))
    for image_name in ("Short-cover.png","alt-cover-kelp.png","Short-cover-feed200.png","alt-cover-kelp-feed200.png"):
        with Image.open(VIDEO/"cover"/image_name) as im:
            assert im.width==200 if image_name.endswith("feed200.png") else im.size==(1080,1920)
            im.verify()
    notes=dict(
        source_resolution=report["sourceSize"],source_scene_sha256=audit["source_sha256"],
        program_frames=program,program_seconds=program/30,cover_frames=8,
        container_duration=float(meta["format"]["duration"]),loudness_lufs=lufs,
        true_peak_dbtp=peak,full_decode=True,faststart=True,video_pts_step="1/30",
        audio_sample_rate=48000,audio_channels=2,captions=check_caption_timing(plan),
        voice_provider="ElevenLabs",voice_raw_takes=len(json.loads((AUDIO/"voices.json").read_text(encoding="utf-8"))),
        pack=dict(audio_strips=audit["packed_sounds"],textures=audit["packed_textures"]),
        inspect=dict(audited_frames=program,selected_set_barriers=audit["selected_solid_meshes"],
                     dialogue_cuts=audit["line_cuts"],max_active_rigs=int(max(audit["visible_rigs"],key=int)),
                     selected_intersections=len(audit["intersections"]),contacts=audit["contact_distances"],
                     held_frame_checks=audit["contacts"]["held_frame_checks"],exits=audit["contacts"]["exits"],
                     camera_segments=audit["camera_segments"]),
    )
    assert notes["voice_raw_takes"]==6
    assert (VIDEO/"EP15-captions.srt").read_text(encoding="utf-8").count("Urkle")==1
    assert abs(peak+1.5)<=.6
    b=plan["beats"]
    sample=sorted({1,31,92,*(r["f0"]+(r["f1"]-r["f0"])//3 for r in plan["lines"]),
                   *(b[key] for key in ("bite","phone","nickname","chip_reveal","snatch","lounge_clear","clip","spill",
                                       "pulse","hearts","mr_sip","mr_clear","stomp","smash","realize","peek","black")),
                   program+1,program+8})
    if audit.get("revision")==2:
        notes["editorial"]=audit["editorial"]
        sample=sorted(set(sample)|{b["nickname"]-5,b["nickname"]+3,b["snatch"]+11,b["spill"]+5,b["spill"]+8,
                                   b["charge"]+14,b["mr_clear"]+5,b["smash"]-3,b["smash"]+1,b["realize"]-5})
    folder=REVIEW/"master-review"
    folder.mkdir(exist_ok=True)
    filt="+".join(f"eq(n\\,{frame-1})" for frame in sample)
    call("ffmpeg.exe","-nostdin","-v","error","-xerror","-y","-i",MASTER,"-vf","select="+filt,
         "-fps_mode","passthrough","-q:v","2",folder/"decode-%03d.jpg")
    for index,frame in enumerate(sample,1):
        (folder/f"decode-{index:03d}.jpg").replace(folder/f"f{frame:04d}.jpg")
    subprocess.run([sys.executable,str(REVIEW/"review-ep15.py"),"master","--frames",*map(str,sample)],check=True)
    report["revision"]=audit.get("revision",1)
    report["verified"]=notes
    report_path.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(notes,indent=2))


if __name__=="__main__":
    main()
