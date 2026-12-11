"""Render Carol's Ninja Ambush review stills or a frame batch."""
import hashlib
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
SCENE = bpy.context.scene
args = sys.argv[sys.argv.index("--") + 1:]
mode = args[0]


def intact(path):
    if not path.is_file() or path.stat().st_size < 1000:
        return False
    with path.open("rb") as handle:
        handle.seek(-2, 2)
        return handle.read(2) == b"\xff\xd9"


if SCENE.get("edition") != "CarolNinja":
    raise ValueError("Load the saved Carol's Ninja Ambush scene.")
SCENE.eevee.taa_render_samples = 16 if mode == "batch" else 8
SCENE.render.image_settings.file_format = "JPEG"
SCENE.render.image_settings.quality = 92
SCENE.render.resolution_percentage = 100 if mode == "batch" else 50

LOG = HERE / "renders" / "EP22" / "render.log"

def note(text):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as handle:
        handle.write(text + "\n")


if mode == "motion":
    folder = HERE / "renders" / "EP22" / "motion"
    folder.mkdir(parents=True, exist_ok=True)
    SCENE.eevee.taa_render_samples = 4
    SCENE.render.resolution_percentage = 30
    for start, stop in ((1,36),(160,200),(490,545),(780,820),(1110,1150),(1455,1530),(1670,1745)):
        for frame in range(start, stop):
            SCENE.frame_set(frame)
            SCENE.render.filepath = str(folder / f"f{frame:04d}.jpg")
            bpy.ops.render.render(write_still=True)
elif mode == "review":
    folder = HERE / "renders" / "EP22" / "review"
    folder.mkdir(parents=True, exist_ok=True)
    frames = [int(f) for f in args[1].split(",")]
    for frame in frames:
        SCENE.frame_set(frame)
        SCENE.render.filepath = str(folder / f"f{frame:04d}.jpg")
        bpy.ops.render.render(write_still=True)
elif mode == "batch":
    start, stop = (int(n) for n in args[1:3])
    with open(bpy.data.filepath, "rb") as scene_file:
        revision = hashlib.file_digest(scene_file, "sha256").hexdigest()[:12]
    folder = HERE / ("frames_ep22_carol_" + revision)
    folder.mkdir(parents=True, exist_ok=True)
    SCENE.frame_start, SCENE.frame_end = start, stop
    SCENE.render.use_file_extension = True
    SCENE.render.use_overwrite = False
    SCENE.render.filepath = str(folder / "f")
    missing = [f for f in range(start, stop + 1) if not intact(folder / f"f{f:04d}.jpg")]
    for frame in missing:
        path = folder / f"f{frame:04d}.jpg"
        if path.is_file():
            path.unlink()
    note(f"batch {start}-{stop} missing {len(missing)} from {missing[0] if missing else '-'}")
    for frame in missing:
        try:
            SCENE.frame_set(frame)
            SCENE.render.filepath = str(folder / f"f{frame:04d}.jpg")
            bpy.ops.render.render(write_still=True)
            note(f"frame {frame} ok")
        except Exception as exc:
            note(f"frame {frame} FAILED {exc}")
            raise
    if any(not intact(folder / f"f{f:04d}.jpg") for f in range(start, stop + 1)):
        raise RuntimeError(f"Incomplete render for {start}-{stop}.")
else:
    raise ValueError(mode)
