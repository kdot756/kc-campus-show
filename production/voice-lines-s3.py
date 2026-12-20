"""EP39+ voice processing (copied from voice-lines-ep37-38.py 2026-12-16). Wayne uses ONE fixed pitch (Kendal: his voice drifted in EP37); Pip is new.
One ElevenLabs connector take per line (stock Adam pNInz6obpgDQGcFmaJgB, flow tz2sX9SeCpM2b3jF9bQD), saved as
Audio/EPNN/adam/<ID>.mp3. Each take gets the show's standard chain (same as cut-lines.py / new-lines-ep36.py):
asetrate pitch -> aresample 48k -> atempo -> highpass -> compressor -> loudnorm -16.
Pitch factor = character target_hz / the take's own median pitch, clamped to the character's min/max (or a fixed
pitch); settings are the latest ones used for each character (EP33 for the Christmas cast, EP36 for the regulars).
No extra pitch/EQ matching afterwards (Kendal preferred the original takes). Writes Audio/EPNN/<ID>_<Speaker>[_VO].wav
and Audio/EPNN/sources.json + voice-report.json.
  py production/voice-lines-s3.py EP39"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[1]
EP = sys.argv[1]
AUD = ROOT / 'Audio' / EP; SRC = AUD / 'adam'
SCRIPT = next((ROOT / 'Scripts').glob(EP.lower() + '_*_KC.md'))
RATE = 24000; PAD = round(.04 * RATE)
V = {  # latest settings per character
    'KC':          dict(model='eleven_multilingual_v2', pitch=1.45, tempo=1.3255),
    'Wayne':       dict(model='eleven_multilingual_v2', pitch=1.264, tempo=1.36),
    'Yeti Wayne':  dict(model='eleven_v3', pitch=.80, tempo=1.12),  # EP43: Wayne as a ten-foot yeti
    'Mir':         dict(model='eleven_v3', target_hz=236, maximum_pitch=1.87, tempo=1.25),
    'Michael':     dict(model='eleven_v3', target_hz=210, minimum_pitch=.85, maximum_pitch=1.82, tempo=1.28),
    'Mr. M':       dict(model='eleven_multilingual_v2', target_hz=186, maximum_pitch=1.72, tempo=1.2),
    'Caldie':      dict(model='eleven_v3', target_hz=265, minimum_pitch=.9, maximum_pitch=2.02, tempo=1.1),
    'Terry':       dict(model='eleven_multilingual_v2', pitch=2.0, tempo=1.25),
    'Mrs. Claus':  dict(model='eleven_v3', target_hz=285, maximum_pitch=2.1, tempo=1.15),
    'Santa Claus': dict(model='eleven_v3', pitch=.91, tempo=1.22),
    'Pip':         dict(model='eleven_v3', target_hz=310, maximum_pitch=2.35, tempo=1.3),
    'Captain Bell': dict(model='eleven_v3', pitch=.92, tempo=1.2),  # EP44: Donation Army captain
    'Foe Nem':     dict(model='eleven_v3', pitch=.86, tempo=1.2),  # EP45: Michael as Michael Foe Nem
    'Mom':         dict(model='eleven_v3', target_hz=265, maximum_pitch=2.0, tempo=1.18),  # EP45: Michael's mom
    'Dean Vance':  dict(model='eleven_v3', pitch=.78, tempo=1.15),
    'Thayah':      dict(model='eleven_v3', target_hz=275, maximum_pitch=2.1, tempo=1.2),  # EP46: new character (she/her)
    'Campus Officer': dict(model='eleven_v3', pitch=.9, tempo=1.18),  # EP46
}

def load(path, rate=RATE):
    tmp = AUD / ('_tmp_' + path.stem + '.wav')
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

sheet = SCRIPT.read_text(encoding='utf-8').split('## Voice sheet')[1].split('\n## ')[0]
lines = [dict(id=m[1], who=m[2], vo=bool(m[3]), text=m[4].strip())
         for m in (re.match(r"^(L\d+\w?)\s+([A-Za-z.]+(?: [A-Za-z.]+)?)(\s*\(VO\))?:\s*(.+)$", l.strip()) for l in sheet.splitlines()) if m]
rep, sources = {}, []
for l in lines:
    s = V[l['who']]; mp3 = SRC / f"{l['id']}.mp3"
    raw = trim(load(mp3)); f_raw = float(np.median(f0s(raw, RATE)))
    p = s['pitch'] if 'pitch' in s else min(s.get('maximum_pitch', 1.65), max(s.get('minimum_pitch', 1.0), s['target_hz'] / f_raw))
    slug = ''.join(c for c in l['who'] if c.isalpha())
    dst = AUD / f"{l['id']}_{slug}{'_VO' if l['vo'] else ''}.wav"
    rawp = AUD / f"_raw_{l['id']}.wav"; wavfile.write(rawp, RATE, (raw * 32767).astype(np.int16))
    filt = (f"asetrate={round(RATE * p)},aresample=48000,atempo={s['tempo'] / p:.4f},highpass=f=70,"
            "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-1.5:LRA=7")
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(rawp), '-af', filt, '-ar', '48000', '-ac', '1', str(dst)], check=True)
    rawp.unlink()
    out = load(dst)
    rep[l['id']] = dict(who=l['who'], file=dst.name, raw_hz=round(f_raw), pitch=round(p, 3), out_hz=round(float(np.median(f0s(out, RATE)))), secs=round(len(out) / RATE, 2))
    sources.append(dict(who=l['who'], file=f"adam/{l['id']}.mp3", text=l['text'], **s))
    print(l['id'], rep[l['id']])
(AUD / 'sources.json').write_text(json.dumps(sources, indent=1, ensure_ascii=False), encoding='utf-8')
(AUD / 'voice-report.json').write_text(json.dumps(dict(script=SCRIPT.name, lines=rep, total_secs=round(sum(r['secs'] for r in rep.values()), 2)), indent=1), encoding='utf-8')
print('total voiced seconds', round(sum(r['secs'] for r in rep.values()), 2))
