"""R6 blocking, gestures, hero-prop handling and faces for EP20, She's Going, Gang (Part 2)."""
import math

import bpy
from mathutils import Matrix, Vector

from . import anim as A, rig, walk_ep11 as W
from .acting_ep12 import aim_hand, evaluated, snap
from .acting_ep13 import cast_assets as returning_cast, mark
from .acting_ep15 import bind_world, pose_look, release
from .acting_ep19 import finalize_stable, laugh, shake_head, sit, stand
from .effects_ep12 import show
from .effects_ep20 import EMITTER_REST
from .sets_ep20 import CAFE_DOOR, LX, NIA_TABLE, PX

CROUCH_Z = -.25
CROUCH = dict(LegR=(-70, 6, 0), LegL=(-70, -6, 0), Torso=(30, 0, 0), ArmR=(-40, 10, 0), ArmL=(-40, -10, 0), Head=(-18, 0, 0))
# Patio marks (Part 1 ended with Wayne at his table, Terry right behind him, Nia seated).
WAYNE_TABLE = (PX+1.62, .40)
NIA_SEAT = (NIA_TABLE[0]+.64, NIA_TABLE[1]+.12)
TERRY_BEHIND = (PX+1.55, -.55)
TERRY_NIA = (PX+2.62, .85)
NIA_UP = (PX+2.02, 1.30)
TERRY_HOOK = (PX+2.85, 1.20)
CUP_REST = (PX+1.44, .99, .785)
COUPLE_WATCH = {"Terry": (PX+.72, 2.50), "Nia": (PX+1.62, 2.75)}
# The trio's hedge hideout, their marks in L09-L10 and their arc around Wayne at the vent.
HEDGE_HIDE = {"KC": (PX-2.85, -3.45), "Mir": (PX-3.65, -3.52), "Michael": (PX-4.45, -3.45)}
TRIO_MARK = {"KC": (PX+.05, -1.25), "Mir": (PX-1.30, -1.95), "Michael": (PX-2.05, -1.05)}
TRIO_ARC = {"KC": (PX+.15, -2.25), "Mir": (PX-1.55, -2.25), "Michael": (PX-2.05, -1.40)}
PLANTER_HIDE = {"Mir": (PX-2.70, -1.00), "Michael": (PX-3.60, -.95)}
TRIO_BACK = {"Mir": (PX-1.05, -1.50), "Michael": (PX-1.85, -1.00)}
WAYNE_SNATCH = (PX-1.25, -1.10)
WAYNE_VENT = (PX-.90, -3.40)
WAYNE_BACK = (PX-.75, -1.45)
WAYNE_STOP = (PX-.15, -.85)
KC_BLOCK = (PX+.35, -.20)
KC_SIDE = (PX+1.15, .05)
TERRY_HELP = (PX+.42, -.30)
MRM_STOP = (PX+.95, -1.75)
DEAN_MARK = (PX-1.75, -3.95)
# Lounge (evening): Wayne on Mir's couch seat with the nachos.
WAYNE_COUCH = (LX+.42, 2.40)
MICHAEL_COUCH = (LX+1.40, 2.40)
MIR_LOUNGE = (LX-.55, 1.55)
KC_LOUNGE = (LX+2.35, 1.25)
NACHO_LAP = (LX+.42, 2.06, .735)
SEAT_Z = -.02


def yaw_to(a, b):
    return A.face_toward(a[0], a[1], b[0], b[1])


def cast_assets():
    actors = returning_cast()
    unused = actors.pop("Maya")["Root"]
    for obj in (*unused.children_recursive, unused):
        bpy.data.objects.remove(obj, do_unlink=True)
    actors["Terry"] = rig.build("Terry")
    rig.SKIN["Nia"] = rig.srgb("8A5A44")
    rig.CAST["Nia"] = dict(face="mir", hair="lowcut", hair_col=rig.srgb("140F0E"), shirt=rig.srgb("F4F3EF"),
                           jacket=rig.srgb("4F70A0"), jacket_trim=rig.srgb("3B5885"), sleeves="long",
                           pants=rig.srgb("21283A"), pants_kind="denim", pants_len="long",
                           shoes=rig.srgb("F3EFE7"), sole=rig.srgb("D9D3CA"))
    nia = actors["Nia"] = rig.build("Nia", seed=1919)
    head = nia["Head"]
    col = head.users_collection[0]
    from .util import cyl, mat, sphere
    hair = mat("Nia sleek black ponytail", rig.srgb("140F0E"), rough=.38)
    tie = mat("Nia denim-blue hair tie", rig.srgb("3E6CB8"), rough=.5)
    sphere("Nia ponytail base", col, 1, (0, .16, .36), hair, head, scale=(.085, .075, .07), segs=14)["actor"] = "Nia"
    cyl("Nia sleek ponytail", col, .062, .36, (0, .235, .20), hair, head, verts=14, r2=.022, rot=(.38, 0, 0))["actor"] = "Nia"
    cyl("Nia hair tie", col, .052, .03, (0, .19, .335), tie, head, verts=14, rot=(.9, 0, 0))["actor"] = "Nia"
    actors["MrM"] = rig.build("MrM")
    for obj in list(actors["Michael"]["Head"].children):
        if obj.name.startswith("Michael_GlLens"):
            bpy.data.objects.remove(obj, do_unlink=True)
    return actors


def face(actor, f0, f1, xy):
    """Turn the root toward a point by the shortest way."""
    r = actor["Root"]
    pos = A.cur(r, "location", f0)
    now = math.degrees(A.cur(r, "rotation_euler", f0)[2])
    goal = yaw_to(pos, xy)
    goal = now+((goal-now+180) % 360-180)
    A.turn(actor, f0, f1, now, goal)
    return goal


def walk(actor, f0, f1, route, *, stride=.55, swing=24, carry=(), lift=.09, end_at=None, first=None):
    r = actor["Root"]
    start_yaw = math.degrees(A.cur(r, "rotation_euler", f0-1)[2]) if first is None else first
    end_yaw = None if end_at is None else yaw_to(route[-1], end_at)
    W.animate(actor, f0, f1, route, stride=stride, swing=swing, carry=carry, lift=lift,
              first_yaw=start_yaw, end_yaw=end_yaw)


def lie_back(actor, f0, f1, xy, z=.16):
    r = actor["Root"]
    now = A.cur(r, "rotation_euler", f0)[2]
    A.key(r, "location", f0, (*xy, .010), "BEZIER")
    A.key(r, "rotation_euler", f0, (0, 0, now), "BEZIER")
    A.key(r, "location", f1, (*xy, z), "CONSTANT")
    A.key(r, "rotation_euler", f1, (math.radians(-90), 0, now), "CONSTANT")
    return now


def rise_up(actor, f, xy, yaw, *, frames=8, **pose):
    """Stand up from a seat or a crouch over a few frames instead of popping."""
    r = actor["Root"]
    A.key(r, "location", f-frames, A.cur(r, "location", f-frames), "BEZIER")
    A.key(r, "rotation_euler", f-frames, A.cur(r, "rotation_euler", f-frames), "BEZIER")
    legs = {part: tuple(math.degrees(v) for v in A.cur(actor[part], "rotation_euler", f-frames)) for part in A.PARTS}
    stand(actor, f, xy, yaw, **pose)
    for part, deg in legs.items():
        A.key(actor[part], "rotation_euler", f-frames, A.rad(deg), "BEZIER")


def sit_down(actor, f, xy, yaw, *, z=SEAT_Z, frames=8, **pose):
    r = actor["Root"]
    A.key(r, "location", f-frames, A.cur(r, "location", f-frames), "BEZIER")
    A.key(r, "rotation_euler", f-frames, A.cur(r, "rotation_euler", f-frames), "BEZIER")
    sit(actor, f, xy, yaw, z=z, **pose)
    for part in ("LegR", "LegL"):
        A.key(actor[part], "rotation_euler", f-frames, (0, 0, 0), "BEZIER")


