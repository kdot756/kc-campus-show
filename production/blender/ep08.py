"""Animate the Episode 8 edit against the measured Adam dialogue and mix cues."""

import json
import math
import sys
import traceback
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
AUD = HERE.parents[1] / "Audio" / "EP08"
LOGS = HERE / "renders" / "EP08"
sys.path.insert(0, str(HERE))
from kc import anim as A, props, props_ep02, props_ep03, rig, sets, sets_ep08 as S
from kc.rig import srgb
from kc.sets_ep06 import label
from kc.util import box, coll, emit_mat, empty

MIX = json.loads((AUD / "timeline.json").read_text(encoding="utf-8"))
LINES = {int(row["id"][1:]): row for row in MIX["lines"]}
B = {name: A.t2f(t) for name, t in MIX["beats"].items()}
END = round(MIX["duration"] * A.FPS)
FOUR = ("KC", "Mir", "Michael", "Terry")
R = {"KC": (-.92, -.51, 5), "Mir": (1.03, 1.60, -13),
     "Michael": (-1.26, 1.06, 9), "Terry": (1.08, -.41, -13)}
H = {"KC": (-1.41, -3.96, -25), "Mir": (.33, -3.93, -7),
     "Michael": (-2.86, -4.06, -18), "Terry": (1.86, -4.08, -11)}
BACK_IN = {"KC": (1.37, .24, -6), "Mir": (-.28, .24, 12), "Michael": (-1.13, -1.41, 85)}


def line(n, fraction=0):
    row = LINES[n]
    return A.t2f(row["start"] + (row["end"] - row["start"]) * fraction)


def pose(actor, frame, **parts):
    A.pose_to(actor, frame, dur=7, **parts)


def rotate(obj, frame, axes, interpolation="BEZIER"):
    A.key(obj, "rotation_euler", frame, A.rad(axes), interpolation)


def aim_hand(scene, actor, side, frame, target):
    arm = actor["Arm" + side]
    A.key(arm, "rotation_euler", frame - 10, A.cur(arm, "rotation_euler", frame - 10))
    scene.frame_set(frame)
    direction = arm.parent.matrix_world.inverted() @ Vector(target) - arm.location
    A.key(arm, "rotation_euler", frame,
          Vector((0, -.02, -.55)).rotation_difference(direction).to_euler())


def stairs(actor, first, last, x0, x1, y):
    A.walk(actor, first, last, (x0, y), (x1, y), cycle=23, swing=17)
    # Keep the trailing shoe clear of the higher tread at each nosing.
    for frame in range(first, last + 1):
        x = x0 + (x1 - x0) * (frame - first) / (last - first)
        depth = max(0, (x - S.STEP_START - .29) / S.TREAD)
        z = -min(depth, 6) * S.RISE
        A.key(actor["Root"], "location", frame, (x, y, z + (.019 if x > S.STEP_START else 0)), "LINEAR")


def opening_and_room(scene, c, door):
    kc, mir, mike, terry, dean = (c[name] for name in (*FOUR, "Dean"))
    A.place(kc, 1, -.28, -3.87, -11)
    A.pose(kc, 1, Head=(-24, 0, 14), Torso=(-5, 0, -4))
    pose(kc, B["freeze"], Head=(-29, 6, 15), Torso=(-11, 0, 8),
         ArmR=(-36, 24, 0), ArmL=(-32, -22, 0))
    A.place(dean, 1, 4.94, -5.23, -90)
    A.pose(dean, 1, ArmL=(-46, -16, 0))
    A.walk(dean, 2, B["freeze"] - 13, (4.94, -5.23), (.96, -5.23), cycle=19, swing=22)
    A.turn(dean, B["freeze"] - 12, B["freeze"] - 2, -90, -66)
    pose(dean, B["freeze"], Head=(4, 0, 4), Torso=(9, 0, -6), ArmR=(-88, 12, 0))
    for name in FOUR:
        A.place(c[name], B["rewind"], *R[name])
        A.pose(c[name], B["rewind"], interp="CONSTANT")
    rotate(door, 1, (0, 0, 0), "CONSTANT")
    A.door(door, B["hall_cut"] + 1, angle=-111, dur=16)

    A.pose(kc, B["rewind"], Head=(12, 0, 9), ArmR=(-58, 14, 0), interp="CONSTANT")
    for f in (B["buzz_one"], B["buzz_two"]):
        pose(kc, f + 5, Head=(21, 0, 4), ArmR=(-68, 11, 0))
        pose(kc, f + 15, Head=(5, 0, 11), ArmR=(-58, 14, 0))
    pose(kc, line(3, .70), Head=(2, 0, 31), ArmR=(-43, 12, 0))
    pose(kc, line(6, 1) - 5, Head=(16, 0, -6), ArmR=(-7, 3, 0))

    A.pose(terry, B["rewind"], Head=(13, 0, 14), ArmL=(-51, -14, 0), interp="CONSTANT")
    pose(terry, line(3, .21), Head=(13, 0, 10), ArmL=(-72, -20, 0), ArmR=(-27, 25, 0))
    pose(terry, line(3, .66), Head=(2, 0, -12), ArmL=(-82, -22, 0), Torso=(9, 0, -9))
    pose(terry, line(4, .66), Head=(8, 0, -25), ArmL=(-49, -12, 0))
    pose(terry, line(6, 1) - 5, Head=(18, 0, 7), ArmL=(-8, -3, 0))

    A.pose(mike, B["rewind"], Head=(9, 0, -8), ArmL=(-49, -13, 0), interp="CONSTANT")
    pose(mike, line(4, .26), Head=(5, 0, 14), ArmL=(-58, -11, 0), ArmR=(-42, 18, 0))
    pose(mike, line(4, .55), Head=(-4, 0, 10), ArmL=(-53, -10, 0), ArmR=(-122, -10, 0))
    pose(mike, line(4, .84), Head=(4, 0, 28), ArmL=(-46, -14, 0), ArmR=(-72, 23, 0))
    pose(mike, line(5, .22), Head=(3, 0, 30), ArmL=(-56, -16, 0))
    pose(mike, line(6, .38), Head=(5, 0, 15), Torso=(8, 0, -10),
         ArmL=(-46, -19, 0), ArmR=(-61, 25, 0))
    pose(mike, line(6, .87), Head=(2, 0, 26), ArmL=(-52, -13, 0), ArmR=(-77, 16, 0))

    A.pose(mir, B["rewind"], ArmR=(-25, 15, 0), Head=(5, 0, -17), interp="CONSTANT")
    pose(mir, line(5, .25), Head=(0, 0, -12), ArmR=(-65, 16, 0), Torso=(4, 0, -7))
    A.walk(mir, line(5, .49), B["usb"] - 11, R["Mir"][:2], (1.06, 1.55), cycle=26, swing=8)
    A.turn(mir, B["usb"] - 11, B["usb"] - 6, 174, 180)
    pose(mir, B["usb"] - 1, Head=(6, 0, 11), ArmR=(-116, 5, 0))
    aim_hand(scene, mir, "R", B["usb"], (S.PORT[0], S.PORT[1] - .215, S.PORT[2] - .026))
    A.pose(mir, B["usb"] + 8, Head=(0, 0, -18), ArmR=(-53, 17, 0))
    A.turn(mir, B["usb"] + 11, B["usb"] + 30, 180, 9)
    pose(mir, line(6, .65), Head=(6, 0, -24), ArmL=(-20, -14, 0))
    pose(mir, B["wave"] + 9, Head=(-9, 0, 19), Torso=(-11, 0, -7),
         ArmR=(-31, 26, 0), ArmL=(-34, -27, 0))


