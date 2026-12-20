"""Lock EP16's original lines and score the four ball flights, handoffs, and confession."""
import json
from pathlib import Path
import runpy

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

HERE = Path(__file__).resolve().parent
AUDIO = HERE.parent/"Audio"/"EP16"
SCRIPT = HERE.parent/"Scripts"/"ep16_the_ultrasonic_home_run_bat_KC.md"
KIT = runpy.run_path(str(HERE/"mix-ep12.py"))
FPS, RATE = KIT["FPS"], KIT["RATE"]
HOP = RATE // FPS
GAPS = {"L01":15, "L02":12, "L04":18, "L13":15, "L16":13, "L17":20}


def main():
    line_ids = tuple(f"L{i:02d}" for i in range(1,18))
    lines, takes, end = KIT["plan"](AUDIO,SCRIPT,gaps=GAPS,line_ids=line_ids)

    def at(n,t=0):
        row=lines[n-1]
        return row["f0"]+round((row["f1"]-row["f0"])*t)

    beats = dict(
        cold_freeze=at(1,1)-7, rewind=at(1,1), clipboard=at(2,.19),
        coach_walk=at(2,.62), coach_exit=at(2,1)+7, sit=at(2,.78),
        empty_plate=at(3,.30), pizza_reveal=at(3,.65), bite=at(4,.17),
        wayne_walk=at(4,.69), wayne_exit=at(4,1)+14, glasses=at(5,.55),
        rig_begin=at(6,.60), cap_off=at(6,.83), ring_on=at(7,.61),
        mir_handoff=at(7,1)-10, laugh=at(8,.86),
        dap=at(10,.29), terry_walk=at(11)+5, terry_exit=at(11,.52),
        doubt=at(11,.73), lean=at(12,.59), stalemate=at(13,.70),
        quiet=at(13,1), confession_walk=at(14)+3, coach_handoff=at(14,1)-9,
        inspect=at(15,.37), nod=at(15,.87), whistle=at(16,.62),
        sprint=at(16,.65), sprint_clear=at(16,1)+9, snap=at(17)+3,
        scraps=at(17)+24, last_laugh=at(17,1)+4, black=end-4,
    )
    flights=[(1,beats["cold_freeze"])]
    flights += [(at(9,i/3),at(9,(i+1)/3)) for i in range(3)]
    for i,(start,stop) in enumerate(flights):
        span=stop-start
        beats[f"drive_start{i}"]=start
        beats[f"pitch{i}"]=start+round(span*.13)
        beats[f"outside{i}"]=start+round(span*.31)
        beats[f"turn{i}"]=start+round(span*.43)
        beats[f"hit{i}"]=start+round(span*.55)
        beats[f"home_run{i}"]=stop-2

    mix, note, noise, sweep, groove = (KIT[key] for key in ("mix","note","noise","sweep","groove"))
    spoken,music,effects=(np.zeros((end-1)*HOP,dtype=np.float32) for _ in range(3))
    duck=np.ones_like(spoken)

    def seconds(frame):
        return (frame-1)/FPS

    def sample(frame):
        return (frame-1)*HOP

    def cue(key,data,gain,offset=0):
        mix(effects,data,seconds(beats[key])+offset,gain)

    for row,take in zip(lines,takes):
        a,z=sample(row["f0"]),sample(row["f1"])
        spoken[a:z]=.88*take
        duck[a:z]=.44
    duck=uniform_filter1d(duck,round(RATE*.055))

    groove(music,seconds(at(2)),seconds(at(9)),96,"funk")
    for n,t in enumerate(np.arange(seconds(at(9)),seconds(at(11)),.236)):
        root=(55,62,67,64,60,64,69,67)[n%8]
        mix(music,note(root,.176,17,(1.,.67,.39,.24,.10)),t,.31)
        mix(music,note(root+12,.14,19,(1.,.24,.18)),t,.105)
        if n%4==0:
            mix(music,noise(.075,600,6200,23),t,.145)
    for n,t in enumerate(np.arange(seconds(at(14)),seconds(at(17))-.14,.482)):
        pitch=(48,55,60,62,53,57,60,64)[n%8]
        mix(music,note(pitch,.37,7,(1.,.38,.24,.11)),t,.33)
        mix(music,note(pitch-12,.44,7,(1.,.25,.16)),t,.11)
    music[sample(beats["quiet"]):sample(at(14))]=0
    music[sample(at(17)):]=0

    for i in range(4):
        cue(f"pitch{i}",sweep(.125,430,1410),.34)
        cue(f"hit{i}",noise(.15,590,10400,25),.60)
        cue(f"hit{i}",note(83,.15,33,(1.,.27,.19),bend=-105),.45)
        cue(f"home_run{i}",noise(.38,310,5100,6),.24)
    cue("rewind",sweep(.40,2520,140),.56)
    cue("clipboard",noise(.08,290,7800,34),.29)
    cue("sit",noise(.16,65,3800,20),.22)
    cue("empty_plate",noise(.11,1070,7400,31),.17)
    cue("bite",noise(.17,820,5940,20),.34)
    cue("rig_begin",sweep(.32,330,1960),.37)
    cue("cap_off",noise(.20,1120,6600,16),.22)
    cue("ring_on",sweep(.29,920,360),.15)
    cue("mir_handoff",note(71,.12,26,(1.,.44,.18)),.21)
    cue("dap",noise(.13,160,5830,28),.38)
    cue("doubt",sweep(.22,340,220),.21)
    cue("coach_handoff",note(56,.14,29,(1.,.4,.18)),.18)
    cue("whistle",note(96,.24,6,(1.,.39,.23),bend=29),.39)
    cue("whistle",noise(.22,1870,5950,11),.15)
    for t in np.arange(seconds(beats["sprint"]),seconds(beats["sprint_clear"]),.205):
        mix(effects,noise(.078,110,3300,31),t,.155)
    cue("snap",noise(.15,454,10300,23),.57)
    cue("snap",note(69,.19,24,(1.,.44,.25),bend=-147),.48)
    cue("scraps",noise(.18,720,7990,30),.30)
    cue("last_laugh",note(48,.20,14,(1.,.39,.18)),.16)
    effects[sample(beats["quiet"]):sample(at(14))]=0

    bed=.30*music*duck+.59*effects
    bed[-960:]*=np.linspace(1.,0.,960)
    master=spoken+bed
    gain=min(1.,.94/max(.02,float(np.max(np.abs(master)))))
    for name,track in (("EP16-mix",master),("EP16-bed",bed)):
        sf.write(AUDIO/(name+".wav"),track*gain,RATE,subtype="PCM_16")
    timeline=dict(fps=FPS,duration=(end-1)/FPS,lines=lines,beats=beats,end=end,
                  gaps=GAPS,dialogue_gain=.88*gain,runtime_ceiling=135)
    if timeline["duration"]+8/FPS>135:
        raise ValueError("Program and cover exceed the EP16 timing target.")
    (AUDIO/"timeline.json").write_text(json.dumps(timeline,indent=2)+"\n",encoding="utf-8")
    print(f"{timeline['duration']:.3f} seconds, {end-1} frames, {len(lines)} dialogue lines")


if __name__=="__main__":
    main()