def door(cafe, windows):
    """Slide the glass café door aside (and show the dim interior) for each walk-through."""
    glass, inside = cafe["door"], cafe["inside"]
    home = glass.location.copy()
    A.key(glass, "location", 1, home, "CONSTANT")
    shown = []
    for open_f, close_f in windows:
        A.key(glass, "location", open_f-12, home, "BEZIER")
        A.key(glass, "location", open_f, (home.x+.92, home.y-.06, home.z), "CONSTANT")
        A.key(glass, "location", close_f, (home.x+.92, home.y-.06, home.z), "BEZIER")
        A.key(glass, "location", close_f+12, home, "CONSTANT")
        shown.append((open_f-12, close_f+12))
    show(inside, *shown)


def cold_open(scene, cast, b):
    """Flash-forward: Wayne sprints screaming, KC cuts across with the textbook, Terry and Nia stare up at
    the charging Golem. Freeze, then everything slides back on the rewind."""
    k, w, t, n = (cast[who] for who in ("KC", "Wayne", "Terry", "Nia"))
    freeze, rew0, rew1 = b["cold_freeze"], b["cold_freeze"]+9, b["rewind"]-2
    w_route = [(PX-1.90, -2.40), (PX-.90, -1.75), (PX+.60, -.75), (PX+1.45, -.40)]
    stand(w, 1, w_route[0], yaw_to(w_route[0], w_route[1]))
    W.animate(w, 2, freeze, w_route, stride=.82, swing=36, lift=.17, first_yaw=yaw_to(w_route[0], w_route[1]))
    for i, f in enumerate(range(4, freeze, 6)):
        snap(w, f, seconds=.1, ArmR=(-160 if i % 2 else -120, 30, 0), ArmL=(-120 if i % 2 else -165, -30, 0),
             Head=(-12, 0, 40 if i % 3 else 30))
    k_route = [(PX+3.30, -1.50), (PX+2.60, -1.05), (PX+2.05, -.80)]
    stand(k, 1, k_route[0], yaw_to(k_route[0], k_route[1]))
    W.animate(k, 30, freeze, k_route, stride=.78, swing=30, lift=.15, carry=("L",),
              first_yaw=yaw_to(k_route[0], k_route[1]))
    snap(k, 34, ArmL=(-150, -10, 0), Head=(-6, 0, 0))
    golem_at = (PX-.85, -3.6)
    for who, xy in (("Terry", COUPLE_WATCH["Terry"]), ("Nia", COUPLE_WATCH["Nia"])):
        stand(cast[who], 1, xy, yaw_to(xy, golem_at), Head=(-14, 0, 0), Torso=(-6, 0, 0))
    snap(n, 20, ArmR=(-125, 40, 30), ArmL=(-60, -10, 0), Head=(-16, 0, 0))
    snap(t, 26, ArmR=(-40, 50, 0), ArmL=(-50, -40, 0), Torso=(-10, 0, 0), Head=(-16, 0, 0))
    # Freeze: hold the last pose, then slide back along the paths for the rewind.
    for actor, home in ((w, w_route[0]), (k, k_route[0])):
        r = actor["Root"]
        p = A.cur(r, "location", freeze)
        A.key(r, "location", freeze, p, "CONSTANT")
        A.key(r, "location", rew0, p, "LINEAR")
        A.key(r, "location", rew1, (*home, .010), "CONSTANT")


def patio_pickup(scene, cast, cafe, line, b):
    """L02-L08: the hurt pickup, the stolen macchiato, Terry's comeback and the couple walking inside."""
    w, t, n = cast["Wayne"], cast["Terry"], cast["Nia"]
    s = b["rewind"]
    wayne_terry = yaw_to(WAYNE_TABLE, TERRY_BEHIND)
    nia_yaw = yaw_to(NIA_SEAT, NIA_TABLE)
    stand(w, s, WAYNE_TABLE, wayne_terry, ArmR=(-44, 10, -22), ArmL=(-18, -20, 0), Torso=(-6, 0, 0), Head=(-4, 0, 0))
    stand(t, s, TERRY_BEHIND, yaw_to(TERRY_BEHIND, WAYNE_TABLE), ArmR=(-40, 8, -8), ArmL=(-8, -8, 0),
          Head=(16, 0, 2), Torso=(8, 0, 0))
    sit(n, s, NIA_SEAT, nia_yaw, z=-.075, ArmR=(-52, 18, 6), ArmL=(-50, -18, -6), Head=(-4, 0, 0))
    pose_look(n, s+1, *TERRY_BEHIND, -4)

    # L02: Terry lifts his eyes to Wayne, quiet and cold.
    snap(t, line(2)+4, seconds=.4, Head=(2, 0, 0), Torso=(3, 0, 0))
    snap(t, line(2, .6), seconds=.3, Head=(5, 0, -6))
    snap(w, line(2)+10, Torso=(-10, 0, 0), Head=(-8, 0, 6), ArmL=(-30, -30, 0))

    # L03: Wayne turns half to Nia, sips her macchiato, Nia squints at the cup.
    half = wayne_terry+((yaw_to(WAYNE_TABLE, NIA_SEAT)-wayne_terry+180) % 360-180)*.55
    A.turn(w, line(3)+2, line(3)+10, wayne_terry, half)
    mouth = lambda f: evaluated(scene, w["Head"], f) @ Vector((0, -.21, .12))
    aim_hand(scene, w, b["sip"], "R", mouth(b["sip"])+Vector((.02, -.05, -.10)))
    snap(w, b["sip"]+16, ArmR=(-44, 10, -22), Head=(-4, 0, 0))
    for i, f in enumerate(range(line(3, .35), line(3, .95), 14)):
        snap(w, f, seconds=.12, ArmL=(-70 if i % 2 else -40, -30 if i % 2 else -10, 10), Head=(0, 0, 10*(-1)**i))
    pose_look(n, line(3)+6, *WAYNE_TABLE, -6)
    snap(n, b["nia_squint"], Head=(6, 0, 0), Torso=(4, 0, 0))
    pose_look(n, b["nia_squint"]+2, *WAYNE_TABLE, 6)

    # L04: Nia points at her drink; Wayne whips it behind his back.
    cup_at = evaluated(scene, w.hand("R"), b["nia_point"]).translation
    aim_hand(scene, n, b["nia_point"], "R", cup_at)
    snap(n, line(4, .55), ArmR=(-56, 22, 6), Head=(0, 0, 0))
    snap(n, line(4, .62), ArmL=(-70, -10, 30), Torso=(-4, 0, 0))
    snap(w, b["hide_cup"]-6, ArmR=(-30, 20, 0))
    yaw_now = A.cur(w["Root"], "rotation_euler", b["hide_cup"])[2]
    behind = Vector((*WAYNE_TABLE, .95))-Vector((math.sin(yaw_now), -math.cos(yaw_now), 0))*.24
    aim_hand(scene, w, b["hide_cup"], "R", behind)
    snap(w, b["hide_cup"]+1, Torso=(4, 0, 0), Head=(-6, 0, -8))

    # L05: Wayne points at Terry; Terry's face falls.
    A.turn(w, line(5)+2, line(5)+10, half, wayne_terry)
    aim_hand(scene, w, b["wayne_point"], "L", evaluated(scene, t["Head"], b["wayne_point"]).translation)
    snap(w, line(5, .8), ArmL=(-24, -20, 0))
    snap(t, b["terry_fade"], seconds=.5, Head=(12, 0, 0), Torso=(7, 0, 0), ArmR=(-30, 6, -4))
    pose_look(n, line(5)+20, *TERRY_BEHIND, -2)

    # L06: a slow head shake, then Terry turns back to Nia with a warm, laid-back smile.
    shake_head(t, b["head_shake"], b["head_shake"]+44, period=8, amount=14)
    snap(t, b["head_shake"]+50, seconds=.3, Head=(4, 0, 0), Torso=(2, 0, 0))
    snap(t, line(6, .7), seconds=.3, Head=(-2, 0, 0), Torso=(0, 0, 0))
    route = [TERRY_BEHIND, (PX+2.55, -.25), TERRY_NIA]
    walk(t, b["turn_to_nia"], b["turn_to_nia"]+34, route, stride=.48, swing=14, carry=("R",), end_at=NIA_SEAT)
    pose_look(n, b["turn_to_nia"]+20, *TERRY_NIA, -4)
    pose_look(w, b["turn_to_nia"]+12, *TERRY_NIA)

    # L07: the space meme; Nia laughs and hooks her arm through his.
    snap(t, b["show_meme"]-14, ArmL=(-50, -16, 10))
    phone_point = Vector((*NIA_SEAT, 1.12)).lerp(Vector((*TERRY_NIA, 1.25)), .55)
    aim_hand(scene, t, b["show_meme"], "L", phone_point)
    snap(t, line(7, .78), Head=(-4, 0, -8))
    pose_look(n, b["show_meme"]+2, *TERRY_NIA, 10)
    laugh(n, b["nia_laugh"]-4, b["nia_laugh"]+20, period=6, lean=(-10, 6), head=(-12, 4))
    snap(t, b["nia_laugh"]+2, ArmL=(-16, -10, 0), Head=(0, 0, 6))
    rise_up(n, b["arm_hook"], NIA_UP, yaw_to(NIA_UP, (PX+2.0, 3.0)), ArmR=(-40, 52, 40), ArmL=(-18, -10, 0), Head=(0, 0, 20))
    walk(t, b["arm_hook"]-6, b["arm_hook"]+6, [TERRY_NIA, TERRY_HOOK], stride=.4, swing=8, carry=("R",),
         end_at=(PX+2.5, 3.0))
    snap(t, b["arm_hook"]+8, ArmL=(-24, -34, -20), Head=(0, 0, -20))

    # L08: walking in together; "Bye, Wayne" over her shoulder; Wayne's face twists.
    start = line(8, .12)
    # Single file through the doorway: Nia leads, Terry follows a step behind (no shoulder clipping).
    n_route = [NIA_UP, (PX+1.95, 2.35), (PX+1.15, 3.55), (PX+1.15, 4.65), (PX+1.15, 5.30)]
    t_route = [TERRY_HOOK, (PX+2.70, 2.20), (PX+1.95, 3.05), (PX+1.15, 3.75), (PX+1.15, 4.65), (PX+1.15, 5.30)]
    W.animate(n, start, b["cafe_door"]+6, n_route, stride=.5, swing=16, lift=.08)
    W.animate(t, start+18, b["cafe_door"]+26, t_route, stride=.5, swing=16, carry=("R",), lift=.08)
    snap(n, line(8, .80), seconds=.2, Head=(0, 0, 55))
    snap(n, b["cafe_door"]-14, seconds=.2, Head=(0, 0, 0))
    pose_look(w, start+12, PX+1.6, 3.2)
    snap(w, b["wayne_rage"]-6, ArmR=(-20, 20, 0), ArmL=(-20, -20, 0))
    snap(w, b["wayne_rage"], Torso=(14, 0, 0), Head=(10, 0, 0), ArmR=(10, 30, 0), ArmL=(10, -30, 0))
    A.key(w["Root"], "location", b["wayne_rage"]+4, (*WAYNE_TABLE, .010), "BEZIER")
    A.key(w["Root"], "location", b["wayne_rage"]+8, (*WAYNE_TABLE, .12), "BEZIER")
    A.key(w["Root"], "location", b["wayne_rage"]+12, (*WAYNE_TABLE, .010), "CONSTANT")
    door(cafe, ((b["cafe_door"]-16, b["exit_clear"]+4), (b["couple_out"]-6, b["couple_out"]+50),
                (b["couple_clear"]+50, b["couple_clear"]+122)))
    return dict(wayne_terry=wayne_terry, nia_yaw=nia_yaw, half=half)