def trip(terry):
    start = B["trip"] - 17
    x, y, yaw = H["Terry"]
    A.turn(terry, start - 20, start, yaw, 90)
    A.pose(terry, start, Head=(-8, 0, 7), LegR=(-18, 0, 0), LegL=(17, 0, 0))
    for f, shift, height, angle in ((start, 0, .014, 0), (start + 5, .13, .060, 29),
                                     (start + 11, .36, .225, 58), (B["trip"], .61, .236, 87),
                                     (B["trip"] + 8, .68, .229, 89)):
        A.key(terry["Root"], "location", f, (x + shift, y - min(.16, shift), height), "LINEAR")
        rotate(terry["Root"], f, (angle, 0, 90), "LINEAR" if f < B["trip"] + 8 else "CONSTANT")
    A.pose(terry, start + 7, LegR=(-28, 0, 0), LegL=(21, 0, 0),
           ArmR=(-55, 18, 0), ArmL=(-55, -12, 0), Head=(-9, 0, 0))
    A.pose(terry, B["trip"], ArmR=(-20, 28, 0), ArmL=(-17, -13, 0), Head=(-6, 0, 0))
    A.pose(terry, B["trip"] + 8, ArmR=(-14, 24, 0), ArmL=(-16, -12, 0), interp="CONSTANT")
    A.place(terry, B["wayne_walk"], 2.91, -4.05, -15)
    A.pose(terry, B["wayne_walk"], Head=(10, 0, -20), interp="CONSTANT")


