"""Blocking for Carol's Ninja Ambush. Five people visible in any window."""
import math

from mathutils import Vector

from . import anim as A, walk_ep11
from .acting_ep12 import snap
from .acting_ep13 import mark
from .assets_ep22_carol import HIT_BENCH, NOTE_BENCH, NOTE_REST, POSTS
from .effects_ep12 import show

KC = (0.0, 0.15)
MICHAEL = (-1.5, -0.15)
MIR = (1.45, 0.35)
MIR_OFF = (4.2, -2.4)
BRIANNA = (1.85, 2.35)
BRIANNA_TAKE = (1.84, 2.45)
BRIANNA_BENCH = (1.84, 2.45)
SLIP_REST = (2.03, 1.86, .534)
CAROL = (-2.55, 2.45)
CAROL_IN = (2.55, 0.45)
CAROL_NEAR = (1.95, 1.15)
KC_BENCH = (1.45, 1.30)
TERRY_IN = (-2.70, -0.35)
TERRY_MID = (-0.45, -0.90)
TERRY_HIDE = (-0.62, 2.40)
HEDGE_SPOT = (-1.35, 2.55)
WAYNE_IN = (2.55, -1.25)
WAYNE_MID = (1.00, -0.80)
FLOOR = .027


def yaw(a, z):
    return A.face_toward(*a[:2], *z[:2])


def stand(actor, frame, xy, ang, **pose):
    mark(actor, frame, *xy, ang, z=FLOOR, **pose)


def move(actor, start, finish, route, target=None, carry=(), stride=.52):
    first = math.degrees(A.cur(actor["Root"], "rotation_euler", start - 1)[2])
    walk_ep11.animate(actor, start, finish, route, stride=stride, swing=21, lift=.091, carry=carry,
                      first_yaw=first, end_yaw=None if target is None else yaw(route[-1], target),
                      ground=lambda x, y: FLOOR)


def air(actor, frame, xy, ang, height, **pose):
    mark(actor, frame, *xy, ang, z=height, **pose)