def gadget(scene, cast, line, b):
    """L09-L12: the trio steps out, Wayne sets the cup down, snatches the emitter and mashes it over the vent."""
    k, m, mi, w = (cast[who] for who in ("KC", "Mir", "Michael", "Wayne"))
    rise = b["trio_out"]
    for who in ("KC", "Mir", "Michael"):
        actor = cast[who]
        mark(actor, b["rewind"], *HEDGE_HIDE[who], 180, z=CROUCH_Z, **CROUCH)
        mark(actor, rise, *HEDGE_HIDE[who], 180, z=CROUCH_Z, **CROUCH)
    routes = {
        "KC": [HEDGE_HIDE["KC"], (PX-2.00, -3.35), (PX-1.20, -2.45), TRIO_MARK["KC"]],
        "Mir": [HEDGE_HIDE["Mir"], (PX-2.00, -3.58), (PX-1.60, -2.60), TRIO_MARK["Mir"]],
        "Michael": [HEDGE_HIDE["Michael"], (PX-2.05, -3.78), (PX-1.92, -2.65), (PX-1.95, -1.60), TRIO_MARK["Michael"]],
    }
    starts = {"KC": rise+8, "Mir": rise+30, "Michael": rise+52}
    ends = {"KC": line(9, .85), "Mir": line(9)+100, "Michael": line(10)+40}
    for who, route in routes.items():
        actor = cast[who]
        rise_up(actor, starts[who]-1, route[0], 180, frames=starts[who]-1-rise)
        carry = ("L",) if who == "KC" else ("R",) if who == "Mir" else ()
        W.animate(actor, starts[who], ends[who], route, stride=.6, swing=22, carry=carry, lift=.1,
                  first_yaw=yaw_to(route[0], route[1]), end_yaw=yaw_to(route[-1], WAYNE_TABLE))
    snap(m, rise+14, ArmR=(-70, 10, -10), Head=(10, 0, 0))
    face(w, line(9)-12, line(9)-2, TRIO_MARK["KC"])
    snap(w, line(9), ArmR=(-44, 10, -22), ArmL=(-18, -20, 0), Torso=(0, 0, 0), Head=(0, 0, 0))
    # Mir wipes the panic sweat now that Nia is gone.
    snap(m, b["mir_wipe"]-6, ArmL=(-120, -40, 0))
    snap(m, b["mir_wipe"], ArmL=(-150, -10, 30), Head=(-6, 0, 0))
    snap(m, b["mir_wipe"]+10, ArmL=(-14, -10, 0), Head=(0, 0, 0))
    snap(k, line(9, .3), ArmR=(-70, 10, -20), Head=(4, 0, 0))
    snap(k, line(9, .75), ArmR=(-30, 14, 0))
    snap(mi, line(10)+46, ArmR=(-80, 0, 52), ArmL=(-72, 0, -52), Head=(4, 0, 0))

    # L10: the cup goes down on Nia's table, Wayne storms over and snatches the emitter; KC grabs at air.
    face(w, b["cup_down"]-14, b["cup_down"]-4, CUP_REST)
    aim_hand(scene, w, b["cup_down"], "R", Vector(CUP_REST)+Vector((0, 0, .09)))
    snap(w, b["cup_down"]+2, Torso=(16, 0, 0))
    snap(w, b["cup_down"]+10, Torso=(0, 0, 0), ArmR=(-20, 10, 0))
    to_mir = [WAYNE_TABLE, (PX+.20, -.30), WAYNE_SNATCH]
    walk(w, b["cup_down"]+12, b["snatch"]-6, to_mir, stride=.7, swing=26, lift=.12, end_at=TRIO_MARK["Mir"])
    held = evaluated(scene, m.hand("R"), b["snatch"]).translation
    aim_hand(scene, w, b["snatch"], "R", held)
    snap(w, b["snatch"]+8, ArmR=(-105, 22, 0), Torso=(-8, 0, 0), Head=(-4, 0, -14))
    snap(m, b["snatch"]+4, ArmR=(-80, 20, 0), Torso=(12, 0, 0), Head=(4, 0, 0))
    pose_look(k, b["snatch"]-6, *WAYNE_SNATCH)
    reach = evaluated(scene, w.hand("R"), b["kc_grab"]).translation
    aim_hand(scene, k, b["kc_grab"], "R", reach+Vector((0, 0, -.18)))
    snap(k, b["kc_grab"]+10, ArmR=(-24, 10, 0))
    for who in (m, mi):
        pose_look(who, b["snatch"]+4, *WAYNE_SNATCH)

    # L11: Wayne backs off to the vent holding the emitter up; Mir crashes out following him.
    to_vent = [WAYNE_SNATCH, (PX-.66, -1.72), (PX-.70, -2.60), WAYNE_VENT]
    walk(w, b["to_vent"], b["at_vent"], to_vent, stride=.6, swing=12, carry=("R",), lift=.1, end_at=(PX-2.6, -4.3))
    # The trio only closes in once Wayne is through the gap between KC and Mir.
    for who, delay in (("Mir", 90), ("KC", 96), ("Michael", 100)):
        actor = cast[who]
        walk(actor, b["to_vent"]+delay, b["mash"]-8, [TRIO_MARK[who], TRIO_ARC[who]], stride=.55, swing=18,
             carry=("L",) if who == "KC" else (), end_at=WAYNE_VENT)
    for i, f in enumerate(range(line(11)+20, b["at_vent"], 12)):
        snap(m, f, seconds=.1, ArmR=(-165 if i % 2 else -40, 25 if i % 2 else 75, 0),
             ArmL=(-40 if i % 2 else -165, -75 if i % 2 else -25, 0), Torso=(10 if i % 2 else 2, 0, 0))
    for i, f in enumerate(range(b["at_vent"]+4, line(11, 1), 10)):
        snap(m, f, seconds=.1, ArmR=(-170 if i % 2 else -45, 25 if i % 2 else 75, 0), ArmL=(-45 if i % 2 else -170, -75 if i % 2 else -25, 0),
             Head=(-10, 0, 8*(-1)**i), Torso=(6, 0, 0))
    snap(w, b["at_vent"], ArmR=(-140, 14, 0), Head=(-6, 0, 0))
    btn = evaluated(scene, w.hand("R"), b["mash"]).translation+Vector((0, -.06, .06))
    aim_hand(scene, w, b["mash"]-3, "L", btn+Vector((0, 0, .12)))
    aim_hand(scene, w, b["mash"], "L", btn)
    snap(w, b["mash"]+8, ArmL=(-30, -20, 0), Head=(2, 0, 0))

    # L12: smug, chest out, a little shimmy; then BZZT-BOOM.
    face(w, line(12)-10, line(12)+2, TRIO_ARC["Mir"])
    snap(w, line(12)+4, Torso=(-10, 0, 0), Head=(-12, 0, 8), ArmL=(-70, 0, -52))
    for i, f in enumerate(range(line(12)+14, line(12, 1), 14)):
        snap(w, f, seconds=.15, Torso=(-10, 0, 6*(-1)**i), Head=(-10, 0, 10*(-1)**i))
    for who in ("KC", "Mir", "Michael"):
        snap(cast[who], line(12)+10, ArmR=(-80, 0, 52), ArmL=(-72, 0, -52), Torso=(0, 0, 0), Head=(4, 0, 0))
    return dict()


