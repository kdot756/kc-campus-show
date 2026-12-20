"""EP37 Mrs. Claus Kidnapped My Roommate (Part 1, Kendal's requested two-parter remake of EP32 in the EP35-v5 / EP36 style):
dorm toy drive, Wayne's cursed wish bell, the candy-cane portal blizzard, giant Mrs. Claus carries Wayne off, KC's portal save,
Mr. M's keys, the squad floors it toward the North Pole. Structure follows ep36.py; Mrs. Claus look copied from ep32.py (read only)."""
import json, math, os, random, sys, traceback
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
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

ROOT = HERE.parents[1]; AUD = ROOT / 'Audio/EP37'; REPORT = HERE / 'renders/EP37'
REPORT.mkdir(parents=True, exist_ok=True)
P = json.loads((AUD / 'timeline.json').read_text(encoding='utf-8')); END = P['end']
ROWS = {r['id']: r for r in P['lines']}; B = P['beats']
WHO = {'Mr. M': 'MrM', 'Mrs. Claus': 'MrsClaus'}
def at(lid, t=0): r = ROWS[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
def nxt(lid):
    ids = [r['id'] for r in P['lines']]; i = ids.index(lid)
    return P['lines'][i + 1]['f0'] if i + 1 < len(ids) else END - 3
def face(p, q): return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) + 90  # yaw that faces q from p (yaw 0 faces -Y)

LX, OX = 0., 40.
CLAUS = 1.6
CRADLE = dict(ArmR=(-45, 0, 0))  # Kendal 2026-12-14: her face must show, so Wayne rides on her RIGHT arm at her side (away from the +x cameras); left arm free
PORTAL, SCOOP = B['PORTAL'], at('L08', .55)
LEAP0, GONE = at('L09', .45), at('L09', .85)
TOSS = at('L10', .9)
DOOR = (0., 4.1)
TREE, BIN, TABLE = (-5.7, 2.5), (-2.4, 2.6), (2.4, 2.4)
CAR0 = (OX + 2.6, .8)
DRIVE0, DRIVE1 = at('L12', .25), at('L12', .75)
HWY = (OX + 17.5, .8)


