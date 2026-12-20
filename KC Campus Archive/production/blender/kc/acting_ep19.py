"""R6 blocking, gestures, hero-prop handling and faces for EP19, She's Going, Gang (Part 1)."""
import math

import bpy
from mathutils import Matrix, Vector

from . import anim as A, props_ep15, rig, walk_ep11 as W
from .acting_ep12 import aim_hand, evaluated, snap
from .acting_ep13 import cast_assets as returning_cast, mark
from .acting_ep15 import bind_world, pose_look, release, swing
from .effects_ep12 import show
from .sets_ep19 import (
    COUCH_SEATS, DOOR_X, DRILL_BENCH, HIDE_POST, LANE_Y, LX, NIA_TABLE, PLATE, PX, TRIP_X, WATCH,
)
from .util import cyl, mat, sphere

SEAT_Z = -.02          # EP15 couch cushion top .558
FLOOR_Z = -.44         # hips just above the rug
CROUCH_Z = -.25
KC_MARK = (LX-1.30, .70)
WAYNE_MARK = (LX-.58, 1.90)
TERRY_MARK = (LX+2.40, 1.00)
ARMREST = Vector((LX-.02, 2.28, .70))
SEATED = {who: (x, 2.40) for who, (x, _) in COUCH_SEATS.items()}
FLOORED = {"Mir": (LX+.30, 1.86), "Michael": (LX+1.52, 1.86)}
WAYNE_TABLE = (PX+1.62, .55)
NIA_SEAT = (NIA_TABLE[0]+.64, NIA_TABLE[1]+.12)
TERRY_BEHIND = (PX+1.55, -.45)
BENCH_SPOT = (DRILL_BENCH[0]+1.20, DRILL_BENCH[1]+.25)
BOTTLE_REST = Vector((DRILL_BENCH[0]+.55, DRILL_BENCH[1]-.02, .555))
BOTTLE_HOLD = Vector((BENCH_SPOT[0]-.62, BENCH_SPOT[1]-.08, .84))
SAUCE_HOLD = Vector((BENCH_SPOT[0]-.62, BENCH_SPOT[1]-.06, 1.36))


def yaw_to(a, b):
    return A.face_toward(a[0], a[1], b[0], b[1])


def cast_assets():
    actors = returning_cast()
    for name in ("Maya", "Dean"):
        unused = actors.pop(name)["Root"]
        for obj in (*unused.children_recursive, unused):
            bpy.data.objects.remove(obj, do_unlink=True)
    actors["Terry"] = rig.build("Terry")
    # Nia (new): sophomore, sleek black ponytail, blue denim jacket over a white top, dark jeans.
    rig.SKIN["Nia"] = rig.srgb("8A5A44")
    rig.CAST["Nia"] = dict(face="mir", hair="lowcut", hair_col=rig.srgb("140F0E"), shirt=rig.srgb("F4F3EF"),
                           jacket=rig.srgb("4F70A0"), jacket_trim=rig.srgb("3B5885"), sleeves="long",
                           pants=rig.srgb("21283A"), pants_kind="denim", pants_len="long",
                           shoes=rig.srgb("F3EFE7"), sole=rig.srgb("D9D3CA"))
    nia = actors["Nia"] = rig.build("Nia", seed=1919)
    head = nia["Head"]
    col = head.users_collection[0]
    hair = mat("Nia sleek black ponytail", rig.srgb("140F0E"), rough=.38)
    tie = mat("Nia denim-blue hair tie", rig.srgb("3E6CB8"), rough=.5)
    sphere("Nia ponytail base", col, 1, (0, .16, .36), hair, head, scale=(.085, .075, .07), segs=14)["actor"] = "Nia"
    tail = cyl("Nia sleek ponytail", col, .062, .36, (0, .235, .20), hair, head, verts=14, r2=.022, rot=(.38, 0, 0))
    tail["actor"] = "Nia"
    cyl("Nia hair tie", col, .052, .03, (0, .19, .335), tie, head, verts=14, rot=(.9, 0, 0))["actor"] = "Nia"
    # Michael's alpha lenses smear in EEVEE at this distance; the frames stay (as in EP16).
    for obj in list(actors["Michael"]["Head"].children):
        if obj.name.startswith("Michael_GlLens"):
            bpy.data.objects.remove(obj, do_unlink=True)
    return actors


def stand(actor, f, xy, yaw, **pose):
    mark(actor, f, xy[0], xy[1], yaw, z=.010, **pose)


def sit(actor, f, xy, yaw, z=SEAT_Z, kind="sit", **extra):
    A.place(actor, f, xy[0], xy[1], yaw, z)
    for part in ("LegR", "LegL"):
        A.key(actor[part], "location", f, (actor[part].location.x, 0, .6), "CONSTANT")
    A.pose(actor, f, kind, interp="CONSTANT", **extra)


def laugh(actor, first, last, *, period=7, lean=(-16, 10), head=(-14, 6), seated=False):
    """Rocking belly laugh: torso and head bounce on a short beat."""
    for i, f in enumerate(range(first, last, period)):
        back = i % 2 == 0
        snap(actor, f, seconds=.12, Torso=(lean[0] if back else lean[1], 0, (-4, 5)[i % 2]),
             Head=(head[0] if back else head[1], (6, -6)[i % 3 == 0], 0))


def shake_head(actor, first, last, period=6, amount=18):
    for i, f in enumerate(range(first, last, period)):
        snap(actor, f, seconds=.1, Head=(4, 0, amount if i % 2 else -amount))


