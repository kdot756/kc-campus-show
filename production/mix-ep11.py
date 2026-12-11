"""Time Rizz Bootcamp to the unchanged dialogue and physical action."""

import json
import math
import runpy
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

HERE = Path(__file__).resolve().parent
AUD = HERE.parent / "Audio" / "EP11"
kit = runpy.run_path(str(HERE / "mix-ep06.py"))
RATE, FPS = kit["RATE"], kit["FPS"]
mix, note, noise, sweep, groove = (kit[key] for key in ("mix", "note", "noise", "sweep", "groove"))
GAPS = (.85, .19, .26, .16, .24, .28, .68, .39, .45, .58, 2.90, .36, .70,
        .42, .28, .37, .28, .24, .26, .26, .25, 5.20, .34, .25, .30, .19)


def main():
    source = sorted(AUD.glob("L[0-9][0-9]_*.wav"))
    if [item.name[:3] for item in source] != [f"L{i:02d}" for i in range(1, 28)]:
        raise ValueError("Expected one WAV for each script line.")
    cursor, waves, lines = .075, [], []
    for i, path in enumerate(source, 1):
        wave, rate = sf.read(path, dtype="float32")
        if rate != RATE or wave.ndim != 1:
            raise ValueError(f"Unexpected audio format for {path.name}.")
        end = cursor + len(wave) / rate
        lines.append(dict(id=f"L{i:02d}", start=round(cursor, 4), end=round(end, 4), file=path.name))
        waves.append(wave)
        cursor = end + (GAPS[i - 1] if i <= len(GAPS) else 0)
    duration = math.ceil((cursor + 2.40) * FPS) / FPS

    def at(n, fraction=0.):
        row = lines[n - 1]
        return row["start"] + fraction * (row["end"] - row["start"])

    cold = at(1, .53)
    b = dict(cold_slip=cold, cold_splash=cold + .77, freeze=cold + 1.05, rewind=at(1, 1) + .07,
             plaza=at(2) - .04, headphones=at(6, .47), phones=at(7, .49), chloe_stand=at(7, .76),
             pat=at(8, .53), board_down=at(9, .29), scratch=at(10, .13), bag=at(11, .58),
             chloe_walk=at(11, .78), chloe_out=at(12) - .16, ear_out=at(13, .42),
             ear_hand=at(13, .71), ear_on=at(13, 1) + .29, maya_door=at(14) - .18,
             maya_in=at(14) - .07, pillar=at(14, .78), recognize=at(17, .17), blink=at(19, .49),
             slip=at(22, .79), splash=at(22, 1) + .62, maya_walk=at(22, 1) + 1.21,
             maya_out=at(23) - .32, class_door=at(23) - .12, class_out=at(23),
             board_up=at(25, .57), grip=at(27, .78), rim=at(27, 1) + .19,
             feet_down=at(27, 1) + .69, end_walk=at(27, 1) + .89)
    size = round(duration * RATE)
    spoken, music, effects = (np.zeros(size, dtype=np.float32) for _ in range(3))
    duck = np.ones(size, dtype=np.float32)
    for row, take in zip(lines, waves):
        mix(spoken, take, row["start"], .88)
        duck[round(row["start"] * RATE):round(row["end"] * RATE)] = .45
    duck = uniform_filter1d(duck, round(.08 * RATE))
    groove(music, b["plaza"], at(6), 94, "late night")
    for i, t in enumerate(np.arange(at(6), b["scratch"] - .06, .29)):
        chord = (57, 64, 69, 72, 60, 67, 72, 76)
        mix(music, note(chord[i % len(chord)], .46, 9, (1, .29, .16, .06), bend=-2), t, .34)
        if i % 4 == 0:
            mix(music, note(chord[i % len(chord)] - 24, .59, 7, (1, .29)), t, .32)
        if i % 4 == 2:
            mix(music, noise(.072, 240, 5200, 23), t, .13)
    for i, t in enumerate(np.arange(at(13), b["slip"], .25)):
        riff = (38, 38, 45, 41, 39, 39, 46, 43)
        mix(music, note(riff[i % len(riff)], .18, 16, (1, .31, .12)), t, .28)
        if i % 4 in (1, 3):
            mix(music, noise(.070, 1700, 6700, 24), t, .11)
    groove(music, b["class_door"] + .22, duration - .10, 112, "funk")

    def snip(at_time, vol=.14, register=77):
        mix(effects, note(register, .115, 19, (1, .29, .11)), at_time, vol)
        mix(effects, noise(.090, 780, 5500, 30), at_time, vol * .49)

    def splash(at_time, gain):
        mix(effects, noise(.72, 180, 5800, 5), at_time, .44 * gain)
        mix(effects, note(36, .29, 13, (1, .3, .19), bend=-51), at_time, .33 * gain)
        for offset in (.06, .14, .24, .39, .56):
            mix(effects, sweep(.105, 345 + 260 * offset, 145), at_time + offset, .16 * gain)
            mix(effects, noise(.081, 560, 6300, 28), at_time + offset, .11 * gain)

    for t in (b["cold_slip"], b["slip"]):
        mix(effects, sweep(.38, 325, 1660), t - .03, .22)
        mix(effects, noise(.29, 620, 6900, 12), t, .19)
    splash(b["cold_splash"], .79)
    splash(b["splash"], 1.)
    mix(effects, sweep(.53, 2070, 235), b["rewind"], .31)
    mix(effects, noise(.40, 720, 7200, 12), b["rewind"], .23)
    for t in np.arange(b["plaza"] + .40, at(3) + .08, .51):
        snip(t, .055, 45)
    for t, vol, key in ((b["headphones"], .095, 64), (b["phones"], .19, 83), (b["phones"] + .12, .12, 88),
                        (b["pat"], .10, 43), (b["board_down"], .17, 52), (b["bag"], .09, 54),
                        (b["ear_hand"], .11, 77), (b["ear_on"], .19, 85), (b["board_up"], .075, 55),
                        (b["feet_down"], .16, 46)):
        snip(t, vol, key)
    mix(effects, noise(.28, 405, 2900, 20), b["scratch"] - .069, .27)
    mix(effects, sweep(.28, 1270, 178), b["scratch"] - .063, .18)
    for t in np.arange(at(10, .55), at(11) - .07, .50):
        mix(effects, note(90, .08, 38, (1, .18)), t, .082)
        mix(effects, note(92, .063, 42, (1, .15)), t + .079, .072)
    for t in (at(15) - .10, at(18) - .11, at(21) - .092):
        mix(effects, noise(.12, 1080, 7400, 32), t, .19)
        snip(t + .048, .092, 80)
    for start in (b["chloe_walk"], b["maya_walk"], b["end_walk"]):
        for offset in (0., .32, .64, .96, 1.24):
            snip(start + offset, .058, 45)
    for t in (b["maya_door"], b["class_door"], b["slip"] + .27, b["splash"] + .21):
        mix(effects, noise(.20, 820, 5600, 13), t, .14)
    mix(effects, noise(.43, 225, 7200, 7), b["rim"], .16)

    result = spoken + music * .23 * duck + effects * .64
    result[-int(.27 * RATE):] *= np.linspace(1., 0., int(.27 * RATE))
    result *= min(1., .94 / max(.01, float(np.max(np.abs(result)))))
    sf.write(AUD / "EP11-mix.wav", result, RATE, subtype="PCM_16")
    (AUD / "timeline.json").write_text(json.dumps(dict(fps=FPS, duration=duration, lines=lines, beats=b), indent=2) + "\n",
                                       encoding="utf-8")
    print(f"{duration + 8/FPS:.3f}s with cover. {sum(len(x) for x in waves)/RATE:.2f}s of dialogue.")


if __name__ == "__main__":
    main()
