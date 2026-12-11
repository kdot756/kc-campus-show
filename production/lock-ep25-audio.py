"""Lock EP25 dialogue, captions, sound cues and coverage to the same 30 fps timeline."""
import hashlib
import importlib.util
import json
import math
import re
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d
from scipy.signal import resample_poly
import torch

project, delivery = map(Path,sys.argv[1:])
root=project/"Audio/EP25"
lab=project.parent.parent/"_voice-lab"
ff=Path.home()/"AppData/Local/Programs/Stremio/ffmpeg.exe"
sfx=runpy.run_path("C:/Users/kenda/OpenBot/Agents/agent-51b3ecdb-f81a-4007-9144-9ae1c91f1344/ep22-action/sound-pass.py")
spec=importlib.util.spec_from_file_location("voice_script",lab/"voice-script.py")
voice=importlib.util.module_from_spec(spec)
sys.path.insert(0,str(lab))
spec.loader.exec_module(voice)
torch.set_num_threads(4)
align=voice.Aligner()

fps,rate,step=30,48000,1600
lines=json.loads((root/"script-lines.json").read_text(encoding="utf8"))
locked=root/"locked"
locked.mkdir(exist_ok=False)
result,media,caption_rows,checks=[],{},[],{}
group_ids="A B B B B C D D E F G H I J K L M M M".split()
assert len(lines)==len(group_ids)==19

def gate_ranges(mask,start):
    edges=np.flatnonzero(np.diff(np.r_[False,mask,False]))
    return [[int(start+a),int(start+b-1)] for a,b in zip(edges[::2],edges[1::2])]

