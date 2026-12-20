"""EP03 audio: lines + beats -> Audio/EP03/EP03-mix.wav + timeline.json.
Music: tense alarm synth (lobby) -> boss-battle theme from the sparks -> dead stop on the Dean -> soft beat for the button."""
import json, os, glob
import numpy as np
import soundfile as sf

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
AUD = os.path.join(HERE, '..', 'Audio', 'EP03')
rng = np.random.default_rng(31)
GAP = 0.06
AFTER = {'L01': 0.55, 'L03': 0.12, 'L05': 0.15, 'L07': 1.25, 'L09': 0.12, 'L10': 0.2, 'L13': 0.12, 'L16': 0.1,
         'L17': 1.5, 'L18': 0.35, 'L20': 0.45}

order = lambda f: (int(''.join(c for c in os.path.basename(f).split('_')[0][1:] if c.isdigit())), os.path.basename(f))
files = sorted(glob.glob(os.path.join(AUD, 'L*.wav')), key=order)
lines, t = [], 0.3
for f in files:
    lid = os.path.basename(f).split('_')[0]
    y, sr = sf.read(f, dtype='float32'); assert sr == SR
    lines.append({'id': lid, 'file': os.path.basename(f), 'start': round(t, 3), 'end': round(t + len(y) / SR, 3), 'y': y})
    t += len(y) / SR + AFTER.get(lid, GAP)
total = t + 1.0
N = int(total * SR)
voice = np.zeros(N, np.float32)
for l in lines:
    a = int(l['start'] * SR); voice[a:a + len(l['y'])] += l['y']
T = {l['id']: l for l in lines}

def place(buf, sig, at):
    a = int(at * SR); b = min(len(buf), a + len(sig))
    if b > a: buf[a:b] += sig[:b - a]
def env(n, a=0.005, r=0.2):
    e = np.ones(n, np.float32); na, nr = max(1, int(a * SR)), max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def tone(f, d, kind='sine', decay=3.0):
    n = int(d * SR); tt = np.arange(n) / SR
    if kind == 'saw':
        s = 2 * ((tt * f) % 1) - 1
    elif kind == 'square':
        s = np.sign(np.sin(2 * np.pi * f * tt))
    else:
        s = np.sin(2 * np.pi * f * tt)
    return (s * np.exp(-tt * decay)).astype(np.float32)
def kick(a=0.8):
    n = int(0.25 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * (48 + 110 * np.exp(-tt * 32)) * tt) * np.exp(-tt * 13) * a).astype(np.float32)
def snare(a=0.35):
    n = int(0.18 * SR); tt = np.arange(n) / SR
    return ((rng.standard_normal(n) * 0.6 + np.sin(2 * np.pi * 200 * tt)) * np.exp(-tt * 20) * a).astype(np.float32)
def hat(a=0.07, d=0.05):
    n = int(d * SR); return (rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 90) * a).astype(np.float32)

music = np.zeros(N, np.float32)
def funk(a, b):
    bpm = 104; bt = 60 / bpm; x = a; bar = 0
    bass = [38, 38, 41, 43, 38, 36, 38, 45]
    chords = [[62, 65, 69, 72], [67, 71, 74, 77]]
    while x < b:
        for k in range(4):
            q = x + k * bt
            if q >= b: break
            place(music, kick() if k in (0, 2) else snare(), q)
            place(music, hat(), q + bt / 2); place(music, hat(0.04), q + bt * 0.75)
        for i, m in enumerate(bass):
            q = x + i * bt / 2 + (0.05 if i % 2 else 0)
            if q < b: place(music, tone(hz(m), bt * 0.45, 'square', 9) * 0.22, q)
        ch = chords[bar % 2]
        for st in (bt * 1.5, bt * 3.5):
            if x + st < b:
                place(music, sum(tone(hz(m), 0.18, 'saw', 14) for m in ch) * 0.05, x + st)
        x += 4 * bt; bar += 1
    bi = int(b * SR); music[max(0, bi - 2400):bi] *= np.linspace(1, 0, min(2400, bi))
    music[bi:bi + int(2 * SR)] = 0
