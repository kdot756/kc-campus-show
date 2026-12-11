"""Animate The Off-Campus Energy Drink against the final dialogue and mix."""

import json
import math
import random
import sys
import traceback
from pathlib import Path

import bpy
from mathutils import Euler, Quaternion, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
AUD = ROOT / "Audio" / "EP09"
LOG = HERE / "renders" / "EP09"
sys.path.insert(0, str(HERE))

from kc import anim as A, motion_ep09 as M, props_ep02, props_ep09 as P, rig, sets, sets_ep08, sets_ep09 as S
from kc.rig import srgb
from kc.util import box, coll, emit_mat, empty, sphere

TIMELINE = json.loads((AUD / "timeline.json").read_text(encoding="utf-8"))
LINES = {int(line["id"][1:]): line for line in TIMELINE["lines"]}
B = {name: A.t2f(time) for name, time in TIMELINE["beats"].items()}
END = round(TIMELINE["duration"] * A.FPS)
TRIO = ("KC", "Mir", "Michael")
STORE = {"KC": (-1.61, .52, 12), "Mir": (.51, .86, -12), "Michael": (-.76, -.59, 1)}
QUAD = {"KC": (-2.01, -2.78, 174), "Mir": (.12, -2.59, 183), "Michael": (-3.29, -3.24, 165),
        "Maya": (1.60, -2.62, 195)}
BOOK = (.30, 5.65, .080)
GRIP = (-.226, 0, -.548)


def line(n, fraction=0):
    row = LINES[n]
    return A.t2f(row["start"] + (row["end"] - row["start"]) * fraction)


def look(actor, frame, **parts):
    M.gesture(actor, frame, **parts)


def arm_to(scene, actor, side, frame, target):
    arm = actor["Arm" + side]
    A.key(arm, "rotation_euler", frame - 8, A.cur(arm, "rotation_euler", frame - 8))
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    direction = arm.parent.matrix_world.inverted() @ Vector(target) - arm.location
    angle = Vector((0, -.02, -.55)).rotation_difference(direction).to_euler()
    A.key(arm, "rotation_euler", frame, angle)


def carry_walk(actor, start, end, a, b, side=None, cycle=28, swing=20):
    return M.walk(actor, start, end, a, b, carry=side, stride=.43 if cycle >= 20 else .62, swing=swing)


def store_action(scene, c):
    for who, (x, y, yaw) in STORE.items():
        A.place(c[who], B["store"], S.STORE_X + x, y, yaw)
        A.pose(c[who], B["store"], Head=(4 if who == "KC" else 0, 0, 0))
    kc, mir, michael = (c[who] for who in TRIO)
    look(kc, line(3, .34), ArmR=(-118, 27, -16), Head=(8, -9, 11))
    look(kc, line(3, .74), ArmR=(-28, 22, 0), Head=(-5, 0, 18))
    x = S.STORE_X + .51
    M.turn(mir, line(4) + 4, B["reach"] - 12, 180)
    M.walk(mir, B["reach"] - 11, B["grab"] - 16, (x, .86), (x, 1.192), stride=.34, swing=13)
    look(mir, B["grab"] - 9, Head=(8, 0, 0))
    look(mir, B["grab"], ArmR=(-88, 0, 0))
    M.walk(mir, B["grab"] + 2, B["grab"] + 17, (x, 1.192), (x, .82), heading=180,
           stride=.32, swing=14, keep_arms=("R",))
    look(mir, B["grab"] + 25, ArmR=(-33, 12, -3), Head=(-3, 1, 10))
    M.turn(mir, B["grab"] + 20, line(4, .91), 12)
    look(mir, line(4, .94), ArmR=(-32, 9, 2), ArmL=(-23, -19, 0), Head=(-4, 2, -9))
    look(michael, line(5, .37), ArmR=(-30, 28, 0), Head=(1, -7, 17))
    look(michael, line(5, .80), ArmR=(-122, 26, -23), Head=(5, -8, 15))
    look(michael, line(5, .94), ArmR=(-13, 7, 0), Head=(2, 0, 10))
    look(mir, B["pop"] - 3, ArmR=(-54, -11, 11), ArmL=(-31, -12, 0), Head=(9, -3, -9))
    look(mir, B["chug"] + 1, Torso=(-4, 0, 0), Head=(-14, 0, -8), ArmL=(-11, -11, 0))
    look(mir, B["chug"] + 13, Torso=(-7, 0, 0), Head=(-24, 0, -12))
    look(mir, line(7) + 11, Torso=(0, 0, 0), ArmR=(-24, 14, -4), Head=(6, 1, -10))
    look(michael, line(7, .38), ArmL=(-50, -31, 2), ArmR=(-41, 19, 4), Head=(0, -8, 20))
    look(michael, B["eyes"], ArmL=(-10, -9, 0), Head=(-6, 0, 20))
    look(mir, B["toss"] - 13, Torso=(6, 0, -12), ArmR=(20, 20, 8), Head=(1, 0, 29))
    look(mir, B["toss"], Torso=(-4, 0, 14), ArmR=(-69, 3, 28), Head=(2, 0, 31))
    look(mir, B["toss"] + 8, Torso=(6, 0, 17), ArmR=(-57, 13, 33), Head=(-4, 0, 24))
    look(mir, B["bin"] + 3, Torso=(0, 0, 4), ArmR=(-9, 7, 0), Head=(3, 8, 14))


