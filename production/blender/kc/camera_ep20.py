"""EP20 coverage in Episode 12's camera grammar (Kendal: "keep the voices the same as last video and quality").

Four presets that never repeat back to back (low-angle wides, over-the-shoulder dialogue, face reactions,
tracking shots), cuts on line ends, one marker-bound camera per cut, damped shake on the impacts,
the freeze-and-rewind cold open and a hard cut to black at the end.
"""
import math

import bpy
from mathutils import Vector

from . import anim as A, motion_ep09 as M
from .camera_ep12 import ECU, OTS, TRACK, WIDE, Coverage
from .acting_ep20 import (COUPLE_WATCH, DEAN_MARK, KC_BLOCK, KC_SIDE, MRM_STOP, NIA_SEAT, PLANTER_HIDE, TERRY_HELP,
                          TRIO_ARC, WAYNE_BACK, WAYNE_STOP)
from .sets_ep20 import LX, PX, VENT
from .util import box, coll, emit_mat, plane

FACE = Vector((0, -.05, .19))
V = Vector


def build(scene, cast, props, golem, rows, b, end, landings):
    shakes = [(f, .012, 4) for f in range(10, b["cold_freeze"], 12)]
    shakes += [(f, .010, 4) for f in landings if abs(f-b["stomp"]) > 12]
    shakes += [(b["boom"], .075, 10), (b["golem_roar"], .035, 8), (b["stomp"]+2, .06, 8), (b["book_slam"], .032, 5),
               (b["wayne_down"]+2, .026, 5), (b["poof"], .045, 8), (b["dean_storm"]+30, .012, 4)]
    cover = Coverage(scene, shakes=sorted(shakes))
    cache = {}
    first = None

    def head(who, f):
        key = (who, f)
        if key not in cache:
            scene.frame_set(f)
            cache[key] = cast[who]["Head"].matrix_world @ FACE
        return cache[key].copy()

    breaks = (b["rewind"], b["lounge"])

    def segment(f):
        return sum(1 for c in breaks if f >= c)

    def soft_head(who, f, span=3):
        # Never average across the rewind or the cut to the lounge.
        points = [head(who, g) for g in range(max(1, f-span), f+span+1) if segment(g) == segment(f)]
        return sum(points, Vector())/len(points)

    def facing(who, f):
        scene.frame_set(f)
        d = cast[who]["Head"].matrix_world.to_quaternion() @ Vector((0, -1, 0))
        d.z = 0
        return d.normalized()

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

    def golem_at(part, f, offset=(0, 0, 0)):
        scene.frame_set(f)
        return golem[part].matrix_world @ Vector(offset)

    def add(f0, f1, preset, name, *, pos=None, target=None, lens=40, to=None, aim=None, last_lens=None, track=None,
            check=True):
        nonlocal first
        if track is None and check:
            # Nudge a placed camera sideways or up until no one blocks the sight line.
            p0, p1 = V(pos), V(to or pos)
            q0, q1 = V(target), V(aim or target)
            right = (q0-p0)
            right.z = 0
            back = -right.normalized()
            right = V((-right.y, right.x, 0)).normalized()
            up = V((0, 0, .35))
            options = []
            for k, off in enumerate((V(), right*.5, -right*.5, up, right, -right, right*.5+up, -right*.5+up,
                                     back*.8, back*.8+up, right*1.6, -right*1.6, right+up, -right+up,
                                     back*1.6+up, back*1.6+right, back*1.6-right, up*2)):
                def make(o):
                    return lambda f, t: ((p0+o).lerp(p1+o, M.ease(t)), q0.lerp(q1, M.ease(t)))
                options.append((k, make(off)))
            g_root = V(A.cur(golem["root"], "location", (f0+f1)//2))
            aims_at_golem = (V((q0.x, q0.y, 0))-V((g_root.x, g_root.y, 0))).length < 2.2
            track = best_of(options, samples(f0, f1), lambda w, part: aims_at_golem and w == "Golem", need=.05,
                            lens=lens)
        if track is not None:
            camera = cover.shot(f0, f1, preset, name, (0, 0, 0), (0, 1, 0), lens, last_lens=last_lens, track=track)
        else:
            camera = cover.shot(f0, f1, preset, name, pos, target, lens, to=to, aim=aim, last_lens=last_lens)
        first = first or camera
        return camera

    body_cache = {}

    def bodies(f):
        """Spheres (centre, radius, actor) for every visible body part and Golem block at frame f."""
        if f not in body_cache:
            scene.frame_set(f)
            items = []
            for who, actor in cast.items():
                if actor["Root"].hide_render:
                    continue
                for part, r in (("Head", .32), ("Torso", .33)):
                    items.append((actor[part].matrix_world.translation.copy()+Vector((0, 0, .15 if part == "Torso" else .1)),
                                  r, who, part))
                items.append((actor["Root"].matrix_world.translation.copy()+Vector((0, 0, .45)), .28, who, "Legs"))
                for side in ("L", "R"):
                    hand = actor.hand(side).matrix_world.translation.copy()
                    shoulder = actor["Arm"+side].matrix_world.translation.copy()
                    items.append((hand, .15, who, "Hand"))
                    items.append(((hand+shoulder)/2, .15, who, "Arm"))
                    items.append((shoulder.lerp(hand, .2), .15, who, "Arm"))
            if not golem["root"].hide_render:
                for obj in golem["blocks"]:
                    if min(obj.matrix_world.to_scale()) > .2:
                        items.append((obj.matrix_world.translation.copy(), .42, "Golem", "Block"))
            items += poles if f < b["lounge"] else []
            body_cache[f] = items
        return body_cache[f]

    poles = []
    scene.frame_set(1)
    for obj in scene.objects:
        if obj.type == "MESH" and any(k in obj.name for k in ("umbrella pole", "lamp post", "Quad lamp post",
                                                                   "string light pole")):
            base = obj.matrix_world.translation
            for z in (.45, .8, 1.15, 1.5, 1.85, 2.2):
                poles.append((Vector((base.x, base.y, z)), .08, "Set", "Pole"))
    view = {"lens": 40.}

    def clearance(f, p, q, skip):
        """Smallest gap between the sight line p->q (up to just short of q) and any body part, and for anything
        within 1.3 m of the lens, how far it stays outside the frame."""
        seg = q-p
        length = seg.length
        fwd = seg/max(1e-6, length)
        right = fwd.cross(Vector((0, 0, 1)))
        right = right.normalized() if right.length > 1e-4 else Vector((1, 0, 0))
        upv = right.cross(fwd)
        tan_h, tan_v = 10.125/view["lens"], 18./view["lens"]
        worst = 9.
        for centre, r, who, part in bodies(f):
            if skip(who, part):
                continue
            rel = centre-p
            u = max(0., min(1., rel.dot(seg)/max(1e-6, length**2)))
            if u*length > length-.30:
                u = (length-.30)/max(1e-6, length)
            worst = min(worst, (p+seg*u-centre).length-r)
            z = rel.dot(fwd)
            if .02 < z < min(1.3, length-.25):
                outside = max(abs(rel.dot(right))-r-z*tan_h, abs(rel.dot(upv))-r-z*tan_v)
                worst = min(worst, outside+.07)
            elif 1.3 <= z < length-.35:
                # Deeper in, keep the central part of the frame in front of the subject clear.
                outside = max(abs(rel.dot(right))-r-z*tan_h*.3, abs(rel.dot(upv))-r-z*tan_v*.25)
                worst = min(worst, outside+.07)
        return worst

    solid_boxes = []
    for obj in scene.objects:
        if obj.type == "MESH" and (obj.get("solid") or obj.get("hedge") or obj.name.startswith(
                ("Java Junction brick front", "Café door frame", "South campus hall", "Oakridge campus hall"))):
            scene.frame_set(1)
            mw = obj.matrix_world.copy()
            corners = [mw @ Vector(c) for c in obj.bound_box]
            lo = Vector(tuple(min(c[i] for c in corners) for i in range(3)))
            hi = Vector(tuple(max(c[i] for c in corners) for i in range(3)))
            if obj.get("hedge"):
                hi.z += .22    # the leafy crowns sit above the clipped core
            solid_boxes.append((lo, hi))

    def in_solid(p, pad=.22):
        return any(all(lo[i]-pad <= p[i] <= hi[i]+pad for i in range(3)) for lo, hi in solid_boxes)

    def wall_between(p, q):
        """True when a wall, hedge or planter cuts the sight line before the last 0.3 m."""
        d = q-p
        stop = max(0., 1.-.3/max(1e-6, d.length))
        for lo, hi in solid_boxes:
            size = hi-lo
            if size.z < .6 or size.x*size.y < .5:
                continue     # chairs, table tops and pedestals don't count as walls
            t0, t1 = 0., stop
            for i in range(3):
                if abs(d[i]) < 1e-9:
                    if not lo[i] <= p[i] <= hi[i]:
                        break
                    continue
                a, c = (lo[i]-p[i])/d[i], (hi[i]-p[i])/d[i]
                t0, t1 = max(t0, min(a, c)), min(t1, max(a, c))
                if t0 > t1:
                    break
            else:
                return True
        return False

    picks = []

    def best_of(candidates, frames, skip, need=.07, lens=None):
        """candidates: list of (preference, track); returns the first clear one, else the clearest."""
        if lens:
            view["lens"] = lens
        scored = []
        for pref, track in candidates:
            gap = 9.
            for f in frames:
                p, q = track(f, (f-frames[0])/max(1, frames[-1]-frames[0]))
                gap = min(gap, -1. if in_solid(p) or wall_between(p, q) else clearance(f, p, q, skip))
            if gap >= need:
                picks.append((frames[0], pref, round(gap, 3), True))
                return track
            scored.append((gap, -pref, track))
        best = max(scored, key=lambda s: (s[0], s[1]))
        picks.append((frames[0], -best[1], round(best[0], 3), False))
        return best[2]

    def samples(f0, f1, n=6):
        return sorted({min(f1-1, f0+round((f1-1-f0)*k/n)) for k in range(n+1)})

    def portrait(f0, f1, who, name, *, turn=0., dist=1.6, rise=.04, lens=62, push=.08, preset=ECU, aim_offset=(0, 0, 0)):
        mid = (f0+f1)//2
        base = facing(who, min(f1-1, f0+3))+facing(who, mid)+facing(who, max(f0, f1-4))
        base.normalize()
        a = math.atan2(base.x, -base.y)
        anchor = soft_head(who, mid, 6)

        def make(turn_, dist_, up):
            direction = ahead(a, turn_)

            def track(f, t):
                d = dist_*(1+push/2-push*M.ease(t))
                return anchor+direction*d+Vector((0, 0, rise+up)), soft_head(who, f)+Vector(aim_offset)
            return track
        options = []
        for k, off in enumerate((0, 12, -12, 24, -24, 36, -36, 50, -50, 65, -65, 80, -80)):
            for j, (scale, up) in enumerate(((1., 0.), (1.3, 0.), (1., .32), (1.7, .1), (1.35, .55))):
                if abs(turn+off) <= 80:
                    options.append((k*3+j, make(turn+off, dist*scale, up)))
        track = best_of(options, samples(f0, f1), lambda w, part: w == who and part in ("Head", "Torso", "Legs"), lens=lens)
        return add(f0, f1, preset, name, lens=lens, last_lens=lens+3, track=track)

    def over(f0, f1, listener, speaker, name, *, side=1, back=.55, lift=.12, lens=44, preset=OTS, blend=.12, wide=.56):
        mid = (f0+f1)//2
        a, s = soft_head(listener, mid, 6), soft_head(speaker, mid, 6)
        sight = (a-s)
        sight.z = 0
        sight.normalize()

        def make(side_, wide_, back_):
            lateral = Vector((-sight.y, sight.x, 0))*side_
            start = a+sight*back_+lateral*wide_+Vector((0, 0, lift+.06))
            stop = start+lateral*.06-sight*.05

            def track(f, t):
                return start.lerp(stop, M.ease(t)), soft_head(speaker, f).lerp(soft_head(listener, f), blend)
            return track
        options = []
        for k, (sd, wd, bk) in enumerate(((side, wide, back), (side, wide+.2, back+.25), (-side, wide, back),
                                          (-side, wide+.2, back+.25), (side, wide+.4, back+.5), (-side, wide+.4, back+.5))):
            options.append((k, make(sd, wd, bk)))
        # The listener's own head and shoulder frame the shot; everyone else must stay out of the sight line.
        track = best_of(options, samples(f0, f1), lambda w, part: w in (listener, speaker) and part != "Hand", lens=lens)
        return add(f0, f1, preset, name, lens=lens, last_lens=lens+2, track=track)

    def follow(f0, f1, who, name, offset, focus, *, lens=38, move=None, preset=TRACK, cap=None):
        fo = Vector(focus)

        def spin(v, deg, scale):
            a = math.radians(deg)
            return Vector((v.x*math.cos(a)-v.y*math.sin(a), v.x*math.sin(a)+v.y*math.cos(a), v.z/scale))*scale

        def make(deg, scale):
            o0, o1 = spin(Vector(offset), deg, scale), spin(Vector(move or offset), deg, scale)

            def track(f, t):
                r = root(who, f)
                p = r+o0.lerp(o1, M.ease(t))
                if cap:
                    p = cap(p)
                if p.x < 0:     # keep patio cameras south of the café front
                    p.y = min(p.y, 3.95)
                return p, r+fo
            return track
        options = []
        for k, deg in enumerate((0, 25, -25, 50, -50, 80, -80, 120, -120)):
            for j, sc in enumerate((1., 1.3)):
                options.append((k*2+j, make(deg, sc)))
        track = best_of(options, samples(f0, f1, 8), lambda w, part: w == who and part in ("Head", "Torso", "Legs"), lens=lens)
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

    def pair(f0, f1, preset, name, a, c, *, side=1, dist=2.6, rise=.05, lens=34, drift=.08):
        mid = (f0+f1)//2
        ha, hc = soft_head(a, mid, 6), soft_head(c, mid, 6)
        centre = (ha+hc)/2
        line_ac = hc-ha
        line_ac.z = 0
        line_ac.normalize()
        def make(side_, dist_, swing):
            perp = Vector((-line_ac.y, line_ac.x, 0))*side_
            ang = math.radians(swing)
            perp = Vector((perp.x*math.cos(ang)-perp.y*math.sin(ang), perp.x*math.sin(ang)+perp.y*math.cos(ang), 0))
            p0 = centre+perp*dist_+Vector((0, 0, rise))
            p1 = centre+perp*dist_*(1-drift)+Vector((0, 0, rise))

            def track(f, t):
                return p0.lerp(p1, M.ease(t)), (soft_head(a, f)+soft_head(c, f))/2+Vector((0, 0, -.08))
            return track
        options = []
        for k, (sd, sw) in enumerate(((side, 0), (side, 20), (side, -20), (-side, 0), (-side, 20), (-side, -20),
                                      (side, 40), (side, -40))):
            for j, sc in enumerate((1., 1.25)):
                options.append((k*2+j, make(sd, dist*sc, sw)))
        track = best_of(options, samples(f0, f1), lambda w, part: w in (a, c) and part != "Hand", lens=lens)
        return add(f0, f1, preset, name, lens=lens, last_lens=lens+2, track=track)

    L = lambda n: rows[n-1]
    end_of = lambda n: L(n)["f1"]

    # ------------------------------------------------------------ L01 cold open: the flash-forward.
    def charge(f, t):
        p = V((PX+.90, -.60, .38)).lerp(V((PX+.82, -.72, .42)), M.ease(t))
        return p, golem_at("torso", f, (0, 0, .7)).lerp(V((PX-.6, -2.0, 1.4)), .25)
    add(1, 58, WIDE, "L01 · Cold open: the Cap Golem charges the patio", lens=21, last_lens=23, track=charge)
    follow(58, b["cold_freeze"], "Wayne", "L01b · Wayne sprints across the quad screaming", (1.85, 2.15, 1.05),
           (-.6, -.9, 1.55), lens=24, move=(1.75, 2.25, 1.02))
    freeze_cam = add(b["cold_freeze"], b["rewind"], WIDE, "L01c · Freeze, then rewind",
                     pos=(PX-2.60, .90, 1.40), to=(PX-2.58, .88, 1.40), target=(PX+.30, -1.60, 1.80),
                     aim=(PX+.30, -1.60, 1.80), lens=18, last_lens=18, check=False)
    rewind_card(freeze_cam, b)

    # ------------------------------------------------------------ L02-L08 the pickup.
    portrait(b["rewind"], 226, "Terry", "L02 · Terry heard every word", turn=-30, dist=1.75, lens=58, aim_offset=(0, 0, -.08))
    over(226, 276, "Wayne", "Terry", "L02b · Is this really how you feel, Wallie?", side=1, back=.8, lift=.2, lens=44)
    portrait(276, 350, "Wayne", "L03 · Sweating bullets, sipping her macchiato", turn=28, dist=2.45, lens=40,
             preset=TRACK, rise=-.10, aim_offset=(0, 0, -.20), push=.12)
    w_face = soft_head("Wayne", 371, 8)
    add(350, 392, OTS, "L03b · I was just telling Nia how loyal you are", pos=(PX+2.25, 2.05, 1.50),
        to=(PX+2.22, 2.00, 1.50), target=w_face, lens=40, last_lens=42)
    n_face = soft_head("Nia", 417, 8)
    add(392, L(4)["f0"], ECU, "L03c · Nia squints at the cup", pos=(PX+2.47, .50, 1.42), to=(PX+2.43, .55, 1.41),
        target=n_face, lens=50, last_lens=53, check=False)
    n_face4 = soft_head("Nia", 473, 8)
    add(L(4)["f0"], 505, OTS, "L04 · Is that my iced macchiato?", pos=(PX+2.30, .10, 1.70), to=(PX+2.27, .14, 1.69),
        target=n_face4+V((0, 0, -.06)), lens=40, last_lens=42)
    portrait(505, 560, "Wayne", "L04b · Never spoken a word to you", turn=-18, dist=1.7, lens=62)
    add(560, 616, WIDE, "L04c · The cup goes behind his back",
        pos=(PX+3.00, .90, .72), to=(PX+2.95, .84, .74), target=(PX+1.60, .45, 1.00), aim=(PX+1.58, .40, 1.02),
        lens=27, last_lens=28)
    w_t = soft_head("Wayne", 650, 8).lerp(soft_head("Terry", 650, 8), .5)
    add(616, 680, TRACK, "L05 · Wayne points at Terry",
        pos=(PX+3.55, .10, 1.38), to=(PX+3.42, .02, 1.37), target=w_t+V((0, 0, -.12)), lens=33, last_lens=35)
    portrait(680, 725, "Terry", "L05b · Terry's smile fades", turn=20, dist=1.7, lens=62, aim_offset=(0, 0, -.06))
    over(725, L(6)["f0"], "Terry", "Wayne", "L05c · Five girls texting him", side=-1, back=.75, lift=.18, lens=44)
    portrait(L(6)["f0"], 845, "Terry", "L06 · Man, I thought we were boys, Wilt", turn=-22, dist=1.7, lens=60,
             aim_offset=(0, 0, -.06))
    add(845, b["turn_to_nia"], WIDE, "L06b · Behind my back like that is wild",
        pos=(PX-.55, -1.95, .58), to=(PX-.45, -1.90, .60), target=(PX+1.75, .55, 1.15), aim=(PX+1.80, .62, 1.18),
        lens=25, last_lens=26)
    follow(b["turn_to_nia"], 967, "Terry", "L07 · Terry turns back to Nia, laid-back", (-1.55, -1.85, 1.48),
           (0, 0, 1.18), lens=34, move=(-1.40, -1.95, 1.46))
    prop_insert(967, 1015, props["terry_phone"].root, "Terry", "L07b · The astrophysics space meme", dist=.46, lens=34,
                preset=OTS, toward_face=.20, side=-.24)
    portrait(1015, b["nia_laugh"], "Terry", "L07c · All week finishing my astrophysics model", turn=26, dist=1.75, lens=58)
    pair(b["nia_laugh"], 1110, OTS, "L07d · Nia laughs and hooks his arm", "Terry", "Nia", side=-1, dist=2.2, lens=34)
    follow(1110, 1160, "Nia", "L08 · Let's check in inside first", (.75, -2.55, 1.60), (.15, .2, 1.18), lens=33,
           move=(.65, -2.40, 1.58))
    add(1160, b["wayne_rage"], WIDE, "L08b · Bye, Wayne",
        pos=(PX+2.85, -2.05, .55), to=(PX+2.80, -2.00, .57), target=(PX+1.30, 3.60, 1.45), aim=(PX+1.25, 3.70, 1.40),
        lens=24, last_lens=25)

    def rage(f, t):
        face = soft_head("Wayne", f, 2)
        d = ahead(yaw("Wayne", f), 8)
        return face+d*(2.1-.8*M.ease(t))+V((0, 0, .03)), face
    add(b["wayne_rage"], b["trio_out"], ECU, "After L08 · Wayne's face twists into rage", lens=52, last_lens=62, track=rage)

    # ------------------------------------------------------------ L09-L12 the emitter.
    add(b["trio_out"], 1290, WIDE, "L09 · KC, Michael and a sweaty Mir step out from behind the hedge",
        pos=(PX+.75, -.35, .55), to=(PX+.68, -.40, .58), target=(PX-3.0, -3.35, .95), aim=(PX-1.6, -2.4, 1.10),
        lens=25, last_lens=27)
    over(1290, L(10)["f0"], "Wayne", "KC", "L09b · Take the L and apologize later", side=1, back=.7, lift=.16, lens=40)
    portrait(L(10)["f0"], 1380, "Wayne", "L10 · Nah gang, she's trying to make me jealous", turn=-16, dist=1.8, lens=58)
    def storm(f, t):
        p = V((PX+.55, 1.00, 1.50)).lerp(V((PX+.45, .95, 1.50)), M.ease(t))
        return p, soft_head("Wayne", f, 2).lerp(soft_head("Mir", f, 2), .18)+V((0, 0, -.15))
    add(1380, 1445, TRACK, "L10b · Wayne storms over to Mir", lens=30, last_lens=32, track=storm)
    over(1445, 1510, "Mir", "Wayne", "L10c · He snatches the emitter before KC can grab it", side=-1, back=.7, lift=.14,
         lens=38)
    m11 = soft_head("Mir", 1540, 10)
    add(1510, 1540, ECU, "L11 · Give that back, bro!", pos=(PX-.70, -1.00, 1.55), to=(PX-.73, -1.04, 1.55),
        target=m11, lens=48, last_lens=51, check=False)
    add(1540, 1570, WIDE, "L11a · Mir crashes out as Wayne heads for the vent", pos=(PX+1.60, -2.90, .55),
        to=(PX+1.55, -2.86, .56), target=(PX-1.00, -1.90, 1.20), aim=(PX-1.00, -2.00, 1.20), lens=24, last_lens=25)
    follow(1570, 1630, "Wayne", "L11b · Wayne backs off toward the vent", (.40, -2.35, 1.45), (0, 0, 1.2), lens=32,
           move=(.30, -2.20, 1.42))
    mir_face = soft_head("Mir", 1660, 10)
    add(1630, 1690, ECU, "L11c · Smoke detector, D.S. battery, Reynolds Wrap", pos=(PX-2.05, -3.15, 1.60),
        to=(PX-2.02, -3.10, 1.60), target=mir_face, lens=42, last_lens=46, check=False)
    add(1690, L(12)["f0"], TRACK, "L11d · The red button over the 1974 Sub-Level Lab 4 vent",
        pos=(PX-2.35, -5.05, .78), to=(PX-2.22, -4.95, .82), target=(PX-.95, -3.60, 1.05), aim=(PX-.95, -3.55, 1.20),
        lens=30, last_lens=33)
    w12 = soft_head("Wayne", 1781, 8)
    add(L(12)["f0"], 1805, OTS, "L12 · Nia is still going, gang", pos=(PX-1.72, -2.86, 1.66), to=(PX-1.69, -2.88, 1.65),
        target=w12, lens=38, last_lens=40, check=False)
    portrait(1805, b["blast"], "Wayne", "L12b · Definitely in love with me, gang", turn=-45, dist=1.0, lens=40)

    # ------------------------------------------------------------ The Golem.
    add(b["blast"], 1890, WIDE, "Impact · BZZT-BOOM into the vent",
        pos=(PX+1.25, -1.20, .45), to=(PX+1.30, -1.10, .42), target=(PX-.9, -3.9, 1.3), aim=(PX-.9, -4.0, 2.7),
        lens=21, last_lens=21)

    def tilt(f, t):
        p = V((PX+3.00, -5.20, .40)).lerp(V((PX+2.85, -5.10, .42)), M.ease(t))
        return p, golem_at("torso", f, (0, 0, .2)).lerp(golem_at("head", f, (0, 0, .35)), M.ease(t))
    add(1890, L(13)["f0"], TRACK, "Impact b · A 12-foot Crimson Cap Golem roars", lens=19, last_lens=20, track=tilt)
    over(L(13)["f0"], 1990, "Michael", "Mir", "L13 · Step back, Urkel!", side=1, back=.6, lift=.14, lens=36)

    add(1990, 2030, WIDE, "L13b · The Golem raises a massive glowing fist",
        pos=(PX-1.95, -.85, .40), to=(PX-1.90, -.80, .42), target=(PX-1.10, -3.55, 3.05), aim=(PX-1.10, -3.55, 3.25),
        lens=21, last_lens=21)
    m14 = soft_head("Michael", 2060, 10)
    add(2030, 2090, ECU, "L14 · Stop calling me Urkel, bro!", pos=(PX-1.42, -1.38, 1.60), to=(PX-1.44, -1.38, 1.60),
        target=m14, lens=32, last_lens=34, check=False)
    mike = soft_head("Michael", 2115, 8)
    add(2090, 2140, OTS, "L14b · My name is Michael!", pos=(PX-1.00, -1.45, 1.75), to=(PX-1.03, -1.42, 1.74),
        target=mike+V((0, 0, -.05)), aim=mike+V((0, 0, -.03)), lens=40, last_lens=42)
    pair(2140, 2195, TRACK, "L14c · Trash engineer, then the deadpan stalemate", "Mir", "Michael", side=1, dist=2.3, lens=36)
    add(2195, 2260, WIDE, "Stomp · The Golem stomps closer",
        pos=(PX+3.10, -1.85, 1.05), to=(PX+3.05, -1.82, 1.04), target=(PX-.85, -3.45, 2.10), aim=(PX-.85, -3.40, 2.20),
        lens=22, last_lens=23, check=False)
    follow(2260, b["hide"], "Mir", "L15 · Mir and Michael dive behind the planter", (-.20, 1.90, 1.45), (-.3, 0, .95),
           lens=30, move=(.55, 1.65, 1.35))
    w15 = soft_head("Wayne", 2325, 10)
    add(b["hide"], 2350, ECU, "L15b · I've seen this before, gang", pos=(PX-.60, -.45, 1.55), to=(PX-.62, -.52, 1.55),
        target=w15, lens=42, last_lens=45, check=False)
    follow(2350, 2410, "Nia", "L15c · Terry and Nia step out onto the patio", (-.35, -2.55, 1.45), (0, 0, 1.25),
           lens=34, move=(-.30, -2.35, 1.40), cap=lambda p: V((p.x, max(p.y, -.4), p.z)))

    w_lore = soft_head("Wayne", 2430, 8)

    def lore(f, t):
        p = (w_lore+V((.55, .85, -.05))).lerp(w_lore+V((.50, .80, -.04)), M.ease(t))
        return p, golem_at("torso", f, (0, 0, .9)).lerp(soft_head("Wayne", f), .45)
    add(2410, b["spot"], OTS, "L15d · Over Wayne's shoulder: the 1986 prototype lore", lens=22, last_lens=23, track=lore)
    portrait(b["spot"], 2495, "Wayne", "L15e · Yo, watch out, Terry!", turn=-12, dist=1.75, lens=58)
    follow(2495, 2540, "Wayne", "L16 · KC intercepts Wayne mid-sprint", (2.00, .60, 1.40), (0, .2, 1.15), lens=30,
           move=(1.90, .70, 1.38))
    over(2540, 2575, "Wayne", "KC", "L16b · Business one-oh-one, liquidate the lie", side=1, back=.55, lift=.12, lens=38)
    add(2575, L(17)["f0"], WIDE, "L16c · The 800-page textbook lands on Wayne's chest",
        pos=(PX+1.85, -2.25, .44), to=(PX+1.80, -2.20, .46), target=(PX-.45, -1.25, .65), aim=(PX-.50, -1.25, .60),
        lens=26, last_lens=26)

    def flat(f0, f1, name, swing_deg, lens):
        mid = (f0+f1)//2
        h = soft_head("Wayne", mid, 8)
        feet = root("Wayne", mid)
        along = (h-feet)
        along.z = 0
        along.normalize()
        side = Vector((-along.y, along.x, 0))
        a = math.radians(swing_deg)
        offset = (along*math.cos(a)+side*math.sin(a))*.55+Vector((0, 0, 1.25))

        def track(f, t):
            return h+offset*(1.03-.06*M.ease(t)), soft_head("Wayne", f)
        return add(f0, f1, ECU, name, lens=lens, last_lens=lens+3, track=track)
    flat(L(17)["f0"], 2680, "L17 · Okay, fine, gang! (flat on his back)", 25, 46)

    couple = (soft_head("Terry", 2705, 10)+soft_head("Nia", 2705, 10))/2
    add(2680, 2730, OTS, "L17b · Terry and Nia hear the truth", pos=(PX+.15, 1.35, 1.50), to=(PX+.18, 1.40, 1.49),
        target=couple+V((0, 0, -.10)), lens=36, last_lens=38, check=False)
    flat(2730, b["poof"], "L17c · I drank her iced coffee", -30, 50)
    add(b["poof"], L(18)["f0"], WIDE, "POOF · The Golem implodes into red confetti",
        pos=(PX+1.75, .60, .50), to=(PX+1.70, .64, .52), target=(PX-.85, -3.10, 2.10), aim=(PX-.85, -3.10, 1.80),
        lens=21, last_lens=22)

    # ------------------------------------------------------------ L18-L21 the resolution.
    follow(L(18)["f0"], 2866, "Terry", "L18 · Nia smiles and sits; Terry walks over", (1.95, -1.15, 1.45),
           (-.2, .2, 1.15), lens=32, move=(1.45, -1.45, 1.42))
    add(2866, 2912, WIDE, "L18b · Terry pulls Wayne up off the ground",
        pos=(PX+1.35, -2.25, .52), to=(PX+1.30, -2.18, .54), target=(PX+.05, -.70, .85), aim=(PX+.05, -.65, 1.05),
        lens=27, last_lens=28)
    t18 = soft_head("Terry", 2926, 8)
    add(2912, 2940, ECU, "L18c · We good, bro", pos=t18+V((0, -1.30, .42)), to=t18+V((0, -1.24, .40)), target=t18,
        lens=58, last_lens=60, check=False)
    over(2940, 2985, "Wayne", "Terry", "L18d · The dap", side=-1, back=.6, lift=.10, lens=36, blend=.30)
    w19 = soft_head("Wayne", 3007, 8)
    add(2985, b["couple_exit"], ECU, "L19 · My name is Wayne… and yeah, we good", pos=(PX+1.04, -.66, 1.60),
        to=(PX+.99, -.67, 1.59), target=w19, lens=52, last_lens=55, check=False)
    follow(b["couple_exit"], b["mrm_walk"], "Terry", "After L19 · Terry jogs back to Nia", (-1.6, -1.9, 1.45),
           (0, .2, 1.15), lens=32, move=(-1.5, -1.8, 1.42))

    def afternoon(f, t):
        p = V((PX-.95, -.35, 1.60)).lerp(V((PX-.93, -.40, 1.59)), M.ease(t))
        return p, root("MrM", f)+V((0, 0, 1.40))
    add(b["mrm_walk"], 3125, OTS, "L20 · Afternoon, boys (Mr. M strolls up from the quad)", lens=34, last_lens=36,
        track=afternoon)
    follow(3125, 3185, "MrM", "L20b · Mr. M strolls up with his empty mug", (2.0, .55, 1.50), (0, 0, 1.35), lens=34,
           move=(1.95, .70, 1.48))
    portrait(3185, 3245, "MrM", "L20c · What do y'all have go—never mind", turn=12, dist=1.7, lens=58)
    over(3245, 3300, "Wayne", "MrM", "L20d · Back when I did my bid upstate", side=1, back=.65, lift=.12, lens=40)
    add(3300, 3355, WIDE, "L20e · Never turned the grass red",
        pos=(PX+2.75, -2.40, .52), to=(PX+2.68, -2.36, .54), target=(PX-.15, -1.05, 1.15), aim=(PX-.10, -1.05, 1.18),
        lens=24, last_lens=25)
    follow(3355, 3415, "MrM", "L20f · Clean it up before Vance sees", (1.35, -1.85, 1.50), (0, 0, 1.35), lens=34,
           move=(1.55, -1.65, 1.48))
    portrait(3415, L(21)["f0"], "Wayne", "L20g · The boys watch him go", turn=10, dist=1.7, lens=56)
    add(L(21)["f0"], 3520, WIDE, "L21 · Dean Vance storms onto the walkway",
        pos=(PX+.40, -5.05, .42), to=(PX+.32, -5.00, .44), target=(PX-2.4, -3.95, 1.55), aim=(PX-1.9, -3.95, 1.65),
        lens=24, last_lens=25)
    portrait(3520, 3590, "Dean", "L21b · Red confetti and a smoking smoke detector?!", turn=-20, dist=1.75, lens=56)
    pair(3590, b["lounge"], OTS, "L21c · You're all FIRED!", "Dean", "KC", side=1, dist=2.8, lens=28)

    # ------------------------------------------------------------ L22-L23 the lounge button.
    add(b["lounge"], 3720, WIDE, "L22 · Miller Hall lounge, evening",
        pos=(LX+.85, -1.05, 1.00), to=(LX+.88, -.98, 1.01), target=(LX+.75, 1.90, 1.10), aim=(LX+.72, 1.92, 1.08),
        lens=24, last_lens=25)
    over(3720, 3790, "Mir", "Wayne", "L22b · Where's my plate of loaded nachos?!", side=-1, back=.55, lift=.10, lens=40)
    portrait(3790, 3850, "Wayne", "L23 · I.D.K. gang (mouth full)", turn=-14, dist=1.55, lens=58)
    add(3850, 3905, TRACK, "L23b · This girl from chem class",
        pos=(LX+.62, 1.28, 1.36), to=(LX+.60, 1.34, 1.36), target=(LX+.30, 1.94, 1.37), aim=(LX+.31, 1.96, 1.40),
        lens=34, last_lens=37)
    add(3905, b["black"], WIDE, "L23c · She's going, gang — the groan",
        pos=(LX+1.05, -.70, 1.05), to=(LX+1.00, -.62, 1.06), target=(LX+.95, 1.85, 1.15), aim=(LX+.95, 1.85, 1.15),
        lens=23, last_lens=25)
    black = coll("Blackout")
    panel = plane("Cut to black panel", black, 9, 9, (0, -98, 1), emit_mat("Matte black blackout", (0, 0, 0), 1))
    A.hide(panel, 1, True)
    A.hide(panel, b["black"], False)
    cover.shot(b["black"], end, "BLACK", "Button · Hard cut to black", (0, -101, 1), (0, -98, 1), 46)
    scene.camera = first
    import json
    from pathlib import Path
    starts = {s["f0"]: s["context"] for s in cover.shots}
    report = [dict(shot=starts.get(f0, f0), option=pref, gap=gap, clear=ok) for f0, pref, gap, ok in picks]
    out = Path(bpy.data.filepath or __file__).resolve().parents[1]/"renders"/"EP20"/"camera_picks.json"
    out = Path(__file__).resolve().parents[1]/"renders"/"EP20"/"camera_picks.json"
    out.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    return cover.shots


def rewind_card(camera, b):
    """White flash on the freeze, then a VHS-style rewind badge and scan lines on the freeze camera."""
    col = coll("06 Rewind card")
    flash = plane("Freeze white flash", col, .6, .6, (0, 0, -.25), emit_mat("Freeze flash white", (1, 1, 1), 6.),
                  camera, rot=(0, 0, 0))
    A.hide(flash, 1, True)
    A.hide(flash, b["cold_freeze"], False)
    A.hide(flash, b["cold_freeze"]+3, True)
    font = bpy.data.fonts.load("/opt/kc/fonts/impact.ttf", check_existing=True)
    white = emit_mat("Rewind card white", (1., 1., 1.), 1.2)
    badge = emit_mat("Rewind card dark badge", (.03, .03, .05), 1.)
    card = bpy.data.objects.new("REWIND card", None)
    col.objects.link(card)
    card.parent = camera
    card.location = (0, .52, -1.0)
    card.scale = (2.3, 2.3, 2.3)
    box("Rewind badge", col, (.30, .085, .004), (0, 0, -.006), badge, card, bevel=.016)
    for k, x in enumerate((-.105, -.075)):
        tri = bpy.data.meshes.new("Rewind arrow")
        tri.from_pydata([(x+.02, .022, 0), (x+.02, -.022, 0), (x-.012, 0, 0)], [], [(0, 1, 2)])
        tri.materials.append(white)
        arrow = bpy.data.objects.new("Rewind arrow", tri)
        col.objects.link(arrow)
        arrow.parent = card
    data = bpy.data.curves.new("REWIND text", "FONT")
    data.body, data.font, data.size = "REWIND", font, .05
    data.align_x, data.align_y = "CENTER", "CENTER"
    data.materials.append(white)
    text = bpy.data.objects.new("REWIND text", data)
    col.objects.link(text)
    text.parent = card
    text.location = (.035, 0, 0)
    lines = bpy.data.objects.new("Rewind scan lines", None)
    col.objects.link(lines)
    lines.parent = camera
    lines.location = (0, 0, -1.0)
    scan = emit_mat("Rewind scan line", (.85, .85, .9), .35)
    for k in range(7):
        plane("Rewind scan line", col, 1.4, .008, (0, -.9+k*.3, 0), scan, lines, rot=(0, 0, 0))
    start = b["cold_freeze"]+8
    for obj in (card, lines):
        A.hide(obj, 1, True)
    f = start
    while f < b["rewind"]:
        A.hide(card, f, False)
        A.hide(card, f+6, True)
        f += 9
    A.hide(lines, start, False)
    A.hide(lines, b["rewind"], True)
    for k, f in enumerate(range(start, b["rewind"], 2)):
        A.key(lines, "location", f, (0, (k*.11) % .3-.15, -1.0), "CONSTANT")
