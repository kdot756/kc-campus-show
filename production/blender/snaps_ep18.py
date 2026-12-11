"""Soften one-frame pose snaps in the EP18 character animation.

The acting pass keys big head, torso and arm moves as 5-frame BACK ease-out
transitions. With a large angle, two-thirds of the move lands in the first
frame, which reads as a glitch. This pass keeps every arrival frame (so lip
sync, prop grips and cuts stay put), switches those transitions to quad
(medium turns) or sine (big turns) ease-in-out, and starts them earlier so
they travel over 6-12 frames.
"""
import math
import re

import bpy
from mathutils import Euler, Quaternion

CAST = ("KC", "Michael", "Wayne", "Mir", "Caldie")
PART = re.compile(r"(Head|Torso|Arm|Leg|Root|Hand|Neck|Hip|Waist)", re.I)
SOFT_DEG = 18       # any BACK transition turning more than this gets ease-in-out
LONG_DEG = 45       # turns bigger than this travel over LONG_SPAN frames
LONG_SPAN = 8
BACK_AMOUNT = 1.05  # Blender default is 1.70158


def channelbags(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action or not ad.action_slot:
        return []
    out = []
    for layer in ad.action.layers:
        for strip in layer.strips:
            bag = strip.channelbag(ad.action_slot)
            if bag:
                out.append(bag)
    return out


def rotation_groups(idblock):
    """Yield (path, kind, [fcurves by index]) for rotation channels of cast body parts."""
    groups = {}
    for bag in channelbags(idblock):
        for fc in bag.fcurves:
            path = fc.data_path
            if path.endswith("rotation_euler"):
                kind = "E"
            elif path.endswith("rotation_quaternion"):
                kind = "Q"
            else:
                continue
            groups.setdefault((path, kind), {})[fc.array_index] = fc
    for (path, kind), chans in groups.items():
        owner = path if path.startswith("pose.bones") else idblock.name
        if not PART.search(owner):
            continue
        need = 4 if kind == "Q" else 3
        if len(chans) == need:
            yield path, kind, [chans[i] for i in range(need)]


def orientation(kind, chans, frame, mode="XYZ"):
    v = [fc.evaluate(frame) for fc in chans]
    return Quaternion(v).normalized() if kind == "Q" else Euler(v, mode).to_quaternion()


def smooth(scene, protect=()):
    """Return a list of the transitions changed. protect: (first, last) frame ranges left as they are."""
    changed = []
    owners = []
    for ob in scene.objects:
        if not ob.name.startswith(CAST) and not any(c in ob.name for c in CAST):
            continue
        if ob.animation_data:
            owners.append(ob)
    for ob in owners:
        mode = ob.rotation_mode if ob.rotation_mode not in ("QUATERNION", "AXIS_ANGLE") else "XYZ"
        for path, kind, chans in rotation_groups(ob):
            if path.startswith("pose.bones"):
                bone = ob.pose.bones.get(path.split('"')[1])
                bmode = bone.rotation_mode if bone and bone.rotation_mode not in ("QUATERNION", "AXIS_ANGLE") else "XYZ"
            else:
                bmode = mode
            times = sorted({round(k.co[0]) for fc in chans for k in fc.keyframe_points})
            for t0, t1 in zip(times, times[1:]):
                keys0 = [next((k for k in fc.keyframe_points if round(k.co[0]) == t0), None) for fc in chans]
                if not any(k is not None and k.interpolation == "BACK" for k in keys0):
                    continue
                if any(a <= t1 and t0 <= b for a, b in protect):
                    continue
                q0 = orientation(kind, chans, t0, bmode)
                q1 = orientation(kind, chans, t1, bmode)
                deg = math.degrees(q0.rotation_difference(q1).angle)
                if deg < SOFT_DEG:
                    continue
                # Big turns travel with a sine ease (peak speed ~1.6x the average);
                # medium ones with a quad ease (2x), both at least 6 frames long.
                span = max(6, min(12, round(deg / 9))) if deg > LONG_DEG else 6
                start = t0
                if t1 - t0 < span:
                    earlier = [round(k.co[0]) for fc in chans for k in fc.keyframe_points if round(k.co[0]) < t0]
                    floor = (max(earlier) + 1) if earlier else t0
                    start = max(floor, t1 - span)
                for k in keys0:
                    if k is None:
                        continue
                    if start != t0:
                        shift = start - t0
                        k.co[0] += shift
                        k.handle_left[0] += shift
                        k.handle_right[0] += shift
                    k.interpolation = "SINE" if deg > LONG_DEG else "QUAD"
                    k.easing = "EASE_IN_OUT"
                changed.append(dict(owner=ob.name, path=path, start=t0, new_start=start, end=t1, deg=round(deg, 1)))
            for fc in chans:
                fc.update()
    return changed