def daytime_action(c):
    for who, position in (("KC", (-2.80, -2.33, 31)), ("Michael", (-3.00, -.86, 47))):
        A.place(c[who], 1, *position)
        A.pose(c[who], 1, ArmR=(-32, 39, 0), ArmL=(-41, -47, 0), Head=(-7, 0, 23))
    for who in TRIO:
        x, y, yaw = QUAD[who]
        actor = c[who]
        A.place(actor, B["quad"], x + .14, y - 2.39, 176)
        A.pose(actor, B["quad"], interp="CONSTANT")
        start, end = B["quad"] + 3, line(9, .85)
        direction = carry_walk(actor, start, end, (x + .14, y - 2.39), (x, y),
                               "L" if who == "KC" else "R" if who == "Michael" else None)
        M.turn(actor, end, end + 11, yaw)
        look(actor, end + 14, Head=(0, 0, 7 if who == "Mir" else -11))
    maya, terry, mir, kc, michael = (c[who] for who in ("Maya", "Terry", "Mir", "KC", "Michael"))
    mx, my, _ = QUAD["Maya"]
    A.place(maya, B["quad"], mx, my + 1.16, 0)
    A.pose(maya, B["quad"], Head=(2, 0, -11))
    M.walk(maya, line(9, .33), line(10) - 15, (mx, my + 1.16), (mx, my), stride=.35, swing=12)
    M.turn(maya, line(10) - 15, line(10) + 3, 213)
    look(maya, B["wave"], ArmR=(-105, 38, 6), Head=(-6, 2, -20))
    look(maya, line(10, .79), ArmR=(-15, 10, 0), Head=(1, -4, -21))
    look(kc, line(11, .32), ArmR=(-49, 28, -7), Head=(-7, -3, 12))
    look(kc, line(11, .82), ArmR=(-10, 14, 0), Head=(3, -5, 13))
    look(michael, line(12, .40), ArmL=(-46, -28, -12), Head=(-5, 5, 24))
    look(michael, line(12, .85), ArmL=(-15, -7, -12), Head=(2, 0, 14))
    look(mir, line(13, .29), ArmR=(-93, 40, 0), ArmL=(-13, -26, 0), Head=(5, 5, -15))
    look(mir, line(13, .55), ArmR=(-107, 43, 9), Torso=(-5, 0, -6), Head=(-7, -4, -13))
    look(mir, line(13, .91), ArmR=(-9, 13, 0), ArmL=(-7, -11, 0), Torso=(7, 0, 0), Head=(13, 9, -19))
    look(maya, line(13, .74), Head=(6, -12, -25))

    first, bump, leave = B["terry"] - 13, line(14, .52), line(14, .80)
    A.place(terry, first, 3.71, -4.00, -140)
    M.walk(terry, first + 1, bump - 12, (3.71, -4.00), (3.05, -2.41), stride=.50, swing=25)
    M.turn(terry, bump - 12, bump + 1, -64)
    M.turn(maya, bump - 18, bump - 3, 94)
    look(terry, bump, ArmR=(-73, 14, -8), Head=(4, 0, -7))
    look(maya, bump, ArmL=(-72, -17, 11), Head=(0, -3, 5))
    look(terry, bump + 9, ArmR=(-13, 11, 0))
    look(maya, bump + 11, ArmL=(-8, -12, 0))
    M.turn(terry, bump + 4, leave, 205)
    M.turn(maya, bump + 5, leave + 9, 175)
    M.walk(terry, leave, B["dash"] + 29, (3.05, -2.41), (.82, 2.65), stride=.52, swing=25)
    M.walk(maya, leave + 10, B["dash"] + 31, (mx, my), (1.65, .90), stride=.47, swing=15)

    M.gesture(kc, B["dash"] + 36, duration=25, ArmR=(-88, 42, -15), Head=(-3, 5, -23), Torso=(-6, 0, 2))
    M.gesture(michael, B["dash"] + 41, duration=31, ArmL=(-55, -32, 1), Head=(-8, 5, 24))
    M.gesture(kc, line(15, .56), duration=65, Head=(1, 2, 28), ArmR=(-96, 38, -10))
    M.gesture(michael, line(15, .75), duration=56, Head=(2, -6, -29))
    look(michael, line(17, .36), ArmL=(-89, -47, 16), Head=(4, -9, 20), Torso=(-9, 0, 0))
    look(kc, line(19, .52), ArmR=(-109, 46, -18), Head=(12, 3, 18), Torso=(-3, 0, 5))

    wayne, mrm = c["Wayne"], c["MrM"]
    A.place(wayne, B["wayne"], -5.33, 2.39, 15, z=.169)
    A.pose(wayne, B["wayne"], "sit", Head=(-3, 4, -5), ArmR=(-28, 21, -7))
    look(wayne, line(18, .29), ArmR=(-48, 25, -12), Head=(-6, -8, -5))
    look(wayne, line(18, .74), ArmL=(-43, -36, 0), Head=(5, 6, 14))
    look(wayne, line(20, .39), ArmR=(-70, 33, -11), ArmL=(-39, -28, 7), Head=(2, -4, -9))
    stop = line(20, .64)
    look(wayne, stop + 5, Torso=(16, 0, 0), ArmR=(-17, 12, 0), ArmL=(-16, -14, 0), Head=(6, 0, 4))
    A.glide(wayne, stop - 5, stop + 13, (-5.35, 1.73), z1=.182)
    M.gesture(wayne, stop + 21, duration=10, Torso=(2, 0, 0), LegR=(0, 0, 0), LegL=(0, 0, 0))
    A.glide(wayne, stop + 13, stop + 21, (-5.36, 1.63), z1=.007)
    M.walk(wayne, stop + 22, B["wayne_out"] - 1, (-5.36, 1.63), (-6.41, .66), stride=.45, swing=16)

    A.place(mrm, B["mrm"], -5.84, 1.08, 32)
    reach = line(21, .21)
    M.walk(mrm, B["mrm"] + 1, reach, (-5.84, 1.08), (-5.59, .35), carry="R", stride=.39, swing=16)
    M.turn(mrm, reach, reach + 10, 15)
    look(mrm, line(21, .40), ArmR=(-103, 28, -19), Head=(-11, 2, 8))
    look(mrm, line(21, .80), ArmL=(-49, -43, -14), ArmR=(-42, 21, 0), Head=(6, -5, -9))
    look(mrm, line(22, .46), ArmL=(-112, -43, 8), ArmR=(-18, 11, 0), Head=(1, 3, 8))
    step = line(22, .83)
    M.walk(mrm, step, B["mrm_out"] - 1, (-5.59, .35), (-6.56, .24), carry="R", stride=.46, swing=16)

    start = line(21, .16)
    stop = line(22, .40)
    carry_walk(michael, line(20, .16), line(20, .60), QUAD["Michael"][:2], (-3.81, -3.54), "R", swing=14)
    carry_walk(kc, line(20, .63), start - 2, QUAD["KC"][:2], (-3.00, -2.78), "L", swing=14)
    carry_walk(kc, start, stop, (-3.00, -2.78), (-3.00, 4.70), "L", swing=16)
    carry_walk(michael, start + 25, stop + 14, (-3.81, -3.54), (-3.81, 4.05), "R", swing=14)
    carry_walk(kc, stop + 1, line(23) - 9, (-3.00, 4.70), (-1.20, 4.94), "L", swing=17)
    M.turn(kc, line(23) - 9, line(23) + 7, 122)
    look(kc, line(23, .35), ArmR=(-62, 26, 6), ArmL=(-6, -5, 0), Head=(2, 0, -18))
    M.gesture(kc, B["release"] - 10, duration=18, Torso=(32, 0, 0), ArmL=(16, -12, 0), Head=(13, 0, -6))
    M.gesture(kc, B["release"], duration=10, Torso=(38, 0, 0), ArmL=(-18, -11, -3), Head=(13, 0, -4))
    M.gesture(kc, B["release"] + 9, duration=9, Torso=(25, 0, 0), ArmL=(-33, -14, -5))
    look(kc, B["clip"] - 11, Torso=(7, 0, 0), ArmL=(-12, -13, 0), ArmR=(-12, 5, 0), Head=(4, 0, 15))
    pickup = B["pickup"]
    M.walk(kc, line(24, .14), pickup - 14, (-1.20, 4.94), (-.40, 5.28), stride=.34, swing=10)
    M.turn(kc, pickup - 14, pickup - 3, 118)
    M.gesture(kc, pickup, duration=16, Torso=(42, 0, 0), Head=(14, 0, -6), ArmL=(20, -7, 0), ArmR=(-10, 10, 0))
    M.gesture(kc, pickup + 23, duration=22, Torso=(0, 0, 0), Head=(-4, 0, -13), ArmL=(-8, -5, 0))

    dean = c["Dean"]
    A.place(dean, 1, 2.14, -3.89, -21)
    A.pose(dean, 1, ArmR=(-28, 28, 0), Head=(3, 7, 0))
    look(dean, B["freeze"] - 2, ArmR=(-62, 42, -9), ArmL=(-31, -23, 0), Head=(2, 0, 14))
    A.place(dean, B["dean"], 3.76, 6.05, -67)
    arrive = line(25, .31)
    M.walk(dean, B["dean"] + 1, arrive, (3.76, 6.05), (2.42, 5.69), stride=.52, swing=19)
    M.turn(dean, arrive, arrive + 8, -63)
    look(dean, line(25, .43), ArmR=(-82, 39, -2), Head=(-5, 6, 14), Torso=(10, 0, 0))
    look(dean, line(25, .73), ArmR=(-93, 26, 5), Head=(2, -9, 7), Torso=(8, 0, 2))
    exit_at = line(25, .88)
    M.walk(dean, exit_at, B["lecture"] - 1, (2.42, 5.69), (4.34, 5.54), stride=.54, swing=22)
    P.dean_tie(bpy.context.scene, dean, B["freeze"], B["dean"], line(25, .62), B["lecture"])
    bpy.data.objects.remove(bpy.data.objects["Dean_Tie"], do_unlink=True)


