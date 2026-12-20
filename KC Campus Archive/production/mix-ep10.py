"""Place the Confidence Chip cast, score and effects at the episode's natural pace."""

import json
import math
import runpy
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

HERE = Path(__file__).resolve().parent
AUD = HERE.parent / "Audio" / "EP10"
sound = runpy.run_path(str(HERE / "mix-ep06.py"))
RATE, FPS = sound["RATE"], sound["FPS"]
mix, note, noise, sweep, groove = (sound[k] for k in ("mix", "note", "noise", "sweep", "groove"))
MAX_RUNTIME = 170
GAPS = dict.fromkeys(range(1, 30), .12)
GAPS.update({1: .79, 2: .16, 4: .72, 5: .14, 6: .52, 7: .24, 8: .24, 9: .14,
             10: .30, 11: .17, 12: .28, 13: .31, 14: .21, 15: 3.79, 17: .22,
             19: .24, 20: .51, 22: .30, 23: .24, 24: 3.18, 25: .24, 26: .46,
             27: .22, 28: .30, 29: 1.55})


def dialogue():
    source = sorted(AUD.glob("L[0-9][0-9]_*.wav"))
    if [path.name[:3] for path in source] != [f"L{i:02d}" for i in range(1, 31)]:
        raise ValueError("Expected one WAV for every line L01–L30.")
    waves = []
    for path in source:
        data, rate = sf.read(path, dtype="float32")
        if rate != RATE or data.ndim != 1:
            raise ValueError(f"Unexpected WAV format for {path}")
        waves.append((path.name, data))
    spoken = sum(len(wave) / RATE for _, wave in waves)
    start, rows = .075, []
    for i, (file, wave) in enumerate(waves, 1):
        end = start + len(wave) / RATE
        rows.append(dict(id=f"L{i:02d}", file=file, start=round(start, 4), end=round(end, 4)))
        start = end + GAPS.get(i, 0)
    duration = math.ceil((start + .66) * FPS) / FPS
    if duration + 8 / FPS > MAX_RUNTIME:
        raise ValueError("The program and cover exceed the 2:50 maximum.")
    return waves, rows, spoken, duration


