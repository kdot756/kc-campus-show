"""Make a labeled contact sheet from a video or a folder of rendered stills."""

import argparse
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


def build_sheet(paths, labels, output, title, columns, width=200):
    rows = (len(paths) + columns - 1) // columns
    thumb_height = round(width * 16 / 9)
    header, label_height, gap = 54, 26, 12
    canvas = Image.new(
        "RGB",
        (gap + columns * (width + gap), header + gap + rows * (thumb_height + label_height + gap)),
        "#151923",
    )
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()
    draw.text((gap, 18), title, fill="white", font=font)
    for i, (path, label) in enumerate(zip(paths, labels)):
        x = gap + (i % columns) * (width + gap)
        y = header + gap + (i // columns) * (thumb_height + label_height + gap)
        with Image.open(path) as source:
            thumb = ImageOps.fit(source.convert("RGB"), (width, thumb_height), method=Image.Resampling.LANCZOS)
        canvas.paste(thumb, (x, y))
        draw.text((x, y + thumb_height + 5), label, fill="white", font=font)
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output, quality=88, optimize=True)
    print(f"{output} ({len(paths)} images)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--video", type=Path)
    source.add_argument("--stills", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--title", required=True)
    parser.add_argument("--columns", type=int, default=6)
    parser.add_argument("--seconds", type=int, default=2, help="Interval for video frames")
    args = parser.parse_args()
    if args.video:
        with tempfile.TemporaryDirectory(prefix="kc-contact-") as directory:
            pattern = str(Path(directory) / "frame-%03d.jpg")
            subprocess.run(
                ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(args.video),
                 "-vf", f"fps=1/{args.seconds},scale=200:-1", "-q:v", "3", pattern],
                check=True,
            )
            paths = sorted(Path(directory).glob("frame-*.jpg"))
            if not paths:
                raise SystemExit("No frames extracted")
            labels = [f"{i * args.seconds:02d}s" for i in range(len(paths))]
            build_sheet(paths, labels, args.output, args.title, args.columns)
    else:
        paths = sorted(args.stills.glob("*.jpg")) + sorted(args.stills.glob("*.png"))
        if not paths:
            raise SystemExit("No stills found")
        build_sheet(paths, [p.stem for p in paths], args.output, args.title, args.columns)


if __name__ == "__main__":
    main()
