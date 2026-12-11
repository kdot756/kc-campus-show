"""Lock EP15's 18 lines and score the soda spill, chase, and chip impact."""
import json
import runpy
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

HERE = Path(__file__).resolve().parent
AUDIO = HERE.parent / "Audio" / "EP15"
SCRIPT = HERE.parent / "Scripts" / "ep15_the_900hz_rizz_chip_KC.md"
KIT = runpy.run_path(str(HERE / "mix-ep12.py"))
FPS, RATE = KIT["FPS"], KIT["RATE"]
HOP = RATE // FPS
mix, note, noise, sweep, groove = (KIT[key] for key in ("mix", "note", "noise", "sweep", "groove"))
IDS = tuple(f"L{n:02d}" for n in range(1, 19))
GAPS = {"L01": 14, "L09": 32, "L15": 15, "L16": 65, "L17": 13}


def main():
    lines, takes, end = KIT["plan"](AUDIO, SCRIPT, gaps=GAPS, line_ids=IDS)

    def at(n, t=0):
        row = lines[n - 1]
        return row["f0"] + round((row["f1"] - row["f0"]) * t)

    beats = dict(
        cold_run=1, cold_stop=at(1, 1)-12, rewind=at(1, 1),
        wrapper=at(2,.32), bite=at(3,.18), phone=at(3,.48),
        glasses=at(4,.56), panic=at(5,.54), nickname=at(6,.56),
        wipe=at(6,.19), chip_reveal=at(6,.88), chip_spark=at(7,.13),
        chip_set=at(7,1)-10, snatch=at(8,.40), lounge_open=at(8,.27),
        lounge_run=at(8,.48), lounge_clear=at(8,1)-7, clip=at(9,.29),
        curb=at(9,.69), spill=at(9,.86), pulse=at(9,1),
        hearts=at(9,1)+10, charge=at(10,.59), chase_clear=at(11,1)-1,
        porch_open=at(12), mr_step=at(12)+7, mr_sip=at(12,.43),
        salute=at(13,.52), mr_walk=at(13,.58), mr_clear=at(13,1)-5,
        stomp=at(14,.33), stare=at(15,.36), runup=at(15,.71),
        pre_impact=at(16)-15, smash=at(16,1), realize=at(16,1)+14,
        walk_away=at(16,1)+25, dean_entry=at(17), point=at(17,.68),
        last_quiet=at(17,1), peek=at(18), black=at(18,1),
    )
    vocal, music, effects = (np.zeros((end-1)*HOP, dtype=np.float32) for _ in range(3))
    duck = np.ones_like(vocal)

    def sample(frame):
        return (frame-1)*HOP

    def seconds(frame):
        return (frame-1)/FPS

    def cue(key, data, gain):
        mix(effects, data, seconds(beats[key]), gain)

    def chase(first, last):
        for step, sec in enumerate(np.arange(seconds(first), seconds(last), .219)):
            mix(music, note((40,40,43,44,38,38,47,43)[step%8], .20, 10, (1,.48,.24,.19)), sec, .56)
            mix(music, noise(.071, 1900, 8150, 35), sec+.06, .145)
            if step%4 == 0:
                mix(music, note(29, .24, 25, (1,.28,.09), bend=-34), sec, .41)

    for row, data in zip(lines, takes):
        span = slice(sample(row["f0"]), sample(row["f1"]))
        vocal[span] = .88 * data
        duck[span] = .40
    duck = uniform_filter1d(duck, size=round(RATE*.060))

    chase(1, beats["cold_stop"])
    groove(music, seconds(at(2)), seconds(at(9)), 96, "funk")
    chase(beats["pulse"]+5, at(12))
    groove(music, seconds(at(12)), seconds(beats["pre_impact"]), 88, "late night")
    cue("rewind", sweep(.43, 2400, 114), .55)
    cue("wrapper", noise(.14, 1400, 7500, 18), .22)
    cue("bite", noise(.17, 500, 6300, 21), .25)
    cue("phone", note(76,.19,12,(1,.32,.18)), .17)
    cue("chip_reveal", sweep(.18, 410, 1540), .29)
    cue("chip_spark", noise(.25, 2900, 7900, 18), .26)
    cue("chip_set", note(56, .16, 22, (1,.44,.29)), .28)
    cue("snatch", sweep(.19, 560, 184), .29)
    cue("lounge_open", noise(.19, 97, 2090, 23), .19)
    cue("clip", note(77, .10, 42, (1,.37,.25)), .19)
    cue("curb", note(34, .21, 16, (1,.39,.31), bend=-23), .35)
    cue("spill", noise(.61, 790, 6500, 9), .47)
    cue("pulse", note(32, .67, 7, (1,.65,.34,.21), bend=-54), .64)
    cue("pulse", note(81, .27, 22, (1,.23,.11), bend=140), .22)
    cue("pulse", noise(.42, 250, 5300, 12), .27)
    cue("hearts", note(77, .19, 13, (1,.32,.21), bend=22), .25)
    for idx, sec in enumerate(np.arange(seconds(beats["charge"]), seconds(at(12))-.08, .16)):
        pitch = 39 + idx % 5
        mix(effects, note(pitch, .09, 36, (1,.29,.18), bend=-43), sec, .12)
        if idx % 3:
            mix(effects, noise(.075, 190, 1830, 32), sec, .16)
    cue("mr_sip", noise(.21, 440, 2480, 17), .19)
    cue("stomp", noise(.22, 68, 3020, 27), .30)
    cue("smash", note(32,.29,20,(1,.35,.17),bend=-49), .66)
    cue("smash", noise(.32, 385, 11000, 21), .56)
    cue("realize", note(66,.19,17,(1,.22,.14),bend=-36), .17)
    cue("point", noise(.12, 110, 1700, 29), .14)
    # Pull the bed out after the handoff to the run-up and leave the punch line dry.
    music[sample(beats["pre_impact"]):] = 0
    effects[sample(at(16)):sample(beats["smash"])] *= .0
    effects[sample(beats["last_quiet"]):] *= .0
    bed = .30 * music * duck + .58 * effects
    master = vocal + bed
    gain = min(1., .94 / max(.02, float(np.max(np.abs(master)))))
    for name, track in (("EP15-mix", master), ("EP15-bed", bed)):
        sf.write(AUDIO / (name+".wav"), gain*track, RATE, subtype="PCM_16")
    timeline = dict(fps=FPS, duration=(end-1)/FPS, lines=lines, beats=beats, end=end,
                    gaps=GAPS, dialogue_gain=.88*gain, runtime_ceiling=135)
    if timeline["duration"] + 8/FPS > 135:
        raise ValueError("The program and cover exceed the EP15 timing target.")
    (AUDIO / "timeline.json").write_text(json.dumps(timeline, indent=2)+"\n", encoding="utf-8")
    print(f"{timeline['duration']:.3f} seconds, {end-1} frames, {len(lines)} dialogue lines")


if __name__ == "__main__":
    main()