def sprint(c):
    mir = c["Mir"]
    root = mir["Root"]
    start, join = B["dash"], B["dash"] + 24
    speech, reaction = line(16) - 2, line(17)
    exit_frame, runway = B["release"] - 17, B["clip"] - 19
    clip, portal = B["clip"], B["interior"]
    rx, ry = 3.76, 3.32
    initial = -2.18

    def lap(angle):
        return Vector((2.25 + rx * math.cos(angle), 1.03 + ry * math.sin(angle)))

    def tangent(angle):
        return Vector((-rx * math.sin(angle), ry * math.cos(angle))).normalized()

    def next_lap(angle, expected):
        return angle + math.tau * round((expected - angle) / math.tau)

    speech_angle = next_lap(-1.65, initial + .106 * (speech - join))
    exit_angle = next_lap(.41, speech_angle + .81 + .101 * (exit_frame - reaction))
    cues = ((join, initial, .078), (speech, speech_angle, .022),
            (reaction, speech_angle + .81, .028), (exit_frame, exit_angle, .071))

    def phase(frame):
        for (a, x, v), (b, y, w) in zip(cues, cues[1:]):
            if frame <= b:
                return M.hermite((frame - a) / (b - a), x, y, v * (b - a), w * (b - a))
        return exit_angle

    entry = lap(initial)
    leaving = lap(exit_angle)
    origin = Vector(QUAD["Mir"][:2])
    lane = Vector((.20, 3.95))

    def track(frame):
        if frame < join:
            return M.bezier(origin, origin + Vector((0, .62)), entry - tangent(initial) * .70, entry,
                            (frame - start) / (join - start))
        if frame <= exit_frame:
            return lap(phase(frame))
        if frame < runway:
            return M.bezier(leaving, leaving + tangent(exit_angle) * 2.25, lane - Vector((.04, .63)), lane,
                            (frame - exit_frame) / (runway - exit_frame))
        return Vector((.20, M.hermite((frame - runway) / (clip - runway), lane.y, 5.165, .70, 1.60)))

    def body(frame, positions):
        for name, angles in positions.items():
            M.linear_keys(mir[name], frame, rotation_euler=A.rad(angles))

    def run_pose(frame, position, yaw, stride, strength=1, catch=0):
        swing = math.sin(stride)
        angle = 34 * swing * strength
        height = max(0, M.sole_drop(math.radians(angle))) + .031 * swing * swing
        p = Vector((*position, .008 + height)).lerp(Vector((position.x, position.y, .046)), catch)
        M.linear_keys(root, frame, location=p, rotation_euler=(0, 0, yaw))
        current = {
            "Torso": (18 * strength + 2 * swing, 0, 2.8 * swing),
            "Head": (-6, 1.0 * swing, -4),
            "LegR": (angle, 0, 0), "LegL": (-angle, 0, 0),
            "ArmR": (-27 * swing * strength - 8, 11, 0),
            "ArmL": (27 * swing * strength - 8, -11, 0),
        }
        impact = {"Torso": (23, 0, -4), "Head": (-9, 0, 2), "LegR": (-12, 0, 0),
                  "LegL": (28, 0, 0), "ArmR": (-53, 27, 0), "ArmL": (-27, -25, 0)}
        body(frame, {part: Vector(angles).lerp(Vector(impact[part]), catch) for part, angles in current.items()})

    freeze, rewind = B["freeze"], B["rewind"]
    for frame in range(1, B["store"]):
        source = min(frame, freeze) if frame < rewind else max(1, freeze - 3 * (frame - rewind))
        angle = -1.88 - (freeze - source) * .071
        direction = tangent(angle)
        yaw = M.unwrap(math.atan2(direction.x, -direction.y), angle + math.pi)
        run_pose(frame, lap(angle), yaw, source * .62)
    for part in ("Root", "Torso", "Head", "ArmR", "ArmL", "LegR", "LegL"):
        M.set_span(mir[part], 1, B["store"] - 1, ("location", "rotation_euler"))

    M.gesture(mir, start - 2, duration=14, Torso=(-9, 0, 4), Head=(3, -5, -10), ArmL=(-8, -15, 0))
    yaw = A.cur(root, "rotation_euler", start - 1)[2]
    stride = 0
    positions = [track(frame) for frame in range(start, clip + 1)]
    for i, p in enumerate(positions):
        frame = start + i
        direction = positions[min(i + 1, len(positions) - 1)] - positions[max(0, i - 1)]
        wanted = math.atan2(direction.x, -direction.y)
        yaw = M.unwrap(wanted, yaw)
        stride += min(.67, (p - positions[max(0, i - 1)]).length * 2.9)
        strength = M.ease(min(1, i / 15)) * (.71 if speech <= frame <= reaction else 1)
        catch = M.ease(max(0, (frame - clip + 7) / 7))
        run_pose(frame, p, yaw, stride, strength, catch)

    north = M.unwrap(math.pi, yaw)
    for frame in range(clip + 1, portal):
        t = (frame - clip) / (portal - clip)
        y = 5.165 + 4.09 * (.78 * t + .22 * t * t)
        z = .046 + .83 * t + 3.34 * t * (1 - t)
        lean = 23 + 129 * math.sin(math.pi * t * .84) ** 2 / 2
        M.linear_keys(root, frame, location=(.20, y, z), rotation_euler=(0, 0, north))
        body(frame, {
            "Torso": (lean, 0, -4 + 5 * t), "Head": (-9 - 5 * t, 0, 2),
            "LegR": (-12 + 6 * t, 0, 0), "LegL": (28 - 52 * t, 0, 0),
            "ArmR": (-53 - 15 * t, 27 - 10 * t, 0), "ArmL": (-27 - 35 * t, -25 + 13 * t, 0),
        })
    for part in ("Root", "Torso", "Head", "ArmR", "ArmL", "LegR", "LegL"):
        M.set_span(mir[part], start, portal - 1, ("location", "rotation_euler"))
    arrival = (S.HALL_X + .20, -3.89 + 9.255 - S.DOOR_Y, .876 - S.DOOR_FLOOR)
    return arrival, north