def lobby(c):
    s = 'lobby'; x0 = LX
    trim = color('Lobby trim', 'FFFFFF'); paint = color('Lobby pine paint', '1B7F5B'); side = color('Lobby mustard paint', 'D9A441')
    solid('lobby floor', c, (16, 12, .15), (x0, -1, -.09), color('Lobby floor', 'C8102E'))
    # checker inlay (vivid floor, not bare)
    tiles = [box('Lobby floor tile', c, (1.0, 1.0, .012), (x0 - 7.5 + i, -6.5 + j, .006), color('Lobby tile cream', 'F6D8AE'))
             for i in range(16) for j in range(11) if (i + j) % 2 == 0]
    for o in tiles: o['noclip'] = True
    # back wall: two picture windows onto the snowy campus street + the double-door gap (x -1.7..1.7, z 0..3.6; wide enough for giant Mrs. Claus)
    for nm, size, loc in (('a', (1.4, .2, 4.2), (x0 - 6.3, 4.1, 2.1)), ('win1 low', (3.0, .2, 1.1), (x0 - 4.1, 4.1, .55)),
                          ('win1 top', (3.0, .2, 1.1), (x0 - 4.1, 4.1, 3.65)), ('b', (.9, .2, 4.2), (x0 - 2.15, 4.1, 2.1)),
                          ('door top', (3.4, .2, .6), (x0, 4.1, 3.9)), ('c', (.9, .2, 4.2), (x0 + 2.15, 4.1, 2.1)),
                          ('win2 low', (3.0, .2, 1.1), (x0 + 4.1, 4.1, .55)), ('win2 top', (3.0, .2, 1.1), (x0 + 4.1, 4.1, 3.65)),
                          ('d', (1.4, .2, 4.2), (x0 + 6.3, 4.1, 2.1))):
        tag(solid(s + ' back wall ' + nm, c, size, loc, paint), s, 'wall_surface', None)
    tag([box(s + ' window frame', c, (3.1, .26, .1), (x0 + wx, 4.0, z), trim) for wx in (-4.1, 4.1) for z in (1.08, 3.12)] +
        [box(s + ' window jamb', c, (.1, .26, 2.1), (x0 + wx + dx, 4.0, 2.1), trim) for wx in (-4.1, 4.1) for dx in (-1.52, 0, 1.52)], s, 'wall_detail', 'windows')
    tag([box(s + ' door frame', c, (.14, .3, 3.6), (x0 + dx, 4.0, 1.8), trim) for dx in (-1.75, 1.75)], s, 'wall_detail', 'door-frame')
    # snowy campus street seen through the windows and the open doors
    snow = color('Lobby outside snow', 'B9D4F2')
    box('Outside snow ground', c, (30, 14, .1), (x0, 11, -.08), snow)['noclip'] = True
    VV.town(c, x0, 10.5, -.05, width=26, rows=2, seed=37, store='HOT COCOA', lawn='B9D4F2')
    tag(VV.made(), s, 'wall_detail', 'street-view')
    storm = box('Blizzard backdrop', c, (6, .1, 4.4), (x0, 8.0, 2.2), emit_mat('Blizzard glow', rig.srgb('D7ECFF'), 1.6)); storm['noclip'] = True
    for sx in (-1, 1): tag(solid(s + ' side wall', c, (.2, 12, 4.2), (x0 + 7 * sx, -1, 2.1), side), s, 'wall_surface', None)
    box(s + ' rail', c, (16, .06, .1), (x0, 3.98, 1.0), trim); box(s + ' base', c, (16, .06, .16), (x0, 3.98, .08), trim)
    tag(label(c, s + ' sign', 'MILLER HALL TOY DRIVE', (x0, 3.98, 4.0 - .1), .3, color('Sign gold', 'F4D35E'), rotation=FRONT), s, 'wall_detail', 'sign')
    tag(string_lights(c, (x0 - 6.8, 3.9, 3.95), (x0 + 6.8, 3.9, 3.95), n=28, sag=.25), s, 'wall_detail', 'string-lights')
    tag([box('Stocking', c, (.22, .06, .42), (x0 - 6.6, 2.0 - .6 * k, 2.4), color('Stocking ' + h, h)) for k, h in enumerate(('D62828', '2A9D8F', 'F4D35E', 'D62828'))] +
        [box('Stocking cuff', c, (.24, .07, .1), (x0 - 6.6, 2.0 - .6 * k, 2.62), trim) for k in range(4)], s, 'wall_detail', 'stockings')
    for o in c.objects:
        if o.name.startswith('Stocking'): o.rotation_euler = (0, 0, math.pi / 2); o.location.x = x0 - 6.86
    wreath = rig.torus('Door wreath', c, .32, .08, (x0, 3.96, 3.35), color('Wreath green', '1E7A46'), None, rot=(math.pi / 2, 0, 0))
    tag([wreath, sphere('Wreath bow', c, .08, (x0, 3.86, 3.05), color('Bow red', 'D62828'), segs=10)], s, 'wall_detail', 'wreath')
    # dressing
    tag(V.pine(c, x0 + TREE[0], TREE[1], s=.9), s, 'dressing', 'christmas-tree')
    rnd = random.Random(37); gifts = []
    for i, (gx, gy) in enumerate(((-6.2, 3.2), (-5.0, 3.3), (-6.3, 1.5), (2.7, 3.3), (3.4, 3.2), (6.2, 3.1), (6.2, -3.8), (-6.2, -4.4), (5.6, 1.2), (-3.6, 3.4))):
        h = rnd.uniform(.35, .6); hx = ('D62828', '2A9D8F', 'F4D35E', '7B2CBF', 'FF7A00')[i % 5]
        gifts.append(solid('Gift box', c, (.6, .55, h), (x0 + gx, gy, h / 2), color('Gift ' + hx, hx)))
        gifts.append(box('Gift ribbon', c, (.62, .1, .012), (x0 + gx, gy, h + .006), color('Ribbon gold', 'FFD23F')))
    tag(gifts, s, 'dressing', 'gift-stacks')
    tag([solid('Toy drive bin', c, (.9, .8, .8), (x0 + BIN[0], BIN[1], .4), color('Bin red', 'C1121F'))] +
        [label(c, 'Bin label', 'TOYS', (x0 + BIN[0], BIN[1] - .41, .5), .16, color('Bin label', 'FFF3B0'), rotation=FRONT)], s, 'dressing', 'toy-bin')
    tag([solid('Toy table top', c, (1.6, .8, .08), (x0 + TABLE[0], TABLE[1], .72), color('Table white', 'F8F4EC'))] +
        [solid('Toy table leg', c, (.08, .08, .7), (x0 + TABLE[0] + dx, TABLE[1] + dy, .35), color('Table leg', '444444')) for dx in (-.7, .7) for dy in (-.3, .3)] +
        [box('Table toy', c, (.22, .22, .22), (x0 + TABLE[0] - .5 + .5 * k, TABLE[1], .87), color('Toy ' + h, h)) for k, h in enumerate(('3A86FF', 'FF006E', '8AC926'))], s, 'dressing', 'toy-table')
    for o in c.objects:
        if o.name.startswith('Table toy'): o['noclip'] = True
    tag([solid('Cocoa table', c, (1.2, .6, .75), (x0 + 5.6, -1.6, .38), color('Cocoa table', '8D5A3B'))] +
        [cyl('Cocoa cup', c, .07, .14, (x0 + 5.3 + .25 * k, -1.6, .82), color('Cup ' + h, h)) for k, h in enumerate(('D62828', 'FFFFFF', '2A9D8F'))], s, 'dressing', 'cocoa')
    tag([solid('Lobby sofa', c, (2.2, .9, .5), (x0 - 5.4, -4.0, .25), color('Sofa plum', '6A4C93')), solid('Lobby sofa back', c, (2.2, .25, .9), (x0 - 5.4, -4.4, .55), color('Sofa plum', '6A4C93'))], s, 'dressing', 'sofa')
    tag([cyl('Candy cane pole', c, .06, 1.6, (x0 + dx, 3.6, .8), color('Cane red', 'E63946')) for dx in (-2.9, 2.9)], s, 'dressing', 'candy-poles')
    tag([box('Lobby rug', c, (5, 3, .012), (x0, -.6, .015), color('Lobby rug', 'D62828'))], s, 'dressing', 'rug')
    # front wall (behind the camera in most shots) so reverse angles toward the room's front see a dressed wall, not the void
    tag(solid(s + ' front wall', c, (16, .2, 4.2), (x0, -6.4, 2.1), side), s, 'wall_surface', None)
    tag([box(s + ' front trim', c, (16, .24, .14), (x0, -6.38, z), trim) for z in (.12, 4.1)], s, 'wall_detail', 'front-trim')
    tag([box('Notice board', c, (2.4, .06, 1.4), (x0 - 3.2, -6.27, 1.9), color('Cork', 'B5835A'))] +
        [box('Notice flyer', c, (.36, .02, .48), (x0 - 4.0 + .5 * k, -6.235, 1.75 + .3 * (k % 2)), color('Flyer ' + h, h)) for k, h in enumerate(('FFD23F', '3A86FF', 'FF70A6', '8AC926'))],
        s, 'wall_detail', 'notice-board')
    tag([box('Trophy shelf', c, (2.2, .4, .1), (x0 + 3.2, -6.15, 1.5), color('Shelf wood', '8D5A3B'))] +
        [cyl('Trophy cup', c, .1, .32, (x0 + 2.5 + .7 * k, -6.15, 1.71), color('Trophy gold', 'F4C542', metal=.6)) for k in range(3)], s, 'dressing', 'trophy-shelf')
    tag([label(c, 'Front banner', 'MILLER HALL', (x0, -6.27, 3.5), .38, color('Banner red', 'C1121F'), rotation=(math.pi / 2, 0, math.pi))], s, 'wall_detail', 'front-banner')
    tag(string_lights(c, (x0 - 7.8, -6.2, 3.95), (x0 + 7.8, -6.2, 3.95), n=26, sag=.25), s, 'wall_detail', 'front-lights')
    for o in c.objects:
        if o.name.startswith(('Notice', 'Trophy', 'Front banner')): o['noclip'] = True
    light(c, s + ' key', (x0 - 1, -7, 5.5), (x0, 1, 1.3), 3200, 10, (1, .92, .8))
    light(c, s + ' fill', (x0 + 5, -3, 4.5), (x0, 1, 1.2), 1500, 6, (1, .95, .9))
    light(c, s + ' rim red', (x0 - 5, 3, 4.5), (x0, 0, 1.4), 1100, 6, (1, .55, .55))
    light(c, s + ' rim cool', (x0 + 5, 3.5, 4.5), (x0, 0, 1.4), 1100, 6, (.6, .85, 1))


def lot(c):
    s = 'lot'; x0 = OX
    solid('lot snow', c, (44, 26, .15), (x0, 0, -.09), color('Lot snow', 'B8D3F0'))
    VV.road(c, x0 - 22, x0 + 22, CAR0[1], 0.0, width=3.6)
    VV.curb(c, x0 - 22, x0 + 22, CAR0[1] - 2.0, 0.0)
    VV.town(c, x0, 9.0, 0.0, width=40, rows=2, seed=371, store='CAMPUS BOOKS', lawn='B8D3F0')
    tag(VV.made(), s, 'wall_detail', 'campus-street')
    tag(V.lamppost(c, x0 - 6, -3.4) + V.lamppost(c, x0 + 6, -3.4), s, 'dressing', 'lampposts')
    tag(V.pine(c, x0 - 9.5, -4.8, s=1.0) + V.pine(c, x0 + 9.5, -5.0, s=1.1), s, 'dressing', 'pines')
    tag(V.snowbank(c, x0 - 4.5, -4.6) + V.snowbank(c, x0 + 4.2, -5.0, 1.2, .8, .4) + V.snowbank(c, x0 - 12, -2.6), s, 'dressing', 'snowbanks')
    tag(V.bench(c, x0 - 2.0, -5.2), s, 'dressing', 'bench')
    tag([solid('Dorm sign post', c, (.12, .12, 1.4), (x0 - 8.2, -2.8, .7), color('Post', '333333'))] +
        [label(c, 'Dorm lot sign', 'MILLER HALL', (x0 - 8.2, -2.86, 1.25), .22, color('Sign gold', 'F4D35E'), rotation=FRONT)], s, 'wall_detail', 'dorm-sign')
    light(c, s + ' key', (x0 - 2, -9, 7), (x0, 0, 1.2), 3600, 12, (1, .92, .82))
    light(c, s + ' fill', (x0 + 7, -4, 5), (x0, 0, 1.2), 1600, 8, (.85, .92, 1))
    light(c, s + ' rim pink', (x0 - 7, 4, 4.5), (x0, -1, 1.4), 1200, 6, (1, .6, .8))
    light(c, s + ' rim gold', (x0 + 8, 4, 4.5), (x0, -1, 1.4), 1200, 6, (1, .85, .5))