def golem_fight(scene, cast, line, b):
    """Blast, the Golem rising, Mir and Michael bickering, the lore, the book slam and the confession."""
    k, m, mi, w, t, n = (cast[who] for who in ("KC", "Mir", "Michael", "Wayne", "Terry", "Nia"))
    blast = b["blast"]
    stumble = (PX-.85, -2.75)
    r = w["Root"]
    A.key(r, "location", blast, (*WAYNE_VENT, .010), "BEZIER")
    A.key(r, "location", blast+5, (WAYNE_VENT[0]+.02, WAYNE_VENT[1]+.4, .20), "BEZIER")
    A.key(r, "location", blast+12, (*stumble, .010), "CONSTANT")
    snap(w, blast+3, seconds=.08, Torso=(30, 0, 0), ArmR=(-170, 30, 0), ArmL=(-160, -30, 0), Head=(14, 0, 0))
    snap(w, blast+14, Torso=(10, 0, 0), ArmR=(-40, 30, 0), ArmL=(-40, -30, 0))
    for who in ("KC", "Mir", "Michael"):
        actor = cast[who]
        snap(actor, blast+4, seconds=.08, Torso=(-14, 0, 0), ArmR=(-120, 0, 40), ArmL=(-120, 0, -40), Head=(10, 0, 0))
        snap(actor, b["golem_rise"]+8, Torso=(-12, 0, 0), ArmR=(-30, 30, 0), ArmL=(-30, -30, 0), Head=(-26, 0, 0))
    face(w, b["golem_rise"]+4, b["golem_rise"]+14, (PX-.9, -4.4))
    snap(w, b["golem_rise"]+14, Head=(-30, 0, 0), Torso=(-14, 0, 0), ArmR=(-50, 40, 0), ArmL=(-50, -40, 0))
    snap(w, b["golem_roar"]+2, seconds=.1, Torso=(-20, 0, 0), ArmR=(-160, 30, 0), ArmL=(-160, -30, 0))
    back = [stumble, (PX-.70, -2.30), WAYNE_BACK]
    W.animate(w, b["golem_roar"]+20, b["shove"]+4, back, stride=.42, swing=12, lift=.06, backward=True,
              first_yaw=math.degrees(A.cur(r, "rotation_euler", b["golem_roar"]+19)[2]))
    snap(w, b["shove"]+6, Head=(-24, 0, 0), ArmR=(-40, 30, 0), ArmL=(-40, -30, 0))

    # L13: Mir shoves Michael's shoulder; the fist goes up. L14: Michael snaps back, then the stalemate.
    face(m, line(13)-2, line(13)+6, TRIO_ARC["Michael"])
    snap(m, b["shove"]-5, ArmR=(-70, 10, 0), Torso=(-4, 0, 0))
    aim_hand(scene, m, b["shove"], "R", evaluated(scene, mi["Torso"], b["shove"]).translation+Vector((.12, 0, .28)))
    snap(m, b["shove"]+10, ArmR=(-30, 20, 0), Torso=(0, 0, 0))
    mr = mi["Root"]
    A.key(mr, "location", b["shove"], (*TRIO_ARC["Michael"], .010), "BEZIER")
    A.key(mr, "location", b["shove"]+6, (TRIO_ARC["Michael"][0]-.16, TRIO_ARC["Michael"][1]+.10, .010), "CONSTANT")
    snap(mi, b["shove"]+3, seconds=.08, Torso=(-12, 0, -16), Head=(0, 0, 20))
    snap(m, b["fist_raise"]+4, Head=(-30, 0, 0), ArmR=(-150, 30, 0), ArmL=(-150, -30, 0))
    snap(k, b["fist_raise"]+6, Head=(-28, 0, 0), Torso=(-8, 0, 0))
    face(mi, b["michael_snap"]-6, b["michael_snap"]+4, (PX-1.20, -1.70))
    snap(mi, b["michael_snap"]+4, Torso=(6, 0, 0), Head=(0, 0, 0), ArmR=(-20, 10, 0))
    aim_hand(scene, mi, line(14, .35), "R", evaluated(scene, m["Head"], line(14, .35)).translation)
    snap(mi, line(14, .62), ArmR=(-60, 20, -30), Torso=(8, 0, 0))
    aim_hand(scene, mi, line(14, .80), "R", evaluated(scene, m["Head"], line(14, .80)).translation+Vector((0, 0, -.1)))
    snap(m, line(14, .2), Head=(0, 0, 0), ArmR=(-20, 10, 0), ArmL=(-20, -10, 0), Torso=(0, 0, 0))
    pose_look(m, line(14, .22), *TRIO_ARC["Michael"])
    for who in (m, mi):
        snap(who, b["stalemate"], seconds=.3, Head=(0, 0, 0), ArmR=(-8, 6, 0), ArmL=(-8, -6, 0), Torso=(0, 0, 0))
    for who, actor in (("KC", k), ("Mir", m), ("Michael", mi), ("Wayne", w)):
        snap(actor, b["stomp"]+2, seconds=.06, Torso=(-10, 0, 0), Head=(-8, 0, 0))
        snap(actor, b["stomp"]+12, seconds=.2, Torso=(0, 0, 0))

    # L15: Wayne's lore; Mir and Michael scramble behind the planter; Terry and Nia step out.
    face(w, line(15)-4, line(15)+6, (PX-.45, -.60))
    for i, f in enumerate(range(line(15)+10, b["spot"]-10, 16)):
        snap(w, f, seconds=.14, ArmR=(-90 if i % 2 else -60, 30, 0), ArmL=(-40 if i % 2 else -110, -30, 0),
             Head=(-6, 0, 12*(-1)**i))
    for who in ("Mir", "Michael"):
        actor = cast[who]
        mid = (PX-1.90, -1.15) if who == "Mir" else (PX-2.05, -.95)
        start = A.cur(actor["Root"], "location", b["duck"])[:2]
        walk(actor, b["duck"], b["hide"]-6, [start, mid, PLANTER_HIDE[who]], stride=.6, swing=26, lift=.11,
             end_at=(PX-3.0, -3.0))
        mark(actor, b["hide"]-4, *PLANTER_HIDE[who], yaw_to(PLANTER_HIDE[who], (PX-3.0, -3.0)), z=CROUCH_Z, **CROUCH)
    out_t = [(PX+1.15, 5.30), (PX+1.15, 4.65), (PX+1.10, 3.70), (PX+.95, 3.10), COUPLE_WATCH["Terry"]]
    out_n = [(PX+1.15, 5.30), (PX+1.15, 4.65), (PX+1.15, 3.70), (PX+1.45, 3.10), COUPLE_WATCH["Nia"]]
    golem_view = (PX-.85, -3.4)
    stand(t, b["couple_out"]-1, out_t[0], 0)
    stand(n, b["couple_out"]-1, out_n[0], 0)
    W.animate(t, b["couple_out"]+22, b["couple_out"]+92, out_t, stride=.5, swing=18, lift=.08, first_yaw=0,
              end_yaw=yaw_to(out_t[-1], golem_view))
    W.animate(n, b["couple_out"], b["couple_out"]+66, out_n, stride=.5, swing=18, lift=.08, carry=("L",),
              first_yaw=0, end_yaw=yaw_to(out_n[-1], golem_view))
    snap(n, b["couple_out"]+70, Head=(-18, 0, 0), ArmR=(-125, 40, 30))
    snap(t, b["couple_out"]+96, Head=(-18, 0, 0), ArmR=(-40, 50, 0), ArmL=(-40, -50, 0), Torso=(-8, 0, 0))
    snap(w, b["spot"]-6, Head=(0, 0, 0), ArmR=(-20, 20, 0), ArmL=(-20, -20, 0))
    face(w, b["spot"]-4, b["spot"]+4, COUPLE_WATCH["Terry"])
    snap(w, b["spot"]+6, Head=(-4, 0, 0), ArmR=(-100, 20, 0), Torso=(10, 0, 0))
    # The bolt and KC's intercept.
    W.animate(w, b["bolt"], b["intercept"]-2, [WAYNE_BACK, WAYNE_STOP], stride=.8, swing=34, lift=.16,
              end_yaw=yaw_to(WAYNE_STOP, KC_BLOCK))
    kc_path = [TRIO_ARC["KC"], (PX+.55, -1.40), KC_BLOCK]
    W.animate(k, b["bolt"]-12, b["intercept"]-4, kc_path, stride=.75, swing=30, lift=.14, carry=("L",),
              end_yaw=yaw_to(KC_BLOCK, WAYNE_STOP))
    snap(w, b["intercept"], seconds=.08, Torso=(-16, 0, 0), ArmR=(-60, 40, 0), ArmL=(-60, -40, 0), Head=(-10, 0, 0))
    # L16: book to both hands, the slam on "liquidate the lie", Wayne goes down.
    snap(k, line(16, .3), ArmL=(-80, -8, 10), ArmR=(-70, 14, -10), Torso=(6, 0, 0))
    chest = evaluated(scene, w["Torso"], b["book_slam"]).translation+Vector((0, 0, .22))
    toward = (Vector((*WAYNE_STOP, 0))-Vector((*KC_BLOCK, 0))).normalized()
    aim_hand(scene, k, b["book_slam"]-4, "L", chest-toward*.35+Vector((0, 0, .25)))
    aim_hand(scene, k, b["book_slam"], "L", chest-toward*.14)
    aim_hand(scene, k, b["book_slam"], "R", chest-toward*.14+Vector((0, 0, -.05)))
    snap(k, b["book_slam"]+10, ArmL=(-40, -10, 0), ArmR=(-30, 10, 0), Torso=(0, 0, 0))
    yaw_w = lie_back(w, b["book_slam"]+1, b["wayne_down"]+2, WAYNE_STOP)
    A.pose(w, b["wayne_down"]+2, interp="CONSTANT", ArmR=(-150, 40, 0), ArmL=(-150, -40, 0), LegR=(-14, 0, 0),
           LegL=(-6, 0, 0), Head=(-10, 0, 0))
    # L17: crying confession flat on his back, legs kicking.
    for i, f in enumerate(range(line(17)+4, line(17, 1), 9)):
        snap(w, f, seconds=.12, LegR=(-30 if i % 2 else -6, 0, 0), LegL=(-6 if i % 2 else -30, 0, 0),
             ArmR=(-170 if i % 2 else -140, 40, 0), ArmL=(-140 if i % 2 else -170, -40, 0), Head=(-10, 0, 12*(-1)**i))
    snap(w, line(17, 1)+2, LegR=(-14, 0, 0), LegL=(-6, 0, 0), ArmR=(-150, 40, 0), ArmL=(-150, -40, 0), Head=(-6, 0, 0))
    for actor in (k, t, n):
        snap(actor, b["poof"]+2, seconds=.08, Torso=(-12, 0, 0), Head=(-14, 0, 0))
        snap(actor, b["poof"]+20, seconds=.3, Torso=(0, 0, 0), Head=(0, 0, 0))
    return dict(yaw_w=yaw_w)