def industrial(a, b):
    bpm = 128; bt = 60 / bpm; x = a; bar = 0
    while x < b:
        for k in range(4):
            q = x + k * bt
            if q >= b: break
            place(music, kick(1.0), q)
            for h in range(4):
                place(music, hat(0.09, 0.03), q + h * bt / 4)
            if k % 2: place(music, snare(0.5), q)
        root = [33, 33, 36, 31][bar % 4]
        for i in range(8):
            q = x + i * bt / 2
            if q < b:
                s = tone(hz(root + (12 if i % 4 == 3 else 0)), bt * 0.48, 'saw', 4)
                place(music, np.tanh(s * 3) * 0.16, q)
        if bar % 2 == 0 and x < b:  # metallic hit
            n = int(0.5 * SR); tt = np.arange(n) / SR
            met = sum(np.sin(2 * np.pi * f * tt) for f in (523, 811, 1307, 1663)) * np.exp(-tt * 6)
            place(music, (met * 0.05).astype(np.float32), x)
        x += 4 * bt; bar += 1
    bi = int(b * SR); music[bi:bi + int(0.05 * SR)] *= 0

def alarm_synth(a, b):   # low pulsing synth, 2 a.m. tension
    bpm = 90; bt = 60 / bpm; x = a; k = 0
    while x < b:
        place(music, tone(hz(38), bt * 0.9, 'saw', 3) * 0.12, x)
        if k % 2: place(music, tone(hz(62 + (k % 4)), bt * 0.4, 'sine', 6) * 0.08, x + bt / 2)
        place(music, hat(0.03), x + bt / 2)
        x += bt; k += 1
    bi = int(b * SR); music[max(0, bi - 2400):bi] *= np.linspace(1, 0, min(2400, bi)); music[bi:] *= 0
def boss_theme(a, b):    # driving 4-on-the-floor + minor arpeggios + power stabs
    bpm = 150; bt = 60 / bpm; x = a; bar = 0
    roots = [45, 45, 41, 43]
    while x < b:
        r = roots[bar % 4]
        for k in range(4):
            q = x + k * bt
            if q >= b: break
            place(music, kick(1.0), q)
            if k % 2: place(music, snare(0.55), q)
            place(music, hat(0.08, 0.03), q + bt / 2)
        for i in range(8):
            q = x + i * bt / 2
            if q < b:
                m = r + [0, 3, 7, 12, 7, 3, 0, 3][i] + 12
                place(music, np.tanh(tone(hz(m), bt * 0.45, 'square', 7) * 2) * 0.09, q)
                place(music, np.tanh(tone(hz(r - 12), bt * 0.45, 'saw', 5) * 3) * 0.14, q)
        x += 4 * bt; bar += 1
    bi = int(b * SR); music[bi:bi + int(0.05 * SR)] *= 0

alarm_synth(0.0, T['L07']['end'] + 0.1)
boss_theme(T['L07']['end'] + 0.5, T['L19']['start'] - 0.05)       # cuts dead as the Dean bursts in
funk(T['L21']['start'] - 0.1, total)

sfx = np.zeros(N, np.float32)
def noise_burst(d, decay, a, lp=None):
    n = int(d * SR); s = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * decay) * a
    return s.astype(np.float32)
def chains():
    out = np.zeros(int(0.7 * SR), np.float32)
    for k in range(9):
        at = int(rng.uniform(0, 0.45) * SR); n = int(0.12 * SR); tt = np.arange(n) / SR
        c = sum(np.sin(2 * np.pi * f * tt) for f in rng.uniform(900, 3200, 3)) * np.exp(-tt * 40) * 0.25
        out[at:at + n] += c[:len(out) - at].astype(np.float32)
    out[:int(0.15 * SR)] += kick(0.9)[:int(0.15 * SR)]
    return out
def ding():
    n = int(1.6 * SR); tt = np.arange(n) / SR
    s = (np.sin(2 * np.pi * 2093 * tt) + 0.5 * np.sin(2 * np.pi * 4186 * tt)) * np.exp(-tt * 2.5) * 0.5
    w = np.sin(2 * np.pi * np.cumsum(60 + 400 * np.exp(-tt * 2)) / SR) * np.exp(-tt * 1.5) * 0.8   # bass warp
    return (s + w).astype(np.float32)
def chitter(d=0.25):
    n = int(d * SR); tt = np.arange(n) / SR
    f = rng.uniform(2200, 3800)
    s = np.sin(2 * np.pi * f * tt + 6 * np.sin(2 * np.pi * 37 * tt)) * (np.sin(2 * np.pi * 26 * tt) > 0) * env(n, 0.01, 0.08)
    return (s * 0.12).astype(np.float32)
