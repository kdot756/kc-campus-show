"""Score, sound effects and measured animation timing for the EP05 vending-machine boss."""
import json
import math
import re
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

ROOT = Path(__file__).resolve().parents[1]
AUD = ROOT / "Audio" / "EP05"
SR, FPS = 48000, 30
RNG = np.random.default_rng(30591)
GAP = {
    1: 0.36, 2: 0.65, 3: 0.16, 4: 0.44, 5: 0.26, 6: 0.96,
    7: 1.59, 8: 0.13, 9: 0.31, 10: 1.20, 11: 0.06, 12: 0.46, 13: 0.78,
    14: 0.38, 15: 0.76, 16: 3.30, 17: 3.45, 18: 0.28, 19: 1.00, 20: 1.38,
}


def read_lines():
    script = ROOT / "Scripts" / "ep05_the_3am_vending_machine_boss_KC.md"
    text = script.read_text(encoding="utf-8").split("## Voice sheet", 1)[1].split("\n## ", 1)[0]
    ids = [int(n) for n in re.findall(r"^L(\d{2}) ", text, re.M)]
    wavs = {int(p.stem[1:3]): p for p in AUD.glob("L*.wav")}
    if set(ids) != set(wavs):
        raise SystemExit(f"Missing lines {sorted(set(ids) - set(wavs))}")
    lines, cursor = [], 0.12
    for n in ids:
        wav, sr = sf.read(wavs[n], dtype="float32")
        if sr != SR or wav.ndim != 1:
            raise ValueError(f"Invalid narration format for line {n}")
        end = cursor + len(wav) / SR
        lines.append(dict(id=f"L{n:02d}", file=wavs[n].name, start=round(cursor, 3), end=round(end, 3), wave=wav))
        cursor = end + GAP.get(n, 0.06)
    return lines, math.ceil((cursor + 1.9) * FPS) / FPS


def time(seconds):
    return np.arange(round(seconds * SR), dtype=np.float32) / SR


def add(track, wave, position, gain=1):
    begin = round(position * SR)
    end = min(begin + len(wave), len(track))
    track[begin:end] += wave[:end - begin] * gain


def note(pitch, duration, decay, bright=0.25):
    tt = time(duration)
    phase = 2 * np.pi * (440 * 2 ** ((pitch - 69) / 12)) * tt
    wave = np.sin(phase) + bright * (0.62*np.sin(2*phase) + 0.38*np.sin(3*phase))
    return wave * np.exp(-decay*tt) * np.minimum(1, 400*tt)


def noise(duration, low, high, decay):
    tt = time(duration)
    filt = butter(2, (low, high), btype="bandpass", fs=SR, output="sos")
    return sosfilt(filt, RNG.normal(0, 1, len(tt))) * np.exp(-decay * tt) * np.minimum(1, tt*1600)


def slide(duration, start, finish):
    tt = time(duration)
    phase = 2*np.pi*(start*tt + (finish-start)*tt*tt/(2*duration))
    return np.sin(phase) * np.sin(np.pi*tt/duration)**1.25


def thud(duration=0.23):
    tt = time(duration)
    freq = 39 + 123*np.exp(-34*tt)
    return np.sin(np.cumsum(freq)*2*np.pi/SR) * np.exp(-tt*15)


