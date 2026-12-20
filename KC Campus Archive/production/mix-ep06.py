"""Create the timed Episode 6 mix and its Blender cue sheet."""

import json
import math
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

AUD = Path(__file__).resolve().parents[1] / "Audio" / "EP06"
RATE, FPS = 48_000, 30
RNG = np.random.default_rng(8419)
GAPS = (
    0.85, 0.44, 0.25, 0.30, 0.12, 0.06, 1.60, 0.52, 0.15, 0.16,
    0.18, 0.60, 0.85, 0.30, 0.46, 3.72, 0.60, 0.93,
)


def time(seconds):
    return np.arange(round(RATE * seconds), dtype=np.float32) / RATE


def mix(track, signal, when, gain):
    start = max(0, round(when * RATE))
    stop = min(start + len(signal), len(track))
    if stop > start:
        track[start:stop] += signal[:stop-start] * gain


def noise(seconds, low, high, decay):
    t = time(seconds)
    filt = butter(2, (low, high), btype="bandpass", fs=RATE, output="sos")
    return sosfilt(filt, RNG.standard_normal(len(t))) * np.minimum(1, 600*t) * np.exp(-decay*t)


def note(midi, seconds, decay, harmonics=(1.0, 0.22, 0.09), bend=0.0):
    t = time(seconds)
    frequency = 440 * 2 ** ((midi - 69) / 12)
    phase = 2 * np.pi * (frequency*t + bend*t*t/2)
    wave = sum(level*np.sin(n*phase) for n, level in enumerate(harmonics, 1))
    envelope = np.minimum(np.minimum(1, t*110), (seconds-t)*38) * np.exp(-decay*t)
    return wave * envelope


def sweep(seconds, f0, f1):
    t = time(seconds)
    return np.sin(2*np.pi*(f0*t + (f1-f0)*t*t/(2*seconds))) * np.sin(np.pi*t/seconds)**2