def lecture_action(c, arrival, yaw):
    mir = c["Mir"]
    f0, land = B["interior"], B["landing"]
    span = land - f0
    root = mir["Root"]
    touchdown = (S.DESK_X, S.CHAIR_Y - .105, .126)
    for frame in range(f0, land + 1):
        t = (frame - f0) / span
        along = 1 - (1 - min(1, t / .76)) ** 1.39
        y = arrival[1] + (touchdown[1] - arrival[1]) * along
        x = arrival[0] + (touchdown[0] - arrival[0]) * M.ease(max(0, (t - .57) / .43))
        z = M.hermite(t, arrival[2], touchdown[2], 1.78, -1.03)
        M.linear_keys(root, frame, location=(x, y, z), rotation_euler=(0, 0, yaw))
        fold = M.ease(max(0, (t - .12) / .88))
        pose = {"Torso": (39 - 30 * fold, 0, 1), "Head": (-14 + 28 * fold, 0, 1 - t),
                "LegR": (-6 - 75 * fold, 0, 0), "LegL": (-24 - 57 * fold, 0, 0),
                "ArmR": (-68 + 29 * fold, 17 + 5 * fold, 1), "ArmL": (-62 + 28 * fold, -12 - 14 * fold, -1)}
        for name, angles in pose.items():
            M.linear_keys(mir[name], frame, rotation_euler=A.rad(angles))
    for part in ("Root", "Torso", "Head", "ArmR", "ArmL", "LegR", "LegL"):
        M.set_span(mir[part], f0, land, ("location", "rotation_euler"))
    M.gesture(mir, land + 7, duration=7, Torso=(22, 0, 0), Head=(20, 0, -3), ArmR=(-23, 21, 0), ArmL=(-21, -22, 0))
    M.gesture(mir, land + 18, duration=10, Torso=(13, 0, 0), Head=(14, 0, 0))
    M.gesture(mir, land + 33, duration=14, Torso=(27, 0, 0), Head=(25, 0, 0), ArmR=(-25, 18, 0), ArmL=(-24, -17, 0))
    M.gesture(mir, line(27) + 15, duration=20, Torso=(3, 0, 0), Head=(-7, -12, -12),
              ArmR=(-39, 29, -7), ArmL=(-52, -28, 0))
    look(mir, B["packet"], Torso=(2, 0, 0), Head=(-3, 5, -12), ArmR=(-30, 24, -8), ArmL=(-90, -33, 4))
    look(mir, line(27, .88), Torso=(5, 0, 0), Head=(9, 3, 10), ArmR=(-10, 17, 0), ArmL=(-69, -32, 4))

    stop = line(26, .96)
    for who, x, entrance_y, y, delay in (("KC", -.57, -4.47, .86, 0), ("Michael", .56, -4.77, -.08, 11),
                                          ("Maya", -.54, -5.86, -1.35, 24)):
        actor = c[who]
        first = B["lecture"]
        start, end = (S.HALL_X + x, entrance_y), (S.HALL_X + x, y)
        A.place(actor, first, *start, 180)
        A.pose(actor, first, interp="CONSTANT")
        last = stop + delay // 4
        keep = "L" if who == "KC" else "R" if who == "Michael" else None
        M.walk(actor, first + 1 + delay, last, start, end, carry=keep, stride=.46, swing=17)
        M.turn(actor, last, line(27) + 15, 120)
        look(actor, line(27, .45), Torso=(-6, 0, -2), Head=(-6, 10 if who == "Maya" else -6, 2))
        look(actor, line(27, .83), Torso=(-3, 0, 1), Head=(5, -8, 1))