def skin(actor, keys):
    """Key the skin colour (Wayne turning red)."""
    material = bpy.data.materials[f"{actor.name}_Skin"]
    socket = material.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    for f, hexcode, interp in keys:
        socket.default_value = (*rig.srgb(hexcode), 1)
        socket.keyframe_insert("default_value", frame=f)
    for curve in A.fcurves(material.node_tree):
        for point in curve.keyframe_points:
            point.interpolation = "BEZIER"


def hop(actor, first, last, height):
    """Add a jump arc to a baked walk's root height."""
    for curve in A.fcurves(actor["Root"]):
        if curve.data_path == "location" and curve.array_index == 2:
            for point in curve.keyframe_points:
                f = point.co.x
                if first <= f <= last:
                    point.co.y += height*math.sin(math.pi*(f-first)/(last-first))
            curve.update()
    for part, angle in (("LegR", -55), ("LegL", 25)):
        for curve in A.fcurves(actor[part]):
            if curve.data_path == "rotation_euler" and curve.array_index == 0:
                for point in curve.keyframe_points:
                    f = point.co.x
                    if first <= f <= last:
                        point.co.y += math.radians(angle)*math.sin(math.pi*(f-first)/(last-first))
                curve.update()


def lounge(scene, cast, doors, line, b):
    k, m, mi, w, t = (cast[who] for who in ("KC", "Mir", "Michael", "Wayne", "Terry"))
    wayne_front = yaw_to(WAYNE_MARK, (LX-.30, .20))
    wayne_terry = yaw_to(WAYNE_MARK, TERRY_MARK)
    kc_yaw = yaw_to(KC_MARK, (LX+.40, 1.90))
    terry_yaw = yaw_to(TERRY_MARK, WAYNE_MARK)

    # Frame 1: Mir stares at his empty plate, Wayne stands beside the couch with the basket.
    sit(m, 1, SEATED["Mir"], 0, Head=(24, 0, -12), Torso=(8, 0, 0), ArmR=(-48, 18, 3), ArmL=(-40, -20, -3))
    sit(mi, 1, SEATED["Michael"], 0, Head=(6, 0, -22), ArmR=(-42, 20, 3), ArmL=(-42, -20, -3))
    stand(k, 1, KC_MARK, kc_yaw, ArmL=(-8, -6, 0), ArmR=(-10, 6, 0), Head=(4, 0, -6))
    stand(w, 1, WAYNE_MARK, wayne_front, ArmL=(-62, 0, -30), ArmR=(-6, 8, 0), Head=(6, 0, 10))
    aim_hand(scene, m, 16, "R", Vector(PLATE)+Vector((.10, -.10, .06)))
    snap(m, 30, Head=(16, 0, -18))
    pose_look(m, b["basket_reveal"]-3, *WAYNE_MARK, 4)
    snap(m, b["basket_reveal"], ArmR=(-62, 38, -6), ArmL=(-58, -38, 6), Torso=(-6, 0, -10))
    snap(m, line(1, .85), ArmR=(-40, 26, 0), ArmL=(-38, -26, 0))
    pose_look(mi, 20, LX+.42, 2.0, 18)
    pose_look(mi, b["basket_reveal"]+2, *WAYNE_MARK, 2)
    pose_look(k, b["basket_reveal"]+4, *WAYNE_MARK, 2)
    snap(w, b["basket_reveal"], Head=(4, 0, 22))

    # L02: two fistfuls of fries, then Nia's story held up to the room.
    for f in (b["fry_shove"], b["fry_shove"]+19):
        mouth = evaluated(scene, w["Head"], f) @ Vector((0, -.20, .13))
        aim_hand(scene, w, f, "R", mouth+Vector((.05, -.06, -.06)))
        aim_hand(scene, w, f-7, "R", evaluated(scene, w.hand("L"), f-7).translation+Vector((0, 0, .09)))
        snap(w, f+7, ArmR=(-24, 14, 0), Head=(3, 0, 12))
    snap(w, b["phone_out"]-3, ArmR=(-8, 22, 6))
    snap(w, b["phone_show"], ArmR=(-104, 8, -14), Head=(8, 0, 16), Torso=(4, 0, 6))
    snap(w, line(2, .80), ArmR=(-96, 12, -24), Head=(6, 0, 4))
    snap(w, line(2)+148, ArmR=(-30, 14, 0), Head=(4, 0, 10))
    pose_look(k, b["phone_show"]+4, *WAYNE_MARK, 6)
    snap(k, line(2, .78), ArmL=(-14, -26, -3), Torso=(-4, 0, 0))

    # L03: KC calls it, the couch laughs and shakes heads.
    snap(k, line(3)+6, ArmR=(-88, 4, -18), Head=(0, 0, 8), Torso=(3, 0, -4))
    snap(k, line(3, .45), ArmR=(-18, 10, 0))
    laugh(k, line(3, .52), line(3, 1)-2, lean=(-10, 8))
    for who in (m, mi):
        laugh(who, b["laugh_start"], line(3, .7), lean=(-14, 14), head=(-16, 8))
        shake_head(who, line(3, .7), line(3, 1)+6)

    # Terry walks in through the double doors with his phone and textbook.
    route = [(DOOR_X, 5.10), (DOOR_X, 3.70), (DOOR_X-.06, 2.55), TERRY_MARK]
    stand(t, b["terry_enter"]-1, route[0], 180, ArmL=(-4, -16, 0), ArmR=(-22, 12, 0))
    W.animate(t, b["terry_enter"], b["terry_mark"], route, stride=.52, swing=0, carry=("L", "R"),
              first_yaw=180, end_yaw=terry_yaw, lift=.09)
    swing(doors, ((b["door_open"]-1, 0), (b["door_open"]+8, -88), (b["terry_mark"]-12, -88), (b["terry_mark"]+6, 0)))
    for who, delay in ((k, 4), (m, 8), (mi, 6), (w, 10)):
        pose_look(who, b["door_open"]+delay, DOOR_X, 3.4)
    for who, delay in ((k, 0), (m, 5), (mi, 3)):
        pose_look(who, b["terry_mark"]-6+delay, *TERRY_MARK)
    A.turn(w, line(4)+4, line(4)+14, wayne_front, wayne_terry)
    snap(w, line(4)+14, Head=(2, 0, 0))

    # L04: "Sup y'all" nod, phone held out with Nia's contact, Wayne's rage.
    snap(t, line(4)+5, Head=(-10, 0, 0))
    snap(t, line(4)+12, Head=(6, 0, 8))
    snap(t, b["terry_phone"], ArmR=(-98, 12, 18), Head=(10, 0, -8), Torso=(3, 0, 0))
    snap(t, line(4, .86), ArmR=(-34, 16, 6), Head=(2, 0, 0))
    snap(w, line(4, .55), Torso=(-6, 0, 0), Head=(-4, 0, 0))
    snap(w, b["wayne_rage"], Torso=(12, 0, 0), Head=(14, 0, 0), ArmR=(-18, 26, 0))
    # Wayne slams the basket down on the couch arm before he blows up.
    aim_hand(scene, w, b["wayne_rage"]+3, "L", ARMREST+Vector((0, 0, .05)))
    snap(w, b["wayne_rage"]+3, Torso=(20, 0, 14))
    snap(w, b["wayne_rage"]+12, ArmL=(-14, -18, 0), Torso=(10, 0, 0))

    # L05/L06: Mir points at the phone and loses it; Michael slaps his knee; Wayne turns red.
    phone_at = evaluated(scene, w.hand("R"), b["mir_point"]).translation
    aim_hand(scene, m, b["mir_point"], "R", phone_at)
    pose_look(m, b["mir_point"]-3, *WAYNE_MARK, 6)
    laugh(m, b["mir_point"]+8, line(6, 1), lean=(-18, 18))
    snap(m, line(5, .9), ArmR=(-30, 20, 0))
    laugh(k, line(5)+10, line(7)+4, lean=(-12, 10))
    for f in (b["knee_slap"], b["knee_slap"]+13, b["knee_slap"]+26):
        snap(mi, f-4, ArmR=(-70, 16, 0), Torso=(-14, 0, 0), Head=(-18, 0, 0))
        snap(mi, f, ArmR=(-22, 8, 0), Torso=(22, 0, 0), Head=(12, 0, 0))
    snap(w, line(6, .5), Head=(16, 0, -6), ArmR=(-20, 30, 0), ArmL=(-20, -30, 0))
    skin(w, ((b["wayne_red"]-1, "8D5B4C", "BEZIER"), (b["wayne_red"]+12, "A9493B", "BEZIER"),
             (line(8, 1), "A9493B", "BEZIER"), (line(9, .25), "8D5B4C", "BEZIER")))

    # L07: all three collapse onto the lounge floor howling.
    c = b["collapse"]
    snap(k, c-6, ArmR=(-150, 20, 0), ArmL=(-150, -20, 0), Head=(-25, 0, 0))
    root = k["Root"]
    A.key(root, "location", c, (*KC_MARK, .010), "BEZIER")
    A.key(root, "rotation_euler", c, (0, 0, math.radians(kc_yaw)), "BEZIER")
    A.key(root, "location", c+9, (*KC_MARK, .16), "CONSTANT")
    A.key(root, "rotation_euler", c+9, (math.radians(-90), 0, math.radians(kc_yaw)), "CONSTANT")
    for who in (m, mi):
        name = who.name
        r = who["Root"]
        A.key(r, "location", c+2, (*SEATED[name], SEAT_Z), "BEZIER")
        A.key(r, "location", c+10, (*FLOORED[name], FLOOR_Z), "CONSTANT")
        A.pose(who, c+10, "floor_sit", interp="CONSTANT", Torso=(-20, 0, 0), Head=(-24, 0, 0),
               ArmR=(-120, 30, 0), ArmL=(-120, -30, 0))
    # Howling: kicking legs, flailing arms, rocking on the rug.
    for i, f in enumerate(range(c+12, line(9)+2, 6)):
        up = i % 2 == 0
        snap(k, f, seconds=.12, LegR=(-40 if up else -10, 0, 0), LegL=(-12 if up else -44, 0, 0),
             ArmR=(-160 if up else -120, 30, 0), ArmL=(-120 if up else -165, -30, 0), Head=(-10, 0, 14 if up else -14))
        snap(m, f+2, seconds=.12, Torso=(-26 if up else 28, 0, 6 if up else -6), Head=(-24 if up else 10, 0, 0),
             ArmR=(-140 if up else -20, 24, 0), ArmL=(-30 if up else -150, -24, 0))
        snap(mi, f+4, seconds=.12, Torso=(30 if up else -22, 0, -6 if up else 6), Head=(16 if up else -22, 0, 0),
             ArmR=(-24 if up else -130, 28, 0), ArmL=(-135 if up else -30, -28, 0))

    # L08: Wayne pockets the phone and crosses his arms.
    snap(w, b["arms_cross"]-8, ArmR=(-8, 26, 0))
    snap(w, b["arms_cross"], ArmR=(-80, 0, 52), ArmL=(-72, 0, -52), Torso=(-6, 0, 0), Head=(-8, 0, -6))
    shake_head(w, line(8, .2), line(8, .6), period=7, amount=14)
    snap(w, line(8, .62), Head=(-6, 0, 0))

    # L09: KC sits up, Terry is genuinely confused, Wayne's eye twitches.
    backward = Vector((-math.sin(math.radians(kc_yaw)), math.cos(math.radians(kc_yaw))))
    hips = Vector(KC_MARK)+backward*.62
    A.key(root, "location", line(9)-2, (*KC_MARK, .16), "BEZIER")
    A.key(root, "rotation_euler", line(9)-2, (math.radians(-90), 0, math.radians(kc_yaw)), "BEZIER")
    A.key(root, "location", line(9)+8, (hips.x, hips.y, FLOOR_Z), "CONSTANT")
    A.key(root, "rotation_euler", line(9)+8, (0, 0, math.radians(kc_yaw)), "CONSTANT")
    A.pose(k, line(9)+8, "floor_sit", interp="CONSTANT", Head=(-6, 0, 20))
    for who, xy in ((m, FLOORED["Mir"]), (mi, FLOORED["Michael"])):
        snap(who, line(9)+6+(3 if who is mi else 0), Torso=(-8, 0, 0), ArmR=(-15, 30, 0), ArmL=(-15, -30, 0), Head=(-4, 0, 0))
        pose_look(who, line(9)+12, *TERRY_MARK, -6)
    pose_look(k, line(9)+14, *TERRY_MARK, -10)
    snap(t, line(9)+4, Head=(4, 0, 14), Torso=(0, 0, 0))
    snap(t, line(9, .30), ArmR=(-58, 30, 8), Head=(6, 0, 16))
    snap(t, line(9, .62), ArmR=(-28, 18, 0), Head=(8, 0, 4))
    snap(t, line(9, .80), ArmR=(-62, 34, 4), Head=(10, 0, 18))
    snap(w, line(9)+6, ArmR=(-80, 0, 52), ArmL=(-72, 0, -52), Head=(10, 0, 0))

    # L10: Wayne jabs at his own chest, then points at Terry; Terry shrugs.
    snap(w, b["chest_point"]-5, ArmL=(-12, -20, 0), ArmR=(-24, 10, 0), Torso=(0, 0, 0))
    for f in (b["chest_point"], b["chest_point"]+11, b["chest_point"]+22):
        snap(w, f-4, ArmR=(-62, 0, 40), Torso=(-4, 0, 0))
        snap(w, f, ArmR=(-48, 0, 60), Torso=(-12, 0, 0), Head=(-10, 0, 0))
    aim_hand(scene, w, line(10, .62), "R", evaluated(scene, t["Head"], line(10, .62)).translation)
    snap(w, line(10, .62)+1, Torso=(14, 0, 0), Head=(8, 0, 0))
    snap(t, b["shrug"], ArmR=(-38, 42, 0), Head=(0, 0, 12), Torso=(-4, 0, 0))
    snap(t, b["shrug"]+16, ArmR=(-18, 14, 0), Head=(2, 0, 0))
    snap(w, line(10, 1), ArmR=(-80, 0, 52), ArmL=(-72, 0, -52))

    # L11: "Whatever you say, Wilt" — Terry opens the textbook and strolls out reading.
    snap(t, line(11)+6, ArmR=(-50, 26, 18), Head=(4, 0, 22))
    snap(t, line(11, .35), ArmR=(-18, 12, 0), Head=(4, 0, 6))
    snap(t, b["book_open"]-6, ArmL=(-40, -10, 22), ArmR=(-24, 8, 0))
    snap(t, b["book_open"], ArmL=(-62, -4, 26), ArmR=(-62, 4, -26), Head=(26, 0, 0), Torso=(6, 0, 0))
    out = [TERRY_MARK, (DOOR_X-.05, 2.30), (DOOR_X, 3.23), (DOOR_X, 5.10)]
    W.animate(t, b["terry_exit"], b["terry_clear"], out, stride=.46, swing=0, carry=("L", "R"),
              first_yaw=terry_yaw, end_yaw=180, lift=.08)
    # Doors open just ahead of him and close once he is clear.
    lengths = [(Vector(c)-Vector(a)).length for a, c in zip(out, out[1:])]
    reach = b["terry_exit"] + round((b["terry_clear"]-b["terry_exit"])*(lengths[0]+lengths[1]*.6)/sum(lengths))
    swing(doors, ((reach-12, 0), (reach-3, 90), (b["terry_clear"]-4, 90), (b["terry_clear"]+8, 0)))
    for who in (k, m, mi):
        pose_look(who, b["terry_exit"]+20, DOOR_X, 2.6, -4)
    A.turn(w, b["terry_exit"]+10, b["terry_exit"]+24, wayne_terry, yaw_to(WAYNE_MARK, (DOOR_X, 3.0)))
    return dict(kc_yaw=kc_yaw, wayne_front=wayne_front, wayne_terry=wayne_terry, terry_yaw=terry_yaw,
                door_reach=reach)


