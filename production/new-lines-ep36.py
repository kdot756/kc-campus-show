"""EP36 Michael re-take (2026-12-13, Kendal: Michael's voice is the inconsistent one).
New ElevenLabs connector takes (stock Adam pNInz6obpgDQGcFmaJgB, eleven_v3, 2 takes per line, flow ZPgUCXKQJyFq7sSELVb1)
in Audio/EP36/adam/new/<ID>_a|b.mp3. Processed with the cut-lines chain (asetrate pitch -> aresample 48k -> atempo -> highpass ->
compressor -> loudnorm -16), pitch factor = median pitch of Michael's APPROVED EP35 lines / the take's own median pitch,
clamped to sources.json min/max; tempo from sources.json (1.28). No EQ, no per-line re-pitching after processing.
Writes both candidates to adam/new/proc/ and reports pitch + length; choose.py-free: pick is done by hand into Audio/EP36/<ID>_Michael.wav."""
import json, subprocess
from pathlib import Path
import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[1]; AUD = ROOT / 'Audio/EP36'; NEW = AUD / 'adam/new'; OUT = NEW / 'proc'; OUT.mkdir(exist_ok=True)
RATE = 24000; PAD = round(.04 * RATE)
S = next(s for s in json.loads((AUD / 'sources.json').read_text(encoding='utf-8')) if s['who'] == 'Michael')

def load(path, rate=RATE):
    tmp = OUT / ('_' + path.stem + '.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(path), '-ac', '1', '-ar', str(rate), str(tmp)], check=True)
    r, x = wavfile.read(tmp); tmp.unlink(); return x.astype(np.float64) / 32768

def trim(x):
    loud = np.flatnonzero(np.abs(x) > .003)
    return x[max(0, loud[0] - PAD):min(len(x), loud[-1] + 1 + PAD)]

def f0s(x, sr):
    n = int(.04 * sr); hop = n // 2; out = []
    for i in range(0, len(x) - n, hop):
        f = x[i:i + n] * np.hanning(n)
        if np.sqrt(np.mean(f ** 2)) < .02: continue
        ac = np.correlate(f, f, 'full')[n - 1:]; lo, hi = int(sr / 500), int(sr / 60)
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > .35 * ac[0]: out.append(sr / k)
    return out

ref = []
for p in sorted((ROOT / 'Audio/EP35/locked').glob('*_Michael.wav')): ref += f0s(load(p), RATE)
F_REF = float(np.median(ref)); print(f'EP35 Michael reference {F_REF:.0f} Hz')
rep = {}
for mp3 in sorted(NEW.glob('L*_?.mp3')):
    raw = trim(load(mp3)); f_raw = float(np.median(f0s(raw, RATE)))
    p = min(S['maximum_pitch'], max(S['minimum_pitch'], F_REF / f_raw)); tempo = S['tempo']
    rawp = OUT / f'_{mp3.stem}_raw.wav'; wavfile.write(rawp, RATE, (raw * 32767).astype(np.int16))
    dst = OUT / f'{mp3.stem}.wav'
    filt = (f"asetrate={round(RATE * p)},aresample=48000,atempo={tempo / p:.4f},highpass=f=70,"
            "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-1.5:LRA=7")
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(rawp), '-af', filt, '-ar', '48000', '-ac', '1', str(dst)], check=True); rawp.unlink()
    out = load(dst); rep[mp3.stem] = dict(raw_hz=round(f_raw), pitch=round(p, 3), out_hz=round(float(np.median(f0s(out, RATE)))), secs=round(len(out) / RATE, 2))
    print(mp3.stem, rep[mp3.stem])
(OUT / 'report.json').write_text(json.dumps(dict(ref_hz=round(F_REF), takes=rep), indent=1), encoding='utf-8')