def visibility(c, locations):
    intervals = {
        "KC": [(1, B["interior"]), (B["calm"], B["lecture"]), (B["lecture"], END + 1)],
        "Michael": [(1, B["interior"]), (B["calm"], END + 1)],
        "Mir": [(1, B["store"]), (B["store"], B["calm"]), (B["lecture"], END + 1)],
        "Maya": [(B["quad"], B["dash"]), (B["lecture"], END + 1)],
        "Terry": [(B["terry"] - 13, B["dash"])],
        "Wayne": [(B["wayne"], B["wayne_out"])],
        "MrM": [(B["mrm"], B["mrm_out"])],
        "Dean": [(1, B["store"]), (B["dean"], B["lecture"])],
    }
    for who, windows in intervals.items():
        show_for(c[who]["Root"], windows)
    active = {"store": [(B["store"], B["quad"])],
              "quad": [(1, B["store"]), (B["quad"], B["interior"]), (B["calm"], B["lecture"])],
              "hall": [(B["interior"], B["calm"]), (B["lecture"], END + 1)]}
    bpy.context.scene["set_windows"] = json.dumps(active)
    for where, col in locations.items():
        for obj in col.objects:
            if obj.parent is None:
                show_for(obj, active[where])


def show_for(obj, windows):
    points = {1, *(f for interval in windows for f in interval if f <= END)}
    for frame in sorted(points):
        A.hide(obj, frame, not any(start <= frame < end for start, end in windows))