def quad(scene, cast, line, b):
    w, t = cast["Wayne"], cast["Terry"]
    # Gag 1: Terry's drill run, Wayne's trip attempt, and the hedge faceplant.
    start, finish = (-3.5, LANE_Y), (8.2, LANE_Y)
    stand(t, b["montage"], start, -90, ArmR=(-40, 10, -10))
    route_len = finish[0]-start[0]
    frac = (TRIP_X-start[0])/route_len
    t_hop = frac*.81+.095
    run_end = b["drill_run"]+round((b["terry_hop"]+4-b["drill_run"])/t_hop)
    W.animate(t, b["drill_run"], run_end, [start, finish], stride=.95, swing=34, carry=("R",), lift=.18,
              first_yaw=-90, end_yaw=-90)
    hop(t, b["terry_hop"]-2, b["terry_hop"]+10, .34)
    crouch = dict(LegR=(-70, 6, 0), LegL=(-70, -6, 0), Torso=(30, 0, 0), ArmR=(-40, 10, 0), ArmL=(-40, -10, 0), Head=(-22, 0, 30))
    mark(w, b["montage"], TRIP_X, -.30, 0, z=CROUCH_Z, **crouch)
    snap(w, b["leg_out"]-8, Head=(-18, 0, 50))
    snap(w, b["leg_out"], LegR=(-92, 0, 0), Torso=(18, 0, 0), Head=(-12, 0, 40), ArmR=(-20, 40, 0))
    snap(w, b["terry_hop"]+6, Head=(-8, 0, -40))
    snap(w, b["overbalance"], Torso=(46, 0, 8), ArmR=(-120, 40, 0), ArmL=(-110, -40, 0), Head=(-20, 0, 0))
    root = w["Root"]
    A.key(root, "location", b["overbalance"]+2, (TRIP_X, -.30, CROUCH_Z), "BEZIER")
    A.key(root, "rotation_euler", b["overbalance"]+2, (0, 0, 0), "BEZIER")
    A.key(root, "location", b["overbalance"]+6, (TRIP_X+.04, -.75, .02), "BEZIER")
    A.key(root, "rotation_euler", b["overbalance"]+6, (math.radians(22), 0, 0), "BEZIER")
    A.key(root, "location", b["hedge_crash"], (TRIP_X+.12, -1.25, .02), "CONSTANT")
    A.key(root, "rotation_euler", b["hedge_crash"], (math.radians(62), 0, math.radians(4)), "CONSTANT")
    A.pose(w, b["hedge_crash"], interp="CONSTANT", LegR=(60, 0, 0), LegL=(36, 0, 0), Torso=(10, 0, 0),
           ArmR=(-170, 20, 0), ArmL=(-170, -20, 0))
    for i, f in enumerate(range(b["hedge_crash"]+8, b["sauce_scene"], 6)):
        snap(w, f, seconds=.1, LegR=(70 if i % 2 else 44, 0, 0), LegL=(30 if i % 2 else 62, 0, 0))

    # Gag 2: hot sauce in Terry's bottle, a football whizzes by, Wayne chugs it himself.
    hunched = dict(Torso=(9, 0, 0), Head=(28, 0, 0), ArmL=(-64, -6, 16), ArmR=(-100, 8, -22))
    stand(w, b["sauce_scene"], BENCH_SPOT, -90, **hunched)
    aim_hand(scene, w, b["sauce_scene"], "L", BOTTLE_HOLD+Vector((0, 0, .08)))
    aim_hand(scene, w, b["sauce_scene"], "R", SAUCE_HOLD+Vector((0, .05, -.04)))
    for f in (b["squirt1"], b["squirt2"], b["squirt3"]):
        snap(w, f-3, seconds=.08, Head=(30, 0, 0), Torso=(11, 0, 0))
        snap(w, f, seconds=.08, Head=(26, 0, 4), Torso=(8, 0, 0))
    snap(w, b["startle"], seconds=.1, Torso=(-14, 0, 0), Head=(-10, 0, 40), ArmR=(-150, 40, 0), ArmL=(-80, -10, 10))
    stand_xy = Vector(BENCH_SPOT)
    mouth = evaluated(scene, w["Head"], b["chug"]) @ Vector((0, -.21, .12))
    aim_hand(scene, w, b["chug"], "L", mouth+Vector((-.02, -.08, .08)))
    snap(w, b["chug"], Head=(-36, 0, 0), Torso=(-10, 0, 0), ArmR=(-30, 20, 0))
    snap(w, b["chug_end"], ArmL=(-40, -10, 10), Head=(6, 0, 0), Torso=(8, 0, 0))
    snap(w, b["spicy"], Torso=(-16, 0, 0), Head=(-20, 0, 0), ArmL=(-30, -30, 0), ArmR=(-30, 30, 0))
    for i, f in enumerate(range(b["fan_mouth"], b["montage_end"]-2, 4)):
        snap(w, f, seconds=.07, ArmR=(-118 if i % 2 else -96, -10, 30 if i % 2 else 10))
    for i, f in enumerate(range(b["fan_mouth"]+2, b["montage_end"]-4, 8)):
        A.key(root, "location", f, (*stand_xy, .010), "BEZIER")
        A.key(root, "location", f+4, (*stand_xy, .16), "BEZIER")
    A.key(root, "location", b["montage_end"]-2, (*stand_xy, .010), "CONSTANT")
    skin(w, ((b["spicy"]-2, "8D5B4C", "BEZIER"), (b["spicy"]+6, "B23A2A", "BEZIER"),
             (b["montage_end"]-1, "B23A2A", "BEZIER"), (b["montage_end"], "8D5B4C", "BEZIER")))
    return dict(run_end=run_end)


