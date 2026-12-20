"""Cut EP26 on spoken endings, reserving time only for staged action."""
import json
import math
import re
import runpy
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d
from scipy.signal import resample_poly

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
AUD = ROOT/"Audio/EP26"
KIT = runpy.run_path(str(HERE/"mix-ep12.py"))
RATE, FPS, STEP = 48000, 30, 1600
GAPS = [9,0,0,0,6,3,42,0,180,12,60,0,0]


def build():
    import torch
    torch.set_num_threads(4)
    voice = runpy.run_path(str(ROOT.parent.parent/"_voice-lab/voice-script.py"))
    aligner = voice["Aligner"]()
    script = json.loads((AUD/"script-lines.json").read_text())
    waves, lengths = {}, {}
    locked = AUD/"locked"
    locked.mkdir(exist_ok=True)
    for row in script:
        name = row["id"]+"_"+re.sub("[^A-Za-z]","",row["speaker"])+("_VO" if row["vo"] else "")+".wav"
        signal, rate = sf.read(AUD/name,dtype="float32")
        assert rate==RATE
        envelope = np.sqrt(np.maximum(0,uniform_filter1d(signal**2,240)))
        active = np.flatnonzero(envelope>.003)
        signal = signal[max(0,active[0]-240):min(len(signal),active[-1]+240)].copy()
        signal = np.pad(signal,(0,-len(signal)%STEP))
        signal[:96] *= np.linspace(0,1,96)
        signal[-96:] *= np.linspace(1,0,96)
        sf.write(locked/name,signal,RATE,subtype="PCM_16")
        row["file"] = "locked/"+name
        waves[row["id"]],lengths[row["id"]] = signal,len(signal)//STEP

    gaps = GAPS
    target = sum(lengths.values())+sum(gaps)
    cursor, captions, checks = 1,[],{}
    for i,row in enumerate(script):
        lid = row["id"]
        signal = waves[lid]
        row.update(f0=cursor,f1=cursor+lengths[lid],start=(cursor-1)/FPS,end=(cursor+lengths[lid]-1)/FPS,set=1)
        gate = np.sqrt(np.mean(signal.reshape(-1,STEP)**2,axis=1))>.025
        gate[np.flatnonzero(gate)[-1]] = False
        row["mouth"] = [] if row["vo"] else [cursor+int(x) for x in np.flatnonzero(gate)]
        words = voice["script_words"](row["text"].replace("—"," — "))
        take = resample_poly(signal,1,2).astype(np.float32)
        times, score = aligner(take,words)
        if times is None or score<.65:
            times,score = aligner(resample_poly(take,6,5).astype(np.float32),words)
            if times is not None:
                times = [(a/1.2,b/1.2) for a,b in times]
        assert times is not None and score>.60,(lid,score)
        checks[lid] = round(score,3)
        groups = np.array_split(np.arange(len(words)),math.ceil(len(words)/3))
        assert 14*len(groups)<=lengths[lid],lid
        bounds = [0]
        for j,group in enumerate(groups[1:],1):
            bounds.append(max(bounds[-1]+14,min(round(times[group[0]][0]*FPS),lengths[lid]-14*(len(groups)-j))))
        bounds.append(lengths[lid])
        for j,group in enumerate(groups):
            a,z = bounds[j:j+2]
            starts = [a]
            for k,w in enumerate(group[1:],1):
                starts.append(max(starts[-1]+1,min(round(times[w][0]*FPS),z-len(group)+k)))
            captions.append((cursor+a,cursor+z,[(cursor+f,words[w]) for f,w in zip(starts,group)]))
        cursor += lengths[lid]+gaps[i]
        print(lid,lengths[lid],round(score,3),flush=True)
    assert cursor==target+1
    line = {r["id"]:r for r in script}
    def at(lid,t=0):
        row=line[lid]
        return row["f0"]+round((row["f1"]-row["f0"])*t)
    b = dict(rewind=at("L01",1),table=at("L02"),wing=at("L03",.17),
             wayne_exit=at("L03",1),girls=at("L04"),panic=at("L04",.35),
             coffee_down=at("L05",.30),girls_exit=at("L06",.37),
             router_slam=at("L06",.53),power=at("L06",1)+2,zap=at("L07",1),
             burst=at("L07",1)+8,papers=at("L08",.12),guide=at("L09",.70),
             fight=at("L09",1),block=at("L09",1)+28,counter=at("L09",1)+69,
             volley=at("L09",1)+105,stomp=at("L09",1)+146,
             wayne_back=at("L10"),silence=at("L11")-12,coffee_pickup=at("L11",.26),
             leap=at("L11",.63),splash=at("L11",1)+3,dissolve=at("L11",1)+10,
             doors=at("L12")-12,dean=at("L12"),morning=at("L13"))
    plan = dict(fps=FPS,end=cursor,duration=target/FPS,cover_frames=8,dialogue_gain=.94,lines=script,
                beats=b,caption_groups=len(captions),gaps=dict(zip(line,gaps)))
    (AUD/"timeline.json").write_text(json.dumps(plan,indent=2)+"\n",encoding="utf8")
    tsv,srt = [],[]
    def stamp(frame):
        ms=round((frame-1)*1000/FPS)
        return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"
    for i,(a,z,words) in enumerate(captions,1):
        tsv.append(f"G\t{(a-1)/FPS:.5f}\t{(z-1)/FPS:.5f}")
        display=[(f,"A-12.4-inch" if word=="A-twelve-point-four-inch" else word) for f,word in words]
        tsv.extend(f"W\t{(f-1)/FPS:.5f}\t{word}" for f,word in display)
        srt.append(f"{i}\n{stamp(a)} --> {stamp(z)}\n"+" ".join(word for _,word in display))
    (AUD/"captions-timings.tsv").write_text("\n".join(tsv)+"\n",encoding="utf8")
    (AUD/"captions.srt").write_text("\n\n".join(srt)+"\n",encoding="utf8")
    sound(plan,waves)
    (AUD/"alignment-check.json").write_text(json.dumps(checks,indent=2),encoding="utf8")


