"""Word times and pop-up captions with one to three words per group.
Aligns the final line WAVs against the script and offsets them using timeline.json.
Run with the voice-lab venv Python and optional <script.md> <audio directory> arguments."""
import importlib.util, json, re, sys
from pathlib import Path
import numpy as np, soundfile as sf

HERE = Path(__file__).resolve().parent
EP = HERE.parent
if len(sys.argv) == 1:
    AUD = EP / "Audio" / "EP05"
    SCRIPT = EP / "Scripts" / "ep05_the_3am_vending_machine_boss_KC.md"
    abbreviations = {("R", "A"): "RA", ("A", "M"): "AM"}
elif len(sys.argv) == 3:
    SCRIPT, AUD = (Path(argument).resolve() for argument in sys.argv[1:])
    abbreviations = {("R", "A"): "RA", ("A", "M"): "AM", ("P", "M"): "PM"}
    if AUD.name in ("EP22", "EP23"):
        abbreviations[("D", "S")] = "DS"
    if AUD.name == "EP08":
        abbreviations[("A", "I")] = "AI"
else:
    sys.exit("Specify both the script and the audio directory.")
LAB = Path(r"/opt/kc/Youtube/_voice-lab")
spec = importlib.util.spec_from_file_location("vs", LAB / "voice-script.py")
vs = importlib.util.module_from_spec(spec); sys.path.insert(0, str(LAB)); spec.loader.exec_module(vs)
import torch, torchaudio

sheet = SCRIPT.read_text(encoding="utf-8").replace("## ElevenLabs Voice Sheet", "## Voice sheet").replace("## ElevenLabs Voice sheet", "## Voice sheet").split("## Voice sheet")[1].split("\n## ")[0]
TEXT = {m[1]: m[2].strip() for m in (re.match(r"^(L\d+\w?)\s+[A-Za-z.]+(?: [A-Za-z.]+)?(?:\s*\(VO\))?:\s*(.+)$", l.strip()) for l in sheet.splitlines()) if m}
# what's spoken vs what's shown: "R A" is voiced as letters but captioned as RA
tl = json.loads((AUD / "timeline.json").read_text())
al = vs.Aligner()
words = []
lock_captions = AUD.name in ("EP12", "EP13", "EP14", "EP15", "EP16", "EP17", "EP18", "EP19", "EP20", "EP21", "CrunkMir", "EP22", "EP23")
for l in tl["lines"]:
    text = TEXT[l["id"]]
    y, sr = sf.read(AUD / l["file"], dtype="float32")
    y = torchaudio.functional.resample(torch.from_numpy(y), sr, vs.RATE).numpy()
    ws = vs.script_words(text)
    times, score = al(y, ws)
    if times is None:
        # The aligner has a conservative token-to-frame check for rapid speech.
        # Silence at the end gives the dynamic program room for blank tokens.
        padded = np.pad(y, (0, round(vs.RATE * 0.60)))
        trial, confidence = al(padded, ws)
        if trial and confidence >= 0.65 and trial[-1][1] <= len(y) / vs.RATE + 0.02:
            times, score = trial, confidence
    if AUD.name in ("EP06", "EP07", "EP08", "EP09", "EP10", "EP11", "EP12", "EP13", "EP14", "EP15", "EP16", "EP17", "EP18", "EP19", "EP20", "EP21", "CrunkMir", "EP22", "EP23") and (times is None or score < 0.68):
        # The original cut is easier to align after a large pitch shift.
        source = AUD / "raw-cut" / Path(l["file"]).name.removesuffix("_VO.wav")
        source = source.with_suffix(".wav")
        if source.is_file():
            raw = vs.load_wav(source)
            trial, confidence = al(raw, ws)
            if trial and confidence > score:
                scale = len(y) / len(raw)
                times, score = [(a*scale, b*scale) for a,b in trial], confidence
    if times is None:
        n = len(ws); dur = len(y) / vs.RATE
        times = [[dur * i / n, dur * (i + 1) / n] for i in range(n)]
    skip = False
    for i, (w, (a, b)) in enumerate(zip(ws, times)):
        if skip:
            skip = False; continue
        pair = (w.strip(".").upper(), ws[i + 1].strip(".").upper()) if i + 1 < len(ws) else None
        if pair in abbreviations:
            words.append(dict(text=abbreviations[pair], start=round(l["start"] + a, 3), end=round(l["start"] + times[i + 1][1], 3)))
            if lock_captions:
                words[-1]["line"] = l["id"]
            skip = True; continue
        words.append(dict(text=w, start=round(l["start"] + a, 3), end=round(l["start"] + b, 3)))
        if lock_captions:
            words[-1]["line"] = l["id"]
    print(f"{l['id']}: {len(ws)} words, score {score:.2f}")
(AUD / "word-times.json").write_text(json.dumps(words, indent=1))

# ---- caption groups (same rules as the KC Story Mode episodes)
MIN = 14 / 30 if AUD.name in ("EP14", "EP15", "EP16", "EP17", "EP18", "EP19", "EP20", "EP21", "CrunkMir", "EP22", "EP23") else .45
def clean(w):
    if AUD.name in ("EP20", "EP21", "CrunkMir"):
        w = re.sub(r"(?i)\bErkle\b", "Urkel", w)
        w = re.sub(r"(?i)\b(I\.D\.K\.|D\.S\.)", lambda m: m[0].replace(".", ""), w)
    if AUD.name == "EP21":
        w = re.sub(r"(?i)\b(G\.P\.A\.|R\.A\.|A\.M\.|P\.M\.)", lambda m: m[0].replace(".", ""), w)
    if AUD.name in ("EP18", "EP19"):
        w = re.sub(r"(?i)\b(I\.D\.K\.|G\.G\.s)", lambda m: m[0].replace(".", ""), w)
    if AUD.name in ("EP15", "EP16"):
        w = re.sub(r"(?i)\bErkle\b", "Urkle", w)
        w = re.sub(r"(?i)\b(I\.D\.K\.|D\.S\.)", lambda m: m[0].replace(".", ""), w)
    if AUD.name == "EP14":
        w = re.sub(r"(?i)\bErkle\b", "Urkel", w)
        w = re.sub(r"(?i)\b(A\.M\.|I\.D\.K\.)", lambda m: m[0].replace(".", ""), w)
    w = w.replace("’", "'").strip('"“”')
    w = re.sub(r'^\.\.\.|\.\.\.$', '', w).strip('"')
    return re.sub(r'[,.;:!?]+$', '', w)

