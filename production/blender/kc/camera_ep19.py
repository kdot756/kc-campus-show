"""EP19 coverage in Episode 12's camera grammar (Kendal: "episode 12 was perfect in angles").

EP12 cuts every 45-75 frames between four presets that never repeat back to back:
low-angle wides at 26-35 mm, over-the-shoulder dialogue at 36-50 mm, face reactions
at 55-72 mm and tracking shots at 32-42 mm, each with a slow eased move. One
marker-bound camera per cut, damped shake on impacts, a hard cut to black at the end.
"""
import math

import bpy
from mathutils import Vector

from . import anim as A, motion_ep09 as M
from .camera_ep12 import ECU, OTS, TRACK, WIDE, Coverage
from .sets_ep19 import DOOR_X, HEDGE, LANE_Y, LX, NIA_TABLE, PLATE, PX, TRIP_X
from .util import box, coll, emit_mat, mat, plane

FACE = Vector((0, -.05, .19))


def build(scene, cast, props, rows, b, end, info):
    cover = Coverage(scene, shakes=[
        (b["floor_thud"], .030, 6), (b["hedge_crash"], .048, 6), (b["startle"], .026, 5),
        (b["freeze"], .060, 8), (b["text_slam"], .040, 6),
    ])
    cache = {}
    first = None

    def head(who, f):
        key = (who, f)
        if key not in cache:
            scene.frame_set(f)
            cache[key] = cast[who]["Head"].matrix_world @ FACE
        return cache[key].copy()

    def soft_head(who, f, span=3):
        points = [head(who, g) for g in range(max(1, f-span), f+span+1)]
        return sum(points, Vector())/len(points)

    def root(who, f):
        return Vector(A.cur(cast[who]["Root"], "location", f))

    def yaw(who, f):
        return A.cur(cast[who]["Root"], "rotation_euler", f)[2]

    def ahead(angle, turn=0.):
        a = angle+math.radians(turn)
        return Vector((math.sin(a), -math.cos(a), 0))

    def world(obj, f):
        scene.frame_set(f)
        return obj.matrix_world.copy()

    def add(f0, f1, preset, name, *, pos=None, target=None, lens=40, to=None, aim=None, last_lens=None, track=None):
        nonlocal first
        if track is not None:
            camera = cover.shot(f0, f1, preset, name, (0, 0, 0), (0, 1, 0), lens, last_lens=last_lens, track=track)
        else:
            camera = cover.shot(f0, f1, preset, name, pos, target, lens, to=to, aim=aim, last_lens=last_lens)
        first = first or camera
        return camera

    def portrait(f0, f1, who, name, *, turn=0., dist=1.6, rise=.04, lens=64, push=.08, preset=ECU, aim_offset=(0, 0, 0)):
        mid = (f0+f1)//2
        direction = ahead(yaw(who, mid), turn)
        anchor = soft_head(who, mid, 6)

        def track(f, t):
            d = dist*(1+push/2-push*M.ease(t))
            return anchor+direction*d+Vector((0, 0, rise)), soft_head(who, f)+Vector(aim_offset)
        return add(f0, f1, preset, name, lens=lens, last_lens=lens+3, track=track)

    def over(f0, f1, listener, speaker, name, *, side=1, back=.55, lift=.12, lens=44, preset=OTS, blend=.12):
        mid = (f0+f1)//2
        a, s = soft_head(listener, mid, 6), soft_head(speaker, mid, 6)
        line_of_sight = (a-s)
        line_of_sight.z = 0
        line_of_sight.normalize()
        lateral = Vector((-line_of_sight.y, line_of_sight.x, 0))*side
        start = a+line_of_sight*back+lateral*.36+Vector((0, 0, lift))
        stop = start+lateral*.06-line_of_sight*.05

        def track(f, t):
            return start.lerp(stop, M.ease(t)), soft_head(speaker, f).lerp(soft_head(listener, f), blend)
        return add(f0, f1, preset, name, lens=lens, last_lens=lens+2, track=track)

    def follow(f0, f1, who, name, offset, focus, *, lens=38, move=None, preset=TRACK, cap=None):
        o0, o1, fo = Vector(offset), Vector(move or offset), Vector(focus)

        def track(f, t):
            r = root(who, f)
            p = r+o0.lerp(o1, M.ease(t))
            if cap:
                p = cap(p)
            return p, r+fo
        return add(f0, f1, preset, name, lens=lens, last_lens=lens+2, track=track)

    def prop_insert(f0, f1, obj, who, name, *, dist=.62, lens=44, preset=TRACK, toward_face=.32, lift=.04, side=.10):
        def track(f, t):
            m = world(obj, f)
            normal = m.to_quaternion() @ Vector((0, -1, 0))
            normal.z = max(normal.z, -.1)
            normal.normalize()
            lateral = Vector((-normal.y, normal.x, 0))
            center = m.translation
            pos = center+normal*dist*(1.04-.08*M.ease(t))+lateral*side+Vector((0, 0, lift))
            return pos, center.lerp(soft_head(who, f), toward_face)
        return add(f0, f1, preset, name, lens=lens, last_lens=lens+3, track=track)

    L = lambda n: rows[n-1]
    end_of = lambda n: L(n)["f1"]

    # ---------------- L01-L02: the empty plate and the basket.
    plate = Vector(PLATE)+Vector((0, 0, .04))
    V = Vector

    def plate_shot(f, t):
        face = soft_head("Mir", f)
        p = V((LX+.98, 1.02, 1.58)).lerp(V((LX+.92, 1.10, 1.55)), M.ease(t))
        return p, plate.lerp(face, .55)
    add(1, b["basket_reveal"], OTS, "L01 · Mir stares at the empty plate on his lap", lens=38, last_lens=40,
        track=plate_shot)
    add(b["basket_reveal"], end_of(1), TRACK, "L01b · Snap-cut to Wayne holding Mir's basket",
        pos=(LX-.22, -.72, 1.48), to=(LX-.27, -.55, 1.46), target=(LX-.55, 1.86, 1.12), aim=(LX-.56, 1.86, 1.14),
        lens=38, last_lens=40)
    portrait(end_of(1), b["phone_show"]+1, "Wayne", "L02 · IDK gang, two fistfuls of fries", turn=18, dist=2.05, lens=62)
    prop_insert(b["phone_show"]+1, b["phone_show"]+51, props["wayne_phone"].root, "Wayne",
                "L02b · Nia's story on Wayne's phone", dist=.82, lens=42, preset=OTS, toward_face=.16, side=0.)
    add(b["phone_show"]+51, end_of(2), WIDE, "L02c · She's definitely going, gang",
        pos=(LX+.35, -2.35, .80), to=(LX+.45, -2.28, .83), target=(LX+.15, 1.70, 1.20), aim=(LX+.18, 1.70, 1.22),
        lens=27, last_lens=28)

    # ---------------- L03 and Terry's entrance.
    portrait(end_of(2), 330, "KC", "L03 · KC: you never spoke a word to her", turn=-26, dist=2.05, lens=62)
    couch = soft_head("Mir", 360, 8).lerp(soft_head("Wayne", 360, 8), .38)
    add(330, end_of(3), OTS, "L03b · Over Michael's shoulder, the couch laughs at Wayne",
        pos=(LX+2.25, 1.55, 1.56), to=(LX+2.18, 1.50, 1.54), target=couch, lens=30, last_lens=31)
    follow(end_of(3), L(4)["f0"], "Terry", "After L03 · Terry walks in through the doors",
           (-.75, -2.95, 1.50), (0, 0, 1.15), lens=34, move=(-.95, -2.75, 1.46),
           cap=lambda p: V((p.x, min(p.y, 2.45), p.z)))
    over(L(4)["f0"], 510, "Wayne", "Terry", "L04 · Sup y'all, over Wayne's shoulder", side=1, lens=44, back=.80,
         lift=.20)
    prop_insert(510, 566, props["terry_phone"].root, "Terry", "L04b · Nia's contact on Terry's phone",
                dist=.62, lens=42)
    add(566, end_of(4), WIDE, "L04c · Our date later this Friday",
        pos=(LX+1.75, -2.20, .85), to=(LX+1.62, -2.15, .88), target=(LX+.55, 1.60, 1.22), aim=(LX+.50, 1.62, 1.24),
        lens=27, last_lens=28)

    def rage(f, t):
        face = soft_head("Wayne", f, 2)
        d = ahead(yaw("Wayne", f), 10)
        return face+d*(2.2-.85*M.ease(t))+V((0, 0, .03)), face
    add(end_of(4), L(5)["f0"], TRACK, "After L04 · Punch-in on Wayne's rage", lens=50, last_lens=62, track=rage)

    # ---------------- L05-L06: Mir and Michael lose it, Wayne goes red.
    def mir_close(f, t):
        p = V((LX-.35, .75, 1.46)).lerp(V((LX-.28, .82, 1.45)), M.ease(t))
        return p, soft_head("Mir", f, 4)
    add(L(5)["f0"], 685, ECU, "L05 · Mir points at the phone and bursts out laughing", lens=56, last_lens=59,
        track=mir_close)
    wayne_face = soft_head("Wayne", 705, 6)
    add(685, end_of(5), TRACK, "L05b · Wayne holds the phone while Mir points",
        pos=(LX+.55, .30, 1.45), to=(LX+.48, .40, 1.44), target=wayne_face+V((0, 0, -.22)), lens=36, last_lens=38)
    michael_face = soft_head("Michael", 750, 6)
    add(end_of(5), 770, ECU, "L06 · Michael slaps his knee",
        pos=(LX+1.90, .62, 1.40), to=(LX+1.86, .68, 1.40), target=michael_face+V((0, 0, -.06)), lens=56, last_lens=58)
    kc_head = soft_head("KC", 790, 6)
    kc_back = -ahead(yaw("KC", 790))
    kc_right = V((-math.cos(yaw("KC", 790)), -math.sin(yaw("KC", 790)), 0))
    add(770, end_of(6), OTS, "L06b · Across the couch, Wayne turns red",
        pos=(LX+.75, 1.30, 1.52), to=(LX+.70, 1.34, 1.51), target=soft_head("Wayne", 790, 6), lens=46, last_lens=48)

    # ---------------- L07-L08: the collapse and the crossed arms.
    add(end_of(6), end_of(7), WIDE, "L07 · Low angle as all three collapse",
        pos=(LX-.25, -2.60, .55), to=(LX-.22, -2.52, .57), target=(LX-.15, 1.40, .90), aim=(LX-.15, 1.40, .80),
        lens=24, last_lens=24)
    add(end_of(7), L(8)["f0"], TRACK, "After L07 · Howling on the lounge floor",
        pos=(LX+.95, -.45, 1.05), to=(LX+.82, -.38, 1.06), target=(LX+.90, 1.85, .80), aim=(LX+.82, 1.85, .80),
        lens=26, last_lens=27)
    add(L(8)["f0"], end_of(8), OTS, "L08 · Wayne crosses his arms over the rolling trio",
        pos=(LX+.95, .45, .95), to=(LX+.90, .50, .97), target=soft_head("Wayne", 920, 6)+V((0, 0, -.18)),
        lens=34, last_lens=35)

    # ---------------- L09-L11: Terry versus Wayne, then Terry strolls out.
    portrait(end_of(8), 1015, "Terry", "L09 · Terry is genuinely confused", turn=26, dist=2.05, lens=62)
    over(1015, 1065, "Terry", "Wayne", "L09b · Months of texts, over Terry's shoulder", side=1, lens=42, back=.95,
         lift=.22, blend=.10)
    portrait(1065, end_of(9), "Wayne", "L09c · Wayne's eye twitches", turn=-16, dist=1.95, lens=66)
    over(end_of(9), 1180, "Terry", "Wayne", "L10 · My name is Wayne", side=-1, lens=42, back=.95, lift=.22,
         blend=.10)
    t_root = root("Terry", 1200)
    t_ahead = ahead(yaw("Terry", 1200))
    add(1180, end_of(10), TRACK, "L10b · Terry shrugs it off",
        pos=t_root+t_ahead*2.55+V((0, -.50, 1.38)), to=t_root+t_ahead*2.35+V((0, -.46, 1.36)),
        target=t_root+V((0, 0, 1.10)), lens=36, last_lens=38)
    over(end_of(10), 1300, "Wayne", "Terry", "L11 · Whatever you say, Wilt", side=1, lens=44, back=.80, lift=.20)
    add(1300, end_of(11), WIDE, "L11b · Terry opens the astrophysics book and strolls",
        pos=(LX+.60, -2.40, .92), to=(LX+.78, -2.35, .96), target=(LX+1.85, 1.80, 1.30), aim=(LX+2.35, 2.40, 1.36),
        lens=26, last_lens=26)
    follow(end_of(11), b["montage"], "Terry", "After L11 · Reading his way out the door",
           (1.25, -2.45, 1.55), (0, 0, 1.18), lens=34, move=(.95, -2.55, 1.55),
           cap=lambda p: V((min(p.x, LX+4.05), min(p.y, 1.70), p.z)))

    # ---------------- L12 montage on the quad.
    add(b["montage"], 1500, WIDE, "L12 · Drill lane, Wayne lies in wait",
        pos=(6.20, -1.85, .72), to=(6.05, -1.80, .74), target=(-1.2, -.70, .95), aim=(-.8, -.75, .92), lens=27, last_lens=28)
    add(1500, b["sauce_scene"], TRACK, "L12b · Wayne faceplants into the hedge",
        pos=(TRIP_X-2.55, -.95, 1.05), to=(TRIP_X-2.35, -1.05, 1.00), target=(TRIP_X+.05, -1.55, .68),
        aim=(TRIP_X+.10, -1.85, .62), lens=32, last_lens=33)
    w_bottle = lambda f: world(props["water"].root, f).translation

    def sauce_shot(f, t):
        p = V((-7.75, -.95, 1.50)).lerp(V((-7.62, -1.02, 1.48)), M.ease(t))
        return p, (w_bottle(f)+V((0, 0, .26))).lerp(soft_head("Wayne", f), .32)
    add(b["sauce_scene"], 1590, OTS, "L12c · Hot sauce in Terry's water", lens=32, last_lens=35, track=sauce_shot)
    anchor = soft_head("Wayne", 1620, 6)

    def chug_shot(f, t):
        return anchor+V((-1.75, 1.00, .04))*(1.04-.08*M.ease(t)), soft_head("Wayne", f, 2)
    add(1590, 1650, ECU, "L12d · The football, the chug and the heat", lens=54, last_lens=58, track=chug_shot)
    add(1650, b["montage_end"], WIDE, "After L12 · Steam whistles out of Wayne's ears",
        pos=(-8.75, -.30, .85), to=(-8.60, -.35, .87), target=(-5.75, -2.25, 1.45), aim=(-5.70, -2.30, 1.48),
        lens=26, last_lens=27)

    # ---------------- L13-L14 at the Java Junction patio.
    add(L(13)["f0"], 1765, OTS, "L13 · KC and Michael watch Wayne march",
        pos=(PX-4.10, -2.90, 1.95), to=(PX-3.98, -2.86, 1.93), target=(PX+.40, .75, 1.05), aim=(PX+.70, .80, 1.05),
        lens=30, last_lens=32)
    portrait(1765, 1815, "Mir", "L13b · Mir hides behind a lamp post", turn=16, dist=1.95, lens=52)
    follow(1815, end_of(13), "Wayne", "L13c · Wayne marches straight to Nia",
           (-2.90, -3.00, 1.75), (.45, .65, 1.10), lens=27, move=(-2.65, -2.85, 1.72))
    add(end_of(13), 1915, WIDE, "After L13 · Wayne arrives at Nia's table",
        pos=(PX+3.95, .15, .85), to=(PX+3.85, .05, .87), target=(PX+1.55, 1.05, 1.15), aim=(PX+1.60, 1.05, 1.17),
        lens=27, last_lens=28)
    pair = soft_head("Wayne", 1945, 6).lerp(soft_head("Nia", 1945, 6), .5)
    add(1915, 1972, TRACK, "L14 · Profile two-shot: Terry is a horrible boyfriend",
        pos=(PX-.60, 1.05, 1.45), to=(PX-.50, 1.04, 1.44), target=pair, lens=31, last_lens=33)
    nia = soft_head("Nia", 2000, 6)

    def nia_shot(f, t):
        p = nia+V((-1.30, -.86, .02))*(1.03-.06*M.ease(t))
        return p, soft_head("Nia", f)
    add(1972, end_of(14), ECU, "L14b · Nia blinks in shock", lens=58, last_lens=61, track=nia_shot)

    whip_from = soft_head("Wayne", b["whip"]-2, 2).lerp(soft_head("Nia", b["whip"]-2, 2), .5)
    terry_face = soft_head("Terry", b["reveal"]+8, 4)
    eye = V((PX+.10, -.20, 1.50))

    def whip(f, t):
        u = M.ease(min(1., max(0., (f-b["whip"])/5)))
        return eye+V((0, -.04*u, 0)), whip_from.lerp(terry_face, u)
    add(end_of(14), b["reveal"], OTS, "Silence · Whip-pan behind Wayne", lens=38, last_lens=38, track=whip)
    # Kendal: hold longer and read as betrayal. A second on Terry's face before he speaks,
    # Wayne freezing in the foreground while Terry asks, and a held look after the line.
    portrait(b["reveal"], L(15)["f0"], "Terry", "Silence · Terry heard every word", turn=-30, dist=1.75, lens=58,
             aim_offset=(0, 0, -.10))
    mid15 = (L(15)["f0"]+end_of(15))//2

    def wayne_foreground(f, t):
        p = V((PX+1.05, 1.05, 1.62)).lerp(V((PX+1.08, 1.00, 1.61)), M.ease(t))
        return p, soft_head("Terry", f).lerp(soft_head("Wayne", f), .28)
    add(L(15)["f0"], mid15, OTS, "L15 · Wayne freezes as Terry asks", lens=40, last_lens=42, track=wayne_foreground)
    portrait(mid15, end_of(15), "Terry", "L15b · Is this really how you feel, Wayne?", turn=22, dist=1.8, lens=62,
             aim_offset=(0, 0, -.12))
    terry_hold = soft_head("Terry", b["terry_exhale"], 6)
    hold_dir = ahead(yaw("Terry", b["terry_exhale"]), -18)

    # Pick the angle in front of Terry whose sight line stays furthest from Wayne and Nia.
    scene.frame_set(b["terry_exhale"]+8)
    blockers = [cast[n]["Torso"].matrix_world.translation.copy() for n in ("Wayne", "Nia")]
    blockers += [cast["Wayne"]["Head"].matrix_world.translation.copy(), cast["Wayne"].hand("R").matrix_world.translation.copy(),
                 cast["Wayne"].hand("L").matrix_world.translation.copy()]
    face_t = terry_hold+V((0, 0, -.18))
    base_yaw = yaw("Terry", b["terry_exhale"])

    def clearance(p):
        seg = face_t-p
        worst = 9.
        for q in blockers:
            u = max(0., min(1., (q-p).dot(seg)/seg.length_squared))
            worst = min(worst, (p+seg*u-q).length)
        return worst
    options = []
    for turn in range(-85, 90, 5):
        p = face_t+ahead(base_yaw, turn)*1.75+V((0, 0, -.12))
        options.append((clearance(p), -abs(turn), p))
    best = max(options, key=lambda o: (min(o[0], .75), o[1]))[2]

    def betrayed(f, t):
        p = best.lerp(face_t+(best-face_t)*.86, M.ease(t))
        return p, soft_head("Terry", f, 4)+V((0, 0, -.20))
    add(end_of(15), b["wayne_turn"], TRACK, "After L15 · Terry looks down at the flowers", lens=36, last_lens=40,
        track=betrayed)
    over(b["wayne_turn"], b["freeze"], "Terry", "Wayne", "After L15b · Wayne turns around", side=1, lens=44, back=.45)
    freeze_face = soft_head("Wayne", b["freeze"], 1)
    scene.frame_set(b["freeze"])
    facing = cast["Wayne"]["Head"].matrix_world.to_quaternion() @ V((0, -1, 0))
    facing.z = 0
    facing.normalize()
    swing = V((facing.x*math.cos(-.62)-facing.y*math.sin(-.62), facing.x*math.sin(-.62)+facing.y*math.cos(-.62), 0))
    freeze_pos = freeze_face+swing*2.0+V((0, 0, .10))
    camera = add(b["freeze"], b["black"], ECU, "Freeze · Wayne's horrified face",
                 pos=freeze_pos, to=freeze_face+swing*1.78+V((0, 0, .10)), target=freeze_face+V((0, 0, .17)), lens=46, last_lens=52)
    cliffhanger(camera, b)
    black = coll("Blackout")
    panel = plane("Cut to black panel", black, 9, 9, (0, -98, 1), emit_mat("Matte black blackout", (0, 0, 0), 1))
    A.hide(panel, 1, True)
    A.hide(panel, b["black"], False)
    cover.shot(b["black"], end, "BLACK", "Button · Hard cut to black", (0, -101, 1), (0, -98, 1), 46)
    scene.camera = first
    return cover.shots


