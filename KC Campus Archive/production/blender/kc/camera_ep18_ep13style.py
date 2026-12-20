"""Re-key the EP18 cameras with Episode 13's camera grammar.

Kendal: "the way the camera angles work it's genuinely a perfect video, ep 13".
EP13 (kc/camera_ep13.py) keeps every shot moving with an eased dolly, frames
dialogue as tight 75-85 mm portraits whose aim follows the speaker's head every
frame, uses 45-50 mm over-the-shoulder mediums that arc slightly, and low-angle
wides. This keeps EP18's cut points, camera objects and markers (so the edit and
the checks stay valid) and only replaces how each camera moves.
"""
import json
import math

import bpy
from mathutils import Euler, Vector

from . import anim as A, motion_ep09 as M
from .camera_ep18 import aim, front
from .props_ep18 import world

CAST = ("KC", "Michael", "Wayne", "Mir", "Caldie")
# preset -> (distance scale, lens) for EP13-style portraits (ECU) and mediums (OTS)
PORTRAIT = {"CLOSE": (1.25, 78), "EYES": (1.25, 82), "REACTION": (1.22, 76),
            "STEAM": (1.22, 76), "CANDY_CLOSE": (1.20, 75)}
MEDIUM = {"MID": (1.0, 50), "OTS": (1.0, 50), "CANDY": (1.0, 50), "SIP": (1.0, 50), "SIP_SIDE": (1.0, 50)}
SPECS = {  # same geometry the EP18 coverage used: distance, yaw offset, elevation, down
    "CANDY_CLOSE": (2.19, 22, .192, -.29), "SIP": (2.24, 59, .145, -.09), "SIP_SIDE": (2.31, 68, .159, -.11),
    "MID": (2.62, -14, .078, -.30), "OTS": (2.68, 25, .08, -.29), "REACTION": (2.31, -16, .089, -.14),
    "CLOSE": (2.22, 11, .066, -.15), "EYES": (1.91, -7, .038, .014), "STEAM": (2.27, -19, .039, .068),
    "CANDY": (2.58, 21, .185, -.44)}
# Low angles only where nothing stands between the lens and the cast (Burna Mode
# levitation); lounge, chaos and drop wides keep their height so couches don't block.
LOW_WIDE = {"BURN_WIDE": .55, "REWIND": .55, "BURN_SWEEP": .70}
KEEP = {"ENTER_TRACK", "HALL_TRACK", "SIT_TRACK", "DIVE", "BURN_MEDIUM",
        "GAME_SCREEN", "GAME_SCORE", "BLACK"}
SHAKES = (("ignite", .042), ("first_hit", .025), ("second_hit", .025), ("cushion_pass", .025),
          ("smack", .025), ("furniture_home", .025))


