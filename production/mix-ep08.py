"""Mix Episode 8 and write the action cues that drive its Blender edit."""

import json
import math
import runpy
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

HERE = Path(__file__).resolve().parent
AUD = HERE.parent / "Audio" / "EP08"
sound = runpy.run_path(str(HERE / "mix-ep06.py"))
RATE, FPS = sound["RATE"], sound["FPS"]
mix, noise, note, sweep, groove = (sound[key] for key in ("mix", "noise", "note", "sweep", "groove"))
PROGRAM = (82 * FPS - 8) / FPS
GAPS = (.76, .14, .10, .14, .12, 1.60, .18, 3.46, .48, .64, .73, 1.09, .18, 2.29, .43, .66)


def dialogue():
    waves = []
    for n in range(1, 18):
        (path,) = AUD.glob(f"L{n:02d}_*.wav")
        wave, rate = sf.read(path, dtype="float32")
        if rate != RATE or wave.ndim != 1:
            raise ValueError(f"Unexpected format for {path.name}")
        waves.append((path.name, wave))
    spoken = sum(len(wave) / RATE for _, wave in waves)
    extra = max(0, PROGRAM - spoken - sum(GAPS) - .10 - 1.05)
    # Give the wave, scramble, and blind walk room to read visually.
    allocation = {5: .30, 11: .29, 13: .41}
    lines, cursor = [], .10
    for i, (name, wave) in enumerate(waves):
        end = cursor + len(wave) / RATE
        lines.append(dict(id=f"L{i + 1:02d}", file=name, start=round(cursor, 4), end=round(end, 4)))
        if i < len(GAPS):
            cursor = end + GAPS[i] + allocation.get(i, 0) * extra
    return waves, lines, spoken


def main():
    waves, lines, spoken = dialogue()

    def at(n, fraction=0):
        row = lines[n - 1]
        return row["start"] + fraction * (row["end"] - row["start"])

    length = max(PROGRAM, math.ceil((at(17, 1) + 1.05 - 0.0001) * FPS) / FPS)
    beats = dict(
        freeze=at(1, .77), rewind=at(1, 1) + .10,
        buzz_one=at(2, .44), buzz_two=at(2, .78), buzz_three=at(3, .64),
        usb=at(5, .78), wave=at(6, 1) + .12, hall_cut=at(6, 1) + .80,
        tags=at(7) + .16, countdown=at(8, 1), trip=at(8, 1) + 3,
        red=at(9, .64), wayne_walk=at(10) - .30, wayne_out=at(10, 1) + .58,
        mug=at(11, .33), mrm_out=at(11, 1) + .64, dean_in=at(12) - .13,
        return_room=at(12, 1) + .26, eyes_shut=at(14, .68), march=at(14, 1) + .05,
        slip=at(14, 1) + 1.00, unplug=at(14, 1) + 1.62,
        dean_door=at(16) - .15, dean_out=at(16, 1) + .58, owes=at(17, .68),
    )
    voice, music, fx = (np.zeros(round(length * RATE), dtype=np.float32) for _ in range(3))
    duck = np.ones_like(voice)
    for row, (_, wave) in zip(lines, waves):
        mix(voice, wave, row["start"], .92)
        a, b = (round(row[key] * RATE) for key in ("start", "end"))
        duck[a:b] = .46
    duck = uniform_filter1d(duck, size=round(.075 * RATE))

    groove(music, at(2) - .20, beats["wave"], 91, "late night")
    step = 30 / 105
    bass = (36, 36, 43, 39, 33, 33, 46, 39)
    for i, when in enumerate(np.arange(beats["tags"], beats["unplug"] - .10, step)):
        if i % 2 == 0:
            mix(music, note(bass[(i // 2) % len(bass)], .28, 8, (1, .26, .12)), when, .23)
        if i % 4 == 3:
            mix(music, note((82, 75, 79, 70)[(i // 4) % 4], .17, 18, (1, .32, .12)), when, .09)
        mix(music, noise(.047, 1940, 7600, 50), when, .08 if i % 2 else .11)
    groove(music, at(17) - .14, length - .20, 113, "funk")

    mix(fx, note(32, .48, 5, (1, .46, .17)), .04, .19)
    mix(fx, sweep(.50, 1970, 380), beats["rewind"], .10)
    mix(fx, noise(.52, 340, 9700, 6), beats["rewind"], .22)
    for name in ("buzz_one", "buzz_two", "buzz_three"):
        for offset in (0, .12):
            mix(fx, note(45, .095, 14, (1, .57, .19)), beats[name] + offset, .22)
    mix(fx, noise(.099, 970, 6900, 31), beats["usb"], .32)
    mix(fx, sweep(.22, 560, 1780), beats["usb"] + .036, .11)
    for offset in (0, .19, .38):
        mix(fx, sweep(.51, 860 - offset * 400, 138 + offset * 300), beats["wave"] + offset, .15)
    for i in range(4):
        mix(fx, note(84 + i * 2, .16, 12, (1, .42, .10)), beats["tags"] + i * .10, .10)
    for i in range(3):
        mix(fx, note(73 + i * 4, .14, 18, (1, .24, .12)), beats["countdown"] + i, .14)
    mix(fx, sweep(.26, 510, 115), beats["trip"] - .22, .14)
    mix(fx, note(34, .33, 10, (1, .52, .16), bend=-95), beats["trip"], .37)
    mix(fx, noise(.24, 135, 3200, 17), beats["trip"], .28)
    for when in (beats["red"], beats["dean_in"]):
        mix(fx, note(37, .54, 6, (1, .45, .20)), when, .21)
        mix(fx, sweep(.33, 480, 360), when + .04, .083)
    for i in range(3):
        mix(fx, note(38, .14, 16, bend=-46), beats["dean_in"] - .26 + i * .115, .16)
    for offset in (.11, .35, .62):
        mix(fx, noise(.13, 110, 1100, 18), beats["march"] + offset, .23)
    mix(fx, noise(.50, 290, 3620, 6), beats["slip"], .32)
    mix(fx, sweep(.30, 380, 1190), beats["slip"] + .05, .13)
    mix(fx, noise(.18, 460, 8200, 30), beats["unplug"], .40)
    mix(fx, sweep(.20, 2100, 180), beats["unplug"] + .03, .22)
    mix(fx, note(83, .34, 8, (1, .31, .05)), beats["owes"], .14)
    mix(fx, note(91, .30, 10, (1, .19, .13)), beats["owes"] + .10, .12)

    final = voice + music * (.20 * duck) + fx * .71
    fade = round(.32 * RATE)
    final[-fade:] *= np.linspace(1, 0, fade)
    final *= min(1, .94 / max(.01, float(np.max(np.abs(final)))))
    sf.write(AUD / "EP08-mix.wav", final, RATE, subtype="PCM_16")
    timeline = dict(fps=FPS, duration=length, lines=lines, beats=beats)
    (AUD / "timeline.json").write_text(json.dumps(timeline, indent=2) + "\n", encoding="utf-8")
    print(f"{length:.2f}s before the cover, {round(length * FPS)} frames, {spoken:.2f}s of dialogue")


if __name__ == "__main__":
    main()