def thump():
    return (kick(0.7)[:int(0.2 * SR)] + noise_burst(0.2, 30, 0.2)).astype(np.float32)
def whoosh():
    n = int(0.35 * SR); tt = np.arange(n) / SR
    return (rng.standard_normal(n) * np.sin(np.pi * tt / tt[-1]) ** 2 * 0.25).astype(np.float32)
def smash():
    s = noise_burst(1.6, 4, 0.9)
    for k in range(30):
        at = int(rng.uniform(0, 1.2) * SR); n = int(0.08 * SR); tt = np.arange(n) / SR
        g = sum(np.sin(2 * np.pi * f * tt) for f in rng.uniform(2500, 7000, 2)) * np.exp(-tt * 60) * 0.3
        s[at:at + n] += g[:len(s) - at]
    s[:int(0.25 * SR)] += kick(1.0)[:int(0.25 * SR)] * 1.4
    return s.astype(np.float32)
def crunch():
    return noise_burst(0.25, 25, 0.35)

def klaxon(d=1.2):
    n = int(d * SR); tt = np.arange(n) / SR
    return (np.sign(np.sin(2 * np.pi * (520 + 180 * (np.sin(2 * np.pi * 2.2 * tt) > 0)) * tt)) * 0.22 * env(n, 0.01, 0.1)).astype(np.float32)
def buzz(d=0.5):
    n = int(d * SR); tt = np.arange(n) / SR
    return (np.sign(np.sin(2 * np.pi * 110 * tt)) * 0.25 * env(n, 0.005, 0.05)).astype(np.float32)
def roar(d=2.2):
    n = int(d * SR); tt = np.arange(n) / SR
    s = rng.standard_normal(n) * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * tt)) * 0.5
    s += np.sin(2 * np.pi * np.cumsum(70 + 40 * np.sin(2 * np.pi * 1.5 * tt)) / SR) * 0.8
    return (s * env(n, 0.15, 0.6)).astype(np.float32)
def burst():   # CO2 hiss + foam boom
    s = noise_burst(1.8, 2.5, 0.6)
    k_ = kick(1.0); s[:len(k_)] += k_ * 1.6
    return s
place(sfx, buzz(), T['L07']['end'] + 0.1)
for k in range(3):
    place(sfx, klaxon(), T['L07']['end'] + 0.35 + k * 1.3)
place(sfx, roar(), T['L08']['start'] + 1.0)
place(sfx, roar(1.4) * 0.6, T['L12']['start'] + 0.2)
place(sfx, whoosh(), T['L14']['start'] + 0.5)
place(sfx, thump(), T['L17']['end'] + 0.25)                 # extinguisher torn off the bracket
place(sfx, smash()[:int(0.5 * SR)] * 0.6, T['L17']['end'] + 0.9)   # metal clang on the boss
place(sfx, burst(), T['L17']['end'] + 0.95)
place(sfx, thump() * 1.4, T['L19']['start'] - 0.02)         # door slammed open

db = lambda x: 10 ** (x / 20)
rms = lambda x: float(np.sqrt(np.mean(x[np.abs(x) > 1e-4] ** 2))) if np.any(np.abs(x) > 1e-4) else 1
vr = rms(voice)
music *= vr * db(-17) / rms(music)
sfx *= vr * db(-8) / rms(sfx)
vol = np.convolve(np.abs(voice), np.ones(int(0.15 * SR)) / int(0.15 * SR), 'same')
duck = 1 - 0.35 * np.clip(vol / (vr + 1e-9), 0, 1)
mix = voice + music * duck + sfx
mix *= db(-1.5) / max(1e-9, np.max(np.abs(mix)))
sf.write(os.path.join(AUD, 'EP03-mix.wav'), mix, SR)
json.dump({'duration': round(total, 3), 'lines': [{k: v for k, v in l.items() if k != 'y'} for l in lines],
           'beats': {'sparks': round(T['L07']['end'] + 0.1, 3), 'grab': round(T['L17']['end'] + 0.25, 3),
                     'throw': round(T['L17']['end'] + 0.75, 3), 'hit': round(T['L17']['end'] + 0.95, 3),
                     'dean': round(T['L19']['start'] - 0.02, 3)}},
          open(os.path.join(AUD, 'timeline.json'), 'w'), indent=1)
print(f'mix {total:.2f}s, {len(lines)} lines')
