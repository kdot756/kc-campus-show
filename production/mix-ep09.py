"""Place the Episode 9 dialogue, synthesize the score and effects, and export animation cues."""

import json
import runpy
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

HERE = Path(__file__).resolve().parent
AUD = HERE.parent / "Audio" / "EP09"
sound = runpy.run_path(str(HERE / "mix-ep06.py"))
RATE, FPS = sound["RATE"], sound["FPS"]
mix, note, noise, sweep, groove = (sound[key] for key in ("mix", "note", "noise", "sweep", "groove"))
PROGRAM = (120 * FPS - 8) / FPS
GAPS = (
    .60, .10, .08, .10, .09, .12, .10, .42, .12, .09, .09, .10, .10,
    1.37, .13, .13, .16, .10, .10, .52, .12, .28, 2.63, .18, .63, .11,
)


def dialogue():
    waves = []
    for n in range(1, 28):
        (path,) = AUD.glob(f"L{n:02d}_*.wav")
        wave, rate = sf.read(path, dtype="float32")
        if rate != RATE or wave.ndim != 1:
            raise ValueError(f"Unexpected format for {path.name}")
        waves.append((path.name, wave))
    spoken = sum(len(wave) / RATE for _, wave in waves)
    room = PROGRAM - spoken - sum(GAPS) - .085 - .59
    if room < 0:
        raise ValueError(f"Dialogue needs {-room:.2f}s of compression for the two-minute cut.")
    # Allow the visual transitions and final reaction to breathe when the takes run fast.
    allocation = {0: .075, 6: .02, 7: .09, 8: .07, 13: .16, 16: .07,
                  19: .055, 21: .07, 22: .24, 24: .10, 25: .05}
    lines, cursor = [], .085
    for i, (name, wave) in enumerate(waves):
        end = cursor + len(wave) / RATE
        lines.append(dict(id=f"L{i + 1:02}", file=name, start=round(cursor, 4), end=round(end, 4)))
        if i < len(GAPS):
            cursor = end + GAPS[i] + allocation.get(i, 0) * room
    return waves, lines, spoken