EXTRAS = {
    'ExtraNoel': dict(skin='C68642', face='toby', hair='bedhead', hair_col=rig.srgb('3B2314'), shirt=rig.srgb('C1121F'), sleeves='long',
                      pants=rig.srgb('F2E3C6'), pants_kind='canvas', pants_len='long', shoes=rig.srgb('FFFFFF'), sole=rig.srgb('DDDDDD'), outfit='red-cream'),
    'ExtraIvy': dict(skin='F1C27D', face='terry', hair='tousled', hair_col=rig.srgb('7A4A21'), shirt=rig.srgb('2D6A4F'), sleeves='long',
                     pants=rig.srgb('FFB703'), pants_kind='knit', pants_len='long', shoes=rig.srgb('222222'), sole=rig.srgb('111111'), outfit='pine-gold'),
    'ExtraSky': dict(skin='8D5524', face='mir', hair='locs', hair_col=rig.srgb('1A1110'), shirt=rig.srgb('90E0EF'), sleeves='long',
                     pants=rig.srgb('3D405B'), pants_kind='denim', pants_len='long', shoes=rig.srgb('F4F1DE'), sole=rig.srgb('E0DCC8'), outfit='ice-slate'),
    'ExtraRudy': dict(skin='E0AC69', face='wayne', hair='lowcut', hair_col=rig.srgb('2A1B12'), shirt=rig.srgb('FF70A6'), sleeves='long',
                      pants=rig.srgb('1B4332'), pants_kind='canvas', pants_len='long', shoes=rig.srgb('3A86FF'), sole=rig.srgb('FFFFFF'), outfit='pink-forest'),
}


def new_cast():
    rig.SKIN['MrsClaus'] = rig.srgb('F3D2C1')
    rig.CAST['MrsClaus'] = dict(face='kc', hair='none', hair_col=rig.srgb('DCE2E8'), shirt=rig.srgb('B91C1C'), sleeves='long',
                                pants=rig.srgb('B91C1C'), pants_kind='canvas', pants_len='long', shoes=rig.srgb('F8FAFC'),
                                sole=rig.srgb('D8DDE4'), glasses=True, wire=True, tall=CLAUS, heavy=True)
    cast = V.build_cast(['KC', 'Mir', 'Michael', 'Wayne', 'Caldie', 'Terry', 'MrM', 'MrsClaus'], {k: dict(v) for k, v in EXTRAS.items()})
    a = cast['MrsClaus']; c = a['Root'].users_collection[0]
    silver = color('Mrs Claus silver bun', 'DCE2E8'); fur = color('Mrs Claus white fur', 'F8FAFC')
    sphere('Silver hair cap', c, .205, (0, .02, .31), silver, a['Head'], scale=(1.03, 1, .53))
    sphere('Silver bun', c, .15, (0, .18, .41), silver, a['Head'])
    box('Coat fur hem', c, (.59, .34, .09), (0, 0, .035), fur, a['Torso'])
    box('Coat fur placket', c, (.06, .015, .48), (0, -.17, .32), fur, a['Torso'])
    box('Coat belt front', c, (.58, .018, .09), (0, -.18, .21), color('Mrs Claus belt', '20252A'), a['Torso'])
    box('Coat buckle', c, (.13, .02, .10), (0, -.198, .21), color('Mrs Claus buckle', 'EABD4F'), a['Torso'])
    for n, x in cast.items(): V.mark_actor(x, n)
    return cast


