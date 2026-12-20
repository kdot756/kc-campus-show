"""Frame-locked speech, original score and Foley for All Day, Every Day."""
import json
import runpy
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

here = Path(__file__).resolve().parent
audio = here.parent / "Audio/EP23"
kit = runpy.run_path(str(here / "mix-ep12.py"))
rate, fps = kit["RATE"], kit["FPS"]
step = rate // fps
gaps = dict(zip((f"L{i:02d}" for i in range(1,17)),
                (23, 12, 9, 12, 12, 93, 10, 87, 12, 10, 21, 28, 102, 13, 10, 37)))
rows, waves, end = kit["plan"](audio, here.parent / "Scripts/ep23_all_day_every_day_KC.md",
                              gaps=gaps, line_ids=list(gaps))
def cue(n, ratio=0):
    a, z = rows[n-1]["f0"], rows[n-1]["f1"]
    return a + round((z-a)*ratio)

b = dict(rewind=cue(1,1), toss=cue(2,.73), trance=cue(4,.23), slurp=cue(6,.20),
         exit=cue(6,1)+25, suck=cue(6,1)+33, gulp=cue(6,1)+80, lift=cue(8,.21),
         spark=cue(8,1)+10, dive=cue(8,1)+20, beach=cue(8,1)+70,
         captain=cue(10,.25), slash=cue(11,.76), dodge=cue(12,.44),
         sprint=cue(12,.56), leap=cue(13,.34), shatter=cue(13,1)+14,
         return_dorm=cue(13,1)+56, landing=cue(13,1)+72, controller=cue(16,.72))
assert end+7 <= 5100
voice, score, effects = (np.zeros((end-1)*step,np.float32) for _ in range(3))
duck = np.ones_like(voice)
def sec(f):
    return (f-1)/fps

mix, note, noise, sweep = (kit[k] for k in ("mix","note","noise","sweep"))
for row, wave in zip(rows, waves):
    a,z = (row["f0"]-1)*step, (row["f1"]-1)*step
    voice[a:z] = .91*wave
    duck[a:z] = .46

for start,stop,period,theme in (
    (1,cue(2),.31,(45,52,57,60,64,60,55,52)),
    (cue(2),b["trance"],.51,(45,52,57,60,43,50,55,59)),
    (b["trance"],b["beach"],.37,(38,50,53,57,38,49,53,56)),
    (b["beach"],b["shatter"],.265,(50,57,62,65,64,60,57,52)),
    (b["landing"],end,.44,(48,55,60,64,53,57,62,67)),
):
    for i,t in enumerate(np.arange(sec(start),sec(stop)-.16,period)):
        p = theme[i%len(theme)]
        mix(score,note(p,.32,9,(1,.40,.21)),t,.22)
        if i%4 in (0,2):
            mix(score,note(p-12,.43,8,(1,.26,.17)),t,.25)
            mix(score,noise(.09,120,740,39),t,.095)

for key, sound, volume in (
    ("rewind",sweep(.52,3000,139),.48), ("toss",noise(.17,200,1730,28),.26),
    ("trance",sweep(.61,350,829),.21), ("slurp",noise(.26,390,1320,14),.22),
    ("suck",sweep(1.25,305,2940),.56), ("suck",noise(1.18,100,2040,4),.36),
    ("gulp",note(32,.36,13,(1,.48,.18),bend=-94),.67),
    ("lift",noise(.12,300,4400,34),.17), ("spark",noise(.48,920,6950,12),.47),
    ("dive",sweep(.81,550,3700),.48), ("beach",noise(.31,110,2290,17),.45),
    ("captain",note(34,.46,9,(1,.53,.25),bend=-60),.37),
    ("slash",noise(.44,65,1520,11),.51), ("slash",sweep(.42,2580,365),.57),
    ("dodge",sweep(.32,3235,522),.45), ("leap",noise(.23,130,2350,21),.32),
    ("shatter",noise(.54,950,7350,13),.52), ("shatter",note(32,.31,15,(1,.53,.22)),.52),
    ("return_dorm",sweep(.53,2315,490),.32), ("landing",noise(.30,89,1220,23),.41),
    ("controller",noise(.11,370,3200,29),.18),
):
    mix(effects,sound,sec(b[key]),volume)
for n in (0,4,9):
    mix(effects,note(80-n,.22,16,(1,.39,.22)),sec(b["shatter"]+n),.24)
for n,p in enumerate((67,64,60)):
    mix(score,note(p,.28,13,(1,.49,.17)),sec(cue(16,1)+3+n*6),.53)

bed = .34*score*uniform_filter1d(duck,rate//16)+.57*effects
fade = rate//6
bed[-fade:] *= np.linspace(1,0,fade)
master = voice+bed
gain = min(1.,.91/max(.04,float(np.max(np.abs(master)))))
for name, signal in (("bed",bed),("mix",master)):
    sf.write(audio / f"EP23-{name}.wav",gain*signal,rate,subtype="PCM_16")
(audio / "timeline.json").write_text(json.dumps(dict(fps=fps,duration=(end-1)/fps,end=end,
    lines=rows,beats=b,gaps=gaps,dialogue_gain=.91*gain),indent=2)+"\n",encoding="utf8")
print(f"{end-1} picture frames at {fps} fps; {len(rows)} lines")