def hallway(c):
    kc, mir, mike, terry, wayne, boss, dean = (c[name] for name in (*FOUR, "Wayne", "MrM", "Dean"))
    start = B["hall_cut"]
    for actor in (kc, mike):
        A.place(actor, start, *H[actor.name])
        A.pose(actor, start, Head=(-12, 0, 6), interp="CONSTANT")
    A.place(terry, start, S.DOOR_X, -2.78, 0)
    A.walk(terry, start + 3, start + 29, (S.DOOR_X, -2.78), (S.DOOR_X, -3.91), cycle=21)
    A.walk(terry, start + 31, start + 67, (S.DOOR_X, -3.91), H["Terry"][:2], cycle=22, swing=24)
    A.turn(terry, start + 67, start + 75, 90, -11)
    A.place(mir, start, S.DOOR_X, -1.78, 0)
    A.walk(mir, start + 34, start + 80, (S.DOOR_X, -1.78), H["Mir"][:2], cycle=21, swing=20)
    A.turn(mir, start + 80, start + 91, 0, -17)
    for actor, delay in ((kc, 0), (mike, 5), (terry, 10), (mir, 16)):
        pose(actor, B["tags"] + delay, Head=(-26, 0, 35), Torso=(-5, 0, -3))
    pose(terry, line(8, .32), Head=(-29, 4, 9), ArmR=(-45, 19, 0), Torso=(-5, 0, 0))
    pose(terry, line(8, .88), Head=(-13, 6, -5), ArmR=(-28, 16, 0))
    trip(terry)
    pose(kc, B["red"] + 7, Head=(-32, 0, 6), Torso=(-9, 0, 5),
         ArmR=(-37, 18, 0), ArmL=(-41, -21, 0))
    pose(mir, B["red"] + 11, Head=(-11, 0, -33), ArmL=(-20, -17, 0))
    pose(mike, B["trip"] + 9, Head=(9, 0, 29), ArmL=(-49, -14, 0))

    w0, w1, w2 = B["wayne_walk"], line(10, .27), line(10, .57)
    lane = -5.33
    A.place(wayne, 1, -2.93, lane, 90)
    A.pose(wayne, 1)
    A.walk(wayne, w0, w1, (-2.93, lane), (-.64, lane), cycle=21, swing=15)
    A.turn(wayne, w1, w1 + 10, 90, 29)
    pose(wayne, line(10, .49), ArmL=(-66, -15, 0), Torso=(4, 0, -5), Head=(6, 0, 17))
    A.walk(wayne, w2, B["wayne_out"] - 18, (-.64, lane), (5.22, lane), cycle=18, swing=16)
    stairs(wayne, B["wayne_out"] - 16, B["wayne_out"], 5.22, 6.33, lane)
    pose(kc, line(10, .43), Head=(2, 0, 17), ArmR=(-17, 12, 0), ArmL=(-26, -16, 0))

    A.place(boss, 1, 3.97, lane, -90)
    A.pose(boss, 1, ArmR=(-24, 7, 0))
    A.walk(boss, line(11) - 3, line(11, .24), (3.97, lane), (1.14, lane), cycle=24, swing=16)
    A.turn(boss, line(11, .24), line(11, .32), -90, -27)
    pose(boss, B["mug"], Head=(0, 0, 9), ArmR=(-125, -14, 0), Torso=(-3, 0, 6))
    pose(boss, B["mug"] + 32, Head=(2, 0, 11), ArmR=(-38, 6, 0))
    pose(boss, line(11, .67), Head=(4, 0, -2), ArmR=(-20, 9, 0), ArmL=(-51, -20, 0))
    A.walk(boss, line(11, .82), B["mrm_out"], (1.14, lane), (-4.71, -5.58), cycle=22, swing=16)
    pose(mike, line(11, .85), ArmL=(16, 0, 0), Head=(7, 0, -22))

    entrance = max(B["mrm_out"] + 1, B["dean_in"])
    A.place(dean, entrance - 1, 6.67, -4.51, -90, z=-.39)
    A.pose(dean, entrance - 1, interp="CONSTANT")
    stairs(dean, entrance, line(12, .38), 6.67, 4.93, -4.51)
    A.walk(dean, line(12, .40), line(12, .66), (4.93, -4.51), (3.96, -5.28), cycle=18, swing=19)
    pose(dean, line(12, .77), ArmR=(-92, 14, 0), Head=(7, 0, 8), Torso=(11, 0, -7))
    pose(dean, line(12, .98), ArmR=(-62, 16, 0), Head=(1, 0, 6), Torso=(13, 0, -5))
    for who, orient in (("KC", 34), ("Mir", 26), ("Michael", 41), ("Terry", 22)):
        pose(c[who], line(12, .48), Head=(-8, 0, orient), Torso=(-7, 0, 4),
             ArmR=(-23, 15, 0), ArmL=(-19, -15, 0))


