"""Season recap INTROS (S1/S2/S3) in the current EP45 style.

Kendal 2026-12-19: Grok's season recaps stay; only the intro animation/motion and the transition screens get redone.
The intro voices are Grok's (cut by production/intro-seasons-audio.py into Audio/INTRO_S<n>/).
Build:  blender -b --factory-startup --gpu-backend opengl -P intro_seasons.py -- <season>   ->  intro_s<n>.blend
"""
import json, math, random, sys, traceback
from pathlib import Path
import bpy
from mathutils import Vector
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kc import anim as A, rig
from kc import v21_show as V
from kc.camera_ep12 import WIDE, ECU, TRACK, OTS
from kc.util import box, coll, cyl, sphere, empty, emit_mat
from kc.sets_ep04 import color
from ep12 import scene_audio
import ep39 as E39
from ep39 import face

SEASON = int(sys.argv[sys.argv.index('--') + 1]) if '--' in sys.argv else 1
ROOT = HERE.parents[1]; AUD = ROOT / f'Audio/INTRO_S{SEASON}'; REPORT = HERE / f'renders/INTRO_S{SEASON}'; REPORT.mkdir(parents=True, exist_ok=True)
P = json.loads((AUD / 'timeline.json').read_text(encoding='utf-8')); END = P['end']
ROWS = {r['id']: r for r in P['lines']}
def at(lid, t=0.): r = ROWS[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
def nxt(lid):
    ids = [r['id'] for r in P['lines']]; i = ids.index(lid)
    return P['lines'][i + 1]['f0'] if i + 1 < len(ids) else END

MAIN = ('KC', 'Mir', 'Michael', 'Wayne', 'Terry')
Y0 = -.55                                   # front row on the rug
MARK = dict(Wayne=(-2.9, Y0 + .9), Michael=(-2.1, Y0 + .1), KC=(-1.0, Y0 - .25), Mir=(.1, Y0 + .1), Terry=(.9, Y0 + .9))   # two-row V: fits a 9:16 wide
if SEASON == 3: MARK = dict(Wayne=(-1.6, Y0 - .2), Terry=(-.4, Y0 - .2), KC=(.5, Y0 + .65), Mir=(1.7, Y0 + .15), Michael=(-3.0, Y0 + .45))   # Nia beat staging, kept all intro
L = lambda p: (p[0], p[1], 0)

# poses (deg, part: (x, y, z))
WAVE = dict(ArmR=(-160, -18, 0), ArmL=(-10, -6, 0))
POINT_ME = dict(ArmR=(-70, 0, 60), ArmL=(-12, -6, 0))
PRESENT = dict(ArmR=(-62, 34, 0), ArmL=(-62, -34, 0))
CROSS = dict(ArmR=(-70, 0, 42), ArmL=(-66, 0, -42))
HYPE = dict(ArmR=(-168, -22, 0), ArmL=(-168, 22, 0))
SHRUG = dict(ArmR=(-40, 50, 0), ArmL=(-40, -50, 0), Head=(0, 0, 10))
THUMB = dict(ArmR=(-95, 0, 18), ArmL=(-14, -6, 0))
GLASSES = dict(ArmR=(-150, 0, 40), ArmL=(-60, 0, -20))
WAG = dict(ArmR=(-120, 0, 0), ArmL=(-30, 0, -40))
YAP = lambda k: dict(ArmR=(-70 - 40 * (k % 2), 30, 0), ArmL=(-50 - 40 * ((k + 1) % 2), -30, 0))
PHONE = dict(ArmR=(-80, 0, 22), ArmL=(-12, -6, 0), Head=(16, 0, 0))
SCARED = dict(ArmR=(-118, -20, 0), ArmL=(-118, 20, 0))
FACEPALM = dict(ArmR=(-150, 0, 52), ArmL=(-10, -4, 0), Head=(14, 0, 0))
COVER = dict(ArmR=(-140, 0, 58), ArmL=(-60, 0, -30))
GAME = dict(ArmR=(-62, 0, 26), ArmL=(-62, 0, -26), Head=(10, 0, 0))
LEAN = dict(ArmR=(-20, 40, 0), ArmL=(-130, 0, -60), Torso=(0, 0, -8))
FIGHT = dict(ArmR=(-90, 0, 30), ArmL=(-70, 0, -30))


def st(n, pose=None, yaw=0., p=None, **k):
    return dict(kind=k.pop('kind', 'stand'), p0=L(p or MARK[n]), yaw=yaw, **({'pose': pose} if pose else {}), **k)
def go(n, kind, a, b, **k): return dict(kind=kind, p0=L(a), p1=L(b), yaw=face(a, b), yaw1=0., **k)


# ------------------------------------------------------------------ blocking per season
def blocking():
    S = []; seg = lambda a, b, m: S.append((a, b, 'lounge', m)) if b > a else None
    if SEASON == 1:
        c1 = at('L01', .42)                                         # KC walks in, then talks to camera
        seg(1, c1, dict(KC=go('KC', 'walk', (.7, -1.7), MARK['KC'])))
        seg(c1, at('L01', .75), dict(KC=st('KC', WAVE)))
        seg(at('L01', .75), nxt('L01'), dict(KC=st('KC', PRESENT)))
        m = at('L02', .45)                                          # Mir + Michael walk in from the couch side
        seg(nxt('L01'), m, dict(KC=st('KC', PRESENT, yaw=-30), Mir=go('Mir', 'walk', (2.7, -1.9), MARK['Mir']), Michael=go('Michael', 'walk', (-4.4, -.9), MARK['Michael'])))
        seg(m, nxt('L02'), dict(KC=st('KC', PRESENT, yaw=-20), Mir=st('Mir', dict(ArmR=(-88, 0, 20), ArmL=(-80, 0, -20)), yaw=-10), Michael=st('Michael', CROSS, yaw=20)))
        seg(nxt('L02'), at('L03', .45), dict(KC=st('KC', yaw=60), Mir=dict(kind='flinch', p0=L(MARK['Mir']), yaw=0, at=2), Michael=st('Michael', SCARED, yaw=30)))
        seg(at('L03', .45), nxt('L03'), dict(KC=st('KC', CROSS, yaw=50), Mir=st('Mir', THUMB), Michael=st('Michael', CROSS, yaw=40)))
        seg(nxt('L03'), at('L04', .5), dict(KC=st('KC', yaw=-40), Mir=st('Mir', yaw=-40), Michael=st('Michael', GLASSES)))
        seg(at('L04', .5), nxt('L04'), dict(KC=st('KC', yaw=-40), Mir=st('Mir', SHRUG, yaw=-40), Michael=st('Michael', WAG)))
        w = at('L05', .45)                                          # Wayne walks in already talking
        seg(nxt('L04'), w, dict(Wayne=go('Wayne', 'walk', (-4.5, -.9), MARK['Wayne']), Michael=st('Michael', yaw=-50), KC=st('KC', yaw=-30), Mir=st('Mir', yaw=-40)))
        for k in range(3): seg(w + k * (nxt('L05') - w) // 3, w + (k + 1) * (nxt('L05') - w) // 3, dict(Wayne=st('Wayne', YAP(k), yaw=10 + 12 * k), Michael=st('Michael', FACEPALM, yaw=-40), KC=st('KC', yaw=-30), Mir=st('Mir', SHRUG, yaw=-30)))
        j = at('L06', .3)                                           # Terry jogs in and hops onto his mark
        seg(nxt('L05'), j, dict(Terry=go('Terry', 'run', (2.8, -3.4), MARK['Terry']), KC=st('KC', yaw=40), Mir=st('Mir', yaw=50), Michael=st('Michael', yaw=30), Wayne=st('Wayne', YAP(1), yaw=40)))
        seg(j, j + 16, dict(Terry=dict(kind='jump', p0=L(MARK['Terry']), yaw=-20, h=.9), KC=st('KC', yaw=40), Mir=st('Mir', yaw=50), Michael=st('Michael', yaw=30), Wayne=st('Wayne', yaw=40)))
        seg(j + 16, j + 30, dict(Terry=dict(kind='land', p0=L(MARK['Terry']), yaw=0, h=.9), KC=st('KC', yaw=40), Mir=st('Mir', HYPE, yaw=50), Michael=st('Michael', yaw=30), Wayne=st('Wayne', yaw=40)))
        seg(j + 30, nxt('L06'), dict(Terry=st('Terry', LEAN), KC=st('KC', THUMB), Mir=st('Mir', HYPE, yaw=40), Michael=st('Michael', CROSS, yaw=20), Wayne=st('Wayne', PRESENT, yaw=30)))
        a, e = nxt('L06'), nxt('L07'); q = [a + round((e - a) * u) for u in (0, .25, .5, .75, 1)]   # the adventures: fight montage
        seg(q[0], q[1], dict(KC=st('KC', FIGHT), Mir=st('Mir', FIGHT), Michael=st('Michael', FIGHT), Wayne=st('Wayne', FIGHT), Terry=st('Terry', FIGHT)))
        seg(q[1], q[2], dict(KC=dict(kind='swing', p0=L(MARK['KC']), yaw=0, side='R'), Terry=dict(kind='swing', p0=L(MARK['Terry']), yaw=10, side='L'), Mir=dict(kind='duck', p0=L(MARK['Mir']), yaw=0, at=3), Michael=dict(kind='duck', p0=L(MARK['Michael']), yaw=0, at=5), Wayne=st('Wayne', SCARED)))
        seg(q[2], q[3], dict(KC=dict(kind='jump', p0=L(MARK['KC']), yaw=0, h=1.0), Terry=dict(kind='jump', p0=L(MARK['Terry']), yaw=0, h=1.1), Mir=st('Mir', HYPE), Michael=dict(kind='flinch', p0=L(MARK['Michael']), yaw=0, at=4), Wayne=dict(kind='swing', p0=L(MARK['Wayne']), yaw=0, side='R')))
        seg(q[3], q[4], dict(KC=dict(kind='land', p0=L(MARK['KC']), yaw=0, h=1.0), Terry=dict(kind='land', p0=L(MARK['Terry']), yaw=0, h=1.1), Mir=dict(kind='swing', p0=L(MARK['Mir']), yaw=0, side='R'), Michael=st('Michael', HYPE), Wayne=st('Wayne', HYPE)))
        b = at('L08', .55)                                          # phones buzz ... spoiler, not good
        ph = {n: st(n, PHONE) for n in MAIN}; seg(nxt('L07'), b, ph)
        seg(b, nxt('L08'), {n: dict(kind='flinch', p0=L(MARK[n]), yaw=0, at=1 + i) for i, n in enumerate(MAIN)})
        seg(nxt('L08'), at('L09', .3), {n: st(n, PRESENT if n != 'KC' else WAVE) for n in MAIN})
        seg(at('L09', .3), at('L09', .3) + 18, {n: dict(kind='jump', p0=L(MARK[n]), yaw=0, h=.85) for n in MAIN})
        seg(at('L09', .3) + 18, at('L09', .3) + 34, {n: dict(kind='land', p0=L(MARK[n]), yaw=0, h=.85) for n in MAIN})
        seg(at('L09', .3) + 34, END, {n: st(n, HYPE if n in ('Mir', 'Terry', 'KC') else PRESENT) for n in MAIN})
    elif SEASON == 2:
        allst = lambda **k: {n: k.get(n, st(n)) for n in MAIN}
        seg(1, at('L01', .5), allst(Mir=go('Mir', 'walk', (2.3, -1.9), MARK['Mir'], pose=dict(ArmR=(-95, 0, 10))), KC=st('KC', CROSS, yaw=40), Michael=st('Michael', yaw=40), Wayne=st('Wayne', yaw=30), Terry=st('Terry', yaw=-40)))
        seg(at('L01', .5), nxt('L01'), allst(Mir=st('Mir', dict(ArmR=(-150, 0, 10), ArmL=(-40, -30, 0))), KC=st('KC', CROSS, yaw=40), Michael=st('Michael', SCARED, yaw=40), Wayne=st('Wayne', HYPE, yaw=30), Terry=st('Terry', LEAN, yaw=-40)))
        seg(nxt('L01'), nxt('L02'), allst(KC=st('KC', dict(ArmR=(-75, 0, 0), ArmL=(-14, -6, 0)), yaw=50), Mir=st('Mir', SHRUG, yaw=-40), Michael=st('Michael', yaw=50), Wayne=st('Wayne', yaw=40), Terry=st('Terry', yaw=-30)))
        seg(nxt('L02'), nxt('L03'), allst(Michael=st('Michael', dict(ArmR=(-90, 0, -30), ArmL=(-12, -6, 0)), yaw=30), Mir=st('Mir', COVER, yaw=-30), KC=st('KC', CROSS, yaw=-20), Wayne=st('Wayne', yaw=40), Terry=st('Terry', yaw=-40)))
        w = nxt('L03'); e = nxt('L04')
        seg(w, w + 20, allst(Wayne=go('Wayne', 'walk', MARK['Wayne'], (-2.9, Y0 - .6)), KC=st('KC', yaw=-40), Mir=st('Mir', yaw=-40), Michael=st('Michael', yaw=-50), Terry=st('Terry', yaw=-30)))
        for k in range(3): seg(w + 20 + k * (e - w - 20) // 3, w + 20 + (k + 1) * (e - w - 20) // 3, allst(Wayne=st('Wayne', YAP(k), p=(-2.9, Y0 - .6), yaw=10 * k), KC=st('KC', yaw=-40), Mir=st('Mir', HYPE if k == 2 else None, yaw=-40), Michael=st('Michael', SCARED if k == 1 else None, yaw=-50), Terry=st('Terry', yaw=-30)))
        seg(nxt('L04'), nxt('L05'), allst(Mir=st('Mir', SHRUG), Wayne=st('Wayne', p=(-2.9, Y0 - .6), yaw=40), KC=st('KC', yaw=40), Michael=st('Michael', CROSS, yaw=40), Terry=st('Terry', yaw=-40)))
        bang = nxt('L05')                                          # the "totally safe" invention pops
        seg(bang, bang + 20, {n: dict(kind='flinch', p0=L(MARK[n] if n != 'Wayne' else (-2.9, Y0 - .6)), yaw=0, at=1 + (i % 3)) for i, n in enumerate(MAIN)})
        seg(bang + 20, at('L06', .7), allst(KC=st('KC', FACEPALM), Mir=st('Mir', THUMB), Michael=st('Michael', SCARED), Wayne=st('Wayne', SCARED, p=(-2.9, Y0 - .6)), Terry=st('Terry', CROSS)))
        z = at('L06', .7)
        seg(z, z + 16, {n: dict(kind='jump', p0=L(MARK[n] if n != 'Wayne' else (-2.9, Y0 - .6)), yaw=0, h=.8) for n in MAIN})
        seg(z + 16, END, {n: dict(kind='land', p0=L(MARK[n] if n != 'Wayne' else (-2.9, Y0 - .6)), yaw=0, h=.8) for n in MAIN})
    else:
        allst = lambda **k: {n: k.get(n, st(n)) for n in MAIN}
        WS, TS = MARK['Wayne'], MARK['Terry']                     # Wayne + Terry centre front for the Nia beat
        seg(1, nxt('L01'), allst(Wayne=st('Wayne', THUMB, yaw=-10), Terry=go('Terry', 'walk', (1.8, -2.7), TS), KC=st('KC', yaw=-30), Mir=st('Mir', yaw=-40), Michael=st('Michael', yaw=30)))
        seg(nxt('L01'), nxt('L02'), allst(Terry=st('Terry', dict(ArmR=(-75, 0, 50), ArmL=(-14, -6, 0)), yaw=-60), Wayne=st('Wayne', SCARED, yaw=50), KC=st('KC', yaw=-40), Mir=st('Mir', yaw=-40), Michael=st('Michael', yaw=30)))
        seg(nxt('L02'), nxt('L03'), allst(KC=st('KC', dict(ArmR=(-118, 0, 34), ArmL=(-14, -6, 0)), yaw=-20), Terry=st('Terry', CROSS, yaw=-40), Wayne=dict(kind='flinch', p0=L(WS), yaw=30, at=2), Mir=st('Mir', COVER, yaw=-40), Michael=st('Michael', yaw=40)))
        a, e = nxt('L03'), nxt('L04')                               # Mir + Michael game, the rest react
        seg(a, a + 24, allst(Mir=st('Mir', yaw=-20), Michael=st('Michael', yaw=20), KC=st('KC', PRESENT), Wayne=st('Wayne', yaw=30), Terry=st('Terry', yaw=-20)))
        seg(a + 24, e, allst(Mir=st('Mir', GAME, yaw=-20), Michael=st('Michael', GAME, yaw=20), KC=st('KC', PRESENT), Wayne=st('Wayne', yaw=30), Terry=st('Terry', LEAN, yaw=-20)))
        seg(e, nxt('L05'), allst(Michael=st('Michael', dict(ArmR=(-90, 0, 0), ArmL=(-90, 0, 0)), yaw=0), Mir=st('Mir', SHRUG, yaw=-50), KC=st('KC', yaw=-40), Wayne=st('Wayne', COVER, yaw=40), Terry=st('Terry', yaw=-40)))
        z = nxt('L05')
        seg(z, z + 8, {n: st(n, FIGHT) for n in MAIN})
        seg(z + 8, z + 26, {n: dict(kind='jump', p0=L(MARK[n]), yaw=0, h=.9) for n in MAIN})
        seg(z + 26, z + 42, {n: dict(kind='land', p0=L(MARK[n]), yaw=0, h=.9) for n in MAIN})
        seg(z + 42, END, {n: st(n, HYPE) for n in MAIN})
    return S


# ------------------------------------------------------------------ lenses: fixed, hand placed around the marks
def lens(style, who, segs, f):
    mv = next((m[who] for a, b, s, m in segs if a <= f < b and who in m), None)
    if mv: q0, q1 = mv['p0'], mv.get('p1', mv['p0']); u = .5 if style == WIDE else 1.; x, y = q0[0] + (q1[0] - q0[0]) * u, q0[1] + (q1[1] - q0[1]) * u
    else: x, y = MARK.get(who, MARK['KC'])
    hz = .35 if who == 'Wayne' else 0.; back = y > Y0 + .5
    if style == ECU: return ((x + .2, y - 2.5, (2.1 if back else 1.6) + hz), (x, y, 1.45 + hz), 32)
    if style == TRACK: return ((x + .4, y - 3.4, 2.35 if back else 1.65), (x, y, 1.2 + hz / 2), 26)
    if style == OTS: return ((x - .7, y - 3.0, 1.75), (x + .2, y, 1.1), 26)
    if who == 'ALL':
        xs = [q[0] for q in MARK.values()]; gx = (min(xs) + max(xs)) / 2; d = max(4.3, (max(xs) - min(xs)) + 1.0)
        return ((gx, Y0 - d, 1.75), (gx, Y0 + .3, 1.3), 19)
    return ((x + .3, y - 4.4, 1.7), (x, y, 1.25), 22)


# (style, subject) per line, split evenly (subject 'ALL' = group wide on KC's camera rules)
PLAN = {
    1: {'L01': [(TRACK, 'KC'), (WIDE, 'KC'), (ECU, 'KC')], 'L02': [(WIDE, 'ALL'), (TRACK, 'Mir')], 'L03': [(ECU, 'Mir')], 'L04': [(TRACK, 'Michael'), (ECU, 'Michael')],
        'L05': [(TRACK, 'Wayne'), (ECU, 'Wayne')], 'L06': [(TRACK, 'Terry'), (WIDE, 'ALL')], 'L07': [(TRACK, 'KC'), (WIDE, 'ALL'), (TRACK, 'Mir'), (WIDE, 'ALL')],
        'L08': [(ECU, 'KC'), (WIDE, 'ALL')], 'L09': [(TRACK, 'KC'), (WIDE, 'ALL')]},
    2: {'L01': [(TRACK, 'Mir'), (ECU, 'Mir')], 'L02': [(TRACK, 'KC')], 'L03': [(ECU, 'Michael')], 'L04': [(WIDE, 'Wayne'), (ECU, 'Wayne')], 'L05': [(TRACK, 'Mir')],
        'L06': [(WIDE, 'ALL'), (ECU, 'KC'), (WIDE, 'ALL')]},
    3: {'L01': [(WIDE, 'Wayne'), (ECU, 'Wayne')], 'L02': [(TRACK, 'Terry')], 'L03': [(ECU, 'KC')], 'L04': [(WIDE, 'ALL'), (TRACK, 'Michael'), (ECU, 'Mir')],
        'L05': [(TRACK, 'Michael')], 'L06': [(WIDE, 'ALL')]},
}[SEASON]


# ------------------------------------------------------------------ props + effects
def props(cast, segs):
    c = coll('Intro props'); gl = lambda n, h, s=2.5: emit_mat(n, rig.srgb(h), s)
    def item(actor, side, name, build, w):
        e = empty(name, c, (0, 0, 0), cast[actor].hand(side)); build(e)
        for o in [e, *e.children_recursive]: o['noclip'] = True; o['actor'] = actor
        V.show_window(e, w, END); return e
    def phone(e): box('Phone case', c, (.17, .04, .32), (0, -.02, -.1), color('Phone black', '1A1C20'), e); box('Phone screen', c, (.15, .012, .28), (0, -.045, -.1), gl('Phone glow', '8EC5FF'), e)
    def gadget(e):
        box('Gadget body', c, (.26, .2, .2), (0, -.06, -.12), color('Gadget teal', '1F9C96', metal=.4), e)
        for k in range(3): sphere('Gadget light', c, .03, (-.08 + .08 * k, -.17, -.07), gl('Gadget led ' + 'FF3EA5FFD23F8AC926'[6 * k:6 * k + 6], 'FF3EA5FFD23F8AC926'[6 * k:6 * k + 6], 4), e, segs=8)
        cyl('Gadget antenna', c, .012, .22, (.08, -.06, .06), color('Prop black', '1A1C20'), e, verts=6)
    def can(e): cyl('Energy can', c, .07, .26, (0, -.06, -.1), gl('Can glow', '7CFF4F', 1.8), e, verts=18); cyl('Can rim', c, .072, .03, (0, -.06, .03), color('Can rim', 'D9DEE6', metal=.8), e, verts=18)
    def pad(e): box('Controller', c, (.24, .1, .07), (0, -.08, -.06), color('Pad black', '20232B'), e); sphere('Pad button', c, .022, (.06, -.13, -.04), gl('Pad red', 'FF3B3B', 3), e, segs=8)
    def book(e):
        box('Rule book pages', c, (.3, .1, .4), (0, -.04, -.13), color('Prop ivory', 'FFF4DB'), e)
        for y in (-.105, .025): box('Rule book cover', c, (.33, .025, .43), (0, y, -.13), color('Rule book red', 'B5172F'), e)
    fx = []
    if SEASON == 1:
        item('Mir', 'R', 'Mir gadget', gadget, [(at('L02'), nxt('L07'))]); item('Michael', 'L', 'Michael rule book', book, [(at('L04'), nxt('L06'))])
        for n in MAIN: item(n, 'R', n + ' phone', phone, [(nxt('L07'), at('L08', .55) + 3)])
        fx += [(at('L03') + 2, (MARK['Mir'][0] + .3, MARK['Mir'][1] - .3, 1.2), ('FFD23F', 'FF7A00', 'FFFFFF'))]
        fx += [(at('L07', u), (MARK[n][0], MARK[n][1] - .4, 1.3), ('3A86FF', 'FF70A6', 'FFD23F')) for u, n in ((.3, 'KC'), (.55, 'Terry'), (.8, 'Mir'))]
    elif SEASON == 2:
        item('Mir', 'R', 'Mir energy can', can, [(1, nxt('L05') + 1)])
        fx += [(nxt('L05'), (MARK['Mir'][0] + .2, MARK['Mir'][1] - .35, 1.35), ('7CFF4F', 'FFFFFF', 'FFD23F')), (nxt('L05') + 4, (MARK['Mir'][0] - .3, MARK['Mir'][1] - .2, 1.6), ('7CFF4F', 'B8FFB0'))]
    else:
        for n in ('Mir', 'Michael'): item(n, 'R', n + ' controller', pad, [(nxt('L03') + 24, nxt('L04'))])
        fx += [(nxt('L05') + 12, (MARK[n][0], MARK[n][1] - .3, 2.2), ('FFD23F', 'FF3EA5', '3A86FF')) for n in ('KC', 'Mir', 'Terry')]
    for f, p, hx in fx: poof(p, f, hx)
    return [f for f, _, _ in fx]


def poof(p, f, hexes, n=16, r=.15, spread=.8, dur=13, seed=1):
    rnd = random.Random(seed * 100 + f); c = coll('Intro poofs')
    for i in range(n):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, .6), rnd.uniform(-.5, 1))).normalized() * spread * rnd.uniform(.5, 1.2); h = hexes[i % len(hexes)]
        o = V._ball(c, 'FX poof', r * rnd.uniform(.4, .85), p, V._fx_mat('FX poof ' + h, rig.srgb(h), 1.6), [(f, f + dur)], segs=8)
        for k, u in ((0, .15), (3, .7), (7, .95), (dur - 1, 1.1)): V.kf(o, 'location', f + k, Vector(p) + d * u); V.kf(o, 'scale', f + k, (.5 + 1.1 * u,) * 3 if k < dur - 1 else (.05,) * 3)