font = None
width_fonts = {"EP06": "FRADMCN.TTF", "EP07": "ariblk.ttf", "EP08": "seguibl.ttf", "EP09": "verdanab.ttf",
               "EP10": "trebucbd.ttf", "EP11": "tahomabd.ttf", "EP12": "LeelaUIb.ttf", "EP13": "gadugib.ttf", "EP14": "FRAHV.TTF", "EP15": "segoeuib.ttf",
               "EP16": "DUBAI-BOLD.TTF", "EP17": "calibrib.ttf", "EP18": "corbelb.ttf",
               "EP19": "LeelaUIb.ttf", "EP20": "LeelaUIb.ttf", "EP21": "bahnschrift.ttf", "CrunkMir": "GOTHICB.TTF", "EP22": "ROCKB.TTF", "EP23": "ARLRDBD.TTF"}  # Kendal: EP19 copies EP12's caption style
if AUD.name in width_fonts:
    from PIL import ImageFont
    font = ImageFont.truetype(str(Path(r"C:/Windows/Fonts") / width_fonts[AUD.name]), 82 if AUD.name in ("EP13", "EP14", "EP15", "EP16", "EP17", "EP18", "EP21", "CrunkMir", "EP22", "EP23") else 88)


def fits(group):
    if len(group) > 3:
        return False
    if lock_captions and words[group[0]]["line"] != words[group[-1]]["line"]:
        return False
    return font is None or font.getlength(" ".join(clean(words[i]["text"]).upper() for i in group)) <= 930


groups, cur = [], []
for i, w in enumerate(words):
    if cur and not fits(cur + [i]):
        groups.append(cur)
        cur = []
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
            if nxt and fits(g + nxt) and not ends(g) and near(g, nxt):
                groups[k] = g + nxt; del groups[k + 1]; changed = True; break
            if prv and fits(prv + g) and not ends(prv) and near(prv, g):
                groups[k - 1] = prv + g; del groups[k]; changed = True; break
lines, srt, hold = [], [], -9
limits = {line["id"]: line for line in tl["lines"]} if lock_captions else {}
remaining = {}
if lock_captions:
    from collections import Counter
    from itertools import groupby
    fitted = []
    for lid, subset in groupby(groups, key=lambda g: words[g[0]]["line"]):
        line_groups = list(subset)
        time = limits[lid]["end"] - limits[lid]["start"]
        cap = int((time + 1e-6) / MIN)
        if len(line_groups) > cap:
            # Reflow unusually fast lines while reserving the minimum display time for each phrase.
            line_words = [i for group in line_groups for i in group]
            line_groups = [[]]
            for i in line_words:
                if line_groups[-1] and not fits(line_groups[-1] + [i]):
                    line_groups.append([])
                line_groups[-1].append(i)
            if len(line_groups) > cap:
                raise ValueError(f"{lid}: too little time for {len(line_groups)} readable captions.")
        fitted.extend(line_groups)
    groups = fitted
    remaining = Counter(words[g[0]]["line"] for g in groups)
def ts(x):
    h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")
for k, g in enumerate(groups):
    if lock_captions:
        lid = words[g[0]]["line"]
        limit = limits[lid]
        last_end = limit["end"] - (remaining[lid]-1)*MIN
        if len(g)>1 and k+1<len(groups) and words[g[-1]]["start"]>last_end and fits([g[-1], *groups[k+1]]):
            groups[k+1].insert(0,g.pop())
    s = words[g[0]]["start"]; e = words[g[-1]]["end"]
    nxt = words[groups[k + 1][0]]["start"] if k + 1 < len(groups) else e + .6
    e = max(e, min(nxt, s + MIN))
    s = max(s, hold); e = max(e, s + MIN); hold = e
    if lock_captions:
        # Start a little earlier when a short final phrase needs room before the cut.
        s = max(limit["start"], min(s, last_end-MIN))
        e = min(last_end, max(e, s + MIN))
        hold = e
        remaining[lid] -= 1
    lines.append(f"G\t{s:.3f}\t{e:.3f}")
    for i in g:
        highlight = max(s, words[i]["start"])
        if AUD.name in ("EP14", "EP15", "EP16", "EP17", "EP18", "EP19", "EP20", "EP21", "CrunkMir", "EP22", "EP23"):
            highlight = min(highlight, e - .001)
        lines.append(f"W\t{highlight:.3f}\t{clean(words[i]['text'])}")
    srt.append(f"{k + 1}\n{ts(s)} --> {ts(e)}\n{' '.join(clean(words[i]['text']) for i in g)}\n")
(AUD / "captions-timings.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
(AUD / "captions.srt").write_text("\n".join(srt), encoding="utf-8")
short = [round(words[g[-1]]["end"] - words[g[0]]["start"], 2) for g in groups]
print(json.dumps(dict(captions=len(groups), shortestSpoken=min(short), words=len(words))))