def climax(c, pizza):
    kc, mir, mike, terry, dean = (c[name] for name in (*FOUR, "Dean"))
    f = B["return_room"]
    A.place(mir, f, .35, -2.55, 180)
    A.walk(mir, f + 1, f + 37, (.35, -2.55), BACK_IN["Mir"][:2], cycle=19, swing=19)
    A.turn(mir, f + 37, f + 50, -167, BACK_IN["Mir"][2])
    A.place(kc, f, .35, -3.99, 180)
    A.walk(kc, f + 22, f + 51, (.35, -3.99), (.35, -2.29), cycle=21, swing=20)
    A.walk(kc, f + 53, f + 91, (.35, -2.29), BACK_IN["KC"][:2], cycle=20, swing=19)
    A.turn(kc, f + 91, f + 103, 158, BACK_IN["KC"][2])
    A.place(mike, f, -1.41, -4.20, 105)
    A.walk(mike, f + 38, f + 65, (-1.41, -4.20), (.35, -4.17), cycle=21, swing=13)
    A.walk(mike, f + 67, f + 98, (.35, -4.17), (.35, -2.22), cycle=21, swing=14)
    A.walk(mike, f + 100, f + 125, (.35, -2.22), BACK_IN["Michael"][:2], cycle=22, swing=13)
    A.turn(mike, f + 125, f + 136, -119, BACK_IN["Michael"][2])
    pose(mir, line(13, .37), ArmR=(-71, 17, 0), Head=(2, 0, 29), Torso=(8, 0, -5))
    pose(mir, line(13, .84), ArmR=(-28, 12, 0), Head=(1, 0, 38))
    pose(kc, line(14, .28), Head=(4, 0, -17), ArmL=(-55, -19, 0), Torso=(6, 0, 8))
    pose(kc, B["eyes_shut"] + 4, Head=(-5, 0, 5), ArmL=(-34, -19, 0), ArmR=(-42, 21, 0))
    A.turn(kc, B["march"] - 12, B["march"], -6, 180)
    A.walk(kc, B["march"], B["slip"], (1.37, .24), (1.37, .93), cycle=26, swing=24)
    pose(kc, B["slip"], keep=("LegR", "LegL"), Head=(-12, 0, 0),
         Torso=(-12, 0, 3), ArmL=(-65, -26, 0), ArmR=(-53, 24, 0))
    for f, y, z in ((B["slip"], .93, .061), (B["slip"] + 7, 1.36, .158),
                    (B["unplug"], 1.98, .018), (B["unplug"] + 12, 1.71, .037),
                    (B["unplug"] + 27, 1.45, 0)):
        A.key(kc["Root"], "location", f, (1.23 if f == B["unplug"] else 1.37, y, z),
              "BEZIER" if f < B["unplug"] + 27 else "CONSTANT")
    A.pose(kc, B["slip"] + 7, LegR=(-48, 0, 0), LegL=(27, 0, 0),
           Torso=(-23, 0, 4), Head=(3, 0, -8), ArmL=(-77, -28, 0), ArmR=(-64, 20, 0))
    A.pose(kc, B["unplug"], LegR=(-58, 0, 0), LegL=(29, 0, 0),
           Torso=(-21, 0, 7), Head=(8, 0, 13), ArmL=(-73, -31, 0), ArmR=(-52, 19, 0))
    pose(kc, B["unplug"] + 27, Head=(7, 0, -12), ArmR=(-27, 15, 0), ArmL=(-20, -16, 0))
    A.turn(kc, B["unplug"] + 29, B["unplug"] + 47, 180, 3)
    A.key(pizza, "location", B["slip"], S.PIZZA)
    A.key(pizza, "location", B["slip"] + 19, (1.83, 1.47, .003), "CONSTANT")
    rotate(pizza, B["slip"], (0, 0, -8))
    rotate(pizza, B["slip"] + 19, (0, 0, 33), "CONSTANT")
    pose(mir, B["unplug"] + 12, Head=(9, 0, 42), Torso=(-7, 0, -4),
         ArmL=(-33, -19, 0), ArmR=(-48, 17, 0))
    pose(mike, B["unplug"] + 8, Head=(1, 0, 11), ArmL=(-42, -11, 0))

    near_door = (S.DOOR_X, -3.93)
    A.place(dean, B["dean_door"] - 20, 1.84, -4.60, -110)
    A.walk(dean, B["dean_door"] - 18, B["dean_door"] + 18, (1.84, -4.60), near_door,
           cycle=22, swing=19)
    A.turn(dean, B["dean_door"] + 18, B["dean_door"] + 25, -120, -180)
    pose(dean, line(16, .36), Head=(-23, 0, 14), ArmL=(-30, -22, 0))
    pose(dean, line(16, .77), Head=(5, 0, -11), ArmR=(-64, 6, 0), Torso=(9, 0, -5))
    depart = line(16, .94)
    A.walk(dean, depart, depart + 11, near_door, (.35, -4.82), cycle=17, swing=12)
    A.walk(dean, depart + 12, B["dean_out"], (.35, -4.82), (1.52, -5.10), cycle=17, swing=18)
    reset = line(17) - 1
    for who in ("KC", "Mir", "Michael"):
        A.place(c[who], reset, *H[who])
        A.pose(c[who], reset, Head=(1, 0, 22), interp="CONSTANT")
    A.place(terry, reset, 2.89, -5.31, -90)
    A.pose(terry, reset, interp="CONSTANT")
    A.walk(terry, reset + 3, B["owes"] + 16, (2.89, -5.31), (.43, -5.31), cycle=24, swing=20)
    A.turn(terry, B["owes"] + 16, B["owes"] + 24, -90, -38)
    pose(terry, B["owes"] + 28, Head=(-24, 0, -8), ArmL=(-34, -21, 0), Torso=(-6, 0, 3))
    pose(kc, B["owes"] + 20, Head=(0, 0, 27), ArmR=(-47, 18, 0))


def face_track(c):
    faces = A.Faces(c, END)
    for n, who in ((3, "Terry"), (4, "Michael"), (5, "Mir"), (6, "Michael"), (8, "Terry"),
                   (10, "Wayne"), (11, "MrM"), (12, "Dean"), (13, "Mir"), (14, "KC"), (16, "Dean")):
        row = LINES[n]
        faces.lipsync(who, str(AUD / row["file"]), row["start"], 1.08)
    for who, first, last, eyes, mouth in (
        ("KC", 1, B["rewind"] - 1, 5, 5),
        ("KC", B["red"], line(10, .72), 5, 5),
        ("KC", B["eyes_shut"], B["unplug"] - 1, 1, None),
        ("KC", B["unplug"], line(15, 1), 5, 5),
        ("KC", B["owes"] + 16, END, 2, 7),
        ("Mir", line(5), B["usb"] - 10, 2, None),
        ("Mir", B["wave"], B["tags"], 5, 5),
        ("Mir", line(13), line(13, 1), 5, None),
        ("Michael", line(6), B["wave"], 4, None),
        ("Terry", line(3), line(3, 1), 4, None),
        ("Terry", line(8), B["trip"] + 2, 5, None),
        ("Terry", B["owes"], END, 5, 5),
        ("Dean", 1, END, 4, None),
    ):
        faces.expr(who, first, last, eyes=eyes, mouth=mouth)
    faces.finalize(seed=8088)