def cliffhanger(camera, b):
    """White flash and the "LIKE FOR PART 2!" slam, parented to the freeze camera."""
    col = coll("06 Cliffhanger card")
    flash = plane("Freeze white flash", col, .6, .6, (0, 0, -.25), emit_mat("Freeze flash white", (1, 1, 1), 6.),
                  camera, rot=(0, 0, 0))
    A.hide(flash, 1, True)
    A.hide(flash, b["freeze"], False)
    A.hide(flash, b["freeze"]+3, True)
    font = bpy.data.fonts.load("/opt/kc/fonts/impact.ttf", check_existing=True)
    # A saturated yellow at low emission so AgX keeps it yellow, on a dark rounded badge per line.
    yellow = emit_mat("Part 2 card yellow", (1., .62, .0), .9)
    badge = emit_mat("Part 2 card dark badge", (.035, .03, .06), 1.)
    card = bpy.data.objects.new("LIKE FOR PART 2 card", None)
    col.objects.link(card)
    card.parent = camera
    card.location = (0, .185, -1.0)
    for i, (words, size, width) in enumerate((("LIKE FOR", .086, .33), ("PART 2!", .096, .31))):
        box("Part 2 card badge", col, (width, .098 if i else .088, .004), (0, -.108*i, -.006), badge, card, bevel=.018)
        data = bpy.data.curves.new(f"{words} face", "FONT")
        data.body = words
        data.font = font
        data.align_x, data.align_y = "CENTER", "CENTER"
        data.size = size
        data.extrude = .003
        data.materials.append(yellow)
        text = bpy.data.objects.new(data.name, data)
        col.objects.link(text)
        text.parent = card
        text.location = (0, -.108*i, 0)
    A.hide(card, 1, True)
    A.hide(card, b["text_slam"], False)
    for f, s, interp in ((b["text_slam"], 2.3, "BEZIER"), (b["text_slam"]+4, .92, "BEZIER"),
                         (b["text_slam"]+7, 1.0, "CONSTANT")):
        A.key(card, "scale", f, (s, s, s), interp)
    for f, r in ((b["text_slam"], -.10), (b["text_slam"]+5, .03), (b["text_slam"]+8, -.035)):
        A.key(card, "rotation_euler", f, (0, 0, r), "BEZIER")