def block(scene, cast, plan):
    b, rows, end = (plan[k] for k in ("beats", "lines", "end"))
    kc, mir, michael = (cast[n] for n in ("KC", "Mir", "Michael"))
    wayne, terry = cast["Wayne"], cast["Terry"]
    carol, brianna = cast["Carol"], cast["Brianna"]
    n1, n2, n3 = (cast[n] for n in ("Ninja 1", "Ninja 2", "Ninja 3"))
    guard = dict(Torso=(4, 0, 8), ArmR=(-70, 24, 6), ArmL=(-68, -22, 4), Head=(2, 0, 6))

    stand(kc, 1, KC, 18, Torso=(4, 0, 8), ArmR=(-40, 18, 0), ArmL=(-40, -18, 0), Head=(2, 0, 6))
    move(kc, 138, 172, [KC, (0.55, 0.75), KC_BENCH], BRIANNA, carry=("L",), stride=.46)
    stand(kc, 175, KC_BENCH, yaw(KC_BENCH, NOTE_BENCH), ArmL=(-40, -18, 0), ArmR=(-46, 20, 4))
    snap(kc, b["note_pick"] - 2, ArmR=(-64, 26, 2), Torso=(8, 0, -4))
    move(kc, 252, 288, [KC_BENCH, (0.60, 0.70), KC], MICHAEL, carry=("L",), stride=.46)
    stand(kc, 291, KC, 18, ArmL=(-40, -18, 0), ArmR=(-40, 18, 0))
    move(kc, 1300, 1350, [KC, (0.60, 0.70), KC_BENCH], CAROL, carry=("L",), stride=.46)
    stand(kc, 1354, KC_BENCH, yaw(KC_BENCH, NOTE_BENCH), ArmR=(-52, 22, 4))
    stand(michael, 1, MICHAEL, yaw(MICHAEL, KC), ArmR=(-150, 30, -20), ArmL=(-40, -16, 8), Torso=(4, 0, 8), Head=(2, 0, 6))
    for actor, post, ang in ((n1, POSTS[0], 140), (n2, POSTS[1], 200), (n3, POSTS[2], -40)):
        air(actor, 1, post, ang, 2.94, ArmR=(-150, 20, 0), ArmL=(-40, -30, 10), Torso=(18, 0, 12), LegR=(-30, 0, 0))
    land_at = ((-0.85, 1.2), (0.7, 1.15), (1.55, -0.55))
    for actor, spot, focus in ((n1, land_at[0], KC), (n2, land_at[1], KC), (n3, land_at[2], MICHAEL)):
        air(actor, b["land"], spot, yaw(spot, focus), FLOOR, **guard)
    for i, (actor, post, landing) in enumerate(zip((n1, n2, n3), POSTS, land_at)):
        start, stop = b["launch"] + i, b["land"]
        for frame in range(start, stop + 1):
            t = (frame - start) / (stop - start)
            smooth = t * t * (3 - 2 * t)
            x = post[0] + (landing[0] - post[0]) * smooth
            y = post[1] + (landing[1] - post[1]) * smooth
            height = 2.94 + (FLOOR - 2.94) * t + 5.4 * t * (1 - t)
            A.key(actor["Root"], "location", frame, (x, y, height), "LINEAR")
            # Rotate around the hip in the air, then hold an upright landing.
            turn = 2 * math.pi * smooth
            A.key(actor["Torso"], "rotation_euler", frame, (turn, 0, .08), "LINEAR")
        A.key(actor["Torso"], "rotation_euler", stop + 1, (0, 0, .08), "CONSTANT")
    for actor in (n1, n2, n3):
        snap(actor, b["freeze"], Torso=(8, 0, 0), Head=(0, 0, 0), ArmR=(-90, 10, 0))

    stand(mir, b["rewind"], MIR_OFF, yaw(MIR_OFF, KC), ArmR=(-20, 10, 0), ArmL=(-20, -10, 0))
    move(mir, b["rewind"] + 2, rows[2]["f0"] - 6, [MIR_OFF, (2.1, -0.4), MIR], KC, carry=("R",), stride=.62)
    stand(brianna, b["rewind"], (1.55, 2.15), 200, Head=(6, 0, -8))
    move(brianna, b["note_drop"] - 4, b["note_land"] + 6, [(1.55, 2.15), BRIANNA], KC, stride=.42)
    stand(brianna, b["note_return"] - 20, BRIANNA_TAKE, yaw(BRIANNA_TAKE, KC_BENCH), Head=(6, 0, -8))
    snap(brianna, b["note_return"], Head=(-8, 0, 12), ArmL=(-35, -10, 0))
    stand(brianna, b["note_bench"] - 4, BRIANNA_TAKE, yaw(BRIANNA_TAKE, KC_BENCH), ArmL=(-46, -14, 0))

    stand(carol, b["note_bench"] + 1, CAROL, yaw(CAROL, KC), ArmL=(-55, -16, 8), Head=(-4, 0, -18))
    snap(carol, b["phone"], ArmR=(-78, 22, 4), Head=(4, 0, -8), Torso=(6, 0, -6))
    snap(carol, b["dial"], Head=(-10, 0, 6))
    snap(mir, b["phone"], Torso=(0, 0, 0), Head=(0, 0, 14), ArmL=(-12, -8, 0))

    snap(n1, b["ambush"], ArmR=(-120, 30, 0), Torso=(20, 0, 10))
    snap(n2, b["ambush"], ArmL=(-110, -24, 0), Torso=(16, 0, -8))
    air(n3, b["ambush"], (1.05, 0.15), 160, 1.4, ArmR=(-90, 10, 0))
    stand(n3, b["ambush_land"], HEDGE_SPOT, yaw(HEDGE_SPOT, TERRY_MID), ArmR=(-100, 40, 0))

    stand(terry, b["smoke"], TERRY_IN, yaw(TERRY_IN, TERRY_MID), ArmR=(-30, 16, 0))
    move(terry, b["smoke"] + 2, b["grab"] - 6, [TERRY_IN, (-1.45, -1.50), TERRY_MID], HEDGE_SPOT, carry=("R",), stride=.58)
    move(terry, b["grab"], b["terry_hidden"] - 2, [TERRY_MID, (-1.35, 0.85), TERRY_HIDE], stride=.7)
    snap(terry, b["grab"], ArmR=(40, 10, 0), Torso=(-20, 0, 12), Head=(10, 0, 20))

    stand(wayne, b["terry_hidden"] + 2, WAYNE_IN, yaw(WAYNE_IN, KC), ArmL=(-40, -12, 0))
    move(wayne, b["terry_hidden"] + 4, b["kick"] - 8, [WAYNE_IN, WAYNE_MID], KC, carry=("L",), stride=.5)
    air(n2, b["kick"] - 6, (0.70, 1.45), yaw((0.70, 1.45), WAYNE_MID), 0.7, LegR=(-70, 0, 0), Torso=(30, 0, 0))
    air(wayne, b["kick"] + 4, HIT_BENCH, 80, 0.9, Torso=(-40, 0, 20), Head=(-10, 0, 8))
    stand(wayne, b["wayne_hidden"] - 2, (HIT_BENCH[0], HIT_BENCH[1] - 0.3), 20)

    snap(kc, b["block1"], ArmL=(-100, -20, 10), Torso=(8, 0, -12), Head=(0, 0, 16))
    snap(kc, b["block2"], ArmR=(-96, 28, -8), Torso=(4, 0, 10))
    snap(n1, b["block1"], ArmR=(-130, 16, 0))
    snap(michael, b["swing"], ArmR=(-120, 40, -10), Torso=(18, 0, 14), Head=(4, 0, -6))
    air(n1, b["bench_hit"], HIT_BENCH, 30, 0.55, Torso=(-30, 0, 40))
    stand(n1, b["bench_hit"] + 12, (HIT_BENCH[0] + 0.4, HIT_BENCH[1] - 0.2), 140, **guard)
    snap(mir, b["dodge"], Torso=(-12, 0, 8), Head=(6, 0, -10), ArmR=(-70, 20, 0))
    snap(mir, b["throw"], ArmR=(-130, 24, 6), Torso=(10, 0, -4))
    snap(michael, b["sneak"], Head=(0, 0, 30))
    snap(kc, b["tackle"], ArmR=(-90, 20, 0), Torso=(22, 0, 6))
    air(n2, b["tackle"] + 4, (0.4, 1.5), 20, 0.4, Torso=(-20, 0, 30))
    stand(n2, b["tackle"] + 14, (0.62, 1.52), 200, **guard)

    stand(carol, rows[10]["f0"], CAROL_IN, yaw(CAROL_IN, KC_BENCH), Head=(-6, 0, 8))
    move(carol, rows[10]["f0"] + 4, b["slip_pick"] - 8, [CAROL_IN, CAROL_NEAR], KC_BENCH, stride=.44)
    stand(carol, b["slip_pick"] - 6, CAROL_NEAR, yaw(CAROL_NEAR, KC_BENCH), Head=(-6, 0, 8))
    snap(kc, b["slip_offer"], ArmR=(-70, 18, 4), Head=(2, 0, -8))
    snap(carol, b["receipt"], Head=(12, 0, 4), Torso=(-6, 0, 2))
    snap(carol, b["embarrassment"], ArmR=(-50, 16, 0), ArmL=(-55, -16, 0), Head=(-16, 0, 0))
    snap(mir, b["slip_pick"], Torso=(0, 0, 0), Head=(0, 0, 8), ArmR=(-16, 8, 0), ArmL=(-16, -8, 0))
    snap(carol, b["bow"], Head=(4, 0, -6), ArmR=(-20, 8, 0))
    snap(kc, b["hug"], ArmR=(-30, 12, 0), Head=(2, 0, -4))
    snap(n1, b["bow"], Torso=(28, 0, 0), Head=(16, 0, 0))

    stand(terry, b["terry_out"], (-0.4, 1.9), yaw((-0.4, 1.9), KC), Head=(2, 0, 6))
    stand(wayne, b["wayne_out"], (HIT_BENCH[0] + 0.2, HIT_BENCH[1] - 0.8), 10, Torso=(-16, 0, 4), Head=(-8, 0, 6))
    for i, actor in enumerate((kc, carol, michael, mir)):
        snap(actor, b["laugh"] + i * 2, Torso=(-8, 0, 4), Head=(-12, 0, 6))

    windows = {
        "KC": ((1, end),),
        "Michael": ((1, end),),
        "Mir": ((b["rewind"], b["smoke"]), (b["terry_hidden"], b["wayne_out"]), (rows[14]["f0"], end)),
        "Brianna": ((b["rewind"], b["note_bench"]),),
        "Carol": ((b["note_bench"] + 1, b["smoke"]), (rows[10]["f0"], end)),
        "Terry": ((b["smoke"], b["terry_hidden"]), (b["terry_out"], rows[14]["f0"])),
        "Wayne": ((b["terry_hidden"] + 2, b["wayne_hidden"]), (b["wayne_out"], end)),
        "Ninja 1": ((1, b["rewind"]), (b["smoke"], rows[3]["f0"]), (b["wayne_hidden"], rows[10]["f0"]), (b["bow"], b["vanish"])),
        "Ninja 2": ((1, b["rewind"]), (b["smoke"], rows[3]["f0"]), (b["terry_hidden"], rows[10]["f0"])),
        "Ninja 3": ((1, b["rewind"]), (rows[3]["f0"], b["terry_hidden"])),
    }
    for who, spans in windows.items():
        show(cast[who]["Root"], *spans)
    return windows