def blocking():
    S = []
    L = lambda x, y: (LX + x, y, 0); O = lambda x, y: (OX + x, y, 0)
    st = lambda p, q=None, yaw=None, **k: dict(kind='stand', p0=L(*p), yaw=yaw if yaw is not None else (face(p, q) if q else 0), **k)
    claus = (-.4, 1.6)
    # L01 hook (flash-forward of L08/L09): Mrs. Claus with Wayne on her shoulder in the blizzard, everyone ducks
    hook = dict(MrsClaus=dict(kind='stand', p0=L(*claus), yaw=-10, pose=dict(CRADLE)),
                Wayne=dict(kind='sit', p0=L(*claus), yaw=-10),
                KC=dict(kind='duck', p0=L(-1.4, -2.0), yaw=face((-1.4, -2.0), claus), at=8),
                Mir=dict(kind='duck', p0=L(-3.4, -.4), yaw=face((-3.4, -.4), claus), at=10),
                Michael=dict(kind='duck', p0=L(-2.9, -3.0), yaw=face((-2.9, -3.0), claus), at=6),
                Caldie=dict(kind='duck', p0=L(1.6, -1.2), yaw=face((1.6, -1.2), claus), at=9),
                Terry=dict(kind='duck', p0=L(-4.8, .8), yaw=face((-4.8, .8), claus), at=12))
    S.append((1, nxt('L01'), 'lobby', hook))
    KC0, MIR0, MIKE0, WAY0, CAL0, TER0 = (-.4, -1.8), (-3.4, -1.2), (-2.0, -2.6), (-1.2, .8), (.8, -.6), (-5.2, -.8)
    tape = dict(ArmR=(-70, -15, 0), ArmL=(-70, 15, 0))
    base = lambda: dict(KC=st(KC0, WAY0), Mir=st(MIR0, WAY0), Michael=st(MIKE0, WAY0), Terry=dict(kind='crouch', p0=L(*TER0), yaw=face(TER0, TREE), pose=tape))
    m = base(); m.update(Caldie=dict(kind='walk', p0=L(3.6, -2.6), p1=L(*CAL0)), Wayne=st(WAY0, CAL0, pose=dict(ArmL=(-100, 20, 0))))
    S.append((at('L02'), at('L02', .55), 'lobby', m))
    m = base(); m.update(Caldie=st(CAL0, WAY0, pose=dict(ArmR=(-95, -20, 0), ArmL=(-40, 30, 0))), Wayne=st(WAY0, CAL0, pose=dict(ArmL=(-100, 20, 0))))
    S.append((at('L02', .55), nxt('L02'), 'lobby', m))
    m = base(); m.update(Caldie=st(CAL0, WAY0, pose=dict(ArmR=(-75, 35, 0), ArmL=(-75, -35, 0))), Wayne=st(WAY0, CAL0, pose=dict(ArmR=(-125, -10, 0), ArmL=(-60, 20, 0))))
    S.append((at('L03'), nxt('L03'), 'lobby', m))
    m = base(); m.update(Caldie=st(CAL0, TER0), Wayne=st(WAY0, TER0, pose=dict(ArmR=(-40, -20, 0))),
                         Terry=st(TER0, WAY0, pose=dict(ArmR=(-95, -25, 0), ArmL=(-50, 15, 0))))
    S.append((at('L04'), nxt('L04'), 'lobby', m))
    DIG = (-0.3, 3.3)  # north-east of the bin: Wayne digs facing the room
    m = base(); m.update(Caldie=st(CAL0, WAY0), Wayne=dict(kind='walk', p0=L(*WAY0), p1=L(*DIG)))
    S.append((at('L05'), at('L05', .3), 'lobby', m))
    m = base(); m.update(Caldie=st(CAL0, DIG), Wayne=dict(kind='crouch', p0=L(*DIG), yaw=face(DIG, BIN), pose=dict(ArmR=(-60, -10, 0), ArmL=(-60, 10, 0))))
    S.append((at('L05', .3), at('L05', .65), 'lobby', m))
    m = base(); m.update(Caldie=st(CAL0, DIG), Wayne=st(DIG, None, yaw=-5, pose=dict(ArmR=(-165, -10, 0))))
    S.append((at('L05', .65), nxt('L05'), 'lobby', m))
    MIR1 = (-3.6, .3)
    m = base(); m.update(Caldie=st(CAL0, DIG), Wayne=st(DIG, MIR1, pose=dict(ArmR=(-160, -10, 0))), Mir=dict(kind='walk', p0=L(*MIR0), p1=L(*MIR1)))
    S.append((at('L06a'), at('L06a', .4), 'lobby', m))
    m = base(); m.update(Caldie=st(CAL0, DIG), Wayne=st(DIG, MIR1, pose=dict(ArmR=(-160, -10, 0))), Mir=st(MIR1, DIG, pose=dict(ArmR=(-100, -10, 0))))
    S.append((at('L06a', .4), nxt('L06a'), 'lobby', m))
    MIKE1, WAY1 = (-2.3, .8), (-.7, 1.4)
    m = base(); m.update(Caldie=st(CAL0, DIG), Mir=st(MIR1, DIG), Michael=dict(kind='sprint', p0=L(*MIKE0), p1=L(*MIKE1)),
                         Wayne=dict(kind='walk', p0=L(*DIG), p1=L(*WAY1), yaw=face(DIG, MIKE0), pose=dict(ArmR=(-172, 0, 0))))
    S.append((at('L06b'), nxt('L06b'), 'lobby', m))
    m = base(); m.update(Caldie=st(CAL0, WAY1), Mir=st(MIR1, WAY1), Michael=st(MIKE1, WAY1, pose=dict(ArmR=(-130, -10, 0))),
                         KC=st(KC0, WAY1, pose=dict(ArmR=(-90, -20, 0))), Wayne=st(WAY1, None, yaw=0, pose=dict(ArmR=(-172, 0, 0))))
    S.append((at('L07'), PORTAL, 'lobby', m))
    # the wish lands: doors blow open, everyone is shoved from the portal, Mrs. Claus stomps out of it
    WAY2, MIKE2, MIR2, CAL2, KC2, TER2 = (-1.9, .55), (-2.6, -.5), (-4.0, -.1), (-1.0, -.6), (.1, -2.9), (-5.4, -1.2)
    blast = dict(Wayne=dict(kind='stagger', p0=L(*WAY1), p1=L(*WAY2), yaw=0), Michael=dict(kind='stagger', p0=L(*MIKE1), p1=L(*MIKE2), yaw=face(MIKE2, DOOR)),
                 Mir=dict(kind='stagger', p0=L(*MIR1), p1=L(*MIR2), yaw=face(MIR2, DOOR)), Caldie=dict(kind='stagger', p0=L(*CAL0), p1=L(*CAL2), yaw=face(CAL2, DOOR)),
                 KC=dict(kind='stagger', p0=L(*KC0), p1=L(*KC2), yaw=face(KC2, DOOR)), Terry=dict(kind='stagger', p0=L(*TER0), p1=L(*TER2), yaw=face(TER2, DOOR)),
                 MrsClaus=dict(kind='stomp', p0=L(0., 5.2), p1=L(*claus), heavy=True))
    S.append((PORTAL, SCOOP, 'lobby', blast))
    look = lambda p: dict(kind='lookup', p0=L(*p), yaw=face(p, claus))
    carry = dict(MrsClaus=dict(kind='stand', p0=L(*claus), yaw=-10, pose=dict(CRADLE)), Wayne=dict(kind='sit', p0=L(*claus), yaw=-10))
    S.append((SCOOP, nxt('L08'), 'lobby', dict(carry, Michael=look(MIKE2), Mir=look(MIR2), Caldie=look(CAL2), KC=look(KC2), Terry=look(TER2))))
    # L08b: the portal drags Caldie, KC dives and catches her wrist, Michael anchors him, Mir hugs the tree
    CAL3, KC3, MIKE3, MIR3, TER3 = (-2.5, -.3), (-1.0, -2.2), (-2.6, -2.6), (-4.4, .6), (-5.4, -1.2)  # Caldie's slide kept under Wayne's legs (clipping 2026-12-14)
    CALM, KCAIM = (-1.8, -.5), (-1.8, .2)  # KC still dives toward her original spot (KC/Michael/Caldie clean, BVH test 2026-12-14)
    save0 = at('L08b', .4)
    S.append((at('L08b'), save0, 'lobby', dict(carry, Caldie=dict(kind='sitslide', p0=L(*CAL2), p1=L(*CALM), yaw=face(CAL2, DOOR)),
                                                KC=st(KC2, CAL2, pose=dict(ArmR=(-100, -15, 0))), Michael=dict(kind='walk', p0=L(*MIKE2), p1=L(*MIKE3)),
                                                Mir=dict(kind='sprint', p0=L(*MIR2), p1=L(*MIR3)), Terry=dict(kind='duck', p0=L(*TER3), yaw=face(TER3, claus), at=2))))
    hug = dict(ArmR=(-150, -20, 0), ArmL=(-120, 25, 0))  # braced, arms over her head
    S.append((save0, nxt('L08b'), 'lobby', dict(carry, Caldie=dict(kind='sitslide', p0=L(*CALM), p1=L(*CAL3), yaw=face(CAL3, DOOR), pose=dict(ArmR=(-120, 20, 0))),
                                                 KC=dict(kind='dive', p0=L(*KC2), p1=L(*KC3), yaw=face(KC2, KCAIM), h=.3, ground=.2),
                                                 Michael=dict(kind='crouch', p0=L(*MIKE3), yaw=face(MIKE3, KC3), pose=dict(ArmR=(-80, -10, 0), ArmL=(-80, 10, 0))),
                                                 Mir=dict(kind='crouch', p0=L(*MIR3), yaw=face(MIR3, TREE), pose=hug),
                                                 Terry=dict(kind='crouch', p0=L(*TER3), yaw=face(TER3, claus)))))
    floor = lambda: dict(Caldie=dict(kind='sit', p0=L(*CAL3), yaw=face(CAL3, DOOR)), KC=dict(kind='prone', p0=L(*KC3), yaw=face(KC2, KCAIM), ground=.27),
                         Michael=dict(kind='crouch', p0=L(*MIKE3), yaw=face(MIKE3, KC3)), Mir=dict(kind='crouch', p0=L(*MIR3), yaw=face(MIR3, TREE), pose=hug),
                         Terry=dict(kind='crouch', p0=L(*TER3), yaw=face(TER3, DOOR)))
    RUN1 = (0., 2.5)
    S.append((at('L09'), LEAP0, 'lobby', dict(floor(), MrsClaus=dict(kind='run', p0=L(*claus), p1=L(*RUN1), heavy=True, pose=dict(CRADLE)),
                                              Wayne=dict(kind='sit', p0=L(*claus), yaw=-10))))
    S.append((LEAP0, GONE, 'lobby', dict(floor(), MrsClaus=dict(kind='leap', p0=L(*RUN1), p1=L(0., 3.3), h=.9, yaw=face(RUN1, (0., 3.3)), pose=dict(CRADLE)),
                                         Wayne=dict(kind='sit', p0=L(*claus), yaw=-10))))
    S.append((GONE, nxt('L09'), 'lobby', floor()))
    MIR4 = (-3.6, .2)
    calm = lambda q: dict(KC=st(KC3, q), Michael=st(MIKE3, q), Terry=st(TER3, q))
    S.append((at('L09b'), nxt('L09b'), 'lobby', dict(calm(CAL3), Caldie=st(CAL3, BIN, pose=dict(ArmR=(-100, -10, 0), ArmL=(-30, 20, 0))),
                                                     Mir=dict(kind='walk', p0=L(*MIR3), p1=L(*MIR4)))))
    MRM0, MRM1 = (4.6, -3.4), (2.4, -2.0)
    S.append((at('L10'), at('L10', .55), 'lobby', dict(calm(MRM1), Caldie=st(CAL3, MRM1), Mir=st(MIR4, MRM1), MrM=dict(kind='walk', p0=L(*MRM0), p1=L(*MRM1)))))
    S.append((at('L10', .55), nxt('L10'), 'lobby', dict(calm(MRM1), Caldie=st(CAL3, MRM1), Mir=st(MIR4, MRM1),
                                                        MrM=st(MRM1, KC3, pose=dict(ArmR=(-110, -20, 0))))))
    # L11/L12 front lot: the squad sprints to Mr. M's idling sedan; Terry and Mr. M stay on the curb
    S.append((at('L11'), nxt('L11'), 'lot', dict(KC=dict(kind='sprint', p0=O(-6.6, -1.6), p1=O(1.4, -2.1)), Mir=dict(kind='sprint', p0=O(-5.0, -3.0), p1=O(0., -3.3)),
                                               Michael=dict(kind='sprint', p0=O(-8.4, -.2), p1=O(2.8, -.8)), Caldie=dict(kind='sprint', p0=O(-9.4, -1.4), p1=O(-1.0, -1.0)),
                                               Terry=dict(kind='sprint', p0=O(-9.6, 1.2), p1=O(-1.8, 1.2)),  # Terry rides along (he is at the North Pole in EP38)
                                               MrM=dict(kind='stand', p0=O(-4.6, 2.6), yaw=face((-4.6, 2.6), (1.0, -.6)), pose=dict(ArmR=(-150, -20, 0))))))
    S.append((at('L12'), END - 3, 'lot', dict(MrM=dict(kind='stand', p0=O(-4.6, 2.6), yaw=face((-4.6, 2.6), (8.0, .8)), pose=dict(ArmR=(-160, -25, 0))))))
    return S