def wave_rms(x):
    return np.sqrt(np.mean(x.astype(np.float64).reshape(-1,step)**2,axis=1))

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def write_json(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf8")

def process(*args,**opts):
    return subprocess.run([str(ff),"-v","error","-nostdin",*map(str,args)],check=True,**opts)

for r,group in zip(lines,group_ids):
    lid,actor=r["id"],r["speaker"]
    fname=f"{lid}_{re.sub(r'[^A-Za-z]','',actor)}{'_VO' if r['vo'] else ''}.wav"
    source,sr=sf.read(root/fname,dtype="float32")
    assert sr==rate and source.ndim==1
    wave=source.copy()
    if lid=="L13a":
        raw=process("-f","f32le","-ar",rate,"-ac",1,"-i","pipe:0","-af","atempo=.79",
            "-f","f32le","pipe:1",input=wave.tobytes(),capture_output=True).stdout
        wave=np.frombuffer(raw,dtype=np.float32).copy()
    envelope=np.sqrt(np.maximum(0,uniform_filter1d(wave**2,240)))
    active=np.flatnonzero(envelope>.003)
    begin=max(0,int(active[0])-240)
    finish=min(len(wave),int(active[-1])+160)
    wave=wave[begin:finish]
    # Frame-align the unvoiced margin without dropping an initial consonant.
    if lid=="L13b":
        end=next((e for e in range(len(wave),max(len(wave)-960,step),-16)
                  if np.sqrt(np.mean(wave[e-step:e]**2))>.026),None)
        assert end and len(wave)-end<=960,("final phoneme",len(wave),end)
        wave=wave[:end]
        wave=np.pad(wave,((-len(wave))%step,0))
    else:
        wave=np.pad(wave,(0,(-len(wave))%step))
    # Remove only the lead/release margins measured below the speech gate.
    if lid=="L05":
        wave=wave[:-3*step]
    elif lid=="L07":
        wave=wave[3*step:]
    elif lid=="L12":
        wave=wave[:-step]
    wave[:96]*=np.linspace(0,1,96)
    wave[-96:]*=np.linspace(1,0,96)
    n=len(wave)//step
    assert n>=14
    local=wave_rms(wave)>.025
    voiced=np.flatnonzero(local)
    if result:
        prev=result[-1]
        gap=max(0,min(2,3-(prev["end_frame"]-prev["last_voiced_frame"])-int(voiced[0])))
        f0=prev["f1"]+gap
        # Preserve any exceptionally quiet utterance ends instead of cutting words.
        assert 0<=f0+int(voiced[0])-prev["last_voiced_frame"]-1<=3,(lid,int(voiced[0]),prev["id"])
    else:
        gap,f0=0,1
    f1=f0+n
    pause_spans=[[int(a)+f0+1,int(b)+f0-1] for a,b in zip(voiced,voiced[1:]) if b-a>5]
    mouth=local.copy()
    mouth[voiced[-1]]=False
    if r["vo"]:
        mouth[:]=False
    dest=locked/fname
    sf.write(dest,wave,rate,subtype="PCM_24")
    assert np.array_equal(wave_rms(sf.read(dest,dtype="float32")[0])>.025,local)
    media[lid]=wave
    result.append(dict(id=lid,actor=actor,line=r["line"],vo=r["vo"],set=r["set"],group=group,
         f0=f0,f1=f1,start_frame=f0,end_frame=f1-1,gap_before_frames=gap,file="locked/"+fname,
         start=(f0-1)/fps,stop=(f1-1)/fps,first_voiced_frame=int(voiced[0])+f0,
         last_voiced_frame=int(voiced[-1])+f0,voiced_ranges=gate_ranges(local,f0),
         internal_pauses_over_4_frames=pause_spans,mouth_and_talk_nod_ranges=gate_ranges(mouth,f0)))

    voiced_words=voice.script_words(r["spoken"].replace("—"," — "))
    display_words=voice.script_words(r["line"].replace("—"," — ").replace("R As","RAs")
         .replace("E M F","EMF").replace("D S","DS").replace("C D","CD").replace("I D K","IDK"))
    assert len(display_words)==len(voiced_words),(lid,display_words,voiced_words)
    signal=resample_poly(wave,voice.RATE,rate).astype(np.float32)
    times,score=align(signal,voiced_words)
    if times is None or score<=.60:
        # Slow only the alignment input so rapid speech has enough model steps.
        times,score=align(resample_poly(signal,6,5).astype(np.float32),voiced_words)
        if times is not None:
            times=[[a/1.2,b/1.2] for a,b in times]
    assert times is not None and score>.60,(lid,score)
    checks[lid]=dict(alignment=round(score,3),sha256=digest(dest))
    count=math.ceil(len(display_words)/3)
    assert count*14<=n,(lid,n,count)
    # Balanced groups avoid a one-word orphan at the end of a speed read.
    slots=[list(a) for a in np.array_split(np.arange(len(display_words)),count)]
    bounds=[0]
    for ix,indices in enumerate(slots[1:],1):
        want=round(times[indices[0]][0]*fps)
        bounds.append(max(bounds[-1]+14,min(want,n-(count-ix)*14)))
    bounds.append(n)
    for ix,indices in enumerate(slots):
        a,b=bounds[ix:ix+2]
        starts=[a]
        for j,i in enumerate(indices[1:],1):
            starts.append(max(starts[-1]+1,min(round(times[i][0]*fps),b-(len(indices)-j))))
        caption_rows.append(dict(line=lid,f0=f0+a,f1=f0+b,
                                 words=[[f0+s,display_words[i]] for s,i in zip(starts,indices)]))
    print(lid,n,round(score,3),flush=True)

ending=result[-1]["f1"]-1
assert ending==result[-1]["last_voiced_frame"] and (ending+8)/fps<=170
seq={}
for r in result:
    seq.setdefault(r["group"],[]).append(r)
coverage=[]
for key,rs in seq.items():
    coverage.append(dict(group=key,line_ids=[r["id"] for r in rs],first_frame=rs[0]["f0"],end_frame=rs[-1]["end_frame"]))
# A short beat stays on the prior established camera. Scene changes retain their own setup.
while (short:=next((i for i,s in enumerate(coverage) if
       (coverage[i+1]["first_frame"] if i+1<len(coverage) else ending+1)-s["first_frame"]<60),None)) is not None:
    assert short>0 and coverage[short]["group"] not in ("D","L")
    prior,segment=coverage[short-1],coverage.pop(short)
    prior["line_ids"]+=segment["line_ids"]
    prior["end_frame"]=segment["end_frame"]
for idx,g in enumerate(coverage):
    g["end_frame"]=(coverage[idx+1]["first_frame"]-1 if idx+1<len(coverage) else ending)
    assert g["end_frame"]-g["first_frame"]+1>=60
line={r["id"]:r for r in result}
def at(lid,ratio=0):
    r=line[lid]
    return r["f0"]+round((r["end_frame"]-r["f0"])*ratio)

rewind=at("L02")-10
beats=dict(rewind=rewind,lounge=at("L02"),flashback=at("L04"),scanner=at("L06",.64),
           chest_burst=at("L06",.96),hoodie_release=at("L08",.34),hoodie_book_contact=at("L08",.34)+12,
           gable_wall=at("L09",.71),core_windup=at("L10a",.14),core_impact=at("L10a",.72),
           scanner_reverse=at("L11",.27),vortex=at("L11",.56),clothes_land=at("L11",.93),
           present=at("L12"),pretzel_release=at("L13",.84),final_button=at("L13b"))
def tc(f):
    ms=round((f-1)*1000/fps)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"

srt,tsv=[],[]
for i,cap in enumerate(caption_rows,1):
    a,b=cap["f0"],cap["f1"]
    assert b-a>=14 and 1<=len(cap["words"])<=3
    srt.append(f"{i}\n{tc(a)} --> {tc(b)}\n"+" ".join(w for _,w in cap["words"]))
    tsv.append(f"G\t{(a-1)/fps:.5f}\t{(b-1)/fps:.5f}")
    tsv.extend(f"W\t{(f-1)/fps:.5f}\t{w}" for f,w in cap["words"])
assert caption_rows[-1]["f1"]==ending+1
(root/"captions.srt").write_text("\n\n".join(srt)+"\n",encoding="utf8")
(root/"captions-timings.tsv").write_text("\n".join(tsv)+"\n",encoding="utf8")

voice_bus=np.zeros(ending*step,dtype=np.float32)
for r in result:
    voice_bus[(r["f0"]-1)*step:(r["f1"]-1)*step]=media[r["id"]]
bed=np.zeros((len(voice_bus),2),dtype=np.float32)
def add(f,wave,gain,pan=0):
    first=(f-1)*step
    w=wave[:len(bed)-first]*gain
    angle=(pan+1)*np.pi/4
    bed[first:first+len(w)]+=w[:,None]*np.array([np.cos(angle),np.sin(angle)])
time,tone,transient=sfx["time"],sfx["tone"],sfx["transient"]
hit,pass_by,puff,fizz=sfx["hit"],sfx["pass_by"],sfx["puff"],sfx["fizz"]
for a,b,notes,spacing,level in [(1,rewind,(55,58,61,60),15,.025),
        (at("L02"),beats["flashback"],(57,64,60,67),21,.013),
        (beats["flashback"],beats["present"],(43,46,50,49,46,42),19,.021),
        (beats["present"],beats["final_button"],(57,64,60,67),21,.014)]:
    for i,f in enumerate(range(a,b,spacing)):
        t=time(.46)
        hz=440*2**((notes[i%len(notes)]-69)/12)
        add(f,(tone(t,hz)+.18*tone(t,hz*2))*transient(t,10,.014),level)
for f in range(15, min(91,rewind-5),13):
    add(f,hit("wood"),.049,(-.22 if f%2 else .22))
add(rewind,pass_by(10/fps,"cloth"),.16)
add(at("L02",.05),sfx["paper"](.17),.070,-.22)
add(at("L04",.18),hit("wood"),.070,-.18)
add(at("L05",.83),puff(.60),.061,.22)
add(beats["scanner"],fizz(),.10,.2)
add(beats["chest_burst"],hit("wood"),.22)
add(beats["chest_burst"],puff(.70),.12)
for f in range(at("L07",.25),line["L07"]["f1"]-3,11):
    add(f,hit("wood"),.067,.24)
add(at("L07",.62),pass_by(.27,"cloth"),.105,-.26)
add(beats["hoodie_release"],pass_by(12/fps,"cloth"),.078,.26)
add(beats["hoodie_book_contact"],hit("book"),.23)
add(beats["gable_wall"],puff(.40),.07,-.2)
add(beats["core_windup"],pass_by(.34,"cloth"),.095,-.18)
add(beats["core_impact"],hit("book"),.28)
add(beats["core_impact"],puff(.49),.19)
add(beats["vortex"],fizz(),.105)
add(beats["vortex"],puff(.70),.14)
add(beats["clothes_land"],hit("body"),.14)
add(beats["pretzel_release"],sfx["paper"](.18),.06)
duck=1-.33*np.clip(uniform_filter1d(np.abs(voice_bus),2400)/.08,0,1)
bed*=duck[:,None]
bed[-800:]*=np.linspace(1,0,800)[:,None]
sf.write(root/"EP25-bed.wav",bed,rate,subtype="PCM_24")
mix=bed+voice_bus[:,None]
process("-f","f32le","-ar",rate,"-ac",2,"-i","pipe:0","-af",
        f"loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000,atrim=end_sample={len(mix)}",
        "-c:a","pcm_s24le",root/"EP25-mix.wav",input=mix.astype(np.float32).tobytes())
assert sf.info(root/"EP25-mix.wav").frames==ending*step
report=subprocess.run([str(ff),"-nostdin","-hide_banner","-i",str(root/"EP25-mix.wav"),
   "-af","ebur128=peak=true","-f","null","NUL"],check=True,capture_output=True,text=True).stderr
loud=float(re.findall(r"\bI:/s*(-?[/d.]+) LUFS",report)[-1])
peak=float(re.findall(r"\bPeak:/s*(-?[/d.]+) dBFS",report)[-1])
assert -15<loud<-13 and -2.8<peak<-.8,(loud,peak)
write_json(root/"timeline.json",dict(fps=fps,rate=rate,end=ending+1,program_frames=ending,cover_frames=8,
    frame_convention="1-based, f1 exclusive",lines=result,shots=coverage,beats=beats))
files=["timeline.json","captions.srt","captions-timings.tsv","EP25-bed.wav","EP25-mix.wav","voices.json"]
write_json(root/"audio-verification.json",dict(program_frames=ending,program_seconds=ending/fps,
    planned_cover_frames=8,line_count=len(result),caption_groups=len(caption_rows),last_voiced_frame=ending,
    last_caption_frame=ending,rewind_range=[rewind,rewind+9],review_mix_lufs=loud,review_mix_true_peak=peak,
    saves={name:digest(root/name) for name in files},lines=checks,ear_review="pending"))
shared_audio=delivery/"Locked Audio"
shared_audio.mkdir(exist_ok=False)
shutil.copytree(locked,shared_audio/"locked")
for name in files+["audio-verification.json"]:
    shutil.copy2(root/name,shared_audio/name)
    assert digest(root/name)==digest(shared_audio/name)
print("Verified",ending,len(result),len(caption_rows),loud,peak,flush=True)