def props(scene, cast, p, plan):
    b, rows, end = (plan[k] for k in ("beats", "lines", "end"))
    note = p["note"]
    note.rest(1, (6.5, -4.0, 0.05))
    link = note.held(scene, cast["Brianna"], "R", b["rewind"], (.04, -.02, -.04), (80, 0, 10))
    dropped = note.release(scene, link, b["note_drop"])
    note.rest(b["note_land"], SLIP_REST, (0.1, 0, 0.4), "BEZIER")
    note.rest(b["note_pick"] - 3, SLIP_REST)
    note.rest(b["note_pick"] - 1, (2.09, 1.72, .86), (0.1, 0, 0.3), "BEZIER")
    link = note.attach(scene, cast["KC"].hand("R"), b["note_pick"], notes="KC picks up the pink slip")
    note.release(scene, link, b["note_return"])
    note.rest(b["note_return"] + 7, (2.02, 1.84, .80), (0, 0, 0), "BEZIER")
    link = note.held(scene, cast["Brianna"], "L", b["note_return"] + 8, (.03, -.02, -.03), (70, 0, 0))
    note.release(scene, link, b["note_bench"] - 3)
    note.rest(b["note_bench"], SLIP_REST, (0, 0, 0.2), "BEZIER")
    note.rest(b["slip_pick"] - 6, SLIP_REST)
    note.rest(b["slip_pick"] - 1, (2.09, 1.70, .88), (0, 0, 0.3), "BEZIER")
    link = note.attach(scene, cast["KC"].hand("R"), b["slip_pick"], notes="KC holds the receipt out")
    note.release(scene, link, b["slip_take"])
    note.rest(b["slip_take"] + 10, (1.80, 0.75, .72), (0, 0, 0), "BEZIER")
    note.attach(scene, cast["Carol"].hand("L"), b["slip_take"] + 11, notes="Carol reads the same slip")
    A.key(p["flap"], "rotation_euler", b["receipt"] - 2, (0, 0, 0), "CONSTANT")
    A.key(p["flap"], "rotation_euler", b["receipt"] + 5, (-2.85, 0, 0), "BEZIER")
    show(note.root, (b["rewind"], end))

    book = p["book"]
    book.held(scene, cast["KC"], "L", 1, (.02, -.04, -.02), (10, 80, 0))
    show(book.root, (1, end))
    bat = p["bat"]
    bat.held(scene, cast["Michael"], "R", 1, (.02, 0, -.08), (30, 110, -50))
    show(bat.root, (1, end))
    gadget = p["gadget"]
    gadget.rest(1, (3.4, -1.7, .2))
    gl = gadget.held(scene, cast["Mir"], "R", b["rewind"], (.015, -.035, -.015), (0, 0, 0))
    gadget.release(scene, gl, b["throw"])
    gadget.rest(b["fizz"], (0.8, 0.9, 1.1), (.4, .2, 0), "BEZIER")
    gadget.rest(b["fizz"] + 14, (0.95, 1.05, .06))
    show(gadget.root, (b["rewind"], end))
    phone = p["phone"]
    phone.held(scene, cast["Carol"], "R", b["note_bench"] + 1, (.02, -.03, -.02), (80, 0, 20))
    show(phone.root, (b["note_bench"] + 1, b["smoke"]))
    sword_windows = {
        "Ninja 1": ((1, b["rewind"]), (b["smoke"], rows[3]["f0"]), (b["wayne_hidden"], rows[10]["f0"]), (b["bow"], b["vanish"])),
        "Ninja 2": ((1, b["rewind"]), (b["smoke"], rows[3]["f0"]), (b["terry_hidden"], rows[10]["f0"])),
        "Ninja 3": ((1, b["rewind"]), (rows[3]["f0"], b["terry_hidden"])),
    }
    for i, who in enumerate(("Ninja 1", "Ninja 2", "Ninja 3"), 1):
        sword = p[f"sword{i}"]
        sword.held(scene, cast[who], "R", 1, (0, -.02, -.15), (0, 80, 0))
        show(sword.root, *sword_windows[who])
    ball = p["football"]
    ball.held(scene, cast["Terry"], "R", b["smoke"], (.04, -.02, -.04), (0, 20, 0))
    show(ball.root, (b["smoke"], b["terry_hidden"]), (b["terry_out"], rows[14]["f0"]))
    chips = p["chips"]
    chips.held(scene, cast["Wayne"], "L", b["terry_hidden"] + 2, (.03, -.02, -.02), (10, 0, 0))
    cl = chips.root.constraints[-1]
    chips.release(scene, cl, b["kick"])
    chips.rest(b["wayne_hidden"], (HEDGE_SPOT[0] + 0.3, HEDGE_SPOT[1], .08))
    show(chips.root, (b["terry_hidden"] + 2, end))


