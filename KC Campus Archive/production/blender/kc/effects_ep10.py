"""Keep the latte in KC's hand and time the chip, shockwave and stone effects."""

import math
import random

import bpy
from mathutils import Euler, Vector

from . import anim as A, blocking_ep10 as T, motion_ep09 as M, props_ep02, props_ep10 as P, rig
from .rig import srgb
from .sets_ep04 import color
from .util import box, cyl, emit_mat, empty, mat, sphere

B = T.B
PINK = "FF89C6"
GHOST = "FFE0F5"
SPAWN_FULL = B["assemble"] + 10


def chip_light(led):
    socket = led.node_tree.nodes["Emission"]
    cyan, red, dead = (srgb(tone) for tone in ("4AEAFF", "FF4C5D", "294451"))
    for first, last, shade, high, interval in (
        (1, B["chip_on"], cyan, 1.05, 43),
        (B["chip_on"], B["robot"], cyan, 3.8, 19),
        (B["robot"], B["overload"], cyan, 3.0, 27),
        (B["overload"], B["splash"], red, 3.6, 17),
    ):
        socket.inputs["Color"].default_value = (*shade, 1)
        socket.inputs["Color"].keyframe_insert("default_value", frame=first)
        for f in range(first, last, interval):
            for frame, strength in ((f, high), (min(f + interval // 2, last - 1), high * .51)):
                socket.inputs["Strength"].default_value = strength
                socket.inputs["Strength"].keyframe_insert("default_value", frame=frame)
    socket.inputs["Color"].default_value = (*dead, 1)
    socket.inputs["Strength"].default_value = .17
    for name in ("Color", "Strength"):
        socket.inputs[name].keyframe_insert("default_value", frame=B["splash"] + 4)
    for curve in A.fcurves(led.node_tree):
        if curve.data_path.endswith('["Color"].default_value'):
            for k in curve.keyframe_points:
                k.interpolation = "CONSTANT"


def float_particles(col, name, material, origin, first, last, seed, count, scale, radius=.22):
    rng = random.Random(seed)
    for index in range(count):
        f = first + round(index * (last - first) / (count * 2.2))
        velocity = Vector((rng.uniform(-radius, radius), rng.uniform(-radius, radius), rng.uniform(.36, .77)))
        o = sphere(name, col, rng.uniform(.037, .092) * scale, material=material, segs=9)
        o["noclip"] = True
        start = Vector(origin(f)) + Vector((rng.uniform(-.05, .05), rng.uniform(-.04, .04), rng.uniform(-.01, .032)))
        end = min(last, f + rng.randint(15, 29))
        A.key(o, "location", f, start, "LINEAR")
        A.key(o, "location", end, start + velocity)
        A.key(o, "scale", f, (.36,) * 3)
        A.key(o, "scale", f + 9, (.94, .79, 1.15))
        A.key(o, "scale", end, (.03,) * 3)
        T.show(o, (f, end))


def tray(scene, col, maya):
    wood = color("Barista tray walnut", "A46D47", rough=.53)
    underside = color("Tray band chestnut", "765144")
    on_counter = (T.J + .46, 7.64, 1.086)
    held = empty("Maya tray in hand", col, (0, 0, 0), maya["ArmR"])
    surface = empty("Maya tray on counter", col, on_counter)
    for base in (surface, held):
        box("Tray walnut base", col, (.391, .302, .039), (0, 0, .003), wood, base, bevel=.010)
        for dx in (-.183, .183):
            box("Tray raised edge", col, (.026, .298, .048), (dx, 0, .036), underside, base, bevel=.009)
        for dy in (-.142, .142):
            box("Tray raised edge", col, (.365, .025, .048), (0, dy, .036), underside, base, bevel=.009)
    lift, rest = B["tray"], T.line(5, .71)
    approach = Vector(on_counter) + Vector((0, .00, .166))
    T.aim_hand(scene, maya, "R", lift, approach)
    T.LOOK(maya, lift + 12, ArmR=(-105, 8, 5))
    T.aim_hand(scene, maya, "R", rest, approach, 14)
    T.LOOK(maya, rest + 11, ArmR=(-15, 6, 0), Head=(1, 0, -10))
    # Convert the counter transform into Maya's moving grip on both transfer frames.
    for f in range(lift, rest + 1):
        arm = T.sample(scene, held.parent, f)
        end_weight = min(1, (f - lift) / 9, (rest - f) / 9)
        position = Vector(on_counter).lerp((arm @ Vector((0, -.02, -.576))) - Vector((0, 0, .055)), M.ease(end_weight))
        position.z = max(position.z, on_counter[2])
        M.rigid_pose(held, f, arm.inverted() @ M.world_pose(position, Euler((0, 0, .02 * end_weight)).to_quaternion()))
    M.set_span(held, lift, rest, ("location", "rotation_quaternion"))
    T.show(surface, (B["cafe"], lift), (rest, T.END + 1))
    T.show(held, (lift, rest))


def pour(scene, col, kc, outlet, cup, fill, cubes, coffee, ice):
    begin, arrive, drip_end = B["stream"], B["splash"], B["splash"] + 14
    arm = kc["ArmR"]
    prep = B["windup"] + 3
    natural = Vector(A.cur(arm, "rotation_euler", prep))
    settled = Vector(A.rad((-15, 5, 5)))
    lip, receiving = {}, {}
    for f in range(prep, drip_end + 27):
        target = T.sample(scene, outlet, f).translation
        level = M.ease(min(1, (f - prep) / (begin - prep), (drip_end + 26 - f) / 21))
        point = target + Vector((-.352, -.186, .439))
        down = (target - point).normalized()
        axis = Vector((0, 0, 1)).lerp(down, level).normalized()
        pitch, rotation = M.fit_can(arm, P.GRIP, point, axis)
        neutral = natural.lerp(settled, M.ease((f - prep) / (drip_end + 26 - prep)))
        M.linear_keys(arm, f, rotation_euler=neutral.lerp(Vector(rotation), level))
        M.linear_keys(cup, f, rotation_euler=(pitch * level, 0, 0))
        bpy.context.view_layer.update()
        matrix = cup.matrix_world.copy()
        direction = matrix.inverted() @ target
        direction.z = 0
        radius = direction.normalized() * .080
        lip[f] = matrix @ Vector((radius.x, radius.y, .124))
        receiving[f] = target.copy()
    M.set_span(arm, prep, drip_end + 26, ("rotation_euler",))
    M.set_span(cup, prep, drip_end + 26, ("rotation_euler",))
    A.key(fill, "scale", begin - 1, (1, 1, 1))
    A.key(fill, "scale", arrive + 3, (.96, .96, .50), "LINEAR")
    A.key(fill, "scale", drip_end, (.86, .86, .025))
    T.show(fill, (B["cafe"], drip_end + 1))

    segments = [cyl("Continuous iced latte stream", col, .032, 1, material=coffee, verts=13) for _ in range(7)]
    for f in range(begin, drip_end):
        end_fraction = min(1., (f - begin + 1) / max(1, arrive - begin))
        source, target = lip[f], receiving[f]
        side = Vector((-.025, -.011, .022)) * math.sin((f - begin) * .53)
        end_shape = min(1, (drip_end - f) / 7)
        points = [source.lerp(target, i / 7 * end_fraction)
                  + side * math.sin(math.pi * i / 7) for i in range(8)]
        for index, ob in enumerate(segments):
            a, b = points[index:index + 2]
            offset = b - a
            M.rigid_pose(ob, f, M.world_pose((a + b) / 2, offset.to_track_quat("Z", "Y")))
            width = end_shape * (1.30 - index * .09)
            M.linear_keys(ob, f, scale=(width, width, offset.length * 1.25))
    for ob in segments:
        ob["noclip"] = True
        M.set_span(ob, begin, drip_end, ("location", "rotation_quaternion", "scale"))
        T.show(ob, (begin, drip_end))

    rng = random.Random(195)
    for i, original in enumerate(cubes):
        flight = begin + 1 + 2 * i
        start = T.sample(scene, original, flight).translation
        T.show(original, (B["cafe"], flight))
        end = receiving[arrive + i]
        shard = box("Ice outruns the coffee", col, (.039, .037, .035), start, ice, bevel=.006)
        A.key(shard, "location", flight, start, "LINEAR")
        A.key(shard, "location", arrive + i + 1, end + Vector((-.013, -.022, .026)), "LINEAR")
        A.key(shard, "location", arrive + 15 + 2 * i, end + Vector((rng.uniform(-.39, .19), -.21, -1.14)))
        A.key(shard, "rotation_euler", flight, (0, 0, 0))
        A.key(shard, "rotation_euler", arrive + 17 + 2 * i, (.8 * i, 2.6, 1.4))
        T.show(shard, (flight, arrive + 16 + 2 * i))
    for i in range(10):
        start_f = arrive + i % 4
        start = receiving[start_f]
        dot = sphere("Latte bounce droplet", col, rng.uniform(.016, .032), start, coffee, segs=9)
        dot["noclip"] = True
        middle = start + Vector((rng.uniform(-.22, .22), rng.uniform(-.24, .03), rng.uniform(.027, .22)))
        A.key(dot, "location", start_f, start)
        A.key(dot, "location", start_f + 6, middle)
        A.key(dot, "location", start_f + 14, middle + Vector((0, -.08, -.43)))
        A.key(dot, "scale", start_f + 15, (.05,) * 3)
        T.show(dot, (start_f, start_f + 15))


def shock(scene, col, outlet):
    first, last = B["shockwave"], B["shockwave"] + 26
    center = T.sample(scene, outlet, first).translation
    core = emit_mat("Shockwave magenta edge", srgb("FF8CB7"), 2.15)
    outer = mat("Shockwave airy rose", srgb(PINK), emission=srgb(PINK), strength=2.0, alpha=.24)
    for i, (material, width, span) in enumerate(((core, .012, 5.45), (outer, .039, 6.1), (outer, .017, 5.65))):
        ring = rig.torus("Confidence chip shockwave ring", col, .70, width, center + Vector((0, 0, -.042 * i)),
                         material, None, rot=(.09, -.07, 0), seg=50, rseg=6)
        # Expand rapidly through the room while the outer ring softens.
        A.key(ring, "scale", first + 3 * i, (.15, .15, .53), "LINEAR")
        A.key(ring, "scale", first + 11 + 2 * i, (2.05, 2.05, .77), "LINEAR")
        A.key(ring, "scale", last, (span, span, .26), "LINEAR")
        T.show(ring, (first + 3 * i, last))
    smoke = mat("Charcoal violet chip smoke", srgb("827182"), rough=.9, alpha=.43)
    after = mat("Thin lavender steam", srgb("CFC3D5"), rough=.8, alpha=.35)
    orange = emit_mat("Tiny chip overload sparks", srgb("FF6277"), 3.0)
    origin = lambda frame: T.sample(scene, outlet, frame).translation
    float_particles(col, "Chip smoke curl", smoke, origin, B["overload"], B["shockwave"] + 10, 481, 12, .61)
    float_particles(col, "Red chip sparks", orange, origin, B["overload"] + 4, B["shockwave"] + 6, 822, 14, .29)
    float_particles(col, "Steam rises from the disabled chip", after, origin,
                    B["splash"] + 5, T.line(25, .65), 612, 18, .78)


def rockfall(scene, col, cores, stones):
    rng = random.Random(24710)
    spawn_end, collapse = SPAWN_FULL, B["collapse"]
    start = B["assemble"] - 17
    born = [(T.sample(scene, ob, spawn_end), dims) for ob, dims in cores]
    # Read the articulated world poses before the solid Golem is hidden.
    cracked = [T.sample(scene, ob, collapse - 1) for ob, _ in cores]
    spark = emit_mat("Pink gravel shine", srgb(PINK), 1.9)
    origin = cracked[0].translation
    for i, ((entry, dimensions), exit) in enumerate(zip(born, cracked)):
        for j, (side, tier) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
            size = Vector((dimensions[0] * .46, dimensions[1] * .91, dimensions[2] * .44))
            shard = box("Golem dislocated granite block", col, tuple(size), material=stones[(i + j) % 3],
                        bevel=.029, rot=(.03, -.12, .1))
            displacement = Vector((side * dimensions[0] * .24, 0, tier * dimensions[2] * .24))
            destination, release = entry @ displacement, exit @ displacement
            dispersed = destination + Vector((rng.uniform(-1.25, .90), rng.uniform(-.83, .85), rng.uniform(-.35, 1.20)))
            dispersed.z = max(.18, dispersed.z)
            f = start + rng.randint(0, 10)
            M.rigid_pose(shard, f, M.world_pose(dispersed, Euler((rng.random(), .66, -.74)).to_quaternion()))
            A.key(shard, "scale", f, (.25,) * 3)
            M.rigid_pose(shard, spawn_end, M.world_pose(destination, entry.to_quaternion()))
            A.key(shard, "scale", spawn_end, (1.65,) * 3, "CONSTANT")
            M.set_span(shard, f, spawn_end, ("location", "rotation_quaternion"))
            M.rigid_pose(shard, collapse, M.world_pose(release, exit.to_quaternion()))
            A.key(shard, "scale", collapse, (1.82,) * 3, "CONSTANT")
            radius, theta = rng.uniform(.19, 1.67), rng.uniform(0, math.tau)
            ground = Vector((origin.x + radius * math.cos(theta), origin.y + radius * math.sin(theta), 0))
            if j in (1, 3):
                ground.y += 1.11
            rest_scale = (.68, .62, .64)
            rest_rotation = Euler((.05, -.04, theta)).to_quaternion()
            half_height = sum(abs(rest_rotation.to_matrix()[2][axis]) * size[axis] * rest_scale[axis] / 2
                              for axis in range(3))
            ground.z = (-.049 if ground.y < -.67 else 0.0) + half_height + .0015
            lurch = collapse + rng.randint(9, 15)
            land = collapse + rng.randint(24, 35)
            up = release.lerp(ground, .28) + Vector((0, 0, .26))
            M.rigid_pose(shard, lurch, M.world_pose(up, Euler((.41, .8, theta * .72)).to_quaternion()))
            M.rigid_pose(shard, land, M.world_pose(ground, rest_rotation))
            A.key(shard, "scale", land, rest_scale, "CONSTANT")
            M.set_span(shard, collapse, land, ("location", "rotation_quaternion"))
            T.show(shard, (f, spawn_end), (collapse, T.END + 1))
            if j in (1, 2):
                glint = box("Pink rock glimmer", col, (.062, .062, .062), ground, spark, bevel=.008)
                A.key(glint, "location", collapse + 2, release)
                A.key(glint, "location", land - 10, up + Vector((.08, 0, .13)))
                A.key(glint, "location", land, ground)
                A.key(glint, "rotation_euler", collapse + 2, (.0, .0, theta))
                A.key(glint, "rotation_euler", land, (2.34, -.58, theta))
                A.key(glint, "scale", land + 6, (.035,) * 3)
                T.show(glint, (collapse + 2, land + 6))


def stage(scene, cast, col, cores, stones, gone):
    kc, mir, mrm = (cast[who] for who in ("KC", "Mir", "MrM"))
    chip, outlet, led = P.chip(mir, col)
    T.show(chip, (1, gone))
    chip_light(led)
    cup, fill, cubes, coffee, ice = P.latte(col, kc)
    T.show(cup, (B["cafe"], T.END + 1))
    mug = props_ep02.coffee_mug(col, "Mr. M empty cafe mug", parent=mrm.hand("R"), loc=(.03, -.20, -.010))
    mug.rotation_euler.x = math.radians(52)
    T.show(mug, (B["mrm"], B["mrm_out"]))
    tray(scene, col, cast["Maya"])
    pour(scene, col, kc, outlet, cup, fill, cubes, coffee, ice)
    shock(scene, col, outlet)
    rockfall(scene, col, cores, stones)
    sweat = mat("Mir cool blue sweat", srgb("9DDCEC"), rough=.32)
    for i, (x, z) in enumerate(((.163, .31), (-.167, .28), (-.180, .335))):
        position = (x, -.123, z)
        ob = sphere("Mir panic sweat", col, .028, position, sweat, mir["Head"], scale=(.66, .49, 1.32), segs=11)
        ob.rotation_euler.y = .29 * (-1) ** i
        first = B["overload"] + 2 + 6 * i
        for f in range(first, B["shockwave"], 26):
            A.key(ob, "location", f, position, "LINEAR")
            A.key(ob, "location", f + 18, (x * 1.09, -.133, z - .099), "LINEAR")
        T.show(ob, (first, B["shockwave"] + 1))