def groove(track, start, stop, tempo, mode):
    dt = 30 / tempo
    bass = (38, 50, 38, 41, 45, 48, 45, 43, 36, 48, 36, 40, 43, 46, 43, 41)
    chords = ((62, 65, 69, 72), (60, 64, 67, 70))
    for i, t in enumerate(np.arange(start, stop, dt)):
        edge = min(1., 0.4 + (t-start)*4, (stop-t)*5)
        if i % 4 in (0, 3):
            mix(track, note(34, .16, 17, bend=-138), t, .14*edge)
        if i % 4 == 2:
            mix(track, noise(.18, 680, 8500, 25), t, .33*edge)
        mix(track, noise(.073, 5900, 10200, 60), t, (.105 if i % 2 else .065)*edge)
        if mode == "funk" or i % 2 == 0:
            mix(track, note(bass[i % 16], dt*1.12, 7.1, (1, .36, .21, .13)), t, .18*edge)
        if i % 8 in (1, 4, 7):
            for n in chords[(i // 8) % len(chords)]:
                mix(track, note(n, dt*1.62, 9.0, (1, .29, .17)), t, .046*edge)
        if mode == "funk" and i % 8 in (2, 5, 6):
            midi = (74, 77, 81)[(i // 2) % 3]
            mix(track, note(midi, dt*.92, 11, (1, .4, .11), bend=-29), t, .067*edge)


def main():
    dialogue, lines = [], []
    cursor = .1
    for n in range(1, 20):
        files = list(AUD.glob(f"L{n:02d}_*.wav"))
        if len(files) != 1:
            raise ValueError(f"Expected one line WAV for L{n:02d}, found {len(files)}")
        wave, rate = sf.read(files[0], dtype="float32")
        if rate != RATE or wave.ndim != 1:
            raise ValueError(f"Unexpected WAV format for {files[0].name}")
        end = cursor + len(wave) / RATE
        dialogue.append(wave)
        lines.append(dict(id=f"L{n:02d}", file=files[0].name, start=round(cursor, 4), end=round(end, 4)))
        cursor = end + (GAPS[n-1] if n <= len(GAPS) else 0)

    def at(n, p=0.0):
        row = lines[n-1]
        return row["start"] + p * (row["end"] - row["start"])

    duration = math.ceil(max(69.7, at(19, 1) + 1.20) * FPS) / FPS
    beats = {
        "cold_freeze": at(1, .76),
        "rewind": at(1, 1)+.17,
        "closet_in": at(4)+.26,
        "closet_grab": at(4)+1.48,
        "closet_out": at(4)+2.26,
        "clipboard_down": at(7)-.06,
        "horn_click": at(7, 1)+.16,
        "blast": at(7, 1)+.41,
        "rise": at(8)+.15,
        "disco": at(9)+.26,
        "phase": at(12)+.44,
        "footsteps": at(13, 1)+.22,
        "dean_arrives": at(17)-.12,
        "handoff": at(16, 1)+.23,
        "slide": at(16, 1)+.69,
        "sign": at(16, 1)+1.49,
        "twelve": at(16, 1)+2.66,
        "dean_grab": at(18)+.65,
        "raise_hand": at(18, .70),
        "chair_stack": at(19, .72),
        "fist_bump": at(19, 1)+.33,
    }
    voice, music, effects = (np.zeros(round(duration * RATE), dtype=np.float32) for _ in range(3))
    duck = np.ones_like(voice)
    for row, wave in zip(lines, dialogue):
        mix(voice, wave, row["start"], .91)
        if row["id"] == "L09":
            mix(effects, wave, row["start"]+.049, .10)
            mix(effects, wave, row["start"]+.109, .048)
        start, end = round(row["start"]*RATE), round(row["end"]*RATE)
        duck[start:end] = .48
        width = min(start, int(.10*RATE))
        duck[start-width:start] = np.minimum(duck[start-width:start], np.linspace(1, .48, width))
        width = min(len(duck)-end, int(.13*RATE))
        duck[end:end+width] = np.minimum(duck[end:end+width], np.linspace(.48, 1, width))

    t = time(duration)
    music += .0036*np.sin(2*np.pi*57*t) + .0015*np.sin(2*np.pi*119*t)
    groove(music, beats["rise"]+.32, beats["footsteps"]-.16, 115, "funk")
    groove(music, beats["raise_hand"]+.48, duration-.3, 105, "outro")

    mix(effects, note(78, .58, 5.5, (1, .32, .18), bend=-27), .06, .072)
    mix(effects, sweep(.55, 680, 1870), beats["rewind"], .075)
    mix(effects, noise(.51, 370, 8200, 4.2), beats["rewind"], .32)
    mix(effects, noise(.14, 270, 3700, 27), beats["closet_in"]+.09, .32)
    mix(effects, note(70, .17, 11, (1, .37, .30)), beats["closet_grab"], .068)
    mix(effects, noise(.13, 530, 5700, 29), beats["horn_click"], .46)
    mix(effects, sweep(.25, 1600, 750), beats["horn_click"]+.05, .075)
    for n, gain in ((36, .22), (47, .11), (55, .065)):
        mix(effects, note(n, 1.45, 3.1, (1, .61, .55, .16), bend=-12), beats["blast"], gain)
    mix(effects, noise(1.08, 85, 660, 3.8), beats["blast"], .24)
    for i, n in enumerate((64, 69, 74, 81, 84)):
        mix(effects, note(n, .8, 5.7, (1, .36, .18)), beats["rise"]+i*.17, .046)
    mix(effects, sweep(.70, 330, 950), beats["phase"], .056)
    mix(effects, noise(.64, 180, 2000, 4.4), beats["phase"], .12)
    for j, foot in enumerate(np.arange(beats["footsteps"], beats["dean_arrives"]-.08, .43)):
        gain = .06 + min(j, 8)*.012
        mix(effects, note(40, .21, 16, bend=-100), foot, gain)
        mix(effects, noise(.12, 390, 4300, 24), foot, .9*gain)

    mix(effects, noise(.38, 230, 4000, 8), beats["slide"], .29)
    for i in range(9):
        when = beats["sign"] + i*.145
        mix(effects, noise(.12, 1500, 6200, 10), when, .19 if i == 0 else .065)
        if i > 0:
            mix(effects, note(76+i, .37, 14), when, .026)
    mix(effects, note(86, .45, 10), beats["twelve"]+.1, .075)
    mix(effects, noise(.27, 410, 7400, 9), beats["dean_grab"], .15)
    mix(effects, noise(.31, 170, 5700, 16), beats["chair_stack"], .48)
    mix(effects, note(52, .29, 14, bend=-58), beats["chair_stack"], .075)
    mix(effects, noise(.14, 180, 2300, 18), beats["fist_bump"], .34)
    mix(effects, note(46, .18, 17), beats["fist_bump"], .057)

    final = voice + (.16 * music * duck) + effects
    tail = round(.41*RATE)
    final[-tail:] *= np.linspace(1, 0, tail)
    peak = float(np.max(np.abs(final)))
    final *= min(1., .94 / max(peak, .01))
    sf.write(AUD / "EP06-mix.wav", final, RATE, subtype="PCM_16")
    timeline = dict(fps=FPS, duration=duration, lines=lines, beats={k: round(v, 4) for k, v in beats.items()})
    (AUD / "timeline.json").write_text(json.dumps(timeline, indent=2) + "\n", encoding="utf-8")
    print(f"{duration:.2f}s, {round(duration*FPS)} frames and {len(lines)} dialogue lines")


if __name__ == "__main__":
    main()