def faces(cast, plan, audio):
    rows, b, end = (plan[k] for k in ("lines", "beats", "end"))
    tone = A.Faces(cast, end)
    expressions = {
        "KC": ((1, b["smoke"], 5, 4), (b["smoke"], rows[10]["f0"], 6, 7), (rows[10]["f0"], end, 2, 3)),
        "Michael": ((rows[6]["f0"], rows[9]["f0"], 6, 7), (rows[9]["f0"], rows[10]["f0"], 5, 4), (b["laugh"], end, 2, 3)),
        "Mir": ((b["rewind"], b["throw"], 4, 3), (b["throw"], rows[10]["f0"], 6, 5), (b["slip_pick"], end, 0, 0)),
        "Carol": ((b["note_bench"], b["smoke"], 6, 7), (b["receipt"], b["embarrassment"], 5, 4), (b["embarrassment"], end, 2, 3)),
        "Brianna": ((b["rewind"], b["note_bench"], 2, 3),),
        "Terry": ((b["smoke"], b["terry_hidden"], 3, 3), (b["terry_out"], rows[14]["f0"], 2, 3)),
        "Wayne": ((rows[4]["f0"], b["wayne_hidden"], 4, 5), (b["wayne_out"], end, 6, 4)),
    }
    for who, keys in expressions.items():
        for a, z, eyes, mouth in keys:
            if z > a:
                tone.expr(who, a, z - 1, eyes=eyes, mouth=mouth)
    for line in rows:
        if not line["vo"]:
            tone.lipsync(line["speaker"], str(audio / line["file"]), line["start"])
    from .acting_ep19 import finalize_stable
    finalize_stable(tone, 2201, blink_until=end - 4)


