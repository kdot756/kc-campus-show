"""EP35: give the approved mix more loudness range (target LRA >= 3) without re-mixing (soundfile missing on the laptop).
dialogue = mix - bed (same gain in kc_mix_v21.write). Per-section gains: calm talk sections sit lower, stunt sections
stay full and their music/SFX bed is lifted. Writes Audio/EP35/EP35-mix-dyn.wav; the original mix is untouched."""
import json, sys, numpy as np
from scipy.signal import fftconvolve
from pathlib import Path
from scipy.io import wavfile

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]; AUD = ROOT / 'Audio/EP35'
rate, mix = wavfile.read(AUD / 'EP35-mix.wav'); _, bed = wavfile.read(AUD / 'EP35-bed.wav')
mix = mix.astype(np.float64) / 32768; bed = bed.astype(np.float64) / 32768
n = min(len(mix), len(bed)); mix, bed = mix[:n], bed[:n]
dia = mix - bed
F = lambda f: int((f - 1) / 30 * rate)
db = lambda d: 10 ** (d / 20)
# (first frame, all-gain dB, extra bed dB)
# section starts follow timeline.json (story fix 2026-12-11 retimed the episode; the Golem's wake-up L05b gets the stunt lift)
P = json.loads((AUD / 'timeline.json').read_text(encoding='utf-8')); L = {r['id']: r['f0'] for r in P['lines']}
S = [(1, 0, 2), (L['L02'], -4.5, 0), (L['L04a'], -3, 0), (L['L05'], -1.5, 1), (L['L05b'], 0, 3.5), (L['L07'], -3, 0),
     (P['beats']['SMASH'], 0, 3.5), (L['L09a'], -4.5, 0), (L['L10b'], 0, 2)]
ga = np.zeros(n); gb = np.zeros(n)
for i, (f, a, b) in enumerate(S):
    s = F(f); e = F(S[i + 1][0]) if i + 1 < len(S) else n
    ga[s:e] = a; gb[s:e] = b
k = int(.35 * rate); win = np.hanning(2 * k + 1); win /= win.sum()  # ~0.35 s crossfades between sections
ga = fftconvolve(np.pad(ga, k, mode='edge'), win, 'valid'); gb = fftconvolve(np.pad(gb, k, mode='edge'), win, 'valid')
out = (dia + bed * db(gb)) * db(ga)
out *= .93 / max(1e-6, np.abs(out).max())
wavfile.write(AUD / 'EP35-mix-dyn.wav', rate, (out * 32767).astype(np.int16))
print('wrote', AUD / 'EP35-mix-dyn.wav', 'sections', S)
