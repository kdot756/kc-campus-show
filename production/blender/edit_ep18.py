"""Build and selectively render the editable Episode 18 pacing revision."""
import hashlib
import json
import sys
import time
import traceback
from pathlib import Path

import bpy
from mathutils import Vector


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WORK = HERE / "renders" / "EP18" / "Pacing"
AUDIO = ROOT / "Audio" / "EP18"
DELIVERY = ROOT / "Videos" / "EP18" / "Pacing Revision"
BLEND = DELIVERY / "No Yelling on Game Night - Pacing Revision.blend"
SOURCE_NAME = "EP18 Source · Miller Hall"
EDIT_NAME = "EP18 Revised Cut"
sys.path.insert(0, str(HERE))

from kc import anim as A
from kc.render_ep18 import batch_scenery
from kc.rig import srgb


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def light_envelope(name, keys, factor=1.):
    lamp = bpy.data.objects[name]
    lamp.data.animation_data_clear()
    for frame, power in keys:
        A.light_key(lamp, frame, power * factor, "BEZIER")


def reduce_flashes(scene, original):
    beats = original["beats"]
    lounge = original["lines"][1]["f0"]
    ignite, win, calm = (beats[key] for key in ("ignite", "final_game", "calm"))

    for name, strength in (("Burna hot creamy core", 1.32), ("Burna gold and orange", 1.44),
                           ("Burna red saturated edges", 1.22), ("Burna deep rose sparks", .92)):
        bpy.data.materials[name].node_tree.nodes["Emission"].inputs["Strength"].default_value = strength

    # Visibility of these legacy graphics was animated on every mesh.
    for name in ("Rewind picture overlay", "Burna-style comic smack accent"):
        root = bpy.data.objects[name]
        for child in list(root.children_recursive):
            bpy.data.objects.remove(child, do_unlink=True)
        bpy.data.objects.remove(root, do_unlink=True)

    cold_off = beats["rewind"] + 1
    cold_end = 192
    effects = bpy.data.collections["08 B u r n a - fire, steam and flying lounge"]
    for obj in effects.objects:
        for curve in A.fcurves(obj):
            if curve.data_path not in ("hide_render", "hide_viewport"):
                continue
            for point in curve.keyframe_points:
                if point.co.x == cold_off and point.co.y > .5:
                    shift = cold_end - cold_off
                    point.co.x += shift
                    point.handle_left.x += shift
                    point.handle_right.x += shift
            curve.update()

    for obj in bpy.data.objects:
        if not obj.name.startswith("Burna flame blade"):
            continue
        for curve in A.fcurves(obj):
            if curve.data_path not in ("scale", "rotation_euler"):
                continue
            for start, end in ((1, beats["cold_freeze"]), (ignite + 12, win)):
                points = [p for p in curve.keyframe_points if start <= p.co.x <= end]
                if not points:
                    continue
                center = sorted(p.co.y for p in points)[len(points) // 2]
                for point in points:
                    values = (point.co.y, point.handle_left.y, point.handle_right.y)
                    point.co.y = center + (values[0] - center) * .43
                    point.handle_left.y = center + (values[1] - center) * .43
                    point.handle_right.y = center + (values[2] - center) * .43
            curve.update()

    for name, energy in (("Red flames left rim", 119), ("Orange hot right spill", 164),
                         ("Fire bounce on walls", 106)):
        light_envelope(name, [(1, .54), (191, .54), (lounge, 0), (ignite - 6, 0),
                              (ignite + 20, .58), (win, .58), (calm + 9, 0)], energy)
    for name, energy in (("Honey game night key", 418), ("Soft warm corner fill", 128)):
        light_envelope(name, [(1, .84), (191, .84), (lounge, 1), (ignite - 6, 1),
                              (ignite + 20, .79), (win, .79), (calm + 9, 1)], energy)

    tree = bpy.data.materials["Caldie_Skin"].node_tree
    tree.animation_data_clear()
    color = tree.nodes["Principled BSDF"].inputs["Base Color"]
    first_loss = original["lines"][8]["f0"]
    rage_line = original["lines"][9]["f0"]
    for frame, tone in ((1, "9C3433"), (191, "9C3433"), (lounge, "754A3D"),
                        (first_loss, "754A3D"), (first_loss + 18, "B8626B"),
                        (rage_line, "B8626B"), (rage_line + 22, "A53C44"),
                        (ignite + 15, "BB4340"), (win, "BB4340"), (calm + 8, "754A3D")):
        color.default_value = (*srgb(tone), 1.)
        color.keyframe_insert("default_value", frame=frame)
        A.set_interp(tree, color.path_from_id("default_value"), frame, "BEZIER")


def replace_camera(scene, first, end, camera):
    for mark in list(scene.timeline_markers):
        if mark.camera is not None and first <= mark.frame < end:
            scene.timeline_markers.remove(mark)
    scene.timeline_markers.new(f"Revised camera · {camera.name}", frame=first).camera = camera


def revise_cameras(scene, original):
    shots = read_json(WORK / "scene-source.json")["shots"]

    def at(frame):
        return bpy.data.objects[next(shot["camera"] for shot in shots if shot["f0"] == frame)]

    opening = at(1)
    opening.animation_data_clear()
    opening.data.animation_data_clear()
    position = Vector((.43, -2.63, 1.07))
    target = Vector((.61, .81, 1.99))
    A.Camera(opening).shot(1, 192, position, target, 29, position.lerp(target, .035), target, 29)
    replace_camera(scene, 1, original["lines"][1]["f0"], opening)

    steam_camera = at(original["lines"][9]["f1"])
    steam_camera.data.animation_data_clear()
    steam_camera.data.lens = 55
    replace_camera(scene, original["lines"][9]["f0"], original["beats"]["ignite"] - 1, steam_camera)

    tv = at(original["lines"][12]["f1"])
    tv.data.animation_data_clear()
    tv.data.lens = 6.30
    replace_camera(scene, original["lines"][12]["f1"], original["beats"]["silence"], tv)

    last_dialogue = original["lines"][-1]
    wide = at(last_dialogue["f0"] + (last_dialogue["f1"] - last_dialogue["f0"]) // 2)
    replace_camera(scene, last_dialogue["f1"], original["beats"]["black"], wide)


def add_picture_strips(editor, source, plan):
    cameras = sorted((m.frame, m.camera) for m in source.timeline_markers if m.camera is not None)
    strips = []
    for cut in plan["cuts"]:
        first, last = cut["source_start"], cut["source_end"]
        boundaries = [first, *(f for f, _ in cameras if first < f < last), last]
        for a, z in zip(boundaries, boundaries[1:]):
            camera = next(cam for f, cam in reversed(cameras) if f <= a)
            edit_start = cut["f0"] + a - first
            edit_end = edit_start + z - a
            strip = editor.strips.new_scene(cut["name"], source, channel=1, frame_start=edit_start)
            strip.scene_input = "CAMERA"
            strip.scene_camera = camera
            strip.volume = 0.
            strip.frame_start = edit_start - (a - source.frame_start)
            strip.frame_final_start = edit_start
            strip.frame_final_end = edit_end
            strip.channel = 1
            if (strip.frame_final_start, strip.frame_final_end, strip.frame_offset_start) != (
                edit_start, edit_end, a - source.frame_start
            ):
                raise ValueError(f"Picture strip alignment failed for {cut['name']}")
            strips.append(dict(f0=edit_start, f1=edit_end, source_start=a, source_end=z, camera=camera.name))
    return strips


def add_sound(editor, plan):
    bed = editor.strips.new_sound("Game-night score and effects", str(WORK / "EP18-bed.wav"),
                                channel=2, frame_start=1)
    bed.sound.pack()
    bed.frame_final_end = plan["end"]
    for line in plan["lines"]:
        name = f"{line['id']} · {line['speaker']} · {line['text']}"
        take = editor.strips.new_sound(name, str(AUDIO / line["file"]), channel=3, frame_start=line["f0"])
        take.frame_final_end = line["f1"]
        take.volume = plan["dialogue_gain"]
        take.sound.pack()
        if (take.frame_final_start, take.frame_final_end) != (line["f0"], line["f1"]):
            raise ValueError(f"Dialogue strip alignment failed for {line['id']}")


def add_captions(editor, plan):
    font = bpy.data.fonts.load("/opt/kc/fonts/corbelb.ttf", check_existing=True)
    font.pack()
    for group in plan["captions"]:
        words = " ".join(group["words"]).upper()
        text = editor.strips.new_effect(group["line"] + " · " + words, "TEXT", channel=4,
                                        frame_start=group["f0"], length=group["f1"] - group["f0"])
        text.text, text.font, text.font_size = words, font, 86
        text.location = (.50, .38)
        text.anchor_x, text.anchor_y = "CENTER", "CENTER"
        text.color = (1., .961, .902, 1.)
        text.use_outline = True
        text.outline_color = (.025, .033, .043, 1.)
        text.outline_width = .065


def build(plan):
    source = bpy.context.scene
    original = read_json(AUDIO / "timeline.json")
    audit = read_json(WORK.parent / "continuity.json")
    if sha256(Path(bpy.data.filepath)) != audit["blend_sha256"] or not audit["passed"]:
        raise ValueError("The input scene differs from the audited original episode.")
    if sha256(AUDIO / "timeline.json") != plan["source_timeline_sha256"]:
        raise ValueError("The original dialogue timing changed after the edit was prepared.")
    source.name = SOURCE_NAME
    revise_cameras(source, original)
    reduce_flashes(source, original)
    source.frame_set(1)

    edit = bpy.data.scenes.new(EDIT_NAME)
    edit.render.resolution_x, edit.render.resolution_y = 1080, 1920
    edit.render.resolution_percentage = 100
    edit.render.fps = 30
    edit.render.use_sequencer = True
    for key in ("view_transform", "look", "exposure", "gamma"):
        setattr(edit.view_settings, key, getattr(source.view_settings, key))
    edit.frame_start, edit.frame_end = 1, plan["end"] - 1
    edit.sync_mode = "AUDIO_SYNC"
    edit["source_script_sha256"] = plan["source_script_sha256"]
    edit["edit_plan_sha256"] = sha256(WORK / "edit-plan.json")
    editor = edit.sequence_editor_create()
    pictures = add_picture_strips(editor, source, plan)
    add_sound(editor, plan)
    add_captions(editor, plan)
    for line in plan["lines"]:
        edit.timeline_markers.new(f"{line['id']} · {line['speaker']}", frame=line["f0"])
    if [(s["f1"], p["f0"]) for s, p in zip(pictures, pictures[1:]) if s["f1"] != p["f0"]]:
        raise ValueError("The edited picture has a gap")
    delivery = [s for s in editor.strips if s.type == "SCENE"]
    if any((s.frame_final_start, s.frame_final_end, s.channel) != (p["f0"], p["f1"], 1)
           for s, p in zip(delivery, pictures)):
        raise ValueError("Sequence edits changed after adding the caption and audio strips.")

    bpy.context.window.scene = edit
    edit.frame_set(1)
    layout = bpy.context.window.screen
    viewports = [area for area in layout.areas if area.type == "VIEW_3D"]
    if viewports:
        area = max(viewports, key=lambda item: item.width * item.height)
        area.type = "SEQUENCE_EDITOR"
        area.spaces.active.view_type = "SEQUENCER_PREVIEW"
    bpy.ops.file.pack_all()
    if any(s.type == "SOUND" and not s.sound.packed_file for s in editor.strips):
        raise ValueError("The revised soundtrack must be packed.")
    bpy.context.preferences.filepaths.save_version = 0
    DELIVERY.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))
    write_json(WORK / "editable.json", dict(
        sha256=sha256(BLEND), source_sha256=audit["blend_sha256"], picture_strips=pictures,
        dialogue_strips=len(plan["lines"]), caption_strips=len(plan["captions"]),
        packed_sound_strips=sum(s.type == "SOUND" for s in editor.strips),
        frames=edit.frame_end, edit_plan_sha256=edit["edit_plan_sha256"],
    ))


