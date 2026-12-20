"""EP45 Never Say 'On Foe Nem' 3 Times In The Mirror: Mir summons a rapper in the dorm bathroom mirror and gets Michael's alter ego, Michael Foe Nem.
He helicopters Mir into a laundry cart, shoots a drill video about library cards, and KC ends it by putting Michael's mom on the concert speakers.
Lounge is the EP39 set (imported); bathroom + hallway, parking lot and Mom's kitchen are new. Structure follows ep44.py. No overlay text (EP38+ rule)."""
import json, math, random, sys, traceback
from pathlib import Path
import bpy
from mathutils import Vector, Matrix, Euler
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kc import anim as A, rig
from kc import v21_show as V
from kc import vivid as VV
from kc.v21_show import tag, string_lights, FRONT
from kc.camera_ep12 import WIDE, ECU, TRACK, OTS
from kc.util import box, coll, cyl, sphere, empty, emit_mat
from kc.sets_ep04 import color, light, solid
from kc.sets_ep06 import label
from ep12 import scene_audio
import ep39 as E39
from ep39 import face, smooth, root_keys

ROOT = HERE.parents[1]; AUD = ROOT / 'Audio/EP45'; REPORT = HERE / 'renders/EP45'
REPORT.mkdir(parents=True, exist_ok=True)
P = json.loads((AUD / 'timeline.json').read_text(encoding='utf-8')); END = P['end']
ROWS = {r['id']: r for r in P['lines']}; B = P['beats']
def who(row): return {'Foe Nem': 'Big', 'FoeNem': 'Big', 'Mom': 'Mom'}.get(row['speaker'], 'Mike' if row['speaker'] == 'Michael' and row['id'] in ('L12', 'L13') else row['speaker'])
def at(lid, t=0): r = ROWS[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
def nxt(lid):
    ids = [r['id'] for r in P['lines']]; i = ids.index(lid)
    return P['lines'][i + 1]['f0'] if i + 1 < len(ids) else END - 3
def lerp(a, b, t): return a + (b - a) * t

BX, PX, KX = 40., 120., 200.
HOOK = nxt('L01'); LOOP = (END - 3, END + 1)
SAY = (B['SAY1'], B['SAY2'], B['SAY3']); QUAKE, STEAM, REVEAL, DROP, FLICK, SPIN = B['IMPACT_QUAKE'], B['STEAM'], B['REVEAL'], B['IMPACT_DROP'], B['FLICK'], B['SPIN']
THROW, CARTF, LIFT, LET, TOSS, SLAM = B['IMPACT_THROW'], B['IMPACT_CART'], B['LIFT'], B['LETGO'], B['TOSS'], B['IMPACT_SLAM']
RINGF, SHADOW, SLIDE, VAULT, PLUG, WAVE, POP, WINK, SHAKE = B['RING2'], B['SHADOW'], B['SLIDE'], B['VAULT'], B['IMPACT_PLUG'], B['IMPACT_WAVE'], B['POP'], B['WINK'], B['SHAKE']
BEAT = 60 / 142 * 30                                  # frames per beat of the drill track
TALL = 1.14
B0 = (.2, -1.2)                                       # where Foe Nem stands for the spin and the hoist
CART0, CART1 = (-1.42, -.3), (13.2, .1)               # laundry cart: hook / end of the hallway
P0 = (.1, -.5)                                        # Foe Nem's mark in the parking lot
MIR_WAVE = (1.85, -.62)
DN = ('D1', 'D2', 'D3', 'D4', 'D5', 'D6')


def nc(objs):
    for o in objs if isinstance(objs, (list, tuple)) else [objs]:
        for x in [o, *o.children_recursive]: x['noclip'] = True
    return objs
def glow(name, hexs, s): return emit_mat(name, rig.srgb(hexs), s)


# ------------------------------------------------------------------ sets
def poster(c, x, y, z, yaw, w=1.15, h=1.6, bg='7B2CBF', rot=None):
    """KING KON, the greatest rapper in Cricago: a gold-crowned microphone (no face: a drawn face read badly)"""
    e = empty('King Kon poster', c, (x, y, z)); e.rotation_euler.z = yaw; gold = color('Poster gold', 'FFD23F')
    box('Poster paper', c, (w, .02, h), (0, 0, 0), color('Poster ' + bg, bg), e, bevel=0); box('Poster edge', c, (w + .07, .015, h + .07), (0, .008, 0), gold, e, bevel=0)
    for k in range(7): box('Poster ray', c, (.06, .006, h * .42), (math.sin((k - 3) * .42) * .42, -.012, .12 + math.cos((k - 3) * .42) * .3), color('Poster ray ' + bg, VV.haze_hex(bg, 'FFFFFF', .3)), e, bevel=0, rot=(0, (k - 3) * .42, 0))
    sv, ln = color('Kon mic silver', 'D5DAE6'), color('Kon mic line', '7E8798')
    cyl('Kon mic grille', c, .19, .04, (0, -.03, .13), sv, e, axis='Y', verts=32)
    for k in (-.1, -.035, .035, .1):
        n = 2 * math.sqrt(.18 ** 2 - k * k); box('Kon mic mesh', c, (n, .01, .014), (0, -.054, .13 + k), ln, e, bevel=0); box('Kon mic mesh', c, (.014, .01, n), (k, -.054, .13), ln, e, bevel=0)
    box('Kon mic collar', c, (.3, .045, .06), (0, -.035, -.06), gold, e, bevel=0); box('Kon mic handle', c, (.16, .04, .3), (0, -.03, -.23), color('Kon mic handle', '16161F'), e, bevel=0); box('Kon mic switch', c, (.05, .02, .09), (0, -.055, -.18), gold, e, bevel=0)
    box('Kon crown', c, (.42, .02, .1), (0, -.045, .34), gold, e, bevel=0)
    for k in (-1, 0, 1): o = V.cone('Kon crown tip', c, .07, .005, .15, (.15 * k, -.045, .45), gold); o.parent = e; o.scale = (1, .25, 1)
    label(c, 'Kon text', 'KING KON', (0, -.03, -.5 * h + .28), .235, gold, e, rotation=FRONT); label(c, 'Kon text small', 'CRICAGO TOUR', (0, -.03, -.5 * h + .11), .095, color('Prop white', 'FFFFFF'), e, rotation=FRONT)
    return nc([e])[0]


def lounge_extras(c):
    q = [poster(c, -6.95, -1.15, 2.75, math.pi / 2), poster(c, -6.95, -2.75, 2.65, math.pi / 2, bg='E63946'), poster(c, -6.95, .3, 2.65, math.pi / 2, bg='0B7A75'), poster(c, -3.2, -7.36, 3.1, math.pi)]
    q += [poster(c, -.6, 5.8, 2.7, 0, bg='7B2CBF')]
    tag(q, 'lounge', 'wall_detail', 'king-kon-posters')
    t = [solid('Boombox table', c, (.75, .55, .62), (-4.15, .75, .31), color('Wrap table', 'E9A23B'))]; bl = color('Boombox blue', '1F3FBF'); e = empty('Boombox', c, (-4.15, .7, .64)); e.rotation_euler.z = .35
    box('Boombox body', c, (.66, .24, .38), (0, 0, .2), bl, e, bevel=.03); box('Boombox handle', c, (.5, .04, .04), (0, 0, .44), color('Prop white', 'FFFFFF'), e)
    for s in (-1, 1): cyl('Boombox cone', c, .125, .03, (.19 * s, -.13, .18), color('Cone dark', '14161C'), e, axis='Y', verts=24); rig.torus('Boombox ring', c, .125, .018, (.19 * s, -.145, .18), glow('LED cyan', '22E1FF', 4), e, rot=(math.pi / 2, 0, 0), seg=24)
    box('Boombox screen', c, (.1, .02, .12), (0, -.125, .24), glow('LED pink', 'FF3EA5', 3), e); kn = cyl('Boombox knob', c, .045, .05, (0, -.14, .1), color('Poster gold', 'FFD23F'), e, axis='Y', verts=14); box('Boombox knob mark', c, (.012, .02, .035), (0, -.03, .02), color('Cone dark', '14161C'), kn, bevel=0)
    nc(e); tag(t + [e], 'lounge', 'dressing', 'boombox'); return e, kn


def bathroom(c):
    s = 'bathroom'; x0 = BX; aqua = color('Bath tile aqua', '0F9AA8', rough=.35); deep = color('Bath tile deep', '0B4F7A', rough=.35); grout = color('Bath grout', 'D9F2EC'); coral = color('Bath coral', 'F25C54'); white = color('Bath porcelain', 'FFFFFF', rough=.2); gold = color('Bath gold', 'F0B429', metal=.6, rough=.25); trim = color('Bath trim', 'FFE9C2')
    solid('bath floor', c, (23, 12.6, .15), (x0 + 5, -.2, -.09), color('Bath floor', '123B6D', rough=.5))
    nc([box('Bath floor tile', c, (.8, .8, .012), (x0 - 5.6 + .8 * i, -6.2 + .8 * j, .006), color('Bath floor cream', 'E2AA5C', rough=.55)) for i in range(15) for j in range(13) if (i + j) % 2 == 0])
    H_ = 4.6; W = lambda nm, sz, p, m: tag(solid('bath ' + nm, c, sz, (x0 + p[0], p[1], p[2]), m), s, 'wall_surface', None)
    W('back wall', (3.1, .2, H_), (-4.45, 3.7, H_ / 2), aqua); W('back wall', (5.9, .2, H_), (3.05, 3.7, H_ / 2), aqua); W('back wall low', (3.0, .2, 1.05), (-1.4, 3.7, .525), aqua); W('back wall top', (3.0, .2, H_ - 2.7), (-1.4, 3.7, (H_ + 2.7) / 2), aqua)
    W('left wall', (.2, 10.4, H_), (-6.0, -1.5, H_ / 2), deep); W('front wall', (12.2, .2, H_), (0, -6.7, H_ / 2), deep)
    W('right wall', (.2, 5.3, H_), (6.0, -3.95, H_ / 2), deep); W('right wall', (.2, 2.1, H_), (6.0, 2.55, H_ / 2), deep); W('right wall top', (.2, 2.8, H_ - 3.0), (6.0, .1, (H_ + 3) / 2), deep)
    nc([box('bath ceiling', c, (12.2, 10.6, .1), (x0, -1.5, H_ + .05), color('Bath ceiling', '2A6FB8')), box('hall ceiling', c, (10.2, 3.4, .1), (x0 + 11, .1, 3.55), color('Hall ceiling', 'C77DFF'))])
    g = []                                              # tile lines, coral band, gold rail
    for k in range(9): g += [box('Tile line', c, (3.0, .01, .025), (x0 - 4.45, 3.592, .45 + .5 * k), grout), box('Tile line', c, (5.8, .01, .025), (x0 + 3.05, 3.592, .45 + .5 * k), grout)]
    for k in range(18):
        x = -5.7 + .5 * k * 1.32
        if -2.95 < x < .15: continue
        g.append(box('Tile line', c, (.025, .01, H_), (x0 + x, 3.592, H_ / 2), grout))
    for k in range(9): g += [box('Tile line', c, (.01, 10.2, .025), (x0 - 5.892, -1.5, .45 + .5 * k), color('Bath grout blue', '4FA3D9')), box('Tile line', c, (.01, 5.2, .025), (x0 + 5.892, -3.95, .45 + .5 * k), color('Bath grout blue', '4FA3D9'))]
    tag(nc(g), s, 'wall_detail', 'tile-lines')
    tag(nc([box('Bath band', c, (3.1, .03, .28), (x0 - 4.45, 3.585, 3.35), coral), box('Bath band', c, (5.9, .03, .28), (x0 + 3.05, 3.585, 3.35), coral), box('Bath band', c, (3.0, .03, .28), (x0 - 1.4, 3.585, 3.35), coral), box('Bath band side', c, (.03, 10.2, .28), (x0 - 5.885, -1.5, 3.35), coral)]), s, 'wall_detail', 'band')
    # counter with four sinks
    k_ = [solid('Bath cabinet', c, (7.3, .62, .78), (x0 + .1, 3.28, .39), coral), solid('Bath counter', c, (7.5, .78, .12), (x0 + .1, 3.2, .85), white)]
    k_ += nc([box('Cabinet door', c, (.82, .03, .6), (x0 - 3.0 + .9 * i, 2.955, .4), color('Bath coral light', 'FF8A7A')) for i in range(8)] + [sphere('Cabinet knob', c, .03, (x0 - 2.7 + .9 * i, 2.93, .55), gold, segs=8) for i in range(8)])
    for sx in (-2.1, -.7, 1.2, 2.9): k_ += nc([cyl('Sink bowl', c, .3, .05, (x0 + sx, 3.1, .9), color('Sink water', '7BDFF2', rough=.08), verts=24), rig.torus('Sink rim', c, .3, .035, (x0 + sx, 3.1, .92), white, None, seg=28), cyl('Faucet', c, .025, .24, (x0 + sx, 3.44, 1.03), gold, verts=8), cyl('Faucet neck', c, .022, .22, (x0 + sx, 3.34, 1.14), gold, axis='Y', verts=8)])
    tag(k_, s, 'dressing', 'sinks')
    d = [cyl('Soap bottle', c, .05, .2, (x0 + .25, 3.2, 1.0), color('Soap pink', 'FF4D9D')), cyl('Soap pump', c, .015, .1, (x0 + .25, 3.2, 1.14), white), sphere('Rubber duck', c, .09, (x0 + 2.05, 3.15, .98), color('Duck yellow', 'FFD23F')), sphere('Rubber duck head', c, .06, (x0 + 2.05, 3.1, 1.09), color('Duck yellow', 'FFD23F')), V.cone('Duck beak', c, .025, .005, .06, (x0 + 2.05, 3.02, 1.08), color('Duck orange', 'FF7A00'))]
    d[-1].rotation_euler.x = math.pi / 2
    for k, h in enumerate(('3A86FF', 'E63946', '8AC926')): d += [cyl('Toothbrush cup', c, .045, .12, (x0 - 3.3 + .16 * k, 3.25, .97), color('Cup ' + h, h)), box('Toothbrush', c, (.015, .015, .2), (x0 - 3.3 + .16 * k, 3.25, 1.08), white)]
    tag(nc(d), s, 'dressing', 'counter-things')
    # mirrors with light bulbs (the long one is the magic one: a hole in the wall with a room behind it)
    pane = color('Mirror pane', '8FD3EA', rough=.12); bulb = glow('Mirror bulb', 'FFE9A8', 5.)
    def frame(cx, w, z0, z1):
        o = [box('Mirror frame', c, (w + .18, .08, .1), (x0 + cx, 3.57, z), gold) for z in (z0 - .04, z1 + .04)] + [box('Mirror frame', c, (.1, .08, z1 - z0 + .1), (x0 + cx + a * (w / 2 + .04), 3.57, (z0 + z1) / 2), gold) for a in (-1, 1)]
        for i in range(int(w / .3) + 1): o += [sphere('Mirror bulb', c, .055, (x0 + cx - w / 2 + w * i / int(w / .3), 3.51, z1 + .06), bulb, segs=10)]
        for a in (-1, 1): o += [sphere('Mirror bulb', c, .055, (x0 + cx + a * (w / 2 + .05), 3.51, z0 + .2 + .3 * i), bulb, segs=10) for i in range(int((z1 - z0) / .3))]
        return o
    m = []
    for cx in (1.2, 2.9): m += frame(cx, 1.3, 1.2, 2.6) + [box('Mirror', c, (1.3, .02, 1.4), (x0 + cx, 3.585, 1.9), pane)] + [box('Mirror shine', c, (.1 + .08 * k, .01, 1.5), (x0 + cx - .25 + .3 * k, 3.57, 1.9), color('Mirror shine', 'D8F6FF', rough=.1), rot=(0, .5, 0)) for k in range(2)]
    tag(nc(m), s, 'wall_detail', 'mirrors'); tag(nc(frame(-1.4, 2.9, 1.1, 2.65)), s, 'wall_detail', 'magic-mirror-frame')
    shut = nc([box('Magic pane', c, (2.95, .02, 1.6), (x0 - 1.4, 3.62, 1.87), pane)] + [box('Magic shine', c, (.1 + .1 * k, .01, 1.62), (x0 - 2.3 + .75 * k, 3.6, 1.87), color('Mirror shine', 'D8F6FF', rough=.1), rot=(0, .45, 0)) for k in range(3)])
    nb = [box('Niche back', c, (4.2, .1, 3.6), (x0 - 1.4, 6.1, 1.8), glow('Niche purple', '6A00C9', 1.3))]
    for k in range(5): nb.append(rig.torus('Niche swirl', c, .35 + .38 * k, .05, (x0 - 1.4, 6.02 - .03 * k, 1.85), glow('Niche gold', 'FFB000', 3.2) if k % 2 == 0 else glow('Niche pink', 'FF2E93', 2.6), None, rot=(math.pi / 2, 0, 0), seg=40))
    ns = [box('Niche side', c, (.1, 2.4, 3.6), (x0 - 1.4 + a * 2.05, 4.95, 1.8), color('Niche wall', '2B0A57')) for a in (-1, 1)] + [box('Niche top', c, (4.2, 2.4, .1), (x0 - 1.4, 4.95, 3.55), color('Niche wall', '2B0A57'))]
    crack = []; rnd = random.Random(45); cw = glow('Mirror crack', 'FFF6C9', 5.)
    for k in range(15):
        a = k * math.tau / 15 + rnd.uniform(-.15, .15); p = Vector((x0 - 2.5, 3.5, 2.3)); ang = a
        for j in range(3):
            L = rnd.uniform(.16, .36); ang += rnd.uniform(-.45, .45); q = p + Vector((L * math.cos(ang), 0, L * math.sin(ang)))
            if not (x0 - 2.85 < q.x < x0 + .05 and 1.12 < q.z < 2.62): break
            crack.append(box('Mirror crack', c, (L, .012, .02 - .003 * j), (p + q) / 2, cw, bevel=0, rot=(0, -ang, 0))); p = q
    nc(nb + ns + crack)
    # stalls, shower, dryer, bin, wet floor sign, towels, poster
    ye = color('Stall yellow', 'FFC02E'); st = [solid('Stall front', c, (.08, 6.0, 2.0), (x0 - 4.5, -2.2, 1.25), ye), solid('Stall end', c, (1.4, .08, 2.0), (x0 - 5.2, .8, 1.25), ye)]
    for k in range(3): st += nc([box('Stall door', c, (.05, 1.3, 1.75), (x0 - 4.44, -4.2 + 2.0 * k, 1.22), color('Stall orange', 'FF8C1A')), sphere('Stall lock', c, .05, (x0 - 4.4, -3.7 + 2.0 * k, 1.25), gold, segs=10), label(c, 'Stall number', str(3 - k), (x0 - 4.4, -4.2 + 2 * k, 1.75), .3, white, rotation=(math.pi / 2, 0, math.pi / 2))])
    tag(st, s, 'dressing', 'stalls')
    sh = [cyl('Shower rod', c, .03, 1.9, (x0 + 5.0, 2.25, 2.75), gold, axis='X')] + [box('Shower curtain', c, (.13, .08 + .05 * (k % 2), 2.4), (x0 + 4.15 + .14 * k, 2.25, 1.5), color('Curtain ' + ('FF4D9D', 'FFFFFF')[k // 2 % 2], ('FF4D9D', 'FFF3E0')[k // 2 % 2])) for k in range(13)]
    tag(nc(sh), s, 'dressing', 'shower'); tag(nc([box('Hand dryer', c, (.14, .4, .4), (x0 + 5.83, -2.0, 1.5), white), box('Hand dryer light', c, (.02, .1, .05), (x0 + 5.75, -2.0, 1.62), glow('Dryer green', '39FF88', 4))]), s, 'wall_detail', 'dryer')
    tag([solid('Bath bin', c, (.5, .5, .8), (x0 + 5.3, -3.1, .4), color('Bin green', '1B8A4B')), nc(box('Bath bin lid', c, (.54, .54, .07), (x0 + 5.3, -3.1, .84), color('Bin dark', '0E4D2A')))], s, 'dressing', 'bin')
    wf = empty('Wet floor sign', c, (x0 + 3.9, .9, 0)); [box('Wet floor panel', c, (.42, .03, .72), (0, .12 * a, .34), color('Duck yellow', 'FFD23F'), wf, rot=(.3 * a, 0, 0)) for a in (-1, 1)]; label(c, 'Wet floor text', 'WET', (0, -.16, .42), .19, color('Cone dark', '14161C'), wf, rotation=(math.pi / 2 - .3, 0, 0)); tag(nc([wf]), s, 'dressing', 'wet-floor-sign')
    tag(nc([box('Towel', c, (.05, .5, .8), (x0 - 5.85, 1.5 + .65 * k, 1.7), color('Towel ' + h, h)) for k, h in enumerate(('E63946', 'FFD23F', '8AC926'))] + [cyl('Towel rail', c, .02, 2.1, (x0 - 5.8, 2.15, 2.12), gold, axis='Y')]), s, 'dressing', 'towels')
    tag(nc([label(c, 'Bath sign', 'WASH YOUR HANDS', (x0 + 2.0, 3.56, 3.35), .24, white, rotation=FRONT), label(c, 'Bath sign', 'MILLER HALL', (x0 - 1.4, 3.56, 3.36), .26, white, rotation=FRONT)]), s, 'wall_detail', 'signs')
    tag(nc([box('Bath ceiling lamp', c, (2.2, .5, .06), (x0 - 3 + 3 * k, -.6 - 2.4 * (j), H_ - .03), glow('Bath lamp', 'FFF1CF', 3.0)) for k in range(3) for j in range(2)]), s, 'dressing', 'lamps')
    # hallway
    pk = color('Hall berry', 'B5179E'); hl = [solid('hall wall', c, (10, .2, 3.6), (x0 + 11.1, -1.55, 1.8), pk), solid('hall wall', c, (10, .2, 3.6), (x0 + 11.1, 1.75, 1.8), pk), solid('hall end wall', c, (.2, 3.4, 3.6), (x0 + 16.2, .1, 1.8), color('Hall blue', '3A0CA3'))]
    hl += nc([box('Hall carpet', c, (10, 3.2, .014), (x0 + 11.1, .1, .008), color('Hall carpet', '5A189A')), box('Hall runner', c, (10, 1.2, .018), (x0 + 11.1, .1, .012), color('Hall runner', 'FFB703'))])
    for k in range(4):
        for a, y in ((1, -1.43), (-1, 1.63)): hl += nc([box('Hall door', c, (1.0, .06, 2.2), (x0 + 7.4 + 2.5 * k, y, 1.1), color('Door ' + ('2EC4B6', 'FF9F1C')[k % 2], ('2EC4B6', 'FF9F1C')[k % 2])), sphere('Hall knob', c, .05, (x0 + 7.75 + 2.5 * k, y + .06 * a, 1.1), gold, segs=8)])
    hl += nc([box('Hall lamp', c, (.9, .4, .05), (x0 + 7.4 + 2.4 * k, .1, 3.47), glow('Bath lamp', 'FFF1CF', 3.0)) for k in range(4)]); tag(hl, s, 'dressing', 'hallway')
    light(c, 'Bath key', (x0 - 1.2, -5.4, 3.9), (x0 + .2, 1, 1.3), 900, 5, (1, .92, .8)); light(c, 'Bath counter light', (x0 - 1.0, .9, 3.9), (x0 - 1, 3.2, 1.4), 480, 4, (1, .9, .72)); light(c, 'Bath rim cyan', (x0 - 4.3, 1.8, 3.8), (x0, -1, 1.3), 420, 3, (.3, .9, 1)); light(c, 'Bath rim magenta', (x0 + 5.0, 1.4, 3.8), (x0, -1, 1.3), 430, 3, (1, .3, .75)); light(c, 'Bath fill', (x0 + 3.5, -5.0, 2.6), (x0, -.5, 1.4), 300, 4, (.9, .92, 1))
    light(c, 'Hall light', (x0 + 11, .1, 3.3), (x0 + 11, .1, 0), 420, 5, (1, .88, .75)); light(c, 'Hall end light', (x0 + 15.6, .1, 2.8), (x0 + 12, .1, .8), 190, 2, (1, .9, .8)); light(c, 'Bath mirror light', (x0 - 1.4, 5.2, 3.2), (x0 - 1.4, 2.4, 1.3), 190, 2, (1, .93, .84))
    return dict(shut=shut, niche=nb, sides=ns, crack=crack)


def laundry_cart(c):
    e = empty('Laundry cart', c, (BX + CART0[0], CART0[1], 0)); can = color('Cart canvas', '2667FF'); rim = color('Cart rim', 'D9E2EC', metal=.7, rough=.3); W, D, H_ = 1.5, 1.38, .62
    parts = [box('Cart base', c, (W, D, .05), (0, 0, .2), can, e)] + [box('Cart side', c, (W, .04, H_), (0, a * (D / 2), .2 + H_ / 2), can, e) for a in (-1, 1)] + [box('Cart end', c, (.04, D, H_), (a * W / 2, 0, .2 + H_ / 2), can, e) for a in (-1, 1)]
    for o in parts: o['solid'] = True
    dec = [cyl('Cart rim', c, .03, W, (0, a * D / 2, .2 + H_), rim, e, axis='X', verts=10) for a in (-1, 1)] + [cyl('Cart rim', c, .03, D, (a * W / 2, 0, .2 + H_), rim, e, axis='Y', verts=10) for a in (-1, 1)]
    dec += [label(c, 'Cart text', 'LAUNDRY', (0, -D / 2 - .03, .55), .25, color('Prop white', 'FFFFFF'), e, rotation=FRONT), label(c, 'Cart text', 'LAUNDRY', (W / 2 + .03, 0, .55), .2, color('Prop white', 'FFFFFF'), e, rotation=(math.pi / 2, 0, math.pi / 2))]
    for a in (-1, 1):
        for b in (-1, 1): dec += [cyl('Cart wheel', c, .09, .06, (a * W * .42, b * D * .4, .09), color('Cone dark', '14161C'), e, axis='Y', verts=14), cyl('Cart fork', c, .02, .1, (a * W * .42, b * D * .4, .16), rim, e, verts=6)]
    nc(dec); rnd = random.Random(9)
    for k in range(16): q = sock(c, k, e); q.location = (rnd.uniform(-.58, .58), rnd.choice((-1, 1)) * rnd.uniform(.34, .58), rnd.uniform(.6, .84)); q.rotation_euler = (rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0, 6))
    return e


def sock(c, k, parent=None):
    h, g = (('E63946', 'FFFFFF'), ('FFD23F', '7B2CBF'), ('2EC4B6', 'FFFFFF'), ('FF70A6', '3A86FF'), ('8AC926', 'FFD23F'))[k % 5]; e = empty('Sock', c, (0, 0, 0), parent); a, b = color('Sock ' + h, h, rough=.9), color('Sock ' + g, g, rough=.9)
    for j in range(4): box('Sock leg', c, (.1, .07, .07), (0, 0, .12 - .068 * j), (a, b)[j % 2], e)
    box('Sock foot', c, (.2, .075, .09), (.05, 0, -.15), a, e, bevel=.03); box('Sock toe', c, (.05, .08, .09), (.15, 0, -.15), b, e, bevel=.03); return nc([e])[0]


def ride(c, name, x, y, yaw, hexs, suv=False, plate='CAMPUS'):
    """a chunky car, nose along local -Y; body pieces are solid, the rest is decoration. Returns (root, headlight glows)"""
    e = empty(name, c, (PX + x, y, 0)); e.rotation_euler.z = yaw; m = color('Car ' + hexs, hexs, rough=.22, metal=.25); dk = color('Car trim', '101218', rough=.3); gold = color('Bath gold', 'F0B429', metal=.6, rough=.25); L = 4.2 if suv else 3.6; W = 1.9 if suv else 1.75; z0, z1 = (.34, 1.05) if suv else (.26, .8)
    bd = [box(name + ' body', c, (W, L, z1 - z0), (0, 0, (z0 + z1) / 2), m, e, bevel=.07)]
    if suv: bd += [box(name + ' roof', c, (W - .12, 2.75, .12), (0, .6, 2.08), m, e, bevel=.04), box(name + ' cabin rear', c, (W - .12, .2, 1.0), (0, 1.9, 1.55), m, e), *[box(name + ' pillar', c, (.1, .12, 1.0), (a * (W / 2 - .11), -.72, 1.55), m, e) for a in (-1, 1)]]
    else: bd += [box(name + ' cabin', c, (W - .2, 1.6, .5), (0, .55, z1 + .25), m, e, bevel=.1)]
    for o in bd: o['solid'] = True
    gl = color('Car glass', '173B73', rough=.08); d = []
    if suv: d += [box(name + ' side glass', c, (.03, 2.4, .78), (a * (W / 2 - .07), .6, 1.56), gl, e) for a in (-1, 1)] + [box(name + ' inside', c, (W - .3, .05, .95), (0, .35, 1.52), color('Car inside', '1A1030'), e), box(name + ' dash', c, (W - .25, .9, .06), (0, -.3, 1.07), dk, e)]
    else: d += [box(name + ' windshield', c, (W - .34, .05, .42), (0, -.27, z1 + .24), gl, e, rot=(-.25, 0, 0)), *[box(name + ' side glass', c, (.03, 1.2, .3), (a * (W / 2 - .095), .55, z1 + .27), gl, e) for a in (-1, 1)]]
    for a in (-1, 1):
        for b in (-1, 1):
            r = .42 if suv else .34; d += [cyl(name + ' wheel', c, r, .26, (a * (W / 2 - .06), b * L * .31, r), dk, e, axis='X', verts=22), cyl(name + ' rim', c, r * .6, .28, (a * (W / 2 - .055), b * L * .31, r), gold, e, axis='X', verts=10)]
    d += [box(name + ' grille', c, (W * .5, .05, .26), (0, -L / 2 - .01, z0 + .34), dk, e), box(name + ' bumper', c, (W, .14, .16), (0, -L / 2 - .03, z0 + .06), color('Cart rim', 'D9E2EC', metal=.7, rough=.3), e, bevel=.04), box(name + ' plate', c, (.52, .03, .17), (0, -L / 2 - .12, z0 + .07), color('Prop white', 'FFFFFF'), e), label(c, name + ' plate text', plate, (0, -L / 2 - .14, z0 + .07), .12, color('Cone dark', '14161C'), e, rotation=FRONT)]
    d += [box(name + ' neon', c, (W - .3, L - .3, .03), (0, 0, .13), glow('Neon ' + ('purple' if suv else 'cyan'), 'B026FF' if suv else '22E1FF', 5), e)]
    hl = [cyl(name + ' headlight', c, .13, .05, (a * W * .37, -L / 2 - .02, z1 - .2), glow('Headlight warm', 'FFE7A0', 7), e, axis='Y', verts=18) for a in (-1, 1)]
    al = [box(name + ' alarm light', c, (.22, .06, .1), (a * W * .37, -L / 2 - .03, z1 - .42), glow('Alarm orange', 'FF7A00', 8), e) for a in (-1, 1)]
    nc(d + hl + al); return e, hl, al


def speakers(c, name, x, y, yaw=0.):
    e = empty(name, c, (PX + x, y, 0)); e.rotation_euler.z = yaw; bodym = color('Speaker box', '1C2440'); cone_ = color('Cone dark', '14161C'); grey = color('Speaker cone', '3D4A75'); b = box(name + ' box', c, (2.3, 1.0, 3.6), (0, 0, 1.85), bodym, e, bevel=.04); b['solid'] = True; cy, go, cn = [], [], []
    d = [box(name + ' edge', c, (2.36, .04, .06), (0, -.51, z), color('Bath gold', 'F0B429', metal=.6, rough=.25), e) for z in (.07, 1.3, 2.5, 3.64)]
    for k, (cx, cz, r) in enumerate(((-.55, .68, .48), (.55, .68, .48), (-.55, 1.9, .48), (.55, 1.9, .48), (-.55, 3.07, .42), (.55, 3.07, .42))):
        d.append(cyl(name + ' well', c, r, .04, (cx, -.51, cz), cone_, e, axis='Y', verts=32)); q = cyl(name + ' cone', c, r * .78, .05, (cx, -.54, cz), grey, e, axis='Y', verts=28); cn.append(q); d += [q, sphere(name + ' cap', c, r * .3, (cx, -.56, cz), cone_, e, scale=(1, .5, 1), segs=14)]
        cy.append(rig.torus(name + ' LED', c, r, .035, (cx, -.54, cz), glow('LED pink', 'FF3EA5', 3) if k % 4 in (0, 3) else glow('LED cyan', '22E1FF', 4), e, rot=(math.pi / 2, 0, 0), seg=36)); go.append(rig.torus(name + ' LED gold', c, r, .055, (cx, -.55, cz), glow('LED gold', 'FFB400', 9), e, rot=(math.pi / 2, 0, 0), seg=36))
    nc(d + cy + go); return e, cn, cy, go


def lot(c):
    s = 'lot'; solid('Lot asphalt', c, (64, 50, .15), (PX, 8, -.09), color('Lot asphalt', '2A2F52', rough=.55)); ye = color('Lot paint', 'FFC02E'); o = []
    for k in range(9): o.append(box('Lot line', c, (.12, 5.2, .012), (PX - 12 + 3.0 * k, 2.2, .0), ye))
    o += [box('Lot line long', c, (27, .12, .012), (PX, 4.85, .0), ye), box('Lot arrow', c, (.3, 2.2, .012), (PX + 1.5, -4.8, .0), color('Prop white', 'FFFFFF'))] + [cyl('Puddle', c, r, .012, (PX + x, y, .0), color('Puddle', '3E56C4', rough=.04), verts=26) for x, y, r in ((-6.4, 2.6, .8), (6.6, .9, .7))]
    nc(o)
    kerb = [solid('Lot kerb', c, (34, .5, .22), (PX, 7.1, .11), color('Lot kerb', 'C9CEE8'))]; hedge = [box('Lot hedge', c, (2.6, .7, .9), (PX - 14 + 2.8 * k, 7.7, .5), color('Hedge', '1E8E4E'), bevel=.12) for k in range(11)]; nc(hedge); tag(kerb + hedge, s, 'dressing', 'hedge')
    sign = [solid('Neon pole', c, (.2, .2, 4.6), (PX - 3.3, 6.2, 2.3), color('Speaker box', '1C2440')), nc(box('Neon board', c, (4.3, .2, 1.5), (PX - 3.3, 6.1, 4.4), color('Neon board', '2B0A57'))), nc(label(c, 'Neon text', 'MILLER HALL', (PX - 3.3, 5.98, 4.7), .55, glow('Neon pink text', 'FF3EA5', 6), rotation=FRONT)), nc(label(c, 'Neon text', 'STUDENT PARKING', (PX - 3.3, 5.98, 4.14), .33, glow('LED cyan', '22E1FF', 4), rotation=FRONT))]
    tag(sign, s, 'dressing', 'neon-sign')
    for k, px in enumerate((-9.5, 9.6)): tag(V.lamppost(c, PX + px, 5.6), s, 'dressing', 'lamp-%d' % k)
    tr = [cyl('Truss', c, .05, 5.4, (PX + a * 8.0, 5.2, 2.7), color('Cart rim', 'D9E2EC', metal=.7, rough=.3), verts=8) for a in (-1, 1)]; tr += string_lights(c, (PX - 8, 5.2, 5.3), (PX, 5.4, 5.3), n=20, sag=.5) + string_lights(c, (PX, 5.4, 5.3), (PX + 8, 5.2, 5.3), n=20, sag=.5); tag(nc(tr), s, 'dressing', 'party-lights')
    VV.made(); VV.town(c, PX, 15.5, -.05, width=36, rows=2, seed=45, night=True, store='TACOS', lawn='1F7A4D'); tag(VV.made(), s, 'wall_detail', 'town')
    # the dorm behind the camera side, seen in reverse angles
    y = -11.; fac = [solid('Lot dorm', c, (30, .8, 9), (PX, y - .4, 4.5), color('Dorm brick', 'A5432F'))] + nc([box('Lot dorm window', c, (1.5, .06, 1.6), (PX - 12 + 3.4 * i, y + .03, 2.2 + 2.9 * j), glow('Dorm window glow', 'FFB941', 4.)) for i in range(8) for j in range(3)]); tag(fac, s, 'dressing', 'dorm')
    light(c, 'Lot key', (PX - 2.5, -7.2, 5.5), (PX, .2, 1.3), 2500, 6, (1, .88, .74)); light(c, 'Lot rim violet', (PX - 7, 6.5, 6), (PX, 0, 1.4), 2300, 5, (.62, .32, 1)); light(c, 'Lot rim cyan', (PX + 7, 6.5, 6), (PX, 0, 1.4), 2200, 5, (.2, .85, 1)); light(c, 'Lot fill', (PX + 6, -6, 4), (PX, 1, 1.4), 1100, 7, (1, .6, .85)); light(c, 'Lot back pink', (PX, 3.5, 5.6), (PX, 8, 1), 1400, 8, (1, .35, .7))


def kitchen(c):
    s = 'kitchen'; x0 = KX; wall = color('Kitchen mustard', 'E8A317'); teal = color('Kitchen teal', '0E8F8A'); cream = color('Kitchen cream', 'FFF1D6'); red = color('Kitchen red', 'D62839'); wood = color('Kitchen wood', '9C5A2B'); gold = color('Bath gold', 'F0B429', metal=.6, rough=.25)
    solid('kitchen floor', c, (8, 8, .15), (x0, -.8, -.09), color('Kitchen floor', 'F7E3BE')); nc([box('Kitchen tile', c, (.8, .8, .012), (x0 - 3.6 + .8 * i, -4.4 + .8 * j, .006), red) for i in range(10) for j in range(10) if (i + j) % 2])
    tag(solid('kitchen back wall', c, (8, .2, 3.8), (x0, 2.7, 1.9), wall), s, 'wall_surface', None)
    for a in (-1, 1): tag(solid('kitchen side wall', c, (.2, 8, 3.8), (x0 + 3.9 * a, -.8, 1.9), wall), s, 'wall_surface', None)
    tag(solid('kitchen front wall', c, (8, .2, 3.8), (x0, -4.8, 1.9), wall), s, 'wall_surface', None); nc(box('kitchen ceiling', c, (8, 8, .1), (x0, -.8, 3.85), cream))
    tag([solid('Kitchen counter', c, (4.6, .7, .9), (x0 - 1.4, 2.2, .45), teal), nc(box('Kitchen counter top', c, (4.7, .78, .07), (x0 - 1.4, 2.18, .93), cream))] + nc([box('Kitchen drawer', c, (.7, .03, .6), (x0 - 3.3 + .78 * k, 1.84, .45), color('Kitchen teal light', '19B5AE')) for k in range(6)]), s, 'dressing', 'counter')
    tag(nc([box('Kitchen cupboard', c, (.95, .4, .9), (x0 - 3.2 + 1.0 * k, 2.4, 2.75), teal) for k in (0, 1)] + [box('Kitchen cupboard door', c, (.8, .03, .75), (x0 - 3.2 + 1.0 * k, 2.19, 2.75), color('Kitchen teal light', '19B5AE')) for k in (0, 1)]), s, 'dressing', 'cupboards')
    tag(nc([box('Kitchen window', c, (1.5, .05, 1.2), (x0 - .55, 2.58, 2.25), glow('Night window', '3D3BD9', 1.6)), sphere('Kitchen moon', c, .16, (x0 - .2, 2.54, 2.55), glow('Moon', 'FFF3C4', 4), segs=14)] + [box('Window bar', c, (1.6, .08, .07), (x0 - .55, 2.54, z), cream) for z in (1.63, 2.25, 2.87)] + [box('Window bar', c, (.07, .08, 1.3), (x0 - .55 + a, 2.54, 2.25), cream) for a in (-.77, 0, .77)] + [box('Kitchen curtain', c, (.12, .08, 1.3), (x0 - .55 + a * (.95 - .12 * k), 2.48, 2.25), red if k % 2 else cream) for a in (-1, 1) for k in range(3)]), s, 'wall_detail', 'window')
    tag([solid('Kitchen fridge', c, (1.1, .9, 2.1), (x0 + 2.9, 2.1, 1.05), color('Fridge mint', '7AD9C0', rough=.3)), nc(box('Fridge line', c, (1.1, .02, .04), (x0 + 2.9, 1.64, 1.4), teal)), nc(cyl('Fridge handle', c, .03, .5, (x0 + 2.5, 1.6, 1.05), gold)), nc(box('Report card', c, (.42, .02, .5), (x0 + 2.95, 1.63, 1.72), color('Prop white', 'FFFFFF'))), nc(label(c, 'Report card text', 'MICHAEL', (x0 + 2.95, 1.61, 1.87), .1, red, rotation=FRONT)), nc(label(c, 'Report card grade', 'A+', (x0 + 2.95, 1.61, 1.67), .26, red, rotation=FRONT))], s, 'dressing', 'fridge')
    tag([nc(box('Stove top', c, (.9, .6, .04), (x0 + .35, 2.15, .98), color('Cone dark', '14161C'))), nc(cyl('Soup pot', c, .26, .3, (x0 + .35, 2.15, 1.15), red)), nc(cyl('Soup lid', c, .27, .04, (x0 + .35, 2.15, 1.32), gold))], s, 'dressing', 'stove')
    tag(nc([cyl('Kitchen clock', c, .26, .05, (x0 + 1.2, 2.57, 2.75), cream, axis='Y', verts=28), rig.torus('Clock ring', c, .26, .03, (x0 + 1.2, 2.55, 2.75), red, None, rot=(math.pi / 2, 0, 0), seg=28), box('Clock hand', c, (.025, .02, .17), (x0 + 1.2, 2.53, 2.82), color('Cone dark', '14161C')), box('Clock hand', c, (.12, .02, .025), (x0 + 1.25, 2.53, 2.75), color('Cone dark', '14161C'))]), s, 'wall_detail', 'clock')
    for k, (px, h) in enumerate(((-1.7, 'E63946'), (-2.2, '8AC926'))): tag(nc([cyl('Plant pot', c, .13, .2, (x0 + px, 2.15, 1.07), color('Pot ' + h, 'D2691E')), sphere('Plant', c, .22, (x0 + px, 2.15, 1.32), color('Hedge', '1E8E4E'), segs=10)]), s, 'dressing', 'plant-%d' % k)
    tag(nc([cyl('Jar', c, .08, .2, (x0 - 3.2 + .22 * k, 2.2, 1.07), color('Jar ' + h, h)) for k, h in enumerate(('FF70A6', 'FFD23F', '3A86FF'))]), s, 'dressing', 'jars')
    tb = [solid('Mom table', c, (2.3, .9, .08), (x0, -.45, .74), wood)] + [solid('Mom table leg', c, (.09, .09, .7), (x0 + a, -.45 + b, .35), wood) for a in (-1.05, 1.05) for b in (-.35, .35)] + nc([box('Table runner', c, (.9, .92, .012), (x0 + .45, -.45, .787), red), cyl('Mug', c, .07, .15, (x0 + .3, -.6, .86), color('Cup 3A86FF', '3A86FF')), cyl('Fruit bowl', c, .16, .09, (x0 + .95, -.35, .83), color('Prop white', 'FFFFFF'), r2=.24)] + [sphere('Fruit', c, .08, (x0 + .95 + .1 * math.cos(k * 2.1), -.35 + .1 * math.sin(k * 2.1), .93), color('Fruit ' + h, h), segs=10) for k, h in enumerate(('FF7A00', 'E63946', 'FFD23F'))])
    tag(tb, s, 'dressing', 'table')
    tag(nc([cyl('Pendant cord', c, .012, .9, (x0, .1, 3.4), gold), V.cone('Pendant shade', c, .34, .1, .26, (x0, .1, 2.9), red), sphere('Pendant bulb', c, .09, (x0, .1, 2.77), glow('Mirror bulb', 'FFE9A8', 5.), segs=10)]), s, 'dressing', 'pendant')
    light(c, 'Kitchen key', (x0 - 1.6, -4.0, 3.2), (x0, .4, 1.2), 330, 3, (1, .9, .75)); light(c, 'Kitchen rim', (x0 + 2.8, 1.4, 3.4), (x0, .3, 1.3), 210, 2, (1, .55, .35)); light(c, 'Kitchen back', (x0 - 1, .2, 3.3), (x0 - .5, 2.6, 1.6), 190, 3, (1, .85, .6))


# ------------------------------------------------------------------ cast
def neck_chain(c, act, n, r=.036, w=.2, drop=.3, big=False):
    """thick gold links in a U on the chest; returns the root"""
    td = .15; e = empty(n + ' gold chain', c, (0, 0, 0), act['Torso']); gold = color('Chain gold', 'FFB81C', metal=.85, rough=.2); N = 17
    for k in range(N):
        a = math.pi * k / (N - 1); rig.torus(n + ' chain link', c, r, r * .34, (w * math.cos(a), -td - .018, .59 - drop * math.sin(a)), gold, e, rot=(math.pi / 2, 0, 0) if k % 2 == 0 else (math.pi / 2, .9, 0), seg=12)
    return e


def new_cast():
    h = rig.srgb; mk = rig.CAST['Michael']; tank = dict(shirt=h('FFFFFF'), sleeves='short', pants=h('1B2A6B'), pants_kind='denim', pants_len='long')
    rig.SKIN['Big'] = rig.SKIN['Mike'] = rig.SKIN['Michael']
    rig.CAST['Big'] = dict(face='michael', hair='locs', hair_col=h('17110d'), shoes=h('E0A020'), sole=h('F4F1E8'), shoe_h=.2, tall=TALL, **tank)
    rig.CAST['Mike'] = dict(face='michael', hair='afro', hair_col=h('17110d'), glasses=True, shoes=h('E0A020'), sole=h('F4F1E8'), shoe_h=.2, **tank)
    rig.SKIN['Mom'] = h('5A3522'); rig.CAST['Mom'] = dict(face='kc', hair='none', hair_col=h('17110d'), shirt=h('C77DFF'), sleeves='long', pants=h('8E44EC'), pants_kind='knit', pants_len='long', shoes=h('FF70A6'), sole=h('FFFFFF'), slippers=True)
    look = dict(D1=('8A5636', 'E63946', '1D3557', 'terry', 'lowcut'), D2=('E2B48F', '8AC926', '4A2C6B', 'toby', 'bedhead'), D3=('5A3420', 'FF70A6', 'F2EAD8', 'kc', 'waves'), D4=('C98F68', '3A86FF', '2B2D42', 'mrm', 'lowcut'), D5=('7A4A2B', 'FFD23F', '264653', 'mir', 'waves'), D6=('D79B74', '9B5DE5', '343A40', 'toby', 'locs'))
    for n, (skin, shirt, pants, fc, hair) in look.items():
        rig.SKIN[n] = h(skin); rig.CAST[n] = dict(face=fc, hair=hair, hair_col=h('1C130D'), shirt=h(shirt), sleeves='long' if n in ('D1', 'D3', 'D5') else 'short', pants=h(pants), pants_kind='canvas', pants_len='long', shoes=h('EFE6CF'), sole=h('FBFAF6'))
    cast = V.build_cast(['KC', 'Mir', 'Michael', 'Big', 'Mike', 'Mom', *DN], {}); X = {}; cc = lambda n: cast[n]['Root'].users_collection[0]
    for n in DN: cast[n]['Root']['qa_background_extra'] = True; cast[n]['Root']['qa_outfit_id'] = n + '-outfit'
    # tank tops: bare arms, white straps
    for n in ('Big', 'Mike'):
        c = cc(n); skin = bpy.data.materials[n + '_Skin']; wh = color('Tank white', 'F7F7FF', rough=.85)
        for s in 'RL':
            for o in cast[n]['Arm' + s].children_recursive:
                if o.type == 'MESH' and 'ArmRMesh' in o.name or o.type == 'MESH' and 'ArmLMesh' in o.name:
                    for k in range(len(o.data.materials)): o.data.materials[k] = skin
        T = cast[n]['Torso']
        for s in (-1, 1): box(n + ' shoulder skin', c, (.115, .312, .16), (s * .248, 0, .527), skin, T, bevel=.01)
        box(n + ' neck skin', c, (.2, .312, .07), (0, 0, .572), skin, T, bevel=.01); box(n + ' belt', c, (.62, .32, .07), (0, 0, .03), color('Cone dark', '14161C'), T); box(n + ' buckle', c, (.13, .03, .08), (0, -.165, .03), color('Chain gold', 'FFB81C', metal=.85, rough=.2), T)
    # Michael Foe Nem: long dreads with gold beads, a chain you can read from the street, bandana
    c = cc('Big'); H = cast['Big']['Head']; hc = bpy.data.materials['Big_Hair']; gold = color('Chain gold', 'FFB81C', metal=.85, rough=.2); rnd = random.Random(8); dr = []
    for o in [o for o in H.children_recursive if o.name.startswith('Big_Loc') and 'Bun' not in o.name]: bpy.data.objects.remove(o, do_unlink=True)
    for k in range(26):
        a = math.radians(-118 + 236 * k / 25); R_ = .2; L = rnd.uniform(.4, .56) if abs(a) > .9 else rnd.uniform(.46, .62); e = empty('Big dread %02d' % k, c, (math.sin(a) * R_, math.cos(a) * R_, .33), H); cyl('Big dread loc', c, .033, L, (0, 0, -L / 2), hc, e, verts=9); rig.torus('Big dread bead', c, .034, .012, (0, 0, -L + .05), gold, e, seg=10); e.rotation_euler = (math.cos(a) * .16, -math.sin(a) * .2, 0); e['rest'] = tuple(e.rotation_euler); e['ang'] = a; dr.append(e)
    for k in range(14): a = k * math.tau / 14; cyl('Big top loc', c, .036, .2, (.1 * math.cos(a), .03 + .1 * math.sin(a), .4), hc, H, verts=9, rot=(-math.sin(a) * 1.1, math.cos(a) * 1.1, 0))
    cyl('Big bandana', c, .207, .055, (0, 0, .315), color('Bandana red', 'E01030'), H, verts=30); X['dreads'] = dr
    T = cast['Big']['Torso']; ch = neck_chain(c, cast['Big'], 'Big', .05, .23, .24); pl = empty('Big pendant', c, (0, -.2, .2), T); gl = glow('Letter gold', 'FFB400', 2.2)
    box('Pendant plate', c, (.66, .03, .37), (0, 0, 0), color('Pendant black', '0B0B12', rough=.2), pl, bevel=.02); box('Pendant rim', c, (.71, .02, .42), (0, .008, 0), gold, pl, bevel=.03)
    for k in range(26): u = k / 26 * 2.16; q = (u - .33, .205) if u < .66 else (.35, .205 - (u - .66)) if u < 1.08 else (.33 - (u - 1.08), -.205) if u < 1.74 else (-.35, -.205 + (u - 1.74)); sphere('Pendant diamond', c, .017, (q[0], -.012, q[1]), glow('Diamond', 'DFF6FF', 3), pl, segs=8)
    X['letters'] = []
    for word, z, sz, st in (('BIG', .085, .2, .15), ('MICHAEL', -.09, .135, .089)):
        for k, chh in enumerate(word):
            x = (k - (len(word) - 1) / 2) * st; l = label(c, 'Pendant letter', chh, (x, -.03, z), sz, gl, pl, rotation=FRONT); l.data.extrude = .012; X['letters'].append(l)
    X['pendant'] = [ch, pl]
    X['glasses'] = [o for o in cast['Mike']['Root'].children_recursive if '_Gl' in o.name]
    # Mir: gift chain, snapback, shades, socks
    c = cc('Mir'); X['mirchain'] = neck_chain(c, cast['Mir'], 'Mir', .034, .17, .25); H = cast['Mir']['Head']; q = empty('Mir snapback', c, (0, 0, .3), H); red = color('Bandana red', 'E01030'); cyl('Snapback crown', c, .232, .17, (0, .005, .085), red, q, r2=.2, verts=30); box('Snapback bill', c, (.34, .2, .03), (.13, -.25, .03), red, q, bevel=.012, rot=(.08, 0, .45)); label(c, 'Snapback text', 'KON', (0, -.235, .09), .12, gold, q, rotation=FRONT); X['snap'] = q
    X['socks'] = []
    for k, (par, loc, rot) in enumerate((('Head', (.07, -.03, .47), (1.3, .4, .5)), ('Torso', (-.3, -.1, .66), (1.4, 0, .4)), ('ArmL', (.12, -.17, -.25), (.2, .4, 1.5)), ('LegR', (-.1, -.19, -.15), (0, .3, 1.5)), ('Torso', (.12, -.19, .12), (.1, -.5, 1.4)))): o = sock(c, k, cast['Mir'][par]); o.location = loc; o.rotation_euler = rot; X['socks'].append(o)
    # Mom: bonnet, hoops, robe, sleeves that roll up
    c = cc('Mom'); a = cast['Mom']; H = a['Head']; bon = color('Bonnet', 'E0218A', rough=.35); sphere('Mom bonnet', c, .262, (0, .06, .45), bon, H, scale=(1, 1, .8), segs=26); rig.torus('Mom bonnet band', c, .212, .03, (0, .01, .345), color('Bonnet band', 'FFD23F'), H, rot=(-.08, 0, 0), seg=30); sphere('Mom bonnet bow', c, .055, (0, -.21, .37), color('Bonnet band', 'FFD23F'), H, segs=10)
    for s in (-1, 1): rig.torus('Mom hoop', c, .05, .012, (.2 * s, -.02, .08), gold, H, rot=(0, math.pi / 2, 0), seg=18)
    T = a['Torso']; rb = color('Mom robe trim', 'FFF1D6')
    for s in (-1, 1): box('Mom robe lapel', c, (.07, .02, .46), (.085 * s, -.158, .37), rb, T, bevel=0, rot=(0, .28 * s, 0))
    box('Mom robe belt', c, (.63, .33, .07), (0, 0, .12), color('Bonnet', 'E0218A', rough=.35), T); X['sleeves'] = []
    for s in 'RL':
        o = box('Mom rolled sleeve', c, (.34, .34, .13), (0, 0, -.43), rb, a['Arm' + s], bevel=.035); sk = box('Mom forearm', c, (.306, .306, .26), (0, 0, -.31), bpy.data.materials['Mom_Skin'], a['Arm' + s], bevel=.01); X['sleeves'].append((o, sk))
    for n, x in cast.items(): V.mark_actor(x, n)
    # the reflection: head and shoulders only, not an actor (it lives inside the windshield)
    rig.SKIN['Refl'] = rig.SKIN['Big']; rig.CAST['Refl'] = dict(rig.CAST['Big']); f = rig.build('Refl', coll('EP45 reflection'), seed=1); c = f['Root'].users_collection[0]
    for n in ('LegR', 'LegL'):
        for o in [*f[n].children_recursive, f[n]]: bpy.data.objects.remove(o, do_unlink=True)
    for o in [o for o in f['Head'].children_recursive if o.name.startswith('Refl_Loc') and 'Bun' not in o.name]: bpy.data.objects.remove(o, do_unlink=True)
    sk = bpy.data.materials['Refl_Skin']; hc = bpy.data.materials['Refl_Hair']
    for s in 'RL':
        for o in f['Arm' + s].children_recursive:
            if o.type == 'MESH':
                for k in range(len(o.data.materials)): o.data.materials[k] = sk
    for k in range(26): an = math.radians(-118 + 236 * k / 25); L = .5; e = empty('Refl dread', c, (math.sin(an) * .2, math.cos(an) * .2, .33), f['Head']); cyl('Refl dread loc', c, .033, L, (0, 0, -L / 2), hc, e, verts=8); e.rotation_euler = (math.cos(an) * .16, -math.sin(an) * .2, 0)
    cyl('Refl bandana', c, .207, .055, (0, 0, .315), color('Bandana red', 'E01030'), f['Head'], verts=30)
    X['wink'] = [box('Wink lid', c, (.085, .012, .12), (.066, -.196, .215), sk, f['Head'], bevel=.004, rot=(0, 0, .32)), box('Wink line', c, (.07, .014, .016), (.066, -.201, .2), color('Cone dark', '14161C'), f['Head'], bevel=0, rot=(0, 0, .32))]
    nc([f['Root']]); X['refl'] = f
    return cast, X


# ------------------------------------------------------------------ lenses
mk_ = lambda sid, x0: (lambda p, q, l: dict(set=sid, fixed=((x0 + p[0], p[1], p[2]), (x0 + q[0], q[1], q[2]), l)))
b_, p_, u_, k_ = mk_('bathroom', BX), mk_('lot', PX), mk_('lounge', 0.), mk_('kitchen', KX)
SHOTS = {
    'L01': [(WIDE, 'Big', None, b_((.02, -4.3, 1.2), (.06, .0, 1.12), 19)), (TRACK, 'Big', None, b_((-.3, -.55, 1.75), (-1.35, 4.2, 1.45), 23)), (WIDE, 'Big', None, b_((.1, -5.3, .85), (.0, -1.0, 1.15), 24))],
    'L02': [(TRACK, 'Mir', None, u_((-2.0, -4.2, 1.5), (-5.0, -1.0, 1.5), 24)), (ECU, 'Mir', None, u_((-3.75, -3.0, 1.75), (-5.2, -1.25, 1.7), 33)), (TRACK, 'Mir', None, u_((-1.3, -3.6, 1.75), (-4.75, -.75, 1.35), 25))],
    'L02b': [(WIDE, 'KC', None, u_((-3.0, -2.6, 1.4), (-3.75, .4, 1.2), 28))],
    'L03': [(ECU, 'Michael', None, u_((-1.9, -3.1, 1.5), (-2.05, -.8, 1.3), 33)), (TRACK, 'Michael', None, u_((-1.0, -3.9, 1.5), (-2.9, -.4, 1.25), 26))],
    'L03b': [(WIDE, 'Michael', None, u_((-1.8, -4.6, 1.2), (-2.3, -.6, 1.2), 26)), (ECU, 'Michael', None, u_((-2.3, -2.9, 1.5), (-2.05, -.8, 1.33), 34))],
    'L04': [(TRACK, 'Mir', None, b_((-1.4, 4.6, 2.0), (-1.4, 2.35, 1.24), 19)), (ECU, 'Mir', None, b_((-.55, 4.4, 1.9), (-.7, 2.35, 1.38), 27)), (WIDE, 'Mir', None, b_((-.75, 4.6, 2.05), (-1.3, 2.35, 1.26), 19)), (TRACK, 'Mir', None, b_((-1.75, 4.65, 1.95), (-1.3, 2.35, 1.24), 19))],
    'L05': [(WIDE, 'Mir', None, b_((.7, -4.6, 1.3), (.35, -.8, 1.08), 27)), (ECU, 'Mir', None, b_((.55, -3.9, 1.45), (.3, -1.9, 1.28), 32))],
    'L05b': [(TRACK, 'KC', None, b_((1.2, -4.5, 1.45), (1.95, -2.0, 1.25), 29)), (WIDE, 'Mir', None, b_((.45, -4.7, 1.25), (-.1, -.6, 1.15), 26))],
    'L06': [(TRACK, 'Big', None, b_((.1, -3.3, .75), (.05, -.1, 1.2), 25)), (ECU, 'Big', None, b_((.3, -2.35, 1.5), (.05, -.2, 1.42), 30))],
    'L06b': [(TRACK, 'Mir', None, b_((-.97, -3.7, 1.45), (-.95, -.3, 1.35), 30))],
    'L07': [(ECU, 'Big', None, b_((-.5, -4.7, 1.45), (-.42, -1.2, 1.3), 27)), (WIDE, 'Big', None, b_((-1.9, -5.1, 2.7), (.25, -1.2, 1.05), 20)), (TRACK, 'Mir', None, b_((15.7, -.55, 2.2), (11.5, .1, .95), 21))],
    'L07b': [(WIDE, 'Big', None, b_((.75, -5.0, 1.15), (.75, -1.2, 1.3), 25)), (TRACK, 'KC', None, b_((.7, -3.9, 1.5), (.7, -1.1, 1.42), 27))],
    'L08': [(WIDE, 'Big', None, b_((.75, -5.1, 1.0), (.65, -1.2, 1.1), 25)), (TRACK, 'Big', None, b_((-.75, -5.5, 1.5), (-.75, -1.2, 1.25), 25)), (ECU, 'Mir', None, b_((-1.75, -3.9, 1.45), (-2.0, -1.7, 1.2), 31))],
    'L09': [(WIDE, 'Big', None, p_((.1, -4.6, .9), (.1, -.2, 1.22), 22)), (ECU, 'Big', None, p_((.5, -3.3, 1.15), (.1, -.5, 1.3), 27)), (TRACK, 'Big', None, p_((-.35, -3.7, .5), (.08, -.4, 1.32), 20))],
    'L09b': [(WIDE, 'Big', None, p_((-3.9, -5.0, 1.45), (-1.95, -1.0, 1.1), 26)), (TRACK, 'Big', None, p_((.75, -4.1, 1.45), (.45, -.5, 1.3), 23)), (WIDE, 'Big', None, p_((1.5, -5.2, 2.5), (.1, .2, 1.1), 23))],
    'L10': [(ECU, 'KC', None, p_((2.1, -4.86, 1.5), (2.15, -1.9, 1.2), 28)), (WIDE, 'Mom', None, k_((.35, -3.1, 1.6), (.02, .4, 1.22), 28)), (ECU, 'Mom', None, k_((.35, -1.75, 1.55), (.02, .5, 1.36), 32))],
    'L10b': [(WIDE, 'KC', None, p_((4.2, -4.6, 1.75), (3.6, -.7, 1.1), 26)), (TRACK, 'KC', None, p_((4.75, -3.9, 2.15), (3.85, -.75, 1.0), 25))],
    'L10c': [(WIDE, 'Mom', None, k_((.5, -3.0, 1.35), (.0, .4, 1.22), 29)), (ECU, 'KC', None, p_((4.3, -3.45, 1.25), (4.15, -1.25, .93), 32))],
    'L11': [(TRACK, 'KC', None, p_((-2.1, -4.7, .9), (.62, -1.2, 1.0), 20)), (WIDE, 'KC', None, p_((-4.9, -5.9, 1.35), (-2.6, -1.3, 1.2), 20)), (TRACK, 'KC', None, p_((-4.95, -4.25, 1.67), (-4.45, .2, 1.32), 21))],
    'L11b': [(WIDE, 'Big', None, p_((-.6, -6.0, 1.5), (-1.85, .3, .72), 20)), (TRACK, 'Mike', None, p_((.35, -3.7, 1.3), (.1, -.5, 1.28), 26))],
    'L12': [(WIDE, 'Mike', None, p_((.1, -4.7, 1.15), (.1, -.5, 1.0), 29))],
    'L12b': [(TRACK, 'Mir', None, p_((-.25, -4.9, 3.0), (-.1, -1.7, .45), 25)), (WIDE, 'Mir', None, p_((-.1, -5.9, 1.75), (.1, -1.0, .95), 26))],
    'L13': [(TRACK, 'Mike', None, p_((-.1, -4.0, 1.4), (.05, -.5, 1.2), 28)), (WIDE, 'Mike', None, p_((-.2, -1.2, 1.62), (-.06, 2.6, .9), 21))],
}
SPLIT = {'L01': (37, 70), 'L02': (146, 187), 'L03': (at('L03', .5),), 'L03b': (at('L03b', .42),), 'L04': (499, 548, 590), 'L05': (at('L05', .52),), 'L05b': (at('L05b', .62),), 'L06': (at('L06', .56),), 'L07': (SPIN + 3, THROW), 'L07b': (978,),
         'L08': (LET + 12, TOSS + 13), 'L09': (at('L09', .34), at('L09', .68)), 'L09b': (SLAM + 14, at('L09b', .66)), 'L10': (RINGF + 23, at('L10', .62)), 'L10b': (SHADOW + 6,), 'L10c': (at('L10c', .62),), 'L11': (VAULT - 10, VAULT + 15), 'L11b': (POP,), 'L12b': (at('L12b', .5),), 'L13': (at('L13', .62),)}
STUNT = ('L01', 'L07', 'L07b', 'L08', 'L09b', 'L11', 'L11b', 'L13')
SETS = {'lounge': dict(kind='interior'), 'bathroom': dict(kind='interior'), 'kitchen': dict(kind='interior'), 'lot': dict(kind='exterior')}
CUTS = lambda lid: [ROWS[lid]['f0'] if lid != 'L01' else 1, *SPLIT.get(lid, ()), nxt(lid)]
SUV_ROOF = ((.55, 3.2, 2.25), (1.4, 4.6, 2.25))
RAP_ROOF = ((.18, 3.25, 2.25), SUV_ROOF[1])
# (line, zero-based shot) -> parking lot marks (x, y[, ground])
PTS = {
    ('L09', 0): RAP_ROOF,
    ('L09', 1): RAP_ROOF,
    ('L09', 2): ((-1.5, 2.5), (3., 4.25), (4.5, 5.25), (-1.25, 6.5)),
    ('L09b', 0): ((-2.25, 6.5), (0., 6.5), *SUV_ROOF),
    ('L09b', 1): ((.4, 3.9, 2.25), (1.22, 5.18, 2.25), (-2.45, 2.85)),
    ('L09b', 2): ((-2.25, 2.5), (-3.75, 3.5), (-2.25, 4.5)),
    ('L10', 0): ((1.1, 4.5, 2.25), (4., 1.75, 1.37)),
    ('L10b', 0): ((4., 1.75, 1.37), (.4, 3.9, 2.25), (3., 4.25), (5.5, 5.25)),
    ('L10b', 1): ((4., 1.75, 1.37), (.4, 3.9, 2.25), (4.5, 4.25), (2.75, 4.75)),
    ('L10c', 1): ((2.75, 4.25), (5.75, 5.75)),
    ('L11', 0): ((.4, 3.9, 2.25), (4., 1.75, 1.37)),
    ('L11', 1): ((4., 1.75, 1.37), (.4, 3.9, 2.25), (4., 5.)),
    ('L11', 2): ((0., 6.5), (-2.65, .2, 1.37), (-5.75, -.3)),
    ('L11b', 0): ((-1.75, 2.5), (-1.05, 4.25)),
    ('L11b', 1): SUV_ROOF,
    ('L12', 0): (*SUV_ROOF, (-.88, .52)),
    ('L12b', 0): ((-1., .5), (2.62, 4.)),
    ('L12b', 1): ((-1., -.75), (-.75, .75), (2.5, 2.5)),
    ('L13', 0): ((.4, 3.9, 2.25), (-.5, 6.)),
    ('L13', 1): ((.4, 3.9, 2.25), (-.25, 6.)),
}


# ------------------------------------------------------------------ blocking
GROOVE = []                              # (actor, f0, f1, style)
CARRY = []                               # hoist windows (f0, f1, a0, a1, g)


def blocking():
    S = []; L = lambda p: (p[0], p[1], 0); b = lambda x, y: (BX + x, y); p = lambda x, y: (PX + x, y)
    st = lambda q, t=None, yaw=None, **k: dict(kind=k.pop('kind', 'stand'), p0=L(q), yaw=yaw if yaw is not None else (face(q, t) if t else 0), **k)
    go = lambda kind, q, r, **k: dict(kind=kind, p0=L(q), p1=L(r), **k)
    flail = dict(ArmR=(-122, 50, 0), ArmL=(-82, -50, 0)); scared = dict(ArmR=(-118, -20, 0), ArmL=(-118, 20, 0))
    seg = lambda a, e, sid, m: S.append((a, e, sid, m))
    hold = dict(ArmL=(0, -90, 0), ArmR=(-18, 22, 0)); held = lambda: dict(kind='stand', p0=L(b(B0[0] + 1.1, B0[1] + .36)), yaw=0, z=.35, pose=dict(ArmR=(12, 2, 0), ArmL=(-50, -62, 0)))
    # ---- L01 hook: the poster, the mirror, the chase
    c = CUTS('L01'); bigH = dict(B0=(.3, -.4))['B0']; CARRY.append((1, c[1], 90, 90, bigH)); CARRY.append((END - 3, END + 1, 90, 90, bigH))
    seg(c[0], c[1], 'bathroom', dict(Big=st(b(*bigH), yaw=0, pose=dict(hold, Head=(0, 0, 10))), KC=dict(held(), p0=L(b(bigH[0] + 1.1, bigH[1] + .36))), Mir=dict(kind='stand', p0=L(b(*CART0)), yaw=0, z=0, pose=dict(ArmR=(-26, 0, 0), ArmL=(-20, -2, 0)))))
    seg(c[1], c[2], 'bathroom', dict(Big=go('walk', b(-1.4, 5.0), b(-1.4, 4.1), pose=dict(ArmR=(-96, 0, 24), ArmL=(-96, 0, -24))), Mir=dict(kind='flinch', p0=L(b(-.62, 1.92)), p1=L(b(-.3, 1.4)), yaw=150, at=7), KC=dict(kind='flinch', p0=L(b(-2.35, 1.75)), yaw=-150, at=9)))
    seg(c[2], c[3], 'bathroom', dict(Big=go('stomp', b(.0, 1.6), b(.0, -.6)), KC=go('sprint', b(1.35, .2), b(1.15, -3.0), linear=True, pose=scared), Mir=go('sprint', b(-1.3, .0), b(-1.1, -3.1), linear=True, pose=flail)))
    # ---- L02 lounge: Mir dances on the couch
    c = CUTS('L02'); CM = (-5.3, -1.25); KL, ML = (-3.06, .45), (-2.05, -.75); couch = lambda yaw=48, **k: dict(st(CM, yaw=yaw, **k), ground=.46); read = dict(ArmR=(-62, 0, 16), ArmL=(-62, 0, -16), Head=(14, 0, 0))
    lk = lambda **k: dict(dict(KC=st(KL, CM), Michael=st(ML, yaw=-30, pose=read)), **k)
    for k in range(3): seg(c[k], c[k + 1], 'lounge', lk(Mir=couch(yaw=(46, 40, 56)[k])))
    GROOVE.append(('Mir', c[0], c[3], 'hype'))
    c = CUTS('L02b'); dn = at('L02b', .45)
    seg(c[0], dn, 'lounge', lk(KC=st(KL, yaw=-40, pose=dict(ArmR=(-64, 12, 0))), Mir=couch(yaw=80))); seg(dn, c[1], 'lounge', lk(KC=st(KL, yaw=-18, pose=dict(ArmR=(-30, 26, 0), ArmL=(-34, -26, 0))), Mir=couch(yaw=96, pose=dict(ArmL=(-74, 0, 0), Torso=(16, 0, 0)))))
    c = CUTS('L03'); fold = dict(ArmR=(-66, 0, 34), ArmL=(-60, 0, -34))
    seg(c[0], c[1], 'lounge', dict(Michael=st(ML, yaw=-8, pose=dict(ArmR=(-28, 12, 0), ArmL=(-22, -10, 0))), KC=st(KL, ML), Mir=couch(yaw=80)))
    listen = dict(ArmR=(-8, 6, 0), ArmL=(-8, -6, 0), Head=(12, 0, 24))
    glance = c[2] - 16
    seg(c[1], glance, 'lounge', dict(Michael=st(ML, yaw=44, pose=listen), KC=st(KL, yaw=-72), Mir=couch(yaw=118)))
    seg(glance, c[2], 'lounge', dict(Michael=st(ML, yaw=44, pose=dict(listen, Head=(3, 0, 4))), KC=st(KL, yaw=-72), Mir=couch(yaw=118)))
    c = CUTS('L03b'); hop = at('L03b') + 1; att = dict(ArmR=(0, 2, 0), ArmL=(0, -2, 0), Torso=(-3, 0, 0), Head=(-3, 0, 0)); fix = dict(ArmR=(-128, 0, -26), ArmL=(-96, 0, 26), Head=(6, 0, 0))
    seg(c[0], c[0] + 22, 'lounge', dict(Michael=st(ML, yaw=0, pose=att), KC=st(KL, ML), Mir=couch(yaw=76))); seg(c[0] + 22, c[1], 'lounge', dict(Michael=st(ML, yaw=4, pose=dict(att, ArmR=(-6, 8, 0))), KC=st(KL, ML), Mir=couch(yaw=76)))
    seg(c[1], c[2], 'lounge', dict(Michael=st(ML, yaw=-6, pose=fix), KC=st(KL, ML), Mir=couch(yaw=76)))
    # ---- L04 three times in the mirror
    c = CUTS('L04'); MS, WS, KS = b(-.7, 2.1), b(-2.1, 2.12), b(-1.45, -1.3); wash = lambda a: dict(ArmR=(-90 + a, 0, 14), ArmL=(-90 - a, 0, -14), Torso=(3, 0, 0)); cr = dict(ArmR=(-58, 0, 40), ArmL=(-54, 0, -40))
    say = dict(ArmR=(-88, 0, -20), ArmL=(-150, -14, 0))
    glance = c[0] + 22
    seg(c[0], glance, 'bathroom', dict(Mir=st(MS, yaw=180, pose=say), Michael=st(WS, yaw=180, pose=wash(0)), KC=st(KS, yaw=176)))
    seg(glance, c[1], 'bathroom', dict(Mir=st(MS, yaw=180, pose=dict(say, Head=(0, 0, 20))), Michael=st(WS, yaw=180, pose=dict(wash(0), Head=(0, 0, -22))), KC=st(KS, yaw=176)))
    seg(c[1], c[2], 'bathroom', dict(Mir=st(MS, yaw=180, pose=dict(ArmR=(-104, 0, 24), ArmL=(-76, 0, -24), Torso=(6, 0, 0))), Michael=st(WS, yaw=180, pose=wash(6)), KC=st(KS, yaw=176)))
    seg(c[2], c[3], 'bathroom', dict(Mir=st(MS, yaw=180, pose=dict(ArmR=(-140, 0, 30), ArmL=(-112, 0, -30), Torso=(8, 0, 0))), Michael=st(WS, yaw=176, pose=dict(wash(-4), Head=(0, 0, -34))), KC=st(KS, yaw=176, pose=cr)))
    turn = b(-2.1, 1.94)
    seg(c[3], QUAKE, 'bathroom', dict(Mir=st(MS, yaw=186, pose=dict(ArmR=(-164, -22, 0), ArmL=(-126, 30, 0), Torso=(-6, 0, 0))), Michael=st(turn, yaw=150, pose=dict(ArmR=(-26, 18, 0), ArmL=(-26, -18, 0))), KC=st(b(-3.2, .2), yaw=160)))
    seg(QUAKE, c[4], 'bathroom', dict(Mir=dict(kind='flinch', p0=L(b(-.7, 1.92)), yaw=170, at=0), Michael=dict(kind='flinch', p0=L(turn), yaw=160, at=0), KC=dict(kind='flinch', p0=L(b(-3.2, .2)), yaw=120, at=0)))
    # ---- L05 nothing?! / who is that behind you
    c = CUTS('L05'); M5, K5 = b(.3, -1.9), b(2.08, -2.1)
    seg(c[0], c[1], 'bathroom', dict(Mir=go('stomp', b(-.3, 1.5), b(.25, -1.3), yaw=-10, pose=dict(ArmR=(-20, 30, 0), ArmL=(-20, -30, 0))), KC=st(b(2.25, -1.0), yaw=-40)))
    seg(c[1], c[2], 'bathroom', dict(Mir=st(M5, yaw=6, pose=dict(ArmR=(-70, 24, 0), ArmL=(-38, -24, 0))), KC=st(K5, yaw=-50)))
    c = CUTS('L05b')
    seg(c[0], c[1], 'bathroom', dict(KC=st(K5, yaw=-28, pose=dict(ArmR=(-100, 40, 0), ArmL=(-20, -10, 0), Head=(0, 0, -26))), Mir=st(M5, yaw=52)))
    seg(c[1], c[2], 'bathroom', dict(KC=st(b(2.0, -1.7), yaw=-60, pose=dict(ArmR=(-118, -20, 0), ArmL=(-118, 20, 0), Torso=(-10, 0, 0))), Mir=st(M5, yaw=10, pose=dict(ArmR=(-24, 5, 0), ArmL=(-34, -5, 0), Head=(0, 0, 30))), Big=go('stomp', b(-1.4, 2.3), b(-.98, .1), pose=dict(ArmR=(-6, 18, 0), ArmL=(-6, -18, 0)))))
    # ---- L06 the name's Michael Foe Nem
    c = CUTS('L06'); G0 = b(.05, -.1); ML6, KR6 = b(-1.3, -.35), b(1.75, -.15)
    seg(c[0], c[1], 'bathroom', dict(Big=st(G0, yaw=0, pose=dict(ArmR=(-28, 40, 0), ArmL=(-28, -40, 0), Torso=(-5, 0, 0))), Mir=st(ML6, G0), KC=st(KR6, G0)))
    seg(c[1], c[2], 'bathroom', dict(Big=st(G0, yaw=-8, pose=dict(ArmR=(-20, 30, 0), ArmL=(-84, -20, 0), Head=(4, 0, -12))), Mir=st(ML6, G0), KC=st(KR6, G0)))
    c = CUTS('L06b'); MF = b(-1.54, -.57)
    settle = dict(ArmR=(16, 2, 0), ArmL=(-10, -16, 0))
    seg(c[0], FLICK - 5, 'bathroom', dict(Big=st(G0, yaw=-14, pose=dict(settle, Head=(0, 0, -22))), Mir=go('walk', b(-1.86, -.69), MF, yaw=62, pose=dict(ArmL=(-18, 0, 0), ArmR=(-10, 8, 0))), KC=st(KR6, yaw=-60, pose=scared)))
    seg(FLICK - 5, c[1], 'bathroom', dict(Big=st(G0, yaw=-14, pose=dict(settle, Head=(6, 0, -34))), Mir=st(MF, yaw=62, pose=dict(ArmL=(-124, 0, 0), ArmR=(-40, 30, 0), Head=(-4, 0, -40))), KC=st(KR6, yaw=-60, pose=scared)))
    # ---- L07 the helicopter
    c = CUTS('L07'); grab = dict(ArmR=(-92, 0, 0), ArmL=(-92, 0, 0)); KW = b(4.4, 1.1)
    seg(c[0], SPIN, 'bathroom', dict(Big=st(b(*B0), yaw=-90, pose=dict(ArmR=(-70, 0, 0), ArmL=(-70, 0, 0), Head=(0, 0, 64))), Mir=dict(kind='stand', p0=L(b(B0[0] - 1.45, B0[1])), yaw=90, pose=dict(ArmR=(-112, 0, 0), ArmL=(-112, 0, 0), Head=(-8, 0, -60))), KC=st(KW, yaw=-60, pose=scared)))
    seg(SPIN, c[2], 'bathroom', dict(Big=st(b(*B0), yaw=0, pose=grab), Mir=dict(kind='stand', p0=L(b(B0[0] - 2.5, B0[1])), yaw=90, pose=dict(ArmR=(-176, 0, 0), ArmL=(-176, 0, 0), LegR=(8, 6, 0), LegL=(-8, -6, 0), Head=(-24, 0, 0))), KC=dict(kind='duck', p0=L(KW), yaw=-60, at=2)))
    seg(c[2], c[3], 'bathroom', dict(Mir=dict(kind='stand', p0=L(b(6, .1)), yaw=90, pose=dict(ArmR=(-30, 4, 0), ArmL=(-24, -4, 0), LegR=(-30, 0, 0), LegL=(30, 0, 0)))))
    # ---- L07b KC in between, then off the floor
    c = CUTS('L07b'); gl = dict(ArmR=(-18, 26, 0), Head=(0, 0, 30))
    seg(c[0], LIFT, 'bathroom', dict(Big=st(b(*B0), yaw=0, pose=dict(ArmL=(0, -24, 0), **gl)), KC=go('sprint', b(3.3, -.35), b(B0[0] + 1.13, B0[1] + .68), linear=True, yaw=-20, pose=dict(ArmR=(-26, 8, 0), ArmL=(-60, -60, 0)))))
    seg(LIFT, c[1], 'bathroom', dict(Big=st(b(*B0), yaw=0, pose=dict(ArmL=(0, -90, 0), **gl)), KC=held())); seg(c[1], c[2], 'bathroom', dict(Big=st(b(*B0), yaw=0, pose=dict(ArmL=(0, -90, 0), ArmR=(-30, 34, 0), Head=(4, 0, 34))), KC=held())); CARRY.append((LIFT, LET, 26, 90, B0))
    # ---- L08 filming my music video
    c = CUTS('L08'); MR = b(-2.0, -1.6)
    seg(c[0], LET, 'bathroom', dict(Big=st(b(*B0), yaw=0, pose=dict(ArmL=(0, -90, 0), **gl)), KC=held()))
    seg(LET, c[1], 'bathroom', dict(Big=st(b(*B0), yaw=0, pose=dict(ArmL=(-30, -45, 0), ArmR=(-18, 26, 0), Head=(10, 0, 30))), KC=dict(kind='land', p0=L(b(B0[0] + 1.2, B0[1] + .76)), yaw=10, h=.35, pose=dict(ArmR=(-26, 8, 0)))))
    seg(c[1], TOSS, 'bathroom', dict(Big=st(b(*B0), yaw=-52, pose=dict(ArmR=(-150, 10, 0), ArmL=(-20, -16, 0), Torso=(-8, 0, 0))), Mir=st(MR, yaw=50), KC=dict(kind='crouch', p0=L(b(B0[0] + 1.62, B0[1] + .5)), yaw=-20)))
    seg(TOSS, c[2], 'bathroom', dict(Big=st(b(*B0), yaw=-62, pose=dict(ArmR=(-66, 0, 0), ArmL=(-20, -16, 0), Torso=(14, 0, 0))), Mir=st(MR, yaw=56, pose=dict(ArmR=(-92, 0, 20), ArmL=(-92, 0, -20))), KC=dict(kind='crouch', p0=L(b(B0[0] + 1.62, B0[1] + .5)), yaw=-30)))
    seg(c[2], c[3], 'bathroom', dict(Mir=st(MR, yaw=14, pose=dict(ArmR=(-76, 0, 26), ArmL=(-76, 0, -26), Head=(8, 0, 0))), Big=st(b(*B0), yaw=-62, pose=dict(ArmR=(-84, 0, 0), ArmL=(-20, -16, 0)))))
    # ---- the parking lot: dancers are placed per shot
    def dancers(lid, k, a, e, mode):
        out = {}
        for i, (n, (x, y, *height)) in enumerate(zip(DN, PTS[lid, k])):
            q = p(x, y)
            ground = height[0] if height else 0.
            if mode == 'dance':
                out[n] = st(q, yaw=face(q, p(0, -5)) * .5, ground=ground)
                GROOVE.append((n, a, e, 'dance%d' % (i % 3)))
            elif mode == 'hit':
                out[n] = dict(kind='flinch', p0=L(q), yaw=-40, at=max(0, WAVE + 3 - a), ground=ground)
            else:
                out[n] = st(q, p(*P0), ground=ground)
        return out
    GP = p(*P0); MT, KT, KR = p(-1.04, -1.94), p(1.84, -1.0), p(2.15, -1.9); lampup = dict(ArmR=(-150, -10, 0), ArmL=(-128, 10, 0))
    c = CUTS('L09')
    for k in range(3):
        a, e = c[k], c[k + 1]
        GROOVE.append(('Big', a, e, 'rap'))
        GROOVE.append(('Mir', a, e, 'money_low' if k == 2 else 'money'))
        mir_mark = p(-1.18, -2.2) if k == 2 else MT
        seg(a, e, 'lot', dict(Big=st(GP, yaw=(0, 8, -14)[k]), Mir=st(mir_mark, yaw=(34, 60, 40)[k]), KC=st(KT, yaw=-46, pose=lampup), **dancers('L09', k, a, e, 'dance')))
    c = CUTS('L09b'); BS = p(-1.14, -1.42); sl = dict(ArmR=(-158, 0, 0), ArmL=(-70, -10, 0), Torso=(-10, 0, 0))
    throw_mark = p(.25, -2.72)
    seg(c[0], c[1], 'lot', dancers('L09b', 0, c[0], c[1], 'dance'))
    seg(c[0], SLAM - 2, 'lot', dict(Big=st(BS, yaw=-70, pose=sl), Mir=st(throw_mark, yaw=-70)))
    seg(SLAM - 2, c[1], 'lot', dict(Big=st(BS, yaw=-70, pose=dict(ArmR=(-74, 0, 0), ArmL=(-30, -24, 0), Torso=(14, 0, 0), Head=(-14, 0, 30))), Mir=st(throw_mark, yaw=-70)))
    GROOVE.append(('Mir', c[0], c[1], 'money'))
    for k in (1, 2): GROOVE.append(('Big', c[k], c[k + 1], 'rap')); GROOVE.append(('Mir', c[k], c[k + 1], 'money')); seg(c[k], c[k + 1], 'lot', dict(Big=st(GP, yaw=(0, 4, 10)[k]), Mir=st(MT, yaw=44), KC=st(KT, yaw=-46, pose=lampup), **dancers('L09b', k, c[k], c[k + 1], 'dance')))
    # ---- L10 the duty phone
    c = CUTS('L10'); ph = dict(ArmR=(-108, 0, -4), ArmL=(-20, -10, 0), Head=(6, 0, 0))
    seg(c[0], c[1], 'lot', dict(KC=st(KR, yaw=4, pose=ph), Big=st(GP, yaw=-30), **dancers('L10', 0, c[0], c[1], 'dance'))); GROOVE.append(('Big', c[0], c[1], 'rap'))
    MM = (KX + .0, .52); ear = dict(ArmR=(-124, -8, 0))
    seg(c[1], c[2], 'kitchen', dict(Mom=st(MM, yaw=-8, pose=dict(ear, ArmL=(-16, -18, 0), Torso=(3, 0, 0), Head=(12, 0, -8))))); seg(c[2], c[3], 'kitchen', dict(Mom=st(MM, yaw=6, pose=dict(ear, ArmL=(-30, -30, 0), Head=(0, 0, 0)))))
    c = CUTS('L10b'); KH = p(4.15, -1.15); talk = dict(ArmR=(-112, -42, 0), ArmL=(-96, 0, 40), Torso=(30, 0, 0), Head=(-18, 0, 8)); BG2 = p(2.62, .15)
    for k in range(2): seg(c[k], c[k + 1], 'lot', dict(KC=dict(kind='crouch', p0=L(KH), yaw=(-4, 8)[k], pose=dict(talk, Head=(-18, 0, (8, -24)[k]))), Big=go('walk', p(1.5, .3), BG2) if k == 0 else st(BG2, yaw=60, pose=dict(ArmR=(-10, 20, 0), ArmL=(-10, -20, 0), Head=(8, 0, 10))), **dancers('L10b', k, c[k], c[k + 1], 'dance')))
    c = CUTS('L10c'); roll = at('L10c', .28)
    seg(c[0], roll, 'kitchen', dict(Mom=st(MM, yaw=0, pose=dict(ear, ArmL=(-96, 0, -10))))); seg(roll, c[1], 'kitchen', dict(Mom=st(MM, yaw=-6, pose=dict(ear, ArmL=(-120, 0, 34), Head=(-4, 0, 6)))))
    seg(c[1], c[2], 'lot', dict(KC=dict(kind='crouch', p0=L(KH), yaw=2, pose=dict(ArmR=(-100, 0, -14), ArmL=(-60, 0, 0), Torso=(26, 0, 0), Head=(-16, 0, 0))), **dancers('L10c', 1, c[1], c[2], 'dance')))
    # ---- L11 call his boss: slide, vault, plug
    c = CUTS('L11'); sl0 = SLIDE - 4; Y = -1.62; fist = dict(ArmR=(-70, 0, -10)); sw = p(.35, -.15)
    for k, (a, e) in enumerate(zip(c, c[1:])):
        seg(a, e, 'lot', dancers('L11', k, a, e, 'dance'))
    seg(c[0], sl0, 'lot', dict(KC=go('sprint', p(3.2, Y), p(2.3, Y), linear=True), Big=dict(kind='swing', p0=L(sw), yaw=30, side='R', impact=SLIDE + 4, arc=None)))
    S.append((sl0, c[1], 'lot', dict(KC=dict(kind='sitslide', p0=L(p(2.3, Y)), p1=L(p(-.7, Y)), yaw=-90)))); seg(sl0, c[1], 'lot', dict(Big=st(sw, yaw=-20, pose=dict(ArmR=(-88, 0, -20), ArmL=(-40, -40, 0), Torso=(12, 0, 0)))))
    land = VAULT + 15
    seg(c[1], VAULT, 'lot', dict(KC=go('sprint', p(-.1, Y), p(-1.25, Y), linear=True, pose=dict(ArmR=(-146, 0, 0))), Big=go('run', p(1.4, -.9), p(.9, -.8))))
    S.append((VAULT, land, 'lot', dict(KC=dict(kind='leap', p0=L(p(-1.25, Y)), p1=L(p(-4.2, Y)), yaw=-90, h=1.2, pose=dict(ArmR=(-150, -20, 0), ArmL=(-60, 30, 0), LegR=(-60, 0, 0), LegL=(-20, 0, 0))))))
    seg(VAULT, c[2], 'lot', dict(Big=go('run', p(.9, -.8), p(.3, -.7)))); seg(land, c[2], 'lot', dict(KC=go('run', p(-4.2, Y), p(-4.3, -1.5), linear=True, yaw=-45)))
    KP = p(-4.12, -.08)
    seg(c[2], PLUG - 5, 'lot', dict(KC=go('run', p(-4.3, -1.5), KP, linear=True, yaw=-38, pose=dict(ArmR=(-60, 50, 0), ArmL=(-50, -40, 0))), Big=go('run', p(-.2, -.9), p(-.9, -.9))))
    seg(PLUG - 5, c[3], 'lot', dict(KC=st(KP, yaw=-42, pose=dict(ArmR=(8, 86, 0), ArmL=(-60, -14, 0), Torso=(0, -8, 0), Head=(0, 0, 14))), Big=st(p(-.9, -.9), yaw=-60)))
    # ---- L11b the voice every kid knows
    c = CUTS('L11b'); recoil = p(*MIR_WAVE)
    seg(c[0], c[1], 'lot', dancers('L11b', 0, c[0], c[1], 'hit'))
    seg(c[0], WAVE, 'lot', dict(Big=st(GP, yaw=-36, pose=dict(ArmR=(-20, 24, 0), ArmL=(-40, -20, 0))), KC=dict(kind='crouch', p0=L(p(-2.35, -3.0)), yaw=30), Mir=st(recoil, yaw=-60)))
    seg(WAVE, c[1], 'lot', dict(Big=st(GP, yaw=-30, pose=dict(ArmR=(-18, 22, 0), ArmL=(-40, -70, 0), Torso=(-24, 0, 0), Head=(-14, 0, 0))), KC=dict(kind='crouch', p0=L(p(-2.35, -3.0)), yaw=40), Mir=dict(kind='flinch', p0=L(recoil), yaw=-60, at=3)))
    back = dict(ArmR=(30, 0, 30), ArmL=(30, 0, -30), Torso=(-4, 0, 0)); seg(POP, c[2], 'lot', dict(Mike=st(GP, yaw=0, pose=back), **dancers('L11b', 1, c[1], c[2], 'look')))
    # ---- L12 hey, Mom
    c = CUTS('L12'); ML2 = p(-1.05, -2.1); laugh = lambda: dict(kind='stand', p0=L(ML2), yaw=0, z=.2)
    seg(c[0], c[1], 'lot', dict(Mike=st(GP, yaw=0, pose=dict(back, Head=(-4, 0, 6))), KC=st(p(1.28, .5), yaw=-40), **dancers('L12', 0, c[0], c[1], 'look')))
    c = CUTS('L12b')
    for k in range(2): seg(c[k], c[k + 1], 'lot', dict(Mir=laugh(), Mike=st(p(.45, -.4), yaw=-36, pose=dict(ArmR=(-20, 14, 0), ArmL=(-30, -14, 0)) if k else back), KC=st(p(1.9, -.35), yaw=-50, pose=cr), **dancers('L12b', k, c[k], c[k + 1], 'look')))
    # ---- L13 all this money
    c = CUTS('L13'); bag = dict(ArmR=(-36, 0, 10), ArmL=(-36, 0, -10), Head=(4, 0, 0))
    seg(c[0], c[1], 'lot', dict(Mike=st(GP, yaw=0, pose=bag), KC=st(p(1.12, .05), GP), Mir=st(p(-1.28, .10), GP), **dancers('L13', 0, c[0], c[1], 'look')))
    seg(c[1], c[2], 'lot', dancers('L13', 1, c[1], c[2], 'look'))
    seg(c[1], SHAKE, 'lot', dict(Mike=st(p(-.62, .62), yaw=8, pose=bag)))
    seg(SHAKE, c[2], 'lot', dict(Mike=st(p(-.62, .62), yaw=14, pose=dict(bag, ArmR=(-44, 0, 8), Torso=(-7, 0, 0), Head=(0, 0, -24)))))
    return S


# ------------------------------------------------------------------ motion the performer has no move for
def groove(cast):
    """on-beat dancing: bounce, shoulder roll, arms. Feet stay where they are."""
    rk = lambda a, part, f, v: A.key(a[part], 'rotation_euler', f, tuple(math.radians(x) for x in v), 'LINEAR')
    phone_shot = CUTS('L09b')[1]
    for n, a, e, style in GROOVE:
        act = cast[n]; ph = (sum(map(ord, n)) % 5) * .0
        tuck_left = n == 'D1' and a == phone_shot
        for f in range(a, min(e, END - 3)):
            b = (f - 1) / BEAT + ph; s = math.sin(math.pi * b); s2 = math.sin(2 * math.pi * b); bob = abs(s)
            if style == 'hype':
                rk(act, 'ArmR', f, (-150 + 22 * s2, 14 + 10 * s, 0)); rk(act, 'ArmL', f, (-92 + 34 * s, -30, 0)); rk(act, 'Torso', f, (6 * s2, 9 * s, 8 * s)); rk(act, 'Head', f, (-6 + 9 * s2, 0, 8 * s))
            elif style == 'rap':
                hit = int(b) % 4; R = ((-78, 0, -18), (-96, 26, 0), (-58, 0, 20), (-118, 10, 0))[hit]; Lf = ((-34, -30, 0), (-84, 0, 26), (-70, -34, 0), (-40, -14, 0))[hit]; nx = (hit + 1) % 4; u = smooth((b % 1 - .55) / .45)
                R2 = ((-78, 0, -18), (-96, 26, 0), (-58, 0, 20), (-118, 10, 0))[nx]; L2 = ((-34, -30, 0), (-84, 0, 26), (-70, -34, 0), (-40, -14, 0))[nx]
                rk(act, 'ArmR', f, [lerp(x, y, u) + 5 * s2 * (i == 0) for i, (x, y) in enumerate(zip(R, R2))]); rk(act, 'ArmL', f, [lerp(x, y, u) - 5 * s2 * (i == 0) for i, (x, y) in enumerate(zip(Lf, L2))]); rk(act, 'Torso', f, (4 + 5 * s2, 5 * s, 10 * s)); rk(act, 'Head', f, (2 + 8 * s2, 0, -6 * s))
            elif style in ('money', 'money_low'):
                left_pitch = -24 - 8 * s if style == 'money_low' else -96 - 40 * s
                rk(act, 'ArmR', f, (-96 + 40 * s, 0, 0)); rk(act, 'ArmL', f, (left_pitch, 0, 0)); rk(act, 'Torso', f, (6 + 4 * s2, 6 * s, 0)); rk(act, 'Head', f, (-4 + 8 * s2, 0, 6 * s))
            else:
                k = int(style[-1]); R = ((-158 + 18 * s2, 10, 0), (-70 + 40 * s, 20, 0), (-30, 60 + 22 * s, 0))[k]; Lf = ((-30 + 20 * s, -24, 0), (-70 - 40 * s, -20, 0), (-160 + 16 * s2, -8, 0))[k]
                if tuck_left:
                    Lf = (-12 + 10 * s, 0, 0)
                rk(act, 'ArmR', f, R); rk(act, 'ArmL', f, Lf); rk(act, 'Torso', f, (5 * s2, 10 * s, 9 * s)); rk(act, 'Head', f, (7 * s2, 0, 9 * s))
        # Add the bounce to the keyed ground height, including on car roofs.
        root_keys(act, a, min(e, END - 3), lambda f, l, r: (l + Vector((0, 0, .05 * abs(math.sin(math.pi * ((f - 1) / BEAT))))), r))


def kick(cast, n, a, e, amp=34):
    for f in range(a, e): w = f * .62; A.key(cast[n]['LegR'], 'rotation_euler', f, (math.radians(amp * math.sin(w)), 0, 0), 'LINEAR'); A.key(cast[n]['LegL'], 'rotation_euler', f, (math.radians(-amp * math.sin(w + .4)), 0, 0), 'LINEAR')


def custom_motion(cast, CART):
    big, kc, mir = cast['Big'], cast['KC'], cast['Mir']
    # KC hangs from Foe Nem's left fist
    for a, e, a0, a1, g in CARRY:
        def ang(f): return math.radians(lerp(a0, a1, smooth((f - a) / 9.)) if a0 != a1 else a1) + .03 * math.sin(f * .55)
        def hang(f, l, r):
            t = ang(f); z = TALL * (1.2 - .6 * math.cos(t)); x = TALL * (.45 + .6 * math.sin(t))
            # Leave space for the fist's sweep at the catch and at the drop.
            clearance = 0.
            if a0 != a1:
                clearance = .28 * (1 - smooth((f - a) / 9.)) + .30 * smooth((f - e + 6) / 5.)
            return Vector((BX + g[0] + x - .1, g[1] + .46 + clearance, max(.03, z - 1.02))), Vector((0, math.radians(2.5 * math.sin(f * .55)), math.radians(4 * math.sin(f * .31))))
        root_keys(kc, a, min(e, END + 1), hang)
        for f in range(a, min(e, END + 1)): A.key(big['ArmL'], 'rotation_euler', f, (0, -ang(f), 0), 'LINEAR')
        kick(cast, 'KC', a + (8 if a0 != a1 else 0), min(e, END + 1), 26)
    # Mir upside down in the cart (hook) and after the throw
    up = lambda x, y, f: (Vector((BX + x - .035, y, 1.93)), Vector((math.pi + .05 * math.sin(f * .5), .035 * math.sin(f * .37), math.pi)))
    # Mir's kicks roll the cart back on its casters. Move both together to keep the rim clear.
    def opening_cart(f):
        dt = f - B['hook_hit']
        roll = smooth(dt / 7.) - .33 * smooth((dt - 7) / 8.)
        return CART0[0] - .22 * roll, CART0[1] + .30 * roll
    opening_end = CUTS('L01')[1]
    for f in range(1, opening_end):
        x, y = opening_cart(f)
        A.key(CART, 'location', f, (BX + x, y, 0), 'LINEAR')
    root_keys(mir, 1, opening_end, lambda f, l, r: up(*opening_cart(f), f))
    kick(cast, 'Mir', 1, opening_end, 42)
    # the helicopter: Mir is swung by both sleeves, feet out
    ce = Vector((BX + B0[0], B0[1], 0)); y0 = math.radians(-90); n = THROW - SPIN; tot = math.radians(540)
    def yaw(f): u = (f - SPIN) / n; return y0 + tot * max(0., u) ** 2.5
    root_keys(big, SPIN, THROW, lambda f, l, r: (Vector((ce.x, ce.y, l.z)), Vector((0, 0, yaw(f)))))
    def swung(f, l, r):
        p_ = smooth((f - SPIN + 1) / 5.); pit = math.pi / 2 * p_; d = max(1.3, .74 + 1.83 * math.sin(pit)); Y = yaw(f); dr = Vector((math.sin(Y), -math.cos(Y), 0)); return ce + dr * d + Vector((0, 0, max(.03, 1.36 * math.sin(pit)))), Vector((pit, 0, Y + math.pi))
    root_keys(mir, SPIN, THROW, swung)
    q0, q1 = Vector((BX + 5.4, .0, 1.5)), Vector((BX + CART1[0], CART1[1], 1.93)); m = CARTF - THROW
    def fly(f, l, r):
        u = min(1., (f - THROW) / m)
        p = q0.lerp(q1, 1 - (1 - u) ** 1.45)
        p.z += (3.35 + .85 * smooth((u - .55) / .23)) * u * (1 - u)
        if f >= CARTF: p.x += .35 * (1 - math.exp(-(f - CARTF) / 4.)); p.z += .1 * math.exp(-(f - CARTF) / 3.) * abs(math.sin((f - CARTF) * 1.1))
        return p, Vector((lerp(-1.8, -math.pi, smooth(u)), 0, math.radians(-90)))
    root_keys(mir, THROW, CUTS('L07')[3], fly); kick(cast, 'Mir', THROW, CUTS('L07')[3], 44)
    A.key(CART, 'rotation_euler', 1, (0, 0, -math.pi / 2), 'CONSTANT'); A.key(CART, 'rotation_euler', 37, (0, 0, 0), 'CONSTANT'); A.key(CART, 'rotation_euler', END - 3, (0, 0, -math.pi / 2), 'CONSTANT'); A.key(CART, 'location', 37, (BX + CART1[0], CART1[1], 0), 'CONSTANT')
    for f in range(CARTF, CARTF + 14): u = f - CARTF; A.key(CART, 'location', f, (BX + CART1[0] + .35 * (1 - math.exp(-u / 4.)), CART1[1], .1 * math.exp(-u / 3.) * abs(math.sin(u * 1.1))), 'LINEAR' if u < 13 else 'CONSTANT')
    A.key(CART, 'location', END - 3, (BX + CART0[0], CART0[1], 0), 'CONSTANT')
    # Michael hears "his mom": jumps straight up
    a = at('L03b'); root_keys(cast['Michael'], a, a + 12, lambda f, l, r: (l + Vector((0, 0, .34 * math.sin(math.pi * min(1, (f - a) / 11.)))), r))
    # KC vaults the hood
    Y = -1.62; v0, v1 = Vector((PX - 1.25, Y, .03)), Vector((PX - 4.2, Y, .03)); L_ = 15
    def vault(f, l, r):
        dt = f - VAULT
        u = dt / (L_ - 1)
        rise = .34 * smooth((dt + 1) / 2.) * (1 - smooth((dt - 2) / 4.))
        arc = v0.lerp(v1, u) + Vector((0, 0, 4 * 1.42 * u * (1 - u) + rise))
        lean = math.sin(math.pi * u)
        turn = Vector(tuple(math.radians(angle) for angle in (14 * lean, -16 * lean, -90 + 38 * u)))
        return arc, turn
    root_keys(kc, VAULT, VAULT + L_, vault)
    for f in range(VAULT - 4, VAULT + 4):
        A.key(kc['ArmR'], 'rotation_euler', f, (math.radians(-162), math.radians(-12), 0), 'LINEAR')
    for f in range(VAULT + 1, VAULT + 5):
        A.key(kc['LegR'], 'rotation_euler', f, (math.radians(-78), 0, 0), 'LINEAR')
        A.key(kc['LegL'], 'rotation_euler', f, (math.radians(-68), 0, 0), 'LINEAR')
    # Mir rolls on the asphalt laughing
    a, e = at('L12b'), nxt('L12b'); sc = .2
    def rollin(f, l, r): t = (f - a) / 30.; y = .55 * math.sin(t * 5.2); return Vector((PX - 1.05 + .3 * math.sin(t * 5.2 - .5), -2.15, .18 + .13 * abs(math.sin(y)))), Euler((math.radians(-90), 0, 0)).to_matrix().to_4x4()
    for f in range(a, e):
        t = (f - a) / 30.; y = -.35 + .3 * math.sin(t * 5.2); M = Matrix.Rotation(1.25, 3, 'Z') @ Matrix.Rotation(y, 3, 'Y') @ Matrix.Rotation(math.radians(-90), 3, 'X'); A.key(mir['Root'], 'location', f, (PX + .62 + .1 * math.sin(t * 5.2 - .5), -2.5, .17 * math.cos(y) + .6 * abs(math.sin(y)) + .02), 'LINEAR'); A.key(mir['Root'], 'rotation_euler', f, tuple(M.to_euler('XYZ')), 'LINEAR')
        w = t * 9; A.key(mir['ArmR'], 'rotation_euler', f, (math.radians(-64 + 14 * math.sin(w)), 0, math.radians(30)), 'LINEAR'); A.key(mir['ArmL'], 'rotation_euler', f, (math.radians(-56 + 14 * math.sin(w + 1)), 0, math.radians(-30)), 'LINEAR'); A.key(mir['Head'], 'rotation_euler', f, (math.radians(10 * math.sin(w * 1.3)), 0, math.radians(10 * math.sin(w * .7))), 'LINEAR'); A.key(mir['Torso'], 'rotation_euler', f, (math.radians(8 + 8 * math.sin(w)), 0, 0), 'LINEAR')
        for s, k in (('LegR', 0), ('LegL', 1.8)): A.key(mir[s], 'rotation_euler', f, (math.radians(-46 + 36 * math.sin(w * .8 + k)), 0, 0), 'LINEAR')


def ballistic(o, f0, p, v, spin, floor=.02, end=None, g=9.8, bounce=.34, rot0=(0, 0, 0)):
    end = end or END; q = Vector(p); v = Vector(v); dt = 1 / 30.; rest = 0; r = Vector(rot0); f = f0
    while f < min(end, f0 + 75):
        if (f - f0) % 2 == 0 or rest == 3: A.key(o, 'location', f, q, 'LINEAR'); A.key(o, 'rotation_euler', f, tuple(r), 'LINEAR')
        if rest == 3: break
        v.z -= g * dt; q = q + v * dt; r = r + Vector(spin) * dt
        if q.z < floor and v.z < 0:
            q.z = floor; v.z = -v.z * bounce; v.x *= .55; v.y *= .55; rest += 1
            if rest == 3 or v.z < .35: rest = 3; r.x = round(r.x / math.pi) * math.pi; r.y = 0
        f += 1


# ------------------------------------------------------------------ effects
def poof(p, f, hexes, n=16, r=.15, spread=.8, dur=13, seed=1):
    rnd = random.Random(seed * 100 + f); c = coll('EP45 poofs')
    for i in range(n):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, .6), rnd.uniform(-.5, 1))).normalized() * spread * rnd.uniform(.5, 1.2); h = hexes[i % len(hexes)]
        o = V._ball(c, 'FX poof', r * rnd.uniform(.4, .85), p, V._fx_mat('FX poof ' + h, rig.srgb(h), 1.6), [(f, f + dur)], segs=8)
        for k, u in ((0, .15), (3, .7), (7, .95), (dur - 1, 1.1)): V.kf(o, 'location', f + k, Vector(p) + d * u); V.kf(o, 'scale', f + k, (.5 + 1.1 * u,) * 3 if k < dur - 1 else (.05,) * 3)


def wave(c, p0, p1, f0, f1, r0, r1, th=.045, hexs='FFAA00', nm='Sound ring'):
    p0, p1 = Vector(p0), Vector(p1); o = rig.torus(nm, c, 1., th, (0, 0, 0), V._fx_mat('FX ring ' + hexs, rig.srgb(hexs), 4., alpha=.8), None, seg=48, rseg=6); o['noclip'] = True; o.rotation_euler = (p1 - p0).to_track_quat('Z', 'Y').to_euler()
    for f in range(f0, f1 + 1): u = (f - f0) / max(1, f1 - f0); r = lerp(r0, r1, u) * (1 + .04 * math.sin(f * 2.2)); A.key(o, 'location', f, p0.lerp(p1, u), 'LINEAR'); A.key(o, 'scale', f, (r, r, 1), 'LINEAR')
    V._FX.append([o, [(f0, f1)]]); return o


def sheet_mesh():
    """one sheet of notebook paper: white with blue lines and a red margin"""
    me = bpy.data.meshes.new('Notebook sheet'); vs, fs, mi = [], [], []
    def quad(x0, x1, z0, z1, y, m): i = len(vs); vs.extend([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]); fs.append((i, i + 1, i + 2, i + 3)); mi.append(m)
    quad(-.15, .15, -.2, .2, 0, 0)
    for y in (-.003, .003):
        for k in range(6): quad(-.13, .13, .13 - .055 * k, .138 - .055 * k, y, 1)
        quad(-.105, -.098, -.19, .19, y, 2)
    me.from_pydata(vs, [], fs)
    for m in (color('Paper white', 'FFFDF2', rough=.8), color('Paper blue', '3A6FE0'), color('Paper red', 'E63946')): me.materials.append(m)
    for p, m in zip(me.polygons, mi): p.material_index = m
    return me


def effects(scene, cast, c, X, BT, CART, RD, SP, boom):
    pos = lambda o: o.matrix_world.translation.copy(); white = color('Prop white', 'FFFFFF'); rnd = random.Random(45); win = lambda o, w: V.show_window(o, w, END); gold = color('Chain gold', 'FFB81C', metal=.85, rough=.2); dark = color('Cone dark', '14161C')
    # ---- magic mirror: shut until the third time
    OPEN = [(1, HOOK), (QUAKE, at('L09')), LOOP]; POV = (at('L04'), CUTS('L04')[3])
    for o in BT['shut']: win(o, [(HOOK, at('L04')), (at('L09'), END - 3)])
    for o in BT['niche']: win(o, [(1, HOOK), (nxt('L04'), END + 1)])
    for o in BT['crack']: win(o, OPEN)
    for k, o in enumerate(x for x in BT['niche'] if 'swirl' in x.name):
        for f in (1, END): A.key(o, 'rotation_euler', f, (math.pi / 2, 0, (f * .05) * (1 if k % 2 else -1)), 'LINEAR')
    # lights flicker with every "nem" and go out for a moment on the third
    for nm, pw in (('Bath key', 1), ('Bath counter light', 1), ('Bath fill', 1), ('Bath mirror light', 1), ('Hall light', 1), ('Bath rim cyan', .5), ('Bath rim magenta', .5)):
        l = bpy.data.objects[nm].data; E0 = l.energy
        def en(f, v): l.energy = E0 * lerp(1, v, pw); l.keyframe_insert('energy', frame=f)
        en(1, 1)
        for s, amp in zip(SAY, (.35, .2, .1)):
            for k, v in ((-1, 1), (0, amp), (2, 1.1), (4, amp), (6, 1.), (8, amp * 1.6), (10, 1.)): en(s + k, v)
        for k, v in ((-1, 1), (0, .12), (8, .12), (11, .6), (13, .2), (16, .8), (24, 1.)): en(QUAKE + k, v)
        for k, v in ((-6, 1), (-3, .45), (0, .45), (1, 1.15), (10, 1)): en(DROP + k, v)
    for nm, hx, loc in (('Mirror gold burst', (1, .62, .12), (BX - 1.4, 3.0, 2.0)), ('Mirror purple', (.7, .2, 1), (BX - 1.4, 3.1, 1.6))):
        l = bpy.data.lights.new(nm, 'POINT'); l.color = hx; l.shadow_soft_size = .5; l.use_shadow = False; o = bpy.data.objects.new(nm, l); c.objects.link(o); o.location = loc
        def en(f, v): l.energy = v; l.keyframe_insert('energy', frame=f)
        hi = 420 if 'gold' in nm else 170
        for f, v in ((1, hi * .7), (HOOK - 1, hi * .7), (HOOK, 0), (SAY[0] - 1, 0), (SAY[0] + 2, hi * .3), (SAY[0] + 10, 0), (SAY[1], 0), (SAY[1] + 3, hi * .5), (SAY[1] + 12, hi * .1), (SAY[2], hi * .7), (QUAKE, hi * 1.6), (QUAKE + 30, hi * .45), (DROP, hi), (at('L09') - 1, hi * .45), (at('L09'), 0), (END - 4, 0), (END - 3, hi * .7)): en(f, v)
    # glass bits, quake dust, steam
    glass = V._fx_mat('FX glass', rig.srgb('CFEFFF'), 1.8, alpha=.8)
    for f0, ends, nn in ((37, HOOK, 26), (QUAKE, at('L06'), 30)):
        for i in range(nn): s = box('Glass shard', c, (rnd.uniform(.05, .16), .012, rnd.uniform(.06, .2)), (0, 0, 0), glass, bevel=0); s['noclip'] = True; ballistic(s, f0, (BX + rnd.uniform(-2.6, -.1), 3.45, rnd.uniform(1.3, 2.5)), (rnd.gauss(0, 1.2), rnd.uniform(-5, -1.5), rnd.uniform(-.5, 2.5)), (rnd.uniform(-12, 12), rnd.uniform(-12, 12), 4), .015, ends); win(s, [(f0, ends)])
    st = V._fx_mat('FX steam', rig.srgb('BFD8FF'), .9, alpha=.09)
    for i in range(46):
        o = V._ball(c, 'Steam', rnd.uniform(.28, .62), (0, 0, 0), st, [(1, HOOK), (QUAKE, at('L09')), LOOP], segs=12); x, y, z = rnd.uniform(-3.4, 3.6), rnd.uniform(.5, 2.7), rnd.uniform(.12, .95); ph = rnd.uniform(0, 6)
        for f in range(1, END, 12):
            if HOOK + 12 < f < QUAKE - 12 or f > at('L09') + 12: continue
            V.kf(o, 'location', f, (BX + x + .4 * math.sin(f * .03 + ph), y + .3 * math.cos(f * .025 + ph), z + .18 * math.sin(f * .04 + 2 * ph))); V.kf(o, 'scale', f, (1 + .2 * math.sin(f * .05 + ph),) * 3)
    poof(Vector((BX - 2.1, 2.3, 1.0)), QUAKE + 5, ('B388FF', 'FFC93C', 'FFFFFF'), 30, .104, .75, 13)
    win_mich = (at('L04'), QUAKE + 8); X['mich_end'] = win_mich[1]
    # ---- clothes and jewellery
    win(X['mirchain'], [(1, HOOK), (CUTS('L02b')[0], END - 3), LOOP]); win(X['snap'], [(CUTS('L01')[1], HOOK), (at('L04'), THROW + 2)])
    for o in X['socks']: win(o, [(CARTF, at('L13')), (at('L13'), END - 3)])
    s = box('x', c, (.01,) * 3); bpy.data.objects.remove(s, do_unlink=True)
    q = X['snap'].copy(); q.animation_data_clear()
    for a, (la, lb) in enumerate(((DROP + 4, DROP + 34), (POP + 99999, 0))):
        if la > END: continue
        for k, l in enumerate(X['letters']):
            r0 = Vector(l.rotation_euler)
            A.key(l, 'rotation_euler', 1, tuple(r0), 'CONSTANT')
            for f in range(la, lb + 1, 2): u = smooth((f - la - k * .8) / 20.); A.key(l, 'rotation_euler', f, (r0.x, r0.y, r0.z + math.tau * 2 * u), 'LINEAR')
            A.key(l, 'rotation_euler', lb + 2, tuple(r0), 'CONSTANT')
    # dreads swing: idle sway, the flick, the mom wave
    vis = [(a, b) for a, b, _, m in X['segs'] if 'Big' in m]
    for k, e in enumerate(X['dreads']):
        r = Vector(e['rest']); a = e['ang']
        for w0, w1 in vis:
            for f in range(w0, w1, 2):
                sw = .07 * math.sin(f * .33 + k) + .05 * math.sin(f * .21 + .6 * k); x, y = r.x + sw * math.cos(a), r.y - sw * math.sin(a)
                if SPIN <= f < THROW: u = smooth((f - SPIN) / 12.); x += 1.0 * u * math.cos(a); y -= 1.0 * u * math.sin(a)
                if k == 3 and FLICK <= f < FLICK + 26: d = f - FLICK; y += 1.15 * math.exp(-d / 8.) * math.cos(d * .7)
                if WAVE <= f < POP + 2: u = smooth((f - WAVE) / 4.); x += 1.5 * u * (.5 + .5 * math.cos(a)) + .12 * math.sin(f * 1.7 + k); y += (-1.1 * math.sin(a) - .35) * u
                A.key(e, 'rotation_euler', f, (x, y, 0), 'LINEAR')
    # ---- Mir's chain twirls in the lounge; the boombox pumps
    tw = empty('Twirled chain', c, (0, 0, 0)); N = 14
    for k in range(N): a = k * math.tau / N; rig.torus('Twirl link', c, .034, .012, (.17 * math.cos(a), 0, -.2 + .2 * math.sin(a)), gold, tw, rot=(math.pi / 2 * (k % 2), 0, 0), seg=10)
    nc(tw)
    for f in range(at('L02'), nxt('L02')): scene.frame_set(f); A.key(tw, 'location', f, pos(cast['Mir'].hand('R')) + Vector((0, 0, .08)), 'LINEAR'); A.key(tw, 'rotation_euler', f, (0, f * .62, .8), 'LINEAR')
    win(tw, [(at('L02'), nxt('L02'))])
    e, kn = boom
    for f in range(at('L02') - 1, at('L04'), 1): loud = f < B['DIP']; s = 1 + (.07 * abs(math.sin(math.pi * (f - 1) / BEAT)) if loud else 0); A.key(e, 'scale', f, (s, s, 1 / s), 'LINEAR')
    for f, r in ((at('L02b') + 2, 0), (at('L02b') + 12, 2.2), (at('L02b', .55), 2.2), (at('L02b', .8), -.6)): A.key(kn, 'rotation_euler', f, (0, r, 0), 'LINEAR')
    def note(f0, p, hx):
        o = label(c, 'Music note', '\u266A', p, .34, glow('Note ' + hx, hx, 4), rotation=FRONT); o['noclip'] = True
        try: o.data.font = bpy.data.fonts.load('C:/Windows/Fonts/seguisym.ttf', check_existing=True)
        except RuntimeError: pass
        for k in range(0, 25, 4): A.key(o, 'location', f0 + k, (p[0] + .14 * math.sin(k * .5), p[1], p[2] + .05 * k), 'LINEAR')
        o.rotation_euler = (math.pi / 2, 0, .6); win(o, [(f0, min(f0 + 24, B['DIP']))])
    for k, f0 in enumerate(range(at('L02') + 2, B['DIP'] - 8, 13)): note(f0, (-4.15 + .35 * ((k % 3) - 1), .55, 1.2), ('22E1FF', 'FF3EA5', 'FFD23F')[k % 3])
    # ---- hand props
    def hand_item(actor, side, name, build, w):
        e = empty(name, c, (0, 0, 0), cast[actor].hand(side)); build(e)
        for o in [e, *e.children_recursive]: o['noclip'] = True; o['actor'] = actor
        win(e, w); return e
    book = lambda e: (box('Book pages', c, (.34, .06, .26), (.28, -.04, -.06), white, e), box('Book cover', c, (.37, .02, .3), (.28, -.0, -.06), color('Book maroon', '7A1F2B'), e))
    hand_item('Michael', 'R', 'Michael book', book, [(at('L02'), nxt('L02b'))])
    water = V._fx_mat('FX water', rig.srgb('8FE3FF'), 1.2, alpha=.6); o = cyl('Tap water', c, .025, .2, (BX - 2.1, 3.24, 1.02), water, verts=10); nc(o); win(o, [(at('L04'), QUAKE)])
    def cam(e): box('Cam body', c, (.26, .16, .2), (0, 0, 0), color('Cam red', 'E01030'), e, bevel=.03); cyl('Cam lens', c, .07, .12, (0, -.13, 0), dark, e, axis='Y', verts=18); cyl('Cam glass', c, .055, .02, (0, -.195, 0), glow('LED cyan', '22E1FF', 4), e, axis='Y', verts=18); box('Cam light', c, (.05, .03, .04), (.08, -.09, .12), glow('Cam rec', 'FF2020', 8), e); box('Cam grip', c, (.06, .12, .05), (0, 0, .13), dark, e)
    ca = empty('Video camera', c, (0, 0, 0)); cam(ca); nc(ca); hd = lambda n, s, f: (scene.frame_set(f), pos(cast[n].hand(s)))[1]; FL = 11
    cu = CUTS('L08')
    for f in range(cu[1], nxt('L08')):
        if f < TOSS: p = hd('Big', 'R', f) + Vector((0, 0, .1)); r = (0, 0, -.9)
        elif f < TOSS + FL: u = (f - TOSS) / FL; p = Vector(X.setdefault('toss0', hd('Big', 'R', TOSS) + Vector((0, 0, .1)))).lerp((hd('Mir', 'R', TOSS + FL) + hd('Mir', 'L', TOSS + FL)) / 2 + Vector((0, 0, .06)), u) + Vector((0, 0, .55 * 4 * u * (1 - u))); r = (u * 6.28, 0, -.9)
        else: p = (hd('Mir', 'R', f) + hd('Mir', 'L', f)) / 2 + Vector((0, 0, .06)); r = (0, 0, .2)
        A.key(ca, 'location', f, p, 'LINEAR'); A.key(ca, 'rotation_euler', f, r, 'LINEAR')
    win(ca, [(cu[1], nxt('L08'))])
    def lamp(e):
        t = empty('Lamp turn', c, (0, 0, 0), e); t.rotation_euler = (math.radians(150), 0, 0); g = color('Lamp green', '12B76A'); cyl('Lamp stem', c, .022, .5, (0, 0, .28), gold, t, verts=8); cyl('Lamp base', c, .12, .04, (0, 0, .02), g, t, verts=20); o = V.cone('Lamp shade', c, .19, .06, .2, (0, -.1, .52), g); o.parent = t; o.rotation_euler = (-1.0, 0, 0); sphere('Lamp bulb', c, .085, (0, -.17, .47), glow('Mirror bulb', 'FFE9A8', 5.), t, segs=12)
    hand_item('KC', 'R', 'KC desk lamp', lamp, [(CUTS('L09')[0], nxt('L09')), (CUTS('L09b')[1], nxt('L09b'))])
    def duty(e):
        t = empty('Duty phone turn', c, (0, -.02, -.1), e); ye = color('Duty yellow', 'FFC02E'); box('Duty phone', c, (.17, .09, .34), (0, 0, 0), ye, t, bevel=.02); box('Duty screen', c, (.13, .02, .12), (0, .05, .07), glow('Duty glow', '8CFF9E', 4), t); box('Duty screen', c, (.13, .02, .12), (0, -.05, .07), glow('Duty glow', '8CFF9E', 4), t); cyl('Duty aerial', c, .016, .14, (.06, 0, .23), dark, t, verts=8); label(c, 'Duty text', 'RA', (0, -.05, -.08), .1, dark, t, rotation=FRONT)
    ph = hand_item('KC', 'R', 'Duty phone', duty, [(CUTS('L10')[0], CUTS('L10')[1]), (at('L10b'), nxt('L10b')), (CUTS('L10c')[1], PLUG)]); ph.scale = (1.15,) * 3
    for f in range(RINGF, CUTS('L10')[1]): A.key(ph, 'rotation_euler', f, (math.radians(90), .22 * math.sin(f * 2.4), 0), 'LINEAR')
    A.key(ph, 'rotation_euler', at('L10b'), (math.radians(60), 0, 0), 'CONSTANT'); A.key(ph, 'rotation_euler', CUTS('L10c')[1], (math.radians(90), 0, 0), 'CONSTANT')
    def mom_phone(e): t = empty('Mom phone turn', c, (0, 0, 0), e); t.rotation_euler = (math.radians(124), 0, 0); box('Mom phone', c, (.05, .17, .36), (.1, 0, .0), color('Mom phone pink', 'FF4D9D'), t); box('Mom phone screen', c, (.01, .14, .31), (.07, 0, .0), glow('Dean phone glow', '8EC5FF', 2.5), t)
    hand_item('Mom', 'R', 'Mom phone', mom_phone, [(CUTS('L10')[1], nxt('L10')), (at('L10c'), CUTS('L10c')[1])])
    tb = empty('Mom tablet', c, (KX - .72, -.3, .79)); tb.rotation_euler.z = math.pi - .2; box('Tablet body', c, (.5, .03, .36), (0, 0, .2), color('Tablet case', '7B2CBF'), tb, bevel=.015, rot=(-.25, 0, 0)); box('Tablet screen', c, (.45, .01, .31), (0, -.02, .2), glow('Tablet glow', 'FF9A3C', 2.5), tb, rot=(-.25, 0, 0)); box('Tablet sticker', c, (.16, .01, .16), (0, .02, .2), color('Bonnet band', 'FFD23F'), tb, rot=(-.25, 0, .0)); nc(tb)
    # sleeves roll up on "put me on speaker"
    ro = at('L10c', .28)
    for o, sk in X['sleeves']:
        z0 = o.location.z; A.key(o, 'location', 1, (0, 0, z0), 'CONSTANT'); A.key(sk, 'scale', 1, (.9, .9, .02), 'CONSTANT')
        for k in range(0, 15, 2): u = smooth(k / 13.); A.key(o, 'location', ro + k, (0, 0, lerp(z0, -.16, u)), 'LINEAR')
        A.key(o, 'location', ro + 16, (0, 0, -.16), 'CONSTANT'); A.key(sk, 'scale', ro + 4, (1.02, 1.02, 1.05), 'CONSTANT')
    for k in range(4): wave(c, (PX + 3.55, -1.65, 1.05), (PX + 3.7, -1.5, 1.1), at('L10b') + 2 + 6 * k, at('L10b') + 11 + 6 * k, .05, .3, .05, 'FFB400', 'Phone yell')
    # ---- flying socks
    for i in range(18):
        o = sock(c, i); v = (rnd.gauss(0, 1.5), rnd.gauss(0, 1.0), rnd.uniform(2.5, 5.2)); ballistic(o, CARTF, (BX + CART1[0] + rnd.uniform(-.5, .5), CART1[1] + rnd.uniform(-.3, .3), .9), v, (rnd.uniform(-9, 9), rnd.uniform(-9, 9), 3), .06, nxt('L07')); win(o, [(CARTF, nxt('L07'))])
    # ---- notebook paper like money
    me = sheet_mesh(); thr = []
    def sheet(nm='Notebook paper'): o = bpy.data.objects.new(nm, me); c.objects.link(o); o['noclip'] = True; return o
    a0, a1 = at('L09'), nxt('L09b'); cuts = [*CUTS('L09')[:-1], *CUTS('L09b')[:-1], a1]
    for j in range(len(cuts) - 1):
        w0, w1 = cuts[j], cuts[j + 1]
        for i in range(26):
            o = sheet(); far = i % 2; x, y = rnd.uniform(-3.4, 3.4), rnd.uniform(-2.6, -.9) if not far else rnd.uniform(.3, 2.6); z = rnd.uniform(1.9, 4.0)
            if abs(x - .1) < .75 and y < .3: x += 1.4 if x > .1 else -1.4
            if j == 1 and i == 9:  # This sheet crosses the near rooftop dancer at the ECU cut.
                x -= .65
            ph = rnd.uniform(0, 6); sp = rnd.uniform(.9, 1.4)
            for f in range(w0, w1 + 1, 3): t = (f - w0) / 30.; zz = max(.02, z - sp * t); lay = zz <= .021; A.key(o, 'location', f, (PX + x + (.25 * math.sin(t * 3 + ph) if not lay else 0), y, zz), 'LINEAR'); A.key(o, 'rotation_euler', f, (1.57 if lay else 1.1 * math.sin(t * 3.2 + ph), 0 if lay else .9 * math.cos(t * 2.7 + ph), ph + (0 if lay else t * 1.5)), 'LINEAR')
            win(o, [(w0, w1)])
    for i in range(34): o = sheet('Paper on the ground'); o.location = (PX + rnd.uniform(-5, 5), rnd.uniform(-3.8, 3.0), .013 + .002 * (i % 4)); o.rotation_euler = (math.pi / 2, 0, rnd.uniform(0, 6)); win(o, [(CUTS('L09')[1], END - 3)])
    for i in range(44):
        o = sheet('Blown paper')
        launch = WAVE + rnd.randint(1, 5)
        origin = (PX + rnd.uniform(-3.4, 3), rnd.uniform(-2.4, 2.6), rnd.uniform(.1, .9))
        vx, vy, vz = rnd.uniform(2.5, 8), rnd.uniform(-1.6, 1.6), rnd.uniform(2, 6)
        if i == 37:  # Send this sheet under the dancers' faces during the gust.
            vz = 2.1
        spin = (rnd.uniform(-9, 9), rnd.uniform(-9, 9), 5)
        ballistic(o, launch, origin, (vx, vy, vz), spin, .02, at('L12'))
        win(o, [(WAVE + 1, at('L12'))])
    for i in range(9): o = sock(c, i + 2); ballistic(o, WAVE + 2, (PX + MIR_WAVE[0], MIR_WAVE[1], 1.1), (rnd.uniform(.5, 4), rnd.uniform(-1.5, 1.5), rnd.uniform(2, 5)), (6, 8, 3), .06, at('L12')); win(o, [(WAVE + 2, at('L12'))])
    # highlighters on the hood
    hl = empty('Highlighters', c, (0, 0, 0)); hx = ('F6FF3D', '3DFF8B', 'FF5CA8', 'FF9F1C', '35D0FF')
    def pens(par, spread):
        for k, h in enumerate(hx): q = empty('Highlighter', c, ((k - 2) * spread, 0, 0), par); cyl('Highlighter body', c, .034, .24, (0, 0, 0), glow('Pen ' + h, h, 1.6), q, axis='Y', verts=12); cyl('Highlighter cap', c, .037, .09, (0, -.14, 0), dark, q, axis='Y', verts=12)
    pens(hl, .07); nc(hl); q0 = CUTS('L09b')[0]; HO = Vector((PX - 2.2, -1.5, .85))
    for f in range(q0, SLAM + 1): A.key(hl, 'location', f, hd('Big', 'R', f) + Vector((0, 0, .05)) if f < SLAM - 1 else HO, 'LINEAR')
    win(hl, [(q0, SLAM)])
    for k, h in enumerate(hx): q = empty('Flying highlighter', c, (0, 0, 0)); cyl('Highlighter body', c, .04, .27, (0, 0, 0), glow('Pen ' + h, h, 1.6), q, axis='Y', verts=12); cyl('Highlighter cap', c, .043, .1, (0, -.15, 0), dark, q, axis='Y', verts=12); nc(q); ballistic(q, SLAM, HO, (-.9 + .42 * k, -.25 + .12 * (k % 2), 2.0 + .25 * (k % 3)), (6, 4, 5), .85, nxt('L09b')); win(q, [(SLAM, CUTS('L09b')[1])])
    poof(HO, SLAM, ('F6FF3D', 'FF5CA8', '35D0FF'), 16, .07, .9)
    # phone on a tripod: the view counter spins
    tp = empty('Filming phone', c, (PX + 1.32, -2.2, 0)); [cyl('Tripod leg', c, .018, 1.3, (.16 * math.cos(a), .16 * math.sin(a), .62), dark, tp, verts=6, rot=(.22 * math.sin(a), -.22 * math.cos(a), 0)) for a in (1.57, 3.66, 5.76)]; h = empty('Phone head', c, (0, 0, 1.5), tp); h.rotation_euler.z = -.12
    box('Big phone', c, (.5, .05, .86), (0, 0, 0), dark, h, bevel=.03); box('Big phone screen', c, (.45, .012, .8), (0, -.03, 0), glow('Phone video', '5B21B6', 1.5), h, bevel=0); box('Big phone bar', c, (.45, .014, .2), (0, -.034, -.02), glow('Phone bar', 'FF2E63', 1.8), h, bevel=0); label(c, 'Phone views word', 'VIEWS', (0, -.045, -.2), .11, glow('White glow', 'FFFFFF', 3), h, rotation=FRONT); label(c, 'Phone live word', 'LIVE', (0, -.045, .27), .13, glow('White glow', 'FFFFFF', 3), h, rotation=FRONT)
    nc(tp); w0, w1 = CUTS('L09b')[1], CUTS('L09b')[2]; win(tp, [(w0, w1)]); n = 0
    for k, f in enumerate(range(w0, w1, 2)): n = int(1200 * 1.46 ** k) + rnd.randint(11, 900); l = label(c, 'Phone views', f'{min(n, 9876543):,}', (0, -.048, -.02), .115, glow('White glow', 'FFFFFF', 3), h, rotation=FRONT); l['noclip'] = True; win(l, [(f, min(f + 2, w1))])
    # ---- the shadow with dreads slides over the hood
    sd = empty('Dread shadow', c, (0, 0, 0)); sm = V._fx_mat('FX shadow', rig.srgb('08051A'), .05, alpha=.72); cyl('Shadow head', c, .27, .006, (0, 0, 0), sm, sd, verts=24); box('Shadow body', c, (.8, .75, .006), (0, -.62, 0), sm, sd, bevel=0)
    for k in range(9): a = math.radians(-120 + 30 * k) ; box('Shadow dread', c, (.07, .46, .006), (.3 * math.sin(a), .0 + .24 * math.cos(a) - .1, .0005 * k), sm, sd, bevel=0, rot=(0, 0, -a))
    nc(sd)
    for f in range(SHADOW - 2, nxt('L10c'), 2): u = smooth((f - SHADOW + 2) / 14.); A.key(sd, 'location', f, (PX + lerp(3.1, 4.1, u) + .02 * math.sin(f * .3), .55, .812), 'LINEAR')
    win(sd, [(SHADOW - 2, nxt('L10c'))])
    # ---- swinging chain over KC's slide
    sc = empty('Swung chain', c, (0, 0, 0)); N = 20; sg = [rig.torus('Swung link', c, .06, .02, (0, -.09 * k, 0), gold, sc, rot=(0, math.pi / 2 * (k % 2), 0), seg=12) for k in range(N)]; nc(sc); s0 = SLIDE - 6; s1 = SLIDE + 14
    for f in range(at('L11'), s1 + 1): u = smooth((f - s0) / (s1 - s0 - 4)); p = hd('Big', 'R', f); A.key(sc, 'location', f, p, 'LINEAR'); A.key(sc, 'rotation_euler', f, (.12 - .18 * math.sin(math.pi * u), 0, lerp(1.5, -1.5, u)), 'LINEAR')
    win(sc, [(at('L11'), min(s1, CUTS('L11')[1]))])
    # ---- speakers pump; every ring goes gold when the phone goes in
    for e, cn, cy, go in SP:
        for o in cy: win(o, [(at('L09'), PLUG), (at('L12'), END - 3)])
        for o in go: win(o, [(PLUG, at('L12'))])
        for o in cn:
            for f in range(at('L09') - 1, at('L13')): v = abs(math.sin(math.pi * (f - 1) / BEAT)) if f < at('L11') else (.0 if f < WAVE else 2.2 * math.exp(-(f - WAVE) / 9.)); A.key(o, 'scale', f, (1 + .07 * v, 1 + .8 * v, 1 + .07 * v), 'LINEAR')
    sx, sy = SP[0][0].location.x, SP[0][0].location.y; dock = Vector((sx + .25, sy - .64, 1.28)); nc([box('Dock plate', c, (.42, .1, .5), dock + Vector((0, .07, 0)), gold, bevel=.02), box('Dock slot', c, (.26, .04, .36), dock + Vector((0, .0, 0)), dark), label(c, 'Dock text', 'PLUG IN', dock + Vector((0, .01, .31)), .09, glow('LED cyan', '22E1FF', 4), rotation=FRONT)])
    dp = empty('Docked phone', c, dock + Vector((0, -.04, 0))); duty(dp); nc(dp); win(dp, [(PLUG, END - 3)]); poof(dock + Vector((0, -.1, .1)), PLUG, ('FFC93C', 'FFFFFF'), 14, .06, .8)
    for k in range(5): wave(c, (sx + 1.2, -.3, 1.5), (PX + 5.5, -.4, 1.6), WAVE - 1 + 3 * k, WAVE + 12 + 3 * k, .8, 3.0, .03, ('FFB400', 'FFE27A')[k % 2], 'Mom wave')
    for k in range(2): wave(c, (sx + 1.2, -.3, 1.5), (sx + 2.2, -1.2, 1.6), PLUG + 2 + 7 * k, PLUG + 14 + 7 * k, .3, 1.3, .03, 'FFB400', 'Mom wave')
    # cars: alarms, jumps, and the ground shake at the end
    for k, (e, hl_, al) in enumerate(RD):
        for o in al: win(o, [(f, f + 5) for f in range(WAVE + 5 + 2 * k, at('L13') - 6, 10)])
        z0 = Vector(e.location)
        for f in range(at('L09') - 1, END - 3, 1):
            j = .02 * abs(math.sin(math.pi * (f - 1) / BEAT)) if f < at('L11') else 0.; d = f - WAVE
            if 0 <= d < 14: j = .16 * math.exp(-d / 5.) * abs(math.sin(d * .75))
            if f == SLAM or 0 <= f - SLAM < 8 and k == 1: j = .05 * math.exp(-(f - SLAM) / 3.)
            if f >= SHAKE: j = .06 * abs(math.sin((f - SHAKE) * 1.4))
            A.key(e, 'location', f, z0 + Vector((0, 0, j)), 'LINEAR')
    # ---- dreads pop back into an afro, the glasses land on his nose
    hp = Vector((PX + P0[0], P0[1], 1.5)); poof(hp, POP, ('FFFFFF', 'FFC93C', 'B388FF'), 26, .15, .95, 12); ln = POP + 10
    for o in X['glasses']:
        b = o.location.copy(); A.key(o, 'location', 1, b, 'CONSTANT')
        for k in range(12): f = POP + k; u = min(1, k / 10.); z = .9 * (1 - u * u) if k <= 10 else 0; A.key(o, 'location', f, b + Vector((0, 0, z + (.02 if k == 11 else 0))), 'LINEAR')
        A.key(o, 'location', POP + 13, b, 'CONSTANT')
    for k in range(12):                                # beads and dread ends fly off
        o = cyl('Loose dread', c, .03, rnd.uniform(.2, .36), (0, 0, 0), bpy.data.materials['Big_Hair'], verts=8); o['noclip'] = True; a = k * math.tau / 12; ballistic(o, POP, hp + Vector((.2 * math.cos(a), .2 * math.sin(a), .1)), (2.6 * math.cos(a), 1.6 * math.sin(a) + .6, rnd.uniform(1, 3.4)), (8, 9, 2), .03, at('L12')); win(o, [(POP, at('L12'))])
    # ---- the money
    bag = empty('Duffel', c, (0, 0, 0)); dm = color('Duffel blue', '1D4ED8', rough=.8); cyl('Duffel body', c, .22, .72, (0, 0, 0), dm, bag, axis='X', verts=20); box('Duffel mouth', c, (.56, .3, .06), (0, 0, .17), color('Duffel inside', '0B1B52'), bag); [cyl('Duffel end', c, .225, .05, (.36 * s, 0, 0), color('Duffel trim', 'FFC02E'), bag, axis='X', verts=20) for s in (-1, 1)]
    for k in range(13): q = empty('Cash', c, (-.24 + .12 * (k % 5), -.1 + .1 * (k // 5), .24 + .03 * (k % 3)), bag); q.rotation_euler = (rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), rnd.uniform(-1, 1)); box('Cash stack', c, (.2, .1, .07), (0, 0, 0), color('Cash green', '2FBF5B', rough=.7), q, bevel=.008); box('Cash band', c, (.06, .104, .074), (0, 0, 0), color('Prop white', 'FFFFFF'), q, bevel=0)
    nc(bag)
    for f in range(at('L13') - 1, END - 3): scene.frame_set(max(f, at('L13'))); a, b = pos(cast['Mike'].hand('R')), pos(cast['Mike'].hand('L')); A.key(bag, 'location', f, (a + b) / 2 + Vector((0, -.15, .0)), 'LINEAR'); A.key(bag, 'rotation_euler', f, (0, 0, cast['Mike']['Root'].rotation_euler.z), 'LINEAR')
    win(bag, [(at('L13'), END - 3)])
    for i in range(20): q = box('Loose bill', c, (.2, .1, .004), (PX + rnd.uniform(-1.8, 1.8), rnd.uniform(-1.6, .6), .02), color('Cash green', '2FBF5B', rough=.7), rot=(0, 0, rnd.uniform(0, 3))); q['noclip'] = True; win(q, [(at('L13'), END - 3)])
    # ---- the reflection in the windshield
    f = X['refl']; suv = RD[0][0]; f['Root'].parent = suv; f['Root'].location = (.28, -.42, -.72); f['Root'].rotation_euler = (0, 0, math.radians(-14)); f['Root'].scale = (1.6,) * 3
    f['ArmR'].rotation_euler = (math.radians(-30), math.radians(20), 0); f['ArmL'].rotation_euler = (math.radians(-30), math.radians(-20), 0); cu = CUTS('L13')[1]
    for o in f['Root'].children_recursive: win(o, [(cu, END - 3)])
    for o in X['wink']: win(o, [(WINK, WINK + 9)])
    f.set_eyes(1, 6); f.set_mouth(1, 8)
    for k in range(cu, END - 2, 3): w = k / 30.; A.key(f['Head'], 'rotation_euler', k, (.05 * math.sin(w * 2.2) + (.16 if WINK <= k < WINK + 9 else 0), 0, .18 + .06 * math.sin(w * 1.6)), 'LINEAR')
    ws = box('SUV windshield', c, (1.62, .03, .9), (0, -.8, 1.56), V._fx_mat('FX windshield', rig.srgb('7FB2FF'), .35, alpha=.22), suv, bevel=0); ws['noclip'] = True
    l = bpy.data.lights.new('Reflection light', 'POINT'); l.color = (1, .75, .9); l.use_shadow = False; o = bpy.data.objects.new('Reflection light', l); c.objects.link(o); o.location = (PX + .75, 1.55, 1.9); l.energy = 0; l.keyframe_insert('energy', frame=cu - 1); l.energy = 32; l.keyframe_insert('energy', frame=cu)
    # ---- moving beams behind the party
    for k, (x, y, hx) in enumerate(((-7.6, 5.6, 'FF3EA5'), (7.6, 5.6, '22E1FF'), (-1.2, 6.6, 'FFD23F'), (4.4, 6.6, 'B026FF'))):
        bm = V._fx_mat('FX beam ' + hx, rig.srgb(hx), 1.6, alpha=.13); e = empty('Party beam', c, (PX + x, y, .4)); o = V.cone('Party beam cone', c, .08, 1.3, 16, (0, 0, 8), bm); o.parent = e; cyl('Party beam drum', c, .25, .4, (0, 0, -.1), dark, e); nc(e)
        for f in range(at('L09') - 1, END, 4): A.key(e, 'rotation_euler', f, (.2 + .12 * math.sin(f * .05 + k), .5 * math.sin(f * .07 + 1.7 * k), 0), 'LINEAR')
        win(e, [(at('L09'), PLUG), (PLUG, END - 3)])


# ------------------------------------------------------------------ build
CAPTION_FIX = {}
FILL = ('L01 3', 'L02b 1', 'L04 1', 'L04 3', 'L05b 1', 'L05b 2', 'L06 1', 'L06b 1', 'L07b 2', 'L09 3', 'L10b 2', 'L11 3', 'L11b 2', 'L12 1', 'L12b 2', 'L13 1', 'L13 2')
KFILL = 13.


def face_fill(scene, cov, cast):
    """one soft shadowless light beside the lens on close-ups, so dark faces read; off in every other shot"""
    c = coll('EP45 face fill'); l = bpy.data.lights.new('Face fill', 'POINT'); l.color = (1, .93, .84); l.shadow_soft_size = .5; l.use_shadow = False; l.specular_factor = .2; o = bpy.data.objects.new('Face fill', l); c.objects.link(o)
    def en(f, v): l.energy = v; l.keyframe_insert('energy', frame=f)
    on = []
    for s in cov.shots:
        if not ('ECU' in s['style'] or any(s['camera'].endswith(' ' + x) for x in FILL)): continue
        cam = bpy.data.objects[s['camera']]
        fill, offset = (KFILL * 2.4, (-.45, 0, .45)) if s['camera'].endswith(' L03 1') else (KFILL, (.15, 0, .35))
        for f in range(s['f0'], s['f1'], 3): scene.frame_set(f); p = cam.matrix_world.translation; h = cast[s['subject']]['Head'].matrix_world.translation; d = max(.8, (p - h).length); A.key(o, 'location', f, p + Vector(offset), 'CONSTANT'); en(f, fill * d * d)
        on.append((s['f0'], s['f1']))
    for a, b in on:
        if not any(x == b for x, _ in on): en(b, 0.)
    en(0, 0.)
    for fc in A.fcurves(l):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'


def main():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene; V.render_settings(scene, END); V.sky(scene, '1A1F8F', 'A63DD6', .7)
    lc = coll('EP45 lounge'); E39.lounge(lc); boom = lounge_extras(lc); BT = bathroom(coll('EP45 bathroom')); pc = coll('EP45 lot'); lot(pc); kitchen(coll('EP45 kitchen'))
    RD = [ride(pc, 'SUV', .75, 3.35, 0, '5B17B8', True, 'B1G M1KE'), ride(pc, 'Roadster', -2.65, -.35, 0, 'FFB000'), ride(pc, 'Sedan', 4.15, 1.4, 0, '0FA3A3')]; SP = [speakers(pc, 'Speaker stack', -4.95, 1.2, 0), speakers(pc, 'Speaker stack B', 6.6, 3.4, -.25)]
    tag([x for e, _, _ in RD for x in e.children_recursive], 'lot', 'dressing', 'cars'); tag([x for e, *_ in SP for x in e.children_recursive], 'lot', 'dressing', 'speakers')
    c = coll('EP45 props and effects'); CART = laundry_cart(coll('EP45 cart')); cast, X = new_cast(); mains = list(cast); kids = ('KC', 'Mir', 'Michael', 'Mike'); bpy.context.view_layer.update()
    segs = blocking(); X['segs'] = segs; perf = V.Perf(scene, fluid=True)
    PANIC = [(37, HOOK), (QUAKE, at('L05')), (at('L07'), at('L08')), (WAVE, POP), (SHAKE, END - 3)]
    perf.panic = PANIC; windows = {n: [] for n in mains}; cool = ('Big', 'Mom', *DN)
    for a, b, sid, moves in segs:
        line = next((r for r in P['lines'] if r['f0'] <= a < max(r['f1'], nxt(r['id']))), None); spk = who(line) if line else None; perf.focus_name = spk; perf.focus = None
        for n, mv in moves.items():
            if n == 'Mir' and a == at('L05'):
                # The reverse angle starts with Mir already turned toward the lens.
                key = cast[n]['Root'].name
                perf.prev.pop(key, None)
                perf.pin.pop(key, None)
            keep = perf.panic if n in cool else None
            if keep is not None: perf.panic = []
            perf.run(cast[n], a, b, mv, speaking=(n == spk and (not line['vo'] or n == 'Mom') and 'pose' not in mv), seed=sum(map(ord, n)) + a)
            if keep is not None: perf.panic = keep
            windows[n].append((a, b))
    windows['Michael'] = [(a, min(b, QUAKE + 8)) for a, b in windows['Michael']]
    groove(cast); custom_motion(cast, CART); V.secondary({n: cast[n] for n in mains}, END); effects(scene, cast, c, X, BT, CART, RD, SP, boom)
    loopers = ('KC', 'Mir', 'Big'); own = {}; owner = {}
    for n in mains:
        for o in cast[n]['Root'].children_recursive:
            fc = [k for k in A.fcurves(o) if k.data_path == 'hide_render'] if o.animation_data else []
            if fc: own[o] = [bool(fc[0].evaluate(f)) for f in range(0, END + 2)]; owner[o] = n
        V.visibility(cast[n], windows[n] + ([LOOP] if n in loopers else []), END)
    for o, hid in own.items():
        n = owner[o]; ws = windows[n] + ([LOOP] if n in loopers else []); prev = None; edges = {f for w in ws for f in w}
        for f in range(1, END + 1):
            h = hid[f] or not any(a <= f < b for a, b in ws)
            if h != prev or f in edges: A.key(o, 'hide_render', f, h, 'CONSTANT'); A.key(o, 'hide_viewport', f, h, 'CONSTANT')
            prev = h
    H = V.sample_heads(scene, {n: cast[n] for n in mains}, END)
    shots = V.Shots(scene, cast, H, shakes=[(4, .08), (QUAKE, .12), (DROP, .06), (CARTF, .07), (SLAM, .05), (WAVE, .12), (SHAKE, .10)]); shots.kscale = 1.6
    seg_set = lambda f: next(s for a, b, s, m in segs if a <= f < b)
    def inwin(n, f0, f1):
        cur = None
        for x, y in sorted(windows.get(n, [])):
            cur = [x, y] if cur is None or x > cur[1] else [cur[0], max(cur[1], y)]
            if cur[0] <= f0 and f1 <= cur[1]: return True
        return False
    for i, row in enumerate(P['lines']):
        a = row['f0'] if i else 1; b = nxt(row['id']); plan = SHOTS[row['id']]; cuts = [a, *SPLIT.get(row['id'], ()), b]
        for k in range(len(cuts) - 1):
            st, subj, lis, opt = plan[k]; f0, f1 = cuts[k], cuts[k + 1]; ctx = row['id'] + ' ' + str(k + 1); last = shots.cov.shots[-1]['style'] if shots.cov.shots else None
            if last == st: print('STYLE swap', ctx, st, flush=True); st = TRACK if st == WIDE else WIDE
            if not inwin(subj, f0, f1): print('SUBJECT not present', ctx, subj, f0, f1, flush=True)
            shots.add(f0, f1, st, subj, ctx, set_id=opt.get('set') or seg_set(f0), stunt=row['id'] in STUNT, fixed=opt.get('fixed'))
    cov = shots.cov
    V.camera_fx(scene, cov, END, panic=('L01', 'L07', 'L11b'), footfalls=perf.footfalls, whip=8.)
    loopcam = V.loop_to_opening(scene, cov, {n: cast[n] for n in mains}, END, keep_objects=(CART,))
    for o, hid in own.items():
        for f in range(END - 3, END): A.key(o, 'hide_render', f, hid[1], 'CONSTANT'); A.key(o, 'hide_viewport', f, hid[1], 'CONSTANT')
    V.IMPACTS[:] = [B[k] for k in B if k.startswith('IMPACT')]
    V.hitstop(cast, [WAVE], 3); V.squash(cast, perf); V.action_fx(scene, coll('EP45 action FX'), cast, perf, END, heavy=()); V.fx_finalize(scene, cov, cast, END)
    faces = A.Faces({n: cast[n] for n in mains}, END); mood = {'L01': 5, 'L05': 4, 'L05b': 5, 'L10b': 5, 'L12b': 2, 'L13': 5, 'L02': 2, 'L11': 4}
    for row in P['lines']:
        w = who(row); e = mood.get(row['id'], 0); f1 = nxt(row['id'])
        for n in kids: faces.expr(n, row['f0'], f1, eyes=e if n == w or e == 5 else 0, mouth=5 if e == 5 else 0)
        for n in DN: faces.expr(n, row['f0'], f1, eyes=5 if row['id'] == 'L11b' else 2, mouth=5 if row['id'] == 'L11b' else 2)
        faces.expr('Big', row['f0'], f1, eyes=4 if row['id'] in ('L01', 'L07', 'L07b', 'L11') else (5 if row['id'] == 'L11b' else 6), mouth=4 if row['id'] in ('L01', 'L07') else (5 if row['id'] == 'L11b' else 8)); faces.expr('Mom', row['f0'], f1, eyes=6 if row['id'] == 'L10' else 4, mouth=7)
        if not row['vo'] or w == 'Mom': faces.lipsync(w, str(AUD / row['file']), row['start'])
    calm = ('Big', 'Mom', 'Mike', *DN); V.react_faces(faces, segs, mains, skip=calm); V.danger_faces(faces, segs, mains, skip=calm, panic=PANIC)
    faces.expr('Michael', at('L03b'), at('L03b', .4), eyes=5); faces.expr('Mike', POP, at('L12'), eyes=5, mouth=7); faces.expr('Mir', at('L11b'), at('L12'), eyes=5, mouth=5); faces.expr('KC', CUTS('L10')[0], CUTS('L10')[1], eyes=5, mouth=5); faces.expr('KC', CUTS('L10c')[1], PLUG, eyes=4)
    faces.finalize()
    V.pop_light(scene, [(0, 4.1, -4.5), (BX, 3., -3.), (PX, 5., -4.), (KX, 2.4, -2.)], exposure=-.35)
    for tag_, (up, zoom) in CAPTION_FIX.items(): cam = next(o for o in bpy.data.objects if o.type == 'CAMERA' and o.name.endswith(' ' + tag_)); cam.data.shift_y = -up; cam.data.lens *= zoom
    face_fill(scene, cov, cast); scene_audio(scene, P, AUD, 'EP45')
    from kc.sets_ep08 import smooth_materials
    smooth_materials()
    for name, frame in B.items(): scene.timeline_markers.new(name, frame=frame)
    scene['qa_v21'] = json.dumps(dict(spectacle_objects=['Laundry cart', 'Speaker stack', 'Mom wave'], exception_windows=[], sets=[dict(id=k, kind=v['kind']) for k, v in SETS.items()], vehicles=[], buildings=[])); scene['episode'] = 'EP45'; scene['shots'] = json.dumps(cov.shots)
    from kc import camsmooth_ep45; camsmooth_ep45.apply(scene)
    scene.frame_set(1); op = bpy.data.objects[cov.shots[0]['camera']]; loopcam.animation_data_clear(); loopcam.data.animation_data_clear(); loopcam.matrix_world = op.matrix_world.copy(); loopcam.data.lens = op.data.lens
    scene.frame_set(1); scene.camera = op; bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'ep45.blend'))
    (REPORT / 'build.log').write_text(f'Built {END - 1} frames, {len(cov.shots)} shots; lot dancers are placed per shot (PTS)', encoding='utf-8')


if __name__ == '__main__':
    try: main()
    except Exception:
        (REPORT / 'build.log').write_text(traceback.format_exc(), encoding='utf-8'); raise
