"""Splits each character's vidIQ voiceover (all their lines in one MP3, blank line between lines) into one file per
line ID, then pitches/speeds each character as one unit.

  <voice-lab>\.venv\Scripts\python.exe split-vidiq.py "<episode .md>" "<Audio/EP01>"

Needs <Audio/EP01>/vidiq/<Name>.mp3. Cuts at the middle of the silence between lines, using the wav2vec2 aligner's
word times over each file's known text. Writes <Audio/EP01>/L01_KC_VO.wav etc. (48 kHz mono, -16 LUFS).
"""
import importlib.util, json, re, subprocess, sys
from pathlib import Path
import numpy as np

LAB = Path(r"C:\Users\kenda\Desktop\Side Hussle\Youtube\_voice-lab")
FFMPEG = "C:/Users/kenda/AppData/Local/Programs/Stremio/ffmpeg.exe"
spec = importlib.util.spec_from_file_location("vs", LAB / "voice-script.py")
vs = importlib.util.module_from_spec(spec); sys.path.insert(0, str(LAB)); spec.loader.exec_module(vs)

# Kendal: "everyone needs higher pitched voices", upbeat. Pitch = asetrate factor, tempo = final speed.
SHAPE = {
    # v5 (Kendal: "i want everyone to have that high pitch in their voices"): all pushed up, faster for upbeat + <90 s.
    "KC":      dict(pitch=1.40, tempo=1.25),   # Adam, as in the KC Story Mode Shorts
    "Mir":     dict(pitch=1.20, tempo=1.22),   # Liam
    "Michael": dict(pitch=1.34, tempo=1.20),   # Chris
    "Wayne":   dict(pitch=1.12, tempo=1.28),   # Roger, stays the deepest, talks the fastest
    "Toby":    dict(pitch=1.26, tempo=1.15),   # Will
}

md, aud = Path(sys.argv[1]), Path(sys.argv[2]).resolve()
sheet = md.read_text(encoding="utf-8").split("## Voice sheet")[1].split("\n## ")[0]
lines = [dict(id=m[1], who=m[2], vo=bool(m[3]), text=m[4].strip())
         for m in (re.match(r"^(L\d+\w?)\s+([A-Za-z.]+)(\s*\(VO\))?:\s*(.+)$", l.strip()) for l in sheet.splitlines()) if m]
aligner = vs.Aligner()
raw_dir = aud / "raw-vidiq"; raw_dir.mkdir(exist_ok=True)
report = {}
for who, shape in SHAPE.items():
    mine = [l for l in lines if l["who"] == who]
    wav24 = raw_dir / f"{who}-24k.wav"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(aud / "vidiq" / f"{who}.mp3"), "-ac", "1", "-ar", str(vs.RATE), str(wav24)], check=True)
    x = vs.load_wav(wav24)
    words, owner = [], []
    for i, l in enumerate(mine):
        w = vs.script_words(l["text"]); words += w; owner += [i] * len(w)
    times, score = aligner(x, words)
    if times is None:
        sys.exit(f"{who}: alignment failed")
    first = {}; last = {}
    for (t0, t1), i in zip(times, owner):
        first.setdefault(i, t0); last[i] = t1
    cuts = [0.0] + [(last[i] + first[i + 1]) / 2 for i in range(len(mine) - 1)] + [len(x) / vs.RATE]
    report[who] = dict(score=round(score, 3), secs=round(len(x) / vs.RATE, 2))
    for i, l in enumerate(mine):
        seg = vs.trim_silence(x[int(cuts[i] * vs.RATE):int(cuts[i + 1] * vs.RATE)])
        raw = raw_dir / f"{l['id']}_{who}.wav"; vs.save_wav(raw, seg)
        dst = aud / f"{l['id']}_{who}{'_VO' if l['vo'] else ''}.wav"
        p, t = shape["pitch"], shape["tempo"]
        filt = (f"asetrate={round(vs.RATE * p)},aresample=48000,atempo={t / p:.4f},highpass=f=70,"
                "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-1.5:LRA=7")
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(raw), "-af", filt, "-ar", "48000", "-ac", "1", str(dst)], check=True)
        print(f"{l['id']} {who}: {len(seg) / vs.RATE:.2f}s raw  \"{l['text'][:40]}\"")
print(json.dumps(report))