def valid_frame(path):
    if not path.is_file() or path.stat().st_size < 1024:
        return False
    with path.open("rb") as frame:
        frame.seek(-2, 2)
        return frame.read() == b"\xff\xd9"


def render_ranges(ranges, replace=False):
    source = bpy.data.scenes[SOURCE_NAME]
    bpy.context.window.scene = source
    batch_scenery(source)
    source.render.use_sequencer = False
    source.render.resolution_percentage = 78
    source.eevee.taa_render_samples = 4
    source.render.image_settings.file_format = "JPEG"
    source.render.image_settings.quality = 97
    source.render.use_file_extension = True
    source.render.use_overwrite = replace
    pictures = WORK / "retakes"
    pictures.mkdir(exist_ok=True)
    source.render.filepath = str(pictures / "f")
    for a, z in ranges:
        paths = {f: pictures / f"f{f:04d}.jpg" for f in range(a, z)}
        missing = [f for f, path in paths.items() if replace or not valid_frame(path)]
        started = time.time_ns()
        if missing:
            if not replace:
                for f in missing:
                    paths[f].unlink(missing_ok=True)
            source.frame_start, source.frame_end, source.frame_step = missing[0], missing[-1], 1
            bpy.ops.render.render(animation=True)
        if any(not valid_frame(path) or (replace and path.stat().st_mtime_ns < started)
               for path in paths.values()):
            raise ValueError(f"Revised source range {a}–{z-1} is incomplete")


def main():
    editable = WORK / "editable.json"
    plan = read_json(WORK / "edit-plan.json")
    args = sys.argv[sys.argv.index("--") + 1:]
    mode = args[0]
    if mode == "build":
        build(plan)
        return
    if sha256(BLEND) != read_json(editable)["sha256"]:
        raise ValueError("Render uses a different Blender revision.")
    if mode == "samples":
        render_ranges((f, f + 1) for f in (1, 92, 180, 2370, 2693, 2745, 2865, 3100, 3569, 3587, 3617, 3640))
    elif mode == "graphics":
        beats = read_json(AUDIO / "timeline.json")["beats"]
        ranges = [(beats["rewind"], 192), (beats["smack"], beats["smack"] + 6)]
        render_ranges(ranges, replace=True)
        write_json(WORK / "graphics-readback.json", dict(shots=ranges, blend_sha256=sha256(BLEND)))
    elif mode == "render":
        render_ranges([plan["retake_ranges"][int(args[1])]])
    else:
        raise ValueError(f"Unknown render mode {mode}")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        (WORK / "blender-error.log").write_text(traceback.format_exc(), encoding="utf-8")
        raise
