"""Cut and pitch the seven EP04 Adam takes into the production line WAV files.

  <voice-lab Python> production/cut-lines-ep04.py
"""
import importlib.util, json, re, subprocess, sys
from pathlib import Path

LAB = Path(r"/opt/kc/Youtube/_voice-lab")
FFMPEG = "ffmpeg"
import numpy as np
from scipy.signal import correlate

ROOT = Path(__file__).resolve().parents[1]
SAMPLES_L10 = 32231


def median_pitch(samples, sr):
    # The audio is the same Adam voice for all characters. Estimate the fundamental
    # from regularly spaced voiced windows, with no JIT or cache dependencies.
    win = round(sr * 0.041)
    lmin, lmax = round(sr / 400), round(sr / 64)
    values = []
    for start in range(0, len(samples) - win, round(sr * 0.022)):
        chunk = samples[start:start + win].astype(np.float64)
        chunk -= chunk.mean()
        if np.sqrt(np.mean(chunk ** 2)) < 0.015:
            continue
        curve = correlate(chunk, chunk, mode="full", method="fft")[win - 1:]
        peaks = np.where((curve[lmin:lmax] > curve[lmin-1:lmax-1]) &
                         (curve[lmin:lmax] > curve[lmin+1:lmax+1]))[0] + lmin
        if peaks.size:
            best = np.max(curve[peaks])
            if best > 0.27 * curve[0]:
                values.append(sr / peaks[np.where(curve[peaks] >= best * 0.93)[0][0]])
    return float(np.median(values)) if values else 140


spec = importlib.util.spec_from_file_location("vs", LAB / "voice-script.py")
vs = importlib.util.module_from_spec(spec); sys.path.insert(0, str(LAB)); spec.loader.exec_module(vs)

md = ROOT / "Scripts" / "ep04_the_roommate_agreement_KC.md"
aud = ROOT / "Audio" / "EP04"
src = json.loads((aud / "sources.json").read_text(encoding="utf-8"))
sheet = md.read_text(encoding="utf-8").split("## Voice sheet")[1].split("\n## ")[0]
lines = [dict(id=m[1], who=m[2], vo=bool(m[3]), text=m[4].strip())
         for m in (re.match(r"^(L\d+\w?)\s+([A-Za-z.]+(?: [A-Za-z.]+)?)(\s*\(VO\))?:\s*(.+)$", l.strip()) for l in sheet.splitlines()) if m]
aligner = None
tmp = aud / "raw-cut"; tmp.mkdir(exist_ok=True)
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())
found = set()
for s in src:
    speaker_lines = [l for l in lines if l["who"] == s["who"]]
    outputs = {l["id"]: aud / f"{l['id']}_{re.sub('[^A-Za-z]', '', l['who'])}{'_VO' if l['vo'] else ''}.wav"
               for l in speaker_lines}
    if speaker_lines and all(p.exists() for p in outputs.values()):
        found.update(outputs)
        continue
    if aligner is None:
        aligner = vs.Aligner()
    wav24 = tmp / f"{Path(s['file']).stem}-24k.wav"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(aud / s["file"]), "-ac", "1", "-ar", str(vs.RATE), str(wav24)], check=True)
    x = vs.load_wav(wav24)
    s["text"] = " ".join(s["text"].split())
    words = vs.script_words(s["text"])
    times, score = aligner(x, words)
    if times is None:
        print(f"{s['file']}: alignment failed"); continue
    nw = [norm(w) for w in words]
    cut = []
    for l in speaker_lines:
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
        hz = median_pitch(np.concatenate([c[2] for c in cut]), vs.RATE)
        p = min(1.65, max(1.0, s["target_hz"] / hz))
        print(f"  {s['who']}: take {hz:.0f} Hz -> pitch x{p:.3f} for {s['target_hz']} Hz")
    for l, raw, seg in cut:
        dst = outputs[l["id"]]
        t = s.get("tempo", 1.0)
        pitch, tempo = p, f"{t / p:.4f}"
        if l["id"] == "L10":
            # Keep this short line intelligible while retaining the locked edit duration.
            pitch = 1.32
            tempo = f"{t / pitch:.6f}"
        filt = (f"asetrate={round(vs.RATE * pitch)},aresample=48000,atempo={tempo},highpass=f=70,"
                "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-1.5:LRA=7")
        if l["id"] == "L10":
            filt += f",aresample=48000,apad,atrim=end_sample={SAMPLES_L10}"
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(raw), "-af", filt, "-ar", "48000", "-ac", "1", str(dst)], check=True)
        found.add(l["id"])
        print(f"{l['id']} {l['who']} <- {Path(s['file']).name} ({len(seg) / vs.RATE:.2f}s, score {score:.2f})")
missing = [l["id"] + " " + l["who"] for l in lines if l["id"] not in found]
print("missing:", missing)
if missing:
    sys.exit(1)
