"""EP35 story-fix lines (2026-12-11): process the 3 new ElevenLabs takes (Audio/EP35/adam/new/*.mp3) the way cut-lines.py does,
without its torch aligner (each take is already one line).

Pitch: cut-lines' "target_hz" sets the factor from the take's median pitch. The new takes are matched to the SAME character's
existing processed line (same estimator for both), so the new line sits where that character already sits. Fixed-pitch
characters (Golem) use their sources.json pitch. Then the identical filter chain: asetrate -> aresample 48 k -> atempo -> highpass ->
compressor -> loudnorm I=-16. Writes Audio/EP35/<ID>_<Who>.wav and adam/new/processed.json (pitch, tempo, word times scaled)."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parents[1]; AUD = ROOT / 'Audio/EP35'; NEW = AUD / 'adam/new'
RATE = 24000; PAD = round(.04 * RATE)
SRC = {s['who']: s for s in json.loads((AUD / 'sources.json').read_text(encoding='utf-8'))}
REF = {'Michael': 'L06b_Michael.wav', 'Mir': 'L08b_Mir.wav'}  # existing processed lines of the same characters


def load(path, rate=RATE):
    tmp = NEW / ('_' + path.stem + '.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(path), '-ac', '1', '-ar', str(rate), str(tmp)], check=True)
    r, x = wavfile.read(tmp); tmp.unlink()
    return x.astype(np.float64) / 32768


def trim(x):
    loud = np.flatnonzero(np.abs(x) > .003)
    return (x[max(0, loud[0] - PAD):min(len(x), loud[-1] + 1 + PAD)], max(0, loud[0] - PAD)) if len(loud) else (x[:0], 0)


def median_f0(x, sr):
    """Autocorrelation pitch per 40 ms voiced frame (60-500 Hz), median over frames."""
    n = int(.04 * sr); hop = n // 2; out = []
    for i in range(0, len(x) - n, hop):
        f = x[i:i + n] * np.hanning(n)
        if np.sqrt(np.mean(f ** 2)) < .02: continue
        ac = np.correlate(f, f, 'full')[n - 1:]
        lo, hi = int(sr / 500), int(sr / 60)
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > .35 * ac[0]: out.append(sr / k)
    return float(np.median(out)) if out else float('nan')


takes = json.loads((NEW / 'takes.json').read_text(encoding='utf-8')); done = {}
for lid, t in takes.items():
    if not lid.startswith('L'): continue
    who = t['who']; s = SRC[who]; tempo = s.get('tempo', 1.0)
    raw, start = trim(load(NEW / f"{lid}_{who.replace(' ', '')}.mp3"))
    if who in REF:
        ref = load(AUD / REF[who]); f_ref = median_f0(ref, RATE); f_raw = median_f0(raw, RATE)
        p = min(s.get('maximum_pitch', 1.65), max(s.get('minimum_pitch', 1.0), f_ref / f_raw))
        note = f'raw {f_raw:.0f} Hz, existing {REF[who]} {f_ref:.0f} Hz'
    else:
        p = s.get('pitch', 1.0); note = 'fixed pitch from sources.json'
    rawp = NEW / f'_{lid}_raw.wav'; wavfile.write(rawp, RATE, (raw * 32767).astype(np.int16))
    dst = AUD / f"{lid}_{who.replace(' ', '').replace('.', '')}.wav"
    filt = (f"asetrate={round(RATE * p)},aresample=48000,atempo={tempo / p:.4f},highpass=f=70,"
            "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-1.5:LRA=7")
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(rawp), '-af', filt, '-ar', '48000', '-ac', '1', str(dst)], check=True)
    rawp.unlink()
    off = start / RATE  # words were timed on the untrimmed take; output plays at speed `tempo`
    words = [[w, max(0., (a - off) / tempo), max(0., (b - off) / tempo)] for w, a, b in t['words']]
    if who in REF:
        out = load(dst); note += f', new line {median_f0(out, RATE):.0f} Hz after processing'
    done[lid] = dict(who=who, file=dst.name, pitch=round(p, 4), tempo=tempo, words=words, note=note)
    print(lid, who, dst.name, f'pitch x{p:.3f} tempo {tempo}', note)
(NEW / 'processed.json').write_text(json.dumps(done, indent=1), encoding='utf-8')
