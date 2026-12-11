"""Motion tools for the R6 walk cycles, prop transfers and cameras in Episode 9."""

import json
import math

from mathutils import Matrix, Vector

from . import anim as A


def ease(t):
    return t * t * (3 - 2 * t)


def travel(t, ramp=.16):
    """Distance along a walk with acceleration and braking at its ends."""
    if t < ramp:
        return t * t / (2 * ramp * (1 - ramp))
    if t > 1 - ramp:
        return 1 - travel(1 - t, ramp)
    return (t - ramp / 2) / (1 - ramp)


def unwrap(angle, base):
    return base + (angle - base + math.pi) % math.tau - math.pi


def linear_keys(obj, frame, **changes):
    for path, value in changes.items():
        setattr(obj, path, value)
        obj.keyframe_insert(data_path=path, frame=frame)


def set_span(obj, first, last, paths, freeze=True):
    for curve in A.fcurves(obj):
        if curve.data_path not in paths:
            continue
        for point in curve.keyframe_points:
            if first <= point.co.x <= last:
                point.interpolation = "CONSTANT" if freeze and point.co.x == last else "LINEAR"


def gesture(actor, frame, duration=8, **part_angles):
    for part, angles in part_angles.items():
        ob = actor[part]
        A.key(ob, "rotation_euler", frame - duration, A.cur(ob, "rotation_euler", frame - duration))
        A.key(ob, "rotation_euler", frame, A.rad(angles))


def turn(actor, first, last, target):
    root = actor["Root"]
    old = A.cur(root, "rotation_euler", first)[2]
    A.key(root, "rotation_euler", first, (0, 0, old))
    A.key(root, "rotation_euler", last, (0, 0, unwrap(math.radians(target), old)), "CONSTANT")


def sole_drop(angle, half_depth=.15):
    return .60 * math.cos(angle) + half_depth * abs(math.sin(angle)) - .60


def walk(actor, first, last, start, end, *, carry=None, stride=.43, swing=20, floor=None, heading=None, keep_arms=()):
    """Alternate planted shoes on a straight route, with a raised swing foot."""
    start, end = Vector(start), Vector(end)
    distance = (end - start).length
    if last - first < 4 or distance < .01:
        raise ValueError(f"Invalid walk for {actor.name} at {first}–{last}")
    root = actor["Root"]
    scale = root.scale.z
    before = first - 1
    prior_yaw = A.cur(root, "rotation_euler", before)[2]
    course = math.radians(A.face_toward(*start, *end))
    wanted = math.radians(heading) if heading is not None else course
    yaw = unwrap(wanted, prior_yaw)
    forward = 1 if math.cos(wanted - course) >= 0 else -1
    turn_frames = min(last - first, max(10, math.ceil(abs(math.degrees(yaw - prior_yaw)) / 10)))
    A.key(root, "location", before, A.cur(root, "location", before), "CONSTANT")
    A.key(root, "rotation_euler", before, (0, 0, prior_yaw), "CONSTANT")
    steps = max(2, math.ceil(distance / stride))
    step_size = distance / (steps - .5)
    legs = [actor["LegR"], actor["LegL"]]
    arms = [actor["ArmR"], actor["ArmL"]]
    shoe = next(ob for ob in legs[0].children if ob.type == "MESH")
    depth = max(abs(point[1]) for point in shoe.bound_box)
    arm_starts = [Vector(A.cur(part, "rotation_euler", before)) for part in arms]
    moving_arms = [arm for side, arm in zip(("R", "L"), arms) if side not in keep_arms]
    for part in (*legs, *moving_arms):
        A.key(part, "rotation_euler", before, A.cur(part, "rotation_euler", before), "LINEAR")

    def plant(index):
        if index <= 0:
            return 0
        return min(distance, (index + .5) * step_size)

    for index in range(first, last + 1):
        t = (index - first) / (last - first)
        along = travel(t)
        phase = min(steps - 1e-7, along * steps)
        step = int(phase)
        u = phase - step
        support = step % 2
        floor_z = floor(along) if floor else 0
        location = start.lerp(end, along)
        if index == last:
            support_angle, swing_angle, lift = 0, 0, 0
        else:
            moving = plant(step - 1) + (plant(step + 1) - plant(step - 1)) * ease(u)
            base = along * distance
            offset_ground = forward * (plant(step) - base) / (.6 * scale)
            offset_swing = forward * (moving - base) / (.6 * scale)
            support_angle = -math.asin(max(-.81, min(.81, offset_ground)))
            swing_angle = -math.asin(max(-.81, min(.81, offset_swing)))
            lift = .105 * math.sin(math.pi * u) ** 2
        support_height = sole_drop(support_angle, depth)
        height = scale * support_height
        linear_keys(root, index, location=(*location, floor_z + height + .007),
                    rotation_euler=(0, 0, prior_yaw + (yaw - prior_yaw) * ease(min(1, (index - first) / turn_frames))))
        for side, leg in enumerate(legs):
            fixed = side == support
            angle = support_angle if fixed else swing_angle
            ankle = 0 if fixed else (sole_drop(swing_angle, depth) - support_height) + lift
            linear_keys(leg, index, location=(leg.location.x, leg.location.y, .60 + ankle),
                        rotation_euler=(angle, 0, 0))
        phase_angle = math.sin(math.pi * phase)
        blend = min(1, t * 8, (1 - t) * 8)
        for side, arm in enumerate(arms):
            name = "R" if side == 0 else "L"
            if name in keep_arms:
                continue
            direction = 1 if side == 0 else -1
            carrying = carry == name
            arm_angles = (-7, 5 * direction, 0) if carrying else (swing * phase_angle * blend * direction, 8 * direction, 0)
            blend_in = ease(min(1, (index - first + 1) / 8))
            linear_keys(arm, index, rotation_euler=arm_starts[side].lerp(Vector(A.rad(arm_angles)), blend_in))
    set_span(root, first, last, ("location", "rotation_euler"))
    for part in (*legs, *moving_arms):
        set_span(part, first, last, ("location", "rotation_euler"))
    return math.degrees(yaw)


