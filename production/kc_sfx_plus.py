"""Richer procedural SFX + ambience beds for EP34-36 (Kendal 2026-12-10: 'sound effects 100x better').
No sample library ships with the kit and nothing is paid/generated: every sound is synthesized here, layered
(transient + body + tail), with seeded randomness so a re-mix is identical. 48 kHz mono float32."""
import numpy as np
from scipy.signal import butter, sosfilt

RATE = 48000
_r = np.random.default_rng(1234)


def _t(d): return np.arange(int(d * RATE)) / RATE
def _bp(x, lo, hi, order=2):
    lo = max(20, lo); hi = min(RATE / 2 - 100, hi)
    return sosfilt(butter(order, [lo, hi], 'bandpass', fs=RATE, output='sos'), x).astype(np.float32)
def _lp(x, f, order=2): return sosfilt(butter(order, min(f, RATE / 2 - 100), 'lowpass', fs=RATE, output='sos'), x).astype(np.float32)
def _hp(x, f, order=2): return sosfilt(butter(order, max(20, f), 'highpass', fs=RATE, output='sos'), x).astype(np.float32)
def _n(d, seed=None):
    g = np.random.default_rng(seed) if seed is not None else _r
    return g.standard_normal(int(d * RATE)).astype(np.float32)
def _norm(x, peak=.9):
    m = float(np.abs(x).max()) or 1.; return (x * (peak / m)).astype(np.float32)
def _env(n, a, r):  # attack/release in seconds, exponential tail
    t = np.arange(n) / RATE; e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / max(r, 1e-4)); return e.astype(np.float32)
def _add(*parts):
    n = max(len(p) for p in parts); o = np.zeros(n, np.float32)
    for p in parts: o[:len(p)] += p
    return o
def _room(x, amt=.25, size=.06):  # cheap early-reflection room so hits sit in a space
    o = x.copy()
    for i, (dl, g) in enumerate(((size, .5), (size * 1.7, .35), (size * 2.9, .22), (size * 4.3, .12))):
        k = int(dl * RATE); o = _add(o, np.concatenate([np.zeros(k, np.float32), x * g * amt]))
    return o


def whoosh(d=.42, lo=250, hi=3200, seed=None):
    """Swing/throw/jump: band-passed air that sweeps up then away, swelling and fading (doppler-ish)."""
    n = int(d * RATE); t = np.linspace(0, 1, n); x = _n(d, seed)
    out = np.zeros(n, np.float32); seg = 8
    for i in range(seg):  # piecewise sweep
        a, b = i * n // seg, (i + 1) * n // seg; u = (i + .5) / seg
        c = lo * (hi / lo) ** (np.sin(np.pi * u) ** .8); out[a:b] = _bp(x, c * .6, c * 1.6)[a:b]
    env = np.sin(np.pi * t) ** 1.6 * (1 - .4 * t)
    return _norm(out * env, .8)


def impact(heavy=1.0, seed=None):
    """Punch/land/slam: click transient + pitched-down body thump + noise crunch + short room."""
    d = .55 + .35 * heavy; t = _t(d)
    click = _hp(_n(.012, seed), 2500) * np.linspace(1, 0, int(.012 * RATE))
    f = 95 * heavy ** -.2 * np.exp(-t * 9) + 42; body = np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-t * (7 / heavy))
    crunch = _bp(_n(d, seed), 120, 2400) * np.exp(-t * 18)
    return _norm(_room(_add(click * .9, body * 1.0, crunch * .55), .3), .95)


def crash(seed=None):
    """Wall/fridge/cart smash: heavy impact + debris rattles + glass/metal ting tail."""
    d = 1.4; t = _t(d); g = np.random.default_rng(seed)
    deb = np.zeros(len(t), np.float32)
    for k in range(26):
        s = int(g.uniform(.03, 1.0) * RATE); L = int(g.uniform(.01, .05) * RATE)
        if s + L < len(deb): deb[s:s + L] += _bp(g.standard_normal(L).astype(np.float32), 600, 6000) * g.uniform(.2, .7) * np.exp(-np.arange(L) / (L / 3))
    ting = sum(np.sin(2 * np.pi * fq * t) * np.exp(-t * g.uniform(3, 6)) * .12 for fq in g.uniform(2400, 6200, 4))
    return _norm(_add(impact(1.6, seed), deb * np.exp(-t * 2.2), ting.astype(np.float32)), .95)


