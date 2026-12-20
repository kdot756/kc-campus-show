"""Mix the room-check episode and record cues from the aligned Adam takes."""

import json
import math
import runpy
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
AUD = HERE.parent / "Audio" / "EP07"
sound = runpy.run_path(str(HERE / "mix-ep06.py"))
RATE, FPS = sound["RATE"], sound["FPS"]
mix, noise, note, sweep, time = (sound[k] for k in ("mix","noise","note","sweep","time"))


def main():
    waves = []
    for n in range(1,18):
        matches = sorted(AUD.glob(f"L{n:02d}_*.wav"))
        if len(matches) != 1:
            raise ValueError(f"Expected one take for L{n:02d}")
        wave, rate = sf.read(matches[0], dtype="float32")
        if rate != RATE or wave.ndim != 1:
            raise ValueError(f"Unexpected format for {matches[0].name}")
        waves.append((matches[0].name,wave))
    gaps = np.array([.82,.22,.20,.70,.44,.80,.30,.18,.20,.62,.35,3.68,.59,.34,.62,.69])
    holds = np.array([0,1,0,1,0,1,0,0,0,1,0,2,1,0,2,2],dtype=float)
    spoken = sum(len(w)/RATE for _,w in waves)
    room = max(0.,69.7-spoken-.11-1.19-float(gaps.sum()))
    gaps += room * holds / holds.sum()
    cursor, lines = .11, []
    for i,(name,wave) in enumerate(waves):
        stop = cursor + len(wave)/RATE
        lines.append(dict(id=f"L{i+1:02d}",file=name,start=round(cursor,4),end=round(stop,4)))
        cursor = stop + (gaps[i] if i < len(gaps) else 0.)

    def at(n,p=0.):
        row=lines[n-1]
        return row["start"]+p*(row["end"]-row["start"])

    length=math.ceil(max(69.7, at(17,1)+1.12)*FPS)/FPS
    beats={
        "freeze":at(1,.78), "rewind":at(1,1)+.12, "sneeze":at(3,.64),
        "grow_one":at(4,1)+.10, "phone_on":at(5,.68), "phone_smoke":at(5,.82),
        "grow_two":at(6,1)+.13, "way_out":at(10,.53), "door_shut":at(11)+.12,
        "screwdriver":at(11,.69), "unzip":at(12,.70), "stuff":at(12,1)+.18,
        "head_in":at(12,1)+.78, "tail_in":at(12,1)+2.11, "zip":at(12,1)+2.39,
        "knock":at(12,1)+3.14, "bag_huff":at(13,.63), "open":at(14)+.44,
        "strap":at(15,.70), "drag":at(15,1)+.16, "corner":at(17,.76),
    }
    voice, score, effects = (np.zeros(round(length*RATE),dtype=np.float32) for _ in range(3))
    duck = np.ones_like(score)
    for row,(_,wave) in zip(lines,waves):
        mix(voice,wave,row["start"],.92)
        i,j=round(row["start"]*RATE),round(row["end"]*RATE)
        duck[i:j] = .47
    for i,t in enumerate(np.arange(at(2)-.10,beats["knock"]-.16,.244)):
        mix(score,noise(.033,1700,8650,67),t,.23 if i%2==0 else .13)
        if i%4 in (0,3):
            mix(score,note((38,38,45,40)[(i//4)%4],.21,12,(1,.27,.17),bend=-43),t,.24)
        if i%8 in (5,7):
            mix(score,note((62,65,69,60)[(i//8)%4],.15,17,(1,.40,.09)),t,.13)
    sound["groove"](score,beats["drag"]+.37,length-.22,110,"outro")
    t=time(length)
    fade=min(round(.40*RATE),len(score))
    score[-fade:] *= np.linspace(1,0,fade)
    mix(effects,noise(.40,75,790,7),.16,.085)
    mix(effects,sweep(.56,540,1930),beats["rewind"],.105)
    mix(effects,noise(.47,340,9400,6),beats["rewind"],.28)
    mix(effects,sweep(.21,1840,690),beats["sneeze"],.11)
    mix(effects,noise(.22,830,6950,14),beats["sneeze"],.33)
    for name,low,gain in (("grow_one",47,.16),("grow_two",36,.26)):
        when=beats[name]
        mix(effects,sweep(.38,71,336),when,.15)
        mix(effects,note(low,.44,7,(1,.50,.20),bend=-277),when+.22,gain)
        mix(effects,noise(.20,300,6100,16),when+.27,.29)
    mix(effects,note(81,.10,29),beats["phone_on"],.087)
    mix(effects,noise(.43,400,2850,7),beats["phone_smoke"],.26)
    mix(effects,note(42,.25,16,bend=-112),beats["door_shut"],.18)
    mix(effects,noise(.11,375,5100,21),beats["screwdriver"],.23)
    for beat,length_,gain in (("unzip",.38,.34),("zip",.43,.42)):
        t=time(length_)
        buzz=noise(length_,1250,8680,3)*(0.58+.41*np.sin(t*math.tau*(45+36*t)))
        mix(effects,buzz,beats[beat],gain)
    mix(effects,noise(.76,117,2390,4.7),beats["head_in"],.31)
    mix(effects,sweep(.33,194,495),beats["tail_in"]-.15,.14)
    for offset in (0,.23):
        mix(effects,note(37,.20,15,(1,.39,.11),bend=-91),beats["knock"]+offset,.31)
        mix(effects,noise(.115,320,3850,29),beats["knock"]+offset,.32)
    for when in (beats["bag_huff"],at(14,.70),at(16,.68),at(17,.45)):
        mix(effects,note(32,.34,6,(1,.5,.2,.09),bend=40),when,.115)
        mix(effects,noise(.36,180,2100,10),when,.19)
    mix(effects,noise(.36,200,4250,9),beats["open"]-.38,.22)
    mix(effects,noise(.18,365,4200,14),beats["strap"],.20)
    for i,t in enumerate(np.arange(beats["drag"]+.12,beats["corner"],.46)):
        mix(effects,note(32,.19,16,bend=-110),t,.12-.009*(i%2))
        mix(effects,noise(.29,137,2010,8),t+.11,.13)
    final=voice+score*.16*duck+effects
    final[-fade:] *= np.linspace(1,0,fade)
    final *= min(1.,.94/max(.01,float(np.max(np.abs(final)))))
    sf.write(AUD/"EP07-mix.wav",final,RATE,subtype="PCM_16")
    sheet=dict(fps=FPS,duration=length,lines=lines,beats={k:round(v,4) for k,v in beats.items()})
    (AUD/"timeline.json").write_text(json.dumps(sheet,indent=2)+"\n",encoding="utf-8")
    print(f"{length:.2f}s, {round(length*FPS)} frames, {spoken:.2f}s of dialogue")


if __name__=="__main__":
    main()
