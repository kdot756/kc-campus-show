
"""Validate the EP17 upload master and extract full-size review frames."""

from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import runpy

import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
AUDIO=ROOT/"Audio"/"EP17"
VIDEO=ROOT/"Videos"/"EP17"
REVIEW=ROOT/"production"/"blender"/"renders"/"EP17"
TOOLS=Path("C:/Users/kenda/AppData/Local/Programs/Stremio")
REVISED=sys.argv[1:]==["--revised"]
if REVISED:
    AUDIO=ROOT/"Audio"/"Revisions"/"EP17"
    VIDEO=VIDEO/"Revised"
    REVIEW=REVIEW/"Revised"
label="-Revised" if REVISED else ""
MASTER=VIDEO/f"KC-Campus-Show-EP17-The-Shadow-League-Controller{label}.mp4"
BLEND=VIDEO/("The Shadow League Controller - Revised.blend" if REVISED else
             "The Shadow League Controller.blend")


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
    assert (AUDIO/"captions.srt").read_bytes()==(VIDEO/"EP17-captions.srt").read_bytes()
    return dict(groups=len(groups),words=sum(len(words) for _,_,words in groups),
                minimum_seconds=round(min(end-start for start,end,_ in groups),3))


def audio_samples(path,rate):
    result=subprocess.run([str(TOOLS/"ffmpeg.exe"),"-nostdin","-v","error","-i",str(path),
                           "-map","0:a:0","-ac","1","-ar",str(rate),"-f","f32le","pipe:1"],
                          capture_output=True,check=True)
    return np.frombuffer(result.stdout,dtype="<f4").astype(np.float64)


