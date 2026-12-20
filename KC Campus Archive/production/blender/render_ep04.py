"""Render the EP04 review sheet, cover angles, or resumable frame range."""
import json
import sys
import time
import traceback
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
RENDERS = ROOT / "renders"
SCENE = bpy.context.scene


def render(path, frame):
    SCENE.frame_set(frame)
    SCENE.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def cover():
    SCENE.render.resolution_percentage = 100
    SCENE.eevee.taa_render_samples = 20
    SCENE.render.image_settings.file_format = "PNG"
    camera = SCENE.camera
    camera.animation_data_clear()
    camera.data.animation_data_clear()
    times = json.loads(SCENE["cover_frames"])
    bounds = [
        ((-0.04, -2.48, 1.31), (0.0, 0.03, 1.14), 22),
        ((0.38, -2.52, 1.41), (0.02, 0.01, 1.13), 22.5),
    ]
    for i, (frame, (pos, target, focal_length)) in enumerate(zip(times, bounds)):
        SCENE.frame_set(frame)
        camera.location = pos
        camera.rotation_euler = (Vector(target) - camera.location).to_track_quat('-Z', 'Y').to_euler()
        camera.data.lens = focal_length
        flash = bpy.data.objects["Fusion_Glow"]
        flash.data.animation_data_clear()
        flash.data.energy = 91 if i == 0 else 57
        glow = bpy.data.objects["RoomRearGlow"].data
        glow.color = (0.51, 0.18, 1.0)
        glow.energy = 370 if i == 0 else 230
        render(RENDERS / f"cover_ep04_raw_{i+1}.png", frame)


def sheet():
    SCENE.render.resolution_percentage = 34
    SCENE.eevee.taa_render_samples = 4
    SCENE.render.image_settings.file_format = "JPEG"
    SCENE.render.image_settings.quality = 88
    dest = RENDERS / "review_ep04"
    dest.mkdir(exist_ok=True)
    for frame in json.loads(SCENE["review_frames"]):
        render(dest / f"f{frame:04}.jpg", frame)


def animation(log, args):
    SCENE.render.resolution_percentage = int(args[3]) if len(args) > 3 else 67
    SCENE.eevee.taa_render_samples = 5
    if len(args) > 5 and args[5] == "direct":
        SCENE.render.use_compositing = False
    SCENE.render.image_settings.file_format = "JPEG"
    SCENE.render.image_settings.quality = 93
    stride = int(args[4]) if len(args) > 4 else 1
    folder = args[6] if len(args) > 6 else ("frames_ep04" if stride == 1 else "frames_ep04_proxy")
    dest = ROOT / folder
    dest.mkdir(exist_ok=True)
    f0 = int(args[1]) if len(args) > 1 else SCENE.frame_start
    f1 = int(args[2]) if len(args) > 2 else SCENE.frame_end
    began, n = time.monotonic(), 0
    for frame in range(f0, f1 + 1, stride):
        path = dest / f"f{(frame-1)//stride+1:04}.jpg"
        if path.exists():
            with path.open("rb") as file:
                if path.stat().st_size > 1000:
                    file.seek(-2, 2)
                    if file.read(2) == b"\xff\xd9":
                        continue
        render(path, frame)
        n += 1
        if n in (1, 5, 10) or n % 25 == 0:
            log.write(f"frame {frame}/{f1}, {n} rendered, {(time.monotonic()-began)/n:.2f} s/frame\n")
            log.flush()
    log.write(f"DONE {f0}-{f1}, {(time.monotonic()-began)/60:.2f} min\n")


args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ["frames"]
mode = args[0]
with (RENDERS / f"ep04_{mode}.log").open("a", encoding="utf-8", buffering=1) as log:
    try:
        log.write(f"START {mode} {args[1:]}\n")
        if mode == "review":
            sheet()
        elif mode == "cover":
            cover()
        else:
            animation(log, args)
        log.write("OK\n")
    except Exception:
        log.write(traceback.format_exc())
        raise
