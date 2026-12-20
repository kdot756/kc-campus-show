"""Cuts episode lines out of any recording whose full text is known (a vidIQ/ElevenLabs take, a voice-design preview),
then pitches/speeds them and writes <Audio/EP01>/L01_KC_VO.wav etc.

  <voice-lab>\.venv\Scripts\python.exe cut-lines.py "<episode .md>" "<Audio/EP01>" sources.json

sources.json: [{"who": "Mir", "file": "...mp3", "text": "<everything said in the file>", "pitch": 1.0, "tempo": 1.1}, ...]
Every voice-sheet line of that character whose text appears inside "text" is cut out (aligner word times, cut at the
middle of the gaps). Lines not found are listed as missing.
"""
import importlib.util, json, re, subprocess, sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1] / "kit" / "voice-lab"
FFMPEG = "ffmpeg"
spec = importlib.util.spec_from_file_location("vs", LAB / "voice-script.py")
vs = importlib.util.module_from_spec(spec); sys.path.insert(0, str(LAB)); spec.loader.exec_module(vs)

md, aud, src = Path(sys.argv[1]), Path(sys.argv[2]).resolve(), json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))
sheet = md.read_text(encoding="utf-8").split("## Voice sheet")[1].split("\n## ")[0]
lines = [dict(id=m[1], who=m[2], vo=bool(m[3]), text=m[4].strip())
         for m in (re.match(r"^(L\d+\w?)\s+([A-Za-z.]+(?: [A-Za-z.]+)?)(\s*\(VO\))?:\s*(.+)$", l.strip()) for l in sheet.splitlines()) if m]
aligner = vs.Aligner()
tmp = aud / "raw-cut"; tmp.mkdir(exist_ok=True)
ALIAS = {"meer": "mir", "meers": "mirs", "meer's": "mir's", "erkle": "urkel"}   # spoken spelling -> script spelling
norm = lambda w: (lambda n: ALIAS.get(n, n))(re.sub(r"[^a-z0-9']", "", w.lower()))
found = set()
for s in src:
    wav24 = tmp / f"{Path(s['file']).stem}-24k.wav"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(Path(sys.argv[3]).resolve().parent / s["file"]), "-ac", "1", "-ar", str(vs.RATE), str(wav24)], check=True)
    x = vs.load_wav(wav24)
    s["text"] = " ".join(s["text"].split())
    words = vs.script_words(s["text"])
    times, score = aligner(x, words)
    if times is None:
        print(f"{s['file']}: alignment failed"); continue
    nw = [norm(w) for w in words]
    cut = []
    for l in (l for l in lines if l["who"] == s["who"]):
        lw = [norm(w) for w in vs.script_words(l["text"])]
        at = next((i for i in range(len(nw) - len(lw) + 1) if nw[i:i + len(lw)] == lw), None)
        if at is None:
            continue
        end = at + len(lw) - 1
        t0 = (times[at - 1][1] + times[at][0]) / 2 if at else 0.0
        t1 = (times[end][1] + times[end + 1][0]) / 2 if end + 1 < len(times) else len(x) / vs.RATE
        seg = vs.trim_silence(x[int(t0 * vs.RATE):int(t1 * vs.RATE)])
        raw = tmp / f"{l['id']}_{re.sub('[^A-Za-z]', '', l['who'])}.wav"; vs.save_wav(raw, seg)
        cut.append((l, raw, seg))
    # "target_hz": pick the pitch factor from the take's own median pitch, so every character sits a fixed
    # distance from KC no matter how high or low that take was delivered.
    p = s.get("pitch", 1.0)
    if s.get("target_hz") and cut:
        import librosa, numpy as np
        y = librosa.resample(np.concatenate([c[2] for c in cut]), orig_sr=vs.RATE, target_sr=16000)
        f0 = librosa.pyin(y, fmin=60, fmax=500, sr=16000)[0]
        hz = float(np.nanmedian(f0))
        p = min(s.get("maximum_pitch", 1.65), max(s.get("minimum_pitch", 1.0), s["target_hz"] / hz))  # honour the per-voice clamps in sources.json
        print(f"  {s['who']}: take {hz:.0f} Hz -> pitch x{p:.3f} for {s['target_hz']} Hz")
    for l, raw, seg in cut:
        dst = aud / f"{l['id']}_{re.sub('[^A-Za-z]', '', l['who'])}{'_VO' if l['vo'] else ''}.wav"
        t = s.get("tempo", 1.0)
        filt = (f"asetrate={round(vs.RATE * p)},aresample=48000,atempo={t / p:.4f},highpass=f=70,"
                "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-1.5:LRA=7")
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(raw), "-af", filt, "-ar", "48000", "-ac", "1", str(dst)], check=True)
        found.add(l["id"])
        print(f"{l['id']} {l['who']} <- {Path(s['file']).name} ({len(seg) / vs.RATE:.2f}s, score {score:.2f})")
missing = [l["id"] + " " + l["who"] for l in lines if l["id"] not in found]
print("missing:", missing)
