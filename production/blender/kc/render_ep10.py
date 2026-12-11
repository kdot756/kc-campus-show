"""Prepare render-only set batches, motion previews and cover angles."""

import json
import math
from pathlib import Path

import bpy
from mathutils import Vector

from . import anim as A, rig
from .render_ep09 import batch_sets
from .sets import area
from .sets_ep09 import aim
from .util import coll


def batch_scenery(scene):
    batch_sets(scene, (
        ("cafe", "01 Java Junction inside", lambda ob: ob.parent is None),
        ("street", "02 Main Street and Miller Hall", lambda ob: ob.parent is None),
    ))


def neutral_pose(who, location, yaw, **angles):
    root = bpy.data.objects[f"{who}_Root"]
    root.animation_data_clear()
    root.location = location
    root.rotation_euler = A.rad((0, 0, yaw))
    for name in A.PARTS:
        transform = bpy.data.objects[f"{who}_{name}"]
        transform.animation_data_clear()
        transform.rotation_euler = A.rad(angles.get(name, (0, 0, 0)))
        if name.startswith("Leg"):
            transform.location.z = .60
    return root


def cover(scene, folder, still):
    for who in ("KC", "Terry", "Maya", "Michael", "Wayne", "MrM", "Dean"):
        ob = bpy.data.objects[f"{who}_Root"]
        for part in (ob, *ob.children_recursive):
            part.animation_data_clear()
            part.hide_render = True
    neutral_pose("Mir", (14.00, .48, .007), -5, Head=(-7, -12, -10), Torso=(-7, 0, 2),
                 ArmL=(-73, -30, -8), ArmR=(-27, 25, 12))
    neutral_pose("Golem", (15.19, 2.23, .007), -11, Head=(13, 3, -4), Torso=(5, 0, -4),
                 ArmR=(-31, 25, -10), ArmL=(-24, -24, 6))
    for key, index in (("Mir_Eyes", 5), ("Mir_Mouth", 8)):
        material = bpy.data.materials.get(key)
        if material:
            material.node_tree.animation_data_clear()
            material.node_tree.nodes["Idx"].outputs[0].default_value = index
    led = bpy.data.materials["Confidence chip LED"].node_tree
    led.animation_data_clear()
    led.nodes["Emission"].inputs["Color"].default_value = (*rig.srgb("5FF6FF"), 1)
    led.nodes["Emission"].inputs["Strength"].default_value = 5.2
    head = bpy.data.objects["Mir_Head"]
    from .util import box, emit_mat, sphere
    sweat = emit_mat("Cover sweat aqua", rig.srgb("9DEBFB"), 1.6)
    electricity = emit_mat("Cover confidence chip sparks", rig.srgb("8DEEFF"), 2.5)
    props = coll("Cover light and accents")
    for x, z, rotation in ((-.215, .273, -.32), (.199, .317, .23), (.232, .233, .33)):
        drop = sphere("Cover sweat", props, .039, (x, -.168, z), sweat, head, (.59, .30, 1.35))
        drop.rotation_euler.y = rotation
    for i in range(4):
        angle = .29 + i * .85
        box("Cover chip sparks", props, (.018, .011, .027 + .005 * i),
            (-.222 - .040 * math.sin(angle), -.183, .056 + .048 * math.cos(angle)),
            electricity, head, bevel=.004, rot=(0, angle, 0))
    aim(area(props, "Cover soft lavender street fill", (12.00, -1.25, 3.60), (0, 0, 0),
             185, 4.0, (.75, .82, 1)), (14.70, 1.20, 1.60)).data.use_shadow = False
    aim(area(props, "Cover warm campus light", (17.19, -.35, 4.4), (0, 0, 0),
             122, 3.2, (1, .65, .46)), (14.57, 1.21, 1.78)).data.use_shadow = False
    camera = scene.camera
    camera.rotation_mode = "QUATERNION"
    for letter, position, target, lens in (
        ("A", (13.32, -3.37, 1.68), (14.53, 1.13, 1.57), 27.2),
        ("B", (15.67, -3.88, 1.49), (14.65, 1.25, 1.69), 28.6),
    ):
        camera.location = position
        camera.rotation_quaternion = (Vector(target) - camera.location).to_track_quat("-Z", "Y")
        camera.data.lens = lens
        bpy.context.view_layer.update()
        still(folder / f"raw-{letter}.png")


def preview(scene, folder, log, intact):
    markers = {item.name: item.frame for item in scene.timeline_markers}
    get = markers.__getitem__
    stages = (
        ("Double dap and door", get("Dap Kc") - 14, get("Java Open") + 43),
        ("Mir rises from his seat", get("Take Stand") - 6, get("Take Stand") + 47),
        ("Shockwave into Main Street", get("Shockwave") - 6, get("Dash") + 20),
        ("Main Street chase", get("Dash") + 20, get("Wayne") - 4),
        ("Latte splash and stone collapse", get("Stream") - 15, get("Quiet") + 11),
        ("Mir backs through Miller Hall", get("Recoil") - 16, get("Button") + 19),
    )
    render_clips(scene, folder, log, intact, stages, batch_scenery)


def render_clips(scene, folder, log, intact, stages, batch, resolution=38):
    folder.mkdir(parents=True, exist_ok=True)
    batch(scene)
    scene.render.resolution_percentage = resolution
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 93
    scene.eevee.taa_render_samples = 2
    scene.render.use_overwrite = False
    scene.render.use_file_extension = True
    plan = []
    source_time = Path(bpy.data.filepath).stat().st_mtime
    for index, (label, first, stop) in enumerate(stages, 1):
        if (stop - first) % 2:
            stop -= 1
        directory = folder / f"{index:02d}"
        directory.mkdir(exist_ok=True)
        scene.frame_start, scene.frame_end, scene.frame_step = first, stop - 2, 2
        scene.render.filepath = str(directory / "f")
        log.write(f"{label}, {first}–{stop - 2}\n")
        paths = [directory / f"f{f:04d}.jpg" for f in range(first, stop, 2)]
        for path in paths:
            if path.exists() and (path.stat().st_mtime < source_time or not intact(path)):
                path.unlink()
        bpy.ops.render.render(animation=True)
        if any(not intact(path) for path in paths):
            raise RuntimeError(f"Some motion frames are missing for {label}.")
        plan.append(dict(label=label, first=first, end=stop, frames=[str(path) for path in paths]))
    (folder / "clips.json").write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
