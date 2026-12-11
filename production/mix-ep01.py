"""EP01 audio: places the voiced lines on a timeline with the story beats, adds synthesized music + SFX,
and writes Audio/EP01/EP01-mix.wav plus Audio/EP01/timeline.json (line start/end times for the edit).

Run with the voice-lab venv:  python mix-ep01.py
"""
import json, os, glob
import numpy as np
import soundfile as sf

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
AUD = os.path.join(HERE, '..', 'Audio', 'EP01')
rng = np.random.default_rng(7)

# extra beat (seconds of no voice) AFTER each line, default GAP
GAP = 0.06
AFTER = {'L01': 0.35, 'L02': 0.05, 'L05': 0.1, 'L07': 1.0, 'L09': 0.25, 'L12': 0.1,
         'L17a': 0.25, 'L18': 0.6, 'L21': 0.4}

files = sorted(glob.glob(os.path.join(AUD, 'L*.wav')))
lines = []
t = 0.35
for f in files:
    lid = os.path.basename(f).split('_')[0]
    y, sr = sf.read(f, dtype='float32')
    assert sr == SR
    lines.append({'id': lid, 'file': os.path.basename(f), 'start': round(t, 3), 'end': round(t + len(y) / SR, 3), 'y': y})
    t += len(y) / SR + AFTER.get(lid, GAP)
total = t + 1.0
N = int(total * SR)
voice = np.zeros(N, np.float32)
for l in lines:
    a = int(l['start'] * SR); voice[a:a + len(l['y'])] += l['y']
T = {l['id']: l for l in lines}

def env(n, a=0.005, r=0.2):
    e = np.ones(n, np.float32); na = max(1, int(a * SR)); nr = max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e

def place(buf, sig, at):
    a = int(at * SR); b = min(len(buf), a + len(sig)); buf[a:b] += sig[:b - a]

# ---------------- music ----------------
music = np.zeros(N, np.float32)
bpm = 102; beat = 60 / bpm
chords = [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65]]  # Cmaj7 Am7 Fmaj7 G7 (bright)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

def keys(freqs, dur):
    n = int(dur * SR); tt = np.arange(n) / SR; s = np.zeros(n, np.float32)
    for f in freqs:
        s += (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt) * np.exp(-tt * 3)) * np.exp(-tt * 1.1)
    return s * 0.12

def kick():
    n = int(0.25 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * (50 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14)).astype(np.float32) * 0.7

def hat():
    n = int(0.05 * SR); return (rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 90)).astype(np.float32) * 0.08

def snare():
    n = int(0.18 * SR); tt = np.arange(n) / SR
    return ((rng.standard_normal(n) * 0.5 + np.sin(2 * np.pi * 190 * tt)) * np.exp(-tt * 22)).astype(np.float32) * 0.3

def chill(a, b):
    """lofi bed from a to b seconds"""
    bar = 4 * beat; x = a; i = 0
    while x < b:
        place(music, keys([hz(m) for m in chords[i % 4]], bar + 0.5), x)
        place(music, keys([hz(chords[i % 4][0] - 12)], bar) * 1.4, x)
        for k in range(4):
            bt = x + k * beat
            if bt >= b: break
            place(music, kick() if k % 2 == 0 else snare(), bt)
            place(music, hat(), bt + beat / 2)
        x += bar; i += 1
    fade = int(0.4 * SR); bi = int(b * SR); music[max(0, bi - fade):bi] *= np.linspace(1, 0, min(fade, bi))
    music[bi:bi + int(4.5 * SR)] = 0

def eerie(a, b):
    n = int((b - a) * SR); tt = np.arange(n) / SR
    lfo = 0.5 + 0.5 * np.sin(2 * np.pi * 0.25 * tt)
    s = (np.sin(2 * np.pi * 55 * tt) + 0.6 * np.sin(2 * np.pi * 55.7 * tt) + 0.35 * np.sin(2 * np.pi * 220 * tt + 3 * np.sin(2 * np.pi * 0.5 * tt)) * lfo
         + 0.2 * np.sin(2 * np.pi * 329.6 * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.13 * tt)))
    place(music, (s * env(n, 0.8, 0.15) * 0.22).astype(np.float32), a)

chill(0.0, T['L07']['end'] + 0.1)                  # room + hallway setup
eerie(T['L07']['end'] + 0.35, T['L17a']['end'] + 0.3)  # portal is open, through Wayne's lore
# dead silence on "I said no!", then the beat comes back for the snap-back
chill(T['L19']['start'], total)
# cold open: eerie hum under L01, cut on the rewind
eerie(0.0, T['L01']['end'] + 0.25)
music[:int((T['L01']['end'] + 0.25) * SR)] *= 1.0

