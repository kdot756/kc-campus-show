"""Build the EP04 score, sound effects and Blender timing from the edited voice lines."""
import json
import re
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt


ROOT = Path(__file__).resolve().parents[1]
AUD = ROOT / "Audio" / "EP04"
SR = 48000
FPS = 30
RNG = np.random.default_rng(4204)
GAP_AFTER = {
    "L01": 0.55, "L02": 0.36, "L04": 0.22, "L06": 0.18, "L07": 0.35, "L09": 0.24,
    "L10": 1.22, "L11": 2.15, "L12": 0.44, "L14": 0.18, "L15": 0.37, "L17": 0.83,
    "L18": 0.40, "L19": 0.52, "L21": 0.40, "L22": 1.30, "L24": 0.47,
}


def read_dialogue():
    lines = []
    cursor = 0.25
    script = ROOT / "Scripts" / "ep04_the_roommate_agreement_KC.md"
    sheet = script.read_text(encoding="utf-8").split("## Voice sheet", 1)[1].split("\n## ", 1)[0]
    expected = re.findall(r"^(L\d{2}) ", sheet, re.M)
    wavs = {p.stem.split("_", 1)[0]: p for p in AUD.glob("L*.wav")}
    missing = [line for line in expected if line not in wavs]
    if missing:
        raise SystemExit("Missing EP04 lines " + ", ".join(missing))
    for line_id in expected:
        path = wavs[line_id]
        y, sr = sf.read(path, dtype="float32")
        if sr != SR or y.ndim != 1:
            raise ValueError(f"{path.name} must be mono {SR} Hz")
        end = cursor + len(y) / SR
        lines.append(dict(id=line_id, file=path.name, start=round(cursor, 3), end=round(end, 3), sound=y))
        cursor = end + GAP_AFTER.get(line_id, 0.06)
    return lines, np.ceil((cursor + 1.02) * FPS) / FPS


def time(duration):
    return np.arange(round(duration * SR), dtype=np.float32) / SR


def mix_in(track, clip, start):
    begin = round(start * SR)
    stop = min(begin + len(clip), len(track))
    if stop > begin:
        track[begin:stop] += clip[:stop-begin]


def note(midi, duration, decay=8, color=0.45):
    phase = time(duration) * (440 * 2 ** ((midi - 69) / 12)) * 2 * np.pi
    tt = time(duration)
    return (np.sin(phase) + color * 0.5 * np.sin(2 * phase) + color * 0.16 * np.sin(3 * phase)) * np.exp(-decay * tt) * np.minimum(1, tt * 500)


def sweep(duration, start, end):
    tt = time(duration)
    phase = 2 * np.pi * (start * tt + (end - start) * tt * tt / (2 * duration))
    return np.sin(phase) * np.sin(np.pi * tt / duration) ** 1.4


def noise(duration, low, high):
    wav = RNG.normal(0, 1, round(duration * SR))
    filt = butter(2, (low, high), btype="bandpass", fs=SR, output="sos")
    return sosfilt(filt, wav)


def thud(duration=0.26):
    tt = time(duration)
    pitch = 47 + 76 * np.exp(-38 * tt)
    return np.sin(np.cumsum(pitch) * 2 * np.pi / SR) * np.exp(-tt * 15)


def percussion(duration, low, high, decay):
    return noise(duration, low, high) * np.exp(-decay * time(duration))


