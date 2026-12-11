"""Vertical coverage for the quad ambush: every line ending is a cut, framed on the speaker.

Each shot is solved at its midpoint: the camera looks for a spot at the right lens and
height that frames the speaker (or the ensemble) and has an unbroken line of sight to the
body, so no cut lands on a back of a head, a lamp post or an empty stretch of brick.
"""
import math

import bpy
from mathutils import Vector

from . import anim as A
from .camera_ep12 import Coverage, ECU, OTS, TRACK, WIDE
from .util import coll, emit_mat, plane

FOUNTAIN = (3.85, 0.95, 2.15)   # basin centre and keep-out radius for the camera operator
POSTS = ((-2.63, 1.84), (0.05, 3.03), (2.75, 2.65))

# style for each of the thirty-six cuts; never the same two in a row
STYLE_PLAN = (
    WIDE, OTS, ECU, OTS, WIDE, TRACK, OTS, ECU, WIDE, OTS, ECU, TRACK,
    OTS, ECU, WIDE, TRACK, OTS, ECU, WIDE, OTS, TRACK, ECU, OTS, WIDE,
    ECU, OTS, TRACK, ECU, WIDE, OTS, ECU, TRACK, OTS, WIDE, ECU, TRACK,
)

# fraction of the frame height the figure should fill, lens, and camera height
SPEC = {WIDE: (.46, 30, 2.10), OTS: (.64, 38, 1.58), ECU: (.36, 50, None), TRACK: (.58, 40, 1.56)}

SIDES = (28., -26.)   # the camera stays on the walkway side, alternating shoulders


def _cuts(rows, end):
    """Every line ending is a cut; the gaps between them hold 38-75 frame shots."""
    marks = sorted({1, end, *(row["f1"] for row in rows)})
    cuts = list(marks)
    for a, z in zip(marks, marks[1:]):
        gap = z - a
        count = max(1, round(gap / 60))
        while gap / count > 75:
            count += 1
        while count > 1 and gap / count < 38:
            count -= 1
        for i in range(1, count):
            cuts.append(a + round(gap * i / count))
    cuts = sorted(set(cuts))
    if not all(a < z for a, z in zip(cuts, cuts[1:])):
        raise ValueError(f"EP22 coverage is out of order: {cuts}")
    return cuts


