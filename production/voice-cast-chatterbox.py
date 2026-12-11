"""Voices a KC Campus Show episode with Chatterbox (original model), one cloned voice per character.

  <voice-lab>\.venv\Scripts\python.exe voice-cast-chatterbox.py "<episode .md>" "<out dir>" [--only KC,Mir]

Each character clones Audio/voice-refs/<Name>.wav (pitched-up American Kokoro clips made with voice-cast.mjs),
so the pitch comes from the reference instead of a chipmunk shift afterwards. Every line is voiced whole, checked
against its text by the wav2vec2 aligner (re-voiced with a new seed when it reads back badly) and cached in the
voice lab's voice-cache. Then each character's lines get one shared tempo (toward TARGET_WPM) and a small pitch
correction toward TARGET_HZ, and are written as <out dir>/L01_KC_VO.wav etc. (48 kHz mono, -16 LUFS).
Characters load one at a time to keep memory down. Never run two Chatterbox jobs at once.
"""
import argparse, gc, importlib.util, json, re, subprocess, sys
from pathlib import Path
import numpy as np

LAB = Path(r"/opt/kc/Youtube/_voice-lab")
REFS = Path(__file__).resolve().parent.parent / "Audio" / "voice-refs"
FFMPEG = "ffmpeg"

spec = importlib.util.spec_from_file_location("vs", LAB / "voice-script.py")
vs = importlib.util.module_from_spec(spec)
sys.path.insert(0, str(LAB))
spec.loader.exec_module(vs)

# Upbeat + young (Kendal 2026-11-13): energetic exaggeration, low cfg for livelier pacing.
SETTINGS = {
    "KC":      dict(exaggeration=0.7,  cfg_weight=0.35),
    "Mir":     dict(exaggeration=0.85, cfg_weight=0.3),
    "Michael": dict(exaggeration=0.6,  cfg_weight=0.4),
    "Wayne":   dict(exaggeration=0.8,  cfg_weight=0.3),
    "Toby":    dict(exaggeration=0.85, cfg_weight=0.3),
}
TARGET_HZ = {"KC": 190, "Mir": 205, "Michael": 175, "Wayne": 140, "Toby": 210}
TARGET_WPM = {"KC": 200, "Mir": 215, "Michael": 200, "Wayne": 225, "Toby": 205}

ap = argparse.ArgumentParser()
ap.add_argument("md"); ap.add_argument("out"); ap.add_argument("--only")
a = ap.parse_args()
out = Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
raw_dir = out / "raw-chatterbox"; raw_dir.mkdir(exist_ok=True)

sheet = Path(a.md).read_text(encoding="utf-8").split("## Voice sheet")[1].split("\n## ")[0]
lines = []
for l in sheet.splitlines():
    m = re.match(r"^(L\d+\w?)\s+([A-Za-z.]+)(\s*\(VO\))?:\s*(.+)$", l.strip())
    if m:
        lines.append(dict(id=m[1], who=m[2], vo=bool(m[3]), text=m[4].strip()))
only = a.only.split(",") if a.only else None

aligner = vs.Aligner()
import librosa

def f0(x, sr):
    y = librosa.resample(x, orig_sr=sr, target_sr=16000)
    f, _, _ = librosa.pyin(y, fmin=70, fmax=500, sr=16000)
    return float(np.nanmedian(f)) if np.any(~np.isnan(f)) else 0.0

report = {}
for who in dict.fromkeys(l["who"] for l in lines):
    if only and who not in only:
        continue
    mine = [l for l in lines if l["who"] == who]
    name = f"kccampus-{who}"
    vs.PRESETS[name] = ("original", (lambda w=who: REFS / f"{w}.wav"), SETTINGS[who])
    voice = vs.Voice(name)
    clips = []
    for l in mine:
        audio, times, new = vs.sentence_take(voice, aligner, l["text"])
        raw = raw_dir / f"{l['id']}_{who}.wav"
        vs.save_wav(raw, audio)
        clips.append((l, raw, audio))
        print(f"{l['id']} {who}: {len(audio) / vs.RATE:.2f}s {'(new)' if new else '(cached)'}", flush=True)
    # one tempo + pitch correction per character so their lines match each other
    allx = np.concatenate([c[2] for c in clips])
    words = sum(len(vs.script_words(c[0]["text"])) for c in clips)
    wpm = words / (len(allx) / vs.RATE / 60)
    hz = f0(allx, vs.RATE)
    pitch = min(1.15, max(0.9, TARGET_HZ[who] / hz)) if hz else 1.0
    tempo = min(1.3, max(0.95, TARGET_WPM[who] / wpm))
    report[who] = dict(wpm=round(wpm), hz=round(hz), pitch=round(pitch, 3), tempo=round(tempo, 3))
    print(f"  {who}: {wpm:.0f} wpm, {hz:.0f} Hz -> pitch x{pitch:.3f}, tempo x{tempo:.3f}", flush=True)
    for l, raw, _ in clips:
        dst = out / f"{l['id']}_{who}{'_VO' if l['vo'] else ''}.wav"
        filt = (f"asetrate={round(vs.RATE * pitch)},aresample=48000,atempo={tempo / pitch:.4f},highpass=f=70,"
                "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-1.5:LRA=7")
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(raw), "-af", filt, "-ar", "48000", "-ac", "1", str(dst)], check=True)
    del voice; gc.collect()

(out / "chatterbox-report.json").write_text(json.dumps(report, indent=1))
print("done", json.dumps(report))