def main():
    waves, rows, spoken, program = dialogue()

    def at(n, fraction=0):
        row = rows[n - 1]
        return row["start"] + fraction * (row["end"] - row["start"])

    b = dict(freeze=at(1, .77), rewind=at(1, 1) + .075, cafe=at(2) - .04,
             tray=at(4, 1) + .54, dap_kc=at(6, .32), dap_michael=at(6, .53), java_open=at(6, .70),
             terry_out=at(7, .14), chip_on=at(8, .76), take_stand=at(12, .12), chip_prime=at(12, .52),
             robot=at(13), overload=at(15, .43), shockwave=at(15, 1) + .17, assemble=at(15, 1) + 2.06,
             street=at(15, 1) + 1.77, dash=at(16), wayne=at(18) - .03, swing=at(19, .70), grow=at(20, .40),
             dorm_open=at(20, .74), wayne_out=at(21) - .11, mrm=at(21) - .07, mrm_sip=at(21, .19),
             mrm_out=at(23) - .04, windup=at(24, .69), stream=at(24, 1) + .21, splash=at(24, 1) + .39,
             collapse=at(24, 1) + .79, quiet=at(25) - .05, dean=at(26) - .07, dean_out=at(27, .05),
             maya_back=at(27) - .04, recoil=at(29, 1) + .05, retreat=at(29, 1) + .40, button=at(30) - .03)
    n = round(program * RATE)
    voice, music, fx = (np.zeros(n, dtype=np.float32) for _ in range(3))
    duck = np.ones(n, dtype=np.float32)
    for row, (_, wave) in zip(rows, waves):
        mix(voice, wave, row["start"], .89)
        duck[round(row["start"] * RATE):round(row["end"] * RATE)] = .41
    duck = uniform_filter1d(duck, size=round(.081 * RATE))
    groove(music, b["cafe"], b["robot"] - .10, 91, "late night")
    for i, t in enumerate(np.arange(b["robot"], b["overload"], .285)):
        sequence = (61, 68, 73, 76, 68, 73, 59, 64)
        mix(music, note(sequence[i % len(sequence)], .37, 9, (1, .22, .055)), t, .28)
        if i % 4 == 0:
            mix(music, note(sequence[i % len(sequence)] - 24, .92, 3, (1, .53, .12)), t, .22)
    for i, t in enumerate(np.arange(b["assemble"], b["splash"] - .08, 60 / 304)):
        sequence = (35, 35, 38, 34, 35, 40, 38, 33)
        if i % 8 in (0, 2, 5, 6):
            mix(music, note(sequence[i//4 % len(sequence)], .25, 13, (1, .46, .15), bend=-18), t, .38)
        if i % 4 == 2:
            mix(music, noise(.139, 210, 4580, 20), t, .21)
        mix(music, noise(.049, 3150, 8400, 55), t, .077 if i % 2 else .043)
    groove(music, b["dean_out"] - .30, program - .06, 112, "funk")

    def tap(time, loud=.15, pitch=73):
        mix(fx, note(pitch, .105, 21, (1, .45, .06)), time, loud)
        mix(fx, noise(.078, 715, 5150, 38), time, .71 * loud)

    def thump(t, volume):
        mix(fx, note(33, .41, 12, (1, .55, .27), bend=-65), t, volume)
        mix(fx, noise(.24, 150, 1230, 14), t, volume * .70)

    for t in (.26, 1.12, 2.0):
        thump(t, .24)
    mix(fx, sweep(.52, 1900, 230), b["rewind"], .29)
    mix(fx, noise(.48, 600, 8600, 8), b["rewind"], .20)
    tap(b["tray"], .09, 54)
    tap(b["dap_kc"], .14, 54)
    tap(b["dap_michael"], .13, 56)
    tap(b["java_open"] + .18, .12, 86)
    for t, p in ((b["chip_on"], 84), (b["chip_on"] + .13, 89), (b["chip_prime"], 92), (b["robot"], 81)):
        tap(t, .18, p)
    mix(fx, noise(.36, 360, 6410, 16), b["overload"] - .08, .23)
    for i, t in enumerate(np.arange(b["overload"], b["shockwave"], .33)):
        tap(t, .10, 86 + i % 3 * 2)
    mix(fx, sweep(.52, 170, 1800), b["shockwave"] - .20, .21)
    thump(b["shockwave"], .46)
    mix(fx, noise(.66, 90, 2940, 8), b["shockwave"], .34)
    for t in np.arange(b["assemble"], b["swing"] + .10, .757):
        thump(t, .22)
    mix(fx, sweep(.46, 890, 87), b["swing"] - .16, .24)
    thump(b["grow"], .26)
    for t in (b["dorm_open"], at(22, .89), at(23, .34), at(24, .37)):
        tap(t, .08, 56)
    mix(fx, noise(.29, 280, 3060, 14), b["stream"], .16)
    mix(fx, noise(.37, 161, 4430, 9), b["splash"], .44)
    mix(fx, sweep(.23, 610, 225), b["splash"], .22)
    mix(fx, noise(.53, 1100, 7600, 12), b["splash"] + .12, .23)
    for i, t in enumerate((b["collapse"], b["collapse"] + .19, b["collapse"] + .39)):
        thump(t, (.33, .21, .14)[i])
    tap(b["dean"] + .37, .15, 50)
    mix(fx, sweep(.39, 220, 1540), b["retreat"] - .06, .21)
    for t in (b["retreat"], b["retreat"] + .26, b["retreat"] + .51):
        tap(t, .098, 61)

    final = voice + music * (.24 * duck) + fx * .65
    final[-7680:] *= np.linspace(1, 0, 7680)
    final *= min(1, .94 / max(.01, float(np.max(np.abs(final)))))
    sf.write(AUD / "EP10-mix.wav", final, RATE, subtype="PCM_16")
    timeline = dict(fps=FPS, duration=program, lines=rows, beats=b)
    (AUD / "timeline.json").write_text(json.dumps(timeline, indent=2) + "\n", encoding="utf-8")
    print(f"{program + 8 / FPS:.3f}s with cover, including {spoken:.2f}s of dialogue.")


if __name__ == "__main__":
    main()