def build(scene, cast, plan):
    b, rows, end = (plan[k] for k in ("beats", "lines", "end"))
    shakes = [(b[name], amount, 6) for name, amount in (
        ("land", .04), ("smoke", .07), ("kick", .055), ("block1", .04),
        ("bench_hit", .05), ("fizz", .03), ("tackle", .05))]
    shots = Coverage(scene, shakes=shakes)
    cuts = _cuts(rows, end)
    if len(cuts) - 1 != len(STYLE_PLAN):
        raise ValueError(f"EP22 needs {len(cuts) - 1} shots, the plan holds {len(STYLE_PLAN)}")

    roots = {name: actor["Root"] for name, actor in cast.items()}

    def at(name, frame):
        return Vector(A.cur(roots[name], "location", frame))

    def visible(eye, target, who, deps):
        ray = target - eye
        hit, _, _, _, obj, _ = scene.ray_cast(deps, eye, ray.normalized(), distance=ray.length)
        # only the eyes, mouth or glasses count: a ray that stops on hair or the back of the head is a miss
        return not hit or obj.name.startswith((who + "_Face", who + "_Gl"))

    def facing_point(name):
        """World point just in front of the eyes, and the direction the face points (from the real decal)."""
        head = cast[name]["Head"].matrix_world
        eyes = bpy.data.objects.get(name + "_FaceEyes")
        skull = bpy.data.objects.get(name + "_HeadMesh")
        if not eyes or not skull:
            return head @ Vector((0, -.14, .16)), (head.to_quaternion() @ Vector((0, -1, 0))).normalized()
        centre = lambda o: o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8)
        e, c = centre(eyes), centre(skull)
        fwd = (e - c)
        fwd.z = 0
        fwd.normalize()
        return e + fwd * .03, fwd

    for index, (start, stop) in enumerate(zip(cuts, cuts[1:])):
        mid = (start + stop) // 2
        scene.frame_set(mid)
        live = [name for name, root in roots.items() if not root.hide_render]
        # The speaker is whoever talks longest inside the shot, not just at its midpoint.
        overlap = {}
        for line in rows:
            n = min(stop, line["f1"]) - max(start, line["f0"])
            if n > 0 and line["speaker"] in live:
                overlap[line["speaker"]] = overlap.get(line["speaker"], 0) + n
        who = max(overlap, key=overlap.get) if overlap else "KC"
        style = STYLE_PLAN[index]
        root = at(who, mid)
        face, forward = facing_point(who)
        bearing = math.atan2(forward.y, forward.x)
        lens = {WIDE: 32, OTS: 40, ECU: 48, TRACK: 36}[style]
        distance = {WIDE: 4.9, OTS: 3.1, ECU: 1.85, TRACK: 3.6}[style]
        drop = {WIDE: .45, OTS: .29, ECU: .08, TRACK: .34}[style]
        aim = face.copy()
        aim.z -= drop

        # Sample the head and the cast at the start, middle and end of the shot. The camera rides
        # with the speaker's root, so every candidate is judged as an offset at each sample.
        samples = []
        for frame in sorted({start + 2, mid, max(start + 2, stop - 3)}):
            scene.frame_set(frame)
            point, fwd = facing_point(who)
            blockers = {}
            for o in live:
                if o != who:
                    blockers[o + " head"] = cast[o]["Head"].matrix_world @ Vector((0, 0, .15))
                    blockers[o + " body"] = bpy.data.objects[o + "_Torso"].matrix_world @ Vector((0, 0, .30))
            samples.append(dict(
                root=at(who, frame), face=point, fwd=fwd, heads=blockers,
                deps=bpy.context.evaluated_depsgraph_get(), frame=frame))
        choices = []
        preferred = 20 if index % 2 else -20
        for degrees in (preferred, -preferred, 0, 35, -35, 52, -52, 68, -68):
            angle = bearing + math.radians(degrees)
            for scale in (1, .78, .62):
                radius = distance * scale
                eye0 = aim + Vector((math.cos(angle)*radius, math.sin(angle)*radius, .18))
                eye0.z += .06 if style == ECU else .42
                offset0 = eye0 - root
                cost = abs(degrees - preferred) * .012 + abs(scale - 1)
                for s in samples:
                    scene.frame_set(s["frame"])
                    eye = s["root"] + offset0
                    if eye.y > 2.8 and eye.z < 2.45:
                        cost += 9
                    facing = s["fwd"].dot((eye - s["face"]).normalized())
                    cost += max(0, .70 - facing) * 40
                    ray = s["face"] - eye
                    look = ray.normalized()
                    for obstacle in s["heads"].values():
                        t = (obstacle - eye).dot(ray) / ray.length_squared
                        if 0 < t < 1:
                            clearance = (obstacle - (eye + t * ray)).length
                            cost += max(0, .64 - clearance) * 65
                        # a head close to the lens fills the vertical frame even off-axis
                        ahead = (obstacle - eye).dot(look)
                        if 0 < ahead < 1.7 and (obstacle - (eye + look * ahead)).length < ahead * .45:
                            cost += 25
                    if math.hypot(eye.x - FOUNTAIN[0], eye.y - FOUNTAIN[1]) < FOUNTAIN[2]:
                        cost += 12
                    if any((eye.xy - at(name, s["frame"]).xy).length < .72 for name in live if name != who):
                        cost += 18
                    for delta in (-.12, 0, .12):
                        if not visible(eye, s["face"] + Vector((0, 0, delta)), who, s["deps"]):
                            cost += 14
                    # a hedge, lamp or bench between the lens and the speaker's body takes over the frame
                    low = s["root"] + Vector((0, 0, .6))
                    reach = low - eye
                    hit, _, _, _, ob, _ = scene.ray_cast(s["deps"], eye, reach.normalized(), distance=reach.length * .9)
                    if hit and not ob.name.startswith(tuple(n + "_" for n in cast)):
                        cost += 10
                choices.append((cost, eye0))
        eye = min(choices, key=lambda candidate: candidate[0])[1]
        scene.frame_set(mid)
        offset, focus = eye - root, aim - root

        def track(frame, t, name=who, offset=offset, focus=focus):
            center = at(name, frame)
            return center + offset, center + focus

        if index == 0:
            # Give the three perched figures headroom, then follow their descent.
            def track(frame, t):
                height = max(at(name, frame).z for name in ("Ninja 1", "Ninja 2", "Ninja 3"))
                return Vector((0, -10.1, 2.2)), Vector((0, 1.2, 1.05 + .53 * height))
        if index == 25:
            # An elevated insert keeps the physical handoff and the receipt in the same shot.
            note = bpy.data.objects["Single pink receipt"]
            def track(frame, t):
                scene.frame_set(frame)
                center = note.matrix_world.translation.copy()
                if index == 25:
                    normal = note.matrix_world.to_quaternion() @ Vector((0, 0, 1))
                    return center + normal * .90, center
                return center + Vector((1.2, .12, 1.50)), center
            lens = 34
        elif index in (16, 35):
            # Hold the action and its reaction together, above the hedge and other heads.
            def track(frame, t, name=who, side=1 if index % 2 else -1):
                center = at(name, frame) + Vector((0, 0, 1.05))
                return center + Vector((side * .75, -2.8, 1.75)), center
            lens = 31
        cam =shots.shot(start, stop, style, f"{who} {index + 1:02d}", eye, aim, lens, track=track)
        if index == 25:
            # Macro focus on the single in-hand receipt. Keep the printed lines upright.
            cam.data.clip_start = .883
            for frame in sorted(set((*range(start, stop, 2), stop - 1))):
                scene.frame_set(frame)
                rotation = note.matrix_world.to_quaternion().to_euler()
                A.key(cam, "rotation_euler", frame, rotation, "LINEAR")
    scene.camera = scene.timeline_markers[0].camera
    return shots.shots