SHOTS = {
    'L01': [(WIDE, 'MrsClaus', None), (TRACK, 'Wayne', None, dict(fixed=((-2.06, -1.95, 3.79), (-1.14, 1.74, 2.46), 24))), (WIDE, 'MrsClaus', None, dict(fixed=((1.6, -3.0, 2.8), (-0.4, 1.6, 1.9), 22))), (ECU, 'Wayne', None)],  # L01 3 auto lens was inside the wall
    'L02': [(TRACK, 'Caldie', None, dict(fixed=((-0.34, -0.94, 2.22), (2.53, -1.82, 0.97), 24))), (ECU, 'Caldie', None), (WIDE, 'Wayne', None)],
    'L03': [(ECU, 'Wayne', None), (OTS, 'Wayne', None, dict(fixed=((0.33, -0.71, 1.44), (-1.09, 0.69, 1.09), 28))), (TRACK, 'Wayne', None)],
    'L04': [(ECU, 'Terry', None), (WIDE, 'Terry', None, dict(fixed=((-1.23, 0.7, 2.21), (-4.98, -0.69, 0.86), 22)))],
    'L05': [(TRACK, 'Caldie', None, dict(fixed=((-2.28, 0.18, 2.23), (0.64, -0.48, 0.98), 28))), (ECU, 'Wayne', None, dict(fixed=((-1.3, 1.5, 1.9), (-0.6, 3.3, 0.95), 30)))],
    'L06a': [(ECU, 'Mir', None), (TRACK, 'Mir', None)],
    'L06b': [(TRACK, 'Michael', None), (ECU, 'Michael', None)],
    'L07': [(ECU, 'Wayne', None), (WIDE, 'Wayne', None)],
    'L08': [(WIDE, 'MrsClaus', None), (TRACK, 'MrsClaus', None, dict(fixed=((1.8, -2.0, 2.9), (-0.4, 1.5, 1.9), 28)))],  # auto lens was inside the wall
    'L08b': [(TRACK, 'KC', None), (WIDE, 'Caldie', None, dict(fixed=((2.8, -5.6, 3.8), (-1.0, -0.6, 0.9), 22))), (ECU, 'Michael', None, dict(fixed=((-0.81, -2.32, 1.2), (-2.1, -2.21, 0.92), 35)))],
    'L09': [(TRACK, 'Wayne', None, dict(fixed=((3.4, 0.4, 2.8), (-0.2, 2.4, 1.6), 20))), (WIDE, 'Caldie', None, dict(fixed=((0.8, -3.2, 3.4), (-0.2, 3.6, 1.6), 22)))],  # story: Mrs. Claus runs Wayne into the portal, then the portal wide
    'L09b': [(ECU, 'Caldie', None), (WIDE, 'Caldie', None)],
    'L10': [(TRACK, 'MrM', None), (ECU, 'MrM', None), (WIDE, 'KC', None, dict(fixed=((2.24, -3.78, 2.21), (-1.08, -1.55, 0.86), 22)))],
    'L11': [(TRACK, 'KC', None), (WIDE, 'Michael', None, dict(fixed=((46.72, -2.4, 2.12), (40.75, -0.71, 0.55), 22)))],
    'L12': [(TRACK, 'MrM', None, dict(fixed=((38.0, 2.31, 1.42), (35.61, 2.56, 1.03), 28))), (TRACK, 'MrM', None), (WIDE, 'MrM', None, dict(fixed=((39.01, 0.5, 1.43), (35.58, 2.57, 0.88), 22)))],
}
STUNT = ('L01', 'L07', 'L08', 'L08b', 'L09', 'L11', 'L12')
HUD = [('B0_HOOK', 'BLIZZARD\n100%'), ('B1_STAKES', 'TOY DRIVE\n0 CANES'), ('B3_BELL', 'WISH BELL\n1'),
       ('B5_CLAUS', 'BLIZZARD\n200%'), ('B9_DRIVE', 'SLEIGH\n90 MPH'), ('B10_LOOP', 'CANDY CANE\nDEBT $200')]
SETS = {'lobby': dict(kind='interior', area=(LX - 5.8, LX + 5.8, -5.5, 3.0, 0)),
        'lot': dict(kind='exterior', area=(OX - 11, OX + 11, -6.5, 4.5, 0))}  # extras may stand north of the sprint lane too (MrM ends at y 2.6)


