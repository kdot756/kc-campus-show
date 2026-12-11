"""Add the Blackwood look-lock sound cues without moving the dialogue or picture beats."""
import hashlib
import json
import re
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

master, creator = map(Path,sys.argv[1:])
export = creator/"Blackwood Sound Pass"
export.mkdir(exist_ok=False)
lock=creator/"Locked Audio"
timeline=json.loads((lock/"timeline.json").read_text(encoding="utf8"))
beats=timeline["beats"]
ff=Path.home()/"AppData/Local/Programs/Stremio/ffmpeg.exe"
sfx=runpy.run_path("C:/Users/kenda/OpenBot/Agents/agent-51b3ecdb-f81a-4007-9144-9ae1c91f1344/ep22-action/sound-pass.py")
time,tone,air,transient=(sfx[k] for k in ("time","tone","air","transient"))
rate,step=48000,1600

def sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file,"sha256").hexdigest()

def offset(frame):
    return (frame-1)*step

def ff_run(*args, **kw):
    return subprocess.run([str(ff),"-nostdin","-hide_banner",*map(str,args)],check=True,**kw)

bed,sr=sf.read(lock/"EP25-bed.wav",dtype="float32")
assert sr==rate and len(bed)==timeline["program_frames"]*step
dialogue=np.zeros(len(bed),dtype=np.float32)
for r in timeline["lines"]:
    wave,sr=sf.read(lock/r["file"],dtype="float32")
    assert sr==rate and len(wave)==offset(r["f1"])-offset(r["f0"])
    dialogue[offset(r["f0"]):offset(r["f1"])]=wave

cues=[]
def add(name,frame,data,gain,pan=0):
    start=offset(frame)
    values=data[:len(bed)-start]*gain
    angle=(pan+1)*np.pi/4
    bed[start:start+len(values)]+=values[:,None]*np.array([np.cos(angle),np.sin(angle)])
    cues.append(dict(name=name,first_frame=frame,last_frame=frame+(len(values)-1)//step))

flash,present=beats["flashback"],beats["present"]
t=time((present-flash)/30)
wind=air(t,(84,540))*(.3+.7*np.sin(2*np.pi*.071*t)**2)
floor_drone=(tone(t,51)+.23*tone(t,102)+.16*tone(t,77))*(.73+.27*np.sin(2*np.pi*.132*t))
envelope=np.minimum(1,t/.33)*np.minimum(1,(t[-1]-t)/.29)
add("Blackwood wind and low floorboard drone",flash,(.26*wind+.74*floor_drone)*envelope,.019)
ripple_first=flash-10
bed[offset(ripple_first):offset(flash)]*=np.linspace(1,.04,10*step)[:,None]
add("Flashback ripple",ripple_first,sfx["pass_by"](10/30,"cloth"),.095,-.15)
add("Distant oak hinge creak",flash+28,sfx["scrape"](.61,"wood"),.071,-.46)
for frame,side in [(flash+49,-.41),(flash+108,.39),(beats["scanner"]-17,-.32)]:
    t=time(.14)
    buzz=(.65*tone(t,120)+.29*air(t,(360,2400)))*transient(t,18,.004)
    add("Sconce dip buzz",frame,buzz,.058,side)
t=time(.67)
roar=(.57*tone(t,101,-76)+.19*tone(t,183,-218)+.55*air(t,(125,720)))*transient(t,5.9,.022)
add("Laundry monster roar",beats["chest_burst"]+1,roar,.12,.02)
add("Vortex suction",beats["vortex"],sfx["pass_by"](.81,"cloth"),.084,.17)
t=time(.34)
sting=(.65*tone(t,784)+.34*tone(t,988)+.12*tone(t,1175))*transient(t,17,.004)
add("Lounge snap-back sting",present,sting,.089)
margins={}
for r in timeline["lines"]:
    lo,hi=offset(r["f0"]),offset(r["f1"])
    dry=dialogue[lo:hi]
    score=bed[lo:hi]
    voiced=np.repeat(np.sqrt(np.mean(dry.reshape(-1,step)**2,axis=1))>.025,step)
    denominator=np.linalg.norm(score[voiced])*2**-.5
    if denominator==0:
        margins[r["id"]]=None
        continue
    margin=20*np.log10(np.linalg.norm(dry[voiced])/denominator)
    if margin<12.25:
        scale=10**((margin-12.25)/20)
        stretch=np.full(hi-lo,scale,dtype=np.float32)
        stretch[:64]=np.linspace(1,scale,64)
        stretch[-64:]=np.linspace(scale,1,64)
        score*=stretch[:,None]
    margins[r["id"]]=round(float(20*np.log10(np.linalg.norm(dry[voiced])/
        (np.linalg.norm(score[voiced])*2**-.5))),2)
assert min(v for v in margins.values() if v is not None)>=12
sf.write(export/"EP25-bed.wav",bed,rate,subtype="PCM_24")
mix=(bed+dialogue[:,None]).astype(np.float32)
ff_run("-v","error","-f","f32le","-ar",rate,"-ac",2,"-i","pipe:0","-af",
    f"loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000,atrim=end_sample={len(mix)}",
    "-c:a","pcm_s24le",export/"EP25-mix.wav",input=mix.tobytes())
assert sf.info(export/"EP25-mix.wav").frames==len(mix)
probe=ff_run("-i",export/"EP25-mix.wav","-af","ebur128=peak=true","-f","null","NUL",capture_output=True,text=True).stderr
loud=float(re.findall(r"\bI:/s*(-?[/d.]+) LUFS",probe)[-1])
peak=float(re.findall(r"\bPeak:/s*(-?[/d.]+) dBFS",probe)[-1])
assert -15<loud<-13 and -2.8<peak<-.8,(loud,peak)
locked_result=json.loads((lock/"audio-verification.json").read_text(encoding="utf8"))
assert sha(lock/"timeline.json")==locked_result["saves"]["timeline.json"]
receipt=dict(line_count=len(timeline["lines"]),program_frames=timeline["program_frames"],fps=30,
             audio_tail="ends with last voiced frame",timeline=str(lock/"timeline.json"),
             timeline_sha256=sha(lock/"timeline.json"),bed_sha256=sha(export/"EP25-bed.wav"),
             mix_sha256=sha(export/"EP25-mix.wav"),mix_lufs=loud,mix_true_peak_dbtp=peak,
             voices_over_bed_db=margins,new_effect_cues=cues,ear_review="pending")
(export/"sound-verification.json").write_text(json.dumps(receipt,indent=2,allow_nan=False)+"\n",encoding="utf8")
(export/"README.md").write_text(
    "# EP25 Blackwood sound handoff\n\n"
    "Use this folder's EP25-bed.wav with the 19 strips and timeline in ../Locked Audio. "
    "EP25-mix.wav contains both buses for listening or final mux. Play either the mix or the bed plus strips.\n\n"
    "The dialogue, caption timing, scene cuts, and final spoken frame are exactly the Locked Audio timeline. "
    "The cue frames in sound-verification.json include the optional sconce dips and both scene transitions.\n"
    ,encoding="utf8")
print(json.dumps(receipt,indent=2,allow_nan=False))