def resolution(scene, cast, line, b):
    """L18-L21: Nia sits, Terry pulls Wayne up for a dap, Mr. M strolls through, Dean storms the walkway."""
    k, m, mi, w, t, n, mr, d = (cast[who] for who in ("KC", "Mir", "Michael", "Wayne", "Terry", "Nia", "MrM", "Dean"))
    walk(k, b["poof"]+24, b["poof"]+52, [KC_BLOCK, KC_SIDE], stride=.45, swing=12, carry=("L",), end_at=WAYNE_STOP)
    n_route = [COUPLE_WATCH["Nia"], (PX+2.20, 1.95), (NIA_SEAT[0]+.25, NIA_SEAT[1]-.1)]
    walk(n, b["nia_sits"]-48, b["nia_sits"]-10, n_route, stride=.5, swing=14, carry=("L",))
    sit_down(n, b["nia_sits"], NIA_SEAT, yaw_to(NIA_SEAT, NIA_TABLE), z=-.075, ArmR=(-52, 18, 6), ArmL=(-58, -10, -4),
             Head=(0, 0, -30))
    t_route = [COUPLE_WATCH["Terry"], (PX-.15, 1.60), TERRY_HELP]
    walk(t, b["poof"]+30, b["pull_up"]-14, t_route, stride=.6, swing=20, end_at=WAYNE_STOP)
    snap(t, b["pull_up"]-10, Torso=(28, 0, 0), ArmR=(-70, 10, 0), Head=(10, 0, 0))
    snap(w, b["pull_up"]-12, ArmR=(-120, 14, 0))
    # Up he comes.
    r = w["Root"]
    now = A.cur(r, "rotation_euler", b["pull_up"])[2]
    goal = math.radians(yaw_to(WAYNE_STOP, TERRY_HELP))
    goal = now+((goal-now+math.pi) % math.tau-math.pi)
    A.key(r, "location", b["pull_up"], (*WAYNE_STOP, .16), "BEZIER")
    A.key(r, "rotation_euler", b["pull_up"], (math.radians(-90), 0, now), "BEZIER")
    A.key(r, "location", b["pull_up"]+12, (*WAYNE_STOP, .010), "CONSTANT")
    A.key(r, "rotation_euler", b["pull_up"]+12, (0, 0, goal), "CONSTANT")
    A.pose(w, b["pull_up"]+12, interp="CONSTANT", ArmR=(-60, 10, 0), ArmL=(-14, -10, 0), Head=(4, 0, 0))
    snap(t, b["pull_up"]+12, Torso=(0, 0, 0), ArmR=(-50, 10, 0), Head=(0, 0, 0))
    # The dap: right hands meet between them, a pull-in, then back.
    mid = (Vector((*WAYNE_STOP, 1.12))+Vector((*TERRY_HELP, 1.12)))/2
    for actor in (w, t):
        aim_hand(scene, actor, b["dap"]-6, "R", mid+Vector((0, 0, .25)))
        aim_hand(scene, actor, b["dap"], "R", mid)
        snap(actor, b["dap"]+5, seconds=.1, Torso=(10, 0, 0))
        snap(actor, b["dap"]+18, ArmR=(-16, 10, 0), Torso=(0, 0, 0))
    snap(w, b["dap"]+4, ArmL=(-60, -40, 20))
    snap(t, b["dap"]+4, ArmL=(-60, -40, 20))
    snap(w, b["dap"]+18, ArmL=(-14, -10, 0))
    snap(t, b["dap"]+18, ArmL=(-14, -10, 0))
    # L19: Wayne dusts off his orange tee; Terry jogs back to Nia and they head inside.
    for i, f in enumerate(range(b["dust_off"], b["dust_off"]+40, 6)):
        A.pose(w, f, "dust_a" if i % 2 else "dust_b", Head=(14, 0, 0))
    snap(w, b["dust_off"]+44, ArmR=(-14, 10, 0), ArmL=(-14, -10, 0), Head=(0, 0, 0))
    jog = [TERRY_HELP, (PX+1.20, -1.00), (PX+2.55, .35), TERRY_HOOK]
    W.animate(t, b["couple_exit"], b["couple_clear"], jog, stride=.8, swing=30, lift=.15,
              first_yaw=math.degrees(A.cur(t["Root"], "rotation_euler", b["couple_exit"]-1)[2]))
    rise_up(n, b["couple_clear"]-18, NIA_UP, yaw_to(NIA_UP, (PX+2.0, 3.0)), ArmR=(-40, 52, 40), ArmL=(-40, -10, 0))
    snap(t, b["couple_clear"]+2, ArmL=(-24, -34, -20))
    in_n = [NIA_UP, (PX+1.95, 2.35), (PX+1.15, 3.55), (PX+1.15, 4.65), (PX+1.15, 5.30)]
    in_t = [TERRY_HOOK, (PX+2.70, 2.20), (PX+1.95, 3.05), (PX+1.15, 3.75), (PX+1.15, 4.65), (PX+1.15, 5.30)]
    go, inside = b["couple_clear"]+4, b["couple_clear"]+96
    W.animate(n, go, inside, in_n, stride=.5, swing=16, carry=("L",), lift=.08)
    W.animate(t, go+18, inside+20, in_t, stride=.5, swing=16, lift=.08)
    pose_look(w, b["couple_exit"]+8, *TERRY_HOOK)
    pose_look(k, b["couple_exit"]+12, *TERRY_HOOK)

    # L20: Mr. M strolls up from the quad walkway with his empty mug, chuckles, and leaves east.
    mrm_in = [(PX-.45, -4.00), (PX-.35, -2.70), MRM_STOP]
    stand(mr, b["mrm_walk"]-1, mrm_in[0], 180)
    walk(mr, b["mrm_walk"], b["mrm_walk"]+150, mrm_in, stride=.46, swing=14, carry=("L",), lift=.07,
         end_at=WAYNE_STOP, first=180)
    for actor in (w, k):
        pose_look(actor, line(20)+8, PX-.4, -3.0)
    pose_look(w, b["mrm_walk"]+120, *MRM_STOP)
    pose_look(k, b["mrm_walk"]+126, *MRM_STOP)
    mouth = evaluated(scene, mr["Head"], b["mrm_sip"]) @ Vector((0, -.2, .12))
    aim_hand(scene, mr, b["mrm_sip"], "L", mouth+Vector((.03, -.07, -.1)))
    snap(mr, b["mrm_sip"]+22, ArmL=(-62, -8, 10), Head=(0, 0, 0))
    snap(mr, line(20, .55), ArmR=(-60, 30, 10), Head=(4, 0, 10))
    snap(mr, line(20, .75), ArmR=(-14, 10, 0))
    for who in ("Mir", "Michael"):
        actor = cast[who]
        stand(actor, b["couple_clear"]+121, PLANTER_HIDE[who], yaw_to(PLANTER_HIDE[who], MRM_STOP))
        walk(actor, b["couple_clear"]+122, b["couple_clear"]+172, [PLANTER_HIDE[who], (PX-1.90, -.80) if who == "Mir"
             else (PX-2.25, -.62), TRIO_BACK[who]], stride=.5, swing=16, end_at=MRM_STOP)
    leave = b["mrm_exit"]-120
    walk(mr, leave, b["mrm_exit"]-2, [MRM_STOP, (PX+3.0, -1.55), (PX+6.4, -1.50)], stride=.52, swing=16,
         carry=("L",), lift=.08)
    for actor, delay in ((w, 6), (k, 10), (m, 14), (mi, 18)):
        pose_look(actor, leave+30+delay, PX+3.5, -1.5)
    # L21: Dean storms the walkway and points at the smoking emitter, then at all of them.
    d_route = [(PX-5.0, -4.05), (PX-3.2, -4.0), DEAN_MARK]
    d_yaw = yaw_to(d_route[0], d_route[1])
    stand(d, b["dean_storm"]-1, d_route[0], d_yaw)
    walk(d, b["dean_storm"], b["dean_storm"]+46, d_route, stride=.7, swing=30, lift=.12,
         end_at=(PX+.35, -3.45), first=d_yaw)
    aim_hand(scene, d, b["dean_point"], "R", Vector(EMITTER_REST)+Vector((0, 0, .4)))
    snap(d, b["dean_point"], Torso=(10, 0, 0), Head=(4, 0, 0))
    face(d, line(21, .45)-6, line(21, .45)+4, (PX-.3, -1.2))
    snap(d, line(21, .5), ArmR=(-95, 0, 0), ArmL=(-30, -20, 0), Torso=(12, 0, 0))
    snap(d, line(21, .78), ArmR=(-160, 30, 0), ArmL=(-160, -30, 0), Head=(-12, 0, 0), Torso=(-8, 0, 0))
    for actor, delay in ((k, 2), (w, 0), (m, 4), (mi, 6)):
        face(actor, b["dean_storm"]+10+delay, b["dean_storm"]+22+delay, DEAN_MARK)
        snap(actor, b["dean_point"]+6+delay, seconds=.1, Torso=(-10, 0, 0), ArmR=(-40, 30, 0), ArmL=(-40, -30, 0))
    return dict()