def face_fill(scene, cov, cast):
    """soft shadowless light beside the lens on close-ups so dark faces read (EP45 recipe)"""
    c = coll('Intro face fill'); l = bpy.data.lights.new('Face fill', 'POINT'); l.color = (1, .93, .84); l.shadow_soft_size = .5; l.use_shadow = False; l.specular_factor = .2; o = bpy.data.objects.new('Face fill', l); c.objects.link(o)
    def en(f, v): l.energy = v; l.keyframe_insert('energy', frame=f)
    on = []
    for s in cov.shots:
        if 'ECU' not in s['style'] and 'TRACK' not in s['style']: continue
        cam = bpy.data.objects[s['camera']]
        for f in range(s['f0'], s['f1'], 3): scene.frame_set(f); p = cam.matrix_world.translation; h = cast[s['subject']]['Head'].matrix_world.translation; d = max(.8, (p - h).length); A.key(o, 'location', f, p + Vector((.15, 0, .35)), 'CONSTANT'); en(f, 13. * d * d)
        on.append((s['f0'], s['f1']))
    for a, b in on:
        if not any(x == b for x, _ in on): en(b, 0.)
    en(0, 0.)
    for fc in A.fcurves(l):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'


def main():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene; V.render_settings(scene, END); V.sky(scene, '2F80ED', '9AD0FF', .75)
    E39.lounge(coll('Intro lounge'))
    cast = V.build_cast(list(MAIN), {})
    for n, x in cast.items(): V.mark_actor(x, n)
    bpy.context.view_layer.update()
    segs = blocking(); perf = V.Perf(scene, fluid=True); windows = {n: [] for n in MAIN}
    for a, b, sid, moves in segs:
        line = next((r for r in P['lines'] if r['f0'] <= a < max(r['f1'], nxt(r['id']))), None); spk = line['speaker'] if line else None
        perf.focus_name = spk; perf.focus = None
        for n, mv in moves.items():
            perf.run(cast[n], a, b, mv, speaking=(line is not None and n == spk and not line['vo'] and 'pose' not in mv), seed=sum(map(ord, n)) + a)
            windows[n].append((a, b))
    V.secondary({n: cast[n] for n in MAIN}, END)
    for n in MAIN: V.visibility(cast[n], windows[n], END)
    impacts = props(cast, segs)
    H = V.sample_heads(scene, {n: cast[n] for n in MAIN}, END)
    shots = V.Shots(scene, cast, H, shakes=[(f, .07) for f in impacts]); shots.kscale = 1.6
    def inwin(n, f0, f1):
        if n == 'ALL': return True
        cur = None
        for x, y in sorted(windows[n]):
            cur = [x, y] if cur is None or x > cur[1] else [cur[0], max(cur[1], y)]
            if cur[0] <= f0 and f1 <= cur[1]: return True
        return False
    for i, row in enumerate(P['lines']):
        a = row['f0'] if i else 1; b = nxt(row['id']); plan = PLAN[row['id']]; k_ = len(plan)
        cuts = [a + round((b - a) * j / k_) for j in range(k_ + 1)]
        for k in range(k_):
            stl, subj = plan[k]; f0, f1 = cuts[k], cuts[k + 1]; ctx = row['id'] + ' ' + str(k + 1)
            last = shots.cov.shots[-1]['style'] if shots.cov.shots else None
            if last == stl: print('STYLE swap', ctx, stl, flush=True); stl = TRACK if stl == WIDE else WIDE
            who = 'KC' if subj == 'ALL' else subj
            if not inwin(who, f0, f1): print('SUBJECT not present', ctx, who, f0, f1, flush=True)
            shots.add(f0, f1, stl, who, ctx, set_id='lounge', stunt=(row['id'] in ('L07',) or subj == 'ALL'), fixed=lens(stl, subj, segs, f0 + (f1 - f0) // 2))
    cov = shots.cov
    V.camera_fx(scene, cov, END, panic=(), footfalls=perf.footfalls, whip=8.)
    V.IMPACTS[:] = impacts
    V.squash(cast, perf); V.action_fx(scene, coll('Intro action FX'), cast, perf, END, heavy=()); V.fx_finalize(scene, cov, cast, END)
    faces = A.Faces({n: cast[n] for n in MAIN}, END)
    for row in P['lines']:
        f1 = nxt(row['id'])
        for n in MAIN: faces.expr(n, row['f0'], f1, eyes=2, mouth=2)
        if not row['vo']: faces.lipsync(row['speaker'], str(AUD / row['file']), row['start'])
    if SEASON == 1: faces.lipsync('Wayne', str(AUD / ROWS['L05']['file']), ROWS['L05']['start'], gain=.8)   # Wayne yapping while KC describes him
    V.react_faces(faces, segs, list(MAIN)); faces.finalize()
    V.pop_light(scene, [(-1.0, 4.1, -4.5)], exposure=-.35)
    face_fill(scene, cov, cast); scene_audio(scene, P, AUD, f'INTRO_S{SEASON}')
    from kc.sets_ep08 import smooth_materials
    smooth_materials()
    scene['episode'] = f'INTRO_S{SEASON}'; scene['shots'] = json.dumps(cov.shots)
    scene.frame_set(1); scene.camera = bpy.data.objects[cov.shots[0]['camera']]
    bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / f'intro_s{SEASON}.blend'))
    (REPORT / 'build.log').write_text(f'Built {END - 1} frames, {len(cov.shots)} shots', encoding='utf-8')


if __name__ == '__main__':
    try: main()
    except Exception:
        (REPORT / 'build.log').write_text(traceback.format_exc(), encoding='utf-8'); raise
