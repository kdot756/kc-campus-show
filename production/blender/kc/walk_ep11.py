"""Bake planted R6 steps along a continuous route."""

import json
import math
from bisect import bisect_right

from mathutils import Matrix, Vector

from . import anim as A, motion_ep09 as M


LEG = .60
BOX_EDGES = ((0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),
             (0,4),(1,5),(2,6),(3,7))


class Route:
    def __init__(self, waypoints, rounding):
        corners = [Vector(point) for point in waypoints]
        self.points = [corners[0]]
        for a, b, c in zip(corners, corners[1:], corners[2:]):
            left, right = a - b, c - b
            radius = min(rounding, left.length * .35, right.length * .35)
            inlet, outlet = b + left.normalized() * radius, b + right.normalized() * radius
            for i in range(13):
                u = i / 12
                point = inlet.lerp(b, u).lerp(b.lerp(outlet, u), u)
                if (point - self.points[-1]).length > 1e-6:
                    self.points.append(point)
        self.points.append(corners[-1])
        self.distance = [0.]
        for a, b in zip(self.points, self.points[1:]):
            self.distance.append(self.distance[-1] + (b - a).length)
        self.length = self.distance[-1]

    def point(self, distance):
        upper = min(len(self.points) - 1, bisect_right(self.distance, max(0, distance)))
        if distance >= self.length:
            return self.points[-1].copy()
        lower = upper - 1
        ratio = (max(0, distance) - self.distance[lower]) / (self.distance[upper] - self.distance[lower])
        return self.points[lower].lerp(self.points[upper], ratio)

    def yaw(self, distance, fallback):
        delta = self.point(distance + .065) - self.point(distance - .065)
        return M.unwrap(math.atan2(delta.x, -delta.y), fallback)


def ease_distance(t):
    ramp = .19
    if t < ramp:
        u = t / ramp
        return ramp * (u - math.sin(math.pi * u) / math.pi) / (2 * (1 - ramp))
    if t > 1 - ramp:
        return 1 - ease_distance(1 - t)
    return (t - ramp / 2) / (1 - ramp)