def bezier(a, b, c, d, t):
    a, b, c, d = map(Vector, (a, b, c, d))
    return a.lerp(b, t).lerp(b.lerp(c, t), t).lerp(b.lerp(c, t).lerp(c.lerp(d, t), t), t)


def hermite(t, start, finish, v0, v1):
    return ((2*t**3-3*t*t+1)*start + (t**3-2*t*t+t)*v0
            + (-2*t**3+3*t*t)*finish + (t**3-t*t)*v1)


def rigid_pose(root, frame, matrix):
    root.rotation_mode = "QUATERNION"
    old, new = root.rotation_quaternion, matrix.to_quaternion()
    if old.dot(new) < 0:
        new.negate()
    linear_keys(root, frame, location=matrix.translation, rotation_quaternion=new)


def world_pose(position, rotation):
    matrix = rotation.to_matrix().to_4x4()
    matrix.translation = Vector(position)
    return matrix


def fit_can(arm, grip, target, axis):
    """Aim the can while keeping it on the same side of the block hand."""
    parent = arm.parent.matrix_world
    local_target = parent.inverted() @ Vector(target) - arm.location
    local_axis = parent.to_quaternion().inverted() @ Vector(axis)
    g, desired = Vector(grip).normalized(), local_target.normalized()
    local_axis.normalize()
    cosine = local_axis.dot(desired) / g.z
    pitch = math.acos(max(-.999, min(.999, cosine)))

    def basis(first, second):
        perpendicular = (second - first * first.dot(second)).normalized()
        return Matrix((first, perpendicular, first.cross(perpendicular))).transposed()

    options = []
    for p in (pitch, -pitch):
        up = Vector((0, -math.sin(p), math.cos(p)))
        new = (basis(desired, local_axis) @ basis(g, up).transposed()).to_quaternion()
        distance = new.rotation_difference(arm.rotation_euler.to_quaternion()).angle
        options.append((min(distance, math.tau - distance), p, new))
    _, pitch, rotation = min(options, key=lambda result: result[0])
    return pitch, rotation.to_euler("XYZ", arm.rotation_euler)


class Camera:
    """Use continuous quaternions inside each shot and hold the cut on a full frame."""

    def __init__(self, camera):
        self.camera = camera
        self.camera.rotation_mode = "QUATERNION"
        self.shots = []

    def shot(self, first, stop, pos, target, lens, pos1=None, tgt1=None, subject=None, tracking=None):
        self.shots.append(dict(f0=first, f1=stop, subject=subject, ots=False))
        self.camera["shots"] = json.dumps(self.shots)
        pos, target = Vector(pos), Vector(target)
        pos1 = Vector(pos1) if pos1 is not None else pos
        tgt1 = Vector(tgt1) if tgt1 is not None else target
        end = stop - 1
        positions = []
        if tracking:
            for frame in range(first, stop):
                location, point = tracking(frame)
                positions.append((frame, Vector(location), Vector(point)))
        else:
            for frame in sorted({first, end, *range(first + 5, end, 5)}):
                t = ease((frame - first) / max(1, end - first))
                positions.append((frame, pos.lerp(pos1, t), target.lerp(tgt1, t)))
        for frame, location, point in positions:
            direction = (point - location).to_track_quat("-Z", "Y")
            rigid_pose(self.camera, frame, world_pose(location, direction))
        A.key(self.camera.data, "lens", first, lens, "CONSTANT")
        set_span(self.camera, first, end, ("location", "rotation_quaternion"))