def patio(scene, cast, line, b):
    k, m, mi, w, t, n = (cast[who] for who in ("KC", "Mir", "Michael", "Wayne", "Terry", "Nia"))
    look = NIA_TABLE
    stand(k, line(13), WATCH["KC"], yaw_to(WATCH["KC"], look), ArmR=(-80, 0, 52), ArmL=(-72, 0, -52))
    stand(mi, line(13), WATCH["Michael"], yaw_to(WATCH["Michael"], look), ArmR=(-20, 12, 0), ArmL=(-40, -18, 14), Head=(4, 0, 0))
    hide_dir = (Vector(look)-Vector(HIDE_POST)).normalized()
    mir_xy = Vector(HIDE_POST)-hide_dir*.36
    stand(m, line(13), mir_xy, yaw_to(mir_xy, look), Torso=(4, 0, 16), Head=(0, 0, -22), ArmL=(-60, -10, 30), ArmR=(-12, 10, 0))
    for i, f in enumerate(range(line(13)+20, line(14), 26)):
        snap(m, f, Torso=(4, 0, 18 if i % 2 else 10), Head=(4, 0, -26 if i % 2 else -10))
    snap(k, line(13, .3), Head=(4, 0, -14))
    snap(k, line(13, .55), ArmR=(-78, 6, -14), ArmL=(-14, -8, 0), Head=(6, 0, 10))
    snap(k, line(13, .85), ArmR=(-80, 0, 52), ArmL=(-72, 0, -52))
    snap(mi, line(13, .6), Head=(10, 0, -10), ArmR=(-8, 8, 0))

    w_start = (PX-2.30, -.55)
    stand(w, line(13), w_start, yaw_to(w_start, look), ArmL=(-14, -10, 0), ArmR=(-14, 10, 0))
    nia_yaw = yaw_to(NIA_SEAT, NIA_TABLE)
    face_nia = yaw_to(WAYNE_TABLE, NIA_SEAT)
    arrive = b["arrive"]-30
    W.animate(w, b["march"], arrive, [w_start, (PX-.4, -.15), WAYNE_TABLE], stride=.66, swing=30,
              lift=.11, first_yaw=yaw_to(w_start, look), end_yaw=face_nia)
    sit(n, line(13), NIA_SEAT, nia_yaw, z=-.075, ArmR=(-52, 18, 6), ArmL=(-50, -18, -6), Head=(6, 0, -10))
    snap(n, line(13, .4), Head=(4, 0, 12))
    pose_look(n, arrive-4, *WAYNE_TABLE, -6)

    # L14: Wayne leans in with a hand by his mouth; Nia's eyes go wide.
    snap(w, b["lean_in"], Torso=(22, 0, 4), Head=(8, 0, -6), ArmL=(-16, -10, 0))
    whisper_at = evaluated(scene, w["Head"], b["lean_in"]+2) @ Vector((-.16, -.17, .10))
    aim_hand(scene, w, b["lean_in"]+2, "R", whisper_at)
    for f in range(b["whisper"], line(14, .9), 18):
        snap(w, f, seconds=.12, Head=(10, 0, -10 if (f//18) % 2 else -2))
    snap(n, b["nia_shock"], Torso=(-10, 0, 0), Head=(-8, 0, 0), ArmR=(-70, 24, 10))
    snap(n, b["nia_shock"]+20, ArmR=(-56, 20, 6), Head=(-4, 0, 4))

    # Terry has been standing right behind Wayne with the bouquet.
    # Kendal: hold longer and play it as betrayal. He arrived hopeful with the bouquet held out;
    # his face falls, the flowers sag, he asks quietly, then looks down and lets them drop.
    stand(t, b["silence"], TERRY_BEHIND, yaw_to(TERRY_BEHIND, WAYNE_TABLE), ArmR=(-58, 8, -14), ArmL=(-8, -8, 0),
          Head=(2, 0, 0))
    snap(t, b["terry_hurt"], seconds=.3, Head=(10, 0, 0), Torso=(4, 0, 0))
    snap(t, b["bouquet_sag"], seconds=.6, ArmR=(-40, 8, -8), Head=(12, 0, 2))
    snap(t, line(15)+4, seconds=.25, Head=(3, 0, -4), Torso=(2, 0, 0))
    snap(t, line(15, .6), seconds=.3, Head=(7, 0, -7), ArmL=(-14, -10, 6))
    snap(t, b["terry_look_down"], seconds=.45, Head=(22, 0, 0), Torso=(8, 0, 0), ArmR=(-14, 6, 0))
    snap(t, b["terry_exhale"], seconds=.5, Torso=(11, 0, 0), Head=(25, 0, -6), ArmL=(-6, -8, 0))
    # Wayne stiffens the moment he hears Terry's voice, then turns.
    snap(w, line(15)+3, seconds=.12, Torso=(2, 0, 0), Head=(-6, 0, 18), ArmR=(-20, 20, 0))
    pose_look(n, b["reveal"]+6, *TERRY_BEHIND, -4)
    turn_end = b["wayne_turn"]+6
    A.turn(w, b["wayne_turn"], turn_end, face_nia, yaw_to(WAYNE_TABLE, TERRY_BEHIND)-360)
    snap(w, turn_end, seconds=.2, Torso=(-14, 0, 0), Head=(-8, 0, 0), ArmR=(-28, 48, 0), ArmL=(-28, -48, 0))
    return dict(nia_yaw=nia_yaw, face_nia=face_nia)


def props(scene, cast, p, line, b, info):
    k, m, w, t, n = (cast[who] for who in ("KC", "Mir", "Wayne", "Terry", "Nia"))
    montage, patio_start, end = b["montage"], line(13), b["black"]+4
    plate = p["plate"]
    plate.at(1, PLATE)
    # It slides off Mir's lap when he collapses and lands on the rug.
    c = b["collapse"]
    plate.at(c+1, PLATE)
    plate.at(c+5, (PLATE[0]+.10, PLATE[1]-.45, .40), (math.radians(28), 0, math.radians(12)), "BEZIER")
    plate.at(c+9, (PLATE[0]+.18, PLATE[1]-.78, .012), (0, 0, math.radians(20)))
    A.set_interp(plate.root, "location", c+1, "BEZIER")
    A.set_interp(plate.root, "rotation_euler", c+1, "BEZIER")
    show(plate.root, (1, montage))
    # The basket stays in Wayne's left hand until he slams it on the couch arm.
    fries = p["fries"]
    drop = b["wayne_rage"]+4
    fries.hand(w, "L", 1, drop, offset=(0, -.10, 0), rotation=(64, 0, 0))
    release(fries, scene, drop)
    fries.at(drop+3, ARMREST, (0, 0, math.radians(18)), "BEZIER")
    A.set_interp(fries.root, "location", drop, "BEZIER")
    A.set_interp(fries.root, "rotation_euler", drop, "BEZIER")
    show(fries.root, (1, montage))
    phone = p["wayne_phone"]
    phone.hand(w, "R", b["phone_out"], b["arms_cross"]-6, offset=(0, -.05, -.08), rotation=(90, 0, 0))
    show(phone.root, (b["phone_out"], b["arms_cross"]-6))
    tphone = p["terry_phone"]
    tphone.hand(t, "R", b["terry_enter"]-1, b["book_open"]-8, offset=(0, -.05, -.08), rotation=(90, 0, 0))
    show(tphone.root, (b["terry_enter"]-1, b["book_open"]-8))
    book, open_book = p["book"], p["book_open"]
    book.attach(t["ArmL"], b["terry_enter"]-1, b["book_open"], offset=(-.19, .02, -.30), rotation=(0, 0, 90),
                name="Tucked under Terry's left arm")
    show(book.root, (b["terry_enter"]-1, b["book_open"]))
    open_book.hand(t, "L", b["book_open"], None, offset=(.13, -.10, -.05), rotation=(70, 0, -26))
    show(open_book.root, (b["book_open"], montage))
    ball = p["football"]
    ball.hand(t, "R", montage, b["montage"]+104, offset=(0, -.06, -.07), rotation=(90, 0, 20))
    ball.at(b["football_pass"]-8, (-13.5, -1.45, 1.95), (0, math.radians(90), 0), "LINEAR")
    ball.at(b["football_pass"]+12, (3.0, -3.25, 1.62), (math.radians(720), math.radians(90), 0), "LINEAR")
    show(ball.root, (montage, b["sauce_scene"]), (b["football_pass"]-8, b["football_pass"]+12))
    water, sauce = p["water"], p["sauce"]
    water.at(montage, BOTTLE_REST)
    bind_world(water, scene, w.hand("L"), b["sauce_scene"], None, Matrix.Translation(BOTTLE_HOLD),
               "Terry's bottle in Wayne's left hand")
    show(water.root, (b["sauce_scene"], b["montage_end"]))
    bind_world(sauce, scene, w.hand("R"), b["sauce_scene"], b["startle"],
               Matrix.LocRotScale(SAUCE_HOLD, Matrix.Rotation(math.pi, 4, "X").to_quaternion(), None),
               "Hot sauce upside down in Wayne's right hand")
    release(sauce, scene, b["startle"])
    fall = evaluated(scene, sauce.root, b["startle"]).translation
    sauce.at(b["startle"]+12, (fall.x+.45, fall.y-.25, .03), (math.radians(90), 0, math.radians(40)), "BEZIER")
    A.set_interp(sauce.root, "location", b["startle"], "BEZIER")
    show(sauce.root, (b["sauce_scene"], b["montage_end"]))
    drop_obj = next(c for c in sauce.root.children if c.name.startswith("Hot sauce squirt drop"))
    for f in (b["squirt1"], b["squirt2"], b["squirt3"]):
        if f == b["squirt1"]:
            A.hide(drop_obj, 1, True)
        A.hide(drop_obj, f, False)
        A.key(drop_obj, "location", f, (0, 0, .23), "LINEAR")
        A.key(drop_obj, "location", f+3, (0, 0, .34), "CONSTANT")
        A.hide(drop_obj, f+4, True)
    flowers = p["flowers"]
    flowers.hand(t, "R", b["silence"], None, offset=(0, -.04, -.04), rotation=(58, 0, 0))
    show(flowers.root, (b["silence"], end))
    cup = p["latte"]
    cup.location = (NIA_TABLE[0]+.28, NIA_TABLE[1]+.06, .785)
    show(cup, (patio_start, end))


# The first delivered cut ended at frame 2188. Keeping the blink draws on that length keeps every
# frame before the revised ending identical, so only the new ending needs rendering again.
BLINK_UNTIL = 2188


def finalize_stable(tone, seed, blink_until):
    import random
    rnd = random.Random(seed)
    for who, actor in tone.a.items():
        eyes = list(tone.eyes[who])
        f = rnd.randint(20, 80)
        while f < blink_until - 4:
            if f+3 < len(eyes) and eyes[f] in (0, 3, 4, 7) and eyes[f+3] == eyes[f]:
                for k in range(f, f+3):
                    eyes[k] = 1
            f += rnd.randint(70, 130)
        mouth = [tone.talk[who][i] if tone.talk[who][i] else tone.mouth[who][i] for i in range(len(eyes))]
        for matkey, arr in (("EyesMat", eyes), ("MouthMat", mouth)):
            node = actor[matkey].node_tree.nodes["Idx"]
            last = None
            for fr in range(1, tone.n+1):
                if arr[fr] != last:
                    node.outputs[0].default_value = arr[fr]
                    node.outputs[0].keyframe_insert("default_value", frame=fr)
                    last = arr[fr]
            for fc in A.fcurves(actor[matkey].node_tree):
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


def faces(cast, plan, audio):
    b, rows, end = (plan[key] for key in ("beats", "lines", "end"))
    line15_start = rows[14]["f0"]
    tone = A.Faces(cast, end)
    start = lambda n: rows[n-1]["f0"]
    stop = lambda n: rows[n-1]["f1"]

    def expr(who, first, until, eyes, mouth=0):
        tone.expr(who, first, until-1, eyes=eyes, mouth=mouth)

    expr("Mir", 1, start(3), 4, 4)
    expr("Mir", b["laugh_start"], stop(3)+6, 2, 3)
    expr("Mir", b["mir_point"]-4, start(9), 2, 3)
    expr("Mir", start(9), b["montage"], 2, 0)
    expr("Mir", start(13), b["silence"], 3, 6)
    expr("Michael", 1, b["laugh_start"], 0, 0)
    expr("Michael", b["laugh_start"], stop(3)+6, 2, 3)
    expr("Michael", start(5)+10, start(9), 2, 3)
    expr("Michael", start(9), b["montage"], 2, 0)
    expr("Michael", start(13), b["silence"], 6, 4)
    expr("KC", 1, start(3), 6, 7)
    expr("KC", start(3), stop(3)+8, 2, 3)
    expr("KC", start(5)+8, start(9), 2, 3)
    expr("KC", start(9), b["montage"], 2, 0)
    expr("KC", start(13), b["silence"], 6, 4)
    expr("Wayne", 1, start(2), 6, 7)
    expr("Wayne", start(2), start(4), 6, 8)
    expr("Wayne", start(4), start(4)+80, 0, 0)
    expr("Wayne", start(4)+80, b["wayne_rage"], 5, 5)
    expr("Wayne", b["wayne_rage"], b["montage"], 4, 4)
    expr("Wayne", b["montage"], b["overbalance"], 6, 8)
    expr("Wayne", b["overbalance"], b["sauce_scene"], 5, 5)
    expr("Wayne", b["sauce_scene"], b["startle"], 6, 8)
    expr("Wayne", b["startle"], b["chug"], 5, 5)
    expr("Wayne", b["chug"], b["spicy"], 1, 7)
    expr("Wayne", b["spicy"], b["montage_end"], 5, 5)
    expr("Wayne", start(13), b["lean_in"], 4, 7)
    expr("Wayne", b["lean_in"], line15_start+3, 6, 8)
    expr("Wayne", line15_start+3, b["wayne_turn"], 5, 4)
    expr("Wayne", b["wayne_turn"], end, 5, 5)
    for i, f in enumerate(range(b["twitch"], b["twitch"]+26, 3)):
        expr("Wayne", f, f+2, (1, 4)[i % 2], 4)
    expr("Terry", b["terry_enter"], start(9), 6, 0)
    expr("Terry", start(9), start(10), 3, 0)
    expr("Terry", start(10), b["montage"], 6, 8)
    expr("Terry", b["montage"], b["sauce_scene"], 2, 3)
    expr("Terry", b["silence"], b["terry_hurt"], 0, 0)
    expr("Terry", b["terry_hurt"], end, 3, 4)
    for blink in (b["bouquet_sag"]+6, b["terry_exhale"]+4, b["terry_exhale"]+30):
        expr("Terry", blink, blink+3, 1, 4)
    expr("Nia", start(13), b["nia_shock"], 2, 0)
    expr("Nia", b["nia_shock"], b["silence"], 5, 5)
    expr("Nia", b["silence"], end, 5, 4)
    for row in rows:
        if not row["vo"]:
            tone.lipsync(row["speaker"], str(audio/row["file"]), row["start"])
    # A hurt read: Terry's talking mouths on L15 use the wavy and small round shapes, not grins.
    for fr in range(rows[14]["f0"], rows[14]["f1"]+1):
        state = tone.talk["Terry"][fr]
        if state:
            tone.talk["Terry"][fr] = {1: 6, 2: 5}.get(state, state)
    finalize_stable(tone, 1901, blink_until=BLINK_UNTIL)
    mir_sweat = props_ep15.sweat(cast["Mir"])
    show(mir_sweat, (start(13)+10, b["silence"]))


def blocking(scene, cast, sets, line, b):
    info = {}
    info.update(lounge(scene, cast, sets["lounge_doors"], line, b))
    info.update(quad(scene, cast, line, b))
    info.update(patio(scene, cast, line, b))
    montage, patio_start, end = b["montage"], line(13), b["black"]+4
    visibility = {
        "KC": ((1, montage), (patio_start, b["lean_in"])),
        "Mir": ((1, montage), (patio_start, b["lean_in"])),
        "Michael": ((1, montage), (patio_start, b["lean_in"])),
        "Wayne": ((1, end),),
        "Terry": ((b["terry_enter"]-1, b["terry_clear"]+2), (montage, b["sauce_scene"]), (b["silence"], end)),
        "Nia": ((patio_start, end),),
    }
    for name, windows in visibility.items():
        show(cast[name]["Root"], *windows)
    return visibility, info
