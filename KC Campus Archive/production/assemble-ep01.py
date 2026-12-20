"""Final assembly for KC Campus Show EP01 "The Master Key":
Blender frames (production/blender/frames, 720x1280 @30) -> 1080x1920 lanczos with the KC Story Mode opening bounce-in,
pop-up captions (caption-frames.exe, Berlin Sans FB Demi Bold, highlight #9D2BFF portal violet) at ~62% height,
Audio/EP01/EP01-mix.wav (voice + music + SFX) at -14 LUFS, then the cover as the last 8 frames (Shorts can't take
custom thumbnails before YPP).  Usage: assemble-ep01.py [--preview SECONDS] [--nocover]"""
import subprocess, json, sys, hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
EP = HERE.parent
AUD = EP / "Audio" / "EP01"
FR = HERE / "blender" / "frames_v2"
OUTDIR = EP / "Videos" / "EP01"; OUTDIR.mkdir(parents=True, exist_ok=True)
FFMPEG = "C:/Users/kenda/AppData/Local/Programs/Stremio/ffmpeg.exe"
CAPTIONS = r"C:\Users\kenda\Desktop\Side Hussle\Youtube\Reddit Stories\_scraper\caption-frames.exe"
FONT = r"C:\Windows\Fonts\BRLNSDB.TTF"   # Berlin Sans FB Demi Bold: never used on any channel (only auditioned once)
COLOR = "#9D2BFF"                         # portal violet: not in any caption log
SIZE, W, H, FPS = 104, 1080, 1920, 30
CAP_H = 760; CAP_Y = int(H * .62 - CAP_H / 2)
Z = '(1+0.32*exp(-6.5*t)*abs(cos(11*t)))'
BOUNCE = f"scale=w='trunc({W}*{Z}/2)*2':h='trunc({H}*{Z}/2)*2':eval=frame:flags=bicubic,crop={W}:{H},setsar=1"

nframes = len(list(FR.glob("f*.png")))
T = nframes / FPS
if "--preview" in sys.argv:
    T = min(T, float(sys.argv[sys.argv.index("--preview") + 1]))
name = "KC-Campus-Show-EP01-The-Master-Key"
out = OUTDIR / ("preview.mp4" if "--preview" in sys.argv else f"{name}-nocover.mp4")
mix = OUTDIR / "mix-14lufs.wav"
subprocess.run([FFMPEG, "-nostdin", "-loglevel", "error", "-i", str(AUD / "EP01-mix.wav"), "-af",
                "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", "-t", f"{T:.3f}", "-ac", "2", "-c:a", "pcm_s16le", "-y", str(mix)], check=True)
cap = subprocess.Popen([CAPTIONS, str(AUD / "captions-timings.tsv"), "-", f"{T:.3f}", str(FPS), FONT, "0", str(W), str(CAP_H), str(SIZE), COLOR],
                       stdout=subprocess.PIPE)
cmd = [FFMPEG, "-nostdin", "-loglevel", "error", "-framerate", str(FPS), "-start_number", "1", "-i", str(FR / "f%04d.png"),
       "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{CAP_H}", "-r", str(FPS), "-i", "-", "-i", str(mix),
       "-filter_complex", f"[0:v]scale={W}:{H}:flags=lanczos,setsar=1,{BOUNCE}[bg];[bg][1:v]overlay=0:{CAP_Y}:format=auto,format=yuv420p[v]",
       "-map", "[v]", "-map", "2:a", "-t", f"{T:.3f}", "-c:v", "h264_mf", "-b:v", "14M", "-g", "60",
       "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-y", str(out)]
subprocess.run(cmd, stdin=cap.stdout, check=True); cap.stdout.close(); cap.wait()
final = out
if "--preview" not in sys.argv and "--nocover" not in sys.argv:
    cover = OUTDIR / "cover" / "Short-cover.png"
    if cover.exists():
        final = OUTDIR / f"{name}.mp4"
        subprocess.run([FFMPEG, "-nostdin", "-loglevel", "error", "-i", str(out), "-loop", "1", "-framerate", str(FPS), "-t", f"{8 / FPS:.4f}", "-i", str(cover),
                        "-f", "lavfi", "-t", f"{8 / FPS:.4f}", "-i", "anullsrc=r=48000:cl=stereo",
                        "-filter_complex", f"[1:v]scale={W}:{H},setsar=1,format=yuv420p,fps={FPS}[c];[0:v][0:a][c][2:a]concat=n=2:v=1:a=1[v][a]",
                        "-map", "[v]", "-map", "[a]", "-c:v", "h264_mf", "-b:v", "14M", "-g", "60", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", "-y", str(final)], check=True)
rep = dict(output=final.name, seconds=round(T, 3), frames=nframes, fps=FPS, size=[W, H], captionFont=FONT, captionColor=COLOR,
           captionSize=SIZE, sha256=hashlib.sha256(final.read_bytes()).hexdigest())
if "--preview" not in sys.argv:
    (OUTDIR / "render-report.json").write_text(json.dumps(rep, indent=2))
print(json.dumps(rep))