def groove(track, start, end, arcade=False):
    section = np.zeros_like(track)
    step = 30 / (144 if arcade else 100)
    bass = (38, 38, 41, 36, 38, 45, 43, 37)
    keys = ((62, 65, 69, 72), (58, 62, 65, 69), (67, 70, 74, 77), (57, 61, 64, 67))
    for i, t in enumerate(np.arange(start, end, step)):
        if i % 4 in (0, 3) or (arcade and i % 2 == 0):
            add(section, thud(), t, 0.23)
        if i % 4 == 2:
            add(section, noise(0.16, 700, 7500, 23), t, 0.29)
        add(section, noise(0.075, 5700, 10800, 55), t, 0.14 if i % 2 else 0.075)
        if i % 2 == 0:
            add(section, note(bass[(i // 2) % 8], step*1.65, 5, 0.64 if arcade else 0.25), t, 0.16)
        chord = keys[(i // 8) % len(keys)]
        if arcade:
            add(section, note(chord[(i*3) % 4]-12, step*0.8, 8, 0.85), t, 0.10)
        elif i % 8 in (1, 5):
            for n in chord:
                add(section, note(n, step*2.55, 7), t, 0.033)
    last = round(end*SR)
    fade = min(round(0.075*SR), last-round(start*SR))
    section[last-fade:last] *= np.linspace(1, 0, fade)
    track[:last] += section[:last]


lines, length = read_lines()


def at(n, progress=0):
    line = lines[n-1]
    return line["start"] + progress * (line["end"]-line["start"])


beats = {
    "cold_launch": 0.44,
    "cold_hit": 1.10,
    "rewind": at(2)-0.18,
    "bill_in": at(2, 0.72),
    "clip_in": at(5, 0.91),
    "zap": at(6, 1)+0.39,
    "stand": at(6, 1)+1.84,
    "load": at(10, 0.10),
    "launch": at(10, 0.53),
    "locker_hit": at(10, 0.53)+0.63,
    "roof_launch": at(12, 0.23)-0.14,
    "roof_hit": at(12, 0.23)+0.59,
    "grab": at(17, 0.55),
    "unplug": at(17, 0.78),
    "down": at(17, 1)+1.39,
    "dollar_return": at(19, 1)+0.24,
    "dollar_pickup": at(20, 0.5),
    "dollar_again": at(21, 0.44),
}
voice, score, fx = [np.zeros(round(length*SR), dtype=np.float32) for _ in range(3)]
for line in lines:
    add(voice, line["wave"], line["start"])
groove(score, at(2)-0.04, beats["zap"]-0.10)
groove(score, beats["stand"]-0.36, beats["unplug"], arcade=True)
groove(score, beats["dollar_return"]+0.17, length)

# The reader, paperclip, deployment and one load spring.
add(fx, slide(0.44, 1130, 187) + noise(0.44, 2800, 8000, 3), beats["rewind"]-0.20, 0.29)
add(fx, noise(0.20, 1000, 5800, 11), beats["bill_in"]-0.07, 0.52)
add(fx, note(85, 0.12, 17, 0.60), beats["bill_in"]+0.10, 0.24)
add(fx, noise(0.12, 2500, 8100, 22), beats["clip_in"], 0.49)
add(fx, noise(0.40, 150, 5700, 9) + slide(0.40, 135, 920), beats["zap"], 0.48)
add(fx, slide(1.10, 58, 290) + noise(1.10, 68, 460, 2), beats["zap"]+0.20, 0.34)
for d in (-0.27, 0.09):
    add(fx, thud() + 0.66*noise(0.23, 150, 2600, 14), beats["stand"]+d, 0.92)
add(fx, thud(0.16), beats["load"], 0.50)
add(fx, note(73, 0.19, 9, 0.50), beats["load"]+0.07, 0.24)

for launch, impact in (("cold_launch", "cold_hit"), ("launch", "locker_hit"), ("roof_launch", "roof_hit")):
    add(fx, thud() + 0.65*noise(0.23, 550, 4900, 14), beats[launch], 0.76)
    flight = beats[impact]-beats[launch]
    add(fx, slide(flight, 500, 275) + noise(flight, 1600, 7700, 2.7), beats[launch]+0.04, 0.25)
    add(fx, thud() + 1.35*noise(0.23, 480, 8000, 14), beats[impact], 0.85)
    add(fx, noise(0.54, 2000, 9300, 5), beats[impact]+0.02, 0.54)

for i in range(9):
    step = at(16, 0.42)+i*0.29
    if step < at(17, 0.30):
        add(fx, thud(0.16), step, 0.27 if i % 2 else 0.32)
add(fx, noise(0.23, 600, 4400, 17) + thud(), beats["unplug"], 1.15)
add(fx, slide(1.22, 215, 41) + noise(1.22, 62, 300, 2.1), beats["unplug"]+0.06, 0.44)
add(fx, thud(), beats["down"], 0.74)
add(fx, note(78, 0.18, 17) + noise(0.18, 460, 3500, 13), beats["dollar_return"], 0.52)
add(fx, noise(0.12, 1050, 5500, 26), beats["dollar_again"], 0.65)


def rms(track):
    y = track[np.abs(track) > 0.0001]
    return float(np.sqrt(np.mean(y*y)))


mix = voice + score*(rms(voice)/rms(score))*10**(-18/20) + fx*(rms(voice)/rms(fx))*10**(-9/20)
mix *= 10**(-2/20) / np.max(np.abs(mix))
sf.write(AUD / "EP05-mix.wav", mix, SR, subtype="PCM_16")
timeline = dict(duration=round(length, 3),
                lines=[{k:v for k,v in row.items() if k != "wave"} for row in lines],
                beats={k:round(v,3) for k,v in beats.items()})
(AUD / "timeline.json").write_text(json.dumps(timeline, indent=2), encoding="utf-8")
print(f"EP05 mix {length:.2f} s, {len(lines)} lines")