def lounge(scene, cast, line, b):
    """L22-L23: evening lounge, Wayne on the couch with Mir's nachos and a new girl on his phone."""
    k, m, mi, w = (cast[who] for who in ("KC", "Mir", "Michael", "Wayne"))
    f = b["lounge"]
    sit(w, f, WAYNE_COUCH, 0, z=SEAT_Z, ArmL=(-46, -24, 8), ArmR=(-40, 14, 0), Head=(10, 0, 0))
    sit(mi, f, MICHAEL_COUCH, 0, z=SEAT_Z, ArmR=(-80, 0, 52), ArmL=(-72, 0, -52), Head=(4, 0, -20))
    stand(m, f, MIR_LOUNGE, yaw_to(MIR_LOUNGE, WAYNE_COUCH), ArmR=(-14, 10, 0), ArmL=(-14, -10, 0))
    stand(k, f, KC_LOUNGE, yaw_to(KC_LOUNGE, WAYNE_COUCH), ArmR=(-80, 0, 52), ArmL=(-72, 0, -52))
    plate = Vector(NACHO_LAP)
    aim_hand(scene, w, f, "L", plate+Vector((-.12, -.08, .03)))
    # L22: Mir glares and points at the plate.
    snap(m, line(22)+6, Torso=(8, 0, 0), Head=(6, 0, 0))
    aim_hand(scene, m, line(22, .35), "R", plate+Vector((0, 0, .1)))
    snap(m, line(22, .80), ArmR=(-60, 30, 10), ArmL=(-60, -30, -10))
    snap(m, line(22, 1)+6, ArmR=(-80, 0, 52), ArmL=(-72, 0, -52), Torso=(0, 0, 0))
    pose_look(mi, line(22)+10, *WAYNE_COUCH)
    pose_look(k, line(22)+12, *WAYNE_COUCH)
    # Wayne shovels in a huge mouthful and chews through "I.D.K. gang".
    mouth = lambda fr: evaluated(scene, w["Head"], fr) @ Vector((0, -.21, .12))
    for fr in (line(22, .5), b["chew"]):
        aim_hand(scene, w, fr-8, "R", plate+Vector((.05, 0, .08)))
        aim_hand(scene, w, fr, "R", mouth(fr)+Vector((.03, -.07, -.06)))
        snap(w, fr+8, ArmR=(-40, 14, 0))
    for i, fr in enumerate(range(line(23), b["phone_up"]-4, 6)):
        snap(w, fr, seconds=.08, Head=(10+4*(i % 2), 0, 0))
    aim_hand(scene, w, b["phone_up"], "R", Vector((WAYNE_COUCH[0]-.12, WAYNE_COUCH[1]-.62, 1.22)))
    snap(w, b["phone_up"]+1, Head=(6, 0, 10), Torso=(-6, 0, 0))
    for actor, delay in ((k, 0), (m, 2), (mi, 4)):
        snap(actor, b["groan"]+delay, seconds=.3, Head=(18, 0, 0), Torso=(10, 0, 0))
    snap(mi, b["groan"]+4, seconds=.3, Head=(-20, 0, 0), Torso=(-10, 0, 0))
    snap(k, b["groan"]+20, ArmR=(-130, -30, 0))