def animate(actor, first, last, waypoints, *, stride=.46, swing=19, carry=(), robot=False,
            ground=lambda x, y: 0., base=None, rounding=.40, lift=.084, first_yaw=None, end_yaw=None,
            backward=False, stairs=()):
    """Set explicit sole contact points, carry the same stride around corners and ease into rest."""
    route = Route(waypoints, rounding)
    if last - first < 5 or route.length < .025:
        raise ValueError(f"Invalid {actor.name} route at {first}–{last}.")
    root, torso = actor["Root"], actor["Torso"]
    legs = (actor["LegR"], actor["LegL"])
    arms = (actor["ArmR"], actor["ArmL"])
    limbs = [arm for side, arm in zip(("R", "L"), arms) if side not in carry]
    leg_x = [leg.location.x for leg in legs]
    shoes = [next(part for part in leg.children if part.name.endswith("Mesh")) for leg in legs]
    shoe_boxes = [tuple(shoe.matrix_basis @ Vector(corner) for corner in shoe.bound_box) for shoe in shoes]
    yaw = A.cur(root, "rotation_euler", first - 1)[2]
    initial_yaw = M.unwrap(math.radians(first_yaw), yaw) if first_yaw is not None else yaw
    prior_torso = Vector(A.cur(torso, "rotation_euler", first - 1))
    prior_arms = [Vector(A.cur(arm, "rotation_euler", first - 1)) for arm in arms]
    spans = [(root, ("location", "rotation_euler")), (torso, ("rotation_euler",))]
    spans += [(leg, ("location", "rotation_euler")) for leg in legs]
    spans += [(arm, ("rotation_euler",)) for arm in limbs]
    for part, paths in spans:
        for path in paths:
            A.key(part, path, first - 1, A.cur(part, path, first - 1), "CONSTANT")

    steps = max(2, math.ceil(route.length / stride))
    spacing = route.length / steps
    direction = math.pi if backward else 0.

    def heading(distance, reference):
        return M.unwrap(route.yaw(distance, reference - direction) + direction, reference)

    def plant(side, distance, heading):
        lateral = Vector((math.cos(heading), math.sin(heading)))
        xy = route.point(distance) + lateral * leg_x[side]
        return Vector((*xy, ground(*xy)))

    contacts = [[plant(side, 0., initial_yaw)] for side in range(2)]
    last_course = heading(route.length, initial_yaw)
    finish = M.unwrap(math.radians(end_yaw), last_course) if end_yaw is not None else last_course
    swings = []
    for step in range(steps):
        side = step % 2
        anchor = min(route.length, (step + 1.19) * spacing) if step < steps - 2 else route.length
        destination = plant(side, anchor, heading(anchor, initial_yaw) if step < steps - 2 else finish)
        swings.append((side, contacts[side][-1], destination, contacts[1 - side][-1]))
        contacts[side].append(destination)

    measures = []
    for frame in range(first, last + 1):
        t = (frame - first) / (last - first)
        along = ease_distance(t) * route.length
        xy = route.point(along)
        step = min(steps - 1, int(along / spacing))
        u = min(1, along / spacing - step)
        moving, start, target, standing = swings[step]
        inner = max(0., min(1., (u - .045) / .91))
        raised = lift * math.sin(math.pi * inner) ** 2
        flight = start.lerp(target, M.ease(inner))
        flight.z = max(flight.z, ground(flight.x, flight.y)) + raised
        plant_phase = inner == 0 or inner == 1
        course = heading(along, yaw)
        arrive = M.ease(max(0., (t - .86) / .14))
        wanted = course + (M.unwrap(finish, course) - course) * arrive
        if t < .16:
            wanted = initial_yaw + (M.unwrap(wanted, initial_yaw) - initial_yaw) * M.ease(t / .16)
        yaw = M.unwrap(wanted, yaw)
        rotation = Matrix.Rotation(yaw, 2)
        underside = []
        orientations = []
        for side in range(2):
            foot = flight if side == moving else standing
            dx, dy = rotation.transposed() @ (foot.xy - xy) - Vector((leg_x[side], 0))
            radial = math.hypot(dx, dy)
            if radial > .53:
                dx, dy = dx * .53 / radial, dy * .53 / radial
            z = -math.sqrt(LEG * LEG - dx * dx - dy * dy)
            quat = Vector((0, 0, -LEG)).rotation_difference(Vector((dx, dy, z)))
            corners = [quat @ corner for corner in shoe_boxes[side]]
            bottom = min(v.z for v in corners)
            level = foot.z - bottom
            if base:
                origin = xy + rotation @ Vector((leg_x[side], 0.))
                footprint = [Vector((*(origin+rotation@v.xy),v.z)) for v in corners]
                level = max(level, *(ground(v.x,v.y+.018)-v.z for v in footprint))
                for height_change in stairs:
                    edge_y=height_change-.014
                    for i,j in BOX_EDGES:
                        a,b=footprint[i],footprint[j]
                        if (a.y-edge_y)*(b.y-edge_y)<0:
                            crossing=a.lerp(b,(edge_y-a.y)/(b.y-a.y))
                            level=max(level,ground(crossing.x,height_change+.002)-crossing.z)
            orientations.append(quat.to_euler())
            underside.append(level)
        envelope = M.ease(min(1, t / .12, (1 - t) / .12))
        feet_level = base(*xy) if base else ground(*xy)
        root_z = feet_level + .010 + .026 * math.sin(math.pi * u) ** 2 * envelope
        M.linear_keys(root, frame, location=(*xy, root_z), rotation_euler=(0., 0., yaw))
        for side, (leg, angles, bottom) in enumerate(zip(legs, orientations, underside)):
            M.linear_keys(leg, frame, location=(leg_x[side], 0., bottom - root_z + .008),
                          rotation_euler=angles)
        cycle = math.sin(math.pi * (step + u))
        lean = Vector(A.rad((3.8 if not robot else .5, 0., 2.6 * cycle)))
        M.linear_keys(torso, frame, rotation_euler=prior_torso*(1.-M.ease(min(1.,t/.16)))+lean*envelope)
        for side, arm in enumerate(arms):
            if arm not in limbs:
                continue
            sign = 1 if side == 0 else -1
            if robot:
                pitch = math.degrees(orientations[side].x) * .92
            else:
                pitch = swing * cycle * sign
            resting = A.rad((-5 + pitch, 5.8 * sign, 0.))
            weight = M.ease(min(1., t / .13))
            amplitude = M.ease(min(1., (1 - t) / .13))
            target_pose = Vector((resting[0] * amplitude, resting[1], resting[2]))
            M.linear_keys(arm, frame, rotation_euler=prior_arms[side].lerp(target_pose, weight))
        planted = [1 - moving, moving] if plant_phase else [1 - moving]
        measures.append([frame, planted])

    for part, paths in spans:
        M.set_span(part, first, last, paths)
    metadata = json.loads(root.get("foot_plants", "[]"))
    root["foot_plants"] = json.dumps([*metadata, *measures], separators=(",", ":"))
