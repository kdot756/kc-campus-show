"""EP01 word times + KC Story Mode pop-up captions (1-3 words, sliding highlight box, none under 0.45 s).
Aligns every final line file (Audio/EP01/L*.wav) against its script text with the voice lab's wav2vec2 aligner,
offsets by timeline.json, writes Audio/EP01/word-times.json, captions-timings.tsv (for caption-frames.exe) and captions.srt.
Run with the voice-lab venv python."""
import importlib.util, json, re, sys
from pathlib import Path
import numpy as np, soundfile as sf

HERE = Path(__file__).resolve().parent
EP = HERE.parent
EPN = (sys.argv[1] if len(sys.argv) > 1 else "EP01").upper()
AUD = EP / "Audio" / EPN
SCRIPT = {"EP01": "ep01_the_master_key_KC.md", "EP02": "ep02_contraband_microwave_KC.md", "EP03": "ep03_the_fire_drill_KC.md"}[EPN]
LAB = Path(r"/opt/kc/Youtube/_voice-lab")
spec = importlib.util.spec_from_file_location("vs", LAB / "voice-script.py")
vs = importlib.util.module_from_spec(spec); sys.path.insert(0, str(LAB)); spec.loader.exec_module(vs)
import torch, torchaudio

sheet = (EP / "Scripts" / SCRIPT).read_text(encoding="utf-8").split("## Voice sheet")[1].split("\n## ")[0]
TEXT = {m[1]: m[2].strip() for m in (re.match(r"^(L\d+\w?)\s+[A-Za-z.]+(?: [A-Za-z.]+)?(?:\s*\(VO\))?:\s*(.+)$", l.strip()) for l in sheet.splitlines()) if m}
# what's spoken vs what's shown: "R A" is voiced as letters but captioned as RA
SHOW = {"R": "RA"}
tl = json.loads((AUD / "timeline.json").read_text())
al = vs.Aligner()
words = []
for l in tl["lines"]:
    text = TEXT[l["id"]]
    y, sr = sf.read(AUD / l["file"], dtype="float32")
    y = torchaudio.functional.resample(torch.from_numpy(y), sr, vs.RATE).numpy()
    ws = vs.script_words(text)
    times, score = al(y, ws)
    if times is None:
        n = len(ws); dur = len(y) / vs.RATE
        times = [[dur * i / n, dur * (i + 1) / n] for i in range(n)]
    skip = False
    for i, (w, (a, b)) in enumerate(zip(ws, times)):
        if skip:
            skip = False; continue
        if w == "R" and i + 1 < len(ws) and ws[i + 1] == "A":
            words.append(dict(text="RA", start=round(l["start"] + a, 3), end=round(l["start"] + times[i + 1][1], 3)))
            skip = True; continue
        words.append(dict(text=w, start=round(l["start"] + a, 3), end=round(l["start"] + b, 3)))
    print(f"{l['id']}: {len(ws)} words, score {score:.2f}")
(AUD / "word-times.json").write_text(json.dumps(words, indent=1))

# ---- caption groups (same rules as the KC Story Mode episodes)
MIN = .45
def clean(w):
    w = w.replace("’", "'").strip('"“”')
    w = re.sub(r'^\.\.\.|\.\.\.$', '', w).strip('"')
    return re.sub(r'[,.;:!?]+$', '', w)
groups, cur = [], []
for i, w in enumerate(words):
    cur.append(i)
    nxt_gap = words[i + 1]["start"] - w["end"] if i + 1 < len(words) else 9
    if re.search(r'[.!?,;:"”]$|\.\.\.$', w["text"]) or len(cur) == 3 or nxt_gap > 0.35:
        groups.append(cur); cur = []
if cur:
    groups.append(cur)
changed = True
while changed:
    changed = False
    for k, g in enumerate(groups):
        dur = words[g[-1]]["end"] - words[g[0]]["start"]
        if dur < MIN and len(groups) > 1:
            nxt = groups[k + 1] if k + 1 < len(groups) else None
            prv = groups[k - 1] if k > 0 else None
            ends = lambda grp: re.search(r'[.!?]["”]?$', words[grp[-1]]["text"])
            near = lambda a, b: words[b[0]]["start"] - words[a[-1]]["end"] < 0.35
            if nxt and len(g) + len(nxt) <= 3 and not ends(g) and near(g, nxt):
                groups[k] = g + nxt; del groups[k + 1]; changed = True; break
            if prv and len(g) + len(prv) <= 3 and not ends(prv) and near(prv, g):
                groups[k - 1] = prv + g; del groups[k]; changed = True; break
lines, srt, hold = [], [], -9
def ts(x):
    h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")
for k, g in enumerate(groups):
    s = words[g[0]]["start"]; e = words[g[-1]]["end"]
    nxt = words[groups[k + 1][0]]["start"] if k + 1 < len(groups) else e + .6
    e = max(e, min(nxt, s + MIN))
    s = max(s, hold); e = max(e, s + MIN); hold = s + MIN
    lines.append(f"G\t{s:.3f}\t{e:.3f}")
    for i in g:
        lines.append(f"W\t{max(s, words[i]['start']):.3f}\t{clean(words[i]['text'])}")
    srt.append(f"{k + 1}\n{ts(s)} --> {ts(e)}\n{' '.join(clean(words[i]['text']) for i in g)}\n")
(AUD / "captions-timings.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
(AUD / "captions.srt").write_text("\n".join(srt), encoding="utf-8")
short = [round(words[g[-1]]["end"] - words[g[0]]["start"], 2) for g in groups]
print(json.dumps(dict(captions=len(groups), shortestSpoken=min(short), words=len(words))))
