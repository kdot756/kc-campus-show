"""Encode the revised choreography clips with their matching episode audio."""

import argparse
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
FFMPEG = Path(r"ffmpeg")


def encode(segment, output, mix):
    start = (segment["first"] - 1) / 30
    duration = (segment["end"] - segment["first"]) / 30
    command = [str(FFMPEG), "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe",
               "-framerate", "15", "-c:v", "mjpeg", "-i", "pipe:0", "-ss", f"{start:.6f}", "-i", str(mix),
               "-t", f"{duration:.6f}", "-vf", "scale=540:960:flags=lanczos,setsar=1,format=yuv420p",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-threads", "4",
               "-c:a", "aac", "-b:a", "128k", str(output)]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as ffmpeg:
        with ffmpeg.stdin as stream:
            for name in segment["frames"]:
                stream.write(Path(name).read_bytes())
        if ffmpeg.wait():
            raise RuntimeError(f"{segment['label']} failed to encode.")


def sheet(segment, output):
    frames = segment["frames"]
    indices = [round((len(frames) - 1) * i / 11) for i in range(12)]
    image = Image.new("RGB", (984, 598), "#1E252C")
    draw = ImageDraw.Draw(image)
    for n, index in enumerate(indices):
        x, y = n % 6 * 164, n // 6 * 299
        with Image.open(frames[index]) as frame:
            image.paste(frame.resize((156, 277), Image.Resampling.LANCZOS), (x + 4, y + 3))
        draw.text((x + 5, y + 282), f"{(segment['first'] + 2 * index - 1) / 30:.2f}s", fill="white")
    image.save(output, quality=90)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("episode", nargs="?", choices=("EP09", "EP10"), default="EP09")
    episode = parser.parse_args().episode
    report = ROOT / "production" / "blender" / "renders" / episode / "motion-review"
    mix = ROOT / "Audio" / episode / f"{episode}-mix.wav"
    segments = json.loads((report / "clips.json").read_text(encoding="utf-8"))
    outputs = []
    for index, segment in enumerate(segments, 1):
        clip = report / f"{index:02d}.mp4"
        encode(segment, clip, mix)
        sheet(segment, report / f"sequence-{index:02d}.jpg")
        outputs.append(clip)
    concat = report / "clips.ffconcat"
    paths = [file.as_posix().replace("'", "'\\''") for file in outputs]
    concat.write_text("ffconcat version 1.0\n" + "".join(f"file '{path}'\n" for path in paths), encoding="utf-8")
    output = report / ("EP09 revised choreography.mp4" if episode == "EP09" else "EP10 choreography.mp4")
    subprocess.run([str(FFMPEG), "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
                    "-i", str(concat), "-c", "copy", "-movflags", "+faststart", str(output)], check=True)
    print(output)


if __name__ == "__main__":
    main()