def sample(scene, obj, frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    return obj.matrix_world.copy()


def take_from_surface(scene, held, frame, surface, grip, settle):
    """Match both copies in world space when the hand takes the prop."""
    local = sample(scene, held.parent, frame).inverted() @ surface
    M.rigid_pose(held, frame, local)
    M.rigid_pose(held, settle, grip)
    M.set_span(held, frame, settle, ("location", "rotation_quaternion"))


def books_and_exam(scene, c, col):
    kc, mir, michael, mrm = (c[who] for who in ("KC", "Mir", "Michael", "MrM"))
    held_book = P.textbook(col, "KC held Business Law", parent=kc.hand("L"))
    grip = M.world_pose((0, -.229, .106), Euler(A.rad((90, 0, -3))).to_quaternion())
    M.rigid_pose(held_book, 1, grip)
    M.set_span(held_book, 1, 1, ("location", "rotation_quaternion"))
    ground_book = P.textbook(col, "Business Law on brick", BOOK)
    for part in ground_book.children:
        if part.type == "MESH":
            part["solid"] = True
    binder = P.textbook(col, "Michael's RA code book", (0, -.181, .079), michael.hand("R"), binder=True)
    binder.rotation_euler = A.rad((90, 0, 7))
    mug = props_ep02.coffee_mug(col, "Mr. M's empty mug", parent=mrm.hand("R"), loc=(.03, -.20, -.010))
    cup = mug[0] if isinstance(mug, tuple) else mug
    cup.rotation_euler.x = math.radians(42)
    show_for(cup, [(B["mrm"], B["mrm_out"])])

    release, thud, pickup = B["release"], B["thud"], B["pickup"]
    rest = M.world_pose(BOOK, Quaternion((0, 0, 1), .015))
    start = sample(scene, held_book, release)
    hit = Vector((-.30, 5.46, BOOK[2]))
    skid = B["clip"] - 7
    origin = start.translation
    for f in range(release, skid + 1):
        if f <= thud:
            t = (f - release) / (thud - release)
            horizontal = origin.lerp(hit, t)
            rotation = start.to_quaternion().slerp(rest.to_quaternion(), M.ease(t))
            floor = sum(abs((rotation @ Vector(axis)).z) * radius for axis, radius in
                        (((1, 0, 0), .232), ((0, 1, 0), .203), ((0, 0, 1), .078)))
            horizontal.z = max(floor + .002, origin.z + (hit.z - origin.z) * t * t)
            if f == release:
                horizontal = origin
        else:
            t = (f - thud) / (skid - thud)
            horizontal = hit.lerp(Vector(BOOK), 1 - (1 - t) ** 2)
            rotation = rest.to_quaternion()
        M.rigid_pose(ground_book, f, M.world_pose(horizontal, rotation))
    M.set_span(ground_book, release, skid, ("location", "rotation_quaternion"))
    root = kc["Root"]
    crouch_base = Vector(A.cur(root, "location", pickup - 14))
    for f in range(pickup - 14, pickup + 23):
        if f <= pickup:
            amount = M.ease((f - pickup + 14) / 14)
        else:
            amount = 1 - M.ease((f - pickup) / 22)
        angle = math.radians(51 * amount)
        M.linear_keys(root, f, location=(crouch_base.x, crouch_base.y, M.sole_drop(angle) + .008))
        for part, sign in (("LegR", -1), ("LegL", 1)):
            M.linear_keys(kc[part], f, rotation_euler=(sign * angle, 0, 0))
    M.set_span(root, pickup - 14, pickup + 22, ("location",))
    for part in ("LegR", "LegL"):
        M.set_span(kc[part], pickup - 14, pickup + 22, ("rotation_euler",))
    A.key(kc["Torso"], "rotation_euler", pickup, A.rad((65, 0, 0)))
    arm_to(scene, kc, "L", pickup, (BOOK[0] - .12, BOOK[1] + .09, .168))
    take_from_surface(scene, held_book, pickup, rest, grip, pickup + 22)
    show_for(held_book, [(B["store"], release), (pickup, END + 1)])
    show_for(ground_book, [(release, B["interior"]), (B["calm"], pickup)])
    show_for(binder, [(B["store"], B["interior"]), (B["calm"], END + 1)])

    table = P.exam(col, None)
    table.location, table.rotation_euler = (S.DESK_X - .40, S.CHAIR_Y + .86, .85), A.rad((0, 0, 174))
    hand = P.exam(col, mir.hand("L"))
    exam_grip = M.world_pose(hand.location, hand.rotation_euler.to_quaternion())
    frame = B["packet"] - 14
    arm_to(scene, mir, "L", frame, (S.DESK_X - .41, S.CHAIR_Y + .72, .94))
    take_from_surface(scene, hand, frame, sample(scene, table, frame), exam_grip, B["packet"])
    show_for(table, [(B["interior"], B["calm"]), (B["lecture"], frame)])
    show_for(hand, [(frame, END + 1)])


def drink_action(scene, mir, col, store):
    grab, toss, land = B["grab"], B["toss"], B["bin"]
    arm = mir["ArmR"]
    drink, tab = S.can(col, "Mir's drink in hand", GRIP, arm)
    for f, angle in ((grab, 88), (grab + 15, 88), (grab + 31, 24), (B["pop"] - 4, 48),
                     (line(7) + 10, 19), (toss - 12, -12), (toss, 40)):
        A.key(drink, "rotation_euler", f, A.rad((angle, 0, 0)))
    for f, tilt, offset in ((B["chug"] + 3, -.22, .123), (B["chug"] + 9, -.27, .127),
                            (B["chug"] + 14, -.39, .132)):
        head = sample(scene, mir["Head"], f)
        mouth = head @ Vector((-.025, -.193, .118))
        toward = Vector((.20, .96, tilt)).normalized()
        center = mouth + Vector((-.055, -offset, .007)) - toward * .109
        pitch, angle = M.fit_can(arm, GRIP, center, toward)
        if f == B["chug"] + 3:
            A.key(arm, "rotation_euler", f - 9, A.cur(arm, "rotation_euler", f - 9))
        A.key(arm, "rotation_euler", f, angle)
        A.key(drink, "rotation_euler", f, (pitch, 0, 0))
    A.key(tab, "rotation_euler", B["pop"] - 1, (0, 0, 0), "CONSTANT")
    A.key(tab, "rotation_euler", B["pop"] + 2, (-.45, 0, 0), "CONSTANT")
    on_shelf = sample(scene, drink, grab)
    shelf, _ = S.can(col, "Mir's can on the shelf", on_shelf.translation)
    shelf.rotation_euler = on_shelf.to_euler()
    riser = box("Corner Mart featured can riser", store, (.22, .22, .064),
                (on_shelf.translation.x, on_shelf.translation.y + .018, on_shelf.translation.z - .147),
                S.color("Cooler cream aluminum", "B2BDB9"), bevel=.007)
    show_for(riser, [(B["store"], B["quad"])])
    leaving = sample(scene, drink, toss)
    flying, _ = S.can(col, "Mir's empty can in flight", leaving.translation)
    show_for(shelf, [(B["store"], grab)])
    show_for(drink, [(grab, toss)])
    show_for(flying, [(toss, land + 2)])
    bx, by, bz = S.STORE_BIN
    for f in range(toss, land + 2):
        t = (f - toss) / (land - toss + 1)
        xyz = M.bezier(leaving.translation, leaving.translation + Vector((.49, -.48, .64)),
                       (bx - .46, by - .28, 1.64), (bx, by, bz - .025), t)
        spin = leaving.to_quaternion() @ Quaternion((1, .86, .08), math.tau * t)
        M.rigid_pose(flying, f, M.world_pose(xyz, spin))
    M.set_span(flying, toss, land + 1, ("location", "rotation_quaternion"))


def props_and_wind(scene, c, col, store):
    mir = c["Mir"]
    books_and_exam(scene, c, col)
    drink_action(scene, mir, col, store)
    eye_color = emit_mat("Mir electric green eye glow", srgb("57F328"), 1.68)
    for side in (-1, 1):
        glint = sphere("Mir glowing pupil", col, 1, (side * .039, -.188, .228), eye_color,
                       mir["Head"], scale=(.016, .012, .025), segs=12)
        glint["noclip"] = True
        show_for(glint, [(1, B["store"]), (B["eyes"], B["interior"])])
    trail = P.speed(col, mir)
    show_for(trail, [(1, B["store"]), (B["dash"], B["door_cross"] + 1)])
    A.key(trail, "scale", B["dash"], (1, .15, 1), "LINEAR")
    A.key(trail, "scale", B["dash"] + 13, (1, 1, 1), "CONSTANT")
    A.key(trail, "scale", B["clip"] + 6, (.80, .53, .80), "LINEAR")
    A.key(trail, "scale", B["door_cross"], (.10, .25, .10), "CONSTANT")

    tornado, pieces = P.tornado(col)
    show_for(tornado, [(1, B["store"]), (B["fountain"] - 2, B["interior"])])
    for frame, scale, interpolation in ((1, 1, "CONSTANT"), (B["fountain"] - 2, .08, "BEZIER"),
                                        (B["tornado"] + 9, 1, "CONSTANT"),
                                        (B["clip"] + 5, 1, "BEZIER"), (B["interior"] - 1, .02, "CONSTANT")):
        A.key(tornado, "scale", frame, (scale,) * 3, interpolation)
    for frame, rot, interp in ((1, 0, "LINEAR"), (B["freeze"], 11, "CONSTANT"),
                               (B["fountain"] - 2, 0, "LINEAR"), (B["clip"], 115, "LINEAR"),
                               (B["interior"] - 1, 119, "CONSTANT")):
        A.key(tornado, "rotation_euler", frame, (0, 0, rot), interp)
    rnd = random.Random(99)
    air = ("BD7B3D", "DCAB45", "CE592B", "ABA33F")
    for i in range(min(len(pieces), 16)):
        color = S.color(f"Falling oak leaf {i % 4}", air[i % 4])
        p = (rnd.uniform(-3.4, 3.0), rnd.uniform(.0, 5.7), rnd.uniform(.45, 2.33))
        leaf = box(f"Oak leaf settles {i}", col, (.11, .048, .014), p, color, bevel=.008)
        leaf["noclip"] = True
        A.key(leaf, "location", B["calm"], p, "BEZIER")
        A.key(leaf, "location", line(24, .62) + i, (p[0] - .31, p[1] + .36, .019), "CONSTANT")
        A.key(leaf, "rotation_euler", B["calm"], (0, 0, rnd.random() * 4), "LINEAR")
        A.key(leaf, "rotation_euler", line(24, .62) + i, (math.tau, math.tau, rnd.random() * 8), "CONSTANT")
        show_for(leaf, [(B["calm"], B["lecture"])])


def faces(c):
    track = A.Faces(c, END)
    speakers = {1: "KC", 3: "KC", 4: "Mir", 5: "Michael", 6: "Mir", 7: "Michael",
                10: "Maya", 11: "KC", 12: "Michael", 13: "Mir", 14: "Terry",
                16: "Mir", 17: "Michael", 18: "Wayne", 19: "KC", 20: "Wayne",
                21: "MrM", 22: "MrM", 23: "KC", 25: "Dean", 27: "Mir"}
    for n, who in speakers.items():
        if n != 1:
            row = LINES[n]
            track.lipsync(who, str(AUD / row["file"]), row["start"], 1.19)
    for who, first, last, eyes, mouth in (
        ("Dean", 1, B["store"] - 1, 2, 5), ("Dean", B["dean"], B["lecture"] - 1, 2, 4),
        ("KC", B["store"], line(4), 7, 7), ("Mir", line(4), line(7), 3, 8),
        ("Michael", line(5), line(6), 3, 8), ("Michael", line(7), B["quad"], 2, 4),
        ("Mir", line(13), B["dash"] - 1, 5, 6), ("Maya", line(13, .56), line(14, .35), 7, 7),
        ("KC", B["dash"], line(20, .3), 5, 7), ("Michael", B["dash"], line(22), 5, 5),
        ("Mir", B["dash"], B["clip"] - 1, 3, 8), ("Mir", B["clip"], B["landing"], 5, 5),
        ("Mir", B["landing"] + 1, line(27) + 13, 1, 7),
        ("Mir", line(27) + 14, END, 7, 7), ("Maya", line(27, .24), END, 5, 5),
        ("Michael", line(27, .30), END, 5, 5), ("KC", line(27, .38), END, 5, 7),
    ):
        track.expr(who, first, last, eyes=eyes, mouth=mouth)
    track.finalize(seed=29)


def camera(scene, c):
    cam = bpy.data.objects.new("Episode Camera", bpy.data.cameras.new("Portrait lenses"))
    scene.collection.objects.link(cam)
    scene.camera, cam.data.clip_end = cam, 125
    director = M.Camera(cam)

    def shot(a, b, pos, target, lens, who=None, endpos=None, endtarget=None):
        director.shot(a, b, pos, target, lens, pos1=endpos, tgt1=endtarget, subject=who)

    def close(a, b, who, distance=2.48, aim=1.24, lateral=.25, lens=28):
        # Position the portrait camera relative to the actor's blocking at each endpoint.
        def viewpoint(frame):
            scene.frame_set(frame)
            matrix = c[who]["Root"].matrix_world
            front = matrix.to_quaternion() @ Vector((0, -distance, 0))
            side = matrix.to_quaternion() @ Vector((lateral, 0, 0))
            base = matrix.translation
            return base + front + side + Vector((0, 0, aim + .40)), base + Vector((0, 0, aim))
        pos, target = viewpoint(a + 1)
        endpos, endtarget = viewpoint(b - 1)
        shot(a, b, pos, target, lens, who, endpos, endtarget)

    x, h = S.STORE_X, S.HALL_X
    shot(1, B["freeze"], (.34, -8.49, 3.16), (-.11, -.50, 1.56), 21.5,
         endpos=(.39, -7.92, 2.81), endtarget=(.18, -.81, 1.60))
    shot(B["freeze"], B["store"], (.39, -7.92, 2.81), (.18, -.81, 1.60), 21.5)
    shot(B["store"], line(3), (x - .48, -2.86, 1.86), (x - .47, .61, 1.10), 22.2)
    close(line(3), line(4), "KC", 2.43, 1.22, -.52)
    shot(line(4), B["grab"] - 23, (x + 1.61, -.75, 1.79), (x + .38, .97, 1.22), 24)
    shot(B["grab"] - 23, B["grab"] + 27, (x + 2.14, .39, 1.64), (x + .88, 1.39, 1.21), 24.8,
         endpos=(x + 2.02, .22, 1.57), endtarget=(x + .75, 1.18, 1.19))
    shot(B["grab"] + 27, line(5), (x + 1.04, -1.69, 1.58), (x + .45, .83, 1.15), 26.5)
    close(line(5), line(6), "Michael")
    close(line(6), line(7), "Mir", 2.11, 1.26, .66, 27)
    close(line(7), line(8), "Michael", 2.11, 1.32, -.21, 30)
    shot(line(8), B["toss"] - 7, (x + 1.35, -1.59, 1.75), (x + .44, .86, 1.20), 26)
    shot(B["toss"] - 7, B["quad"], (x + 1.42, -2.95, 1.80), (x + .75, .70, 1.15), 21.5,
         endpos=(x + 2.36, -2.65, 1.72), endtarget=(x + 2.63, .65, .92))
    gate = B["quad"] + 39
    shot(B["quad"], gate, (.97, -1.25, 3.50), (1.48, -13.10, 2.56), 23.5,
         endpos=(.84, -1.81, 3.35), endtarget=(1.39, -13.35, 2.48))
    shot(gate, line(10), (1.10, 2.78, 2.76), (-.71, -3.95, 1.25), 24,
         endpos=(.74, 1.98, 2.40), endtarget=(-.76, -3.42, 1.31))
    close(line(10), line(11), "Maya", 2.64, 1.20, -.31)
    shot(line(11), line(13), (-2.49, .87, 1.92), (-2.54, -3.05, 1.21), 26.0,
         endpos=(-2.95, .61, 1.88), endtarget=(-2.74, -3.08, 1.19))
    close(line(13), B["terry"] - 13, "Mir", 2.05, 1.31, .32, 28)
    peel = line(14, .76)
    shot(B["terry"] - 13, peel, (1.89, .94, 2.07), (2.11, -2.67, 1.23), 22.5,
         endpos=(2.46, .57, 1.88), endtarget=(2.25, -2.38, 1.23))
    shot(peel, B["dash"], (1.25, -4.86, 1.82), (1.41, -1.87, 1.16), 22,
         endpos=(1.46, -4.49, 1.79), endtarget=(1.46, -.98, 1.15))
    shot(B["dash"], B["dash"] + 33, (1.79, -5.15, 1.88), (.14, -2.17, 1.10), 23,
         endpos=(1.69, -4.92, 1.84), endtarget=(.77, -2.23, 1.13))
    shot(B["dash"] + 33, line(15, .77), (6.71, -5.89, 3.77), (1.46, 1.00, 1.42), 25,
         endpos=(6.01, -5.59, 3.43), endtarget=(1.54, 1.12, 1.47))
    shot(line(15, .77), line(16), (-2.35, .27, 2.03), (-2.57, -3.02, 1.25), 24,
         endpos=(-2.25, .09, 1.98))

    def follow_mir(frame):
        root = sample(scene, c["Mir"]["Root"], frame)
        pos = root @ Vector((-1.11, -2.23, 1.56))
        return pos, root.translation + Vector((0, 0, 1.15))

    director.shot(line(16), line(17), (0, 0, 0), (0, 1, 0), 26, subject="Mir", tracking=follow_mir)
    close(line(17), B["tornado"] + 8, "Michael", 2.19, 1.32, -.12, 28)
    shot(B["tornado"] + 8, B["wayne"], (3.42, -5.77, 2.76), (.53, .58, 2.28), 25,
         endpos=(3.01, -5.14, 2.62), endtarget=(.54, .60, 2.39))
    shot(B["wayne"], line(19), (-4.28, -.23, 1.82), (-5.10, 2.24, 1.24), 28, "Wayne",
         endpos=(-4.43, -.105, 1.74))
    close(line(19), line(19, .67), "KC", 2.58, 1.19, -.23)
    shot(line(19, .67), line(20), (-3.93, -5.86, 3.03), (-1.10, .02, 1.90), 22)
    shot(line(20), B["mrm"], (-6.39, -.17, 2.04), (-5.10, 2.25, 1.18), 21.5, "Wayne",
         endpos=(-7.18, -.50, 2.01), endtarget=(-5.96, 1.61, 1.13))
    close(B["mrm"], line(22), "MrM", 2.94, 1.21, .32, 25)
    shot(line(22), line(23), (-5.71, -2.49, 2.09), (-5.10, .69, 1.24), 24,
         endpos=(-6.16, -2.51, 2.07), endtarget=(-5.44, .68, 1.18))
    drop = B["release"] - 9
    shot(line(23), drop, (1.20, 5.76, 1.71), (-1.16, 4.94, 1.17), 25, "KC")
    shot(drop, B["thud"] + 3, (1.78, 4.96, 1.26), (-.60, 5.15, .74), 24,
         endpos=(1.91, 5.07, .97), endtarget=(-.12, 5.42, .41))
    shot(B["thud"] + 3, B["clip"] + 4, (1.91, 6.02, .60), (.17, 5.16, .21), 24.5,
         endpos=(1.89, 6.05, .53), endtarget=(.27, 5.53, .26))
    shot(B["clip"] + 4, B["interior"], (2.49, 4.82, 1.82), (.20, 6.31, 1.40), 22.5,
         endpos=(2.43, 6.14, 2.15), endtarget=(.20, 8.55, 1.46))
    settle = B["landing"] + 14
    shot(B["interior"], settle, (h + .23, 3.84, 2.60), (h + .44, -1.31, 1.21), 24,
         endpos=(h + .47, 3.62, 2.12), endtarget=(h + 1.16, 1.61, 1.10))
    shot(settle, B["calm"], (h + 2.15, 3.42, 1.91), (h + 1.29, 1.74, 1.06), 27,
         endpos=(h + 2.04, 3.34, 1.82))
    shot(B["calm"], B["dean"], (1.63, 6.28, 1.67), (-.96, 5.02, .76), 22.8,
         endpos=(1.48, 6.39, 1.60), endtarget=(-.35, 5.36, .81))
    shot(B["dean"], line(25, .88), (.69, 3.62, 1.98), (2.96, 5.66, 1.29), 25, "Dean",
         endpos=(.98, 3.30, 2.05), endtarget=(3.02, 5.70, 1.23))
    shot(line(25, .88), B["lecture"], (1.74, 3.71, 2.30), (3.66, 5.86, 1.20), 20.5,
         endtarget=(3.96, 5.70, 1.17))
    shot(B["lecture"], line(27), (h + .09, 4.30, 2.23), (h + .05, -2.50, 1.18), 23.5,
         endpos=(h + .41, 4.17, 2.29), endtarget=(h + .31, -.17, 1.11))
    shot(line(27), END + 1, (h + 2.12, 3.68, 1.69), (h + 1.17, 1.67, 1.21), 30, "Mir",
         endpos=(h + 2.00, 3.41, 1.69), endtarget=(h + 1.14, 1.66, 1.24))


def sky(scene):
    world = scene.world
    nodes, links = world.node_tree.nodes, world.node_tree.links
    coordinates = nodes.new("ShaderNodeTexCoord")
    axis = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coordinates.outputs["Normal"], axis.inputs[0])
    direction = nodes.new("ShaderNodeMath")
    direction.operation = "MULTIPLY"
    direction.inputs[1].default_value = -2.35
    links.new(axis.outputs["Z"], direction.inputs[0])
    ramp = nodes.new("ShaderNodeValToRGB")
    colors = ramp.color_ramp
    colors.elements[0].position = .02
    colors.elements[0].color = (*srgb("F5CBA7"), 1)
    colors.elements[1].position = .80
    colors.elements[1].color = (*srgb("77B2DF"), 1)
    colors.elements.new(.28).color = (*srgb("B8DCEC"), 1)
    links.new(direction.outputs[0], ramp.inputs["Fac"])
    background = nodes["Background"]
    links.new(ramp.outputs[0], background.inputs[0])
    background.inputs[1].default_value = .78


