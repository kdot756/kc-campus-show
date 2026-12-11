
"""Lock the Dining Hall Cook-Off performance and synthesize its soundtrack."""

import json
import math
import runpy
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
AUDIO = ROOT / "Audio" / "EP14"
SCRIPT = ROOT / "Scripts" / "ep14_the_3_am_dining_hall_cook_off_KC.md"
KIT = runpy.run_path(str(HERE / "mix-ep12.py"))
FPS, RATE = KIT["FPS"], KIT["RATE"]
HOP = RATE // FPS
mix, note, noise, sweep, groove = (KIT[name] for name in ("mix", "note", "noise", "sweep", "groove"))
LINE_IDS = tuple(f"L{index:02d}" for index in range(1, 17))
GAPS = {"L01": 12, "L08": 54, "L12": 15, "L13": 72, "L15": 15}


def main():
    lines, takes, end = KIT["plan"](AUDIO, SCRIPT, gaps=GAPS, line_ids=LINE_IDS)

    def at(number, fraction=0):
        row = lines[number - 1]
        return row["f0"] + round((row["f1"] - row["f0"]) * fraction)

    beats = dict(
        cold_flare=1, rewind=at(1, 1), wrapper=at(2, .36), bite=at(3, .30),
        iron_show=at(4, .36), coil_hum=at(5, .28), glasses=at(5, .74),
        keys=at(6, .78), lounge_door=at(7)+2, lounge_exit=at(7)+9,
        iron_set=at(8, .38), plug_pick=at(8, .57), plug_in=at(8, .84),
        surge=at(8, 1), doors_shut=at(8, 1)+12, ghost_rise=at(8, 1)+17,
        spatula_hit=at(9, .39), mir_stomp=at(10, .31), stare=at(11, .58),
        lore_menu=at(12, .58), silence=at(12, 1), batter_pick=at(13)+9,
        pour=at(13, .35), batter_return=at(13, .62), jar_pick=at(13, .75),
        dust=at(13, .91), lid_open=at(13, 1)+18, ding=at(13, 1)+22,
        waffle_out=at(13, 1)+25, plate_land=at(13, 1)+38, chef_pick=at(13, 1)+49,
        chef_bite=at(13, 1)+63, ghost_poof=at(14, .83),
        kitchen_open=at(14, .83)+3, mr_enter=at(15), mug_sip=at(15, .31),
        mr_clear=at(15, 1)-6, dean_enter=at(16), dean_point=at(16, .69),
        black=at(16, 1),
    )
    spoken, music, effects = (np.zeros((end-1)*HOP, dtype=np.float32) for _ in range(3))
    duck = np.ones_like(spoken)

    def sample(frame):
        return (frame-1)*HOP

    def seconds(frame):
        return (frame-1)/FPS

    def fx(cue, sound, gain, offset=0):
        mix(effects, sound, seconds(beats[cue])+offset, gain)

    for line, take in zip(lines, takes):
        span = slice(sample(line["f0"]), sample(line["f1"]))
        if line["speaker"] == "Chef Barnaby":
            # Sparse reflection gives the ghost depth without washing over the next line.
            take = take.copy()
            for delay, amount in ((.032, .14), (.067, .085), (.114, .048)):
                shift = round(delay*RATE)
                take[shift:] += amount*take[:-shift].copy()
        spoken[span] = .86*take
        duck[span] = .43
    duck = uniform_filter1d(duck, round(RATE*.057))

    groove(music, 0, seconds(beats["rewind"]), 122, "late night")
    groove(music, seconds(at(2)), seconds(at(8)), 87, "late night")
    for index, sec in enumerate(np.arange(seconds(beats["surge"])+.35, seconds(beats["silence"])-.12, .255)):
        midi = (38, 38, 41, 45, 37, 37, 41, 36)[index % 8]
        mix(music, note(midi, .255, 8, (1,.38,.24,.30,.09)), sec, .36)
        if index % 4 == 1:
            mix(music, note(midi+24, .35, 8, (1,.4,.34), bend=-15), sec, .13)
        if index % 4 in (0, 2):
            mix(music, noise(.10, 470, 7320, 24), sec, .14)
    groove(music, seconds(beats["ding"]), seconds(at(15, 1)), 105, "funk")
    for start, finish in ((at(1,1),at(2)), (at(12,1),at(13)), (at(15,1),at(16)), (beats["black"],end)):
        music[sample(start):sample(finish)] = 0

    for cue in ("cold_flare", "surge"):
        fx(cue, note(29,.64,7,(1,.52,.31,.13),bend=-97), .65)
        fx(cue, noise(.61,220,6800,9), .44)
        fx(cue, sweep(.36,1930,122), .32)
    fx("rewind", sweep(.36,2050,138), .29)
    fx("wrapper", noise(.21,1180,7100,15), .20)
    fx("bite", noise(.18,320,6200,16), .35)
    fx("iron_show", note(57,.15,26,(1,.32,.19),bend=32), .21)
    fx("coil_hum", sweep(.51,94,288), .21)
    fx("coil_hum", noise(.23,2460,9100,14), .14)
    fx("keys", note(83,.16,20,(1,.36,.39,.22)), .25)
    fx("keys", noise(.10,1300,8100,29), .14)
    fx("lounge_door", noise(.21,145,2800,14), .12)
    fx("iron_set", note(40,.13,22,(1,.27,.12),bend=-48), .36)
    fx("plug_in", noise(.12,440,7170,26), .30)
    fx("doors_shut", noise(.28,112,4800,14), .53)
    fx("ghost_rise", sweep(.67,105,340), .29)
    fx("spatula_hit", note(71,.43,10,(1,.39,.27,.47,.12),bend=-24), .55)
    fx("spatula_hit", noise(.20,410,9100,18), .37)
    fx("mir_stomp", note(34,.18,22,(1,.35,.14)), .38)
    fx("mir_stomp", noise(.15,140,3930,25), .19)
    fx("stare", note(68,.30,20,(1,.17),bend=-22), .14)
    fx("pour", noise(.56,330,2750,5), .13)
    fx("dust", noise(.36,1780,10320,9), .16)
    fx("lid_open", noise(.28,420,7600,16), .19)
    fx("ding", note(84,.42,7,(1,.36,.31,.26,.14)), .51)
    fx("plate_land", note(78,.18,22,(1,.39,.08,.20)), .22)
    fx("chef_bite", noise(.21,970,7050,16), .28)
    fx("ghost_poof", sweep(.46,957,123), .40)
    fx("ghost_poof", noise(.40,230,3440,8), .24)
    fx("kitchen_open", noise(.31,140,2400,15), .20)
    fx("mug_sip", noise(.20,480,2100,15), .12)
    fx("dean_enter", noise(.25,136,3970,20), .26)
    fx("dean_point", note(38,.18,19,(1,.31,.17)), .27)

    # Fade the two comic breaks so neither one clicks in the master.
    for start, finish in ((at(12,1),at(13)), (at(15,1),at(16))):
        effects[sample(start):sample(finish)] = 0
    bed = music*.31*duck + effects*.64
    bed[-round(.030*RATE):] *= np.linspace(1,0,round(.030*RATE))
    master = spoken + bed
    gain = min(1, .945/max(.01, float(np.max(np.abs(master)))))
    sf.write(AUDIO / "EP14-mix.wav", master*gain, RATE, subtype="PCM_16")
    # The ghost's reflection is part of the bed when the independent WAV strips play.
    preview_bed = bed.copy()
    for line, take in zip(lines, takes):
        if line["speaker"] == "Chef Barnaby":
            span = slice(sample(line["f0"]), sample(line["f1"]))
            preview_bed[span] += spoken[span] - .86*take
    sf.write(AUDIO / "EP14-bed.wav", preview_bed*gain, RATE, subtype="PCM_16")
    duration = (end-1)/FPS
    plan = dict(fps=FPS, duration=duration, lines=lines, beats=beats, end=end,
                gaps=GAPS, dialogue_gain=.86*gain, runtime_ceiling=135)
    if duration + 8/FPS > plan["runtime_ceiling"]:
        raise ValueError(f"Episode exceeds the {plan['runtime_ceiling']} second delivery ceiling.")
    (AUDIO / "timeline.json").write_text(json.dumps(plan, indent=2)+"\n", encoding="utf-8")
    print(f"{duration:.3f} s, {end-1} frames, {len(lines)} locked dialogue cuts.")


if __name__ == "__main__":
    main()
