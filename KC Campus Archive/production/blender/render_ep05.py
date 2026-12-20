"""Render EP05 test stills, cover angles, or the requested JPEG frame batch."""
import json
import sys
import time
import traceback
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
LOGS = HERE / "renders"
SC = bpy.context.scene


def still(path, frame):
    SC.frame_set(frame)
    SC.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def review(args):
    directory = LOGS / "review_ep05"
    directory.mkdir(exist_ok=True)
    SC.render.resolution_percentage = 34
    SC.render.image_settings.file_format = "JPEG"
    SC.render.image_settings.quality = 88
    SC.eevee.taa_render_samples = 5
    frames = [int(f) for f in args] if args else json.loads(SC["review_frames"])
    for f in frames:
        still(directory / f"f{f:04d}.jpg", f)


def cover():
    SC.render.resolution_percentage = 100
    SC.eevee.taa_render_samples = 19
    SC.render.image_settings.file_format = "PNG"
    cam = SC.camera
    cam.animation_data_clear()
    cam.data.animation_data_clear()
    key_light = bpy.data.objects["SnackGolemBounce"].data
    key_light.animation_data_clear()
    coats = bpy.data.materials["KC_Eyes"].node_tree.nodes["Idx"]
    teeth = bpy.data.materials["KC_Mouth"].node_tree.nodes["Idx"]
    coats.id_data.animation_data_clear()
    teeth.id_data.animation_data_clear()
    coats.outputs[0].default_value = 5
    teeth.outputs[0].default_value = 5
    from math import radians
    hero = bpy.data.objects["KC_Root"]
    can = bpy.data.objects["ColdRootBeerCan"]
    for ob in [can, *can.children_recursive]:
        ob.animation_data_clear()
    look = bpy.data.objects["KC_Head"]
    look.animation_data_clear()
    look.rotation_euler = (radians(-9), 0, radians(6))
    for i, (pos, target, lens, red, frame) in enumerate((
        ((-0.97,-3.48,1.80),(-0.44,0.73,1.43),20.0,139,20),
        ((0.30,-3.44,1.72),(0.12,1.05,1.58),24.0,150,int(SC["cover_frame"])+2),
    ), start=1):
        if i == 1:
            hero.animation_data_clear()
            hero.location=(-1.27,-0.69,0)
            hero.rotation_euler.z=radians(22)
            can.location=(-1.30,-0.76,2.03)
            can.rotation_euler=(radians(77), radians(41), radians(-31))
            can.scale=(1.70,)*3
        for ob in [can, *can.children_recursive]:
            ob.hide_render=i!=1
            ob.hide_viewport=i!=1
        cam.location=pos
        cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=lens
        key_light.energy=red
        still(LOGS / f"cover_ep05_raw_{i}.png", frame)


def intact(path):
    try:
        with path.open("rb") as f:
            if path.stat().st_size < 1000:
                return False
            f.seek(-2, 2)
            return f.read(2) == b"\xff\xd9"
    except FileNotFoundError:
        return False


def frames(args, log):
    output, start, end = Path(args[0]), int(args[1]), int(args[2])
    scale = int(args[3]) if len(args) > 3 else 67
    samples = int(args[4]) if len(args) > 4 else 6
    output.mkdir(parents=True, exist_ok=True)
    while start <= end and intact(output / f"f{start:04d}.jpg"):
        start += 1
    if start > end:
        log.write("Requested frames already exist.\n")
        return
    SC.frame_start, SC.frame_end = start, end
    SC.render.resolution_percentage = scale
    SC.eevee.taa_render_samples = samples
    SC.render.image_settings.file_format = "JPEG"
    SC.render.image_settings.quality = 90
    SC.render.filepath = str(output / "f")
    SC.render.use_file_extension = True
    SC.render.use_overwrite = False
    if not intact(output / f"f{start:04d}.jpg"):
        # A crashed Blender process can leave the trailing JPEG incomplete.
        (output / f"f{start:04d}.jpg").unlink(missing_ok=True)
    first = time.monotonic()
    log.write(f"Rendering {start}-{end} at {scale}%, {samples} samples\n")
    bpy.ops.render.render(animation=True)
    missing=[f for f in range(start,end+1) if not intact(output/f"f{f:04d}.jpg")]
    if missing:
        raise RuntimeError(f"Incomplete frame range, first missing {missing[0]}")
    log.write(f"Verified {start}-{end} in {time.monotonic()-first:.1f}s\n")


args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ["review"]
mode=args[0]
with (LOGS/f"ep05_{mode}.log").open("a",encoding="utf-8",buffering=1) as log:
    try:
        log.write(f"START {mode}\n")
        if mode == "cover":
            cover()
        elif mode == "review":
            review(args[1:])
        elif mode == "frames":
            frames(args[1:],log)
        else:
            raise SystemExit("Expected cover, review or frames")
        log.write("OK\n")
    except Exception:
        log.write(traceback.format_exc())
        raise