def make_camera(scene, cast, room, hall):
    cam_obj = bpy.data.objects.new("Episode Camera", bpy.data.cameras.new("EP08 portrait lens"))
    scene.collection.objects.link(cam_obj)
    cam_obj.data.clip_start = .045
    scene.camera = cam_obj
    cam = A.Camera(cam_obj)
    three = ("KC", "Mir", "Michael")
    red = B["red"]
    cold = ("KC", "Dean")
    # The sets share the same doorway. Keep both when the shot looks across it.
    cuts = [
        (1, (-2.99, -5.78, 1.81), (.10, -4.36, 1.36), 22, cold, None, "hall"),
        (B["freeze"] - 5, (-.66, -6.02, 1.69), (.10, -4.16, 1.42), 22, cold, None, "hall"),
        (B["rewind"], (.08, -2.87, 1.87), (.01, .68, 1.00), 16, FOUR, None, "room"),
        (B["buzz_one"] - 5, (-.48, -2.01, 1.50), (-.91, -.51, 1.14), 29, ("KC",), "KC", "room"),
        (line(3) - 2, (1.67, -1.95, 1.54), (1.10, -.41, 1.10), 27, ("Terry",), "Terry", "room"),
        (line(3, .61), (-.20, -1.77, 1.62), (1.09, -.41, 1.15), 31, ("Terry",), "Terry", "room"),
        (line(4) - 2, (-.78, -.81, 1.57), (-1.25, 1.06, 1.16), 29, ("Michael",), "Michael", "room"),
        (line(5) - 2, (.81, -.08, 1.51), (1.05, 1.59, 1.16), 27, ("Mir",), "Mir", "room"),
        (line(5, .47), (2.04, 1.11, 1.90), (1.46, 2.24, 1.48), 36, ("Mir",), None, "room"),
        (line(6) - 2, (-.86, -.69, 1.50), (-1.25, 1.06, 1.15), 31, ("Michael",), "Michael", "room"),
        (B["wave"] - 5, (2.11, .82, 1.82), (1.35, 2.37, 1.45), 30, (), None, "room"),
        (B["hall_cut"], (-2.54, -5.83, 1.89), (.51, -3.92, 1.35), 21, FOUR, None, "both"),
        (line(7, .63), (4.36, -5.91, 1.96), (-.15, -3.97, 1.39), 23, FOUR, None, "both"),
        (line(8) - 2, (2.23, -5.94, 1.58), (1.86, -4.08, 1.44), 25, ("Terry",), "Terry", "hall"),
        (B["countdown"] + 54, (2.63, -4.94, .49), (1.92, -4.05, .16), 35, ("Terry",), None, "hall"),
        (B["trip"] - 15, (4.83, -6.00, 2.16), (3.16, -4.08, .76), 18, ("Terry",), None, "hall"),
        (line(9, .27), (4.91, -5.47, 1.16), (3.23, -4.08, .42), 21, ("Terry",), None, "hall"),
        (red - 9, (-1.57, -5.86, 1.64), (-1.42, -3.96, 1.47), 26, ("KC",), "KC", "hall"),
        (B["wayne_walk"], (.72, -6.02, 1.75), (-1.61, -5.28, 1.20), 20, ("Wayne", "KC", "Mir"), None, "hall"),
        (line(10, .29), (.16, -6.02, 1.52), (-.63, -5.30, 1.12), 20, ("Wayne",), None, "hall"),
        (line(10, .65), (4.92, -5.98, 1.86), (2.35, -5.13, 1.12), 20, ("Wayne", "Terry", "Mir"), None, "hall"),
        (B["wayne_out"] - 19, (4.22, -5.98, 1.79), (5.89, -5.19, 1.02), 22, ("Wayne",), None, "hall"),
        (line(11) - 2, (-.88, -5.99, 1.77), (2.50, -5.04, 1.14), 22, ("MrM", "Terry", "Mir"), None, "hall"),
        (line(11, .28), (.75, -6.03, 1.49), (1.09, -5.29, 1.25), 18, ("MrM",), None, "hall"),
        (line(11, .57), (-.53, -5.99, 1.61), (1.08, -5.32, 1.13), 23, ("MrM",), None, "hall"),
        (line(11, .85), (-4.80, -6.00, 1.93), (-2.25, -4.73, 1.09), 18, ("MrM", "KC", "Michael"), None, "hall"),
        (max(B["mrm_out"] + 1, B["dean_in"]), (3.41, -5.77, 1.62), (5.70, -4.56, .96), 19, ("Dean",), "Dean", "hall"),
        (line(12, .43), (2.12, -5.88, 1.68), (4.05, -5.05, 1.14), 22, ("Dean",), "Dean", "hall"),
        (line(12, .89), (4.60, -5.95, 1.93), (1.43, -4.46, 1.48), 18, (*FOUR, "Dean"), None, "both"),
        (B["return_room"], (-.30, -1.08, 1.82), (.24, -3.24, 1.02), 19, three, None, "both"),
        (line(13) + 2, (.30, -1.72, 1.55), (-.30, .24, 1.47), 24, ("Mir",), "Mir", "room"),
        (line(14) - 2, (1.66, -1.65, 1.55), (1.37, .24, 1.51), 24, ("KC",), "KC", "room"),
        (B["march"] - 10, (-.48, -.55, 1.50), (1.43, .88, 1.04), 21, ("KC",), None, "room"),
        (B["slip"] - 5, (2.07, .11, .52), (1.44, 1.25, .27), 22, ("KC",), None, "room"),
        (B["unplug"] - 9, (2.16, 1.79, .37), (1.39, 2.44, .24), 21, ("KC",), None, "room"),
        (B["unplug"] + 8, (3.21, -5.88, 1.74), (2.89, -4.05, 1.50), 24, ("Terry",), None, "hall"),
        (B["unplug"] + 28, (2.09, 1.21, 1.79), (1.33, 2.41, 1.38), 31, (), None, "room"),
        (line(15, .55), (.42, -2.57, 1.56), (.16, .47, 1.11), 20, three, None, "room"),
        (B["dean_door"] - 1, (-.42, -1.70, 1.64), (.35, -3.91, 1.20), 21, ("Dean",), None, "both"),
        (line(16, .42), (.07, -1.93, 1.54), (.35, -3.93, 1.13), 26, ("Dean",), "Dean", "both"),
        (line(16, .92), (2.75, -5.94, 1.82), (.83, -4.85, 1.07), 20, ("Dean",), None, "both"),
        (line(17) - 1, (4.45, -5.98, 1.83), (-.18, -4.63, 1.31), 22, FOUR, None, "hall"),
        (B["owes"] + 1, (-1.11, -6.00, 1.62), (.58, -5.20, 1.44), 21, ("KC", "Terry"), None, "hall"),
    ]
    reviews = []
    lights = bpy.data.collections["Lights"]
    for i, (f, position, look, lens, shown, subject, space) in enumerate(cuts):
        end = cuts[i + 1][0] if i + 1 < len(cuts) else END + 1
        if end - f < 3 or len(shown) > 5:
            raise ValueError(f"Invalid cut {f} to {end} for {shown}")
        for who, actor in cast.items():
            for part in actor["Root"].children_recursive:
                if part.get("actor") == who:
                    A.key(part, "hide_render", f, who not in shown, "CONSTANT")
                    A.key(part, "hide_viewport", f, who not in shown, "CONSTANT")
        for objects, hidden in ((room.objects, space == "hall"), (hall.objects, space == "room")):
            for obj in objects:
                if obj.name.startswith(("RoomDoor", "RoomJamb", "Router Idle LED", "Router Cyan LED")):
                    continue
                A.key(obj, "hide_render", f, hidden, "CONSTANT")
        for light in lights.objects:
            if light.name.startswith(("Room", "Hall", "Stairwell")):
                hidden = (space == "hall" and light.name.startswith("Room")
                          or space == "room" and not light.name.startswith("Room"))
                A.key(light, "hide_render", f, hidden, "CONSTANT")
        delta = (Vector(look) - Vector(position)).normalized()
        drift = delta * min(.15, .0025 * (end - f))
        if f < B["rewind"]:
            drift *= 0 if f > 1 else .67
        cam.shot(f, end, position, look, lens, pos1=Vector(position) + drift, subject=subject)
        reviews.append((f + end - 1) // 2)
    scene["review_frames"] = json.dumps(reviews)
    scene["cover_frame"] = B["freeze"]
    return cuts


def edit_visibility(obj, cuts, who, intervals, spaces=None):
    changes = sorted({1, *(f for f, *_ in cuts), *(f for interval in intervals for f in interval)})
    current = 0
    previous = None
    for frame in changes:
        while current + 1 < len(cuts) and cuts[current + 1][0] <= frame:
            current += 1
        shown, space = cuts[current][4], cuts[current][6]
        visible = (any(a <= frame < b for a, b in intervals)
                   and (who is None or who in shown)
                   and (spaces is None or space in spaces))
        if previous != visible:
            A.hide(obj, frame, not visible)
            previous = visible


def billboard(col, camera, actor, title, hue, z, width=1.09):
    root = empty(f"{actor.name} Tag {title}", col, (0, 0, z))
    follow = root.constraints.new("COPY_LOCATION")
    follow.target = actor["Root"]
    follow.use_offset = True
    turn = root.constraints.new("COPY_ROTATION")
    turn.target = camera
    rim = emit_mat(f"Tag {hue} Rim", srgb(hue), 2.3)
    bg = emit_mat("Tag Deep Display", srgb("162237"), .68)
    ink = emit_mat("Tag Lettering", srgb("fff9ed"), 2.4)
    box(f"{title} Rim", col, (width, .287, .034), (0, 0, 0), rim, root, bevel=.025)
    box(f"{title} Display", col, (width - .042, .242, .027), (0, 0, .014), bg, root, bevel=.021)
    box(f"{title} Tab", col, (.21, .027, .025), (0, -.145, .017), rim, root, bevel=.006)
    size = .159 if len(title) < 12 else .125
    text = label(col, title + " High Contrast", title, (0, .005, .032), size, ink, root)
    text.data.align_y = "CENTER"
    text.data.font = bpy.data.fonts.load("/opt/kc/fonts/seguibl.ttf", check_existing=True)
    return root


def usb(col, name, loc, parent=None):
    root = empty(name, col, loc, parent)
    body = S.color("USB Graphite", "293243", rough=.38)
    cyan = emit_mat("USB Cyan", srgb("57eeff"), 2.7)
    box(name + " Body", col, (.072, .095, .041), (0, 0, 0), body, root, bevel=.009)
    box(name + " Connector", col, (.060, .033, .018), (0, .061, 0),
        S.color("USB Connector", "939caa", rough=.43, metal=.6), root, bevel=.002)
    box(name + " Cyan Stripe", col, (.053, .031, .007), (0, -.026, .022), cyan, root, bevel=.003)
    return root


def held_props(scene, col, cast, cuts):
    for who, side in (("KC", "R"), ("Terry", "L")):
        root = empty(who + " Phone Grip", col, (0, -.061, -.055), cast[who].hand(side))
        root.rotation_euler = A.rad((72, 0, 12 if side == "R" else -12))
        phone = props.smartphone(col, who + " Floor Chat Phone", root)
        phone.scale = (1.16, 1, 1.16)
        screen = bpy.data.objects[f"{who} Floor Chat Phone_Screen"]
        screen.data.materials[0] = emit_mat("Phone Chat Screen", srgb("213859"), 1.03)
        for k in range(3):
            ink = emit_mat("Chat Bubble " + str(k), srgb(("39b5eb", "5b72d9", "ff9573")[k]), 1.25)
            box(f"{who} Chat Bubble {k}", col, (.043 - .003 * k, .002, .023),
                (.006 * (-1)**k, -.0087, .038 - .038 * k), ink, phone, bevel=.005)
        edit_visibility(root, cuts, who, [(B["rewind"], line(6, 1) - 5)])
    book = props_ep03.code_book(col, "Michael Code Book", cast["Michael"].hand("L"), (.055, -.071, -.127))
    book.rotation_euler = A.rad((18, -4, -12))
    book.scale = (.60,) * 3
    edit_visibility(book, cuts, "Michael", [(1, END + 1)])
    mug = props_ep02.coffee_mug(col, "MrM Empty Mug", cast["MrM"].hand("R"), (-.012, -.056, -.049))
    mug.rotation_euler = A.rad((88, 0, 0))
    edit_visibility(mug, cuts, "MrM", [(1, END + 1)])
    held = usb(col, "Mir USB In Hand", (0, -.051, -.049), cast["Mir"].hand("R"))
    rotate(held, 1, (80, 4, 0), "CONSTANT")
    installed = usb(col, "USB In Router", (S.PORT[0], S.PORT[1] - .062, S.PORT[2]))
    scene.frame_set(B["usb"])
    grip = cast["Mir"].hand("R").matrix_world.inverted() @ installed.matrix_world
    A.key(held, "location", B["usb"] - 8, (0, -.051, -.049))
    A.key(held, "location", B["usb"], grip.translation, "CONSTANT")
    A.key(held, "rotation_euler", B["usb"] - 8, A.rad((80, 4, 0)))
    A.key(held, "rotation_euler", B["usb"], grip.to_euler(), "CONSTANT")
    edit_visibility(held, cuts, "Mir", [(line(5) - 2, B["usb"])])
    # Camera cuts preserve the two mutually exclusive copies through the handoff.
    edit_visibility(installed, cuts, None, [(B["usb"], END + 1)], ("room", "both"))
    lace = S.wire(col, "Terry Loose Shoelace", (
        (.05, -.143, -.525), (.135, -.217, -.565), (.018, -.314, -.585), (-.047, -.29, -.577)
    ), S.color("Terry Lace", "33323e", rough=.90), .009, cast["Terry"]["LegR"])
    edit_visibility(lace, cuts, "Terry", [(B["hall_cut"], END + 1)])


def wifi_ring(col, name, radius, center, sideways=False):
    inner = radius - .016
    points, faces = [], []
    count = 80
    for i in range(count):
        t = i / count * math.tau
        for r in (radius, inner):
            x, z = math.cos(t) * r, math.sin(t) * r
            points.append((0, x, z) if sideways else (x, 0, z))
    for i in range(count):
        j = 2 * ((i + 1) % count)
        faces.append((i * 2, j, j + 1, i * 2 + 1))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    ob = bpy.data.objects.new(name, mesh)
    mesh.materials.append(emit_mat("Wi-Fi Cyan", srgb("4fe9ff"), 2.8))
    col.objects.link(ob)
    ob.location = center
    ob["noclip"] = True
    return ob


def effects(scene, col, c, cuts, hardware):
    wave, unplug = B["wave"], B["unplug"]
    for i in range(3):
        for corridor in (False, True):
            start = wave + i * 5 + (16 if corridor else 0)
            stop = start + (30 if corridor else 24)
            p0 = (.72, -4.13, 1.37) if corridor else (1.28, 2.16, 1.50)
            p1 = (-3.81, -4.13, 1.40) if corridor else (1.26, -1.58, 1.50)
            ring = wifi_ring(col, f"Wi-Fi Pulse {i} {'Hall' if corridor else 'Room'}", 1., p0, corridor)
            A.key(ring, "location", start, p0, "LINEAR")
            A.key(ring, "location", stop, p1, "LINEAR")
            A.key(ring, "scale", start, (.09,) * 3)
            A.key(ring, "scale", stop, (1.10,) * 3)
            edit_visibility(ring, cuts, None, [(start, stop)], ("hall", "both") if corridor else ("room", "both"))
    trip_time, timer = B["trip"], B["countdown"]
    labels = [
        ("KC", "FIRED AT 0", "ff5266", 2.04, [(1, B["rewind"]), (B["red"], unplug)]),
        ("KC", "DOES A LAP", "44dcff", 2.02, [(B["tags"], B["red"])]),
        ("Mir", "CHECKS ROUTER", "44dcff", 2.02, [(B["tags"] + 4, unplug)]),
        ("Michael", "CITES A RULE", "44dcff", 2.13, [(B["tags"] + 8, unplug)]),
        ("Terry", "TRIPS IN 3", "44dcff", 2.04, [(B["tags"] + 13, timer + 30)]),
        ("Terry", "TRIPS IN 2", "48eaff", 2.04, [(timer + 30, timer + 60)]),
        ("Terry", "TRIPS IN 1", "ffcb69", 2.04, [(timer + 60, trip_time - 12)]),
        ("Terry", "TRIP DETECTED", "44dcff", 2.05, [(B["wayne_walk"], unplug)]),
        ("Terry", "OWES $10", "86faca", 2.07, [(B["owes"], END + 1)]),
    ]
    for who, text, color, height, active in labels:
        root = billboard(col, scene.camera, c[who], text, color, height, 1.13 if len(text) > 11 else 1.03)
        edit_visibility(root, cuts, who, active)
    for led in hardware["leds"]:
        edit_visibility(led, cuts, None, [(1, wave)], ("room", "both"))
    for led in hardware["live"]:
        edit_visibility(led, cuts, None, [(wave, unplug)], ("room", "both"))
    wash = hardware["wash"].data
    for f, energy in ((1, 0), (B["usb"], 16), (wave, 56), (wave + 25, 7),
                      (line(13) + 5, 30), (unplug - 1, 21), (unplug, 0)):
        A.key(wash, "energy", f, energy, "CONSTANT")
    plug, cable = hardware["plug"], hardware["cable"]
    A.key(plug, "location", unplug - 1, S.PLUGGED, "CONSTANT")
    A.key(plug, "location", unplug + 3, (1.37, 2.437, .192))
    A.key(plug, "location", unplug + 14, (1.44, 2.265, .073), "CONSTANT")
    rotate(plug, unplug - 1, (0, 0, 0), "CONSTANT")
    rotate(plug, unplug + 14, (-22, 8, -11), "CONSTANT")
    points = cable.data.splines[0].bezier_points
    for f in (unplug - 1, unplug + 3, unplug + 8, unplug + 14):
        scene.frame_set(f)
        live_end = plug.matrix_world @ Vector((0, -.148, -.010))
        points[-2].co = (live_end.x + .074, live_end.y - .061, max(.047, live_end.z - .095))
        points[-1].co = live_end
        for i in (-2, -1):
            points[i].keyframe_insert(data_path="co", frame=f)
    spark = emit_mat("Router Pixel Spark", srgb("79e9ff"), 4)
    for when in (line(13, .18), line(13, .64), unplug):
        for i in range(5):
            x = S.PORT[0] - .15 + .059 * i
            z = S.PORT[2] + .11 if when < unplug else .24
            bit = box(f"Router Digital Pixel {when} {i}", col, (.024,) * 3, (x, 2.224, z), spark, bevel=.002)
            A.key(bit, "location", when, (x, 2.224, z), "LINEAR")
            A.key(bit, "location", when + 11, (x + (i - 2) * .033, 2.04, z + .04 + .031 * i))
            A.key(bit, "scale", when, (1, 1, 1))
            A.key(bit, "scale", when + 11, (.10,) * 3)
            edit_visibility(bit, cuts, None, [(when, when + 12)], ("room", "both"))
    for who in ("KC", "Terry"):
        scene.frame_set(unplug - 1)
        actor = c[who]["Root"].matrix_world.translation.copy()
        for i in range(6):
            t = i / 6 * math.tau
            spot = actor + Vector((.41 * math.cos(t), -.12, 2.06 + .13 * math.sin(t)))
            bit = box(f"{who} Tag Pixel {i}", col, (.044,) * 3, spot,
                      emit_mat("KC Vanish Pixel", srgb("ff5e75"), 3) if who == "KC" else spark, bevel=.003)
            A.key(bit, "location", unplug, spot, "LINEAR")
            A.key(bit, "location", unplug + 15, spot + Vector((.27 * math.cos(t), -.13, .23 * math.sin(t))))
            A.key(bit, "scale", unplug, (1.,) * 3)
            A.key(bit, "scale", unplug + 15, (.06,) * 3)
            A.hide(bit, 1, True)
            A.hide(bit, unplug, False)
            A.hide(bit, unplug + 16, True)


def main():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    scene = bpy.context.scene
    scene["episode_id"] = "EP08"
    sets.world_and_render(scene)
    scene.frame_start, scene.frame_end = 1, END
    scene.render.resolution_percentage = 67
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 96
    scene.render.dither_intensity = 0
    scene.render.threads_mode, scene.render.threads = "FIXED", 5
    scene.eevee.use_raytracing = False
    scene.eevee.use_fast_gi = False
    scene.eevee.taa_render_samples = 5
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = .14
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = .22
    room, hall, door, pizza, hardware = S.build()
    cast = {name: rig.build(name) for name in (*FOUR, "Wayne", "MrM", "Dean")}
    for actor in cast.values():
        A.pose(actor, 1)
    opening_and_room(scene, cast, door)
    hallway(cast)
    climax(cast, pizza)
    face_track(cast)
    cuts = make_camera(scene, cast, room, hall)
    fx = coll("Episode 8 Props and Effects")
    held_props(scene, fx, cast, cuts)
    effects(scene, fx, cast, cuts, hardware)
    S.smooth_materials()
    for name, frame in B.items():
        scene.timeline_markers.new(name.replace("_", " ").title(), frame=frame)
    scene.frame_set(1)
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "ep08.blend"))


LOGS.mkdir(parents=True, exist_ok=True)
try:
    main()
    (LOGS / "build.log").write_text(f"OK, {END} frames\n", encoding="utf-8")
except Exception:
    (LOGS / "build.log").write_text(traceback.format_exc(), encoding="utf-8")
    raise