def track_section(track, start, end, fight=False):
    final = round(end * SR)
    section = np.zeros_like(track)
    beat = 60 / (135 if fight else 108)
    bass = (38, 38, 41, 36, 38, 43, 36, 37)
    stabs = (74, 77, 81, 77, 79, 77, 73, 69)
    for i, t in enumerate(np.arange(start, end, beat / 2)):
        if i % 4 in (0, 3):
            mix_in(section, thud() * 0.27, t)
        if i % 4 == 2:
            mix_in(section, percussion(0.16, 600, 6200, 21) * 0.13, t)
        mix_in(section, percussion(0.064, 4800, 9700, 58) * (0.12 if i % 2 else 0.065), t)
        if i % 2 == 0:
            mix_in(section, note(bass[(i // 2) % 8], beat * 0.85, 5, 0.55) * 0.18, t)
        if fight or i % 4 in (1, 2):
            mix_in(section, note(stabs[i % 8] - (12 if fight else 0), 0.19, 10, 0.8) * 0.085, t)
    fade = min(final - round(start * SR), round(0.08 * SR))
    section[final-fade:final] *= np.linspace(1, 0, fade)
    track[:final] += section[:final]


lines, length = read_dialogue()
lookup = {line["id"]: line for line in lines}


def at(line_id, fraction=0):
    line = lookup[line_id]
    return line["start"] + fraction * (line["end"] - line["start"])


beats = {
    "hall_rewind": at("L02") - 0.12,
    "door_open": at("L03") - 0.07,
    "paper_down": at("L07", 0.63),
    "brad_sign": at("L10", 1) + 0.46,
    "chad_sign": at("L11", 1) + 0.46,
    "fusion": at("L11", 1) + 1.16,
    "contract_grab": at("L21", 1) + 0.09,
    "tear": at("L22", 0.38),
    "separate": at("L22", 0.89),
    "unplug": at("L25", 0.23),
}
voice, score, fx, ambience = [np.zeros(round(length * SR), np.float32) for _ in range(4)]
for line in lines:
    mix_in(voice, line["sound"], line["start"])

track_section(score, at("L02") + 0.05, beats["fusion"] - 0.36)
track_section(score, beats["fusion"] + 0.14, at("L18") - 0.08, fight=True)
track_section(score, at("L23") - 0.08, beats["unplug"])

mix_in(fx, thud() * 0.65 + sweep(0.26, 480, 160) * 0.13, 0.10)
mix_in(fx, sweep(0.40, 760, 1200) * 0.13 + noise(0.40, 350, 2300) * np.sin(np.pi * time(0.40) / 0.4) * 0.09,
       beats["hall_rewind"] - 0.26)
mix_in(fx, percussion(0.16, 300, 4500, 24) * 0.42, beats["door_open"] - 0.02)
mix_in(fx, percussion(0.23, 900, 7100, 12) * 0.24, beats["paper_down"])
for signing in ("brad_sign", "chad_sign"):
    for i in range(3):
        mix_in(fx, percussion(0.14, 550, 4000, 20) * 0.47, beats[signing] + i * 0.10)
mix_in(fx, sweep(0.65, 125, 900) * 0.24, beats["fusion"] - 0.58)
mix_in(fx, thud() * 1.22, beats["fusion"])
mix_in(fx, (sweep(0.91, 146, 38) * 0.29 + percussion(0.91, 125, 850, 3) * 0.37), beats["fusion"] + 0.06)
mix_in(fx, percussion(0.29, 1600, 8100, 8) * 0.76, beats["tear"])
for i, pitch in enumerate((88, 81, 74, 69, 62)):
    mix_in(fx, note(pitch, 0.48, 7, 0.9) * 0.24, beats["separate"] + i * 0.075)
mix_in(fx, percussion(0.08, 800, 4700, 35) * 0.52, beats["unplug"])
hum_length = beats["unplug"] - at("L03")
tt = time(hum_length)
hum = (np.sin(tt * 2 * np.pi * 60) + 0.18 * np.sin(tt * 2 * np.pi * 120)) * 0.012
hum *= np.minimum(1, tt * 20) * np.minimum(1, (tt[-1] - tt) * 100)
mix_in(ambience, hum, at("L03"))

level = lambda y: np.sqrt(np.mean(y[np.abs(y) > 0.0001] ** 2))
voice_power = level(voice)
score *= voice_power / level(score) * 10 ** (-18 / 20)
fx *= voice_power / level(fx) * 10 ** (-10 / 20)
mix = voice + score + fx + ambience
mix *= (10 ** (-2 / 20)) / np.max(np.abs(mix))
sf.write(AUD / "EP04-mix.wav", mix, SR, subtype="PCM_16")
payload = {
    "duration": round(length, 3),
    "lines": [{k: v for k, v in line.items() if k != "sound"} for line in lines],
    "beats": {k: round(v, 3) for k, v in beats.items()},
}
(AUD / "timeline.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
print(f"EP04 mix {length:.2f} s, {len(lines)} lines")