def props(scene, cast, p, line, b):
    k, m, w, t, n, mr = (cast[who] for who in ("KC", "Mir", "Wayne", "Terry", "Nia", "MrM"))
    end = b["black"]+4
    cup = p["cup"]
    # Held out in front of the blocky fist, upright, so the cup reads instead of sinking into the arm.
    f0 = b["rewind"]+1
    hand = evaluated(scene, w.hand("R"), f0)
    yaw_w = A.cur(w["Root"], "rotation_euler", f0)[2]
    fwd = Vector((math.sin(yaw_w), -math.cos(yaw_w), 0))
    held = Matrix.LocRotScale(hand.translation+fwd*.13+Vector((0, 0, -.07)), Matrix.Rotation(yaw_w, 4, "Z").to_quaternion(),
                              None)
    bind_world(cup, scene, w.hand("R"), f0, b["cup_down"]+2, held, "Wayne grips Nia's macchiato")
    release(cup, scene, b["cup_down"]+2)
    cup.at(b["cup_down"]+5, CUP_REST, (0, 0, .3), "CONSTANT")
    A.set_interp(cup.root, "location", b["cup_down"]+2, "BEZIER")
    A.set_interp(cup.root, "rotation_euler", b["cup_down"]+2, "BEZIER")
    show(cup.root, (b["rewind"], b["lounge"]))
    # The emitter: on the walkway in the flash-forward; then Mir's hand, Wayne's hand, the blast arc.
    gadget = p["emitter"]
    gadget.at(1, EMITTER_REST, (0, 0, .4))
    gadget.hand(m, "R", b["trio_out"], b["snatch"], offset=(0, -.07, -.04), rotation=(70, 0, 0))
    gadget.hand(w, "R", b["snatch"], b["blast"], offset=(0, -.07, -.04), rotation=(70, 0, 0))
    release(gadget, scene, b["blast"])
    p0 = evaluated(scene, gadget.root, b["blast"]-1).translation
    gadget.at(b["blast"]+6, (p0.x+.6, p0.y-.1, 1.6), (2.4, 1.0, 0), "BEZIER")
    gadget.at(b["blast"]+15, EMITTER_REST, (0, 0, .4), "CONSTANT")
    A.set_interp(gadget.root, "location", b["blast"], "BEZIER")
    A.set_interp(gadget.root, "rotation_euler", b["blast"], "BEZIER")
    show(gadget.root, (1, b["rewind"]), (b["trio_out"], b["lounge"]))
    # KC's Business Law textbook: under the arm, both hands for the slam, then on Wayne's chest.
    law = p["law"]
    law.hand(k, "L", 1, b["rewind"], offset=(.044, -.061, -.041), rotation=(38, -5, 9))
    law.attach(k["ArmL"], b["trio_out"], line(16, .3)-2, offset=(-.17, .02, -.32), rotation=(0, 90, 0),
               name="Tucked under KC's left arm")
    law.hand(k, "L", line(16, .3)-2, b["book_slam"]+1, offset=(.044, -.061, -.041), rotation=(38, -5, 9))
    on_chest = evaluated(scene, law.root, b["book_slam"])
    bind_world(law, scene, w["Torso"], b["book_slam"]+1, b["pull_up"], on_chest, "Business Law on Wayne's chest")
    release(law, scene, b["pull_up"])
    law.at(b["pull_up"]+8, (WAYNE_STOP[0]+.35, WAYNE_STOP[1]-.25, .07), (0, 0, .5))
    A.set_interp(law.root, "location", b["pull_up"], "BEZIER")
    show(law.root, (1, b["rewind"]), (b["trio_out"], b["lounge"]))
    flowers = p["flowers"]
    flowers.hand(n, "L", 1, b["rewind"], offset=(0, -.04, -.04), rotation=(58, 0, 0))
    flowers.hand(t, "R", b["rewind"], b["exit_clear"], offset=(0, -.04, -.04), rotation=(58, 0, 0))
    flowers.hand(n, "L", b["couple_out"]-2, None, offset=(0, -.04, -.04), rotation=(58, 0, 0))
    show(flowers.root, (1, b["exit_clear"]-2), (b["couple_out"]-2, b["couple_clear"]+118))
    phone = p["terry_phone"]
    phone.hand(t, "L", b["show_meme"]-20, b["arm_hook"], offset=(0, -.05, -.08), rotation=(90, 0, 0))
    show(phone.root, (b["show_meme"]-20, b["arm_hook"]))
    mug = p["mug"]
    mug.hand(mr, "L", b["mrm_walk"]-1, None, offset=(-.082, -.066, -.058), rotation=(63, 9, 5))
    show(mug.root, (b["mrm_walk"]-1, b["mrm_exit"]))
    plate = p["nachos"]
    plate.at(1, NACHO_LAP)
    show(plate.root, (b["lounge"], end))
    # The chem-class photo faces the room (world -Y) once his arm is up.
    wp = p["wayne_phone"]
    hand = evaluated(scene, w.hand("R"), b["phone_up"])
    held = Matrix.LocRotScale(hand.translation+Vector((0, -.07, .12)), Matrix.Rotation(-.12, 4, "X").to_quaternion(), None)
    local = hand.inverted() @ held
    wp.attach(w.hand("R"), b["phone_up"]-14, None, offset=local.translation,
              rotation=tuple(math.degrees(a) for a in local.to_euler()), name="Wayne shows the chem-class photo")
    show(wp.root, (b["phone_up"]-14, end))


