"""Frame-lock the approved Episode 22 performances and original score."""
import json
import runpy
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "Audio" / "EP22"
SCRIPT = ROOT / "Scripts" / "ep22_carols_ninja_ambush_KC.md"
KIT = runpy.run_path(str(HERE / "mix-ep12.py"))
FPS, RATE = KIT["FPS"], KIT["RATE"]
STEP = RATE // FPS
IDS = [f"L{i:02d}" for i in range(1, 16)]
GAPS = dict(L01=16, L02=28, L03=40, L04=20, L05=24, L06=8,
            L07=17, L08=6, L09=33, L10=19, L11=17, L12=6,
            L13=34, L14=13, L15=26)


def make_plan():
    rows, waves, end = KIT["plan"](OUT, SCRIPT, gaps=GAPS, line_ids=IDS)

    def cue(n, t=0):
        row = rows[n - 1]
        return row["f0"] + round(t * (row["f1"] - row["f0"]))

    beats = dict(
        launch=4, airborne=13, land=27, freeze=42, rewind=cue(1, 1),
        note_drop=cue(2) + 4, note_land=cue(2) + 14, note_pick=cue(2, .46),
        note_return=cue(2, .79), note_bench=cue(2, 1) + 12,
        phone=cue(3, .52), dial=cue(3, .88), smoke=cue(3, 1) + 3,
        ambush=cue(3, 1) + 10, ambush_land=cue(4) - 7,
        grab=cue(4, 1) - 7, terry_hidden=cue(4, 1) + 13,
        kick=cue(5, 1) - 6, wayne_hidden=cue(5, 1) + 18,
        block1=cue(6, .48), block2=cue(6, .77), swing=cue(7, .70), bench_hit=cue(7, 1) + 9,
        dodge=cue(8, .53), throw=cue(9, 1) - 11, fizz=cue(9, 1) + 5,
        sneak=cue(10, .52), tackle=cue(10, 1) - 6,
        slip_pick=cue(11, .42), slip_offer=cue(11, .73), slip_take=cue(11, 1) + 4,
        receipt=cue(12), embarrassment=cue(12, .59),
        bow=cue(13, .68), vanish=cue(13, 1) + 9, hug=cue(13, 1) + 20,
        terry_out=cue(14, .33), wayne_out=cue(14, .79), laugh=cue(15, 1) + 2,
    )
    if end - 1 + 8 > 5100:
        raise ValueError("Picture and cover exceed 2:50.")
    return rows, waves, end, beats


def soundtrack(rows, waves, end, beats):
    note, noise, sweep, groove, mix = (KIT[k] for k in ("note", "noise", "sweep", "groove", "mix"))
    voice, score, sfx = (np.zeros((end - 1) * STEP, dtype=np.float32) for _ in range(3))
    duck = np.ones_like(voice)

    def sample(f):
        return (f - 1) * STEP

    def sec(f):
        return (f - 1) / FPS

    for row, wave in zip(rows, waves):
        a, z = sample(row["f0"]), sample(row["f1"])
        voice[a:z] = .91 * wave
        duck[a:z] = .47

    for first, last, bpm in [(rows[1]["f0"], beats["smoke"], 89), (rows[12]["f0"], end - 4, 94)]:
        groove(score, sec(first), sec(last), bpm, "funk")
        for i, t in enumerate(np.arange(sec(first), sec(last) - .22, 60 / bpm)):
            for pitch, power in [(0, .12), (7, .074), (12, .052)]:
                mix(score, note((45, 50, 52, 48)[(i // 4) % 4] + pitch, .31, 6, (1, .3, .1)), t, power)

    for first, last in [(1, beats["freeze"]), (beats["smoke"], beats["receipt"])]:
        for i, t in enumerate(np.arange(sec(first), sec(last) - .10, .233)):
            if i % 8 in (0, 2, 3, 6):
                mix(score, note(31 if i % 8 == 0 else 35, .28, 15, (1, .42, .19), bend=-88), t, .46)
                mix(score, noise(.16, 95, 1050, 24), t, .21)
            if i % 4 == 3:
                mix(score, note((62, 65, 69, 74)[(i // 4) % 4], .19, 21, (1, .32, .07)), t, .16)

    for key, signal, gain in (
        ("land", noise(.23, 80, 950, 26), .39),
        ("rewind", sweep(.43, 2540, 122), .55),
        ("note_land", noise(.12, 320, 3410, 26), .16),
        ("dial", note(80, .105, 21, (1, .33)), .14),
        ("smoke", noise(.44, 85, 1250, 9), .64),
        ("kick", note(27, .29, 10, (1, .43, .12), bend=-66), .50),
        ("kick", sweep(.22, 450, 1060), .18),
        ("block1", noise(.14, 300, 2610, 32), .32),
        ("block2", noise(.17, 220, 3810, 27), .37),
        ("swing", note(84, .23, 15, (1, .64, .08), bend=-76), .29),
        ("bench_hit", noise(.19, 122, 1640, 18), .31),
        ("throw", sweep(.15, 178, 760), .20),
        ("fizz", noise(.41, 640, 5410, 12), .31),
        ("fizz", note(83, .21, 16, (1, .52, .11), bend=70), .20),
        ("tackle", noise(.19, 80, 1940, 15), .42),
        ("receipt", sweep(.21, 3040, 176), .32),
        ("vanish", noise(.36, 210, 2140, 12), .32),
        ("terry_out", noise(.18, 280, 3170, 19), .20),
        ("laugh", note(55, .36, 11, (1, .44, .12), bend=-34), .24),
    ):
        mix(sfx, signal, sec(beats[key]), gain)

    # Terry disappears without an impact sound. Leave room for the deadpan beat.
    a, z = sample(beats["grab"]), sample(beats["terry_hidden"]) + RATE // 8
    score[a:z] *= np.concatenate((np.linspace(1, .15, 1600), np.full(z - a - 3200, .15),
                                   np.linspace(.15, 1, 1600)))
    bed = .31 * score * uniform_filter1d(duck, RATE // 16) + .52 * sfx
    fade = min(RATE // 6, len(bed))
    bed[-fade:] *= np.linspace(1., 0., fade)
    master = voice + bed
    gain = min(1., .94 / max(.04, float(np.max(np.abs(master)))))
    for name, signal in [("bed", bed), ("mix", master)]:
        sf.write(OUT / f"EP22-{name}.wav", gain * signal, RATE, subtype="PCM_16")
    return gain * .91


def main():
    rows, waves, end, beats = make_plan()
    gain = soundtrack(rows, waves, end, beats)
    plan = dict(fps=FPS, duration=(end - 1) / FPS, end=end,
                lines=rows, beats=beats, gaps=GAPS, dialogue_gain=gain)
    (OUT / "timeline.json").write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
    for row in rows:
        print(row["id"], row["speaker"], row["f0"], row["f1"])
    print(f"{plan['duration']:.3f}s and {end - 1} picture frames")


if __name__ == "__main__":
    main()