def ring(c, name, center, R, axis_rot, mats, win, spin_axis, n=22):
    """candy-cane portal ring: torus + alternating red/white beads on a spinning empty"""
    sp = empty(name + ' spin', c, center)
    rig.torus(name + ' torus', c, R, .12, (0, 0, 0), mats[0], sp, rot=axis_rot)
    for i in range(n):
        a = i * math.tau / n; v = Vector((R * math.cos(a), 0, R * math.sin(a)))
        v.rotate(Matrix.Rotation(axis_rot[2], 3, 'Z'))
        sphere(name + ' bead', c, .17, tuple(v), mats[i % 2], sp, segs=10)
    disc = cyl(name + ' swirl', c, R - .1, .04, (0, 0, 0), emit_mat(name + ' swirl glow', rig.srgb('FFC2E2'), 3.5), sp, axis='Y')
    disc.rotation_euler = (0, 0, axis_rot[2])
    for o in [sp, *sp.children_recursive]: o['noclip'] = True
    for f in range(1, END + 2, 4): A.key(sp, 'rotation_euler', f, tuple(math.radians(f * 6) if k == spin_axis else 0 for k in range(3)), 'LINEAR')
    V.show_window(sp, win, END)
    return sp


def flakes(c, name, n, x0, x1, y0, y1, z1, win, wind=(0, -.05, -.03), seed=1):
    mat = emit_mat('Snow flake', rig.srgb('FFFFFF'), 1.2); rnd = random.Random(seed); out = []
    for i in range(n):
        o = sphere(name, c, rnd.uniform(.035, .06), (0, 0, 0), mat, segs=6); o['noclip'] = True; out.append(o)
        p = Vector((rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(0, z1))); w = Vector(wind) * rnd.uniform(.7, 1.3)
        gusty = w.y < -.02  # blown in through the doors (respawn at the door side) vs falling (respawn at the top)
        for a, b in win:
            f = a; q = p.copy()
            while f <= b:
                A.key(o, 'location', f, q, 'LINEAR')
                nq = q + w * 3 + Vector((math.sin(f * .3 + i) * .03, 0, 0))
                if not (y0 - .5 <= nq.y <= y1 + .5 and nq.z >= 0 and x0 - .5 <= nq.x <= x1 + .5):
                    q = Vector((rnd.uniform(x0, x1), y1 if gusty else rnd.uniform(y0, y1), rnd.uniform(.2, z1) if gusty else z1))
                    f += 1; continue  # one-frame jump back to the source
                q = nq; f += 3
        V.show_window(o, win, END)
    return out


def effects(scene, cast, c):
    red = color('Cane red', 'E63946'); white = color('Cane white', 'FFFFFF')
    slam = B['IMPACT_SLAM']
    door_win = [(1, nxt('L01')), (PORTAL, slam + 2)]
    # 1) the double doors: open in the hook flash-forward, shut at the toy drive, blown open by the wish, slammed shut at the end
    for sx in (-1, 1):
        h = empty('Door hinge', c, (LX + 1.7 * sx, 4.0, 0))
        box('Lobby door leaf', c, (1.65, .08, 3.5), (-.83 * sx, 0, 1.75), color('Door red', 'B5172B'), h)
        box('Door window', c, (.8, .09, .8), (-.83 * sx, 0, 2.5), color('Door glass', 'BFE3FF'), h)
        for o in [h, *h.children_recursive]: o['noclip'] = True
        op = math.radians(100) * -sx  # swing into the lobby
        for f, a, mode in ((1, op, 'CONSTANT'), (nxt('L01'), 0, 'CONSTANT'), (PORTAL - 1, 0, 'LINEAR'), (PORTAL + 3, op, 'BEZIER'), (PORTAL + 7, op * .92, 'BEZIER'),
                           (slam - 3, op, 'LINEAR'), (slam, 0, 'BEZIER'), (slam + 3, math.radians(4) * sx, 'BEZIER'), (slam + 6, 0, 'BEZIER')):
            A.key(h, 'rotation_euler', f, (0, 0, a), mode)
    # 2) the candy-cane portal in the doorway
    portal = ring(c, 'Candy portal', (LX, 4.9, 1.9), 1.75, (math.pi / 2, 0, 0), (red, white), door_win, spin_axis=1)
    # 3) blizzard through the doors (hook + portal storm) and gentle snow on the front lot
    flakes(c, 'Lobby flake', 70, LX - 6, LX + 6, -5, 4.2, 3.8, door_win, wind=(0, -.18, -.02), seed=371)
    flakes(c, 'Lot flake', 80, OX - 12, OX + 12, -7, 4, 6, [(at('L11'), END - 3)], wind=(.01, 0, -.05), seed=372)
    # 4) gift boxes blasted across the floor at the portal
    for i in range(10):
        rnd = random.Random(400 + i); hx = ('D62828', '2A9D8F', 'F4D35E', '7B2CBF', 'FF7A00')[i % 5]
        g = box('Blasted gift', c, (.4, .4, .32), (0, 0, 0), color('Gift ' + hx, hx)); g['noclip'] = True
        p0 = Vector((LX + rnd.uniform(-2.2, 2.2), rnd.uniform(2.8, 3.6), .16)); p1 = p0 + Vector((rnd.uniform(-2.5, 2.5), -rnd.uniform(3.5, 6.5), 0))
        if abs(p1.x - LX) > 6.3: p1.x = LX + math.copysign(6.3, p1.x - LX)
        for k in range(0, 21, 2):
            u = 1 - (1 - k / 20) ** 2
            A.key(g, 'location', PORTAL + k, p0.lerp(p1, u) + Vector((0, 0, .6 * math.sin(math.pi * k / 20))), 'LINEAR')
            A.key(g, 'rotation_euler', PORTAL + k, (u * 5, u * 2, u * 3), 'LINEAR')
        V.show_window(g, [(PORTAL, nxt('L10'))], END)
    # 5) snowdrift left in the lobby after the portal slams (Mr. M eyes it in L10)
    drift = V.snowbank(c, LX - .2, 3.3, 1.8, .7, .35) + V.snowbank(c, LX + 1.0, 3.6, 1.0, .5, .3)
    for o in drift: o['noclip'] = True; V.show_window(o, [(slam, nxt('L10'))], END)
    # 6) the wish bell, the keys toss, Terry's tape, Wayne's candy cane, phones, Caldie's snowy hair
    bell = V.handprop(cast['Wayne'], 'R', 'Wish bell', 'bell', c)
    sphere('Wish bell glow', c, .2, (0, 0, -.13), emit_mat('Bell glow', rig.srgb('FFE58A'), 3), bell, segs=10)['noclip'] = True  # light halo FX, not a solid
    V.show_window(bell, [(at('L05', .5), GONE)], END)
    mug = V.handprop(cast['MrM'], 'L', 'Mr M mug', 'mug', c); V.show_window(mug, [(at('L10'), END - 3)], END)
    book = V.handprop(cast['KC'], 'L', 'KC Business Law', 'book', c); V.show_window(book, [(nxt('L01'), PORTAL), (nxt('L09'), END - 3)], END)
    def hand_item(actor, side, name, build, win):
        e = empty(name, c, (0, 0, 0), cast[actor].hand(side)); build(e)
        for o in [e, *e.children_recursive]: o['noclip'] = True; o['actor'] = actor
        V.show_window(e, win, END); return e
    hand_item('Terry', 'R', 'Terry tape', lambda e: rig.torus('Tape roll', c, .08, .035, (0, 0, -.08), color('Tape', 'C9C2B4'), e, rot=(math.pi / 2, 0, 0)), [(at('L02'), nxt('L05'))])
    def cane(e):
        for k in range(5): cyl('Candy cane stripe', c, .022, .06, (0, 0, -.18 + .06 * k), (red, white)[k % 2], e)
        sphere('Candy cane hook', c, .03, (0, 0, .13), red, e, segs=8)
    hand_item('Wayne', 'L', 'Wayne candy cane', cane, [(at('L02'), at('L05'))])
    def phone(e):
        box('Phone case', c, (.13, .035, .25), (0, 0, -.06), color('Phone black', '1A1C20'), e)
        box('Phone screen', c, (.11, .01, .21), (0, -.025, -.06), emit_mat('Phone glow ' + e.name, rig.srgb('FF3B3B' if 'Mir' in e.name else '8EC5FF'), 2), e)
    hand_item('Wayne', 'R', 'Wayne phone', phone, [(at('L03'), nxt('L03'))])
    hand_item('Mir', 'R', 'Mir scanner phone', phone, [(at('L06a', .3), nxt('L06a'))])
    hd = cast['Caldie']['Head']; e = empty('Caldie hair snow', c, (0, 0, 0), hd)
    for k in range(7): sphere('Hair snow', c, .05, (.12 * math.cos(k), .1 * math.sin(k), .33 + .02 * (k % 2)), color('Hair snow', 'FFFFFF'), e, segs=6)
    for o in [e, *e.children_recursive]: o['noclip'] = True; o['actor'] = 'Caldie'
    V.show_window(e, [(at('L09b'), nxt('L10'))], END)
    keys = empty('Car keys', c, (0, 0, 0))
    rig.torus('Key ring', c, .05, .012, (0, 0, 0), color('Key metal', 'C9CED6', metal=.8), keys)
    box('Key blade', c, (.03, .01, .12), (0, 0, -.1), color('Key metal', 'C9CED6', metal=.8), keys)
    box('Key fob', c, (.06, .03, .08), (.05, 0, -.04), color('Key fob', '1A1C20'), keys)
    for o in [keys, *keys.children_recursive]: o['noclip'] = True
    return portal, keys, [o for o in c.objects if o.name.startswith('Door hinge')]


