"""Check the revised animation for per-frame discontinuities, prop jumps and misplaced feet."""

import json
import math
import sys
import traceback
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kc import anim as A

REPORT = HERE / "renders" / "EP09" / "motion-check.txt"
CAST = ("KC", "Mir", "Michael", "Terry", "Maya", "Wayne", "MrM", "Dean")


def prop_matrix(prop, frame):
    """Read animation channels for the outgoing copy even when its visibility is off."""
    loc, scale = list(prop.location), list(prop.scale)
    is_quat = prop.rotation_mode == "QUATERNION"
    channel = "rotation_quaternion" if is_quat else "rotation_euler"
    angles = list(getattr(prop, channel))
    values = {"location": loc, "scale": scale, channel: angles}
    for curve in A.fcurves(prop):
        if curve.data_path in values:
            values[curve.data_path][curve.array_index] = curve.evaluate(frame)
    rotation = Quaternion(angles).normalized() if is_quat else Euler(angles).to_quaternion()
    matrix = Matrix.LocRotScale(Vector(loc), rotation, Vector(scale))
    return prop.parent.matrix_world @ prop.matrix_parent_inverse @ matrix if prop.parent else matrix


def measure():
    scene = bpy.context.scene
    if scene.get("episode_revision") != 2:
        raise ValueError("The motion check requires the revised Episode 9 scene.")
    markers = {m.name: m.frame for m in scene.timeline_markers}
    edits = {1, *(shot["f0"] for shot in json.loads(scene.camera["shots"]))}
    changes = {markers[name] for name in ("Store", "Quad", "Interior", "Calm", "Lecture")}
    rigs = {name: bpy.data.objects[name + "_Root"] for name in CAST}
    legs = {name: [bpy.data.objects[f"{name}_Leg{s}Mesh"] for s in ("R", "L")] for name in CAST}
    props = (
        ("Grab", "Mir's can on the shelf", "Mir's drink in hand"),
        ("Toss", "Mir's drink in hand", "Mir's empty can in flight"),
        ("Release", "KC held Business Law", "Business Law on brick"),
        ("Pickup", "Business Law on brick", "KC held Business Law"),
        ("Packet pickup", "Completed exam packet", "Completed exam packet.001"),
    )
    nearby = {markers[name]: (a, b) for name, a, b in props}
    issues = defaultdict(list)
    max_view = 0
    max_transfer = 0
    max_runway = 0
    min_runway = 10
    portal_step = 0
    prior, current = {}, {}
    last_cam = None
    for frame in range(scene.frame_start, scene.frame_end + 1):
        scene.frame_set(frame)
        view = scene.camera.matrix_world.to_quaternion()
        if last_cam is not None and frame not in edits:
            angle = math.degrees(last_cam.rotation_difference(view).angle)
            angle = min(angle, 360 - angle)
            max_view = max(max_view, angle)
            if angle > 10:
                issues["camera rotation"].append((frame, round(angle, 2)))
        last_cam = view
        if frame in nearby:
            a, b = (prop_matrix(bpy.data.objects[name], frame) for name in nearby[frame])
            step = (b.translation - a.translation).length
            turn = math.degrees(a.to_quaternion().rotation_difference(b.to_quaternion()).angle)
            max_transfer = max(max_transfer, step)
            if step > .015 or min(turn, 360 - turn) > 3:
                issues["prop transfer"].append((frame, round(step, 3), round(turn, 1)))
        current = {}
        for name, root in rigs.items():
            if root.hide_render:
                continue
            world = root.matrix_world
            p = world.translation.copy()
            q = world.to_quaternion()
            current[name] = (p, q)
            if name in prior and frame not in changes:
                old, old_q = prior[name]
                distance = (p - old).length
                angle = math.degrees(old_q.rotation_difference(q).angle)
                if name == "Mir":
                    if markers["Thud"] + 2 <= frame <= markers["Clip"]:
                        max_runway = max(max_runway, p.y - old.y)
                        min_runway = min(min_runway, p.y - old.y)
                    if distance > .98 or min(angle, 360 - angle) > 37:
                        issues["Mir motion"].append((frame, round(distance, 3), round(angle, 1)))
                elif distance > .24 or min(angle, 360 - angle) > 27:
                    issues[name + " motion"].append((frame, round(distance, 3), round(angle, 1)))
            if p.z > -.18:
                for shoe in legs[name]:
                    low = min((shoe.matrix_world @ Vector(corner)).z for corner in shoe.bound_box)
                    if low < -.023:
                        issues[name + " sole below the floor"].append((frame, round(low, 3)))
        if frame == markers["Interior"]:
            # Align the exterior and interior positions around the matched door.
            p, _ = prior["Mir"]
            p = p + Vector((55, -3.89 - 8.30, -.42))
            portal_step = (current["Mir"][0] - p).length
            if portal_step > .39:
                issues["doorway position"].append((frame, round(portal_step, 3)))
        prior = current
    if min_runway < .020:
        issues["stops on the textbook approach"].append((markers["Thud"], round(min_runway, 3)))
    details = [f"{sum(len(v) for v in issues.values())} motion continuity issues.",
               f"Maximum camera rotation inside a shot: {max_view:.2f}° per frame.",
               f"Maximum prop handoff position error: {max_transfer:.4f} m.",
               f"Matched doorway step: {portal_step:.3f} m.",
               f"Textbook approach: {min_runway:.3f}–{max_runway:.3f} m of forward travel per frame."]
    for label, samples in issues.items():
        details.append(f"{label}: {len(samples)} frames, first {samples[:12]}")
    return "\n".join(details) + "\n"


try:
    REPORT.write_text(measure(), encoding="utf-8")
except Exception:
    REPORT.write_text(traceback.format_exc(), encoding="utf-8")
    raise
