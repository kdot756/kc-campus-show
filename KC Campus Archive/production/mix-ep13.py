"""Frame-locked Laundry Portal dialogue and original industrial sound design."""

import json
import math
import runpy
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
AUD = ROOT / "Audio" / "EP13"
SCRIPT = ROOT / "Scripts" / "ep13_the_sub_level_laundry_portal_KC.md"
KIT = runpy.run_path(str(HERE / "mix-ep12.py"))
FPS, RATE = KIT["FPS"], KIT["RATE"]
HOP = RATE // FPS
mix, note, noise, sweep, groove = (KIT[k] for k in ("mix", "note", "noise", "sweep", "groove"))


def main():
    lines, waves, end = KIT["plan"](AUD, SCRIPT, gaps={"L06": 12, "L16": 18})

    def at(n, fraction=0.):
        row = lines[n - 1]
        return row["f0"] + round((row["f1"] - row["f0"]) * fraction)

    beats = dict(cold_burst=at(1, .24), rewind=at(1, 1), basket_drop=at(3, .73),
                 clamp=at(4, .61), glasses=at(5, .28), button=at(6, .35), portal_blast=at(6, 1),
                 maya_address=at(7, .14), thumbs=at(8, .25), bottle_set=at(8, .51), maya_exit=at(8, .57),
                 chair_yank=at(9, .59), pull=at(10, .24), wayne_walk=at(11)+3, dry_crunch=at(11, .66),
                 chain_wind=at(13, .27), cereal_shake=at(14, .68), dean_point=at(15, .73),
                 tool_grab=at(16)+9, tool_release=at(16, .72), climax=at(16, 1),
                 valve_hit=at(16, 1)+9, portal_close=at(16, 1)+16, washer_open=at(17, .07),
                 warm_lift=at(17, .42), stack_down=at(17, .91), dean_check=at(18, .25),
                 dean_exit=at(18, .61), shirt_up=at(19)+8, reload=at(19, .48),
                 bundle=at(19, 1)-1, black=at(19, 1))
    spoken, music, effects = (np.zeros((end-1)*HOP, dtype=np.float32) for _ in range(3))
    duck = np.ones_like(spoken)
    for row, take in zip(lines, waves):
        a, b = (row["f0"]-1)*HOP, (row["f1"]-1)*HOP
        spoken[a:b] = .86*take
        duck[a:b] = .55
    duck = uniform_filter1d(duck, round(RATE*.052))

    def sec(frame):
        return (frame-1)/FPS

    def fx(key, sound, gain, shift=0.):
        mix(effects, sound, sec(beats[key])+shift, gain)

    a, start, charge, quiet = sec(at(2)), sec(at(7)), sec(at(16)), sec(at(17))
    groove(music, 0., a, 152, "late night")
    for i,t in enumerate(np.arange(.055,a-.1,.196)):
        if i%4==0:
            mix(music, note((34,36,38)[i%3],.22,9,(1,.47,.27,.16),bend=-84), t, .26)
        mix(music, noise(.092,910,8440,25),t,.075 if i%2 else .16)
    music[(at(2)-1)*HOP:] = 0
    lo, hi = (at(2)-1)*HOP, (at(6, 1)-1)*HOP
    t = np.arange(hi-lo)/RATE
    pulse = .34+.66*np.sin(math.tau*2.4*t)**2
    motor=(np.sin(math.tau*59.0*t)+.32*np.sin(math.tau*118*t))*pulse
    fade=np.minimum(1.,np.minimum(t/.14,(len(t)/RATE-t)/.16))
    effects[lo:hi] += .057*motor*fade
    for i,t in enumerate(np.arange(start,charge-.16,.244)):
        if sec(at(8)) <= t < sec(at(8, 1)):
            continue
        pitch=(42,42,49,44,40,40,47,43)[i%8]
        mix(music, note(pitch,.19,11,(1,.36,.11,.09)),t,.30)
        if i%4==1:
            mix(music, note(pitch+26,.134,14,(1,.29),bend=44),t,.10)
        if i%4 in (0,3):
            mix(music, noise(.107,500,6700,27),t,.16)
    music[(at(16)-1)*HOP:(at(17)-1)*HOP] = 0
    groove(music,quiet,sec(beats["black"])-.04,110,"funk")
    music[(beats["black"]-1)*HOP:] = 0

    for cue in ("cold_burst","portal_blast"):
        fx(cue,note(30,.395,9,(1,.4,.18),bend=-113),.54)
        fx(cue,sweep(.42,1660,99),.22)
        fx(cue,noise(.47,245,6550,7),.32)
    fx("rewind",sweep(.25,2160,170),.24)
    fx("basket_drop",noise(.18,144,2280,22),.45)
    fx("basket_drop",note(46,.15,24,(1,.23),bend=-47),.25)
    for cue in ("clamp","pull"):
        fx(cue,noise(.25,1690,9400,17),.33)
        fx(cue,sweep(.16,690,2430),.17,.035)
    fx("button",note(69,.081,33,(1,.2)),.16)
    fx("button",sweep(max(.32,sec(beats["portal_blast"])-sec(beats["button"])),95,901),.36)
    fx("thumbs",noise(.23,970,7450,20),.25,-.095)
    fx("thumbs",sweep(.18,1430,253),.23,-.092)
    fx("bottle_set",noise(.12,260,2920,21),.17)
    fx("chair_yank",noise(.31,280,3030,10),.28)
    fx("dry_crunch",noise(.15,1750,6900,16),.13)
    fx("cereal_shake",noise(.22,1520,8710,10),.16)
    fx("tool_grab",note(75,.13,30,(1,.33,.11)),.16)
    fx("tool_release",sweep(.32,196,1580),.27)
    fx("valve_hit",noise(.185,520,7730,12),.54)
    fx("valve_hit",note(64,.35,9,(1,.50,.29,.25,.19),bend=-21),.44)
    fx("valve_hit",noise(.28,1470,8700,12),.17,.072)
    fx("portal_close",sweep(.23,1430,102),.33,-.055)
    fx("portal_close",note(35,.17,18,(1,.43),bend=-93),.30)
    fx("washer_open",noise(.15,82,3100,25),.18)
    fx("warm_lift",noise(.19,400,3100,17),.11)
    fx("black",note(40,.119,23,(1,.28),bend=-39),.45)
    fx("black",noise(.16,163,3674,14),.39)

    bed = music*.30*duck + effects*.66
    bed[-int(.026*RATE):] *= np.linspace(1.,0.,int(.026*RATE))
    result = spoken+bed
    gain = min(1., .94/max(.01,float(np.max(np.abs(result)))))
    sf.write(AUD/"EP13-mix.wav", result*gain, RATE, subtype="PCM_16")
    sf.write(AUD/"EP13-bed.wav", bed*gain, RATE, subtype="PCM_16")
    duration = (end-1)/FPS
    payload = dict(fps=FPS, duration=duration, lines=lines, beats=beats, end=end, dialogue_gain=.86*gain)
    (AUD/"timeline.json").write_text(json.dumps(payload,indent=2)+"\n",encoding="utf-8")
    print(f"{duration:.3f} s, {end-1} frames, {len(lines)} locked dialogue cuts.")


if __name__ == "__main__":
    main()