def main():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    scene = bpy.context.scene
    sets.world_and_render(scene)
    scene["episode_id"] = "EP09"
    scene["episode_revision"] = 2
    scene.frame_start, scene.frame_end = 1, END
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 96
    scene.render.resolution_percentage = 67
    scene.render.dither_intensity = 0
    scene.render.threads_mode, scene.render.threads = "FIXED", 5
    scene.eevee.use_raytracing = False
    scene.eevee.use_fast_gi = False
    scene.eevee.taa_render_samples = 5
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = .23
    sky(scene)
    locations, doors = S.build()
    rig.CAST["Mir"] = {**rig.CAST["Mir"], "hair": "locs"}
    c = {who: rig.build(who) for who in (*TRIO, "Terry", "Wayne", "MrM", "Dean")}
    c["Maya"] = P.maya()
    for loc in c["Mir"]["Head"].children:
        if loc.name.startswith("Mir_Loc") and "Bun" not in loc.name:
            loc.scale.z = .72
            loc.location.z += .041
    for actor in c.values():
        A.pose(actor, 1)
    store_action(scene, c)
    daytime_action(c)
    arrival, heading = sprint(c)
    lecture_action(c, arrival, heading)
    for index, (hinge, angle) in enumerate(doors):
        if index < 2:
            A.door(hinge, line(23) - 3, angle=angle, dur=26)
        else:
            A.door(hinge, B["interior"] - 2, angle=angle, dur=21)
    visibility(c, locations)
    vfx = coll("Episode 9 story props and wind")
    props_and_wind(scene, c, vfx, locations["store"])
    faces(c)
    camera(scene, c)
    sets_ep08.smooth_materials()
    for name, frame in B.items():
        scene.timeline_markers.new(name.replace("_", " ").title(), frame=frame)
    scene.timeline_markers.new("Packet pickup", frame=B["packet"] - 14)
    scene.frame_set(1)
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "ep09_revised.blend"))


LOG.mkdir(parents=True, exist_ok=True)
try:
    main()
    (LOG / "build-revised.log").write_text(f"OK, {END} frames\n", encoding="utf-8")
except Exception:
    (LOG / "build-revised.log").write_text(traceback.format_exc(), encoding="utf-8")
    raise
