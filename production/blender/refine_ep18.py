"""EP18 hair/voice/effects revision, follow-up pass.

Runs on the polished revision .blend before the remaining frames render:
  * Scoreboard cameras (shots 45 and 70) pull back so the whole TV, both
    player names and the CALDIE WINS card stay inside the 9:16 frame.
  * Caldie's first "getting heated" tint (after the first loss) becomes a
    deeper red-brown instead of a light pink that read as a different skin tone.
  * Big head/torso/arm turns that snapped in one frame now ease over 6-12
    frames (snaps_ep18), ending on the same frames as before.
Then it marks every affected source frame for re-render in picture-plan.json.
"""
import json
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kc.sets_ep18 import TV
from edit_ep18 import EDIT_NAME, SOURCE_NAME
from polish_ep18 import BLEND, WORK, digest, read, write
import snaps_ep18

SCORE_CAMS = ("EP18 45 GAME_SCORE", "EP18 70 GAME_SCORE")
SCORE_LENS = 14.0
SCORE_DIST = (2.34, 2.26)          # metres in front of the screen, start -> end (slow push)
FLUSH_KEYS = (2358, 2641)          # hold of the first heated tint
FLUSH_HEX = "8E403A"               # was B8626B
FLUSH_WINDOW = (2341, 2663)        # frames whose interpolated tint changes


def linear(hexcode):
    out = []
    for i in (0, 2, 4):
        c = int(hexcode[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
    return out


def fcurves(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])):
        return list(act.fcurves)
    found = []
    slot = ad.action_slot
    for layer in act.layers:
        for strip in layer.strips:
            bag = strip.channelbag(slot) if slot else None
            if bag:
                found += list(bag.fcurves)
    return found


def in_picture(scene, camera, points):
    seen = [p for v in points if (p := world_to_camera_view(scene, camera, v)).z > .03]
    return bool(seen) and (max(p.x for p in seen) > -.018 and min(p.x for p in seen) < 1.018
                           and max(p.y for p in seen) > -.018 and min(p.y for p in seen) < 1.018)


def fix_cameras(scene):
    marks = sorted((m.frame, m.camera.name) for m in scene.timeline_markers if m.camera)
    spans = {cam: (f0, f1) for (f0, cam), (f1, _) in zip(marks, marks[1:] + [(scene.frame_end + 1, None)])}
    target = Vector(TV)
    result = {}
    for name in SCORE_CAMS:
        cam = bpy.data.objects[name]
        f0, f1 = spans[name]
        cam.animation_data_clear()
        cam.data.animation_data_clear()
        cam.data.lens = SCORE_LENS
        for frame, dist in ((f0, SCORE_DIST[0]), (f1 - 1, SCORE_DIST[1])):
            cam.location = (TV[0], TV[1] + dist, TV[2] + .04)
            cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler("XYZ")
            cam.keyframe_insert("location", frame=frame)
            cam.keyframe_insert("rotation_euler", frame=frame)
        for fc in fcurves(cam):
            for k in fc.keyframe_points:
                k.interpolation = "BEZIER" if round(k.co[0]) == f0 else "CONSTANT"
        result[name] = dict(span=[f0, f1], lens=SCORE_LENS, distance=list(SCORE_DIST))
    return spans, result


def fix_flush():
    tree = bpy.data.materials["Caldie_Skin"].node_tree
    value = linear(FLUSH_HEX)
    changed = 0
    for fc in fcurves(tree):
        if "default_value" not in fc.data_path or fc.array_index > 2:
            continue
        for k in fc.keyframe_points:
            if round(k.co[0]) in FLUSH_KEYS:
                delta = value[fc.array_index] - k.co[1]
                k.co[1] += delta
                k.handle_left[1] += delta
                k.handle_right[1] += delta
                changed += 1
        fc.update()
    if changed != 6:
        raise RuntimeError(f"Expected 6 tint keys, changed {changed}.")


def caldie_skin_points(scene):
    skin = bpy.data.materials["Caldie_Skin"]
    pts = []
    for ob in scene.objects:
        if ob.type != "MESH" or ob.hide_render:
            continue
        if any(slot.material == skin for slot in ob.material_slots):
            pts += [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    return pts


def main():
    plan = read(WORK / "picture-plan.json")
    if digest(BLEND) != plan["blend"]:
        raise ValueError("The polished scene changed since its render plan was written.")
    scene = bpy.data.scenes[SOURCE_NAME]
    bpy.context.window.scene = scene
    # Kendal: EP13's camera angles are the reference. Re-key every camera with EP13's
    # grammar first; the scoreboard framing below then overrides its two shots.
    from kc.camera_ep18_ep13style import rekey
    restyled = rekey(scene)
    spans, cams = fix_cameras(scene)
    fix_flush()
    beats = json.loads(scene["beats"])
    # KC's smack on Mir stays a snap on purpose.
    snaps = snaps_ep18.smooth(scene, protect=[(beats["smack"] - 12, beats["smack"] + 12)])

    picture = set(plan["pacing_picture_map"])
    redo = set()
    for name in SCORE_CAMS:
        f0, f1 = spans[name]
        redo |= {f for f in range(f0, f1) if f in picture}
    flush_frames = 0
    for f in range(*FLUSH_WINDOW):
        if f not in picture:
            continue
        scene.frame_set(f)
        if in_picture(scene, scene.camera, caldie_skin_points(scene)):
            redo.add(f)
            flush_frames += 1
    scene.frame_set(1)
    bpy.context.window.scene = bpy.data.scenes[EDIT_NAME]
    bpy.context.window.scene.frame_set(1)

    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))

    cache = WORK / "retakes"
    for f in redo:
        (cache / f"f{f:04d}.jpg").unlink(missing_ok=True)
    added = sorted(redo - set(plan["retakes"]))
    plan["retakes"] = sorted(set(plan["retakes"]) | redo)
    plan["blend"] = digest(BLEND)
    write(WORK / "picture-plan.json", plan)
    write(WORK / "refine-report.json", dict(
        cameras=cams, flushTint=dict(was="B8626B", now=FLUSH_HEX, keys=list(FLUSH_KEYS)),
        ep13CameraStyles={k: sum(1 for _, s in restyled if s == k) for k in {s for _, s in restyled}},
        smoothedTransitions=len(snaps), smoothedEarlierStarts=sum(s["new_start"] != s["start"] for s in snaps),
        rerender=len(redo), newlyAdded=len(added), flushFrames=flush_frames,
        scoreboardFrames=len(redo) - flush_frames, blend=plan["blend"]))


if __name__ == "__main__":
    main()