def faces(cast, plan, audio):
    b, rows, end = (plan[key] for key in ("beats", "lines", "end"))
    tone = A.Faces(cast, end)
    start = lambda n: rows[n-1]["f0"]
    stop = lambda n: rows[n-1]["f1"]

    def expr(who, first, until, eyes, mouth=0):
        tone.expr(who, first, until-1, eyes=eyes, mouth=mouth)

    # Cold open.
    expr("Wayne", 1, b["rewind"], 5, 5)
    expr("KC", 1, b["rewind"], 4, 4)
    expr("Terry", 1, b["rewind"], 5, 5)
    expr("Nia", 1, b["rewind"], 5, 5)
    # The pickup.
    expr("Terry", b["rewind"], b["terry_fade"], 3, 4)
    expr("Terry", b["terry_fade"], b["turn_to_nia"], 3, 6)
    expr("Terry", b["turn_to_nia"], b["exit_clear"], 0, 8)
    expr("Terry", b["show_meme"], b["exit_clear"], 2, 0)
    expr("Wayne", b["rewind"], start(4), 3, 6)
    expr("Wayne", start(4), b["hide_cup"], 5, 6)
    expr("Wayne", b["hide_cup"], b["turn_to_nia"], 3, 6)
    expr("Wayne", b["turn_to_nia"], b["wayne_rage"], 6, 4)
    expr("Wayne", b["wayne_rage"], start(10), 4, 4)
    expr("Wayne", start(10), b["mash"], 4, 8)
    expr("Wayne", b["mash"], b["blast"], 6, 8)
    expr("Wayne", b["blast"], start(15), 5, 5)
    expr("Wayne", start(15), b["spot"], 3, 1)
    expr("Wayne", b["spot"], b["wayne_down"], 5, 5)
    expr("Wayne", b["wayne_down"], b["poof"], 3, 6)
    expr("Wayne", b["poof"], b["pull_up"], 5, 5)
    expr("Wayne", b["pull_up"], b["dap"], 3, 0)
    expr("Wayne", b["dap"], b["dean_storm"], 2, 0)
    expr("Wayne", b["dean_storm"], b["lounge"], 5, 5)
    expr("Wayne", b["lounge"], end, 6, 8)
    expr("Nia", b["rewind"], b["nia_squint"], 5, 4)
    expr("Nia", b["nia_squint"], start(5), 6, 4)
    expr("Nia", start(5), b["turn_to_nia"], 4, 4)
    expr("Nia", b["turn_to_nia"], b["nia_laugh"], 2, 0)
    expr("Nia", b["nia_laugh"], b["nia_laugh"]+30, 2, 3)
    expr("Nia", b["nia_laugh"]+30, b["exit_clear"], 2, 0)
    expr("Nia", b["couple_out"], b["poof"], 5, 5)
    expr("Nia", b["poof"], end, 2, 0)
    expr("Terry", b["couple_out"], b["poof"], 5, 5)
    expr("Terry", b["poof"], end, 2, 0)
    # The trio.
    expr("KC", b["trio_out"], b["blast"], 6, 7)
    expr("Mir", b["trio_out"], b["mir_wipe"]+6, 3, 6)
    expr("Mir", b["mir_wipe"]+6, b["snatch"], 0, 0)
    expr("Mir", b["snatch"], b["blast"], 4, 5)
    expr("Michael", b["trio_out"], b["blast"], 6, 7)
    for who in ("KC", "Mir", "Michael"):
        expr(who, b["blast"], start(13), 5, 5)
    expr("Mir", start(13), b["stalemate"], 5, 4)
    expr("Michael", start(13), b["michael_snap"], 5, 5)
    expr("Michael", b["michael_snap"], b["stalemate"], 4, 4)
    expr("Mir", b["stalemate"], b["stomp"], 6, 7)
    expr("Michael", b["stalemate"], b["stomp"], 6, 7)
    for who in ("Mir", "Michael"):
        expr(who, b["stomp"], b["hide"], 5, 5)
    expr("KC", start(13), start(16), 5, 4)
    expr("KC", start(16), b["poof"], 4, 4)
    expr("KC", b["poof"], b["dean_storm"], 6, 8)
    for who in ("Mir", "Michael"):
        expr(who, b["couple_clear"]+120, b["dean_storm"], 6, 7)
    for who in ("KC", "Mir", "Michael"):
        expr(who, b["dean_storm"], b["lounge"], 5, 5)
    expr("MrM", b["mrm_walk"], b["mrm_exit"], 2, 8)
    expr("Dean", b["dean_storm"], b["lounge"], 4, 4)
    expr("Mir", b["lounge"], b["groan"], 4, 4)
    expr("KC", b["lounge"], b["groan"], 6, 7)
    expr("Michael", b["lounge"], b["groan"], 6, 7)
    for who in ("KC", "Mir", "Michael"):
        expr(who, b["groan"], end, 6, 4)
    aliases = {"Mr. M": "MrM", "Dean Vance": "Dean"}
    for row in rows:
        if not row["vo"]:
            tone.lipsync(aliases.get(row["speaker"], row["speaker"]), str(audio/row["file"]), row["start"])
    # Hurt reads: Terry's L02 and L06 mouths use the wavy and small round shapes; Wayne's crying L17 too.
    for n, who in ((2, "Terry"), (6, "Terry"), (17, "Wayne")):
        for fr in range(rows[n-1]["f0"], rows[n-1]["f1"]+1):
            state = tone.talk[who][fr]
            if state:
                tone.talk[who][fr] = {1: 6, 2: 5}.get(state, state)
    # Reactions on the same Adam voices: Nia's laugh, Mr. M's chuckle, the groan.
    for who, f0, f1, shape in (("Nia", b["nia_laugh"], b["nia_laugh"]+30, 3), ("MrM", b["mrm_exit"]-26, b["mrm_exit"]-2, 3),
                               ("KC", b["groan"], b["groan"]+40, 4), ("Mir", b["groan"]+2, b["groan"]+42, 4),
                               ("Michael", b["groan"]+4, b["groan"]+44, 4), ("Wayne", 8, b["cold_freeze"], 5)):
        for fr in range(f0, min(f1, end)):
            if not tone.talk[who][fr]:
                tone.mouth[who][fr] = shape if (fr//4) % 2 else (5 if shape == 3 else shape)
    finalize_stable(tone, 2001, blink_until=end-1)


def blocking(scene, cast, built, line, b):
    info = {}
    cold_open(scene, cast, b)
    info.update(patio_pickup(scene, cast, built["cafe"], line, b))
    info.update(gadget(scene, cast, line, b))
    info.update(golem_fight(scene, cast, line, b))
    info.update(resolution(scene, cast, line, b))
    lounge(scene, cast, line, b)
    end = b["black"]+4
    clear = b["couple_clear"]+118
    visibility = {
        "KC": ((1, b["rewind"]), (b["trio_out"], end)),
        "Mir": ((b["trio_out"], b["hide"]), (b["couple_clear"]+121, end)),
        "Michael": ((b["trio_out"], b["hide"]), (b["couple_clear"]+121, end)),
        "Wayne": ((1, end),),
        "Terry": ((1, b["exit_clear"]-2), (b["couple_out"]-2, clear)),
        "Nia": ((1, b["exit_clear"]-2), (b["couple_out"]-2, clear)),
        "MrM": ((b["mrm_walk"]-1, b["mrm_exit"]),),
        "Dean": ((b["dean_storm"]-1, b["lounge"]),),
    }
    for name, windows in visibility.items():
        show(cast[name]["Root"], *windows)
    info["couple_inside"] = clear
    return visibility, info