# ---------------- sfx ----------------
sfx = np.zeros(N, np.float32)
def whoosh_rewind(d=0.6):
    n = int(d * SR); tt = np.arange(n) / SR
    f = 2000 * np.exp(-tt * 4) + 200
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + rng.standard_normal(n) * 0.25 * np.linspace(1, 0, n)
    return (s * env(n, 0.02, 0.2)).astype(np.float32) * 0.6
def buzz(d=0.9):
    n = int(d * SR); tt = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * 150 * tt)) * (np.sin(2 * np.pi * 6 * tt) > -0.2)
    return (s * 0.08 * env(n, 0.01, 0.05)).astype(np.float32)
def zap():
    n = int(0.55 * SR); tt = np.arange(n) / SR
    f = 3500 * np.exp(-tt * 9) + 300
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 40 * tt))) + rng.standard_normal(n) * 0.2
    return (s * env(n, 0.003, 0.2) * 0.45).astype(np.float32)
def drop():
    n = int(1.6 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * (35 + 120 * np.exp(-tt * 3)) * tt) * np.exp(-tt * 1.6) * 0.9).astype(np.float32)
def crunch():
    n = int(1.1 * SR); tt = np.arange(n) / SR
    s = rng.standard_normal(n) * np.exp(-tt * 6) * 0.7
    for k in range(14):  # rubble bits
        at = int(rng.uniform(0.1, 0.9) * SR); m = int(0.04 * SR)
        s[at:at + m] += rng.standard_normal(min(m, n - at)) * 0.5 * np.exp(-np.arange(min(m, n - at)) / SR * 80)
    s += np.sin(2 * np.pi * 60 * tt) * np.exp(-tt * 10) * 0.8
    return s.astype(np.float32) * 0.8
def ching():
    n = int(0.9 * SR); tt = np.arange(n) / SR; s = np.zeros(n)
    for at, f in [(0, 2093), (0.09, 2637), (0.09, 3136)]:
        k = int(at * SR); u = tt[:n - k]
        s[k:] += np.sin(2 * np.pi * f * u) * np.exp(-u * 5)
    s[:int(0.05 * SR)] += rng.standard_normal(int(0.05 * SR)) * 0.4
    return (s * 0.22).astype(np.float32)
def hum_sting():
    n = int(1.4 * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * 110 * tt) + 0.5 * np.sin(2 * np.pi * 165.5 * tt) + 0.3 * np.sin(2 * np.pi * 440 * tt) * np.sin(2 * np.pi * 3 * tt)
    return (s * env(n, 0.3, 0.6) * 0.25).astype(np.float32)

place(sfx, whoosh_rewind(), T['L01']['end'] + 0.08)
place(sfx, buzz(), T['L02']['start'] + 3.2)
place(sfx, zap(), T['L07']['end'] + 0.15)
place(sfx, drop(), T['L07']['end'] + 0.6)
place(sfx, crunch(), T['L18']['end'] - 0.05)
place(sfx, ching(), T['L21']['end'] + 0.1)
place(sfx, hum_sting(), T['L22']['end'] - 0.6)

def db(x): return 10 ** (x / 20)
def rms(x): return float(np.sqrt(np.mean(x[np.abs(x) > 1e-4] ** 2))) if np.any(np.abs(x) > 1e-4) else 1
vr = rms(voice)
music *= vr * db(-17) / rms(music)
sfx *= vr * db(-8) / rms(sfx)
# duck music under voice a little more
vol = np.convolve(np.abs(voice), np.ones(int(0.15 * SR)) / int(0.15 * SR), 'same')
duck = 1 - 0.35 * np.clip(vol / (vr + 1e-9), 0, 1)
mix = voice + music * duck + sfx
mix *= db(-1.5) / max(1e-9, np.max(np.abs(mix)))
sf.write(os.path.join(AUD, 'EP01-mix.wav'), mix, SR)
sf.write(os.path.join(AUD, 'EP01-music.wav'), music * duck, SR)
sf.write(os.path.join(AUD, 'EP01-sfx.wav'), sfx, SR)
json.dump({'duration': round(total, 3), 'lines': [{k: v for k, v in l.items() if k != 'y'} for l in lines]},
          open(os.path.join(AUD, 'timeline.json'), 'w'), indent=1)
print(f'mix {total:.2f}s, {len(lines)} lines -> EP01-mix.wav')
