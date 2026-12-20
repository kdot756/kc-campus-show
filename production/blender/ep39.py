"""EP39 Never Re-Gift On Christmas Day: the holiday dorm shift, Mir's re-gifted fruitcake, the present monster that gift-wraps people,
Pip the holiday temp in the hallway mailbox, Dean's Christmas-dinner phone call, KC baits the ribbon arms into a knot around the steel
column, runs up the arm, rips out the gold box and dunks it down the trash chute. Structure follows ep38.py. No overlay text (EP38+ rule)."""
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

ROOT = HERE.parents[1]; AUD = ROOT / 'Audio/EP39'; REPORT = HERE / 'renders/EP39'
REPORT.mkdir(parents=True, exist_ok=True)
P = json.loads((AUD / 'timeline.json').read_text(encoding='utf-8')); END = P['end']
ROWS = {r['id']: r for r in P['lines']}; B = P['beats']
WHO = {'Mr. M': 'MrM', 'Dean Vance': 'Dean'}
def at(lid, t=0): r = ROWS[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
def nxt(lid):
    ids = [r['id'] for r in P['lines']]; i = ids.index(lid)
    return P['lines'][i + 1]['f0'] if i + 1 < len(ids) else END - 3
def face(p, q): return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) + 90  # yaw that faces q from p (yaw 0 faces -Y)
def smooth(t): t = max(0., min(1., t)); return t * t * (3 - 2 * t)

HX, DX = 40., 80.                       # hallway, Dean's Christmas dinner
TALL = 2.3                              # present monster, about 4 m with its bow crown
CHIME, RISE, KNOT, RIP, SLAM = B['CHIME'], B['IMPACT_RISE'], B['IMPACT_KNOT'], B['IMPACT_RIP'], B['IMPACT_CHUTE']
SNAP_MIR, SNAP_MIKE, COUCHWRAP = B['IMPACT_SNAP_MIR'], B['IMPACT_SNAP_MICHAEL'], B['IMPACT_COUCH']
BURST = SLAM + 9
HOOK = nxt('L01')
LOOP = (END - 3, END + 1)
M0 = (-1.0, 3.2)                        # monster spot
COL = (2.5, 1.0)                        # steel support column
CHUTE = (6.88, 2.0, 1.45)
COUCH = (-5.4, -1.2)
BOX_MIR, BOX_MIKE = (-4.2, 1.7), (-2.6, .7)
BOWS = ('D62828', '2A9D8F', 'F4D35E', '7B2CBF', 'FF7A00', '3A86FF')
RIBS = ('FFD23F', 'FFFFFF', 'D62828', 'FFD23F', '1B7F5B', 'FF70A6')


# ------------------------------------------------------------------ sets
def gift(c, name, size, loc, i, parent=None, make=box, bow=True):
    """one wrapped present: box + ribbon cross + a two-loop bow"""
    sx, sy, sz = size; m = color('Gift ' + BOWS[i % 6], BOWS[i % 6]); r = color('Ribbon ' + RIBS[i % 6], RIBS[i % 6])
    x, y, z = loc; t = .02
    out = [make(name, c, size, loc, m, parent),
           box(name + ' band', c, (sx * .16, sy + t, sz + t), loc, r, parent), box(name + ' band', c, (sx + t, sy * .16, sz + t), loc, r, parent)]
    if bow:
        for s in (-1, 1): out.append(rig.torus(name + ' bow', c, sx * .14, sx * .045, (x + s * sx * .14, y, z + sz / 2 + sx * .1), r, parent, rot=(math.pi / 2, 0, 0)))
        out.append(sphere(name + ' bow knot', c, sx * .07, (x, y, z + sz / 2 + sx * .07), r, parent, segs=8))
    for o in out[1:]: o['noclip'] = True
    return out