def footstep(hard=False, seed=None):
    d = .14; t = _t(d); x = _n(d, seed)
    heel = _bp(x, 90, 900 if not hard else 2500) * np.exp(-t * 55)
    scuff = _bp(x, 1500, 5000) * np.exp(-t * 30) * .25
    return _norm(_add(heel, scuff), .55)


def riser(d=1.6, seed=None):
    """Reveal build-up: rising filtered noise + rising tone, cut sharp at the end."""
    t = _t(d); u = t / d; x = _n(d, seed)
    n = len(t); out = np.zeros(n, np.float32)
    for i in range(10):
        a, b = i * n // 10, (i + 1) * n // 10; c = 300 * (12 ** ((i + .5) / 10)); out[a:b] = _bp(x, c * .7, c * 1.5)[a:b]
    tone = np.sin(2 * np.pi * np.cumsum(180 * 4 ** u) / RATE) * .35
    return _norm((out * .8 + tone) * u ** 1.8, .7)


def hit(seed=None):
    """Reveal stinger: big impact + bright major chord shimmer."""
    d = 1.6; t = _t(d)
    chord = sum(np.sin(2 * np.pi * fq * t) for fq in (523.25, 659.25, 783.99, 1046.5)) * np.exp(-t * 2.4) * .18
    return _norm(_add(impact(1.8, seed), _room(chord.astype(np.float32), .4, .09)), .95)


def zap(seed=None):
    t = _t(.5); f = 1800 * np.exp(-t * 6) + 200
    buzz = np.sign(np.sin(2 * np.pi * np.cumsum(f) / RATE)) * np.exp(-t * 6) * .4
    return _norm(_add(_lp(buzz.astype(np.float32), 6000), _hp(_n(.5, seed), 3000) * np.exp(-t * 10) * .5), .8)


def door(seed=None):
    t = _t(.6); creak = np.sin(2 * np.pi * np.cumsum(300 + 120 * np.sin(t * 9)) / RATE) * np.exp(-t * 4) * .15
    return _norm(_add(creak.astype(np.float32), impact(.6, seed) * .6), .7)


# ---------------------------------------------------------------- ambience beds (full-length, looped noise)
def _slow(n, rate_hz, seed):
    g = np.random.default_rng(seed); k = max(2, int(n / RATE * rate_hz) + 2)
    return np.interp(np.arange(n), np.linspace(0, n, k), g.uniform(0, 1, k)).astype(np.float32)


def room_tone(n, seed=5): return _lp(_n(n / RATE, seed), 380) * .08 + _bp(_n(n / RATE, seed + 1), 2000, 6000) * .004


def crowd(n, seed=6):
    """Distant students/murmur: several band-limited 'voices' with syllable-rate amplitude wobble."""
    out = np.zeros(n, np.float32)
    for v in range(7):
        x = _bp(_n(n / RATE, seed + v), 250 + 60 * v, 1100 + 120 * v)
        out += x * (_slow(n, 4 + v * .7, seed + 10 + v) ** 2) * .5
    return _lp(out, 2600) * .35


def street(n, seed=7):
    """Outdoor bed: low traffic rumble + wind + an occasional car pass-by."""
    g = np.random.default_rng(seed)
    out = _lp(_n(n / RATE, seed), 160) * .25 + _bp(_n(n / RATE, seed + 1), 400, 1600) * _slow(n, .3, seed + 2) * .05
    for _ in range(int(n / RATE / 7)):
        s = int(g.uniform(0, n / RATE - 3) * RATE); car = whoosh(2.6, 120, 900, int(g.integers(1e6))) * .25
        out[s:s + len(car)] += car[:len(out) - s]
    return out


def night_wind(n, seed=8):
    return _bp(_n(n / RATE, seed), 200, 1200) * (.3 + .7 * _slow(n, .25, seed + 1)) * .12 + _lp(_n(n / RATE, seed + 2), 120) * .08


def bed(n, layers):
    """layers: list of (start_s, end_s, fn, gain); crossfades .5 s at each edge."""
    out = np.zeros(n, np.float32); fade = int(.5 * RATE)
    for a, b, fn, gn in layers:
        A, Bn = int(a * RATE), min(n, int(b * RATE))
        if Bn <= A: continue
        x = fn(Bn - A) * gn; e = np.ones(Bn - A, np.float32)
        f = min(fade, (Bn - A) // 2); e[:f] = np.linspace(0, 1, f); e[-f:] = np.linspace(1, 0, f)
        out[A:Bn] += x * e
    return out
