"""Stage the café comedy, Main Street chase and dorm entrance on the same set."""

import json
import math
from pathlib import Path

import bpy
from mathutils import Vector

from . import anim as A, motion_ep09 as M, sets_ep10 as S


ROOT = Path(__file__).resolve().parents[3]
AUD = ROOT / "Audio" / "EP10"
TIMELINE = json.loads((AUD / "timeline.json").read_text(encoding="utf-8"))
LINES = {int(row["id"][1:]): row for row in TIMELINE["lines"]}
B = {name: A.t2f(time) for name, time in TIMELINE["beats"].items()}
END = round(TIMELINE["duration"] * A.FPS)
J, H = S.JAVA, S.MILLER
TRIO = "KC", "Mir", "Michael"
STATIONS = {"KC": (J - .27, 5.90, 102), "Michael": (J - 1.63, 6.18, 88),
            "Terry": (J + .46, 4.48, 136), "Maya": (J + 1.73, 6.23, -96)}
COUNTER = (J + .89, 6.21)
BARISTA = (J + .84, 8.38)
TABLE = {"KC": (J - 1.39, 6.14), "Michael": (J - 1.58, 4.31)}
CURB = {"KC": (J - .75, .30), "Michael": (J + 1.88, 1.02), "Mir": (J + .53, 2.42)}
WAYNE = {"KC": (1.55, .36), "Michael": (3.66, 1.23), "Mir": (4.85, 2.67)}
DORM = {"KC": (13.00, .18), "Michael": (9.99, 1.69), "Mir": (15.34, 2.04)}
POUR_KC = (13.82, 2.02)
POUR_MIR = DORM["Mir"]
BENCH_BACK = (11.31, 3.40)
GROW_END = A.t2f(TIMELINE["beats"]["grow"] + .67)
ARRIVE_BOSS = (12.59, -2.30)
GIRL_OUT = B["shockwave"] + 44
LATE_MAYA = B["dean_out"]
LOOK = M.gesture


def line(n, fraction=0):
    row = LINES[n]
    return A.t2f(row["start"] + (row["end"] - row["start"]) * fraction)


def show(obj, *windows):
    frames = {1, *(f for interval in windows for f in interval if f <= END)}
    for frame in sorted(frames):
        A.hide(obj, frame, not any(first <= frame < last for first, last in windows))