def lounge(c):
    s = 'lounge'
    trim = color('Lounge trim', 'FFFFFF'); paint = color('Lounge pine paint', '176B57'); side = color('Lounge berry paint', '9C2F4B')
    solid('lounge floor', c, (14.4, 14, .15), (0, -.8, -.09), color('Lounge floor', '8A4218'))
    tiles = [box('Lounge floor tile', c, (1.0, 1.0, .012), (-6.5 + i, -7.0 + j, .006), color('Lounge tile honey', 'C9772E')) for i in range(14) for j in range(13) if (i + j) % 2 == 0]
    for o in tiles: o['noclip'] = True
    H_ = 5.0; wins = (-4.0, 3.0); w = 2.8; zl, zh = 1.1, 3.5
    for nm, x0, x1, z0, z1 in (('a', -7, -5.4, 0, H_), ('b', -2.6, 1.6, 0, H_), ('c', 4.4, 7, 0, H_), ('w1 low', -5.4, -2.6, 0, zl), ('w1 top', -5.4, -2.6, zh, H_),
                               ('w2 low', 1.6, 4.4, 0, zl), ('w2 top', 1.6, 4.4, zh, H_)):
        tag(solid(s + ' back wall ' + nm, c, (x1 - x0, .2, z1 - z0), ((x0 + x1) / 2, 6.0, (z0 + z1) / 2), paint), s, 'wall_surface', None)
    tag([box(s + ' window frame', c, (w + .14, .28, .12), (x, 5.9, z), trim) for x in wins for z in (zl, zh)] +
        [box(s + ' window jamb', c, (.1, .28, zh - zl), (x + dx, 5.9, (zl + zh) / 2), trim) for x in wins for dx in (-w / 2, 0, w / 2)], s, 'wall_detail', 'windows')
    for sx in (-1, 1): tag(solid(s + ' side wall', c, (.2, 14, H_), (7.1 * sx, -.8, H_ / 2), side), s, 'wall_surface', None)
    tag(solid(s + ' front wall', c, (14.4, .2, H_), (0, -7.5, H_ / 2), side), s, 'wall_surface', None)
    box(s + ' ceiling', c, (14.4, 14, .1), (0, -.8, H_ + .06), color('Lounge ceiling wood', 'B8703A'))['noclip'] = True
    bm = [box('Lounge ceiling beam', c, (14.2, .26, .26), (0, y, H_ - .13), color('Lounge beam', '6B3A1E')) for y in (-5.6, -3.2, -.8, 1.6, 4.0)]
    cols = ('E63946', 'FFD23F', '2EC4B6', '3A86FF', 'FF70A6', '8AC926'); rnd = random.Random(5)
    for k in range(26):
        x, y, d = rnd.uniform(-6.4, 6.4), rnd.uniform(-6.6, 5.2), rnd.uniform(.35, .95)
        if math.hypot(x - M0[0], y - M0[1]) < 2.4: continue
        bm += [cyl('Ornament string', c, .008, d, (x, y, H_ - d / 2), trim, verts=5), sphere('Ceiling ornament', c, .13 + .05 * (k % 3), (x, y, H_ - d - .1), color('Ornament ' + cols[k % 6], cols[k % 6], rough=.25), segs=12)]
    for y in (-4.4, -2.0, 2.8): bm += string_lights(c, (-6.9, y, H_ - .3), (6.9, y, H_ - .3), n=22, sag=.45)
    for o in bm: o['noclip'] = True
    tag(bm, s, 'dressing', 'ceiling-decor')
    tag([box(s + ' wainscot', c, (14, .05, .95), (0, 5.87, .5), color('Lounge wainscot', '0F4A3D')), box(s + ' rail', c, (14, .08, .08), (0, 5.85, 1.0), trim)], s, 'wall_detail', 'wainscot')
    tag([box(s + ' crown', c, (14, .12, .14), (0, 5.85, H_ - .1), trim)], s, 'wall_detail', 'crown')
    box('Lounge outside snow', c, (32, 14, .1), (0, 13.2, -.08), color('Lounge outside snow', 'C9DEF6'))['noclip'] = True
    VV.town(c, 0, 12.6, -.05, width=26, rows=2, seed=39, store='COOKIES', lawn='C9DEF6')
    tag(VV.made(), s, 'wall_detail', 'street-view')
    tag(label(c, s + ' sign', 'MERRY CHRISTMAS MILLER HALL', (-.5, 5.84, 4.35), .3, color('Sign gold', 'F4D35E'), rotation=FRONT), s, 'wall_detail', 'sign')
    tag(string_lights(c, (-6.8, 5.75, 4.8), (6.8, 5.75, 4.8), n=30, sag=.3), s, 'wall_detail', 'string-lights')
    tag(string_lights(c, (-6.8, -7.2, 4.6), (6.8, -7.2, 4.6), n=26, sag=.3), s, 'wall_detail', 'front-lights')
    stock = [box('Stocking', c, (.06, .24, .46), (-6.94, 3.4 - .62 * k, 2.3), color('Stocking ' + h, h)) for k, h in enumerate(('141416', 'D39A1C', '2F6B45', 'E8742A', 'CF2A2F'))]
    stock += [box('Stocking cuff', c, (.08, .26, .1), (-6.94, 3.4 - .62 * k, 2.54), trim) for k in range(5)]
    tag(stock, s, 'wall_detail', 'stockings')
    tag([box('Lounge poster', c, (.04, .9, 1.2), (6.96, -.3, 2.4), color('Poster blue', '3A86FF')), box('Lounge poster star', c, (.05, .5, .5), (6.95, -.3, 2.5), color('Poster gold', 'FFD23F'))], s, 'wall_detail', 'poster')
    # steel support column (candy-stripe garland) - the trap
    tag([solid('Steel column', c, (.44, .44, H_), (COL[0], COL[1], H_ / 2), color('Column steel', '8D99AE', metal=.5, rough=.4)),
         solid('Column foot', c, (.62, .62, .12), (COL[0], COL[1], .06), color('Column foot', '4A5568'))], s, 'dressing', 'steel-column')
    for k in range(5): box('Column stripe', c, (.46, .46, .16), (COL[0], COL[1], 3.3 + .34 * k), color('Column red', 'E63946'))['noclip'] = True
    # trash chute on the right wall
    steel = color('Chute steel', 'B8C0CC', metal=.6, rough=.35); x, y, z = CHUTE
    ch = [box('Chute frame', c, (.16, 1.3, 1.2), (x, y, z), steel), box('Chute mouth', c, (.04, .95, .85), (x - .09, y, z), color('Chute dark', '15171C')),
          box('Chute flap', c, (.5, .95, .05), (x - .32, y, z - .42), steel, rot=(0, -.5, 0)),
          label(c, 'Chute label', 'TRASH', (x - .1, y, z + .82), .26, color('Chute red', 'FF3B3B'), rotation=(math.pi / 2, 0, -math.pi / 2))]
    for o in ch: o['noclip'] = True
    tag(ch, s, 'dressing', 'trash-chute')
    # hallway door (right wall, front)
    dr = [box('Lounge door', c, (.1, 1.5, 2.9), (6.96, -3.4, 1.45), color('Door oak', 'C77F3A')), box('Lounge door frame', c, (.08, 1.75, 3.05), (6.99, -3.4, 1.52), trim), sphere('Lounge door knob', c, .06, (6.86, -2.85, 1.35), color('Knob brass', 'E9C46A', metal=.6), segs=8)]
    tag(dr, s, 'wall_detail', 'door')
    # couch, facing +x
    cm = color('Couch blue', '2F6FDE'); cx, cy = COUCH
    tag([solid('Couch seat', c, (1.0, 2.6, .42), (cx, cy, .25), cm), solid('Couch back', c, (.3, 2.6, 1.05), (cx - .68, cy, .53), cm),
         solid('Couch arm', c, (1.0, .26, .7), (cx, cy - 1.45, .35), cm), solid('Couch arm', c, (1.0, .26, .7), (cx, cy + 1.45, .35), cm)], s, 'dressing', 'couch')
    tag(V.pine(c, 4.9, 4.5, s=1.35), s, 'dressing', 'christmas-tree')
    gs = []
    for i, (gx, gy, h) in enumerate(((3.6, 4.9, .5), (6.1, 5.2, .55), (6.2, 3.9, .4), (-6.3, 5.1, .6), (-6.4, 4.2, .42), (-5.6, 5.2, .38), (-6.3, -5.2, .5), (6.2, -5.9, .5))):
        gs += gift(c, 'Gift box', (.62, .58, h), (gx, gy, h / 2 + .01), i, make=solid)
    tag(gs, s, 'dressing', 'gift-stacks')
    tag([solid('Cookie table top', c, (1.3, .8, .08), (5.6, -1.0, .72), color('Cookie table', 'F8F4EC'))] + [solid('Cookie table leg', c, (.08, .08, .68), (5.6 + dx, -1.0 + dy, .34), color('Table leg', '444444')) for dx in (-.55, .55) for dy in (-.3, .3)], s, 'dressing', 'cookie-table')
    ck = [cyl('Cookie plate', c, .3, .03, (5.6, -1.0, .78), trim)] + [cyl('Sugar cookie', c, .07, .03, (5.6 + .15 * math.cos(k * 1.3), -1.0 + .15 * math.sin(k * 1.3), .81 + .03 * (k // 5)), color('Sugar cookie', 'F2C879')) for k in range(9)]
    for o in ck: o['noclip'] = True
    tag(ck, s, 'dressing', 'cookies')
    tag([solid('Bookshelf', c, (2.2, .5, 1.7), (-3.2, -7.1, .85), color('Shelf walnut', '8B5A2B'))] + [box('Shelf book', c, (.14, .06, .36), (-4.0 + .22 * k, -6.83, 1.15), color('Shelf book ' + h, h)) for k, h in enumerate(('E63946', '2A9D8F', 'E9C46A', '3A86FF', 'FF70A6', '8AC926', 'FF7A00'))], s, 'dressing', 'bookshelf')
    tag([box('Notice board', c, (2.6, .06, 1.3), (2.6, -7.37, 2.4), color('Cork', 'B5835A'))] + [box('Notice flyer', c, (.4, .03, .5), (1.7 + .6 * k, -7.33, 2.35 + .2 * (k % 2)), color('Flyer ' + h, h)) for k, h in enumerate(('FFD23F', '3A86FF', 'FF70A6', '8AC926'))], s, 'wall_detail', 'notice-board')
    bb = sphere('Bean bag', c, .6, (-6.1, -4.0, .3), color('Bean bag', 'FF7A00'), scale=(1, 1, .62)); bb['solid'] = True
    tag([bb], s, 'dressing', 'beanbag')
    tag([solid('Floor lamp pole', c, (.06, .06, 1.8), (-6.5, 2.4, .9), color('Lamp brass', 'C9A227')), V.cone('Floor lamp shade', c, .34, .2, .4, (-6.5, 2.4, 1.95), emit_mat('Lamp shade glow', rig.srgb('FFD9A0'), 1.6))], s, 'dressing', 'lamp')
    tag([box('Lounge rug', c, (6.4, 4.2, .012), (-1.2, -.8, .015), color('Lounge rug', 'C1121F', rough=.97)), box('Lounge rug inner', c, (5.6, 3.4, .012), (-1.2, -.8, .022), color('Lounge rug inner', 'F2E3C6', rough=.97)), box('Lounge rug core', c, (4.6, 2.5, .012), (-1.2, -.8, .029), color('Lounge rug core', '1B7F5B', rough=.97))], s, 'dressing', 'rug')
    for o in c.objects:
        if o.name.startswith(('Lounge rug', 'Notice', 'Shelf book', 'Lounge door', 'Stocking', 'Lounge poster')): o['noclip'] = True
    light(c, s + ' key', (1, -6.8, 4.6), (-.6, 1.5, 1.6), 2700, 9, (1, .92, .8))
    light(c, s + ' fill', (5.5, -3, 4.4), (-1, 1, 1.4), 1100, 6, (1, .95, .9))
    light(c, s + ' rim red', (-6, 4.4, 4.4), (-1, .5, 1.6), 800, 5, (1, .45, .4))
    light(c, s + ' rim green', (5.6, 5, 4.4), (0, .5, 1.6), 700, 5, (.5, 1, .65))
    light(c, s + ' window', (-1, 5.2, 4.2), (-1, 0, 1.5), 600, 6, (.75, .88, 1))
    light(c, s + ' face soft', (-.5, -7.0, 2.1), (-.5, 1, 1.5), 680, 7, (1, .95, .9))
    light(c, s + ' ceiling glow', (0, -1.5, 2.6), (0, -1.4, 5), 420, 9, (1, .85, .65))


DOORS = [(sx, y) for y in (-3.4, 1.2, 5.0, 8.8, 12.6, 16.4) for sx in (-1, 1)]
HW = 2.9
BOXM = (HX - 1.95, .6)                  # the mailbox Pip pops out of


def hall(c):
    s = 'hall'; x0 = HX; trim = color('Hall trim', 'FFFFFF'); paint = color('Hall teal paint', '1F8A8C'); low = color('Hall wainscot', '13505B')
    solid('hall floor', c, (2 * HW + .4, 29, .15), (x0, 6.5, -.09), color('Hall floor', 'C98A2B'))
    for o in [box('Hall floor tile', c, (.97, .97, .012), (x0 - 2.43 + .97 * i, -7.4 + .97 * j, .006), color('Hall tile', 'E8D3A0')) for i in range(6) for j in range(29) if (i + j) % 2 == 0]: o['noclip'] = True
    for sx in (-1, 1):
        tag(solid(s + ' side wall', c, (.2, 29, 3.7), (x0 + (HW + .1) * sx, 6.5, 1.85), paint), s, 'wall_surface', None)
        tag([box(s + ' wainscot', c, (.05, 29, 1.0), (x0 + (HW - .02) * sx, 6.5, .5), low), box(s + ' rail', c, (.07, 29, .08), (x0 + (HW - .03) * sx, 6.5, 1.04), trim)], s, 'wall_detail', 'wainscot')
        tag(string_lights(c, (x0 + (HW - .15) * sx, -7.5, 3.4), (x0 + (HW - .15) * sx, 20.5, 3.4), n=46, sag=.2), s, 'wall_detail', 'string-lights')
    tag(solid(s + ' end wall', c, (2 * HW + .4, .2, 3.7), (x0, 21, 1.85), color('Hall end red', 'B5172B')), s, 'wall_surface', None)
    tag(solid(s + ' near wall', c, (2 * HW + .4, .2, 3.7), (x0, -8, 1.85), color('Hall end red', 'B5172B')), s, 'wall_surface', None)
    box(s + ' ceiling', c, (2 * HW + .4, 29, .1), (x0, 6.5, 3.75), color('Hall ceiling', 'D98E4A'))['noclip'] = True
    lamps = [box('Hall ceiling lamp', c, (1.2, .5, .06), (x0, -5 + 4 * k, 3.66), emit_mat('Hall lamp glow', rig.srgb('FFF3D6'), 3)) for k in range(7)]
    for o in lamps: o['noclip'] = True
    hb = []; cols = ('E63946', 'FFD23F', '2EC4B6', '3A86FF', 'FF70A6')
    for k in range(13):
        y = -6.5 + 2 * k; hb += string_lights(c, (x0 - HW, y, 3.6), (x0 + HW, y, 3.6), n=12, sag=.5)
        for j, dx in enumerate((-1.9, 1.9)): d = .5 + .2 * ((k + j) % 3); hb += [cyl('Hall ornament string', c, .007, d, (x0 + dx, y + 1, 3.7 - d / 2), trim, verts=5), sphere('Hall ornament', c, .12, (x0 + dx, y + 1, 3.6 - d), color('Ornament ' + cols[(k + j) % 5], cols[(k + j) % 5], rough=.25), segs=12)]
    for o in hb: o['noclip'] = True
    tag(hb, s, 'dressing', 'hall-ceiling-decor')
    tag(lamps, s, 'dressing', 'ceiling-lamps')
    tag([box('Hall runner', c, (1.9, 27, .012), (x0, 6.5, .015), color('Hall runner', 'C1121F')), box('Hall runner stripe', c, (1.5, 27, .012), (x0, 6.5, .02), color('Hall runner inner', '1B7F5B'))], s, 'dressing', 'runner')
    for i, (sx, y) in enumerate(DOORS):
        X = x0 + (HW - .05) * sx
        tag([box('Dorm door', c, (.08, 1.3, 2.5), (X, y, 1.25), color('Dorm door', 'C77F3A')), box('Dorm door frame', c, (.06, 1.5, 2.62), (X + .02 * sx, y, 1.3), trim),
             label(c, 'Door number', str(201 + i), (X - .06 * sx, y, 2.05), .22, color('Door number', 'FFF3B0'), rotation=(math.pi / 2, 0, math.pi / 2 * -sx))], s, 'wall_detail', 'door-%d' % i)
    tag([label(c, 'Hall exit', 'EXIT', (x0, 20.85, 3.1), .4, emit_mat('Exit glow', rig.srgb('FF4D4D'), 3), rotation=FRONT), label(c, 'Hall sign', 'MILLER HALL 2F', (x0, 20.85, 2.3), .34, color('Sign gold', 'F4D35E'), rotation=FRONT)], s, 'wall_detail', 'exit-sign')
    tag([solid('Hall bench', c, (.55, 1.6, .45), (x0 + 2.45, 3.1, .23), color('Hall bench', '8B5A2B'))], s, 'dressing', 'bench')
    tag([solid('Hall vending', c, (.85, 1.1, 2.0), (x0 + 2.4, 14.5, 1.0), color('Vending blue', '2E86DE')), box('Vending glass', c, (.04, .8, 1.2), (x0 + 1.96, 14.5, 1.2), emit_mat('Vending glow', rig.srgb('BFE8FF'), 1.6))], s, 'dressing', 'vending')
    for k, (sx, y) in enumerate(((1, -1.2), (-1, 7.0), (1, 10.7))):
        tag([cyl('Hall plant pot', c, .22, .42, (x0 + 2.5 * sx, y, .22), color('Pot orange', 'D35400')), sphere('Hall plant', c, .42, (x0 + 2.5 * sx, y, .85), color('Plant green', '1E9E5A'), segs=10)], s, 'dressing', 'plant-%d' % k)
    tag([solid('Hall bin', c, (.5, .5, .8), (x0 - 2.5, 3.2, .4), color('Bin green', '2E7D32'))], s, 'dressing', 'bin')
    tag(gift(c, 'Hall gift', (.6, .6, .5), (x0 + 2.45, 5.0 + 1.9, .26), 0, make=solid), s, 'dressing', 'hall-gift')
    tag(gift(c, 'Hall gift', (.5, .5, .6), (x0 - 2.5, -1.9, .31), 3, make=solid), s, 'dressing', 'hall-gift-2')
    for k in range(7): light(c, s + ' lamp %d' % k, (x0, -5 + 4 * k, 3.5), (x0, -5 + 4 * k, 0), 190, 2.2, (1, .93, .8))
    light(c, s + ' key', (x0 + 1.5, -7, 3.2), (x0, 3, 1.2), 700, 4, (1, .93, .85))
    light(c, s + ' rim red', (x0 - 2.3, 9, 3.0), (x0, 2, 1.2), 500, 3, (1, .4, .35))
    light(c, s + ' rim green', (x0 + 2.3, 6, 3.0), (x0, 0, 1.2), 500, 3, (.5, 1, .6))


def dining(c):
    """Dean Vance's Christmas dinner (the other end of the L09 phone call)."""
    s = 'dining'; x0 = DX; trim = color('Dining trim', 'F4D35E', metal=.3); wood = color('Dining walnut', '7A4A2B'); paint = color('Dining wine paint', '7D1D3F'); side = color('Dining navy paint', '24416B')
    solid('dining floor', c, (12, 10, .15), (x0, 0, -.08), color('Dining floor', 'A0622D'))
    tag(solid(s + ' back wall', c, (12, .3, 4.4), (x0, 4.15, 2.2), paint), s, 'wall_surface', None)
    for sx in (-1, 1): tag(solid(s + ' side wall', c, (.3, 10, 4.4), (x0 + 6 * sx, 0, 2.2), side), s, 'wall_surface', None)
    win = [box('Dining window view', c, (2.2, .04, 2.0), (x0 + 3.2, 3.98, 2.3), emit_mat('Dining window night snow', rig.srgb('7FC4FF'), 1.5))]
    win += [box('Dining window frame', c, (2.4, .08, .12), (x0 + 3.2, 3.95, z), trim) for z in (1.3, 3.3)] + [box('Dining window mullion', c, (.1, .08, 2.0), (x0 + 3.2 + x, 3.95, 2.3), trim) for x in (-1.15, 0, 1.15)]
    tag(win, s, 'wall_detail', 'window')
    tag([box('Dining wainscot', c, (12, .05, 1.0), (x0, 3.97, .5), wood), box('Dining rail', c, (12, .07, .08), (x0, 3.96, 1.03), trim)], s, 'wall_detail', 'wainscot')
    tag([box('Dining portrait', c, (1.1, .05, 1.4), (x0 - 2.6, 3.97, 2.4), trim), box('Dining portrait art', c, (.9, .06, 1.2), (x0 - 2.6, 3.96, 2.4), color('Portrait teal', '2A9D8F'))], s, 'wall_detail', 'portrait')
    tag([rig.torus('Dining wreath', c, .42, .11, (x0 - .4, 3.9, 2.7), color('Wreath green', '1E9E5A'), None, rot=(math.pi / 2, 0, 0)), sphere('Dining wreath bow', c, .12, (x0 - .4, 3.78, 2.3), color('Bow red', 'D62828'), segs=10)], s, 'wall_detail', 'wreath')
    tag(string_lights(c, (x0 - 5.8, 3.8, 4.0), (x0 + 5.8, 3.8, 4.0), n=24, sag=.35), s, 'wall_detail', 'string-lights')
    tag([solid('Dining table top', c, (3.4, 1.3, .08), (x0 - .5, 2.2, .78), color('Dining cloth', 'F8F4EC')), box('Dining table runner', c, (3.42, .4, .09), (x0 - .5, 2.2, .782), color('Runner red', 'D62828'))] +
        [solid('Dining table leg', c, (.1, .1, .72), (x0 - .5 + dx, 2.2 + dy, .37), wood) for dx in (-1.5, 1.5) for dy in (-.5, .5)], s, 'dressing', 'table')
    food = [cyl('Turkey plate', c, .42, .04, (x0 - 1.3, 2.2, .85), trim), sphere('Turkey', c, .28, (x0 - 1.3, 2.2, 1.02), color('Turkey brown', 'B5651D'), scale=(1.25, 1, .8)), sphere('Turkey leg', c, .1, (x0 - 1.0, 1.98, 1.02), color('Turkey brown', 'B5651D'), scale=(1.6, 1, 1))]
    food += [cyl('Candle', c, .04, .34, (x0 + dx, 2.3, 1.0), color('Candle cream', 'FFF4DB')) for dx in (-.5, .5)] + [sphere('Candle flame', c, .05, (x0 + dx, 2.3, 1.22), emit_mat('Flame glow', rig.srgb('FFB347'), 8), scale=(.7, .7, 1.4), segs=8) for dx in (-.5, .5)]
    tag(food, s, 'dressing', 'dinner')
    tag([cyl('Dinner plate', c, .22, .02, (x0 - .5 + dx, 1.8, .84), color('Plate white', 'FFFFFF')) for dx in (0, 1.1)] + [cyl('Gravy bowl', c, .14, .12, (x0 + .9, 2.4, .9), color('Gravy bowl', '3A86FF'))], s, 'dressing', 'plates')
    for dx in (-1.4, .4): tag([solid('Dining chair seat', c, (.55, .55, .1), (x0 - .5 + dx, 3.2, .48), wood), solid('Dining chair back', c, (.55, .1, .9), (x0 - .5 + dx, 3.5, .95), wood)], s, 'dressing', 'chair%+.1f' % dx)
    tag(V.pine(c, x0 + 5.0, 2.9, s=.85), s, 'dressing', 'tree')
    tag(gift(c, 'Dining gift', (.5, .5, .42), (x0 + 4.1, 3.3, .22), 1, make=solid) + gift(c, 'Dining gift', (.45, .45, .5), (x0 + 5.2, 1.6, .26), 4, make=solid), s, 'dressing', 'gifts')
    tag([solid('Dining cabinet', c, (1.5, .5, 1.5), (x0 - 4.9, 3.6, .75), wood)] + [cyl('Cabinet cup', c, .09, .24, (x0 - 5.3 + .4 * k, 3.5, 1.63), trim) for k in range(3)], s, 'dressing', 'cabinet')
    tag([box('Dining rug', c, (5, 3.2, .012), (x0, 1.0, .01), color('Dining rug', '2A9D8F'))], s, 'dressing', 'rug')
    tag([cyl('Dining plant pot', c, .25, .45, (x0 - 5.3, 1.2, .23), color('Pot orange', 'D35400')), sphere('Dining plant', c, .5, (x0 - 5.3, 1.2, .95), color('Plant green', '1E9E5A'))], s, 'dressing', 'plant')
    light(c, 'Dining key', (x0 + 2, -6, 5), (x0, 1, 1.3), 1300, 8, (1, .9, .72))
    light(c, 'Dining fill', (x0 - 5, -3, 4), (x0, 1, 1.2), 600, 6, (1, .9, .85))
    light(c, 'Dining red rim', (x0 - 4, 3.5, 4), (x0, 1, 1.5), 1200, 5, (1, .4, .35))
    light(c, 'Dining window glow', (x0 + 3, 3.5, 3), (x0, 1, 1.5), 900, 4, (.7, .85, 1))


# ------------------------------------------------------------------ cast
def new_cast():
    rig.SKIN['Monster'] = rig.srgb('7B2CBF')
    rig.CAST['Monster'] = dict(face='terry', hair='none', hair_col=rig.srgb('7B2CBF'), shirt=rig.srgb('7B2CBF'), sleeves='long', heavy=True, pants=rig.srgb('D62828'),
                               pants_kind='canvas', pants_len='long', shoes=rig.srgb('1B7F5B'), sole=rig.srgb('0F4A3D'), tall=TALL)
    rig.SKIN['Pip'] = rig.srgb('E2B48F')
    rig.CAST['Pip'] = dict(rig.CAST['Toby'], hair='waves', hair_col=rig.srgb('C4511D'), shirt=rig.srgb('1FA34A'), pants=rig.srgb('C1121F'), stripes=None, checks=None, slippers=False,
                           shoes=rig.srgb('5A3420'), sole=rig.srgb('3B2314'), tall=.78)
    cast = V.build_cast(['KC', 'Mir', 'Michael', 'Wayne', 'Terry', 'MrM', 'Dean', 'Pip', 'Monster'], {})
    # ---- the present monster: mismatched gift boxes stacked over a giant rig
    g = cast['Monster']; c = g['Root'].users_collection[0]
    gold = color('Monster ribbon gold', 'FFD23F'); red = color('Monster ribbon red', 'E63946'); white = color('Monster tooth white', 'FFFFFF'); dark = color('Monster inside', '1A0F1F')
    for side, i in (('R', 0), ('L', 1)):
        gift(c, 'Monster leg box ' + side, (.46, .52, .32), (0, 0, -.14), 2 + i, g['Leg' + side], bow=False)
        gift(c, 'Monster foot box ' + side, (.41, .6, .27), (0, -.03, -.43), i, g['Leg' + side], bow=False)
        gift(c, 'Monster shoulder box ' + side, (.42, .46, .34), (0, 0, -.08), 4 + i, g['Arm' + side], bow=False)
        gift(c, 'Monster fist box ' + side, (.36, .4, .28), (0, 0, -.44), 1 - i, g['Arm' + side], bow=False)
    gift(c, 'Monster belly box', (.98, .58, .34), (0, 0, .14), 5, g['Torso'], bow=False)
    gift(c, 'Monster chest box', (.9, .54, .34), (.02, 0, .46), 3, g['Torso'], bow=False)
    for k, (sz, loc, rz) in enumerate((((.26, .24, .24), (.5, .1, .68), .4), ((.22, .22, .2), (-.5, .08, .7), -.3), ((.3, .2, .26), (.36, .34, .3), .2), ((.26, .2, .3), (-.3, .34, .42), -.2))):
        for o in gift(c, 'Monster extra box', sz, loc, k, g['Torso'], bow=k < 2): o.rotation_euler.z += rz if len(o.name) < 99 else 0
    box('Monster heart hole', c, (.4, .04, .4), (0, -.285, .34), dark, g['Torso'])
    hb = g['Head']
    gift(c, 'Monster head box', (.66, .58, .3), (0, 0, .33), 0, hb, bow=False)
    eye = emit_mat('Monster eye glow', rig.srgb('FFE84D'), 7)
    for sx in (-1, 1):
        box('Monster eye', c, (.17, .03, .1), (.165 * sx, -.305, .34), eye, hb, rot=(0, .32 * sx, 0))
        box('Monster pupil', c, (.05, .02, .07), (.15 * sx, -.325, .335), dark, hb)
        box('Monster brow', c, (.24, .05, .05), (.17 * sx, -.315, .425), dark, hb, rot=(0, .42 * sx, 0))
        for k in range(2): V.cone('Monster tooth', c, .045, .004, .12, (0, 0, 0), white)
    th = [o for o in bpy.data.objects if o.name.startswith('Monster tooth')]
    for k, o in enumerate(th): o.parent = hb; o.location = (-.24 + .16 * k, -.27, .13); o.rotation_euler = (math.pi, 0, 0)
    jaw = empty('Monster jaw', c, (0, .24, .13), hb)          # the lid is its jaw
    box('Monster jaw lid', c, (.72, .62, .09), (0, -.27, -.07), color('Monster lid green', '1B9E6B'), jaw); box('Monster jaw band', c, (.12, .64, .1), (0, -.27, -.07), gold, jaw)
    box('Monster tongue', c, (.22, .5, .03), (0, -.3, -.005), red, jaw)
    for k in range(4): o = V.cone('Monster jaw tooth', c, .04, .004, .09, (-.24 + .16 * k, -.53, .02), white); o.parent = jaw
    for a in (-1, 1): rig.torus('Monster bow loop', c, .17, .055, (.2 * a, 0, .62), red, hb, rot=(math.pi / 2, 0, 0))
    sphere('Monster bow knot', c, .1, (0, 0, .56), red, hb, segs=10)
    for a in (-1, 1): box('Monster bow tail', c, (.1, .04, .3), (.18 * a, -.16, .5), red, hb, rot=(.3, .7 * a, 0))
    heart = empty('Monster heart', c, (0, -.36, .34), g['Torso'])
    goldbox(c, heart, .34)
    for o in (hb, *hb.children_recursive, *g['Torso'].children_recursive): pass
    # ---- Pip
    p = cast['Pip']; c = p['Root'].users_collection[0]
    cyl('Pip hat', c, .21, .42, (0, 0, .5), color('Pip hat red', 'D62828'), p['Head'], r2=.03); cyl('Pip hat brim', c, .235, .07, (0, 0, .33), color('Pip fur', 'FFFFFF'), p['Head'])
    sphere('Pip hat bell', c, .06, (0, 0, .73), color('Elf bell', 'F4D35E', metal=.6), p['Head'], segs=8)
    box('Pip visor', c, (.36, .04, .07), (0, -.2, .315), emit_mat('Pip visor glow', rig.srgb('FF8A1F'), 3), p['Head'])
    for sx in (-1, 1): V.cone('Pip ear', c, .05, .005, .16, (0, 0, 0), bpy.data.materials['Pip_Skin']).name = 'Pip ear %d' % sx
    for sx in (-1, 1): o = bpy.data.objects['Pip ear %d' % sx]; o.parent = p['Head']; o.location = (.25 * sx, .02, .22); o.rotation_euler = (0, math.radians(75) * sx, 0)
    box('Pip belt', c, (.62, .32, .08), (0, 0, .1), color('Pip belt', '1A1C20'), p['Torso']); box('Pip buckle', c, (.12, .03, .1), (0, -.165, .1), color('Elf bell', 'F4D35E', metal=.6), p['Torso'])
    # ---- Dean's paper crown
    d = cast['Dean']; c = d['Root'].users_collection[0]; pc = color('Paper crown', 'FFB703')
    cyl('Paper crown band', c, .225, .1, (0, 0, .42), pc, d['Head'], verts=24)
    for k in range(8): o = V.cone('Paper crown point', c, .07, .004, .13, (.2 * math.cos(k * math.tau / 8), .2 * math.sin(k * math.tau / 8), .52), pc); o.parent = d['Head']
    for n, x in cast.items(): V.mark_actor(x, n)
    return cast


def goldbox(c, parent, s):
    """the gold fruitcake box, centred on its parent"""
    g = emit_mat('Fruitcake gold', rig.srgb('FFB81C'), 1.5); r = color('Fruitcake ribbon', 'D62828')
    out = [box('Gold box', c, (s, s, s * .9), (0, 0, 0), g, parent), box('Gold box band', c, (s * .18, s + .015, s * .9 + .015), (0, 0, 0), r, parent), box('Gold box band', c, (s + .015, s * .18, s * .9 + .015), (0, 0, 0), r, parent)]
    for a in (-1, 1): out.append(rig.torus('Gold box bow', c, s * .16, s * .05, (s * .17 * a, 0, s * .56), r, parent, rot=(math.pi / 2, 0, 0)))
    for o in out: o['noclip'] = True
    return out


# ------------------------------------------------------------------ blocking
WRAP = dict(Torso=(0, 0, 0), ArmR=(0, 0, 0), ArmL=(0, 0, 0), LegR=(0, 0, 0), LegL=(0, 0, 0))
K_BAIT = (3.45, .05)                    # KC taunts from behind the column
MFIGHT = 61.                            # monster yaw toward the column
DUNK = (5.75, 2.0)


def blocking():
    S = []
    L = lambda p: (p[0], p[1], 0)
    st = lambda p, q=None, yaw=None, **k: dict(kind=k.pop('kind', 'stand'), p0=L(p), yaw=yaw if yaw is not None else (face(p, q) if q else 0), **k)
    go = lambda kind, p, q, **k: dict(kind=kind, p0=L(p), p1=L(q), **k)
    # ---- L01 hook (flash-forward): the monster dangles boxed Mir and Michael, KC slides under a ribbon swipe
    a, b, d = 76, 112, HOOK
    mon = lambda **k: dict(dict(kind='stand', p0=L(M0), yaw=0, pose=dict(ArmR=(-62, -42, 0), ArmL=(-62, 42, 0))), **k)
    hang = lambda p, z, yaw: dict(kind='stand', p0=L(p), yaw=yaw, z=z, pose=dict(WRAP))
    H_MIR, H_MIKE = (-2.8, 1.0), (.95, .9); K1 = (-2.4, -.95)
    way = (4.3, -1.6)
    S.append((1, a, 'lounge', dict(Monster=mon(), Mir=hang(H_MIR, .95, 12), Michael=hang(H_MIKE, 1.3, -12), KC=go('sitslide', (.5, -1.0), K1, yaw=20), Wayne=dict(kind='duck', p0=L(way), yaw=face(way, M0), at=8))))
    S.append((a, b, 'lounge', dict(Monster=mon(yaw1=-18), Mir=hang(H_MIR, .95, 12), Michael=hang(H_MIKE, 1.3, -12), KC=dict(kind='duck', p0=L(K1), yaw=25, at=6, up=40), Wayne=st(way, M0))))
    S.append((b, d, 'lounge', dict(Monster=mon(yaw=-18, yaw1=10), Mir=hang(H_MIR, .95, 12), Michael=hang(H_MIKE, 1.3, -12), KC=go('sprint', K1, (-4.2, -3.8)), Wayne=st(way, M0))))
    # ---- the calm lounge
    KC0, MIK0, WAY0, MIR0 = (2.2, -2.1), (1.3, -.3), (-.4, -.9), (-2.7, 1.5)
    terry = lambda **k: dict(dict(kind='sit', p0=L((COUCH[0] + .06, COUCH[1])), yaw=62, ground=.46), **k)
    MR0, MR1 = (.9, -3.45), (4.9, -4.3)
    scan = dict(ArmR=(-72, 10, 0), ArmL=(-50, 25, 0))
    base = lambda q: dict(KC=st(KC0, q), Michael=st(MIK0, q), Wayne=st(WAY0, q), Terry=terry())
    m = base(MR0); m.update(KC=st(KC0, MR0, pose=dict(ArmR=(-28, 12, 0))), MrM=st(MR0, None, yaw=8, pose=dict(ArmL=(-72, -18, 0))), Mir=st(MIR0, None, yaw=12, kind='crouch', pose=scan))
    S.append((at('L02'), at('L02', .62), 'lounge', m))
    m = base(MR1); m.update(KC=st(KC0, None, yaw=24), MrM=go('walk', MR0, MR1), Mir=st(MIR0, None, yaw=12, kind='crouch', pose=dict(ArmR=(-64, 24, 0), ArmL=(-64, -24, 0))))
    S.append((at('L02', .62), nxt('L02'), 'lounge', m))
    kick = at('L03', .42)
    m = base(COUCH); m.update(Mir=st(MIR0, None, yaw=-20, pose=dict(ArmR=(-30, 20, 0), ArmL=(-30, -20, 0))))
    S.append((at('L03'), kick, 'lounge', m))
    m = base(COUCH); m.update(Mir=st(MIR0, None, yaw=-20, pose=dict(ArmR=(-30, 20, 0), ArmL=(-30, -20, 0))), Terry=terry(pose=dict(LegR=(-100, 4, 0))), Wayne=st(WAY0, COUCH, pose=dict(ArmR=(-95, 25, 0))))
    shrug = at('L03', .68); S.append((kick, shrug, 'lounge', m))
    m = dict(m, Mir=st(MIR0, None, yaw=14, pose=dict(ArmR=(-98, -34, 0), ArmL=(-98, 34, 0), Torso=(-8, 0, 0))), Terry=terry(pose=dict(ArmR=(-60, -20, 0))))
    S.append((shrug, nxt('L03'), 'lounge', m))
    CAM = (-.1, -6.)
    m = base(WAY0); m.update(Wayne=st(WAY0, None, yaw=5, pose=dict(ArmR=(-108, 14, 0), ArmL=(-20, 12, 0))), Mir=st(MIR0, WAY0))
    S.append((at('L04'), nxt('L04'), 'lounge', m))
    TIP = (-3.7, 2.2)
    m = base(MIR0); m.update(Michael=st(MIK0, MIR0, yaw1=face(MIK0, MIR0), pose=dict(ArmR=(-92, -20, 0))), Mir=go('walk', MIR0, TIP, yaw=-60))
    S.append((at('L04b'), at('L04b', .45), 'lounge', m))
    m = base(TIP); m.update(Michael=st(MIK0, TIP, pose=dict(ArmR=(-92, -10, 0), ArmL=(-40, 20, 0))), Mir=st(TIP, None, yaw=-60, yaw1=25, pose=dict(ArmR=(-50, -38, 0), ArmL=(-50, 38, 0), LegL=(-38, 0, 0), Torso=(8, 0, 0))))
    S.append((at('L04b', .45), nxt('L04b'), 'lounge', m))
    MIR1 = (-2.6, .9)
    m = base(MIR1); m.update(Mir=go('walk', TIP, MIR1))
    S.append((at('L05'), at('L05', .2), 'lounge', m))
    m = base(MIR1); m.update(Mir=st(MIR1, None, yaw=14, pose=dict(ArmR=(-138, -30, 0), ArmL=(-35, 20, 0))))
    S.append((at('L05', .2), CHIME, 'lounge', m))
    gaze = lambda: dict(KC=st(KC0, M0), Michael=st(MIK0, M0), Wayne=st(WAY0, M0, pose=dict(ArmR=(-95, -10, 0))), Mir=st(MIR1, M0), Terry=terry())
    GB = (-3.0, -2.7)
    S.append((CHIME, at('L05b'), 'lounge', dict(KC=st(KC0, GB), Michael=st(MIK0, GB), Wayne=st(WAY0, GB, pose=dict(ArmR=(-95, -10, 0))), Mir=st(MIR1, GB), Terry=terry())))
    S.append((at('L05b'), RISE, 'lounge', dict(gaze(), Monster=dict(kind='stand', p0=L(M0), yaw=0))))
    KC1, MIK1, WAY1, MIR2 = (3.3, -2.6), (.2, -1.0), (-.9, -2.2), (-3.2, .3)
    S.append((RISE, nxt('L05b'), 'lounge', dict(Monster=dict(kind='land', p0=L(M0), yaw=0, h=1.3, pose=dict(ArmR=(-120, -40, 0), ArmL=(-120, 40, 0))), KC=go('stagger', KC0, KC1, yaw=face(KC1, M0)),
              Michael=go('stagger', MIK0, MIK1, yaw=face(MIK1, M0)), Wayne=go('stagger', WAY0, WAY1, yaw=face(WAY1, M0)), Mir=go('stagger', MIR1, MIR2, yaw=35), Terry=terry())))
    # ---- L06: Mir is yanked and boxed; Michael runs in to pull
    boxed = lambda p, yaw: dict(kind='stand', p0=L(p), yaw=yaw, pose=dict(WRAP))
    reach = lambda **k: mon(pose=dict(ArmR=(-98, -14, 0), ArmL=(-120, 40, 0)), yaw=-10, **k)
    PULL = (-2.75, .25)
    S.append((at('L06'), SNAP_MIR, 'lounge', dict(Monster=reach(), Mir=go('stagger', MIR2, BOX_MIR, yaw=10), Michael=go('sprint', MIK1, PULL), KC=st(KC1, M0), Wayne=st(WAY1, M0), Terry=terry())))
    tug = dict(ArmR=(-88, 4, 0), ArmL=(-88, -4, 0), Torso=(-14, 0, 0))
    S.append((SNAP_MIR, nxt('L06'), 'lounge', dict(Monster=reach(), Mir=boxed(BOX_MIR, 10), Michael=st(PULL, BOX_MIR, pose=tug), KC=st(KC1, M0), Wayne=st(WAY1, M0), Terry=terry())))
    grab = at('L06b', .42)
    both = lambda: mon(pose=dict(ArmR=(-98, -14, 0), ArmL=(-96, 14, 0)), yaw=-10)
    S.append((at('L06b'), grab, 'lounge', dict(Monster=both(), Mir=boxed(BOX_MIR, 10), Michael=st(PULL, None, yaw=-25, pose=dict(ArmR=(-58, -26, 0), ArmL=(-62, 30, 0))), KC=st(KC1, M0), Wayne=st(WAY1, M0), Terry=terry())))
    S.append((grab, SNAP_MIKE, 'lounge', dict(Monster=both(), Mir=boxed(BOX_MIR, 10), Michael=go('stagger', PULL, BOX_MIKE, yaw=-8), KC=st(KC1, M0), Wayne=st(WAY1, M0), Terry=terry())))
    S.append((SNAP_MIKE, nxt('L06b'), 'lounge', dict(Monster=both(), Mir=boxed(BOX_MIR, 28), Michael=boxed(BOX_MIKE, -22), KC=st(KC1, M0), Wayne=st(WAY1, M0), Terry=terry())))
    # ---- L07: Terry strolls out under / over the ribbons
    T0, T1 = (-4.1, -2.9), (-.4, -3.5)
    S.append((at('L07'), nxt('L07'), 'lounge', dict(Monster=mon(yaw=-8, pose=dict(ArmR=(-98, -14, 0), ArmL=(-96, 14, 0))), Mir=boxed(BOX_MIR, 10), Michael=boxed(BOX_MIKE, -5), Terry=go('walk', T0, T1),
                                                   KC=st((4.0, -3.4), T1), Wayne=st((2.9, -1.9), M0))))
    # ---- L08 hallway: KC and Wayne sprint at the lens, the doors wrap themselves behind them
    h = lambda x, y: (HX + x, y)
    KH, WH = h(1.2, 1.5), h(-.45, 2.8)
    S.append((at('L08'), nxt('L08'), 'hall', dict(KC=go('sprint', h(1.1, 15.5), KH), Wayne=go('sprint', h(-.95, 16.6), WH))))
    S.append((at('L08b') - 8, at('L08b'), 'hall', dict(Pip=dict(kind='stand', p0=L(BOXM), yaw=58, pose=dict(ArmL=(-88, 8, 0), ArmR=(-18, -14, 0))))))
    S.append((at('L08b'), nxt('L08b'), 'hall', dict(Pip=dict(kind='stand', p0=L(BOXM), yaw=58, pose=dict(ArmL=(-88, 8, 0), ArmR=(-18, -14, 0))), KC=st(KH, BOXM), Wayne=st(WH, BOXM))))
    # ---- L09 phone call: Dean at Christmas dinner, then KC running with his phone until a ribbon takes it
    d0, d1 = (DX + .9, .6), (DX + .9, .6)
    phone_ear = dict(ArmR=(-90, 0, 40))
    n9 = nxt('L09') - at('L09'); c1, c2 = at('L09') + round(n9 / 3), at('L09') + round(2 * n9 / 3)
    S.append((at('L09'), c1, 'dining', dict(Dean=st(d0, (DX + .6, -4), pose=dict(phone_ear, ArmL=(-25, 20, 0))))))
    S.append((c1, c2, 'dining', dict(Dean=st(d1, (DX + .5, -4), pose=dict(phone_ear, ArmL=(-32, 30, 0))))))
    S.append((c2, nxt('L09'), 'hall', dict(KC=go('run', h(.3, 4.6), h(.2, 1.0), pose=dict(ArmR=(-98, 8, 0))), Wayne=go('run', h(-1.1, 6.0), h(-1.1, 2.4)))))
    # ---- L10 lounge: only Mir's eyes are showing
    WAY3 = (5.9, -4.8)
    loom = lambda **k: mon(yaw=-6, **k)
    S.append((at('L10'), nxt('L10'), 'lounge', dict(Monster=loom(pose=dict(ArmR=(-80, -20, 0), ArmL=(-80, 20, 0))), Mir=boxed(BOX_MIR, 12), Michael=boxed(BOX_MIKE, -6), KC=go('sprint', (5.6, -2.9), (2.2, -1.5)), Wayne=st(WAY3, M0))))
    # ---- L10b: bait the arms around the column
    turn, lash = at('L10b', .32), at('L10b', .75)
    S.append((at('L10b'), turn, 'lounge', dict(Monster=mon(yaw=-6, yaw1=40, pose=dict(ArmR=(-125, -10, 0), ArmL=(-125, 10, 0))), Mir=boxed(BOX_MIR, 12), Michael=boxed(BOX_MIKE, -6),
                                               KC=go('sprint', (2.2, -1.5), K_BAIT), Wayne=st(WAY3, K_BAIT))))
    S.append((turn, nxt('L10b'), 'lounge', dict(Monster=mon(yaw=40, yaw1=MFIGHT, pose=dict(ArmR=(-88, 4, 0), ArmL=(-88, -4, 0))), Mir=boxed(BOX_MIR, 30), Michael=boxed(BOX_MIKE, 20),
                                                KC=dict(kind='duck', p0=L(K_BAIT), yaw=face(K_BAIT, (1.4, -3.)), at=lash - turn, up=KNOT - turn + 6), Wayne=dict(kind='duck', p0=L(WAY3), yaw=face(WAY3, M0), at=lash - turn - 2, up=KNOT - turn + 10))))
    # ---- L11: up the arm, rip, leap, dunk (KC's root path is re-keyed in kc_stunt)
    go0, land = at('L11', .05), SLAM + 2
    stuck = lambda **k: mon(yaw=MFIGHT, pose=dict(ArmR=(-88, 4, 0), ArmL=(-88, -4, 0)), **k)
    watch = lambda: dict(Mir=boxed(BOX_MIR, 28), Michael=boxed(BOX_MIKE, 18), Wayne=st(WAY3, M0, pose=dict(ArmR=(-160, -20, 0), ArmL=(-150, 20, 0))))
    S.append((at('L11'), go0, 'lounge', dict(watch(), Monster=stuck(), KC=st(K_BAIT, None, yaw=face(K_BAIT, (0, 1.4))))))
    S.append((go0, RIP - 3, 'lounge', dict(watch(), Monster=stuck(), KC=go('sprint', K_BAIT, (-.3, 1.5)))))
    S.append((RIP - 3, RIP + 5, 'lounge', dict(watch(), Monster=stuck(), KC=dict(kind='stand', p0=L((.1, 2.3)), yaw=200, z=1.2, pose=dict(ArmR=(-82, 10, 0), ArmL=(-82, -10, 0), Torso=(-18, 0, 0), LegR=(-70, 0, 0), LegL=(-48, 0, 0), Head=(-10, 0, 0))))))
    S.append((RIP + 5, SLAM, 'lounge', dict(watch(), Monster=mon(yaw=MFIGHT, pose=dict(ArmR=(-88, 4, 0), ArmL=(-88, -4, 0), Torso=(16, 0, 0))), KC=dict(kind='leap', p0=L((.1, 2.3)), p1=L(DUNK), yaw=70, h=1., pose=dict(ArmR=(-15, -48, 0), ArmL=(-172, 12, 0))))))
    S.append((SLAM, BURST, 'lounge', dict(watch(), Monster=mon(yaw=MFIGHT, pose=dict(ArmR=(-88, 4, 0), ArmL=(-88, -4, 0), Torso=(-20, 0, 0))), KC=dict(kind='stand', p0=L(DUNK), yaw=-20, pose=dict(ArmR=(30, -22, 0), ArmL=(-55, 66, 0), Torso=(10, 0, 8))))))
    free = lambda p, yaw: dict(kind='sit', p0=L(p), yaw=yaw)
    F_MIR, F_MIKE = (-3.9, 1.4), (-2.4, .6)
    pop = lambda p, yaw: dict(kind='land', p0=L(p), yaw=yaw, h=.9, pose=dict(ArmR=(-165, -24, 0), ArmL=(-165, 24, 0)))
    S.append((BURST, nxt('L11'), 'lounge', dict(Mir=pop(F_MIR, 25), Michael=pop(F_MIKE, 0), Wayne=dict(kind='duck', p0=L(WAY3), yaw=face(WAY3, M0), at=1, up=16), KC=dict(kind='stand', p0=L(DUNK), yaw=-20, yaw1=0, pose=dict(ArmR=(-70, 0, -20), ArmL=(-30, 12, 0))))))
    # ---- L12: paper snows down; Wayne's cookie
    KC4, KC5, WAY4 = (3.9, -.9), (2.4, -1.7), (4.7, -3.7)
    S.append((at('L12'), at('L12', .5), 'lounge', dict(KC=go('walk', KC4, KC5), Mir=free(F_MIR, 35), Michael=free(F_MIKE, 35), Wayne=st(WAY4, None, yaw=-18, pose=dict(ArmR=(-62, -44, 0))))))
    S.append((at('L12', .5), nxt('L12'), 'lounge', dict(KC=st(KC5, WAY4, pose=dict(ArmR=(-92, -14, 0))), Mir=free(F_MIR, 35), Michael=free(F_MIKE, 35), Wayne=st(WAY4, None, yaw=-18, pose=dict(ArmR=(-62, -44, 0))))))
    # ---- L12b: Mr. M's present
    MR2, MR3 = (5.0, -3.5), (2.4, -2.9)
    MIR5, MIK5 = (-1.4, .3), (1.3, -.1)
    hold = dict(ArmR=(-76, 20, 0), ArmL=(-76, -20, 0))
    KC6, WAY5 = (.3, -1.5), (4.2, -.9)
    S.append((at('L12b'), at('L12b', .3), 'lounge', dict(MrM=go('walk', MR2, MR3, pose=hold), KC=st(KC6, MR3), Wayne=st(WAY5, MR3, pose=dict(ArmR=(-60, 24, 0))), Mir=st(MIR5, MR3), Michael=st(MIK5, MR3))))
    S.append((at('L12b', .3), END - 3, 'lounge', dict(MrM=st(MR3, None, yaw=-14, pose=hold), KC=st(KC6, MR3), Wayne=st(WAY5, MR3, pose=dict(ArmR=(-60, 24, 0))), Mir=st(MIR5, MR3), Michael=st(MIK5, MR3))))
    return S


SHOTS = {
    'L01': [(WIDE, 'Monster', None, dict(fixed=((-.85, -4.9, 1.3), (-1.0, 2.6, 2.1), 24))), (TRACK, 'KC', None), (ECU, 'Mir', None, dict(fixed=((-2.1, -1.7, 2.75), (-2.66, 1.15, 2.2), 30))),
            (WIDE, 'Monster', None, dict(fixed=((-.95, -2.4, .95), (-1.0, 3.0, 2.95), 22))), (TRACK, 'Michael', None)],
    'L02': [(TRACK, 'MrM', None), (WIDE, 'Mir', None, dict(fixed=((-1.5, -1.5, 1.5), (-2.7, 1.3, .85), 30))), (TRACK, 'KC', None, dict(fixed=((.55, -6.7, 1.6), (2.35, -2.65, 1.15), 25)))],
    'L03': [(ECU, 'Terry', None), (WIDE, 'Terry', None, dict(fixed=((-3.0, -5.1, .95), (-3.95, -1.1, 1.0), 21)))],
    'L04': [(ECU, 'Wayne', None), (TRACK, 'Wayne', None)],
    'L04b': [(ECU, 'Michael', None), (TRACK, 'Mir', None)],
    'L05': [(ECU, 'Mir', None), (TRACK, 'Mir', None), (WIDE, 'Mir', None, dict(fixed=((-2.65, -5.3, .7), (-2.72, .9, 1.2), 29)))],
    'L05b': [(TRACK, 'Monster', None, dict(fixed=((1.1, -4.6, .8), (-1.0, 3.2, 2.3), 24))), (ECU, 'Wayne', None)],
    'L06': [(WIDE, 'Mir', None, dict(fixed=((-4.4, -2.9, 1.5), (-3.2, 2.3, 1.65), 23))), (ECU, 'Mir', None)],
    'L06b': [(TRACK, 'Michael', None), (WIDE, 'Michael', None, dict(fixed=((-3.3, -3.2, 1.55), (-3.15, 1.3, 1.35), 26)))],
    'L07': [(TRACK, 'Terry', None), (WIDE, 'Terry', None, dict(fixed=((1.2, -6.4, 1.5), (-2.6, -1.4, 1.2), 25)))],
    'L08': [(TRACK, 'Wayne', None, dict(set='hall')), (WIDE, 'KC', None, dict(set='hall', fixed=((HX + .6, -2.3, 1.35), (HX + .45, 4.5, 1.25), 28)))],
    'L08b': [(TRACK, 'Pip', None, dict(set='hall', fixed=((HX + 1.0, -1.75, 1.6), (HX - 1.0, 1.1, 1.35), 23))), (ECU, 'Pip', None, dict(set='hall', fixed=((HX - .35, -1.05, 1.75), (HX - 1.93, .6, 1.5), 40))), (TRACK, 'Pip', None, dict(set='hall', fixed=((HX + .3, -1.1, 1.6), (HX - 1.85, .62, 1.2), 30)))],
    'L09': [(WIDE, 'Dean', None, dict(set='dining', fixed=((DX + 2.7, -2.2, 1.9), (DX + .6, 1.0, 1.25), 28))), (ECU, 'Dean', None, dict(set='dining', fixed=((DX + 2.35, -.8, 1.95), (DX + .95, .52, 1.46), 34))), (TRACK, 'KC', None, dict(set='hall'))],
    'L10': [(ECU, 'Mir', None), (WIDE, 'Michael', None, dict(fixed=((-2.0, -2.6, 1.6), (-2.75, 1.0, 1.35), 30)))],
    'L10b': [(TRACK, 'KC', None), (WIDE, 'Monster', None, dict(fixed=((5.5, -3.3, 1.35), (1.1, 1.9, 1.95), 23)))],
    'L11': [(TRACK, 'KC', None, dict(fixed=((1.95, 4.5, 2.2), (1.72, .7, 2.4), 20))), (WIDE, 'Monster', None, dict(fixed=((2.5, -2.3, 2.0), (-.2, 2.7, 2.4), 24))), (TRACK, 'KC', None, dict(fixed=((3.6, -1.6, 1.3), (3.75, 2.2, 2.45), 22))), (WIDE, 'KC', None, dict(fixed=((4.55, -1.05, 1.5), (5.9, 2.0, 1.75), 22))),
            (TRACK, 'Michael', None, dict(fixed=((-1.6, -4.1, 1.15), (-1.55, 2.6, 2.1), 20)))],
    'L12': [(WIDE, 'KC', None, dict(fixed=((1.9, -4.7, 1.45), (3.15, -.9, 1.3), 25))), (TRACK, 'Wayne', None)],
    'L12b': [(WIDE, 'MrM', None, dict(fixed=((.7, -5.9, 1.4), (2.8, -3.8, 1.4), 24))), (ECU, 'KC', None, dict(fixed=((1.5, -2.45, 1.7), (.3, -1.5, 1.42), 32))), (TRACK, 'MrM', None, dict(fixed=((1.9, -6.8, 1.15), (1.85, -1.5, 1.5), 21)))],
}
SPLIT = {'L03': (at('L03', .42) - 5,), 'L05b': (RISE + 17,), 'L11': (RIP - 23, RIP + 17, SLAM - 5, SLAM + 7)}  # cuts on the action: run / rip / leap / dunk / burst
STUNT = ('L01', 'L05b', 'L06', 'L06b', 'L08', 'L10b', 'L11')
SETS = {'lounge': dict(kind='interior', area=(-6.5, 6.5, -6.5, 5.0, 0)), 'hall': dict(kind='interior', area=(HX - 2.5, HX + 2.5, -7, 20, 0)), 'dining': dict(kind='interior', area=(DX - 5.5, DX + 5.5, -4.5, 3.8, 0))}


# ------------------------------------------------------------------ custom motion
def root_keys(act, f0, f1, fn):
    """re-key an actor's root every frame: fn(f, loc, rot) -> (loc, rot)"""
    R = act['Root']
    vals = [(f, Vector(A.cur(R, 'location', f)), Vector(A.cur(R, 'rotation_euler', f))) for f in range(f0, f1)]
    for f, l, r in vals:
        l, r = fn(f, l, r); A.key(R, 'location', f, l, 'LINEAR'); A.key(R, 'rotation_euler', f, r, 'LINEAR')


def wrapped_hops(cast):
    """boxed kids hop and wobble inside their boxes; in the hook they swing on the ribbons"""
    for n, ph, wins in (('Mir', 0., [(SNAP_MIR, at('L08')), (at('L10'), BURST)]), ('Michael', 1.7, [(SNAP_MIKE, at('L08')), (at('L10'), BURST)])):
        for a, b in wins:
            def hop(f, l, r, a=a, ph=ph):
                k = min(1., (f - a) / 8.); u = f * .36 + ph
                return Vector((l.x, l.y, l.z + .09 * k * abs(math.sin(u)))), Vector((r.x, math.radians(5) * k * math.sin(u), r.z))
            root_keys(cast[n], a, b, hop)
        def swing(f, l, r, ph=ph):
            u = f * .13 + ph
            return Vector((l.x + .16 * math.sin(u), l.y + .06 * math.cos(u), l.z + .12 * math.sin(u * 1.7))), Vector((math.radians(5) * math.sin(u + 1), math.radians(13) * math.sin(u), r.z + math.radians(10) * math.sin(u * .7)))
        root_keys(cast[n], 1, HOOK, swing)
    def yank(f, l, r):  # Mir is dragged off his feet
        u = (f - at('L06')) / max(1, SNAP_MIR - at('L06')); return Vector((l.x, l.y, l.z + .55 * math.sin(math.pi * u))), Vector((r.x - math.radians(35) * math.sin(math.pi * u), r.y, r.z))
    root_keys(cast['Mir'], at('L06'), SNAP_MIR, yank)


def pip_pop(cast):
    a, b = at('L08b') - 11, nxt('L08b')
    def pop(f, l, r):
        up = 1 + .35 * math.exp(-(f - a) / 4.) * math.sin((f - a) * .7) if f - a > 3 else (f - a) / 3.
        return Vector((l.x, l.y, max(.03, -.9 + 1.42 * up))), r
    root_keys(cast['Pip'], a + 3, b, pop)


def arm_path(scene, cast):
    """KC's run: floor -> the knot on the column -> up the stuck right ribbon -> the monster's right fist -> its chest"""
    scene.frame_set(RIP); m = cast['Monster']; hand = m.hand('L').matrix_world.translation.copy(); print('HANDS', [tuple(round(v, 2) for v in m.hand(q).matrix_world.translation) for q in 'RL'], flush=True); to = m['Torso'].matrix_world
    ch = to @ Vector((0, -.78, .34)); return hand, ch


def kc_stunt(scene, cast):
    hand, ch = arm_path(scene, cast); go0 = at('L11', .05)
    pts = [(go0, Vector((K_BAIT[0], K_BAIT[1], .012))), (go0 + 6, Vector((2.75, -.5, .55))), (go0 + 10, Vector((1.3, .15, 1.5))),
           (RIP - 12, hand + Vector((.62, -.7, .42))), (RIP - 6, hand + Vector((.4, -1.0, .8))), (RIP - 1, Vector((ch.x, ch.y, ch.z - 1.05)))]
    def run(f, l, r):
        for (f0, p0), (f1, p1) in zip(pts, pts[1:]):
            if f <= f1: u = max(0., (f - f0) / (f1 - f0)); p = p0.lerp(p1, u); d = p1 - p0; break
        else: p, d = pts[-1][1], pts[-1][1] - pts[-2][1]
        yaw = math.radians(face(p, (1.2, 4.2))) if f < RIP - 8 else math.radians(MFIGHT + 180)
        return p, Vector((math.radians(6), 0, yaw))
    root_keys(cast['KC'], at('L11'), RIP + 5, run)
    p0 = pts[-1][1]; p1 = Vector((DUNK[0], DUNK[1], .05)); n = SLAM - RIP - 5
    def leap(f, l, r):
        u = (f - RIP - 5) / n; p = p0.lerp(p1, u); p.z += 1.5 * math.sin(math.pi * min(1, u * 1.02)) * (1 - .25 * u)
        yaw = math.radians(MFIGHT + 180 - 261 * smooth(u * 2.6))  # he turns in the air to face the chute and the lens
        return p, Vector((math.radians(14 * math.sin(math.pi * u)), math.radians(-12 * math.sin(math.pi * u)), yaw))
    root_keys(cast['KC'], RIP + 5, SLAM, leap)


# ------------------------------------------------------------------ ribbons
class Ribbon:
    """flat satin ribbon: a NURBS curve whose control points are keyed from a path function"""
    def __init__(s, c, name, hexcol, width, n=14, actor='Monster'):
        cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.twist_mode = 'Z_UP'; cu.extrude = width / 2; cu.bevel_depth = .012; cu.bevel_resolution = 0; cu.resolution_u = 4
        sp = cu.splines.new('NURBS'); sp.points.add(n - 1); sp.order_u = 4; sp.use_endpoint_u = True
        s.o = bpy.data.objects.new(name, cu); c.objects.link(s.o); cu.materials.append(color('Ribbon satin ' + hexcol, hexcol, rough=.3)); s.sp = sp; s.n = n
        s.o['noclip'] = True; s.o['actor'] = actor
    def key(s, f, pts):
        for p, q in zip(s.sp.points, pts):
            p.co = (q.x, q.y, q.z, 1.); p.keyframe_insert('co', frame=f)
    def const(s, frames):  # window starts: no sweep across cuts
        pass


def line_pts(a, b, n, f, wave=.16, arch=0., ph=0.):
    d = b - a; side = Vector((-d.y, d.x, 0)); side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0)); out = []
    for i in range(n):
        u = i / (n - 1); e = math.sin(math.pi * u)
        out.append(a + d * u + side * (wave * e * math.sin(u * 9 - f * .55 + ph)) + Vector((0, 0, arch * e + wave * .8 * e * math.cos(u * 8 - f * .5 + ph))))
    return out


def ribbons(scene, cast, c):
    m = cast['Monster']; R = Ribbon(c, 'Ribbon arm R', 'E63946', .3); Lr = Ribbon(c, 'Ribbon arm L', 'FFD23F', .3); W = Ribbon(c, 'Ribbon whip', '2EC4B6', .26)
    pos = lambda o: o.matrix_world.translation.copy()
    top = lambda n: lambda f: pos(cast[n]['Root']) + Vector((0, 0, 1.75 if f >= HOOK and f < END - 3 else 1.9))
    chest = lambda n: lambda f: pos(cast[n]['Torso']) + Vector((0, 0, .3))
    def idle(side, sx):
        return lambda f: pos(m.hand(side)) + Vector((sx * (.9 + .3 * math.sin(f * .21)), -1.1, -.6 + .45 * math.sin(f * .27 + sx)))
    col = lambda f: Vector((COL[0], COL[1], 1.5))
    over = lambda f: Vector((K_BAIT[0] - .1, K_BAIT[1], 1.95))
    miss = lambda f: Vector((2.9, -.9, 1.5))
    lash, g6 = at('L10b', .42), at('L06b', .36)
    # schedule: (frame, target function); targets are blended between consecutive entries
    sR = [(1, top('Mir')), (HOOK - 1, top('Mir')), (HOOK, idle('R', -1)), (at('L06') - 5, idle('R', -1)), (at('L06') + 2, chest('Mir')), (SNAP_MIR, top('Mir')), (at('L10b') - 1, top('Mir')), (lash - 7, idle('R', -1)), (lash, miss), (lash + 5, miss), (KNOT - 2, col), (END, col)]
    sL = [(1, top('Michael')), (HOOK - 1, top('Michael')), (HOOK, idle('L', 1)), (g6 - 5, idle('L', 1)), (g6 + 2, chest('Michael')), (SNAP_MIKE, top('Michael')), (at('L10b') - 1, top('Michael')), (at('L10b', .5), idle('L', 1)), (at('L10b', .72), over), (at('L10b', .72) + 3, over), (KNOT, col), (END, col)]
    def target(sch, f):
        for (f0, a), (f1, b) in zip(sch, sch[1:]):
            if f0 <= f < f1: u = smooth((f - f0) / (f1 - f0)); return a(f).lerp(b(f), u)
        return sch[-1][1](f)
    win = [(1, HOOK), (RISE + 2, at('L08')), (at('L10'), BURST), LOOP]
    def knot_pts(a, n, f, ph):
        k = min(1., (f - KNOT + 2) / 3.); out = []; m_ = n - 8
        b = Vector((COL[0] - .3, COL[1] + (.1 if ph else -.1), 1.5 + .22 * ph)); d = b - a
        for i in range(m_): u = i / m_; out.append(a + d * u + Vector((0, 0, -.12 * math.sin(math.pi * u) + .02 * math.sin(f * 1.3 + i))))
        for i in range(8): t = math.pi + (1 if ph else -1) * i * .95; out.append(Vector((COL[0] + .4 * math.cos(t), COL[1] + .4 * math.sin(t), 1.5 + .22 * ph + .035 * i * (1 if i % 2 else -1))))
        return out
    frames = sorted({f for a, b in win for f in [*range(max(1, a), min(b, END)), min(b, END) - 1]})
    sweep1 = lambda f: math.sin(max(0., min(1., (f - 2) / 34.)) * math.pi)
    for f in frames:
        scene.frame_set(f); fe = f if f < END - 3 else 1
        for rb, sch, side, ph in ((R, sR, 'R', 0), (Lr, sL, 'L', 1)):
            a = pos(m.hand(side)); t = target(sch, fe)
            if KNOT - 2 <= fe < BURST + 1: pts = knot_pts(a, rb.n, fe, ph)
            else: pts = line_pts(a, t, rb.n, fe, wave=.1 if (t - a).length > 1.6 and fe < HOOK else .2, arch=.25, ph=ph * 2.)
            rb.key(f, pts)
        # whip: hook swipe over the sliding KC and the ducking KC; in L07 it misses Terry twice, then wraps the couch
        if f < HOOK or f >= END - 3 or at('L07') <= f < nxt('L07'):
            a = pos(m['Torso']) + Vector((-1.15, -.45, .25))
            if fe < HOOK:
                u = ((fe + 14) % 62) / 62.; ang = math.radians(-160 + 140 * smooth(u)); t = Vector((-.4 + 3.2 * math.cos(ang), .7 + 2.3 * math.sin(ang), 1.5))
            else:
                T = pos(cast['Terry']['Root']); u = (f - at('L07')) / (nxt('L07') - at('L07'))
                if u < .36: t = T + Vector((-1.2 + 5 * smooth((u - .1) / .24), -.2, 2.05))
                elif u < .6: t = T + Vector((3 - 6 * smooth((u - .4) / .18), -.2, .12))
                else: t = Vector((COUCH[0], COUCH[1], .9))
            W.key(f, line_pts(a, t, W.n, fe, wave=.22, arch=.3))
    V.show_window(R.o, win, END); V.show_window(Lr.o, win, END); V.show_window(W.o, [(1, HOOK), (at('L07'), nxt('L07')), LOOP], END)
    # ---- hallway: two ribbons chase down the corridor; one takes KC's phone
    H1 = Ribbon(c, 'Hall ribbon a', 'E63946', .34, 16, 'HallRibbon'); H2 = Ribbon(c, 'Hall ribbon b', 'FFD23F', .3, 16, 'HallRibbon')
    snatch = at('L09', .9); n9 = nxt('L09') - at('L09'); c2 = at('L09') + round(2 * n9 / 3)
    for f in [*range(at('L08'), nxt('L08b')), *range(c2, nxt('L09'))]:
        scene.frame_set(f); ky = pos(cast['KC']['Root']).y; hy = pos(cast['Wayne']['Root']).y
        lead = max(ky, hy) + 1.9 - .5 * math.sin(f * .2)
        ta = Vector((HX - 1.5 + .5 * math.sin(f * .17), lead, 2.4 + .3 * math.sin(f * .23))); tb = Vector((HX + 1.6 + .4 * math.sin(f * .19 + 1), lead + .8, 1.9 + .4 * math.sin(f * .21)))
        if f >= c2:
            ph = pos(cast['KC'].hand('R')); u = smooth((f - snatch + 10) / 9.); tb = tb.lerp(ph + Vector((0, 0, .05)), u)
            if f > snatch: tb = PHONE_AT[snatch].lerp(Vector((HX + .9, lead + 3.5, 2.6)), smooth((f - snatch) / 13.)) if snatch in PHONE_AT else tb
            PHONE_AT[f] = tb.copy()
        H1.key(f, line_pts(Vector((HX - 1.2, 20.5, 2.6)), ta, 16, f, wave=.4)); H2.key(f, line_pts(Vector((HX + 1.2, 20.5, 2.2)), tb, 16, f, wave=.35, ph=2))
    V.show_window(H1.o, [(at('L08'), nxt('L08b')), (c2, nxt('L09'))], END); V.show_window(H2.o, [(at('L08'), nxt('L08b')), (c2, nxt('L09'))], END)
    return [R.o, Lr.o, W.o]


PHONE_AT = {}


# ------------------------------------------------------------------ props and effects
def wrapbox(c, cast, n, i, snap):
    """the gift box a kid gets snapped into: closed box up to the neck, ribbon cross, bow on the head"""
    e = empty(n + ' wrap', c, (0, 0, .02), cast[n]['Root']); w = 1.42 if n != 'Wayne' else 1.6
    m = color('Wrap ' + n, ('3A86FF', 'D62828')[i]); r = color('Wrap ribbon ' + n, ('FFD23F', 'FFFFFF')[i])
    ps = [box(n + ' wrap box', c, (w, .92, 1.2), (0, 0, .6), m, e), box(n + ' wrap band', c, (.2, .94, 1.215), (0, 0, .6), r, e), box(n + ' wrap band', c, (w + .02, .94, .2), (0, 0, .62), r, e), box(n + ' wrap lid', c, (w + .08, 1.0, .12), (0, 0, 1.16), m, e)]
    for k in range(5):
        for s in (-1, 1): ps.append(sphere(n + ' wrap dot', c, .06, (s * (.28 + .17 * (k % 2) + .1 * (k // 2)), -.46, .2 + .2 * k), r, e, scale=(1, .2, 1), segs=8))
    h = empty(n + ' head bow', c, (0, 0, .44), cast[n]['Head'])
    for s in (-1, 1): ps.append(rig.torus(n + ' bow loop', c, .12, .045, (.14 * s, 0, .08), r, h, rot=(math.pi / 2, 0, 0)))
    ps.append(sphere(n + ' bow knot', c, .07, (0, 0, .06), r, h, segs=8))
    for o in (e, h, *ps): o['actor'] = n
    win = [(1, HOOK), (snap - 1, BURST), LOOP]
    V.show_window(e, win, END); V.show_window(h, win, END)
    for f, s, md in ((1, 1, 'CONSTANT'), (snap - 1, .3, 'LINEAR'), (snap + 1, 1.12, 'BEZIER'), (snap + 4, .97, 'BEZIER'), (snap + 7, 1, 'CONSTANT')): A.key(e, 'scale', f, (s,) * 3, md); A.key(h, 'scale', f, (s,) * 3, md)
    return e


def loose_gifts(c):
    """presents that rattle at the chime, then fly together into the monster"""
    rnd = random.Random(39); slots = [(-.5, 0, .4), (.5, 0, .4), (0, 0, 1.6), (0, 0, 2.3), (-1.3, 0, 2.6), (1.3, 0, 2.6), (0, 0, 3.4), (-.5, 0, .9), (.5, 0, .9), (-1.3, -.2, 1.9), (1.3, -.2, 1.9), (0, .3, 2.0)]
    spots = [(-2.6, 4.6), (-1.7, 5.0), (-.8, 4.7), (.1, 5.1), (.9, 4.6), (-1.2, 4.0), (-.2, 3.9), (1.8, 5.0), (3.4, 3.7), (4.0, 3.3), (-4.6, 4.6), (-3.6, 5.1)]
    for i, (sl, sp) in enumerate(zip(slots, spots)):
        s = rnd.uniform(.45, .75); e = empty('Loose gift %d' % i, c, (sp[0], sp[1], s * .42)); gift(c, 'Loose gift box', (s, s * .92, s * .84), (0, 0, 0), i, e)
        for o in [e, *e.children_recursive]: o['noclip'] = True
        p0 = Vector((sp[0], sp[1], s * .42)); p1 = Vector((M0[0] + sl[0], M0[1] + sl[1], sl[2])); f0 = RISE - 11 + i % 4
        A.key(e, 'location', 1, p0, 'CONSTANT'); A.key(e, 'rotation_euler', 1, (0, 0, rnd.uniform(-.5, .5)), 'CONSTANT')
        for f in range(CHIME - 2, f0): A.key(e, 'location', f, p0 + Vector((0, 0, .05 * abs(math.sin(f * 1.9 + i)))), 'LINEAR'); A.key(e, 'rotation_euler', f, (0, .09 * math.sin(f * 2.1 + i), .12 * math.sin(f * 1.7 + i)), 'LINEAR')
        for k in range(0, RISE + 2 - f0): u = k / (RISE + 1 - f0); A.key(e, 'location', f0 + k, p0.lerp(p1, smooth(u)) + Vector((0, -.6 * math.sin(math.pi * u), 1.0 * math.sin(math.pi * u))), 'LINEAR'); A.key(e, 'rotation_euler', f0 + k, (u * 6, u * 4, u * 5), 'LINEAR')
        V.show_window(e, [(HOOK, RISE + 2)], END)


def aftermath(c):
    """the monster bursts: boxes tumble out, paper explodes, then snows; at the end every loose present turns to look at Mr. M"""
    rnd = random.Random(139); look = at('L12b', .86); eyeM = emit_mat('Gift eye glow', rig.srgb('FF7A00'), 3.5); pup = color('Gift pupil', '120A14')
    spots = [(-5.4, 3.6), (-1.2, 2.4), (.5, 3.4), (1.2, 1.6), (-.2, 1.1), (3.9, 2.9), (-5.9, .9), (4.4, .6), (.4, -5.2), (-2.6, -2.9), (-3.6, 4.4), (2.4, 3.3), (-.75, -2.75), (.75, -4.0), (3.4, -2.1)]
    for i, sp in enumerate(spots):
        s = rnd.uniform(.45, .7); e = empty('Burst gift %d' % i, c, (0, 0, 0)); gift(c, 'Burst gift box', (s, s * .92, s * .84), (0, 0, 0), i, e)
        ey = empty('Burst gift eyes %d' % i, c, (0, 0, 0), e)
        for sx in (-1, 1): box('Gift eye', c, (s * .3, .03, s * .17), (s * .22 * sx, -s * .48, s * .1), eyeM, ey, rot=(0, .38 * sx, 0)); box('Gift pupil', c, (s * .07, .03, s * .12), (s * .17 * sx, -s * .5, s * .09), pup, ey); box('Gift brow', c, (s * .36, .04, s * .06), (s * .22 * sx, -s * .49, s * .23), pup, ey, rot=(0, .45 * sx, 0))
        for o in [e, *e.children_recursive]: o['noclip'] = True
        p0 = Vector((M0[0] + rnd.uniform(-.8, .8), M0[1], rnd.uniform(.8, 3.2))); p1 = Vector((sp[0], sp[1], s * .42)); yaw = rnd.uniform(-2.5, 2.5)
        n = 22 + i % 4
        for k in range(0, n + 1, 2):
            u = k / n; A.key(e, 'location', BURST + k, p0.lerp(p1, u) + Vector((0, 0, 1.6 * math.sin(math.pi * u) * (1 - .3 * u))), 'LINEAR'); A.key(e, 'rotation_euler', BURST + k, ((1 - u) * 7, (1 - u) * 5, yaw + (1 - u) * 3), 'LINEAR')
        A.key(e, 'location', BURST + n, p1, 'CONSTANT'); A.key(e, 'rotation_euler', BURST + n, (0, 0, yaw), 'CONSTANT')
        to = math.radians(face(sp, (1.9, -6.8))); to = yaw + (to - yaw + math.pi) % math.tau - math.pi
        for k, u, z in ((0, 0, 0), (3, .4, .16), (6, .9, .05), (8, 1, 0)): A.key(e, 'rotation_euler', look + k, (0, 0, yaw + (to - yaw) * u), 'LINEAR'); A.key(e, 'location', look + k, p1 + Vector((0, 0, z)), 'LINEAR')
        V.show_window(e, [(BURST, END - 3)], END); V.show_window(ey, [(look + 4, END - 3)], END)
    for i in range(64):  # scraps of wrapping paper and ribbon on the floor while the monster is loose
        a = rnd.uniform(0, 6.28); o = box('Floor scrap', c, (rnd.uniform(.1, .3), rnd.uniform(.05, .16), .006), (rnd.uniform(-4.6, 4.6), rnd.uniform(-4.6, 2.2), .042 + .0004 * i), color('Scrap ' + BOWS[i % 6], BOWS[i % 6]), rot=(0, 0, a), bevel=0)
        o['noclip'] = True; V.show_window(o, [(1, HOOK), (RISE + 2, at('L08')), (at('L10'), END + 1)], END)
    cols = [color('Paper ' + h, h) for h in ('D62828', 'FFD23F', '2A9D8F', '7B2CBF', 'FF7A00', '3A86FF', 'FFFFFF')]
    for i in range(70):  # explosion
        o = box('Paper burst', c, (rnd.uniform(.14, .34), rnd.uniform(.12, .26), .006), (0, 0, 0), cols[i % 7], bevel=0); o['noclip'] = True
        p0 = Vector((M0[0] + rnd.uniform(-.9, .9), M0[1] - .3, rnd.uniform(.5, 3.6))); v = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, .5), rnd.uniform(-.1, 1))).normalized() * rnd.uniform(3, 8.5); ax = [rnd.uniform(-9, 9) for _ in range(3)]
        for k in range(0, 25, 2):
            t = k / 30; q = p0 + v * t * (1 - .35 * t) + Vector((0, 0, -2.4 * t * t)); q.z = max(.03, q.z); q.x = max(-6.8, min(6.8, q.x)); q.y = min(5.7, q.y)
            A.key(o, 'location', BURST + k, q, 'LINEAR'); A.key(o, 'rotation_euler', BURST + k, [a * t for a in ax], 'LINEAR')
        V.show_window(o, [(BURST, BURST + 25)], END)
    for i in range(60):  # paper snow
        o = box('Paper snow', c, (rnd.uniform(.08, .17), rnd.uniform(.06, .13), .005), (0, 0, 0), cols[i % 7], bevel=0); o['noclip'] = True
        x, y, z, v = rnd.uniform(-5.5, 6), rnd.uniform(-4.5, 4.5), rnd.uniform(.2, 4.6), rnd.uniform(.02, .035); f = BURST + 6
        while f < END - 3:
            zz = z - v * (f - BURST)
            if zz < .03 and i % 3: zz += 4.6
            A.key(o, 'location', f, (x + .2 * math.sin(f * .08 + i), y, max(.03, zz)), 'LINEAR'); A.key(o, 'rotation_euler', f, (0, 0, i) if zz < .04 else (f * .1 + i, f * .07, i), 'LINEAR'); f += 3
            if zz > 4.3 + v * 3: A.key(o, 'location', f - 3, (x, y, zz), 'CONSTANT')
        V.show_window(o, [(BURST + 6, END - 3)], END)


def effects(scene, cast, c):
    white = color('Prop white', 'FFFFFF'); ink = color('Prop ink', '20252A'); m = cast['Monster']
    def hand_item(actor, side, name, build, win):
        e = empty(name, c, (0, 0, 0), cast[actor].hand(side)); build(e)
        for o in [e, *e.children_recursive]: o['noclip'] = True; o['actor'] = actor
        V.show_window(e, win, END); return e
    wrapbox(c, cast, 'Mir', 0, SNAP_MIR); wrapbox(c, cast, 'Michael', 1, SNAP_MIKE)
    # L10: ribbon wound up to Mir's eyes; a loose ribbon end flapping at Michael's mouth
    up = empty('Mir face ribbon', c, (0, 0, 0), cast['Mir']['Head'])
    for k in range(3): cyl('Mir face ribbon band', c, .222 + .004 * k, .062, (0, 0, .03 + .054 * k), color('Wrap ribbon Mir', 'FFD23F') if k % 2 == 0 else color('Wrap Mir', '3A86FF'), up, verts=28, rot=(.05 * (-1) ** k, .06 * (k - 1), 0))
    for o in [up, *up.children_recursive]: o['noclip'] = True; o['actor'] = 'Mir'
    V.show_window(up, [(at('L10'), BURST)], END)
    # the gold fruitcake box
    G = empty('Fruitcake box', c, (0, 0, 0)); goldbox(c, G, .52)
    tg = box('Fruitcake tag', c, (.2, .012, .13), (.17, -.28, .08), white, G, rot=(0, .2, 0)); tg['noclip'] = True
    V.show_window(tg, [(HOOK, at('L04'))], END)
    g0, g1, g2 = Vector((-2.45, .55, .24)), Vector((-3.9, -1.0, .24)), Vector((-3.0, -2.7, .24)); kick = at('L03', .42)
    A.key(G, 'location', 1, g0, 'CONSTANT'); A.key(G, 'location', at('L03'), g1, 'CONSTANT')
    for k in range(0, 13): A.key(G, 'location', kick + k, g1.lerp(g2, 1 - (1 - k / 12) ** 2), 'LINEAR')
    A.key(G, 'rotation_euler', at('L03'), (0, 0, 0), 'CONSTANT'); A.key(G, 'rotation_euler', kick, (0, 0, 0), 'LINEAR'); A.key(G, 'rotation_euler', kick + 12, (0, 0, .5), 'LINEAR')
    for f in range(CHIME, RISE - 9): A.key(G, 'location', f, g2 + Vector((0, 0, .07 * abs(math.sin((f - CHIME) * .9)))), 'LINEAR'); A.key(G, 'rotation_euler', f, (0, .1 * math.sin(f * 1.7), .5), 'LINEAR')
    hv = Vector((M0[0], M0[1] - .85, (.6 + .34) * TALL))
    for k in range(0, 12): u = k / 11; A.key(G, 'location', RISE - 9 + k, g2.lerp(hv, smooth(u)) + Vector((0, 0, 1.1 * math.sin(math.pi * u))), 'LINEAR'); A.key(G, 'rotation_euler', RISE - 9 + k, (u * 6.28, 0, .5 * (1 - u)), 'LINEAR')
    V.show_window(G, [(HOOK, RISE + 2)], END)
    for a, r_ in ((0, .5), (1.2, .42), (2.3, .5), (3.6, .4), (4.8, .46)):  # it dents the floor
        o = box('Floor crack', c, (r_, .035, .006), (g2.x + r_ * .5 * math.cos(a), g2.y + r_ * .5 * math.sin(a), .04), ink, rot=(0, 0, a)); o['noclip'] = True; V.show_window(o, [(kick + 12, BURST)], END)
    heart = bpy.data.objects['Monster heart']; V.show_window(heart, [(1, HOOK), (RISE, RIP), LOOP], END)
    for f in range(1, END, 6): s = 1 + .07 * math.sin(f * .5) if f < END - 3 else 1 + .07 * math.sin(.5); A.key(heart, 'scale', f, (s,) * 3, 'LINEAR')
    hl = bpy.data.lights.new('Heart light', 'POINT'); hl.color = (1, .72, .2); hl.shadow_soft_size = .3; ho = bpy.data.objects.new('Heart light', hl); c.objects.link(ho); ho.parent = m['Torso']; ho.location = (0, -.7, .34)
    for f, e_ in ((1, 160), (HOOK - 1, 160), (HOOK, 0), (RISE - 1, 0), (RISE, 500), (RISE + 10, 160), (RIP - 1, 160), (RIP, 900), (RIP + 8, 0), (END - 4, 0), (END - 3, 160)): hl.energy = e_; hl.keyframe_insert('energy', frame=f)
    # jaw (lid) roars
    jaw = bpy.data.objects['Monster jaw']; roar = [(1, HOOK), (RISE, at('L07')), (at('L10b'), RIP)]
    for f in range(1, END, 2):
        fe = f if f < END - 3 else 1
        op = 26 + 12 * math.sin(fe * .45) if any(a <= fe < b for a, b in roar) else 10 + 5 * math.sin(fe * .3)
        if RIP <= fe < BURST: op = 46
        A.key(jaw, 'rotation_euler', f, (math.radians(op), 0, 0), 'LINEAR')
    # KC carries the gold box from the chest to the chute
    K = empty('Ripped gold box', c, (0, 0, 0)); goldbox(c, K, .6); fire = bpy.data.lights.new('Ripped box light', 'POINT'); fire.color = (1, .72, .2); fire.energy = 260; fire.shadow_soft_size = .3; fo = bpy.data.objects.new('Ripped box light', fire); c.objects.link(fo); fo.parent = K
    for f in range(RIP, SLAM + 4):
        scene.frame_set(f); a = cast['KC'].hand('R').matrix_world.translation; b = cast['KC'].hand('L').matrix_world.translation; mid = (a + b) / 2
        if f < SLAM: u = smooth((f - RIP) / 5.); v = smooth((f - RIP - 4) / 6.); p = (m['Torso'].matrix_world @ Vector((0, -.42, .34))).lerp(mid.lerp(b + Vector((0, 0, .34)), v), u)
        else: p = Vector((DUNK[0] + .45, DUNK[1], 1.75)).lerp(Vector((CHUTE[0] + .3, CHUTE[1], CHUTE[2])), (f - SLAM + 1) / 4.)
        A.key(K, 'location', f, p, 'LINEAR'); A.key(K, 'rotation_euler', f, (0, 0, (f - RIP) * .06), 'LINEAR')
    V.show_window(K, [(RIP, SLAM + 3)], END)
    # gold shockwave from the chute + flash light
    for nm, d0, sc in (('a', 0, 5), ('b', 3, 3.4)):
        w = rig.torus('Gold shockwave ' + nm, c, .5, .04, (CHUTE[0] - .35, CHUTE[1], CHUTE[2]), emit_mat('Shockwave gold', rig.srgb('FF9A00'), 3.2), None, rot=(0, math.pi / 2, 0), seg=40)
        w['noclip'] = True
        for k, s in ((0, .3), (4, sc * .5), (9, sc * .85), (14, sc)): A.key(w, 'scale', SLAM + d0 + k, (s, s, max(.25, 1.6 - k * .1)), 'LINEAR')
        for k, x in ((0, 0), (14, -5.5)): A.key(w, 'location', SLAM + d0 + k, (CHUTE[0] - .35 + x, CHUTE[1], CHUTE[2] + .4), 'LINEAR')
        V.show_window(w, [(SLAM + d0, SLAM + d0 + 15)], END)
    fl = bpy.data.lights.new('Chute flash', 'POINT'); fl.color = (1, .8, .35); fl.shadow_soft_size = .6; fl_o = bpy.data.objects.new('Chute flash', fl); c.objects.link(fl_o); fl_o.location = (CHUTE[0] - 1.4, CHUTE[1] - .4, 2.2)
    for k, e_ in ((-1, 0), (0, 3500), (4, 1800), (14, 0)): fl.energy = e_; fl.keyframe_insert('energy', frame=SLAM + k)
    bf = bpy.data.lights.new('Burst flash', 'POINT'); bf.color = (1, .78, .35); bf.shadow_soft_size = .8; bo = bpy.data.objects.new('Burst flash', bf); c.objects.link(bo); bo.location = (M0[0], M0[1] - 1.1, 2.2)
    for k, e_ in ((-2, 0), (0, 4200), (3, 2400), (12, 0)): bf.energy = e_; bf.keyframe_insert('energy', frame=BURST + k)
    glow = emit_mat('Burst glow', rig.srgb('FFB000'), 5)
    for j in range(14):  # gold rays shooting out of the monster
        a = j * math.tau / 14 + .2; ry = empty('Burst ray %d' % j, c, (M0[0], M0[1] - .2, 2.2)); ry.rotation_euler = (0, a, 0)
        o = V.cone('Burst ray spike', c, .16, .01, 1.5, (0, 0, 1.3), glow); o.parent = ry; o['noclip'] = True; ry['noclip'] = True
        for k, s_ in ((0, .25), (3, 1.5), (7, 2.3)): A.key(ry, 'scale', BURST + k, (max(.05, 1 - k * .14),) * 2 + (s_,), 'LINEAR')
        V.show_window(ry, [(BURST, BURST + 7)], END)
    # gold light crawls up the tree at the chime
    for k in range(34):
        u = k / 33; a = u * 15; r_ = 1.25 * (1 - u) + .12; o = sphere('Tree gold light', c, .075, (4.9 + r_ * math.cos(a), 4.5 + r_ * math.sin(a), .6 + 2.9 * u), emit_mat('Tree gold glow', rig.srgb('FFC93C'), 9), segs=6); o['noclip'] = True
        V.show_window(o, [(CHIME - 14 + int(24 * u), at('L08'))], END)
    # couch gets wrapped where Terry sat
    cw = empty('Couch wrap', c, (COUCH[0] - .1, COUCH[1], 0)); gift(c, 'Couch wrap box', (1.75, 3.3, 1.2), (0, 0, .62), 4, cw)
    for o in [cw, *cw.children_recursive]: o['noclip'] = True
    for f, s in ((COUCHWRAP - 2, .2), (COUCHWRAP, 1.1), (COUCHWRAP + 3, .97), (COUCHWRAP + 6, 1)): A.key(cw, 'scale', f, (1, s, s), 'BEZIER')
    V.show_window(cw, [(COUCHWRAP - 2, at('L08')), (at('L10'), BURST)], END)
    # hallway doors wrap themselves as the boys pass
    for i, (sx, y) in enumerate(DOORS):
        w = empty('Door wrap %d' % i, c, (HX + (HW - .12) * sx, y, 1.28)); m_ = color('Gift ' + BOWS[i % 6], BOWS[i % 6]); r = color('Ribbon ' + RIBS[i % 6], RIBS[i % 6])
        box('Door wrap paper', c, (.08, 1.42, 2.56), (0, 0, 0), m_, w); box('Door wrap band', c, (.1, .2, 2.58), (0, 0, 0), r, w); box('Door wrap band', c, (.1, 1.44, .2), (0, 0, .1), r, w)
        for s in (-1, 1): rig.torus('Door wrap bow', c, .17, .06, (-.1 * sx, .19 * s, .12), r, w, rot=(0, math.pi / 2, 0))
        for o in [w, *w.children_recursive]: o['noclip'] = True
        t = at('L08') + round((15.5 - y) / 14.0 * (nxt('L08') - at('L08'))) + 5
        if y < 2: t = at('L08b', .55) + 12 * (i % 4)
        t = max(at('L08') + 2 + 3 * (i % 2), t + 3 * (i % 2))
        for f, s in ((t, .05), (t + 4, 1.12), (t + 7, 1)): A.key(w, 'scale', f, (1, s, s), 'BEZIER')
        V.show_window(w, [(t, nxt('L09'))], END)
    # the wrapped mailbox (flap lid pops for Pip)
    X, Y = BOXM; red = color('Mailbox red', 'D62828'); gd = color('Mailbox gold', 'FFD23F')
    mb = [box('Mailbox', c, (1.0, 1.15, .92), (X, Y, .47), red), box('Mailbox band', c, (1.02, .2, .94), (X, Y, .47), gd), box('Mailbox band', c, (.2, 1.17, .94), (X, Y, .47), gd),
          label(c, 'Mailbox label', 'NORTH POLE MAIL', (X + .515, Y, .72), .105, white, rotation=(math.pi / 2, 0, math.pi / 2))]
    hd = empty('Mailbox lid hinge', c, (X - .5, Y, .95)); mb += [box('Mailbox lid', c, (1.06, 1.2, .1), (.5, 0, .04), red, hd)] + [rig.torus('Mailbox bow', c, .18, .06, (.5, .19 * s, .2), gd, hd, rot=(0, math.pi / 2, 0)) for s in (-1, 1)]
    for o in (*mb, hd): o['noclip'] = True
    tag(mb, 'hall', 'dressing', 'mailbox')
    pp = at('L08b') - 11
    for f, a in ((1, 0), (pp - 8, 0), (pp - 5, -6), (pp - 3, 0), (pp, 0), (pp + 3, -118), (pp + 6, -100), (nxt('L08b') - 1, -100), (nxt('L08b'), 0)): A.key(hd, 'rotation_euler', f, (0, math.radians(a), 0), 'LINEAR')
    # ---- hand props
    def clip(e):
        r = empty('Pip clipboard turn', c, (0, 0, 0), e); r.rotation_euler = (math.radians(88), 0, 0); r.location = (0, -.02, -.1)
        box('Pip clipboard', c, (.62, .03, .72), (0, .0, .1), color('Clipboard gold', 'E9B824', metal=.5, rough=.35), r); box('Pip clip paper', c, (.54, .012, .6), (0, -.02, .07), white, r)
        label(c, 'Pip clip a', 'DORM', (0, -.03, .25), .12, ink, r, rotation=FRONT); label(c, 'Pip clip b', 'WRAPPED', (0, -.03, .12), .1, ink, r, rotation=FRONT); label(c, 'Pip clip c', '65%', (0, -.03, -.1), .22, color('Clip red', 'D62828'), r, rotation=FRONT)
    hand_item('Pip', 'L', 'Pip clipboard root', clip, [(at('L08b') - 8, nxt('L08b'))])
    def scanner(e):
        r = empty('Scanner turn', c, (0, 0, 0), e); r.location = (0, 0, -.04)
        box('Gift scanner grip', c, (.09, .11, .2), (0, 0, -.02), ink, r); box('Gift scanner body', c, (.14, .13, .34), (0, -.02, -.22), color('Scanner yellow', 'FFD23F'), r)
        box('Gift scanner lens', c, (.12, .1, .03), (0, -.02, -.4), emit_mat('Scanner beam', rig.srgb('FF2D2D'), 7), r); cyl('Scanner toothbrush', c, .025, .4, (.1, -.02, -.2), color('Toothbrush blue', '3A86FF'), r); box('Scanner bristles', c, (.04, .07, .09), (.1, -.06, -.37), white, r)
        for z in (-.12, -.28): box('Scanner duct tape', c, (.18, .16, .045), (.02, -.02, z), color('Duct tape', 'A9B0BA', metal=.4), r)
    hand_item('Mir', 'R', 'Gift scanner', scanner, [(at('L02'), at('L06'))])
    def wtag(e):
        r = empty('Wayne tag turn', c, (0, 0, 0), e); r.rotation_euler = (math.radians(118), 0, 0); r.location = (0, -.03, -.12)
        box('Wayne gift tag', c, (.5, .015, .3), (0, 0, 0), color('Tag cream', 'FFF4DB'), r); label(c, 'Wayne tag a', 'TO: MIR', (0, -.015, .06), .1, ink, r, rotation=FRONT); label(c, 'Wayne tag b', 'WAYNE', (0, -.015, -.09), .1, color('Tag red', 'D62828'), r, rotation=FRONT)
        box('Wayne tag scratch', c, (.4, .02, .022), (0, -.008, .065), color('Tag red', 'D62828'), r, rot=(0, .12, 0)); box('Wayne tag scratch', c, (.4, .02, .022), (0, -.008, .06), color('Tag red', 'D62828'), r, rot=(0, -.14, 0))
    hand_item('Wayne', 'R', 'Wayne tag', wtag, [(at('L04'), nxt('L04'))])
    def cookie(e):
        cyl('Wayne cookie disc', c, .12, .035, (0, -.06, -.1), color('Sugar cookie', 'F2C879'), e, axis='Y')
        for k in range(6): sphere('Cookie sprinkle', c, .018, (.07 * math.cos(k), -.082, -.1 + .07 * math.sin(k)), color('Sprinkle ' + BOWS[k], BOWS[k]), e, segs=6)
    hand_item('Wayne', 'L', 'Wayne cookie', cookie, [(at('L02'), CHIME)]); hand_item('Wayne', 'R', 'Wayne cookie 2', cookie, [(at('L12'), END - 3)])
    mug = V.handprop(cast['MrM'], 'L', 'Mr M mug', 'mug', c); V.show_window(mug, [(at('L02'), nxt('L02'))], END)
    GM = empty('Mr M fruitcake', c, (0, 0, 0), cast['MrM']['Torso']); GM.location = (0, -.72, .34); goldbox(c, GM, .5)
    for o in [GM, *GM.children_recursive]: o['actor'] = 'MrM'
    V.show_window(GM, [(at('L12b'), END - 3)], END)
    ch2 = at('L12b', .9)
    for f, s in ((1, 1), (ch2, 1), (ch2 + 2, 1.18), (ch2 + 5, .96), (ch2 + 8, 1.1), (ch2 + 11, 1)): A.key(GM, 'scale', f, (s,) * 3, 'LINEAR')
    def dean_phone(e):  # axes from EP38 (probe deanpose3)
        r = empty('Dean phone turn', c, (0, 0, 0), e); r.rotation_euler = (0, math.radians(45), 0)
        box('Dean phone case', c, (.17, .32, .04), (0, -.06, 0), color('Phone black', '1A1C20'), r); box('Dean phone screen', c, (.15, .28, .01), (0, -.06, .022), emit_mat('Dean phone glow', rig.srgb('8EC5FF'), 2.5), r)
    n9 = nxt('L09') - at('L09'); c2 = at('L09') + round(2 * n9 / 3); snatch = at('L09', .9)
    hand_item('Dean', 'R', 'Dean phone', dean_phone, [(at('L09'), c2)])
    def phone(e):
        box('Phone case', c, (.17, .04, .32), (0, -.02, -.1), color('Phone black', '1A1C20'), e); box('Phone screen', c, (.15, .012, .28), (0, -.045, -.1), emit_mat('KC phone glow', rig.srgb('8EC5FF'), 2.5), e)
    hand_item('KC', 'R', 'KC phone', phone, [(c2, snatch)])
    fly = empty('Stolen phone', c, (0, 0, 0)); phone(fly)
    for o in [fly, *fly.children_recursive]: o['noclip'] = True
    return fly, snatch


def main():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene; V.render_settings(scene, END)
    V.sky(scene, '2F80ED', '5AA9F5', .55)
    lounge(coll('EP39 lounge')); hall(coll('EP39 hall')); dining(coll('EP39 dining'))
    cast = new_cast(); mains = list(cast); kids = ('KC', 'Mir', 'Michael', 'Wayne', 'Terry')
    c = coll('EP39 props and effects')
    segs = blocking()
    perf = V.Perf(scene, fluid=True)
    PANIC_WIN = [(1, HOOK), (RISE, at('L07')), (at('L10'), BURST)]
    perf.panic = PANIC_WIN
    windows = {n: [] for n in mains}
    for a, b, sid, moves in segs:
        line = next((r for r in P['lines'] if r['f0'] <= a < max(r['f1'], nxt(r['id']))), None)
        spk = WHO.get(line['speaker'], line['speaker']) if line else None
        perf.focus_name = 'Monster' if 'Monster' in moves and any(x <= a < y for x, y in PANIC_WIN) else spk
        perf.focus = Vector(moves[perf.focus_name]['p0']) if perf.focus_name in moves else None
        for n, mv in moves.items():
            perf.run(cast[n], a, b, mv, speaking=(n == spk and (not line['vo'] or n == 'Dean')), seed=sum(map(ord, n)) + a)
            windows[n].append((a, b))
    wrapped_hops(cast); pip_pop(cast); kc_stunt(scene, cast)
    V.secondary({n: cast[n] for n in mains}, END)
    fly, snatch = effects(scene, cast, c)
    loose_gifts(c); aftermath(c)
    rib = ribbons(scene, cast, c)
    for f in range(snatch, nxt('L09')): A.key(fly, 'location', f, PHONE_AT[f], 'LINEAR'); A.key(fly, 'rotation_euler', f, ((f - snatch) * .4, (f - snatch) * .25, 0), 'LINEAR')
    V.show_window(fly, [(snatch, nxt('L09'))], END)
    loopers = ('KC', 'Mir', 'Michael', 'Wayne', 'Monster')
    # actor visibility: props with their own windows must keep them, so the body is keyed first and the props afterwards
    own = {}; owner = {}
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
    for o in cast['Monster']['Root'].children_recursive:
        A.key(o, 'hide_render', at('L05b'), True, 'CONSTANT'); A.key(o, 'hide_viewport', at('L05b'), True, 'CONSTANT')
        hid = bool(own[o][RISE]) if o in own else False; A.key(o, 'hide_render', RISE, hid, 'CONSTANT'); A.key(o, 'hide_viewport', RISE, hid, 'CONSTANT')
    H = V.sample_heads(scene, {n: cast[n] for n in mains}, END)
    shots = V.Shots(scene, cast, H, shakes=[(8, .04), (RISE, .07), (SNAP_MIR, .05), (SNAP_MIKE, .05), (COUCHWRAP, .04), (KNOT, .05), (RIP, .06), (SLAM, .08)])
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
        if row['id'] in SPLIT: cuts = [a, *SPLIT[row['id']], b]; n = len(cuts) - 1
        for k in range(n):
            st, subj, lis, *opt = plan[k % len(plan)]; opt = opt[0] if opt else {}
            f0, f1 = cuts[k], cuts[k + 1]
            if opt.get('fixed') and shots.cov.shots and shots.cov.shots[-1]['style'] == st: st = TRACK if st == WIDE else WIDE
            if not inwin(subj, f0, f1):
                print('SUBJECT not present', row['id'], k + 1, subj, f0, f1, flush=True)
                subj = next((m for m in ('KC', 'Mir', 'Michael', 'Wayne', 'Terry', 'Monster', 'MrM', 'Pip', 'Dean') if inwin(m, f0, f1)), subj)
            shots.add(f0, f1, st, subj, row['id'] + ' ' + str(k + 1), listener=lis if lis and inwin(lis, f0, f1) else None, set_id=opt.get('set') or seg_set(f0), stunt=row['id'] in STUNT, fixed=opt.get('fixed'))
    cov = shots.cov
    V.camera_fx(scene, cov, END, panic=('L01', 'L05b', 'L06', 'L06b', 'L10b'), footfalls=perf.footfalls, whip=8.)
    loopcam = V.loop_to_opening(scene, cov, {n: cast[n] for n in mains}, END)
    for o, hid in own.items():  # the loop frames must not reveal props that are hidden in the opening
        for f in range(END - 3, END): A.key(o, 'hide_render', f, hid[1], 'CONSTANT'); A.key(o, 'hide_viewport', f, hid[1], 'CONSTANT')
    V.IMPACTS[:] = [B[k] for k in B if k.startswith('IMPACT')]
    V.hitstop(cast, [RIP, SLAM], 3)
    V.squash(cast, perf)
    V.action_fx(scene, coll('EP39 action FX'), cast, perf, END, heavy=('Monster',))
    V.fx_finalize(scene, cov, cast, END)
    faces = A.Faces({n: cast[n] for n in mains}, END)
    mood = {k: 5 for k in ('L01', 'L05b', 'L06', 'L06b', 'L10')}
    faces.expr('Monster', 1, END, eyes=6, mouth=0)
    for row in P['lines']:
        who = WHO.get(row['speaker'], row['speaker']); e = mood.get(row['id'], 0)
        for n in kids: faces.expr(n, row['f0'], nxt(row['id']), eyes=e, mouth=5 if e == 5 else 0)
        if who:
            faces.expr(who, row['f0'], row['f1'], eyes=e)
            if who == 'Dean': faces.expr('Dean', row['f0'], nxt(row['id']), eyes=4, mouth=7)
            if not row['vo'] or who == 'Dean': faces.lipsync(who, str(AUD / row['file']), row['start'])
    calm = ('Monster', 'Dean', 'Terry')
    V.react_faces(faces, segs, mains, skip=calm); V.danger_faces(faces, segs, mains, skip=calm, panic=PANIC_WIN)
    faces.expr('Mir', at('L04b', .45), nxt('L04b'), eyes=5, mouth=5)  # caught
    faces.expr('KC', at('L10b'), nxt('L11'), eyes=4)            # locked in
    for a, b in ((at('L05b'), at('L08')),): faces.expr('Terry', a, b, eyes=2)
    faces.finalize()
    V.pop_light(scene, [(0, 4.1, -4.5), (HX, 6., 3.0), (DX, 0., 3.0)], exposure=-.35)
    # seen in the first finished render: the rig's own smile showed under the monster's jaw; arms poked out of the snapping boxes; captions sat on mouths
    bpy.data.objects['Monster_FaceMouth'].scale = (.001,) * 3
    for n, snap in (('Mir', SNAP_MIR), ('Michael', SNAP_MIKE)):
        for o in bpy.data.objects:
            if o.name.startswith((n + '_ArmL', n + '_ArmR', n + '_GlArm')):
                for f, h in ((snap + 1, True), (snap + 9, False)): A.key(o, 'hide_render', f, h, 'CONSTANT'); A.key(o, 'hide_viewport', f, h, 'CONSTANT')
    for tag_, (up, zoom) in {'L02 1': (.10, 1), 'L03 1': (.07, .95), 'L04 1': (.09, 1), 'L04b 1': (.05, .93), 'L05 1': (.10, .88), 'L12b 2': (.10, 1)}.items():
        cam = next(o for o in bpy.data.objects if o.type == 'CAMERA' and 'ECU' in o.name and o.name.endswith(' ' + tag_)); cam.data.shift_y = -up; cam.data.lens *= zoom
        for fc in (A.fcurves(cam.data) if cam.data.animation_data else ()):
            if fc.data_path == 'lens':
                for k in fc.keyframe_points: k.co.y *= zoom; k.handle_left.y *= zoom; k.handle_right.y *= zoom
    scene_audio(scene, P, AUD, 'EP39')
    from kc.sets_ep08 import smooth_materials
    smooth_materials()
    for name, frame in B.items(): scene.timeline_markers.new(name, frame=frame)
    scene['qa_v21'] = json.dumps(dict(spectacle_objects=['Monster_Root', 'Gold shockwave a', 'Monster heart'], exception_windows=[], sets=[dict(id=k, kind=v['kind']) for k, v in SETS.items()], vehicles=[], buildings=[]))
    scene['episode'] = 'EP39'; scene['shots'] = json.dumps(cov.shots)
    from kc import camsmooth_ep39; camsmooth_ep39.apply(scene)
    scene.frame_set(1); op = bpy.data.objects[cov.shots[0]['camera']]; loopcam.animation_data_clear(); loopcam.data.animation_data_clear()
    loopcam.matrix_world = op.matrix_world.copy(); loopcam.data.lens = op.data.lens
    scene.frame_set(1); scene.camera = op
    bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'ep39.blend'))
    (REPORT / 'build.log').write_text(f'Built {END - 1} frames, {len(cov.shots)} shots; no extras (story: only the squad is on the holiday shift)', encoding='utf-8')


if __name__ == '__main__':
    try: main()
    except Exception:
        (REPORT / 'build.log').write_text(traceback.format_exc(), encoding='utf-8'); raise