def car_and_highway(c):
    VV.made()
    VV.car(c, 0, 0, 0, body='2E86DE')
    parts = VV.made()
    rig_e = empty('Mr M sedan', c, (CAR0[0], CAR0[1], 0))
    for o in parts:
        o.parent = rig_e; o.matrix_parent_inverse = Matrix.Identity(4); o['noclip'] = True
    tag(parts, 'lot', 'dressing', 'sedan')
    for f, x, mode in ((1, CAR0[0], 'CONSTANT'), (DRIVE0, CAR0[0], 'BEZIER'), (DRIVE1, HWY[0] + .6, 'BEZIER')):
        A.key(rig_e, 'location', f, (x, CAR0[1], 0), mode)
    for f in range(DRIVE0 - 30, DRIVE0, 3): A.key(rig_e, 'location', f, (CAR0[0], CAR0[1], .02 * (f % 2)), 'LINEAR')  # idling shake
    V.show_window(rig_e, [(at('L11'), DRIVE1 + 1)], END)
    hwy = ring(c, 'Highway portal', (HWY[0], HWY[1], 1.6), 1.9, (math.pi / 2, 0, math.pi / 2), (color('Cane red', 'E63946'), color('Cane white', 'FFFFFF')),
               [(at('L12'), END - 3)], spin_axis=0)
    return rig_e, hwy


def carry_wayne(scene, cast, wins):
    """Kendal 2026-12-14: Mrs. Claus must CARRY Wayne (not float) AND her face must stay visible. One-arm side carry:
    her right forearm is held forward (CRADLE pose in blocking) and Wayne sits on it just outside her right shoulder,
    so he is beside her body, never in front of her face. Seat = .5 forward of her right hand, .2 outward; his torso bottom rests on her forearm."""
    wy = cast['Wayne']; w = wy['Root']; mc = cast['MrsClaus']
    wl = [bpy.data.objects['Wayne_%sMesh' % s] for s in ('LegL', 'LegR', 'Torso')]
    for a, b in wins:
        for f in range(a, b + 1):
            scene.frame_set(f)
            rt = mc['Root'].matrix_world
            sr, sl = mc['ArmR'].matrix_world.translation, mc['ArmL'].matrix_world.translation
            out = (sr - sl); out.z = 0; d = out.length; out.normalize()
            fwd = mc.hand('R').matrix_world.translation - sr; fwd.z = 0
            fwd = fwd.normalized() if fwd.length > 1e-4 else Vector((0, 0, 0))
            hd = mc.hand('R').matrix_world.translation
            push = .2 * min(1., max(0., (LEAP0 - 2 - f) / 10.))  # tuck him in front of her for the portal leap (wall clearance)
            seat = hd + out * push + fwd * .5  # on the front end of her forearm: clear of her arm/body (BVH sweep 2026-12-14)
            root = w.matrix_world.translation.copy()
            low = min((wl[2].matrix_world @ Vector(c)).z for c in wl[2].bound_box) - root.z  # torso bottom = where he sits
            hip = (wy['LegR'].matrix_world.translation + wy['LegL'].matrix_world.translation) / 2 - root
            up = .3 * max(0., 1 - (f - SCOOP) / 10.) if a == SCOOP else 0.  # her arm is still swinging up into the carry pose
            A.key(w, 'location', f, Vector((seat.x - hip.x, seat.y - hip.y, hd.z + .05 + up - low)), 'LINEAR')
            A.key(w, 'rotation_euler', f, (0, 0, rt.to_euler().z), 'LINEAR')

