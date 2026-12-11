"""Encode the upload, cover-free master and phone preview from the EP04 frames."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
AUD = ROOT / "Audio" / "EP04"
FRAMES = ROOT / "production" / "blender" / "frames_ep04"
FFMPEG = Path(r"ffmpeg")
CAPTION_BIN = Path(r"/opt/kc/Youtube/Reddit Stories/_scraper/caption-frames.exe")
FONT = r"/opt/kc/fonts/ariblk.ttf"
HIGHLIGHT = "#59E4E9"
TITLE = "KC-Campus-Show-EP04-The-Roommate-Agreement"
FPS = 30
WIDTH, HEIGHT = 1080, 1920
CAP_H, CAP_SIZE = 480, 88
CAP_Y = round(HEIGHT * 0.62 - CAP_H / 2)
ENCODE = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-threads", "5",
          "-pix_fmt", "yuv420p", "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709",
          "-color_trc", "bt709", "-color_range", "tv", "-chroma_sample_location", "left"]


def ff(*args, capture=False, stdin=None):
    command = [str(FFMPEG), "-nostdin", "-hide_banner", "-loglevel", "info" if capture else "error", "-y"]
    result = subprocess.run(command + [str(x) for x in args], check=True, stdin=stdin,
                            text=capture, capture_output=capture)
    return result.stderr if capture else None


def loudnorm(wav, pan):
    base = "loudnorm=I=-14:TP=-1.5:LRA=11"
    output = ff("-i", wav, "-af", pan + base + ":print_format=json", "-f", "null", "NUL", capture=True)
    measured = json.loads(re.findall(r"\{[^{}]+\}", output)[-1])
    fields = (("I", "i"), ("TP", "tp"), ("LRA", "lra"), ("thresh", "thresh"))
    return base + "".join(f":measured_{k}={measured[f'input_{scalar}']}" for k, scalar in fields) + ":linear=true"


def make_master(path, duration, fps):
    audio = AUD / "EP04-mix.wav"
    mix = ROOT / "Videos" / "EP04" / "mix-14lufs.wav"
    pan = "pan=stereo|c0=0.707*c0|c1=0.707*c0,"
    ff("-i", audio, "-af", pan + loudnorm(audio, pan) + ",aresample=48000",
       "-t", f"{duration:.7f}", "-c:a", "pcm_s16le", mix)
    cap = subprocess.Popen([str(CAPTION_BIN), str(AUD / "captions-timings.tsv"), "-",
                            f"{duration + 0.05:.7f}", str(FPS), FONT, "0", str(WIDTH),
                            str(CAP_H), str(CAP_SIZE), HIGHLIGHT], stdout=subprocess.PIPE)
    zoom = "1+0.15*exp(-7*t)*abs(cos(11*t))"
    graph = (f"[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=0.08,scale={WIDTH}:{HEIGHT}:flags=lanczos:out_range=tv,format=yuv420p,"
             f"scale=w='trunc({WIDTH}*({zoom})/2)*2':h='trunc({HEIGHT}*({zoom})/2)*2':eval=frame:flags=bicubic,"
             f"crop={WIDTH}:{HEIGHT},setsar=1[bg];"
             f"[bg][1:v]overlay=0:{CAP_Y}:format=auto:eof_action=pass,format=yuv420p[v]")
    try:
        ff("-framerate", fps, "-start_number", 1, "-i", FRAMES / "f%04d.jpg", "-thread_queue_size", 16,
           "-f", "rawvideo", "-pixel_format", "bgra", "-video_size", f"{WIDTH}x{CAP_H}", "-framerate", FPS, "-i", "-",
           "-i", mix, "-filter_complex_threads", 3, "-filter_complex", graph,
           "-map", "[v]", "-map", "2:a", "-t", f"{duration:.7f}", *ENCODE, "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", path, stdin=cap.stdout)
    finally:
        cap.stdout.close()
        cap.wait()


def finish(final, master, cover, duration):
    clip = ROOT / "Videos" / "EP04" / "cover-tail.mp4"
    cover_length = 8 / FPS
    ff("-loop", 1, "-framerate", FPS, "-i", cover, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
       "-t", f"{cover_length:.8f}", "-vf", "setsar=1,format=yuv420p", *ENCODE, "-c:a", "aac",
       "-b:a", "192k", "-movflags", "+faststart", clip)
    playlist = clip.with_suffix(".ffconcat")
    names = (master.as_posix(), clip.as_posix())
    quoted = [name.replace("'", "'\\''") for name in names]
    playlist.write_text(f"ffconcat version 1.0\nfile '{quoted[0]}'\nduration {duration:.7f}\nfile '{quoted[1]}'\n",
                        encoding="utf-8")
    ff("-f", "concat", "-safe", 0, "-i", playlist, "-c", "copy", "-movflags", "+faststart", final)


def verify(final, duration, cover):
    output = ff("-i", final, "-af", "ebur128=peak=true", "-f", "null", "NUL", capture=True)
    lufs = float(re.findall(r"\bI:/s*(-?[./d]+) LUFS", output)[-1])
    peak = float(re.findall(r"\bPeak:/s*(-?[./d]+) dBFS", output)[-1])
    frames = int(re.findall(r"frame=\s*(\d+)\s", output)[-1])
    program_frames = round(duration * FPS)
    if frames != program_frames + 8 or f"{WIDTH}x{HEIGHT}" not in output:
        raise RuntimeError(f"Received {frames} frames, expected {program_frames + 8} at {WIDTH}x{HEIGHT}")
    from PIL import ImageChops, ImageStat
    verify_dir = ROOT / "Videos" / "EP04" / "cover-verify"
    verify_dir.mkdir(exist_ok=True)
    threshold = (program_frames-1) / FPS - 0.010
    ff("-i", final, "-vf", f"select=gte(t\\,{threshold:.7f}),scale=270:480",
       "-fps_mode", "passthrough", verify_dir / "tail-%02d.png")
    with Image.open(cover) as still:
        reference = still.convert("RGB").resize((270, 480), Image.Resampling.BICUBIC)
    deltas = []
    for frame in range(1, 10):
        with Image.open(verify_dir / f"tail-{frame:02d}.png") as im:
            diff = ImageChops.difference(im.convert("RGB"), reference)
            deltas.append(sum(ImageStat.Stat(diff).mean) / 3)
    cover_error = max(deltas[1:])
    if deltas[0] < 12 or cover_error > 10 or abs(lufs + 14) > 1.0:
        raise RuntimeError(f"Review final encode: cover mean error {cover_error:.2f}, loudness {lufs:.1f}")
    return frames, lufs, peak, cover_error


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path, nargs="?", default=ROOT / "Videos" / "EP04")
    parser.add_argument("--source-fps", type=int, default=30)
    args = parser.parse_args()
    out = args.out.resolve()
    timeline = json.loads((AUD / "timeline.json").read_text(encoding="utf-8"))
    frame_count = round(timeline["duration"] * FPS)
    duration = frame_count / FPS
    required = round(timeline["duration"] * args.source_fps)
    missing = [number for number in range(1, required + 1) if not (FRAMES / f"f{number:04d}.jpg").is_file()]
    if missing:
        raise SystemExit("Missing required frames " + ", ".join(map(str, missing[:12])))
    master = out / f"{TITLE}-nocover.mp4"
    final = out / f"{TITLE}.mp4"
    cover = out / "cover" / "Short-cover.png"
    make_master(master, duration, args.source_fps)
    finish(final, master, cover, duration)
    frames, loudness, peak, delta = verify(final, duration, cover)
    preview = out / "EP04 phone preview.mp4"
    ff("-i", final, "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264",
       "-preset", "veryfast", "-crf", 24, "-threads", 5, "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", preview)
    with final.open("rb") as file:
        sha256 = hashlib.file_digest(file, "sha256").hexdigest()
    report = {
        "output": final.name, "seconds": round(duration + 8 / FPS, 3), "frames": frames, "fps": FPS,
        "size": [WIDTH, HEIGHT], "loudnessLUFS": loudness, "truePeakDBTP": peak, "finalCoverFrames": 8,
        "coverFrameMaxMeanColorError": round(delta, 2), "captionFont": "Arial Black",
        "captionColor": HIGHLIGHT, "captionSize": CAP_SIZE, "sourceFps": args.source_fps,
        "sha256": sha256,
    }
    (out / "render-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