def main():
    waves, lines, spoken = dialogue()

    def at(n, fraction=0):
        row = lines[n - 1]
        return row["start"] + fraction * (row["end"] - row["start"])

    beats = dict(
        freeze=at(1, .82), rewind=at(1, 1) + .10, store=at(2) - .05,
        reach=at(4, .32), grab=at(4, .59), pop=at(6, .42), chug=at(6, .67),
        eyes=at(7, .79), toss=at(8, .77), bin=at(8, 1) + .19, quad=at(9) - .12,
        wave=at(10, .31), terry=at(14) - .04, dash=at(14, 1) + .80,
        fountain=at(15, .24), tornado=at(17, .21), wayne=at(18) - .06,
        wayne_out=at(20, 1) + .35, mrm=at(21) - .12, mrm_out=at(22, 1) + .22,
        release=at(23, .88), thud=at(23, 1) + .36, clip=at(23, 1) + 1.12,
        door_cross=at(23, 1) + 1.74, interior=at(23, 1) + 1.94,
        landing=at(23, 1) + 3.02, calm=at(24) - .03, pickup=at(24, .72),
        dean=at(25) - .08, lecture=at(26) - .47, bell=at(26, .91), packet=at(27, .43),
    )
    n = round(PROGRAM * RATE)
    voice, music, fx = (np.zeros(n, dtype=np.float32) for _ in range(3))
    duck = np.ones(n, dtype=np.float32)
    for row, (_, wave) in zip(lines, waves):
        mix(voice, wave, row["start"], .91)
        ducks = slice(round(row["start"] * RATE), round(row["end"] * RATE))
        duck[ducks] = .44
    duck = uniform_filter1d(duck, size=round(.080 * RATE))

    groove(music, beats["store"], beats["quad"], 84, "late night")
    groove(music, beats["quad"], beats["dash"], 105, "funk")
    bass = (37, 37, 44, 42, 37, 40, 47, 44)
    for i, t in enumerate(np.arange(beats["dash"], at(23) - .11, 60 / (2 * 174))):
        if i % 8 in (0, 3, 6):
            mix(music, note(bass[(i // 4) % len(bass)], .24, 11, (1, .27, .14), bend=-13), t, .28)
        if i % 4 == 2:
            mix(music, noise(.114, 360, 4410, 23), t, .25)
            mix(music, note(49, .094, 30, bend=-28), t, .11)
        mix(music, noise(.041, 3700, 8900, 55), t, .10 if i % 2 else .058)
    for note_id, delay in ((40, 0), (52, .048), (64, .093), (72, .13)):
        mix(music, note(note_id, .70, 6, (1, .61, .17), bend=-1), beats["clip"] + delay, .14)
    groove(music, beats["lecture"] + .21, PROGRAM - .10, 113, "funk")

    mix(fx, sweep(.48, 170, 670), .03, .16)
    mix(fx, noise(.64, 32, 950, 3), .04, .24)
    mix(fx, sweep(.37, 1950, 250), beats["rewind"], .17)
    mix(fx, noise(.42, 700, 8200, 11), beats["rewind"], .20)
    mix(fx, noise(.089, 1000, 8300, 43), beats["pop"], .38)
    for offset in (0, .29):
        mix(fx, sweep(.17, 247, 107), beats["chug"] + offset, .14)
    mix(fx, note(79, .34, 9, (1, .24, .09)), beats["eyes"], .12)
    mix(fx, noise(.16, 500, 4500, 16), beats["bin"], .27)
    mix(fx, note(51,.16, 17, (1, .82, .14), bend=-132), beats["bin"], .19)
    mix(fx, sweep(.38, 104, 1920), beats["dash"] - .24, .13)
    mix(fx, note(34, .48, 7, (1, .51, .19), bend=-85), beats["dash"], .38)
    mix(fx, noise(.42, 80, 2130, 11), beats["dash"], .26)
    for t in (beats["fountain"], at(15, .69), at(16, .29), at(17, .81), at(19, .74), at(20, .62), at(22, .42)):
        mix(fx, sweep(.26, 920, 260), t, .12)
        mix(fx, noise(.31, 230, 4300, 13), t, .13)
    for t in np.arange(beats["tornado"], beats["clip"], .67):
        mix(fx, noise(.88, 51, 1300, 2), t, .067)
    mix(fx, note(39, .28, 13, (1, .24, .11), bend=-60), beats["thud"], .34)
    mix(fx, noise(.28, 440, 4700, 17), beats["release"], .19)
    mix(fx, noise(.16, 190, 5100, 23), beats["clip"], .21)
    mix(fx, sweep(.51, 440, 1490), beats["clip"] + .095, .19)
    mix(fx, note(41, .28, 12, (1, .54, .14), bend=-72), beats["landing"], .30)
    mix(fx, noise(.16, 190, 4400, 19), beats["landing"], .19)
    mix(fx, note(36, .25, 11, (1, .34, .11)), beats["dean"], .15)
    for i, key in enumerate((83, 88)):
        mix(fx, note(key, .40, 8, (1, .28, .073)), beats["bell"] + .14 * i, .13)
    mix(fx, noise(.18, 380, 7200, 22), beats["packet"], .12)

    final = voice + music * (.21 * duck) + fx * .69
    fade = round(.18 * RATE)
    final[-fade:] *= np.linspace(1, 0, fade)
    final *= min(1, .94 / max(.01, float(np.max(np.abs(final)))))
    sf.write(AUD / "EP09-mix.wav", final, RATE, subtype="PCM_16")
    data = dict(fps=FPS, duration=PROGRAM, lines=lines, beats=beats)
    (AUD / "timeline.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"{PROGRAM:.3f}s before the cover at {FPS} fps. {spoken:.2f}s of dialogue.")


if __name__ == "__main__":
    main()