def _key_shot(cam, start, end, path, lens):
    cam.animation_data_clear()
    cam.data.animation_data_clear()
    cam.data.lens = lens
    prior = Euler((math.pi * .5, 0, 0))
    for f in sorted(set((*range(start, end, 2), end - 1))):
        t = (f - start) / max(1, end - start - 1)
        p, q = path(f, t)
        rot = (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_euler("XYZ", prior)
        prior = rot.copy()
        A.key(cam, "location", f, Vector(p), "LINEAR")
        A.key(cam, "rotation_euler", f, rot, "LINEAR")


def _shake(cam, start, end, beats):
    for event, amp in SHAKES:
        f = beats.get(event)
        if f is None or not start <= f < end - 4:
            continue
        for i, curve in enumerate(A.fcurves(cam)):
            if curve.data_path not in ("location", "rotation_euler"):
                continue
            mod = curve.modifiers.new("NOISE")
            mod.blend_type = "ADD"
            mod.scale = 1.25
            mod.strength = (amp if curve.data_path == "location" else amp * .49) * (1. if curve.array_index != 1 else .46)
            mod.phase = f + i * 9.13
            mod.use_restricted_range = True
            mod.frame_start = f
            mod.frame_end = min(end - 1, f + 6)
            mod.blend_out = min(5., max(0., mod.frame_end - f - 1))


def marker_spans(scene):
    """The cuts as the timeline plays them (edits may have re-timed the original list)."""
    marks = sorted((m.frame, m.camera.name) for m in scene.timeline_markers if m.camera)
    return [(a, b, cam) for (a, cam), (b, _) in zip(marks, marks[1:] + [(scene.frame_end + 1, None)])]


def rekey(scene):
    records = {s["camera"]: s for s in json.loads(scene["shots"])}
    beats = json.loads(scene["beats"])
    actors = {n: {"Root": bpy.data.objects[f"{n}_Root"], "Head": bpy.data.objects[f"{n}_Head"]}
              for n in CAST if f"{n}_Root" in bpy.data.objects}
    report = []
    seen = set()
    for start, end, name in marker_spans(scene):
        s = records.get(name)
        if s is None or name in seen:
            # A camera reused by a second marker, or one added by a later edit: leave it.
            report.append((name, "kept"))
            continue
        seen.add(name)
        preset = s["preset"].replace("_REVERSE", "")
        flip = -1 if s["preset"].endswith("_REVERSE") else 1
        cam = bpy.data.objects[name]
        who = s.get("subject")
        if preset in KEEP:
            report.append((name, "kept"))
            continue
        if preset == "PAD" and who in actors:
            # EP13 "close prop": from the front at face height, aim between the hands
            # and the face so the controller and the reaction share the frame.
            pad = bpy.data.objects[{"KC": "KC blue graphite game controller", "Mir": "Mir brass game controller",
                                    "Caldie": "Caldie's violet and mint handheld"}[who]]
            p0, _ = front(scene, actors[who], start, 2.25, 13 * flip, .10, -.30)
            p1, _ = front(scene, actors[who], end - 1, 2.10, 17 * flip, .10, -.30)

            def path(f, t, p0=p0, p1=p1, who=who, pad=pad):
                _, face = front(scene, actors[who], f, 2.2, 0, .1, -.05)
                return p0.lerp(p1, M.ease(t)), world(scene, pad, f).translation.lerp(face, .48)
            _key_shot(cam, start, end, path, 50)
            _shake(cam, start, end, beats)
            report.append((name, "close prop"))
            continue
        if preset in PORTRAIT or preset in MEDIUM:
            if who not in actors:
                report.append((s["camera"], "kept (no subject)"))
                continue
            scale, lens = PORTRAIT.get(preset) or MEDIUM[preset]
            dist, yaw, elev, down = SPECS[preset]
            arc = 0 if preset in PORTRAIT else 4
            p0, _ = front(scene, actors[who], start, dist * scale * 1.05, (yaw - arc) * flip, elev, down)
            p1, _ = front(scene, actors[who], end - 1, dist * scale * .95, (yaw + arc) * flip, elev, down)

            # EP13 portraits aim at the face itself; mediums keep a little headroom.
            aim_down = -.03 if preset in PORTRAIT else max(down, -.16)

            def path(f, t, p0=p0, p1=p1, who=who, dist=dist, yaw=yaw, elev=elev, aim_down=aim_down):
                _, face = front(scene, actors[who], f, dist, yaw, elev, aim_down)
                return p0.lerp(p1, M.ease(t)), face
            _key_shot(cam, start, end, path, lens)
            style = "ECU portrait" if preset in PORTRAIT else "OTS medium"
        else:
            mid = (start + end - 1) // 2
            try:
                pos, target, lens = aim(scene, actors, {}, mid, preset, who, flip < 0)
                pos, target = Vector(pos), Vector(target)
            except Exception:
                scene.frame_set(mid)
                m = cam.matrix_world.copy()
                pos = m.translation.copy()
                target = pos + (m.to_quaternion() @ Vector((0, 0, -1))) * 3.
                lens = cam.data.lens
            if preset == "PAD":
                # Look down onto the hands so the forearm doesn't cover the controller.
                pos = target.lerp(pos, .78)
                pos.z = target.z + .95
            if preset in LOW_WIDE:
                pos.z = LOW_WIDE[preset]
                target.z += .12
                style = "low-angle wide"
            else:
                style = "eased dolly"
            ahead = (target - pos)
            side = Vector((-ahead.y, ahead.x, 0)).normalized() * (.18 if preset in LOW_WIDE else .08)
            a, b = pos - side * .5, pos + ahead * (.07 if preset in LOW_WIDE else .04) + side * .5

            def path(f, t, a=a, b=b, target=target):
                return a.lerp(b, M.ease(t)), target
            _key_shot(cam, start, end, path, lens)
        _shake(cam, start, end, beats)
        report.append((name, style))
    return report
