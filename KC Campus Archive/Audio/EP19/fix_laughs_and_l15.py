"""Kendal's EP19 notes: audible laughter from the boys, and a hurt Terry on L15.

Downloads the new ElevenLabs Adam takes, pitches each with that character's
EP12/EP13 asetrate setting (same method as cut-lines-ep05.py), and writes:
  laughs/KC.wav, laughs/Mir.wav, laughs/Michael.wav  (mono 48 kHz)
  L15_Terry.wav (the original is kept as raw-cut/L15_Terry-cold.wav)
"""
import hashlib, importlib.util, json, shutil, subprocess, sys, urllib.request
from pathlib import Path

import numpy as np
from scipy.signal import correlate

HERE = Path(__file__).resolve().parent
LAB = Path(r"C:\Users\kenda\Desktop\Side Hussle\Youtube\_voice-lab")
FFMPEG = "C:/Users/kenda/AppData/Local/Programs/Stremio/ffmpeg.exe"
spec = importlib.util.spec_from_file_location("vs", LAB / "voice-script.py")
vs = importlib.util.module_from_spec(spec); sys.path.insert(0, str(LAB)); spec.loader.exec_module(vs)
FLOW = "Jo3D0yDYbPBx4clMASjV"
TAKES = {
    "KC": ("d6fFpiN7P1ZenQTuu1Xu", "LLj7B0H27g7uuDzSMAbo", "https://elevenlabsusercontent.com/database/workspace/c40ee2175e0d401382e16fc5f6c61d51/content_generation/d6fFpiN7P1ZenQTuu1Xu/LLj7B0H27g7uuDzSMAbo/content.mp3?Expires=1795676400&KeyName=assets-cdn-key-1&Signature=RkQR0dpyrVdSZ-N8nrwPzO6iDFs="),
    "Mir": ("OMhct1VZ1rwAeImG5Zyy", "ZCIIYSH7myLIjc9kbWNU", "https://elevenlabsusercontent.com/database/workspace/c40ee2175e0d401382e16fc5f6c61d51/content_generation/OMhct1VZ1rwAeImG5Zyy/ZCIIYSH7myLIjc9kbWNU/content.mp3?Expires=1795676400&KeyName=assets-cdn-key-1&Signature=QkMLmb5hP83_02WOv82QK10bD0w="),
    "Michael": ("4mB6UbZgBvHUO9PB5Wej", "7JI0mlB8OUrBTMkngwkE", "https://elevenlabsusercontent.com/database/workspace/c40ee2175e0d401382e16fc5f6c61d51/content_generation/4mB6UbZgBvHUO9PB5Wej/7JI0mlB8OUrBTMkngwkE/content.mp3?Expires=1795676400&KeyName=assets-cdn-key-1&Signature=5kaC9v2QbF-TJ5AyUtE-8YgTSNA="),
    "Terry": ("2t7XvkKSCVYibydbAzQJ", "hhSVPTEuYpkZjdjjZdzO", "https://elevenlabsusercontent.com/database/workspace/c40ee2175e0d401382e16fc5f6c61d51/content_generation/2t7XvkKSCVYibydbAzQJ/hhSVPTEuYpkZjdjjZdzO/content.mp3?Expires=1795676400&KeyName=assets-cdn-key-1&Signature=PkbGVnV1OVrQF9DuPpa9KejeOEg="),
}
# EP12/EP13 character settings (Terry from EP16). Terry's hurt line is slowed for weight.
# Laughs sit about a third above each speaking voice and keep the order Michael < Mir; KC's
# fixed 1.45 would put his laugh at 440 Hz, so his laugh uses 0.85 (about 260 Hz).
# Terry's hurt line is his own v2 model with the same 1.642 factor as his other EP19 lines.
SETTINGS = {"KC": dict(pitch=.85, tempo=1.3255), "Mir": dict(pitch=1.04, tempo=1.25),
            "Michael": dict(pitch=.92, tempo=1.28), "Terry": dict(pitch=1.642, tempo=1.15)}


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


receipts = json.loads((HERE / "voices.json").read_text(encoding="utf-8"))
(HERE / "laughs").mkdir(exist_ok=True)
for who, (session, gen, url) in TAKES.items():
    name = f"{who}_laugh.mp3" if who != "Terry" else "Terry_L15_hurt_v2.mp3"
    mp3 = HERE / "adam" / name
    if not mp3.exists():
        with urllib.request.urlopen(url) as r:
            mp3.write_bytes(r.read())
    wav24 = HERE / "raw-cut" / (mp3.stem + "-24k.wav")
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(mp3), "-ac", "1", "-ar", str(vs.RATE), str(wav24)], check=True)
    x = vs.trim_silence(vs.load_wav(wav24))
    raw = HERE / "raw-cut" / (mp3.stem + ".wav")
    vs.save_wav(raw, x)
    s = SETTINGS[who]
    hz = median_pitch(x, vs.RATE)
    pitch = s["pitch"] if "pitch" in s else min(s["hi"], max(s["lo"], s["target"] / hz))
    ratio = s["tempo"] / pitch
    tempo = f"atempo={ratio:.5f}" if ratio >= .5 else f"atempo={ratio**.5:.6f},atempo={ratio**.5:.6f}"
    dst = HERE / ("laughs/" + who + ".wav" if who != "Terry" else "L15_Terry.wav")
    if who == "Terry":
        keep = HERE / "raw-cut" / "L15_Terry-cold.wav"
        if not keep.exists():
            shutil.copy2(dst, keep)
    filt = (f"asetrate={round(vs.RATE * pitch)},aresample=48000,{tempo},highpass=f=70,"
            "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-1.5:LRA=7")
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(raw), "-af", filt, "-ar", "48000", "-ac", "1", str(dst)], check=True)
    print(f"{who}: take {hz:.0f} Hz -> pitch x{pitch:.3f}, tempo {s['tempo']} -> {dst.name}")
    receipts = [r for r in receipts if r.get("file") != f"adam/{name}"]
    receipts.append(dict(who=who, file=f"adam/{name}", model="eleven_v3" if who != "Terry" else "eleven_multilingual_v2", voice_id="pNInz6obpgDQGcFmaJgB",
                         flow_id=FLOW, session_id=session, generation_id=gen,
                         sha256=hashlib.sha256(mp3.read_bytes()).hexdigest(), provider="ElevenLabs",
                         note="Kendal's EP19 notes: audible laughter" if who != "Terry" else
                              "Kendal's EP19 notes: L15 re-read as hurt and betrayed; voiced with pauses, same words"))
(HERE / "voices.json").write_text(json.dumps(receipts, indent=2) + "\n", encoding="utf-8")
