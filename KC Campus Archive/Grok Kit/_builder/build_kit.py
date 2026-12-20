"""Builds the Grok kit: a Linux-ready copy of the KC Campus Show pipeline (originals untouched)."""
import re, shutil, sys, zipfile
from pathlib import Path

YT = Path(r"C:\Users\kenda\Desktop\Side Hussle\Youtube")
SHOW = YT / "Shorts Rebrand" / "KC Campus Show"
OUTDIR = SHOW / "Grok Kit"
STAGE = Path(sys.argv[1])            # scratch staging folder
EXTRA = Path(sys.argv[2])            # folder with hand-written kit files
if STAGE.exists():
    shutil.rmtree(STAGE)
K = STAGE / "kc"                     # becomes /opt/kc on Grok's machine

def copy(src, rel):
    dst = K / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)

SKIP_DIRS = {"__pycache__", "renders"}
SKIP_EXT = {".blend", ".blend1", ".mp4", ".wav", ".mp3", ".jpg", ".zip"}
# production/: code, configs, docs and face textures; no scenes, frames, renders or audio
for p in (SHOW / "production").rglob("*"):
    if not p.is_file():
        continue
    rel = p.relative_to(SHOW)
    parts = set(rel.parts)
    if parts & SKIP_DIRS or any(x.startswith("frames_") for x in rel.parts):
        continue
    if p.suffix.lower() in SKIP_EXT:
        continue
    if p.suffix.lower() == ".png" and "tex" not in rel.parts:
        continue
    copy(p, Path("Youtube/Shorts Rebrand/KC Campus Show") / rel)
(K / "Youtube/Shorts Rebrand/KC Campus Show/production/blender/renders").mkdir(parents=True, exist_ok=True)

show_rel = Path("Youtube/Shorts Rebrand/KC Campus Show")
for name in ["CODEX_HANDOFF.md", "CODEX - Creative Standard v2 (Dec 2026).md", "GEMINI_HANDOFF.md",
             "Channel Audit + Gameplan - Dec 2026.md"]:
    copy(SHOW / name, show_rel / name)
for p in (SHOW / "Agent Instructions").iterdir():
    if p.is_file() and not p.stem.endswith("_1"):
        copy(p, show_rel / "Agent Instructions" / p.name)
for p in (SHOW / "Scripts").rglob("*.md"):
    copy(p, show_rel / p.relative_to(SHOW))
for name in ["sources.json", "voices.json", "timeline.json", "script-lines.json", "processing-script.md"]:
    if (SHOW / "Audio/EP33" / name).exists():
        copy(SHOW / "Audio/EP33" / name, show_rel / "Audio/EP33-example" / name)
for p in (SHOW / "Audio/voice-presets").iterdir():
    copy(p, show_rel / "Audio/voice-presets" / p.name)
copy(SHOW / "Videos/EP03/UPLOAD - EP03 The Fire Drill.md", show_rel / "Videos/EP03/UPLOAD - EP03 The Fire Drill.md")
for p in (SHOW / "Videos/EP33").glob("*.md"):
    copy(p, show_rel / "Videos/EP33" / p.name)
copy(SHOW / "Videos/EP12/check/final-master-contact.jpg", show_rel / "Videos/EP12/check/final-master-contact.jpg")

copy(YT / "_voice-lab/voice-script.py", "Youtube/_voice-lab/voice-script.py")
copy(YT / "Reddit Stories/_scraper/caption-frames.cs", "Youtube/Reddit Stories/_scraper/caption-frames.cs")
remake = Path("Youtube/Shorts Rebrand/Claude-Remake-Kit/Episodes/06-phone-predicts-future/production")
for name in ["make-cover.py", "tag-research.py"]:
    copy(YT / "Shorts Rebrand" / remake.relative_to("Youtube/Shorts Rebrand") / name, remake / name)

# hand-written Linux pieces
for p in EXTRA.rglob("*"):
    if p.is_file():
        copy(p, p.relative_to(EXTRA))

# ---- "Meer" fix: the script and captions say Mir, the voice take says Meer (same trick as Urkel/Erkle) ----
cl = K / show_rel / "production/cut-lines.py"
t = cl.read_text(encoding="utf-8")
old = """norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())"""
assert old in t, "cut-lines norm line changed"
t = t.replace(old, """ALIAS = {"meer": "mir", "meers": "mirs", "meer's": "mir's", "erkle": "urkel"}   # spoken spelling -> script spelling
norm = lambda w: (lambda n: ALIAS.get(n, n))(re.sub(r"[^a-z0-9']", "", w.lower()))""")
cl.write_text(t, encoding="utf-8")
ce = K / show_rel / "production/captions-ep33.py"
t = ce.read_text(encoding="utf-8")
old = "spoken=[w.replace('Urkel','Erkle') for w in tokens]"
assert old in t, "captions-ep33 spoken line changed"
t = t.replace(old, "spoken=[('Meer'+w[3:] if w.startswith('Mir') and not w[3:4].isalpha() else w).replace('Urkel','Erkle') for w in tokens]")
ce.write_text(t, encoding="utf-8")

# ---- path rewrite (Windows -> /opt/kc) on code files only ----
PATH_RE = re.compile(r"""[A-Za-z]:(?:\\\\|\\|/)[^"'\n`]*""")
def fix_path(m):
    s = re.sub(r"\\\\|\\", "/", m.group(0))
    low = s.lower()
    if low.endswith("stremio/ffmpeg.exe"):
        return "ffmpeg"
    if low.endswith("_scraper/yt-dlp.exe"):
        return "yt-dlp"
    if "windowsapps" in low:
        return s
    s = s.replace(".venv/Scripts/python.exe", ".venv/bin/python")
    s = re.sub(r"^C:/Users/kenda/Desktop/Side Hussle/Youtube", "/opt/kc/Youtube", s, flags=re.I)
    s = re.sub(r"^C:/Windows/Fonts/", "/opt/kc/fonts/", s, flags=re.I)
    return s

changed, leftovers = 0, []
for p in K.rglob("*"):
    if p.suffix.lower() not in {".py", ".ps1", ".json"} or not p.is_file():
        continue
    t = p.read_text(encoding="utf-8", errors="surrogateescape")
    n = PATH_RE.sub(fix_path, t)
    if p.name == "complete-epNN.ps1":
        n = n.replace("& powershell.exe @Options", "& pwsh @Options")
    if n != t:
        p.write_text(n, encoding="utf-8", errors="surrogateescape")
        changed += 1
    for m in re.finditer(r"[A-Za-z]:/(?:Users|Windows|Program)", n):
        leftovers.append(str(p.relative_to(K)))
        break
print("files rewritten:", changed)
print("files still holding Windows paths:", len(set(leftovers)))
for l in sorted(set(leftovers)):
    print("  ", l)

OUTDIR.mkdir(exist_ok=True)
z = OUTDIR / "KC-Campus-Show-Grok-Kit.zip"
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
    for p in sorted(K.rglob("*")):
        if p.is_file():
            info = zipfile.ZipInfo.from_file(p, "kc/" + p.relative_to(K).as_posix())
            if p.suffix in {".sh"} or p.name == "caption-frames.exe":
                info.external_attr = (0o100755 << 16)
            info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, p.read_bytes())
print("zip:", z, round(z.stat().st_size / 1e6, 1), "MB")
