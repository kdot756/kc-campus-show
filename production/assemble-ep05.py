"""Encode the upload, cover-free master and phone preview from a KC Campus Show frame sequence."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
FFMPEG = Path(r"ffmpeg")
CAPTION_BIN = Path(r"/opt/kc/Youtube/Reddit Stories/_scraper/caption-frames.exe")
EPISODES = {
    "EP05": ("The-3-AM-Vending-Machine-Boss", r"/opt/kc/fonts/impact.ttf", "Impact", "#FFD24F"),
    "EP06": ("The-Mandatory-Hall-Meeting", r"/opt/kc/fonts/FRADMCN.TTF", "Franklin Gothic Demi Cond", "#C69CFF"),
    "EP07": ("The-60-Second-Room-Check", r"/opt/kc/fonts/ariblk.ttf", "Arial Black", "#67EACE"),
    "EP08": ("The-Cursed-Dorm-Group-Chat", r"/opt/kc/fonts/seguibl.ttf", "Segoe UI Black", "#FF8068"),
    "EP09": ("The-Off-Campus-Energy-Drink", r"/opt/kc/fonts/verdanab.ttf", "Verdana Bold", "#B6F34D"),
    "EP10": ("The-Confidence-Chip", r"/opt/kc/fonts/trebucbd.ttf", "Trebuchet MS Bold", "#FF9BD2"),
    "EP11": ("Rizz-Bootcamp", r"/opt/kc/fonts/tahomabd.ttf", "Tahoma Bold", "#81DDFF"),
    "EP12": ("The-Snow-Day", r"/opt/kc/fonts/LeelaUIb.ttf", "Leelawadee UI Bold", "#C7B9FF"),
    "EP13": ("The-Sub-Level-Laundry-Portal", r"/opt/kc/fonts/gadugib.ttf", "Gadugi Bold", "#FFA879"),
    "EP14": ("The-3-AM-Dining-Hall-Cook-Off", r"/opt/kc/fonts/FRAHV.TTF", "Franklin Gothic Heavy", "#FFE58D"),
    "EP15": ("The-900Hz-Rizz-Chip", r"/opt/kc/fonts/segoeuib.ttf", "Segoe UI Bold", "#70F4D9"),
    "EP16": ("The-Ultrasonic-Home-Run-Bat", r"/opt/kc/fonts/DUBAI-BOLD.TTF", "Dubai Bold", "#FFC477"),
    "EP17": ("The-Shadow-League-Controller", r"/opt/kc/fonts/calibrib.ttf", "Calibri Bold", "#DE92FF"),
    "EP18": ("No-Yelling-on-Game-Night", r"/opt/kc/fonts/corbelb.ttf", "Corbel Bold", "#83EFEF"),
    # Kendal: EP19 copies EP12's on-screen caption style (Leelawadee UI Bold, lilac highlight).
    "EP19": ("Shes-Going-Gang-Part-1", r"/opt/kc/fonts/LeelaUIb.ttf", "Leelawadee UI Bold", "#C7B9FF"),
    "EP20": ("Shes-Going-Gang-Part-2", r"/opt/kc/fonts/LeelaUIb.ttf", "Leelawadee UI Bold", "#C7B9FF"),
    "EP21": ("The-Midterm-All-Nighter", r"/opt/kc/fonts/bahnschrift.ttf", "Bahnschrift", "#FFBF8D"),
}
FPS = 30
WIDTH, HEIGHT = 1080, 1920
CAP_H, CAP_SIZE = 480, 88
CAP_Y = round(HEIGHT * 0.62 - CAP_H / 2)
ENCODE = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-threads", "5",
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


def ep06_cleanup(timeline, first_frame=0):
    """The darker closet shadows need a stronger spatial pass."""
    first = round(timeline["beats"]["closet_in"]*FPS) - first_frame
    last = round(timeline["beats"]["closet_out"]*FPS) - first_frame - 1
    office = f"between(n,{first},{last})"
    return (
        "format=yuv420p,"
        f"nlmeans=s=6:p=5:r=13:pc=5:rc=9:enable='not({office})',"
        f"nlmeans=s=13:p=3:r=15:pc=5:rc=9:enable='{office}',"
    )


def write_master_mix(audio, mix, duration, peak_filter="", mastering_filter=None):
    pan = "pan=stereo|c0=0.707*c0|c1=0.707*c0,"
    if mastering_filter is None:
        mastering_filter = loudnorm(audio, pan) + peak_filter + ",aresample=48000"
    ff("-i", audio, "-af", pan + mastering_filter,
       "-t", f"{duration:.7f}", "-c:a", "pcm_s16le", mix)


def make_master(path, duration, fps, frames, audio, font, highlight, source_cleanup="", encode=ENCODE,
                intro_punch=True, caption_size=CAP_SIZE, peak_filter="", video_only=False,
                mastering_filter=None):
    mix = path.parent / "mix-14lufs.wav"
    write_master_mix(audio, mix, duration, peak_filter, mastering_filter)
    cap = subprocess.Popen([str(CAPTION_BIN), str(audio.parent / "captions-timings.tsv"), "-",
                            f"{duration + 0.05:.7f}", str(FPS), font, "0", str(WIDTH),
                            str(CAP_H), str(caption_size), highlight], stdout=subprocess.PIPE)
    zoom = "1+0.15*exp(-7*t)*abs(cos(11*t))"
    punch = (f"scale=w='trunc({WIDTH}*({zoom})/2)*2':h='trunc({HEIGHT}*({zoom})/2)*2':eval=frame:flags=bicubic,"
             f"crop={WIDTH}:{HEIGHT},") if intro_punch else ""
    # Clean the rendered scene before enlarging it and before adding the caption overlay.
    graph = (f"[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=0.08,{source_cleanup}"
             f"scale={WIDTH}:{HEIGHT}:flags=lanczos:out_range=tv,format=yuv420p,"
             f"{punch}setsar=1[bg];"
             f"[bg][1:v]overlay=0:{CAP_Y}:format=auto:eof_action=pass,format=yuv420p[v]")
    audio_input = [] if video_only else ["-i", mix]
    audio_output = [] if video_only else ["-map", "2:a", "-c:a", "aac", "-b:a", "192k"]
    try:
        ff("-framerate", fps, "-start_number", 1, "-i", frames / "f%04d.jpg", "-thread_queue_size", 16,
           "-f", "rawvideo", "-pixel_format", "bgra", "-video_size", f"{WIDTH}x{CAP_H}", "-framerate", FPS, "-i", "-",
           *audio_input, "-filter_complex_threads", 3, "-filter_complex", graph,
           "-map", "[v]", "-t", f"{duration:.7f}", *encode, *audio_output,
           "-movflags", "+faststart", path, stdin=cap.stdout)
    finally:
        cap.stdout.close()
        cap.wait()


def finish(final, master, cover, duration, encode=ENCODE, *, program_audio=None):
    clip = master.parent / "cover-tail.mp4"
    cover_length = 8 / FPS
    tail_audio = ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"] if program_audio is None else []
    tail_encode = ["-c:a", "aac", "-b:a", "192k"] if program_audio is None else []
    ff("-loop", 1, "-framerate", FPS, "-i", cover, *tail_audio, "-t", f"{cover_length:.8f}",
       "-vf", "setsar=1,format=yuv420p", *encode, *tail_encode, "-movflags", "+faststart", clip)
    playlist = clip.with_suffix(".ffconcat")
    names = (master.as_posix(), clip.as_posix())
    quoted = [name.replace("'", "'\\''") for name in names]
    playlist.write_text(f"ffconcat version 1.0\nfile '{quoted[0]}'\nduration {duration:.7f}\nfile '{quoted[1]}'\n",
                        encoding="utf-8")
    if program_audio is None:
        ff("-f", "concat", "-safe", 0, "-i", playlist, "-c", "copy", "-movflags", "+faststart", final)
    else:
        # Encode one audio track across the cut so AAC priming cannot offset the program.
        samples = round((duration + cover_length) * 48000)
        ff("-f", "concat", "-safe", 0, "-i", playlist, "-i", program_audio,
           "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-af", f"apad=whole_len={samples}",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final)


def verify(final, duration, cover):
    output = ff("-i", final, "-af", "ebur128=peak=true", "-f", "null", "NUL", capture=True)
    lufs = float(re.findall(r"\bI:/s*(-?[./d]+) LUFS", output)[-1])
    peak = float(re.findall(r"\bPeak:/s*(-?[./d]+) dBFS", output)[-1])
    frames = int(re.findall(r"frame=\s*(\d+)\s", output)[-1])
    program_frames = round(duration * FPS)
    if frames != program_frames + 8 or f"{WIDTH}x{HEIGHT}" not in output:
        raise RuntimeError(f"Received {frames} frames, expected {program_frames + 8} at {WIDTH}x{HEIGHT}")
    from PIL import ImageChops, ImageStat
    verify_dir = final.parent / "cover-verify"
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
    parser.add_argument("out", type=Path, nargs="?")
    parser.add_argument("--episode", choices=EPISODES, default="EP05")
    parser.add_argument("--frames", type=Path)
    parser.add_argument("--source-fps", type=int, default=30)
    parser.add_argument("--upload-only", action="store_true")
    parser.add_argument("--reuse-picture", action="store_true",
                        help="remaster EP18 audio against the existing captioned upload picture")
    args = parser.parse_args()
    if args.reuse_picture and args.episode != "EP18":
        parser.error("--reuse-picture is available for EP18")
    episode = args.episode
    out = (args.out or ROOT / "Videos" / episode).resolve()
    frame_dir = args.frames or ROOT / "production" / "blender" / f"frames_{episode.lower()}"
    aud = ROOT / "Audio" / episode
    slug, font, face, highlight = EPISODES[episode]
    title = f"KC-Campus-Show-{episode}-{slug}"
    timeline = json.loads((aud / "timeline.json").read_text(encoding="utf-8"))
    frame_count = round(timeline["duration"] * FPS)
    duration = frame_count / FPS
    required = round(timeline["duration"] * args.source_fps)
    missing = [number for number in range(1, required + 1) if not (frame_dir / f"f{number:04d}.jpg").is_file()]
    if missing:
        raise SystemExit("Missing required frames " + ", ".join(map(str, missing[:12])))
    master = out / f"{title}-nocover.mp4"
    final = out / f"{title}.mp4"
    cover = out / "cover" / "Short-cover.png"
    cleanup = ""
    caption_size = 82 if episode in ("EP13","EP14","EP15","EP16","EP17","EP18","EP21") else CAP_SIZE
    if episode == "EP06":
        cleanup = ep06_cleanup(timeline)
    elif episode in ("EP07", "EP08", "EP09", "EP10", "EP11"):
        cleanup = "format=yuv420p,nlmeans=s=7.5:p=3:r=9:pc=3:rc=7,"
    elif episode == "EP14":
        cleanup = "format=yuv420p,nlmeans=s=5.6:p=5:r=9:pc=3:rc=5,"
    elif episode in ("EP12","EP13","EP15","EP16","EP17","EP18","EP19","EP20","EP21"):
        cleanup = "format=yuv420p,hqdn3d=1.05:0.85:0:0,"
    audio = aud / f"{episode}-mix.wav"
    # A small expansion above -9 dB raises EP15 transients after normalization.
    peak_filter = ',compand=attacks=0:decays=0:soft-knee=0.01:points=-90/-90|-9/-9|0/0.95' if episode == "EP15" else ""
    mastering_filter = None
    if episode == "EP18":
        # Preserve the dialogue dynamics and leave headroom for AAC true peaks.
        mastering_filter = ("volume=3.95dB,aresample=192000,"
                            "alimiter=limit=0.787:attack=5:release=65:level=0:latency=1,"
                            "aresample=48000")
    upload_only = args.upload_only or episode in ("EP11","EP12","EP13","EP14","EP15","EP16","EP17","EP18","EP19","EP20","EP21")
    continuous_audio = episode in ("EP16","EP17","EP18","EP19","EP20","EP21")
    encode = ENCODE.copy()
    if episode in ("EP11","EP12","EP13","EP14","EP15","EP16","EP17","EP18","EP19","EP20","EP21"):
        encode[encode.index("-preset") + 1] = "fast"
        encode[encode.index("-crf") + 1] = "17"
    if args.reuse_picture:
        if not final.is_file():
            parser.error("--reuse-picture requires an existing upload MP4")
        with TemporaryDirectory(dir=out, prefix=".assembly-") as staging:
            staged = Path(staging) / final.name
            pcm = staged.with_suffix(".wav")
            write_master_mix(audio, pcm, duration, mastering_filter=mastering_filter)
            samples = round((duration + 8 / FPS) * 48000)
            ff("-i", final, "-i", pcm, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
               "-af", f"apad=whole_len={samples}", "-c:a", "aac", "-b:a", "192k",
               "-movflags", "+faststart", staged)
            frames, loudness, peak, delta = verify(staged, duration, cover)
            staged.replace(final)
    elif upload_only:
        with TemporaryDirectory(dir=out, prefix=".assembly-") as staging:
            program = Path(staging) / "program.mp4"
            make_master(program, duration, args.source_fps, frame_dir, audio, font, highlight, cleanup, encode,
                        intro_punch=episode not in ("EP12","EP13","EP14","EP15","EP16","EP17","EP18","EP19","EP20","EP21"),
                        caption_size=caption_size, peak_filter=peak_filter, video_only=continuous_audio,
                        mastering_filter=mastering_filter)
            pcm = program.parent / "mix-14lufs.wav" if continuous_audio else None
            finish(final, program, cover, duration, encode, program_audio=pcm)
    else:
        make_master(master, duration, args.source_fps, frame_dir, audio, font, highlight, cleanup, encode)
        finish(final, master, cover, duration, encode)
    if not args.reuse_picture:
        frames, loudness, peak, delta = verify(final, duration, cover)
    if not upload_only:
        preview = out / f"{episode} phone preview.mp4"
        ff("-i", final, "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264",
           "-preset", "veryfast", "-crf", 24, "-threads", 5, "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", preview)
    with final.open("rb") as file:
        sha256 = hashlib.file_digest(file, "sha256").hexdigest()
    report = {
        "output": final.name, "seconds": round(duration + 8 / FPS, 3), "frames": frames, "fps": FPS,
        "size": [WIDTH, HEIGHT], "loudnessLUFS": loudness, "truePeakDBTP": peak, "finalCoverFrames": 8,
        "coverFrameMaxMeanColorError": round(delta, 2), "captionFont": face,
        "captionColor": highlight, "captionSize": caption_size, "sourceFps": args.source_fps,
        "sha256": sha256,
    }
    if episode in ("EP14","EP15","EP16","EP17","EP18","EP19","EP20","EP21"):
        with Image.open(frame_dir / "f0001.jpg") as source:
            report["sourceSize"] = list(source.size)
        report["pictureSeconds"] = duration
        report["upscale"] = report["sourceSize"] != report["size"]
    if continuous_audio:
        report["audioMux"] = "One AAC stream with a silent cover tail"
    if peak_filter:
        report["audioMastering"] = "Two-pass loudness normalization and light peak shaping above -9 dB."
    if mastering_filter:
        report["audioMastering"] = "Measured gain and oversampled peak limiting before AAC encoding."
    if cleanup:
        report["sourceCleanup"] = (
            "Spatial denoising before captions with a stronger pass in the office"
            if episode == "EP06" else "Spatial denoising before captions"
        )
    if episode in ("EP11","EP12","EP13","EP14","EP15","EP16","EP17","EP18","EP19","EP20","EP21"):
        report["videoEncoding"] = {"crf": int(encode[encode.index("-crf") + 1]), "preset": encode[encode.index("-preset") + 1]}
    (out / "render-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
