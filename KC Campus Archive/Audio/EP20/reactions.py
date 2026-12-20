"""EP20 non-verbal reactions on the same Adam voice: Wayne's cold-open scream, Nia's laugh,
Mr. M's chuckle and the boys' groan. Each lands at a fixed ratio of that character's speaking pitch."""
import hashlib, importlib.util, json, subprocess, sys, urllib.request
from pathlib import Path

import numpy as np
from scipy.signal import correlate

HERE = Path(__file__).resolve().parent
LAB = Path(r"C:\Users\kenda\Desktop\Side Hussle\Youtube\_voice-lab")
FFMPEG = "C:/Users/kenda/AppData/Local/Programs/Stremio/ffmpeg.exe"
spec = importlib.util.spec_from_file_location("vs", LAB / "voice-script.py")
vs = importlib.util.module_from_spec(spec); sys.path.insert(0, str(LAB)); spec.loader.exec_module(vs)
U = "https://elevenlabsusercontent.com/database/workspace/c40ee2175e0d401382e16fc5f6c61d51/content_generation/"
SRC = {
    "scream": ("hIZBpWj6J74vMHW48akj", "afM2UfCf0CheJBjZ4xWX", "hIZBpWj6J74vMHW48akj/afM2UfCf0CheJBjZ4xWX/content.mp3?Expires=1795683600&KeyName=assets-cdn-key-1&Signature=kA3Q_vxiB5yYfDnf19TN8ZZxZoM="),
    "laugh": ("9auKOYQteDDsEKQjmLOn", "V4bmJi7UH7PcjzaJSQfm", "9auKOYQteDDsEKQjmLOn/V4bmJi7UH7PcjzaJSQfm/content.mp3?Expires=1795683600&KeyName=assets-cdn-key-1&Signature=jrSb2ATRienmInSVrFqCwUdgr2k="),
    "chuckle": ("PO9z0OVSSvvZb0HbqL32", "G0FdFcDzlXAO1bFciZcZ", "PO9z0OVSSvvZb0HbqL32/G0FdFcDzlXAO1bFciZcZ/content.mp3?Expires=1795683600&KeyName=assets-cdn-key-1&Signature=mgP8P0sQ8ORMTyYsfBuGljFP6zw="),
    "groan": ("1MJg3UzEgNDgJWzf0piK", "6RNtsT4QTBq6hoVc7IOi", "1MJg3UzEgNDgJWzf0piK/6RNtsT4QTBq6hoVc7IOi/content.mp3?Expires=1795683600&KeyName=assets-cdn-key-1&Signature=p4N9AWTdRAfz7WSJrMWEZNpJdmg="),
}
# (output, source take, target Hz, tempo)
OUT = [("Wayne_scream", "scream", 158*1.6, 1.36), ("Nia_laugh", "laugh", 270*1.2, 1.19),
       ("MrM_chuckle", "chuckle", 186*.95, 1.2), ("KC_groan", "groan", 192*.85, 1.3255),
       ("Mir_groan", "groan", 236*.85, 1.25), ("Michael_groan", "groan", 205*.85, 1.28)]


def median_pitch(samples, sr):
    win = round(sr * 0.041)
    lmin, lmax = round(sr / 400), round(sr / 64)
    values = []
    for start in range(0, len(samples) - win, round(sr * 0.022)):
        chunk = samples[start:start + win].astype(np.float64)
        chunk -= chunk.mean()
        if np.sqrt(np.mean(chunk ** 2)) < 0.015:
            continue
        curve = correlate(chunk, chunk, mode="full", method="fft")[win - 1:]
        peaks = np.where((curve[lmin:lmax] > curve[lmin-1:lmax-1]) & (curve[lmin:lmax] > curve[lmin+1:lmax+1]))[0] + lmin
        if peaks.size:
            best = np.max(curve[peaks])
            if best > 0.27 * curve[0]:
                values.append(sr / peaks[np.where(curve[peaks] >= best * 0.93)[0][0]])
    return float(np.median(values)) if values else 140


(HERE / "reactions").mkdir(exist_ok=True)
raw = {}
receipts = json.loads((HERE / "voices.json").read_text(encoding="utf-8"))
for name, (session, gen, tail) in SRC.items():
    mp3 = HERE / "adam" / f"reaction_{name}.mp3"
    if not mp3.exists():
        with urllib.request.urlopen(U + tail) as r:
            mp3.write_bytes(r.read())
    w24 = HERE / "raw-cut" / f"reaction_{name}-24k.wav"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(mp3), "-ac", "1", "-ar", str(vs.RATE), str(w24)], check=True)
    x = vs.trim_silence(vs.load_wav(w24))
    keep = HERE / "raw-cut" / f"reaction_{name}.wav"
    vs.save_wav(keep, x)
    raw[name] = (keep, median_pitch(x, vs.RATE))
    receipts = [r for r in receipts if r.get("file") != f"adam/{mp3.name}"]
    receipts.append(dict(who="reaction", file=f"adam/{mp3.name}", model="eleven_v3", voice_id="pNInz6obpgDQGcFmaJgB",
                         flow_id="Jo3D0yDYbPBx4clMASjV", session_id=session, generation_id=gen,
                         sha256=hashlib.sha256(mp3.read_bytes()).hexdigest(), provider="ElevenLabs"))
for out, take, target, tempo in OUT:
    path, hz = raw[take]
    pitch = min(1.9, max(.7, target / hz))
    ratio = tempo / pitch
    filt = (f"asetrate={round(vs.RATE * pitch)},aresample=48000,atempo={ratio:.5f},highpass=f=70,"
            "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-1.5:LRA=7")
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(path), "-af", filt, "-ar", "48000", "-ac", "1",
                    str(HERE / "reactions" / f"{out}.wav")], check=True)
    print(f"{out}: take {hz:.0f} Hz -> x{pitch:.3f} ({target:.0f} Hz)")
(HERE / "voices.json").write_text(json.dumps(receipts, indent=2) + "\n", encoding="utf-8")