def main():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene; V.render_settings(scene, END)
    V.sky(scene, '2F80ED', '5AA9F5', .55)  # less sky fill = deeper shadows (look check contrast)
    lobby(coll('EP37 lobby')); lot(coll('EP37 lot'))
    cast = new_cast(); mains = [n for n in cast if n not in EXTRAS]
    c = coll('EP37 props and effects')
    segs = blocking()
    perf = V.Perf(scene, fluid=True)
    PANIC_WIN = [(1, nxt('L01')), (PORTAL, nxt('L09'))]
    perf.panic = PANIC_WIN
    windows = {n: [] for n in mains}
    for a, b, sid, moves in segs:
        line = next((r for r in P['lines'] if r['f0'] <= a < max(r['f1'], nxt(r['id']))), None)
        spk = WHO.get(line['speaker'], line['speaker']) if line else None
        perf.focus_name = 'MrsClaus' if 'MrsClaus' in moves and any(x <= a < y for x, y in PANIC_WIN) else spk
        perf.focus = Vector(moves[perf.focus_name]['p0']) if perf.focus_name in moves else None
        for n, mv in moves.items():
            perf.run(cast[n], a, b, mv, speaking=(n == spk and not line['vo']), seed=sum(map(ord, n)) + a)
            windows[n].append((a, b))
    carry_wayne(scene, cast, [(1, nxt('L01') - 1), (SCOOP, GONE - 1)])
    V.secondary({n: cast[n] for n in mains}, END)
    portal, keys, hinges = effects(scene, cast, c)
    sedan, hwy = car_and_highway(c)
    for k in range(0, 11):  # keys toss: Mr. M's right hand -> KC's right hand, then KC carries them
        f = TOSS + k; scene.frame_set(f)
        pa = cast['MrM'].hand('R').matrix_world.translation; pb = cast['KC'].hand('R').matrix_world.translation
        A.key(keys, 'location', f, pa.lerp(pb, k / 10) + Vector((0, 0, .9 * math.sin(math.pi * k / 10))), 'LINEAR')
        A.key(keys, 'rotation_euler', f, (k * .9, k * .4, 0), 'LINEAR')
    for f in range(TOSS + 11, nxt('L10'), 2):
        scene.frame_set(f); A.key(keys, 'location', f, cast['KC'].hand('R').matrix_world.translation, 'LINEAR')
    V.show_window(keys, [(at('L10', .55), nxt('L10'))], END)
    loopers = ('KC', 'Mir', 'Michael', 'Wayne', 'Caldie', 'Terry', 'MrsClaus')
    for n in mains:
        V.visibility(cast[n], windows[n] + ([(END - 3, END + 1)] if n in loopers else []), END)
    for n in EXTRAS: V.visibility(cast[n], [(END + 5, END + 6)], END)
    H = V.sample_heads(scene, {n: cast[n] for n in mains}, END)
    shots = V.Shots(scene, cast, H, shakes=[(PORTAL, .07), (B['IMPACT_STOMP'], .06), (B['IMPACT_SAVE'], .05), (B['IMPACT_SLAM'], .07), (B['IMPACT_PEEL'], .04), (8, .04)])
    shots.kscale = 1.6
    seg_set = lambda f: next(s for a, b, s, m in segs if a <= f < b)
    def inwin(n, f0, f1):
        ws = sorted(windows.get(n, [])); cur = None
        for x, y in ws:
            cur = [x, y] if cur is None or x > cur[1] else [cur[0], max(cur[1], y)]
            if cur[0] <= f0 and f1 <= cur[1]: return True
        return False
    for i, row in enumerate(P['lines']):
        a = row['f0'] if i else 1; b = nxt(row['id'])
        plan = SHOTS[row['id']]; cap = 45 if row['id'] == 'L01' else 72
        n = max(min(len(plan), (b - a) // 24), math.ceil((b - a) / cap), 1)
        cuts = [a + round((b - a) * k / n) for k in range(n + 1)]
        for k in range(n):
            st, subj, lis, *opt = plan[k % len(plan)]; opt = opt[0] if opt else {}
            f0, f1 = cuts[k], cuts[k + 1]
            if opt.get('fixed') and shots.cov.shots and shots.cov.shots[-1]['style'] == st:
                st = TRACK if st == WIDE else WIDE
            if not inwin(subj, f0, f1):
                subj = next((m for m in ('KC', 'Wayne', 'Caldie', 'Mir', 'Michael', 'Terry', 'MrsClaus', 'MrM') if inwin(m, f0, f1)), None)
                if subj is None:
                    subj = next(m for m in ('KC', 'Terry', 'MrM', 'Mir', 'Caldie') if any(x <= f0 + 1 < y for x, y in windows[m]))
            shots.add(f0, f1, st, subj, row['id'] + ' ' + str(k + 1), listener=lis if lis and inwin(lis, f0, f1) else None,
                      set_id=seg_set(f0), stunt=row['id'] in STUNT, fixed=opt.get('fixed'))
    cov = shots.cov
    V.camera_fx(scene, cov, END, panic=('L01', 'L07', 'L08', 'L08b', 'L09'), footfalls=perf.footfalls)
    loopcam = V.loop_to_opening(scene, cov, {n: cast[n] for n in mains}, END, keep_objects=[portal] + hinges)
    V.IMPACTS[:] = [B[k] for k in ('IMPACT_DOORS', 'IMPACT_STOMP', 'IMPACT_SAVE', 'IMPACT_SLAM', 'IMPACT_PEEL')]
    rep = V.place_extras_framed(scene, cov.shots, cast, {n: cast[n] for n in EXTRAS}, SETS, H, END, defer_verify=True)
    V.hitstop(cast, [PORTAL, B['IMPACT_STOMP'], B['IMPACT_SAVE'], B['IMPACT_SLAM']], 3)
    V.squash(cast, perf)
    V.action_fx(scene, coll('EP37 action FX'), cast, perf, END, heavy=('MrsClaus',))
    V.fx_finalize(scene, cov, cast, END)
    # the opening camera moves (dolly + shake) after the loop copy was taken: re-match the loop camera to frame 1 exactly
    V.hud(scene, coll('EP37 stakes HUD'), [s for s in cov.shots if 'ECU' not in s['camera']], HUD, B, END, hold=45, plate=False)
    faces = A.Faces({n: cast[n] for n in mains + list(EXTRAS)}, END)
    mood = {'L01': 5, 'L07': 5, 'L08': 5, 'L08b': 5, 'L09': 5}
    faces.expr('MrsClaus', 1, END, eyes=0, mouth=3)
    for row in P['lines']:
        who = WHO.get(row['speaker'], row['speaker']); e = mood.get(row['id'], 0)
        for n in ('KC', 'Mir', 'Michael', 'Wayne', 'Caldie', 'Terry'): faces.expr(n, row['f0'], nxt(row['id']), eyes=e, mouth=5 if e == 5 else 0)
        faces.expr(who, row['f0'], row['f1'], eyes=0 if who == 'MrsClaus' else e)
        faces.lipsync(who, str(AUD / row['file']), row['start'])
    V.react_faces(faces, segs, mains, skip=('MrsClaus',))
    V.danger_faces(faces, segs, mains, skip=('MrsClaus',), panic=PANIC_WIN)
    faces.finalize()
    rep += V.LAST_VERIFY()
    if os.environ.get('KC_PLACE_TEST'):
        print('EXTRAS GAPS', rep); return
    V.pop_light(scene, [(LX, 4.1, -4.5), (OX, 4.1, -4.5)], exposure=-.35)  # tested: deeper, more saturated colours, contrast up (look check)
    scene_audio(scene, P, AUD, 'EP37')
    from kc.sets_ep08 import smooth_materials
    smooth_materials()
    for name, frame in B.items(): scene.timeline_markers.new(name, frame=frame)
    meta = dict(spectacle_objects=['MrsClaus_Root', 'Candy portal spin', 'Highway portal spin'], exception_windows=[],
                sets=[dict(id=k, kind=v['kind']) for k, v in SETS.items()], vehicles=[], buildings=[])
    scene['qa_v21'] = json.dumps(meta)
    scene['episode'] = 'EP37'; scene['shots'] = json.dumps(cov.shots)
    from kc import camsmooth_ep37; camsmooth_ep37.apply(scene)
    scene.frame_set(1); scene.camera = bpy.data.objects[cov.shots[0]['camera']]
    bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'ep37.blend'))
    (REPORT / 'build.log').write_text(f'Built {END - 1} frames, {len(cov.shots)} shots; extras gaps {rep}', encoding='utf-8')


if __name__ == '__main__':
    try: main()
    except Exception:
        (REPORT / 'build.log').write_text(traceback.format_exc(), encoding='utf-8'); raise