def sound(plan,waves):
    mix,note,noise,sweep=(KIT[k] for k in ("mix","note","noise","sweep"))
    b=plan["beats"]
    voice,score,effects=(np.zeros((plan['end']-1)*STEP,np.float32) for _ in range(3))
    duck=np.ones_like(voice)
    sec=lambda f:(f-1)/FPS
    for row in plan["lines"]:
        a,z=(row["f0"]-1)*STEP,(row["f1"]-1)*STEP
        voice[a:z]=waves[row["id"]]*.94
        duck[a:z]=.39
    for a,z,space,theme in ((1,b["table"],.23,(40,43,47,50)),
          (b["table"],b["burst"],.51,(48,55,60,64,50,57,62,65)),
          (b["burst"],b["silence"],.22,(40,47,52,55,43,50,55,59)),
          (b["splash"],b["morning"],.24,(43,50,55,59))):
        for i,t in enumerate(np.arange(sec(a),sec(z)-.1,space)):
            mix(score,note(theme[i%len(theme)],.36,9,(1,.31,.14)),t,.16)
            if i%4==0:
                mix(score,noise(.10,80,850,25),t,.10)
    for key,sig,gain in (
        ("rewind",sweep(.34,3100,180),.43),("wing",noise(.18,1400,7000,26),.24),
        ("panic",sweep(.17,250,1200),.27),("coffee_down",noise(.14,110,1700,25),.19),
        ("router_slam",noise(.22,80,2200,14),.42),("power",note(94,.28,14,(1,.7,.27)),.29),
        ("zap",noise(.42,850,7200,11),.39),("burst",note(31,.76,7,(1,.53,.23),bend=-71),.63),
        ("burst",noise(.63,100,4600,10),.53),("papers",sweep(.40,2900,440),.37),
        ("guide",noise(.29,1300,6500,15),.34),("coffee_pickup",noise(.17,120,1800,25),.20),
        ("leap",sweep(.33,2000,370),.31),("splash",noise(.68,90,3700,8),.66),
        ("dissolve",noise(.61,700,5700,8),.33),("doors",noise(.31,65,1800,18),.59)):
        mix(effects,sig,sec(b[key]),gain)
    for j,n in enumerate((54,53,49,43)):
        mix(score,note(n,.53,6,(1,.7,.31),bend=-29),sec(b["morning"]+j*7),.24)
    if 'fight' in b:
        for key in ('block','counter','stomp'):
            mix(effects,noise(.18,100,4200,16),sec(b[key]),.48)
            mix(effects,note(34,.22,10,(1,.5,.2)),sec(b[key]),.31)
        for offset in (0,9,18):
            mix(effects,sweep(.20,2400,500),sec(b['volley']+offset),.32)
    bed=.37*score*uniform_filter1d(duck,RATE//16)+.46*effects
    if 'fight' in b:
        a,z=(b['fight']-1)*STEP,(b['wayne_back']-1)*STEP
        boost=np.full(z-a,2.2,np.float32)
        fade=RATE//40
        boost[:fade]=np.linspace(1,2.2,fade)
        boost[-fade:]=np.linspace(2.2,1,fade)
        bed[a:z]*=boost
    bed[(b["silence"]-1)*STEP:(b["silence"]+11)*STEP]=0
    bed[-RATE//5:]*=np.linspace(1,0,RATE//5)
    sf.write(AUD/"EP26-bed.wav",np.column_stack((bed,bed)),RATE,subtype="PCM_16")
    sf.write(AUD/"EP26-mix.wav",np.column_stack((bed+voice,bed+voice)),RATE,subtype="PCM_24")


if __name__=="__main__":
    build()