def check_audio_sync(plan):
    rate=4000
    reference=audio_samples(AUDIO/"EP17-mix.wav",rate)
    decoded=audio_samples(MASTER,rate)
    radius=round(.085*rate)
    maximum=0
    minimum=1.
    for row in plan["lines"]:
        center=round((row["start"]+row["end"])*.5*rate)
        first,until=center-1300,center+1300
        expected=reference[first:until].copy()
        expected-=expected.mean()
        window=decoded[first-radius:until+radius]
        series=np.lib.stride_tricks.sliding_window_view(window,len(expected))
        energy=np.sum(series*series,axis=1)-np.sum(series,axis=1)**2/len(expected)
        score=np.correlate(window,expected,"valid")/np.sqrt(energy*np.dot(expected,expected))
        closest=int(np.argmax(score))
        maximum=max(maximum,abs(closest-radius))
        minimum=min(minimum,float(score[closest]))
    assert maximum<=rate/30 and minimum>.94,(maximum,minimum)
    return dict(dialogue_samples=len(plan["lines"]),maximum_offset_ms=round(1000*maximum/rate,2),
                minimum_correlation=round(minimum,4))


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
    assert int(video["start_pts"])==int(audio["start_pts"])==0
    packets=json.loads(call("ffprobe.exe","-v","error","-select_streams","v:0","-show_packets",
                            "-show_entries","packet=pts","-of","json",MASTER).stdout)["packets"]
    tb=Fraction(video["time_base"])
    pts=sorted(int(packet["pts"]) for packet in packets)
    assert len(pts)==program+8
    assert all(abs((b-a)*tb - Fraction(1,30))<=tb for a,b in zip(pts,pts[1:]))
    assert report["seconds"]<=plan["runtime_ceiling"] and digest(MASTER)==report["sha256"]
    assert digest(BLEND)==audit["source_sha256"]
    assert audit["sample_step"]==1 and audit["program_frames"]==program and audit["line_cuts"]==17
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
    for image_name in ("Short-cover.png","alt-cover-gamepad.png","Short-cover-feed200.png","alt-cover-gamepad-feed200.png"):
        with Image.open(VIDEO/"cover"/image_name) as im:
            assert im.width==200 if image_name.endswith("feed200.png") else im.size==(1080,1920)
            im.verify()
    notes=dict(
        source_resolution=report["sourceSize"],source_scene_sha256=audit["source_sha256"],
        program_frames=program,program_seconds=program/30,cover_frames=8,
        container_duration=float(meta["format"]["duration"]),loudness_lufs=lufs,
        true_peak_dbtp=peak,full_decode=True,faststart=True,video_pts_step="1/30",
        audio_sample_rate=48000,audio_channels=2,captions=check_caption_timing(plan),
        audio_sync=check_audio_sync(plan),
        voice_provider="ElevenLabs",voice_raw_takes=len(json.loads((AUDIO/"voices.json").read_text(encoding="utf-8"))),
        pack=dict(audio_strips=audit["packed_sounds"],textures=audit["packed_textures"]),
        inspect=dict(audited_frames=program,selected_set_barriers=audit["selected_solid_meshes"],
                     dialogue_cuts=audit["line_cuts"],max_active_rigs=int(max(audit["visible_rigs"],key=int)),
                     selected_intersections=len(audit["intersections"]),contacts=audit["contact_distances"],
                     held_frame_checks=audit["contacts"]["held_frame_checks"],exits=audit["contacts"]["exits"],
                     camera_segments=audit["camera_segments"]),
    )
    assert notes["voice_raw_takes"]==6
    if REVISED:
        before=json.loads((ROOT/"Audio"/"EP17"/"timeline.json").read_text(encoding="utf-8"))
        assert [(r["id"],r["speaker"],r["text"]) for r in before["lines"]]==[
               (r["id"],r["speaker"],r["text"]) for r in plan["lines"]]
        voices=json.loads((AUDIO/"voices.json").read_text(encoding="utf-8"))
        assert all(digest(AUDIO/row["file"])==row["sha256"] for row in voices)
        assert sum(row["fresh_take"] for row in voices)==4
        frame_check=json.loads((REVIEW/"frame-reuse.json").read_text(encoding="utf-8"))
        assert frame_check["revision_sha256"]==audit["source_sha256"]
        notes["fresh_voice_takes"]=4
        notes["retimed_voice_lines"]=len(plan["lines"])
        notes["resynced_visual_mouth_lines"]=frame_check["mouth_synced_lines"]
        notes["rendered_frames_reused"]=report["reused_rendered_frames"]
    captions = (VIDEO/"EP17-captions.srt").read_text(encoding="utf-8").lower()
    assert all(nickname not in captions for nickname in ("urkel","urkle","erkle"))
    assert abs(peak+1.5)<=.60
    b=plan["beats"]
    sample=sorted({1,*(r["f0"]+(r["f1"]-r["f0"])//3 for r in plan["lines"]),
                   *(b[key] for key in ("cold_plant","cold_wind","rewind","snack_bite","wayne_clear",
                                       "throw","wall_hit","door_slam","shade_reveal","offer","snatch",
                                       "plug","start_button","suction","into_screen","void_land","pitch_miss",
                                       "phone","slide","safe","batter_set","grand_slam","roof_hit","rug_land",
                                       "crumble","bonk_kc","double_bonk","black")),program+1,program+8})
    folder=REVIEW/"master-review"
    folder.mkdir(exist_ok=True)
    filt="+".join(f"eq(n\\,{frame-1})" for frame in sample)
    call("ffmpeg.exe","-nostdin","-v","error","-xerror","-y","-i",MASTER,"-vf","select="+filt,
         "-fps_mode","passthrough","-q:v","2",folder/"decode-%03d.jpg")
    for index,frame in enumerate(sample,1):
        (folder/f"decode-{index:03d}.jpg").replace(folder/f"f{frame:04d}.jpg")
    sheets=runpy.run_path(str(ROOT/"production"/"blender"/"renders"/"EP15"/"review-ep15.py"))["sheets"]
    sheets([folder/f"f{f:04d}.jpg" for f in sample],REVIEW,"master-sheet")
    report["verified"]=notes
    report_path.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(notes,indent=2))


if __name__=="__main__":
    main()
