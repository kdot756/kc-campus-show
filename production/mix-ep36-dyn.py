"""EP36 (2026-12-13): give the mix more loudness range (target LRA >= 3), same method as mix-ep35-dyn.py: dialogue = mix - bed;
calm talk sections sit lower, chase/roof stunt sections stay full with the music/SFX bed lifted.
Writes Audio/EP36/EP36-mix-dyn.wav; the original mix is untouched."""
import json, sys, numpy as np
from scipy.signal import fftconvolve
from pathlib import Path
from scipy.io import wavfile

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]; AUD = ROOT / 'Audio/EP36'
rate, mix = wavfile.read(AUD / 'EP36-mix.wav'); _, bed = wavfile.read(AUD / 'EP36-bed.wav')
mix = mix.astype(np.float64) / 32768; bed = bed.astype(np.float64) / 32768
n = min(len(mix), len(bed)); mix, bed = mix[:n], bed[:n]
dia = mix - bed
F = lambda f: int((f - 1) / 30 * rate)
db = lambda d: 10 ** (d / 20)
# (first frame, all-gain dB, extra bed dB)
# section starts follow EP36 timeline.json: growth L02c, drywall launch L03b, uppercut/orbit L04-L04c, fridge L05c, collar L06, re-rage chase L09a get the stunt lift
P = json.loads((AUD / 'timeline.json').read_text(encoding='utf-8')); L = {r['id']: r['f0'] for r in P['lines']}
S = [(1, 0, 2), (L['L02a'], -3, 0), (L['L02c'], 0, 3), (L['L03a'], -3, 0), (L['L03b'], 0, 3.5), (L['L03c'], -1.5, 1),
     (L['L04'], 0, 3.5), (L['L05a'], -3, 0), (L['L05c'], 0, 3.5), (L['L05d'], -1.5, 1), (L['L06'], 0, 2.5),
     (L['L06c'], -4.5, 0), (L['L07'], -3, 0), (L['L08b'], 0, 2.5), (L['L09a'], 0, 3.5), (L['L09c'], 0, 2)]
ga = np.zeros(n); gb = np.zeros(n)
for i, (f, a, b) in enumerate(S):
    s = F(f); e = F(S[i + 1][0]) if i + 1 < len(S) else n
    ga[s:e] = a; gb[s:e] = b
k = int(.35 * rate); win = np.hanning(2 * k + 1); win /= win.sum()  # ~0.35 s crossfades between sections
ga = fftconvolve(np.pad(ga, k, mode='edge'), win, 'valid'); gb = fftconvolve(np.pad(gb, k, mode='edge'), win, 'valid')
out = (dia + bed * db(gb)) * db(ga)
out *= .93 / max(1e-6, np.abs(out).max())
wavfile.write(AUD / 'EP36-mix-dyn.wav', rate, (out * 32767).astype(np.int16))
print('wrote', AUD / 'EP36-mix-dyn.wav', 'sections', S)