def sample(scene, obj, frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    return obj.matrix_world.copy()


def walk(actor, first, last, a, b, **options):
    if actor.name == "KC":
        options.setdefault("keep_arms", ("R",))
    return M.walk(actor, first, last, a, b, **options)


def aim_hand(scene, actor, side, frame, target, duration=8):
    arm = actor["Arm" + side]
    A.key(arm, "rotation_euler", frame - duration, A.cur(arm, "rotation_euler", frame - duration))
    sample(scene, arm, frame)
    local = arm.parent.matrix_world.inverted() @ Vector(target) - arm.location
    turn = Vector((0, -.02, -.55)).rotation_difference(local)
    A.key(arm, "rotation_euler", frame, turn.to_euler("XYZ", arm.rotation_euler))


def bump(scene, tyr, tyr_side, friend, side, frame):
    shoulder = sample(scene, tyr["Arm" + tyr_side], frame).translation
    other = sample(scene, friend["Arm" + side], frame).translation
    contact = (shoulder + other) / 2
    contact.z = 1.05
    aim_hand(scene, tyr, tyr_side, frame, contact, 5)
    aim_hand(scene, friend, side, frame, contact, 6)
    LOOK(tyr, frame + 6, duration=6, **{"Arm" + tyr_side: (-7, 5 if tyr_side == "R" else -5, 0)})
    LOOK(friend, frame + 8, duration=8, **{"Arm" + side: (-11, 5 if side == "R" else -5, 0)})


def café(scene, cast, entrance):
    kc, mir, michael, terry, maya = (cast[n] for n in (*TRIO, "Terry", "Maya"))
    start = B["cafe"]
    for actor in (kc, michael, terry, maya):
        A.place(actor, start, *STATIONS[actor.name], z=.007)
        A.pose(actor, start)
    LOOK(kc, start + 8, ArmR=(-17, 5, 3), Head=(1, -4, 14))
    LOOK(kc, line(2, .50), ArmL=(-40, -26, 2), Head=(-4, -6, 8))
    LOOK(kc, line(2, .85), ArmL=(-7, -10, 0), Head=(3, 2, 0))
    LOOK(terry, line(2, .36), ArmR=(-43, 36, 1), Head=(4, 0, 13))
    LOOK(terry, line(2, .68), ArmR=(-7, 10, 0), Head=(-4, 0, 1))
    LOOK(michael, line(3, .27), ArmR=(-42, 21, -9), ArmL=(-7, -5, 0), Torso=(-5, 0, -3), Head=(-4, 0, 1))
    LOOK(michael, line(3, .53), ArmR=(-71, 34, -7), ArmL=(-17, -10, -2), Head=(2, 0, 8))
    LOOK(michael, line(3, .88), Torso=(0, 0, 0), ArmR=(-8, 8, 0), Head=(-7, 3, 11))
    LOOK(maya, line(4, .07), ArmL=(-81, -30, -7), Head=(0, -5, 9))
    LOOK(maya, line(4, .15), ArmL=(-9, -7, 0), Head=(-3, 3, -9))
    bend, behind, station = (J + 3.16, 6.21), (J + 3.16, 8.48), (BARISTA[0], 8.48)
    lift = B["tray"]
    walk(maya, line(4, .16), line(4, .41), STATIONS["Maya"][:2], bend, stride=.47)
    walk(maya, line(4, .41) + 1, line(4, .735), bend, behind, stride=.51, swing=15)
    walk(maya, line(4, .735) + 1, lift - 14, behind, station, stride=.49, swing=12)
    walk(maya, lift - 13, lift - 7, station, BARISTA, stride=.34, swing=10)
    M.turn(maya, lift - 7, lift - 1, 0)
    LOOK(kc, line(5, .31), ArmL=(-40, -25, 10), Head=(8, 0, -9))
    LOOK(kc, line(5, .63), ArmL=(-16, -22, 2), Head=(-4, 2, 38))
    LOOK(kc, line(6) + 8, Head=(-2, 0, 0))

    t1, t2 = B["dap_kc"], B["dap_michael"]
    handshake, farewell = (J - .52, 4.65), (J - .67, 4.90)
    walk(terry, line(5, .59), line(6, .14), STATIONS["Terry"][:2], handshake, stride=.40, swing=12)
    M.turn(terry, line(6, .14), t1 - 4, 181)
    M.turn(kc, line(5, .61), line(6, .10), 1)
    bump(scene, terry, "R", kc, "L", t1)
    walk(terry, t1 + 6, t2 - 4, handshake, farewell, stride=.28, swing=7, heading=181)
    M.turn(michael, t1 - 12, t2 - 5, -4)
    bump(scene, terry, "L", michael, "L", t2)
    LOOK(terry, t2 + 10, Head=(-7, 2, -27))
    for hinge, angle in entrance:
        A.door(hinge, B["java_open"], angle=angle, dur=18)
    open_path = (J - .55, 4.24)
    walk(terry, t2 + 8, B["java_open"] + 17, farewell, open_path, stride=.50, swing=14)
    walk(terry, B["java_open"] + 18, B["terry_out"] - 1, open_path, (J - .54, 1.62), stride=.54)

    A.place(mir, start, *S.SEAT, 180, z=.115)
    for side in ("R", "L"):
        leg = mir["Leg" + side]
        A.key(leg, "location", start, (leg.location.x, leg.location.y, .60), "CONSTANT")
    A.pose(mir, start, "sit", LegR=(-86, 0, 0), LegL=(-86, 0, 0),
           Head=(7, 0, -7), Torso=(3, 0, 0), ArmR=(-18, 11, 0), ArmL=(-16, -10, 0))
    LOOK(mir, line(2, .84), ArmR=(-76, 16, -12), Head=(-5, -4, -22))
    LOOK(mir, line(3, .14), ArmR=(-19, 11, 0), Head=(5, -3, -12))
    LOOK(mir, line(5, .85), Head=(8, 3, -37), ArmL=(-35, -12, -2))
    LOOK(mir, line(6, .74), Head=(3, 0, -12), ArmL=(-16, -9, 0))

    walk(kc, line(7, .34), line(7, .57), STATIONS["KC"][:2], TABLE["KC"], stride=.44)
    M.turn(kc, line(7, .57), line(7, .70), 229)
    walk(michael, line(7) + 4, line(7, .43), STATIONS["Michael"][:2], TABLE["Michael"], stride=.48, swing=12)
    M.turn(michael, line(7, .43), line(7, .64), 246)
    LOOK(michael, line(7, .71), ArmL=(-48, -27, 0), Head=(4, 0, -15))
    LOOK(michael, line(7, .92), ArmL=(-10, -15, 0), Head=(-3, 0, 8))
    LOOK(mir, line(7, .47), ArmL=(-134, 45, 18), Head=(-8, 2, -20))
    LOOK(mir, line(7, .61), ArmL=(-26, -11, 0), Head=(4, 0, 9))
    LOOK(mir, line(8, .34), ArmL=(-45, -22, 8), Head=(4, -3, 15))
    LOOK(mir, B["chip_on"], ArmR=(-122, -10, 17), ArmL=(-15, -11, 0), Head=(7, 4, 9))
    LOOK(mir, B["chip_on"] + 10, ArmR=(-60, 18, 4), Head=(-5, 0, 5))
    LOOK(michael, line(9, .62), ArmR=(-82, 26, -9), Head=(4, 3, 9))
    LOOK(michael, line(9, .95), ArmR=(-12, 9, 0))
    LOOK(mir, line(10, .32), ArmR=(-70, 38, -20), ArmL=(-29, -32, 8), Head=(1, 1, -10))
    LOOK(mir, line(10, .67), ArmR=(-46, -23, -18), ArmL=(-51, 23, 8), Head=(-9, 4, -20))
    LOOK(kc, line(11, .26), Head=(5, -10, 16), ArmL=(-37, -21, 4))
    LOOK(kc, line(11, .54), Head=(5, 9, -19))
    LOOK(kc, line(11, .96), Head=(-3, 0, 4), ArmL=(-8, -10, 0))

    stand, upright = B["take_stand"], B["take_stand"] + 27
    # Push up, then step clear of the chair before taking the track alongside the table.
    free = (J - 2.31, 4.83)
    for offset, position, yaw, ar, al, torso in (
        (0, (*S.SEAT, .115), 180, -86, -86, 3),
        (8, (J - 2.99, 4.90, .168), 171, -78, -75, 4),
        (17, (J - 2.58, 4.91, .157), 127, -35, -62, 14),
        (27, (*free, .007), 93, 0, 0, 0),
    ):
        f = stand + offset
        A.place(mir, f, *position[:2], yaw, z=position[2], interp="LINEAR")
        A.pose(mir, f, LegR=(ar, 0, 0), LegL=(al, 0, 0), Torso=(torso, 0, 0),
               ArmR=(-11, 12, 0), ArmL=(-12, -10, 0), interp="LINEAR")
    corner = (COUNTER[0], 4.80)
    walk(mir, upright + 1, line(12, .65), free, corner, stride=.56, swing=11)
    chairs_clear = (J + 2.62, 4.31)
    walk(michael, line(11, .22), line(11, .79), TABLE["Michael"], chairs_clear, stride=.38, swing=10)
    M.turn(michael, line(11, .79), line(12) - 1, 228)
    walk(mir, line(12, .65) + 1, line(12, .93), corner, COUNTER, stride=.49, swing=10)
    M.turn(mir, line(12, .93), line(13) + 4, 174)
    LOOK(mir, line(13, .35), ArmR=(-61, 30, -15), Head=(-6, 2, -22))
    LOOK(mir, line(13, .68), ArmR=(-42, 21, -7), Head=(-1, 2, -12), Torso=(-5, 0, 0))
    LOOK(mir, line(14, .31), ArmR=(-17, 8, -2), Head=(4, -4, -16), Torso=(3, 0, 0))
    LOOK(maya, line(13, .32), Head=(6, 8, -6))
    LOOK(maya, line(14, .56), ArmR=(-16, 12, 3), Head=(9, 4, -8), Torso=(4, 0, 0))
    LOOK(maya, line(14, .93), ArmR=(-12, 7, 1), Head=(-1, 0, -3), Torso=(0, 0, 0))
    LOOK(mir, line(15, .31), ArmL=(-31, -43, 0), Head=(6, -6, -19), Torso=(-7, 0, 3))
    LOOK(mir, B["overload"], ArmR=(-65, 25, 8), ArmL=(-67, -34, -2), Head=(3, 7, -25))
    LOOK(mir, line(15, .83), ArmR=(-35, 35, 1), Head=(-8, -7, -29), Torso=(-8, 3, -5))
    LOOK(kc, B["overload"] + 7, Head=(8, -4, 36), ArmL=(-45, -39, 5))
    LOOK(michael, B["overload"] + 9, Head=(0, 6, 44), ArmL=(-47, -37, -2))

    quake = B["shockwave"]
    back = B["overload"] + 35
    walk(maya, back, back + 13, BARISTA, station, stride=.30, swing=11)
    walk(maya, back + 14, quake + 13, station, behind, stride=.55, swing=15)
    walk(maya, quake + 14, GIRL_OUT - 1, behind, (J + 5.60, 7.83), stride=.58, swing=17)
    near, sidewalk = (J - .27, 4.02), (J - .34, 1.02)
    walk(michael, B["overload"] + 34, quake + 21, chairs_clear, near, stride=.53, swing=17)
    walk(michael, quake + 22, quake + 54, near, sidewalk, stride=.59, swing=24)
    walk(michael, quake + 55, quake + 79, sidewalk, CURB["Michael"], stride=.62, swing=28)
    bend = (J - .72, 4.49)
    walk(kc, quake + 5, quake + 33, TABLE["KC"], bend, stride=.52, swing=18)
    walk(kc, quake + 34, quake + 87, bend, CURB["KC"], stride=.64, swing=22)
    walk(mir, quake + 12, quake + 82, COUNTER, CURB["Mir"], stride=.58, swing=20)


def run_to_campus(cast):
    kc, mir, michael, golem, wayne = (cast[n] for n in (*TRIO, "Golem", "Wayne"))
    stop = B["freeze"] - 1
    cold = {"KC": (12.63, -.16), "Mir": (11.12, 1.37), "Golem": (7.35, -1.72)}
    for actor in (kc, mir, golem):
        x, y = cold[actor.name]
        z = -.049 if actor == golem else 0
        A.place(actor, 1, x, y, 90, z=z + .007)
        distance = 2.36 if actor == golem else 3.97 if actor == mir else 1.42
        walk(actor, 2, stop + 18, (x, y), (x + distance, y), stride=.66 if actor == golem else .54,
             swing=25, floor=lambda _, height=z: height)
        LOOK(actor, 39, Head=(-3, 0, -46))
        LOOK(actor, 71, Head=(4, 0, -17))
        for ob in (actor["Root"], *(actor[part] for part in A.PARTS)):
            for property_name in ("location", "rotation_euler"):
                for curve in A.fcurves(ob):
                    if curve.data_path == property_name:
                        points = curve.keyframe_points
                        for index in reversed(range(len(points))):
                            if stop < points[index].co.x < B["cafe"]:
                                points.remove(points[index], fast=True)
                        curve.update()
                A.key(ob, property_name, stop, A.cur(ob, property_name, stop), "CONSTANT")
                rewind = B["rewind"]
                ticks = {*range(rewind, B["cafe"], 3), B["cafe"] - 1}
                A.key(ob, property_name, rewind - 1, A.cur(ob, property_name, stop), "CONSTANT")
                for frame in sorted(ticks):
                    at = stop * (1 - (frame - rewind) / max(1, B["cafe"] - rewind - 1))
                    A.key(ob, property_name, frame, A.cur(ob, property_name, max(1, at)), "LINEAR")

    spawn = (J - 2.85, -2.32)
    A.place(golem, B["assemble"], *spawn, 78, z=-.042)
    A.pose(golem, B["assemble"], ArmR=(-14, 11, 0), ArmL=(18, -13, 0), Head=(5, 0, 1))
    for actor, first, last, heading in (
        (kc, B["shockwave"] + 88, B["wayne"] - 1, 105),
        (michael, B["shockwave"] + 80, B["wayne"] - 1, -4),
        (mir, B["shockwave"] + 83, B["wayne"] - 1, -65),
    ):
        walk(actor, first, last, CURB[actor.name], WAYNE[actor.name], stride=.58, swing=22)
        M.turn(actor, last, last + 14, heading)
        LOOK(actor, line(16, .75), Head=(4, 1, -47 if actor == mir else -16))
        LOOK(actor, line(17, .33), Head=(0, -2, -74 if actor == mir else -12))
        LOOK(actor, line(17, .94), Head=(4, 1, -20 if actor == mir else 3))

    linger = (.55, -2.29)
    swing_point = (3.50, -2.30)
    walk(golem, B["assemble"] + 10, B["wayne"] - 1, spawn, linger,
         stride=.82, swing=31, floor=lambda _: -.049)
    walk(golem, B["wayne"], B["swing"] - 20, linger, swing_point,
         stride=.68, swing=22, floor=lambda _: -.049)
    M.turn(golem, B["swing"] - 20, B["swing"] - 5, -139)
    LOOK(golem, B["swing"] - 12, ArmR=(25, 32, 7), ArmL=(-22, -10, 0), Head=(13, 6, -8), Torso=(-9, 0, 1))
    LOOK(golem, B["swing"] + 2, ArmR=(-60, 52, 16), ArmL=(-4, -17, 0), Head=(10, 2, -9), Torso=(8, 0, 6))
    LOOK(golem, B["swing"] + 13, ArmR=(-50, 27, 14), Head=(21, 9, 9), Torso=(14, 0, 13))
    LOOK(golem, B["grow"], ArmR=(-20, 25, 0), ArmL=(-22, -22, 0), Torso=(-5, 0, 0), Head=(-4, 1, 2))
    root = golem["Root"]
    base = (1.72,) * 3
    grown = (1.87,) * 3
    A.key(root, "scale", 1, base, "CONSTANT")
    A.key(root, "scale", B["grow"], base)
    A.key(root, "scale", GROW_END, grown, "CONSTANT")
    golem["Root"].scale = grown
    walk(golem, GROW_END + 6, line(23, .47), swing_point, ARRIVE_BOSS, stride=.86, swing=29, floor=lambda _: -.049)
    M.turn(golem, line(23, .47), line(23, .70), 153)
    LOOK(golem, line(23, .75), Torso=(9, 0, -3), Head=(15, -4, -5), ArmR=(-36, 29, 0), ArmL=(-33, -29, 6))
    LOOK(golem, B["splash"] + 7, Torso=(1, 0, 3), Head=(-7, 3, 6), ArmR=(-43, 38, 9))
    LOOK(golem, B["collapse"], Torso=(7, 0, -3), Head=(11, 4, -4), ArmR=(-22, 21, 5))

    edge, conversational, leaving = (6.90, 2.59), (6.31, 2.49), (8.23, 2.46)
    A.place(wayne, B["wayne"], *edge, -155, z=.007)
    A.pose(wayne, B["wayne"], Head=(3, 0, 9))
    walk(wayne, B["wayne"] + 1, line(18, .27), edge, conversational, stride=.45, swing=13)
    M.turn(wayne, line(18, .27), line(18, .44), -58)
    LOOK(wayne, line(18, .56), ArmR=(-61, 25, 8), Head=(-5, -4, 14))
    LOOK(wayne, line(18, .91), ArmR=(-13, 13, 0), Head=(1, 5, -5))
    LOOK(kc, line(19, .29), ArmL=(-54, -37, 2), Head=(-1, -7, -19))
    duck = B["swing"]
    A.glide(kc, duck - 13, duck, (1.63, .38), z1=.007)
    LOOK(kc, duck, duration=11, Torso=(36, 0, -11), Head=(12, 0, 9), ArmL=(-96, -40, -11))
    A.glide(kc, duck + 7, duck + 22, WAYNE["KC"], z1=.007)
    LOOK(kc, duck + 21, duration=13, Torso=(0, 0, 0), Head=(5, 0, 14), ArmL=(-12, -11, 1))
    LOOK(mir, line(20, .37), Head=(13, 4, -20), ArmL=(-41, -17, -4), Torso=(-7, 0, 0))
    LOOK(michael, B["grow"] + 6, ArmR=(-45, 27, -3), Head=(-2, -7, -22))
    LOOK(wayne, line(20, .26), ArmL=(-52, -34, 10), Head=(6, 0, 19))
    LOOK(wayne, line(20, .78), ArmR=(-124, 37, 16), ArmL=(-10, -10, 0), Head=(-9, 0, -11))
    walk(wayne, line(20, .63), B["wayne_out"] - 1, conversational, leaving,
         stride=.46, swing=16, keep_arms=("R",))
    LOOK(wayne, line(20, .93), ArmR=(-12, 12, 0))
    walk(kc, line(20, .77), line(21, .84), WAYNE["KC"], DORM["KC"], stride=.54, swing=20)
    give_room = (5.14, 1.86)
    walk(michael, line(20, .78), line(21, .22), WAYNE["Michael"], give_room, stride=.46, swing=15)
    walk(michael, line(21, .22) + 1, line(21, .75), give_room, DORM["Michael"], stride=.52, swing=16)
    pass_bench, earlier = (12.79, 1.43), (8.28, 1.36)
    walk(mir, line(20, .68), line(21, .19), WAYNE["Mir"], earlier, stride=.58, swing=15)
    walk(mir, line(21, .19) + 1, line(21, .59), earlier, pass_bench, stride=.57, swing=15)
    walk(mir, line(21, .59) + 1, line(21, .93), pass_bench, DORM["Mir"], stride=.55, swing=20)
    M.turn(kc, line(21, .85), line(22, .36), 65)
    M.turn(mir, line(21, .91), line(22, .22), 9)
    M.turn(michael, line(21, .76), line(22, .40), 167)


def dorm(scene, cast, doors):
    kc, mir, michael, mrm, dean, maya = (cast[n] for n in (*TRIO, "MrM", "Dean", "Maya"))
    for hinge, angle in doors:
        A.door(hinge, B["dorm_open"], angle=angle, dur=26)
    foyer, landing = (H + .10, 5.64), (H + .13, 3.37)
    A.place(mrm, B["mrm"], *foyer, 0, z=S.LANDING + .007)
    A.pose(mrm, B["mrm"], ArmR=(-48, 14, -7), Head=(-4, -1, 1))
    upstairs = lambda _: S.LANDING
    walk(mrm, B["mrm"] + 1, line(21, .37), foyer, landing, stride=.47, swing=14,
         floor=upstairs, keep_arms=("R",))
    LOOK(mrm, B["mrm_sip"], ArmR=(-124, -24, -5), Head=(-14, -3, 7))
    LOOK(mrm, line(21, .43), ArmR=(-51, 14, 1), Head=(2, 6, 29))
    LOOK(mrm, line(21, .78), ArmL=(-61, -40, 1), Head=(8, 0, -9))
    LOOK(mrm, line(22, .54), ArmL=(-118, -32, 4), ArmR=(-18, 15, 2), Head=(-4, -7, 9))
    walk(mrm, line(22, .61), B["mrm_out"] - 1, landing, (H + 2.66, 3.36),
         stride=.49, swing=12, floor=upstairs)
    LOOK(mrm, line(22, .64), ArmL=(-26, -7, 0))

    bench_turn = (10.02, BENCH_BACK[1])
    walk(michael, line(23) + 1, line(23, .49), DORM["Michael"], bench_turn, stride=.49, swing=12)
    walk(michael, line(23, .49) + 1, line(23, .80), bench_turn, BENCH_BACK, stride=.48, swing=11)
    M.turn(michael, line(23, .80), line(24, .13), -18)
    LOOK(michael, line(23, .85), ArmR=(-19, 6, 0), Head=(4, 0, -16))
    LOOK(michael, line(24, .18), Torso=(12, 0, 4), ArmL=(-26, -10, 6), Head=(-8, 0, 23))
    A.glide(michael, line(23, .85), line(24, .18), BENCH_BACK, z1=.01)

    walk(kc, line(24) + 1, B["windup"] - 5, DORM["KC"], POUR_KC, stride=.46, swing=16)
    M.turn(kc, B["windup"] - 9, B["windup"] + 5, 118)
    LOOK(kc, B["windup"], ArmR=(20, 22, -15), ArmL=(-34, -19, 3), Head=(-4, 2, 7), Torso=(-6, 0, -4))
    LOOK(kc, B["stream"] - 5, ArmL=(-21, -24, 8), Head=(5, 0, -4), Torso=(1, 0, 0))
    LOOK(kc, B["splash"] + 26, ArmL=(-12, -3, 0), Head=(1, 3, 9))
    LOOK(mir, B["windup"] - 2, ArmR=(-12, 3, -1), ArmL=(-15, -15, 1), Head=(0, 0, -5))
    LOOK(mir, B["splash"] - 2, Head=(7, 0, -12), ArmL=(-44, -29, 0), ArmR=(-10, 3, 0))
    LOOK(mir, B["splash"] + 10, duration=10, Head=(13, 4, 21), Torso=(7, 2, 4), ArmL=(-35, -35, -4))
    LOOK(mir, B["quiet"] + 4, duration=21, Head=(-7, 0, 8), Torso=(0, 0, 0), ArmL=(-10, -12, 0))
    M.turn(kc, B["quiet"] - 16, B["quiet"] + 3, 13)

    # While the Dean approaches, Michael comes back around the same end of the bench.
    LOOK(michael, B["quiet"] + 4, Torso=(0, 0, 0), ArmL=(-12, -10, 0))
    walk(michael, line(25, .21), line(25, .51), BENCH_BACK, bench_turn, stride=.45, swing=16)
    walk(michael, line(25, .51) + 1, line(25, .93), bench_turn, (10.03, 1.40), stride=.49, swing=20)
    stay = (12.23, 1.38)
    walk(michael, line(26) + 2, line(26, .58), (10.03, 1.40), stay, stride=.47, swing=19)
    M.turn(michael, line(26, .58), line(26, .77), 19)

    office, declare, exit_dean = (H - .27, 5.63), (H - .39, 3.34), (H + 2.89, 3.35)
    A.place(dean, B["dean"], *office, -6, z=S.LANDING + .007)
    A.pose(dean, B["dean"], Head=(6, 0, -10), ArmR=(-24, 23, 0))
    walk(dean, B["dean"] + 1, line(26, .34), office, declare, stride=.48, swing=26, floor=upstairs)
    LOOK(dean, line(26, .44), ArmR=(-68, 26, -3), Head=(10, 2, 5), Torso=(11, 0, 0))
    LOOK(dean, line(26, .68), ArmR=(-103, 35, -1), Head=(0, 0, 11), Torso=(8, 0, 0))
    start_exit = line(26, .70)
    walk(dean, start_exit, B["dean_out"] - 1, declare, exit_dean, stride=.55, swing=26, floor=upstairs,
         keep_arms=("R",))
    LOOK(dean, line(26, .93), ArmR=(-26, 8, 1), Torso=(0, 0, 0))

    near, hello = (H + 3.02, 1.38), (H + 1.20, .91)
    A.place(maya, LATE_MAYA, *near, -78, z=.007)
    A.pose(maya, LATE_MAYA)
    walk(maya, LATE_MAYA + 1, line(27, .60), near, hello, stride=.45, swing=15, keep_arms=("R",))
    LOOK(maya, line(27, .53), ArmR=(-76, 27, 0), Head=(2, -5, 11))
    LOOK(maya, line(27, .91), ArmR=(-14, 10, -6), Head=(5, 0, 18))
    M.turn(maya, line(27, .60), line(28, .15), -134)
    M.turn(kc, line(27, .23), line(28, .15), 80)
    LOOK(kc, line(28, .53), ArmL=(-44, -29, 10), Head=(6, -4, -9))
    LOOK(kc, line(28, .85), ArmL=(-11, -9, 0), Head=(-1, 4, 0))
    M.turn(mir, line(28, .15), line(28, .52), 43)
    LOOK(mir, line(29, .52), Torso=(-9, 0, 0), Head=(-4, 3, 9), ArmR=(-30, 28, 2), ArmL=(-28, -31, 0))

    base, lift, top, gone = B["recoil"], B["retreat"] - 3, B["retreat"] + 8, B["button"] + 10
    first_step = (H + .14, 2.51)
    top_step = (H + .10, 3.57)
    walk(mir, base, lift, POUR_MIR, first_step, heading=5, stride=.42, swing=33)
    LOOK(mir, lift, Torso=(8, 0, 0), ArmL=(-58, -31, 4), ArmR=(-35, 20, -3))
    for f in range(lift + 1, top + 1):
        t = (f - lift) / (top - lift)
        xy = Vector(first_step).lerp(Vector(top_step), t)
        z = S.LANDING * t + .26 * math.sin(math.pi * t)
        M.linear_keys(mir["Root"], f, location=(*xy, z + .007))
        for side, sign in (("R", 1), ("L", -1)):
            M.linear_keys(mir["Leg" + side], f, rotation_euler=A.rad((24 * sign * math.sin(math.pi * t), 0, 0)))
    M.set_span(mir["Root"], lift + 1, top, ("location",))
    for side in ("R", "L"):
        M.set_span(mir["Leg" + side], lift + 1, top, ("rotation_euler",))
    walk(mir, top + 1, gone - 1, top_step, (H + .10, 5.50), heading=5, stride=.57,
         swing=36, floor=upstairs)
    for offset, (actor, tilt) in enumerate(((michael, 8), (maya, -11), (kc, 9))):
        laugh = B["button"] + 12 + 3 * offset
        M.turn(actor, laugh - 9, laugh + 6, -25 if actor == maya else 31 if actor == michael else 16)
        for tick in (0, 15, 31, 52):
            LOOK(actor, laugh + tick, duration=7, Torso=(-6, 0, tilt / 2),
                 Head=(6 if tick % 2 else -11, 3, tilt),
                 ArmL=(-30 if tick < 31 else -12, -22, -2))
            LOOK(actor, laugh + tick + 7, duration=6, Torso=(4, 0, -tilt / 2), Head=(3, -3, tilt))
    return gone
