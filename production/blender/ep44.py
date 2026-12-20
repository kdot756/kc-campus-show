"""EP44 Wayne Stole From The Charity Bucket: Secret Santa at the mall, Wayne pockets the charity kettle, the Donation Army besieges the
dorm with a bell tank, KC remembers the rule (money goes in, the bell stops) and slam-dunks the bucket into the tank.
Lounge and Dean's dining room are the EP39 sets (imported); the mall and the snowy dorm lawn are new. Structure follows ep43.py.
No overlay text (EP38+ rule)."""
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

ROOT = HERE.parents[1]; AUD = ROOT / 'Audio/EP44'; REPORT = HERE / 'renders/EP44'
REPORT.mkdir(parents=True, exist_ok=True)
P = json.loads((AUD / 'timeline.json').read_text(encoding='utf-8')); END = P['end']
ROWS = {r['id']: r for r in P['lines']}; B = P['beats']
WHO = {'Captain Bell': 'Bell', 'Dean Vance': 'DeanPJ', 'Dean': 'DeanPJ', 'CaptainBell': 'Bell'}
def at(lid, t=0): r = ROWS[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
def nxt(lid):
    ids = [r['id'] for r in P['lines']]; i = ids.index(lid)
    return P['lines'][i + 1]['f0'] if i + 1 < len(ids) else END - 3
def lerp(a, b, t): return a + (b - a) * t

MX, DX, LX = 40., E39.DX, 160.
HOOK = nxt('L01'); LOOP = (END - 3, END + 1)
COIN, AGAIN, GRAB, SLEEVE, PICK, BURST = B['COIN'], B['BELL_AGAIN'], B['GRAB'], B['SLEEVE'], B['PICKUP'], B['IMPACT_BURST']
RINGS, COUCH, BIG, WALL, SNATCH, DUNK, HAT = B['IMPACT_RINGS'], B['IMPACT_COUCH'], B['IMPACT_BIG'], B['IMPACT_WALL'], B['SNATCH'], B['IMPACT_DUNK'], B['HAT']
MISSING, RUN = B['MISSING'], B['RUN']; STEAL = MISSING - 8
FB0, FB1 = at('L10', .33), at('L10', .62)          # flashback to the coin in the mall
W2 = WALL - 2                                       # cut from the lawn to the lounge just before the wall goes
TAKE, LANDF = at('L11', .44), DUNK - 5              # KC leaves the snow / lands on the tank
KET = (MX + 3.4, -.6); BZ = .62                     # kettle (tripod) and bucket height
TANKY = 1.5                                         # tank centre on the lawn
TANKX = -.5                                         # ...and in the lounge hole
RN = ('R1', 'R2', 'R3', 'R4', 'R5')
# lounge spots
W4, K4, M4, R4 = (1.1, -2.5), (-1.47, -1.9), (-.15, -1.35), (-3.9, -1.5)
K8, M8, W8, R8 = (-1.95, -1.6), (-.48, -2.75), (.94, -2.85), (1.98, -1.55)
COUCH1 = (-.3, .1)                                  # where the shoved couch lands


# ------------------------------------------------------------------ sets
def nc(objs):
    for o in objs if isinstance(objs, (list, tuple)) else [objs]:
        for x in [o, *o.children_recursive]: x['noclip'] = True
    return objs


def mall(c):
    s = 'mall'; x0 = MX; trim = color('Mall trim', 'FFF6E4'); gold = color('Mall gold', 'F0B429', metal=.4, rough=.35)
    solid('mall floor', c, (19, 17, .15), (x0, -.4, -.09), color('Mall floor', 'A62B2B'))
    nc([box('Mall tile', c, (1.15, 1.15, .012), (x0 - 8.6 + 1.15 * i, -8.2 + 1.15 * j, .006), color('Mall tile cream', 'D9A35C', rough=.45)) for i in range(16) for j in range(14) if (i + j) % 2 == 0])
    tag(solid(s + ' back wall', c, (19, .2, 7), (x0, 7.0, 3.5), color('Mall wall plum', '6A2C70')), s, 'wall_surface', None)
    for sx in (-1, 1): tag(solid(s + ' side wall', c, (.2, 17, 7), (x0 + 9.4 * sx, -.4, 3.5), color('Mall wall teal', '147D86')), s, 'wall_surface', None)
    tag(solid(s + ' front wall', c, (19, .2, 7), (x0, -8.7, 3.5), color('Mall wall teal', '147D86')), s, 'wall_surface', None)
    nc(box(s + ' ceiling', c, (19, 17, .1), (x0, -.4, 7.05), color('Mall ceiling', '3B6FB6')))
    # four shops along the back
    for k, (dx, name, wall, aw, goods) in enumerate(((-6.75, 'SOCK SHOP', '2E86DE', ('FFD23F', 'FFFFFF'), ('E63946', 'FFD23F', '2EC4B6')), (-2.25, 'HAIR CAVE', 'E84393', ('FFFFFF', '7B2CBF'), ('7B2CBF', '2EC4B6', 'FFD23F')),
                                                     (2.25, 'GREEN SHIRTS', 'F2A541', ('1B7F4B', 'FFFFFF'), ('1B7F4B', '2F9E5F', '14603A')), (6.75, 'TOY BOX', '8AC926', ('E63946', 'FFFFFF'), ('3A86FF', 'FF70A6', 'FFD23F')))):
        x = x0 + dx; o = [box('Shop front', c, (4.2, .12, 3.3), (x, 6.86, 1.65), color('Shop ' + wall, wall)), box('Shop window', c, (2.5, .08, 1.7), (x - .65, 6.78, 1.45), emit_mat('Shop window glow', rig.srgb('FFAE2E'), 2.8)),
                          box('Shop door', c, (.95, .08, 2.2), (x + 1.35, 6.78, 1.1), emit_mat('Shop door glow', rig.srgb('FF9F45'), 3.4)), box('Shop sill', c, (2.7, .3, .1), (x - .65, 6.7, .56), trim)]
        o += [box('Shop awning', c, (4.2 / 8, 1.0, .1), (x - 2.1 + 4.2 / 8 * (i + .5), 6.35, 2.75), color('Awning ' + aw[i % 2], aw[i % 2]), rot=(.4, 0, 0)) for i in range(8)]
        for i in range(8): o.append(box('Shop goods', c, (.36, .14, .42 if i < 4 else .34), (x - 1.65 + .62 * (i % 4), 6.66, .86 if i < 4 else 1.65), color('Goods ' + goods[i % 3], goods[i % 3])))
        nc(o); tag(o, s, 'dressing', 'shop-' + str(k)); tag(nc([box('Shop sign', c, (3.5, .1, .62), (x, 6.74, 3.62), color('Sign ' + aw[0] + wall, '1D2B53')), label(c, 'Shop sign text', name, (x, 6.67, 3.62), .4, emit_mat('Shop sign ink', rig.srgb('FFF3C4'), 2.2), rotation=FRONT)]), s, 'wall_detail', 'sign-' + str(k))
    # upper gallery with railing, banners
    g = [box('Gallery slab', c, (19, 1.5, .3), (x0, 6.2, 4.25), trim), box('Gallery rail', c, (19, .06, .08), (x0, 5.5, 5.2), gold)] + [box('Gallery post', c, (.05, .05, .85), (x0 - 9 + .75 * i, 5.5, 4.8), gold) for i in range(25)]
    g += [box('Gallery shop', c, (2.6, .08, 1.6), (x0 - 7.6 + 3.05 * i, 6.85, 5.4), emit_mat('Gallery glow %d' % (i % 3), rig.srgb(('FFB86B', '8BE0D8', 'FF9CC8')[i % 3]), 3.0)) for i in range(6)]
    tag(nc(g), s, 'wall_detail', 'gallery')
    for i, h in enumerate(('E63946', '1B7F4B', 'F0B429', '2E86DE', 'E63946', '1B7F4B')): tag(nc(box('Mall banner', c, (.9, .05, 1.5), (x0 - 7.5 + 3 * i, 5.42, 3.55), color('Banner ' + h, h))), s, 'wall_detail', 'banners')
    d = []
    for y in (-5.5, -2.5, .8): d += string_lights(c, (x0 - 9.2, y, 6.5), (x0 + 9.2, y, 6.5), n=30, sag=.6)
    cols = ('E63946', 'FFD23F', '2EC4B6', '3A86FF', 'FF70A6'); rnd = random.Random(4)
    for k in range(16):
        x, y, L = x0 + rnd.uniform(-8, 8), rnd.uniform(-5, 5), rnd.uniform(.8, 1.8); d += [cyl('Mall ornament string', c, .01, L, (x, y, 7 - L / 2), trim, verts=5), sphere('Mall ornament', c, .24 + .07 * (k % 3), (x, y, 7 - L - .25), color('Ornament ' + cols[k % 5], cols[k % 5], rough=.25), segs=16)]
    tag(nc(d), s, 'dressing', 'ceiling-decor')
    # giant tree
    t = [solid('Mall tree pot', c, (1.1, 1.1, .6), (x0, 3.3, .3), color('Tree pot red', 'C1121F'))]; gr = color('Mall tree green', '128A50');
    for z, r, h in ((1.35, 1.55, 1.5), (2.2, 1.3, 1.4), (3.0, 1.02, 1.3), (3.75, .74, 1.2), (4.45, .45, 1.1)): t.append(V.cone('Mall tree tier', c, r, .05, h, (x0, 3.3, z), gr))
    for i in range(54):
        z = .95 + i * .075; r = max(.1, 1.45 * (1 - (z - .7) / 4.6)); a = i * 2.4; h = cols[i % 5]; t.append(sphere('Mall tree ball', c, .085, (x0 + r * math.cos(a), 3.3 + r * math.sin(a), z), emit_mat('Tree ball ' + h, rig.srgb(h), 1.5), segs=10))
    t.append(sphere('Mall tree star', c, .24, (x0, 3.3, 5.15), emit_mat('Tree star', rig.srgb('FFE45C'), 6), segs=8)); nc(t[1:]); tag(t, s, 'dressing', 'giant-tree')
    gs = []
    for i, (gx, gy, h) in enumerate(((-1.5, 2.1, .5), (1.45, 2.0, .6), (-.6, 1.75, .36), (1.9, 2.9, .42), (-1.95, 2.9, .46))): gs += E39.gift(c, 'Mall gift', (.6, .56, h), (x0 + gx, gy, h / 2 + .01), i, make=solid)
    tag(gs, s, 'dressing', 'gift-piles')
    for k, (bx, by) in enumerate(((-5.6, -2.0), (7.4, 1.6))): tag(V.bench(c, x0 + bx, by), s, 'dressing', 'bench-%d' % k)
    for k, bx in enumerate((-8.4, 8.4)): tag(nc([cyl('Planter', c, .4, .6, (x0 + bx, 4.6, .3), color('Planter', 'F0B429')), sphere('Planter bush', c, .62, (x0 + bx, 4.6, 1.05), color('Planter green', '2FA84F'), segs=12)]), s, 'dressing', 'planter-%d' % k)
    ki = [solid('Kiosk', c, (1.6, 1.0, 1.0), (x0 + 7.2, -2.9, .5), color('Kiosk red', 'D7263D')), nc(box('Kiosk roof', c, (2.0, 1.4, .12), (x0 + 7.2, -2.9, 2.4), color('Kiosk roof', 'FFD23F')))] + [nc(cyl('Kiosk pole', c, .04, 1.4, (x0 + 7.2 + a, -2.9 + b, 1.7), trim)) for a in (-.7, .7) for b in (-.4, .4)] + [nc(label(c, 'Kiosk text', 'PRETZELS', (x0 + 7.2, -3.41, .62), .26, emit_mat('Shop sign ink', rig.srgb('FFF3C4'), 2.2), rotation=FRONT))]
    tag(ki, s, 'dressing', 'kiosk')
    # the kettle stand
    red = color('Kettle red', 'D5101F'); kx, ky = KET; leg = []
    for k in range(3):
        a = math.radians(90 + 120 * k); p = Vector((kx + .36 * math.cos(a), ky + .36 * math.sin(a), 0)); q = Vector((kx, ky, 1.42)); d_ = q - p; o = cyl('Kettle leg', c, .025, d_.length, (p + q) / 2, red, verts=8); o.rotation_euler = d_.to_track_quat('Z', 'Y').to_euler(); leg.append(o)
    leg += [box('Kettle sign', c, (1.02, .05, .34), (kx, ky, 1.62), red), box('Kettle sign trim', c, (1.08, .04, .4), (kx, ky + .01, 1.62), trim), label(c, 'Kettle sign text', 'DONATION ARMY', (kx, ky - .03, 1.62), .115, trim, rotation=FRONT), cyl('Kettle chain', c, .012, .42, (kx, ky, 1.2), gold, verts=6)]
    for o in leg: V.show_window(o, [(1, RUN - 4)], END)
    tag(nc(leg), s, 'dressing', 'kettle-stand')
    light(c, 'Mall key', (x0 - 1, -7.6, 6.2), (x0, .5, 1.2), 2300, 9, (1, .92, .8)); light(c, 'Mall fill', (x0 + 7, -4, 5), (x0, 1, 1.4), 800, 7, (1, .9, .95))
    light(c, 'Mall shop glow', (x0, 5.0, 4.0), (x0, 1.0, 1.2), 1100, 8, (1, .8, .55)); light(c, 'Mall rim teal', (x0 - 8, 4, 5.5), (x0, 0, 1.3), 1000, 5, (.4, .9, 1)); light(c, 'Mall rim pink', (x0 + 8, 4, 5.5), (x0 + 1, 0, 1.3), 900, 5, (1, .45, .7))
    light(c, 'Mall shop key', (x0, 1.2, 5.6), (x0, 5.2, 1.2), 950, 8, (1, .93, .82)); light(c, 'Mall ceiling glow', (x0, -1, 4.5), (x0, -1, 7), 700, 9, (.75, .85, 1))


def lounge_extras(c):
    """the EP39 lounge gets a breakable middle wall, curtains, a brick outside and a gift-wrapping table. Returns the swap groups."""
    red = color('Curtain red', 'C1121F'); brass = color('Rod brass', 'E0A526', metal=.6, rough=.3); trim = color('Lounge trim', 'FFFFFF'); brick = color('Dorm brick', 'A5432F'); ledge = color('Snow ledge', 'DCE9FF')
    for wx in (-4.0, 3.0):
        o = [cyl('Curtain rod', c, .045, 3.5, (wx, 5.45, 3.78), brass, axis='X')]
        for s in (-1, 1):
            for k in range(4): o.append(box('Curtain fold', c, (.13, .1 + .05 * (k % 2), 2.75), (wx + s * (1.66 - .13 * k), 5.63, 2.36), red))
        tag(nc(o), 'lounge', 'wall_detail', 'curtains')
    whole, broken = [], []
    for nm in ('lounge wainscot', 'lounge rail', 'lounge crown', 'lounge sign', 'lounge back wall b'):
        for o in [o for o in bpy.data.objects if o.name == nm or o.name.startswith(nm + '.')]:
            if nm in ('lounge sign', 'lounge back wall b'): whole.append(o)
            else: bpy.data.objects.remove(o, do_unlink=True)
    for k, (a, b) in enumerate(((-7, -2.6), (-2.6, 1.6), (1.6, 7))):
        x, w = (a + b) / 2, b - a
        o = [box('Lounge wainscot part', c, (w, .05, .95), (x, 5.87, .5), color('Lounge wainscot', '0F4A3D')), box('Lounge rail part', c, (w, .08, .08), (x, 5.85, 1.0), trim), box('Lounge crown part', c, (w, .12, .14), (x, 5.85, 4.9), trim)]
        tag(nc(o), 'lounge', 'wall_detail', 'wainscot')
        if k == 1: whole += o
    for a, b, z0, z1 in ((-7, -5.4, 0, 5), (-2.6, 1.6, 0, 5), (4.4, 7, 0, 5), (-5.4, -2.6, 0, 1.1), (-5.4, -2.6, 3.5, 5), (1.6, 4.4, 0, 1.1), (1.6, 4.4, 3.5, 5)):
        o = [box('Dorm outside brick', c, (b - a, .08, z1 - z0), ((a + b) / 2, 6.15, (z0 + z1) / 2), brick)]
        for k in range(int((z1 - z0) / .5)): o.append(box('Dorm brick line', c, (b - a, .02, .03), ((a + b) / 2, 6.195, z0 + .5 * (k + .5)), color('Dorm mortar', 'D98A6A')))
        if z1 < 2: o.append(box('Dorm window ledge', c, (b - a + .2, .3, .1), ((a + b) / 2, 6.26, z1 - .03), ledge))
        nc(o)
        if a == -2.6 and z1 == 5 and z0 == 0: whole += o
    rnd = random.Random(44); paint = color('Lounge pine paint', '176B57'); lath = color('Broken lath', 'D9A066')
    for ex, sg in ((-2.6, 1), (1.6, -1)):
        for k in range(15):
            z = .15 + .33 * k; L = rnd.uniform(.12, .55); m = (paint, brick, lath)[k % 3]; o = box('Broken wall edge', c, (L, rnd.uniform(.14, .26), rnd.uniform(.2, .36)), (ex + sg * L * .42, 6.0 + rnd.uniform(-.06, .06), z), m, rot=(rnd.uniform(-.2, .2), rnd.uniform(-.5, .5), rnd.uniform(-.3, .3))); broken.append(o)
    for k in range(12): L = rnd.uniform(.15, .6); broken.append(box('Broken wall edge', c, (rnd.uniform(.28, .42), .2, L), (-2.45 + .35 * k, 6.0, 5 - L * .42), (paint, lath, brick)[k % 3], rot=(0, rnd.uniform(-.4, .4), 0)))
    for k in range(20): broken.append(box('Wall rubble', c, (rnd.uniform(.15, .4), rnd.uniform(.12, .3), rnd.uniform(.08, .22)), (rnd.uniform(-2.7, 1.8), rnd.uniform(5.3, 6.4), .08), (brick, paint, lath)[k % 3], rot=(rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), rnd.uniform(0, 3))))
    nc(broken)
    tb = [solid('Wrap table top', c, (1.35, .6, .07), (-1.35, -2.95, .6), color('Wrap table', 'E9A23B')), *[solid('Wrap table leg', c, (.07, .07, .56), (-1.35 + a, -2.95 + b, .29), color('Table leg', '444444')) for a in (-.58, .58) for b in (-.22, .22)]]
    tb += nc([box('Wrap paper', c, (.7, .46, .01), (-1.2, -2.95, .642), color('Wrap paper', 'E63946')), cyl('Wrap roll', c, .055, .6, (-1.75, -2.97, .69), color('Wrap roll', '3A86FF'), axis='Y'), box('Wrapped box', c, (.3, .24, .2), (-.95, -3.0, .74), color('Wrapped box', '1B7F4B')), box('Wrapped box band', c, (.06, .25, .21), (-.95, -3.0, .74), color('Wrap gold', 'FFD23F'))])
    tag(tb, 'lounge', 'dressing', 'wrap-table')
    return whole, broken, tb


def lawn(c):
    s = 'lawn'; snow = color('Lawn snow', '86AEF0'); brick = color('Dorm brick', 'A5432F'); trim = color('Lounge trim', 'FFFFFF'); win = emit_mat('Dorm window glow', rig.srgb('FFB941'), 5.)
    solid('Lawn ground', c, (60, 46, .15), (LX, 8, -.09), snow); nc(box('Lawn path', c, (3.0, 9.0, .02), (LX + 2.3, -4.2, .0), color('Lawn path', '6B2E2A')))
    y = -8.8
    tag([solid('Dorm facade', c, (30, .8, 9.5), (LX, y - .4, 4.75), brick), nc(box('Dorm cornice', c, (30.4, 1.1, .4), (LX, y - .3, 9.6), trim)), nc(box('Dorm roof snow', c, (30.6, 1.3, .35), (LX, y - .3, 9.95), color('Snow ledge', 'DCE9FF')))], s, 'dressing', 'dorm')
    w = []
    for x in (-11.5, -8.2, -4.9, 7.6, 10.9):
        for z in (2.1, 5.2, 8.0): w += [box('Dorm window', c, (1.7, .06, 1.7), (LX + x, y + .03, z), win), box('Dorm window cross', c, (.08, .1, 1.7), (LX + x, y + .04, z), trim), box('Dorm window cross', c, (1.7, .1, .08), (LX + x, y + .04, z), trim), box('Dorm ledge', c, (2.0, .3, .12), (LX + x, y + .1, z - .92), color('Snow ledge', 'DCE9FF'))]
    for x in (-1.4, 2.3, 5.0):
        for z in (6.6,): w += [box('Dorm window', c, (1.7, .06, 1.7), (LX + x, y + .03, z), win), box('Dorm window cross', c, (.08, .1, 1.7), (LX + x, y + .04, z), trim)]
    tag(nc(w), s, 'dressing', 'windows'); tag(nc(label(c, 'Dorm sign', 'MILLER HALL', (LX + 1.6, y + .06, 5.1), .8, trim, rotation=(math.pi / 2, 0, math.pi))), s, 'wall_detail', 'sign')
    hole = [box('Dorm hole glow', c, (4.0, .05, 4.1), (LX + 2.3, y + .02, 2.05), emit_mat('Hole warm glow', rig.srgb('FF9A3C'), 4.5)), box('Dorm hole tree', c, (.9, .06, 1.8), (LX + 3.5, y + .04, .95), color('Mall tree green', '128A50'))]; rnd = random.Random(7)
    for k in range(34):
        a = k * math.tau / 34; hole.append(box('Hole edge', c, (rnd.uniform(.3, .65), .22, rnd.uniform(.25, .5)), (LX + 2.3 + 2.08 * math.cos(a), y + .04, max(.15, 2.05 + 2.1 * math.sin(a))), (brick, color('Broken lath', 'D9A066'))[k % 2], rot=(0, rnd.uniform(0, 3), 0)))
    nc(hole)
    for k, (px, py, sz) in enumerate(((-10, 3, 1.3), (10.5, 2, 1.25), (-13, -3, 1.5), (13, -3.5, 1.4), (-8.5, 9.5, 1.1), (9, 9.5, 1.1))): tag(V.pine(c, LX + px, py, s=sz), s, 'dressing', 'pine-%d' % k)
    for k, px in enumerate((-6.6, 6.9)): tag(V.lamppost(c, LX + px, 6.8), s, 'dressing', 'lamp-%d' % k)
    tag(V.snowbank(c, LX - 7.5, -3.5) + V.snowbank(c, LX + 8, 5.5) + V.snowbank(c, LX - 12, 6), s, 'dressing', 'snowbanks'); tag(V.bench(c, LX - 9.0, -5.6), s, 'dressing', 'bench')
    VV.made(); VV.town(c, LX, 14.5, -.05, width=34, rows=2, seed=44, store='DONUTS', lawn='86AEF0'); tag(VV.made(), s, 'wall_detail', 'town')
    for sx in (-1, 1):
        for k in range(4): VV.pine_lp(c, LX + sx * (17 + 2.2 * (k % 2)), -6 + 5 * k, 0, 1.3 + .3 * (k % 2))
    VV.made()
    light(c, 'Lawn key', (LX - 3.5, -7.8, 7.5), (LX, 1, 1.6), 3300, 10, (1, .84, .66)); light(c, 'Lawn rim violet', (LX - 9, 9, 7), (LX, 0, 1.5), 2600, 8, (.7, .6, 1)); light(c, 'Lawn rim rose', (LX + 9, 8, 7), (LX, 0, 1.5), 2400, 8, (1, .5, .6))
    light(c, 'Lawn fill', (LX + 7, -6, 5), (LX, 1, 1.4), 1000, 8, (.85, .9, 1)); light(c, 'Lawn hall bounce', (LX + 2, -2, 6), (LX + 2, -8, 2), 1100, 7, (1, .8, .7))
    return hole


# ------------------------------------------------------------------ props
def bucket(c, name, parent=None, heap=True):
    e = empty(name, c, (0, 0, 0), parent); red = color('Bucket red', 'E01020', rough=.35); gold = color('Bell gold', 'F6B21B', metal=.75, rough=.22)
    cyl(name + ' body', c, .17, .32, (0, 0, .16), red, e, r2=.215, verts=24); cyl(name + ' band', c, .202, .07, (0, 0, .17), color('Bucket white', 'FFFFFF'), e, verts=24, r2=.211); rig.torus(name + ' rim', c, .215, .017, (0, 0, .32), gold, e)
    rig.torus(name + ' handle', c, .2, .012, (0, 0, .33), gold, e, rot=(math.pi / 2, 0, 0)); label(c, name + ' text', 'GIVE', (0, -.212, .17), .105, red, e, rotation=FRONT)
    cm = coin_mat(); rnd = random.Random(len(name))
    cyl(name + ' coins', c, .195, .03, (0, 0, .3), cm, e, verts=20)
    for k in range(22 if heap else 7):
        a = rnd.uniform(0, math.tau); r = rnd.uniform(0, .15); cyl(name + ' coin', c, .055, .014, (r * math.cos(a), r * math.sin(a), .32 + (.1 * (1 - r / .16) if heap else .01) + rnd.uniform(0, .02)), cm, e, verts=12, rot=(rnd.uniform(-.7, .7), rnd.uniform(-.7, .7), 0))
    return e


def coin_mat(): return emit_mat('Coin gold', rig.srgb('FFA400'), 2.3)


def handbell(c, name, parent=None, s=1.):
    """bell mouth along local +Y (= straight down when the arm is held out)"""
    e = empty(name, c, (0, 0, 0), parent); gold = color('Bell gold', 'F6B21B', metal=.75, rough=.22)
    cyl(name + ' handle', c, .026 * s, .2 * s, (0, -.06 * s, 0), color('Bell handle', '2A1A10'), e, axis='Y', verts=10)
    o = V.cone(name + ' cup', c, .12 * s, .045 * s, .19 * s, (0, .13 * s, 0), gold); o.parent = e; o.rotation_euler = (math.pi / 2, 0, 0)
    rig.torus(name + ' lip', c, .12 * s, .016 * s, (0, .225 * s, 0), gold, e, rot=(math.pi / 2, 0, 0)); sphere(name + ' clapper', c, .035 * s, (0, .235 * s, 0), gold, e, segs=8); return e


def tank(c):
    """The Donation Army bell tank. Local frame: centre on the ground, muzzle bell along -Y."""
    T = empty('Bell tank', c, (LX, TANKY, 0)); red = color('Tank red', 'D3121F', rough=.4); dark = color('Tank tread', '23252B'); white = color('Tank white', 'FFF8EC'); gold = color('Bell gold', 'F6B21B', metal=.75, rough=.22); steel = color('Tank steel', '8D99AE', metal=.5, rough=.35); green = color('Tank garland', '128A50')
    hull = [box('Tank hull', c, (1.7, 3.7, .75), (0, 0, .78), red, T, bevel=.05), box('Tank deck', c, (2.6, 4.0, .12), (0, 0, 1.14), red, T, bevel=.03), box('Tank nose', c, (1.7, .7, .5), (0, -1.75, .85), red, T, bevel=.05, rot=(.5, 0, 0))]
    for s in (-1, 1):
        hull.append(box('Tank tread', c, (.5, 4.1, .86), (1.05 * s, 0, .46), dark, T, bevel=.2))
        for k in range(5): cyl('Tank wheel', c, .3, .56, (1.05 * s, -1.5 + .75 * k, .4), steel, T, axis='X', verts=18); cyl('Tank hub', c, .12, .6, (1.05 * s, -1.5 + .75 * k, .4), gold, T, axis='X', verts=12)
        for k in range(14): box('Tank cleat', c, (.54, .12, .05), (1.05 * s, -1.95 + .3 * k, .9), steel, T)
        box('Tank side band', c, (.03, 3.9, .1), (1.31 * s, 0, 1.14), white, T)
        l = label(c, 'Tank side text', 'DONATION ARMY', (.97 * s, .25, 1.6), .2, white, T, rotation=(math.pi / 2, 0, math.pi / 2 * s))
    tur = [box('Tank turret', c, (1.9, 1.7, .78), (0, .25, 1.56), red, T, bevel=.12), cyl('Tank barrel', c, .2, 1.3, (0, -1.2, 1.55), steel, T, axis='Y', verts=20), cyl('Tank barrel ring', c, .26, .16, (0, -.75, 1.55), gold, T, axis='Y', verts=20)]
    bl = V.cone('Giant bell', c, .8, .26, 1.0, (0, -2.3, 1.55), gold); bl.parent = T; bl.rotation_euler = (math.pi / 2 * 1, 0, 0); bl.rotation_euler.x = math.pi / 2
    bl.rotation_euler = (-math.pi / 2, 0, 0); bl.scale = (1, 1, -1) if False else (1, 1, 1)
    rig.torus('Giant bell lip', c, .8, .07, (0, -2.8, 1.55), gold, T, rot=(math.pi / 2, 0, 0), seg=32, rseg=8); sphere('Giant bell clapper', c, .2, (0, -2.75, 1.5), color('Bell clapper', '6B4A12', metal=.6, rough=.3), T, segs=16); cyl('Giant bell dark', c, .7, .02, (0, -2.72, 1.55), color('Bell inside', '5A3B08'), T, axis='Y', verts=28)
    for k in range(10): a = k * math.tau / 10; sphere('Bell light', c, .045, (.86 * math.cos(a), -2.8, 1.55 + .86 * math.sin(a)), emit_mat('Bulb FFD24D', rig.srgb('FFD24D'), 5), T, segs=8)
    # hatch (Captain's side) and the donation hopper
    rig.torus('Tank hatch ring', c, .5, .06, (-.45, .45, 1.96), steel, T, seg=28)
    hx, hy = .6, -.2; H = [box('Hopper wall', c, (.68, .05, .5), (hx, hy - .3, 2.2), red, T), box('Hopper wall', c, (.68, .05, .5), (hx, hy + .3, 2.2), red, T), box('Hopper wall', c, (.05, .65, .5), (hx - .32, hy, 2.2), red, T), box('Hopper wall', c, (.05, .65, .5), (hx + .32, hy, 2.2), red, T),
                           box('Hopper inside', c, (.6, .56, .04), (hx, hy, 2.02), color('Hopper dark', '2A0508'), T)]
    for a, b, sx, sy in ((0, -.33, .76, .06), (0, .33, .76, .06), (-.35, 0, .06, .7), (.35, 0, .06, .7)): H.append(box('Hopper rim', c, (sx, sy, .07), (hx + a, hy + b, 2.46), gold, T))
    H.append(label(c, 'Hopper text', 'DONATIONS', (hx, hy - .335, 2.2), .125, white, T, rotation=FRONT)); H.append(label(c, 'Hopper text back', 'DONATIONS', (hx, hy + .335, 2.2), .125, white, T, rotation=(math.pi / 2, 0, math.pi)))
    rig.torus('Tank wreath', c, .28, .07, (0, -2.02, 1.02), green, T, rot=(math.pi / 2 - .3, 0, 0)); sphere('Tank wreath bow', c, .09, (0, -2.1, .78), color('Bow red', 'D62828'), T, segs=10)
    for s in (-1, 1):
        for k in range(12): sphere('Tank light', c, .045, (1.33 * s, -1.9 + .34 * k, 1.24), emit_mat('Bulb ' + ('FF4D4D', '4DFF88', 'FFD24D')[k % 3], rig.srgb(('FF4D4D', '4DFF88', 'FFD24D')[k % 3]), 5), T, segs=6)
        box('Tank flag pole', c, (.03, .03, 1.3), (.85 * s, 1.0, 2.5), gold, T); box('Tank flag', c, (.02, .6, .36), (.85 * s, 1.32, 2.95), white if s < 0 else red, T)
    for o in T.children_recursive: o['noclip'] = True
    for o in hull:
        del o['noclip']; o['solid'] = True
    return T


# ------------------------------------------------------------------ cast
def over(c, act, n, hexs, trim, lumpy=False):
    """a coat over the rig's torso and sleeves; returns its objects"""
    hv = rig.CAST[n].get('heavy'); tw, td, ad = (.78, .42, .34) if hv else (.6, .3, .3); T = act['Torso']; m, t, g = color('Coat ' + hexs, hexs, rough=.8), color('Coat trim ' + trim, trim, rough=.8), color('Bell gold', 'F6B21B', metal=.75, rough=.22)
    o = [box(n + ' coat', c, (tw + .07, td + .07, .63), (0, 0, .285), m, T, bevel=.03), box(n + ' coat hem', c, (tw + .09, td + .09, .07), (0, 0, .0), t, T), box(n + ' coat collar', c, (.34, td * .9, .08), (0, 0, .6), t, T, bevel=.02), box(n + ' coat placket', c, (.07, .02, .56), (0, -(td + .07) / 2 - .004, .3), t, T, bevel=0)]
    for k in range(4): o += [cyl(n + ' coat button', c, .024, .02, (s * .1, -(td + .07) / 2 - .012, .12 + .13 * k), g, T, axis='Y', verts=12) for s in (-1, 1)]
    for side in 'RL': o += [box(n + ' coat sleeve', c, (.34, ad + .045, .44), (0, 0, -.2), m, act['Arm' + side], bevel=.03), box(n + ' coat cuff', c, (.36, ad + .065, .08), (0, 0, -.42), t, act['Arm' + side])]
    if lumpy:
        L = empty(n + ' coat lump', c, (0, -td / 2, .22), T); o.append(L)
        for x, z, r in ((0, 0, .25), (-.22, .12, .13), (.23, -.07, .14), (.16, .2, .11), (-.2, -.12, .12)): sphere(n + ' coat bulge', c, r, (x, 0, z), m, L, scale=(1, .72, 1), segs=14)
    return o


def cap(c, act, n, hexs, tall=.2, plume=None):
    H = empty(n + ' cap', c, (0, 0, .33), act['Head']); gold = color('Bell gold', 'F6B21B', metal=.75, rough=.22); m = color('Cap ' + hexs, hexs)
    cyl(n + ' cap body', c, .212, tall, (0, 0, .03 + tall / 2), m, H, r2=.222, verts=28); cyl(n + ' cap band', c, .226, .055, (0, 0, .05), gold, H, verts=28); cyl(n + ' cap top', c, .232, .03, (0, 0, .03 + tall), gold, H, verts=28)
    box(n + ' cap visor', c, (.32, .17, .025), (0, -.24, .02), color('Visor', '14161A'), H, rot=(.28, 0, 0)); cyl(n + ' cap badge', c, .055, .02, (0, -.225, .1 + tall * .3), gold, H, axis='Y', verts=14)
    if plume: cyl(n + ' plume', c, .03, .26, (0, -.14, tall + .13), color('Plume ' + plume, plume), H, r2=.075)
    return H


def new_cast():
    h = rig.srgb
    army = dict(R1=('C8102E', 'toby', 'lowcut', 'E2B48F', 'FFFFFF'), R2=('D7263D', 'terry', 'waves', '5A3420', '1B7F4B'), R3=('A4161A', 'mrm', 'lowcut', 'B8784E', '3A86FF'), R4=('E63946', 'mir', 'lowcut', '8A5636', 'FFD23F'), R5=('B00020', 'toby', 'waves', 'C98F68', 'FF70A6'))
    for n, (shirt, fc, hair, skin, sash) in army.items():
        rig.SKIN[n] = h(skin); rig.CAST[n] = dict(face=fc, hair=hair, hair_col=h('1C130D'), shirt=h(shirt), sleeves='long', pants=h('1D2B53'), pants_kind='canvas', pants_len='long', shoes=h('15161A'), sole=h('0A0A0A'))
    rig.SKIN['Bell'] = h('D79B74'); rig.CAST['Bell'] = dict(face='mrm', hair='none', hair_col=h('FFFFFF'), shirt=h('C1121F'), sleeves='long', pants=h('F2EAD8'), pants_kind='canvas', pants_len='long', shoes=h('15161A'), sole=h('0A0A0A'), shoe_h=.2, tall=1.12)
    rig.SKIN['DeanPJ'] = rig.SKIN['Dean']; rig.CAST['DeanPJ'] = dict(rig.CAST['Dean'], shirt=h('4F86E8'), stripes=h('F2F6FF'), jacket=None, jacket_trim=None, tie=None, pants=h('4F86E8'), pants_kind='knit', checks=h('F2F6FF'), shoes=h('C9472F'), sole=h('8A2E1E'), slippers=True)
    for n, (skin, shirt, pants, fc, hair) in dict(S1=('8A5636', '22223B', '3D405B', 'terry', 'lowcut'), S2=('E2B48F', 'FF9F1C', '2E4A8F', 'toby', 'bedhead'), S3=('5A3420', '9B5DE5', 'E9D8A6', 'mir', 'waves')).items():
        rig.SKIN[n] = h(skin); rig.CAST[n] = dict(face=fc, hair=hair, hair_col=h('1C130D'), shirt=h(shirt), sleeves='long', pants=h(pants), pants_kind='canvas', pants_len='long', shoes=h('EFE6CF'), sole=h('FBFAF6'))
    cast = V.build_cast(['KC', 'Mir', 'Michael', 'Wayne', 'DeanPJ', 'Bell', *RN, 'S1', 'S2', 'S3'], {}); X = {}
    cc = lambda n: cast[n]['Root'].users_collection[0]; gold = color('Bell gold', 'F6B21B', metal=.75, rough=.22)
    for n in (*RN, 'S1', 'S2', 'S3'): cast[n]['Root']['qa_background_extra'] = True; cast[n]['Root']['qa_outfit_id'] = n + '-outfit'
    for n in RN:
        shirt, fc, hair, skin, sash = army[n]; c = cc(n); cap(c, cast[n], n, shirt, .16); T = cast[n]['Torso']
        box(n + ' belt', c, (.63, .33, .07), (0, 0, .06), color('Belt white', 'FFFFFF'), T); box(n + ' buckle', c, (.1, .02, .08), (0, -.175, .06), gold, T)
        box(n + ' sash', c, (.1, .02, .68), (0, -.16, .33), color('Sash ' + sash, sash), T, bevel=0, rot=(0, .72, 0))
        for s in (-1, 1):
            box(n + ' epaulette', c, (.26, .26, .05), (0, 0, .03), gold, cast[n]['Arm' + 'RL'[(s + 1) // 2]]); box(n + ' trouser stripe', c, (.012, .07, .46), (.152 * s, 0, -.26), gold, cast[n]['Leg' + 'RL'[(s + 1) // 2]], bevel=0)
        for k in range(3): cyl(n + ' button', c, .02, .02, (.16, -.158, .2 + .13 * k), gold, T, axis='Y', verts=10)
    c = cc('Bell'); a = cast['Bell']; T = a['Torso']; cap(c, a, 'Bell', 'C1121F', .34, 'FFFFFF'); wh = color('Moustache', 'FFFFFF')
    for s in (-1, 1):
        box('Bell moustache', c, (.13, .05, .05), (.062 * s, -.205, .155), wh, a['Head'], rot=(0, .3 * s, 0), bevel=.02); sphere('Bell moustache tip', c, .028, (.135 * s, -.195, .15), wh, a['Head'], segs=10)
        ar = a['Arm' + 'RL'[(s + 1) // 2]]; box('Bell epaulette', c, (.34, .34, .06), (0, 0, .035), gold, ar)
        for k in range(6): cyl('Bell fringe', c, .015, .08, (-.14 + .056 * k, -.17, -.01), gold, ar, verts=6)
        box('Bell boot cuff', c, (.32, .32, .05), (0, 0, -.38), gold, a['Leg' + 'RL'[(s + 1) // 2]])
        for k in range(4): cyl('Bell button', c, .024, .02, (.13 * s, -.158, .14 + .12 * k), gold, T, axis='Y', verts=12)
    for k in range(4): box('Bell frog', c, (.24, .015, .03), (0, -.155, .14 + .12 * k), gold, T, bevel=0)
    box('Bell belt', c, (.63, .33, .08), (0, 0, .04), wh, T); box('Bell buckle', c, (.13, .03, .1), (0, -.175, .04), gold, T)
    for k, hx in enumerate(('FFD23F', '3A86FF', '1B7F4B')): box('Bell medal ribbon', c, (.05, .02, .07), (.2 + .06 * k - .04, -.16, .5), color('Ribbon ' + hx, hx), T, bevel=0)
    # Dean's nightcap
    c = cc('DeanPJ'); H = empty('Nightcap', c, (0, .02, .33), cast['DeanPJ']['Head']); nb, nw = color('Nightcap blue', '3A6FE0'), color('Nightcap white', 'FFFFFF')
    cyl('Nightcap body', c, .215, .3, (0, 0, .13), nb, H, r2=.09); cyl('Nightcap tip', c, .085, .3, (.12, .02, .3), nb, H, r2=.02, rot=(0, 1.9, 0)); cyl('Nightcap brim', c, .235, .075, (0, 0, .0), nw, H); sphere('Nightcap ball', c, .07, (.27, .03, .24), nw, H, segs=10)
    # Wayne: lumpy coat, then the recruit uniform
    w = cast['Wayne']; c = cc('Wayne'); X['coat'] = over(c, w, 'Wayne', 'B8793A', '6B4423', lumpy=True); X['uni'] = over(c, w, 'Wayne', 'C8102E', 'F6B21B'); X['tiny'] = cap(c, w, 'Wayne tiny', 'C8102E', .14); X['tiny'].scale = (.62,) * 3
    X['lump'] = next(o for o in X['coat'] if o.type == 'EMPTY')
    # S1 is the hoodie thief
    c = cc('S1'); s = cast['S1']; hood = color('Hoodie', '22223B'); sphere('S1 hood', c, .25, (0, .05, .22), hood, s['Head'], scale=(1, .95, 1.1), segs=18); box('S1 mask', c, (.36, .03, .1), (0, -.2, .1), hood, s['Head'])
    X['glasses'] = [o for o in cast['Michael']['Root'].children_recursive if any(k in o.name.lower() for k in ('glass', 'lens', 'frame', 'temple'))]
    for n in ('Bell', *RN): X['bell ' + n] = handbell(cc(n), n + ' handbell', cast[n].hand('L')); X['bell ' + n].location = (0, 0, -.12)
    X['bellR Bell'] = handbell(cc('Bell'), 'Bell right handbell', cast['Bell'].hand('R')); X['bellR Bell'].location = (0, 0, -.12)
    X['bell Wayne'] = handbell(cc('Wayne'), 'Wayne handbell', w.hand('L')); X['bell Wayne'].location = (0, 0, -.12)
    for n, x in cast.items(): V.mark_actor(x, n)
    for k, v in X.items():
        for o in (v if isinstance(v, list) else [v]):
            if k.startswith('bell'): nc(o)
    return cast, X


def toy_army(c):
    """background ranks: cheap blocky ringers, three collections with their own bell rhythm, drawn as collection instances"""
    protos = []; red = ('C8102E', 'D7263D', 'A4161A'); skin = ('E2B48F', '7A4A2B', 'B8784E'); gold = color('Bell gold', 'F6B21B', metal=.75, rough=.22)
    for k in range(3):
        pc = bpy.data.collections.new('Toy ringer %d' % k); m = color('Toy red ' + red[k], red[k]); sk = color('Toy skin ' + skin[k], skin[k]); bk = color('Toy black', '15161A')
        o = empty('Toy ringer root %d' % k, pc, (0, 0, 0))
        box('Toy torso', pc, (.6, .3, .6), (0, 0, .9), m, o); box('Toy belt', pc, (.62, .32, .07), (0, 0, .66), color('Belt white', 'FFFFFF'), o)
        for s in (-1, 1): box('Toy leg', pc, (.28, .3, .6), (.15 * s, 0, .3), color('Toy navy', '1D2B53'), o); box('Toy boot', pc, (.3, .34, .16), (.15 * s, -.01, .08), bk, o); box('Toy epaulette', pc, (.28, .28, .05), (.45 * s, 0, 1.22), gold, o)
        cyl('Toy head', pc, .19, .36, (0, 0, 1.39), sk, o, verts=18); cyl('Toy cap', pc, .22, .2, (0, 0, 1.64), m, o, verts=18); cyl('Toy cap band', pc, .228, .05, (0, 0, 1.56), gold, o, verts=18); box('Toy visor', pc, (.3, .15, .02), (0, -.23, 1.54), bk, o, rot=(.25, 0, 0))
        for s in (-1, 1): sphere('Toy eye', pc, .026, (.07 * s, -.185, 1.42), bk, o, segs=8)
        box('Toy mouth', pc, (.1, .02, .035), (0, -.187, 1.31), bk, o)
        ar = box('Toy arm', pc, (.28, .28, .6), (-.45, 0, .9), m, o); e = empty('Toy ring arm %d' % k, pc, (.45, 0, 1.2), o); box('Toy arm', pc, (.28, .28, .6), (0, 0, -.3), m, e)
        cb = V.cone('Toy bell', pc, .12, .045, .19, (0, .13, -.67), gold); cb.parent = e; cb.rotation_euler = (math.pi / 2, 0, 0)
        e.name = 'Toy ring arm %d' % k; protos.append((pc, e)); pc['toy'] = True
    def put(x, y, k, win, yaw=0.):
        i = bpy.data.objects.new('Toy rank', None); i.instance_type = 'COLLECTION'; i.instance_collection = protos[k % 3][0]; c.objects.link(i); i.location = (x, y, 0); i.rotation_euler.z = yaw; i['noclip'] = True; i.empty_display_size = .1
        V.show_window(i, win, END); return i
    W_LAWN = [(at('L07'), nxt('L07')), (at('L09b'), W2), (at('L11'), nxt('L12b'))]; rnd = random.Random(2)
    for r in range(4):
        for j in range(-5, 6):
            x = 1.75 * j + (.8 if r % 2 else 0); y = 2.6 + 1.7 * r
            if abs(x) < 2.0 and y < 4.7: continue
            put(LX + x + rnd.uniform(-.08, .08), y, r + j, W_LAWN)
    for r in range(3):
        for j in range(-3, 4):
            x = TANKX + 1.5 * j + (.5 if r % 2 else 0); y = 8.6 + 1.5 * r
            if abs(x - TANKX) < 2.0: continue
            put(x, y, r + j, [(1, HOOK), (W2, nxt('L10')), LOOP])
    for r in range(3):
        for j in range(-4, 5):
            x = 1.35 * j + (.6 if r % 2 else 0); y = 1.0 + 1.2 * r
            if abs(x) < 2.1 and y > 1.2: continue
            put(MX + x, y, r + j, [(RUN - 4, END - 3)])
    return protos


# ------------------------------------------------------------------ lenses
m_ = lambda p, q, l: dict(set='mall', fixed=((MX + p[0], p[1], p[2]), (MX + q[0], q[1], q[2]), l))
w_ = lambda p, q, l: dict(set='lawn', fixed=((LX + p[0], p[1], p[2]), (LX + q[0], q[1], q[2]), l))
u_ = lambda p, q, l: dict(set='lounge', fixed=(p, q, l))
d_ = lambda p, q, l: dict(set='dining', fixed=((DX + p[0], p[1], p[2]), (DX + q[0], q[1], q[2]), l))
CASTREF = {}
def chase(pos, tgt, lens):
    """travelling lens beside Wayne in the hook"""
    def fn(f, t):
        x = A.cur(CASTREF['Wayne']['Root'], 'location', min(max(f, 41), 79)); w = f / 30.
        return Vector((x[0] + pos[0], x[1] + pos[1], pos[2])) + Vector((.03 * math.sin(w * 2.3), .02 * math.sin(w * 1.7), .025 * math.sin(w * 2.9))), Vector((x[0] + tgt[0], x[1] + tgt[1], tgt[2]))
    return dict(track=fn, lens=lens, set='lounge')


SHOTS = {
    'L01': [(WIDE, 'Wayne', None, u_((.3, -6.0, 1.35), (-.35, 1.5, 1.85), 21)), (TRACK, 'Wayne', None, chase((-2.5, -2.3, 1.45), (.75, .15, 1.15), 25)), (WIDE, 'Bell', None, u_((1.25, -3.9, 3.0), (-.6, 3.6, 2.05), 22))],
    'L02': [(WIDE, 'Michael', None, m_((-.1, -6.0, 1.45), (-.05, -1.4, 1.5), 23)), (ECU, 'Michael', None, m_((-.35, -3.4, 1.5), (-.6, -1.6, 1.28), 36)), (WIDE, 'Michael', None, m_((.2, -6.1, 2.7), (.0, -.8, 1.15), 22))],
    'L02b': [(TRACK, 'Bell', None, m_((2.7, -5.2, 1.5), (3.35, -.6, 1.3), 25)), (ECU, 'Bell', None, m_((4.0, -2.7, 1.72), (4.6, -.4, 1.52), 36)), (TRACK, 'Bell', None, m_((3.3, -4.2, 1.5), (3.6, -.5, 1.28), 23)), (WIDE, 'Bell', None, m_((2.2, -5.0, 1.3), (3.55, -.5, 1.35), 27))],
    'L03': [(TRACK, 'KC', None, m_((-6.2, 1.5, 1.45), (-6.7, 4.7, 1.2), 30)), (ECU, 'Mir', None, m_((-2.75, 2.3, 1.5), (-2.3, 4.7, 1.35), 33)), (TRACK, 'Michael', None, m_((2.95, 1.3, 1.45), (2.62, 4.7, 1.25), 27))],
    'L03b': [(WIDE, 'Wayne', None, m_((1.1, -6.1, 1.35), (2.5, -.8, 1.15), 25)), (TRACK, 'Wayne', None, m_((2.2, -5.2, 1.25), (2.8, -.8, 1.12), 27))],
    'L04': [(WIDE, 'Wayne', None, u_((.3, -6.6, 1.45), (1.15, -2.0, 1.35), 23)), (TRACK, 'Wayne', None, u_((1.35, -5.5, 1.35), (1.0, -2.5, 1.18), 29)), (ECU, 'Wayne', None, u_((.75, -4.25, 1.45), (1.08, -2.5, 1.3), 36))],
    'L04b': [(TRACK, 'KC', None, u_((-.75, -5.5, 1.45), (-1.3, -2.4, 1.2), 32))],
    'L05': [(WIDE, 'Michael', None, u_((-.6, -5.7, 1.4), (.2, -1.7, 1.25), 28)), (ECU, 'Michael', None, u_((.5, -3.15, 1.45), (-.13, -1.4, 1.3), 36))],
    'L05b': [(TRACK, 'Mir', None, u_((-3.1, -4.6, 1.35), (-4.15, -1.4, 1.2), 28)), (ECU, 'Mir', None, u_((-3.55, -3.15, 1.4), (-4.15, -1.35, 1.1), 34))],
    'L05c': [(TRACK, 'Wayne', None, u_((1.3, -5.3, 1.35), (1.08, -2.5, 1.2), 33)), (WIDE, 'Wayne', None, u_((.1, -4.9, .45), (.95, -2.55, .85), 26))],
    'L06': [(TRACK, 'Michael', None, u_((.3, -4.5, 1.25), (-.15, -1.5, 1.12), 29)), (ECU, 'Michael', None, u_((.25, -3.15, 1.48), (-.13, -1.4, 1.34), 36))],
    'L06b': [(TRACK, 'Wayne', None, u_((1.55, -4.6, 1.4), (1.08, -2.5, 1.22), 31)), (WIDE, 'Wayne', None, u_((.7, -6.95, 1.6), (.85, -2.2, 1.35), 23)), (TRACK, 'Michael', None, u_((-.1, -6.4, 1.45), (-.75, -1.7, 1.3), 26))],
    'L07': [(WIDE, 'Bell', None, w_((2.1, -5.4, 3.5), (-.3, 2.0, 2.15), 21)), (TRACK, 'Bell', None, w_((-1.0, -1.5, 2.9), (-.45, 1.95, 2.95), 32)), (WIDE, 'Bell', None, w_((3.0, -5.4, .6), (-.45, 1.2, 1.95), 20))],
    'L07b': [(ECU, 'Mir', None, u_((-2.95, 8.4, 1.8), (-3.32, 5.4, 1.5), 34)), (WIDE, 'Mir', None, u_((-2.6, 10.6, 2.0), (-3.75, 5.6, 1.8), 28))],
    'L08': [(WIDE, 'Michael', None, u_((.2, -6.1, 1.55), (-.8, 1.5, 1.9), 21)), (TRACK, 'Michael', None, u_((.1, -6.9, 1.8), (.1, -1.6, 1.3), 23)), (ECU, 'Michael', None, u_((-.36, -5.0, 1.2), (-.46, -3.1, .98), 34))],
    'L08b': [(TRACK, 'Wayne', None, u_((.72, -5.4, 1.2), (.98, -2.8, .98), 31)), (WIDE, 'Mir', None, u_((1.25, -6.0, 1.3), (1.46, -2.4, 1.1), 28))],
    'L09': [(WIDE, 'DeanPJ', None, d_((2.7, -2.2, 1.9), (.6, 1.0, 1.35), 28)), (ECU, 'DeanPJ', None, d_((2.35, -.8, 1.95), (.95, .52, 1.5), 32)), (TRACK, 'KC', None, u_((-2.3, -4.7, 1.25), (-1.98, -1.65, 1.05), 31))],
    'L09b': [(ECU, 'Bell', None, w_((.35, -1.1, 2.95), (-.45, 1.95, 3.0), 32)), (WIDE, 'Bell', None, w_((3.4, -5.6, 1.5), (-.1, .2, 1.8), 23)), (TRACK, 'KC', None, u_((-.45, -6.9, 1.6), (-.6, 1.5, 1.9), 21))],
    'L10': [(ECU, 'KC', None, u_((-2.1, -3.65, 1.5), (-1.98, -1.6, 1.2), 33)), (TRACK, 'Bell', None, m_((3.3, -4.2, 1.5), (3.6, -.5, 1.28), 23)), (WIDE, 'KC', None, u_((.0, -6.2, 1.45), (.15, -2.2, 1.4), 25))],
    'L11': [(TRACK, 'KC', None, w_((3.2, -1.6, 1.25), (2.35, -6.0, 1.35), 24)), (WIDE, 'KC', None, w_((5.4, 1.1, 1.9), (1.7, -2.5, 2.0), 22)), (TRACK, 'KC', None, w_((2.9, 4.5, 3.7), (.55, .75, 2.65), 28)), (WIDE, 'Bell', None, w_((1.7, -4.6, 2.5), (.2, 1.3, 2.3), 25))],
    'L12': [(TRACK, 'Bell', None, w_((.1, -7.0, 1.5), (-.1, -2.7, 1.45), 27)), (ECU, 'Bell', None, w_((-.35, -4.75, 1.65), (-.95, -2.7, 1.5), 34)), (TRACK, 'Wayne', None, w_((.2, -6.0, 1.95), (.5, -2.75, 1.28), 30))],
    'L12b': [(ECU, 'KC', None, w_((1.3, -4.5, 1.45), (1.8, -2.4, 1.32), 34))],
    'L13': [(WIDE, 'Wayne', None, m_((2.8, -6.0, 1.4), (3.42, -.5, 1.3), 25)), (TRACK, 'Wayne', None, m_((3.9, -3.7, 1.45), (4.6, -.5, 1.25), 30)), (WIDE, 'Wayne', None, m_((2.6, -7.8, 1.3), (2.85, .5, 1.6), 21))],
}
SPLIT = {'L01': (41, 80), 'L02': (at('L02', .36), at('L02', .70)), 'L02b': (at('L02b', .28), COIN - 8, AGAIN - 10), 'L03': (at('L03', .285), at('L03', .55)), 'L03b': (GRAB - 17,), 'L04': (at('L04', .36), at('L04', .70)), 'L05': (at('L05', .5),), 'L05b': (at('L05b', .55),),
         'L05c': (SLEEVE - 6,), 'L06': (at('L06', .5),), 'L06b': (BURST - 2, BURST + 27), 'L07': (at('L07', .34), at('L07', .70)), 'L07b': (at('L07b', .55),), 'L08': (COUCH, COUCH + 32), 'L08b': (at('L08b', .56),), 'L09': (at('L09', .36), at('L09', .70)),
         'L09b': (at('L09b', .68), W2), 'L10': (FB0, FB1), 'L11': (at('L11', .33), DUNK - 16, DUNK + 13), 'L12': (at('L12', .25), HAT - 8), 'L13': (MISSING - 2, RUN - 4)}
STUNT = ('L01', 'L03b', 'L06b', 'L08', 'L09b', 'L11', 'L13')
SETS = {'lounge': dict(kind='interior'), 'mall': dict(kind='interior'), 'dining': dict(kind='interior'), 'lawn': dict(kind='exterior')}
CUTS = lambda lid: [ROWS[lid]['f0'] if lid != 'L01' else 1, *SPLIT.get(lid, ()), nxt(lid)]


PTS = {  # soldiers on the snow, found with a visibility search on the built scene (in frame, unblocked, clear of the tank)
    ('L07', 1): [(-1.2, 4.5), (1.2, 5.7)], ('L07', 2): [(-2.3, -.6), (1.7, 4.5)], ('L09b', 0): [(-2.4, 4.4), (-2.8, 6.0)], ('L09b', 1): [(-2.4, -.4), (1.2, 4.5)],
    ('L11', 0): [(3.85, -7.8), (.8, -6.0)], ('L11', 1): [(-1.2, -2.8), (-1.6, -5.6), (.75, -4.9)], ('L11', 2): [(-2.45, -.8), (.8, -2.9), (-.8, -5.2)], ('L11', 3): [(2.4, 3.2), (1.2, 4.6), (2.0, 6.1)],
    ('L12', 0): [(2.4, 2.4), (2.0, 4.8)], ('L12', 1): [(-2.45, -.8), (-2.0, 4.5), (-6.0, 4.8)], ('L12', 2): [(2.4, 2.4), (2.4, -.4), (3.1, 5.2)], ('L12b', 0): [(2.4, 3.6), (1.6, 5.2), (4.4, 1.6)]}


def clear_toys(scene, cov):
    """background ranks step aside in a shot when they stand on a soldier or between the lens and a soldier"""
    toys = [o for o in scene.objects if o.name.startswith('Toy rank') and o.location.x > 100]; gone = {o: [] for o in toys}; n = 0
    for s in cov.shots:
        lid, k = s.get('ctx', s.get('context', '')).rsplit(' ', 1) if ' ' in s.get('ctx', s.get('context', '')) else ('', '0')
        pts = [Vector((LX + x, y, 0)) for x, y in PTS.get((lid, int(k) - 1), ())]
        if not pts: continue
        scene.frame_set((s['f0'] + s['f1']) // 2); c = bpy.data.objects[s['camera']].matrix_world.translation.copy(); c.z = 0
        for o in toys:
            q = Vector((o.location.x, o.location.y, 0))
            for p in pts:
                d = p - c; u = max(0, min(1, (q - c).dot(d) / d.length_squared)); near = (q - (c + d * u)).length
                if (q - p).length < 1.35 or (near < .7 and u < .99): gone[o].append((s['f0'], s['f1'])); n += 1; break
    for o, ws in gone.items():
        for a, b in ws:
            was = o.hide_render
            for ch in ('hide_render', 'hide_viewport'):
                scene.frame_set(b); v = getattr(o, ch); A.key(o, ch, a, True, 'CONSTANT'); A.key(o, ch, b, v, 'CONSTANT')
    print('TOYS stepped aside', n, flush=True)


def flank(lid, k, spots):
    """ground points seen by shot k of a line: spots = [(screen x in -1..1, distance)]"""
    if (lid, k) in PTS: return [(LX + x, y) for x, y in PTS[lid, k]]
    p, q, l = SHOTS[lid][k][3]['fixed']; p, q = Vector(p), Vector(q); fw = q - p; fw.z = 0; fw.normalize(); rt = Vector((fw.y, -fw.x, 0)); tx = 10.125 / l
    return [(p.x + fw.x * d + rt.x * sx * d * tx, p.y + fw.y * d + rt.y * sx * d * tx) for sx, d in spots]


# ------------------------------------------------------------------ blocking
RING = []                                # (actor, f0, f1) while that hand bell rings
HUG = dict(ArmR=(-62, 0, 34), ArmL=(-62, 0, -34))
SALUTE = dict(ArmR=(-60, 0, 54), ArmL=(-6, 4, 0), Torso=(-3, 0, 0), Head=(0, 0, 0))     # hand on heart
OUT = dict(ArmL=(-95, 0, 0))


def blocking():
    global RING
    S = []; L = lambda p: (p[0], p[1], 0); M = lambda x, y: (MX + x, y); G = lambda x, y: (LX + x, y)
    st = lambda p, q=None, yaw=None, **k: dict(kind=k.pop('kind', 'stand'), p0=L(p), yaw=yaw if yaw is not None else (face(p, q) if q else 0), **k)
    go = lambda kind, p, q, **k: dict(kind=kind, p0=L(p), p1=L(q), **k)
    flail = dict(ArmR=(-122, 50, 0), ArmL=(-82, -50, 0)); scared = dict(ArmR=(-118, -20, 0), ArmL=(-118, 20, 0))
    def seg(a, b, sid, m):
        S.append((a, b, sid, m))
    # ---- L01 hook: the tank is through the lounge wall
    c = CUTS('L01'); ringer = lambda: dict(OUT)
    capt = lambda: dict(kind='stand', p0=(TANKX - .45, 5, 0), yaw=0, z=1.42, pose=dict(ArmR=(-150, -14, 0), ArmL=(-95, 0, 0)))
    TWO.extend([(1, HOOK), (at('L07'), nxt('L07')), (at('L11'), DUNK), (RUN - 4, END - 3), (W2, CUTS('L10')[1]), (CUTS('L10')[2], nxt('L10'))]); RING.extend([('Bell', W2, CUTS('L10')[1]), ('Bell', CUTS('L10')[2], nxt('L10'))])
    seg(c[0], c[1], 'lounge', dict(Wayne=go('sprint', (-.35, .3), (-.1, -3.35), linear=True, pose=HUG), KC=go('sprint', (1.6, 1.0), (1.55, -2.5), linear=True), Mir=go('sprint', (-1.95, 1.0), (-1.75, -2.7), linear=True, pose=flail), Michael=go('sprint', (-3.2, 2.2), (-3.0, -1.2), linear=True, pose=scared), Bell=capt(),
                                   R1=go('run', (-2.75, 4.9), (-2.9, 2.4), linear=True, pose=ringer()), R2=go('run', (1.9, 4.6), (1.5, 2.2), linear=True, pose=ringer())))
    seg(c[1], c[2], 'lounge', dict(Wayne=go('sprint', (3.6, -2.7), (-3.0, -2.85), linear=True, pose=HUG), R1=go('sprint', (5.35, -2.08), (-1.15, -2.2), linear=True, pose=ringer()), R2=go('sprint', (5.75, -3.45), (-.75, -3.6), linear=True, pose=ringer()), Bell=capt()))
    seg(c[2], c[3], 'lounge', dict(Bell=capt(), R1=go('walk', (-2.65, 3.0), (-2.5, .4), pose=ringer()), R2=go('walk', (1.7, 3.0), (1.55, .4), pose=ringer()), R3=go('walk', (-2.75, 4.7), (-2.7, 2.1), pose=ringer()), R4=go('walk', (1.95, 4.7), (1.75, 2.3), pose=ringer()), R5=st((-4.0, 1.7), yaw=15, pose=ringer())))
    for n in ('Bell', *RN): RING.append((n, 1, HOOK - 3))
    # ---- L02 mall: Michael runs Secret Santa
    c = CUTS('L02'); Mk, Kc, Mr, Wy = M(-.6, -1.6), M(.65, -1.15), M(-1.95, -1.1), M(1.75, -1.75); BP = M(4.6, -.4)
    sh = lambda a, b: dict(S1=go('walk', M(-7.6, .9), M(-5.2, .9)), S2=go('walk', M(6.4, 4.3), M(3.6, 4.2)), S3=go('walk', M(-3.4, 1.1), M(-5.0, 4.2)))
    bell = lambda **k: st(BP, yaw=-14, pose=dict(dict(ArmL=(-100, 0, 0)), **k))
    seg(c[0], c[1], 'mall', dict(Michael=st(Mk, yaw=2, pose=dict(ArmR=(-158, -10, 0))), KC=st(Kc, Mk), Mir=st(Mr, Mk), Wayne=st(Wy, Mk), Bell=bell(), **sh(0, 0)))
    seg(c[1], c[2], 'mall', dict(Michael=st(Mk, yaw=10, pose=dict(ArmR=(-96, -26, 0), ArmL=(-96, 26, 0))), KC=st(Kc, Mk), Mir=st(Mr, Mk), Wayne=st(Wy, Mk), Bell=bell()))
    seg(c[2], c[3], 'mall', dict(Michael=st(Mk, yaw=4, pose=dict(ArmR=(-134, 0, 36), ArmL=(-134, 0, -36))), KC=go('sprint', M(1.0, -.9), M(3.0, 1.5)), Mir=go('sprint', M(-2.2, -1.0), M(-5.0, -.3)), Wayne=go('run', M(2.2, -2.6), M(3.4, -4.1)), Bell=bell(), S2=go('walk', M(5.4, 4.3), M(3.0, 4.2)), S3=go('walk', M(-3.4, 1.1), M(-4.4, 2.6))))
    # ---- L02b the rule: money goes in, the bell stops
    c = CUTS('L02b'); KB, WB, MB = M(2.58, -.78), M(1.15, -1.85), M(.7, .1); drop = dict(ArmR=(-78, 0, 18))
    crew = lambda **k: dict(dict(KC=st(KB, KET), Wayne=st(WB, KET, pose=dict(Torso=(12, 0, 0))), Mir=st(MB, KET), S2=go('walk', M(6.8, 4.2), M(4.8, 4.2))), **k)
    seg(c[0], c[1], 'mall', crew(KC=go('walk', M(2.0, -.5), KB), Bell=bell()))
    seg(c[1], c[2], 'mall', crew(Bell=bell()))
    seg(c[2], c[3], 'mall', crew(KC=st(KB, KET, pose=drop), Bell=st(BP, yaw=-14, pose=dict(SALUTE, ArmL=(-60, 0, 0)))))
    seg(c[3], c[4], 'mall', crew(Bell=bell(), KC=st(KB, KET)))
    RING += [('Bell', at('L02'), COIN + 2), ('Bell', AGAIN - 4, nxt('L02b'))]
    # ---- L03 montage
    c = CUTS('L03'); KS, RS, MS = M(-6.7, 4.7), M(-2.3, 4.7), M(2.3, 4.7)
    seg(c[0], c[1], 'mall', dict(KC=st(KS, yaw=4, pose=dict(ArmR=(-98, 16, 0), ArmL=(-30, -20, 0)))))
    seg(c[1], c[2], 'mall', dict(Mir=st(RS, yaw=-8, pose=dict(ArmR=(-128, 0, 30), ArmL=(-160, 0, -30), Head=(-6, 0, 12)))))
    seg(c[2], c[3], 'mall', dict(Michael=st(MS, yaw=4, pose=dict(ArmR=(-30, 14, 0), ArmL=(-18, -84, 0)))))
    # ---- L03b the theft: Captain Bell ties his boot
    c = CUTS('L03b'); WG = M(2.55, -1.05); tie = lambda: dict(kind='crouch', p0=L(BP), yaw=142, pose=dict(ArmL=(-40, 0, 0), ArmR=(-44, 0, 0), Torso=(58, 0, 0)))
    seg(c[0], c[1], 'mall', dict(Wayne=go('walk', M(1.0, .5), WG, pose=dict(Torso=(16, 0, 0), ArmR=(-50, 0, 24), ArmL=(-50, 0, -24))), Bell=tie(), S3=go('walk', M(-1.5, 1.2), M(-3.4, .9))))
    seg(c[1], GRAB + 7, 'mall', dict(Wayne=st(WG, yaw=34, pose=dict(ArmR=(-70, 0, 30), ArmL=(-72, -22, 0), Torso=(8, 0, 0), Head=(0, 0, -28))), Bell=tie()))
    seg(GRAB + 7, c[2], 'mall', dict(Wayne=go('sprint', WG, M(2.4, -3.0), linear=True, pose=HUG), Bell=st(BP, KET, pose=dict(ArmL=(-40, -20, 0), ArmR=(-60, 20, 0)))))
    RING.append(('Bell', at('L03b') - 60, at('L03b') - 59))
    # ---- L04 - L06 lounge: the lumpy coat
    c = CUTS('L04'); wrap = dict(ArmR=(-56, 0, 14), ArmL=(-56, 0, -14)); arrive = at('L04', .52)
    M5 = (-.15, -1.4)
    kids = lambda q, **k: dict(dict(KC=st(K4, q, pose=wrap), Michael=st(M5, q), Mir=st(R4, q), Wayne=st(W4, yaw=-6)), **k)
    seg(c[0], arrive, 'lounge', kids(W4, Wayne=go('walk', (3.1, -1.35), W4, pose=dict(ArmR=(-28, 34, 0), ArmL=(-28, -34, 0)))))
    seg(arrive, c[3], 'lounge', kids(W4, Wayne=st(W4, yaw=-10, pose=dict(ArmR=(-64, -30, 0), ArmL=(-50, 30, 0)))))
    seg(at('L04b'), nxt('L04b'), 'lounge', kids(W4, KC=st(K4, yaw=26, pose=dict(ArmR=(-72, -20, 0), ArmL=(-22, 30, 0)))))
    seg(at('L05'), nxt('L05'), 'lounge', kids(M5, Michael=st(M5, yaw=30), Wayne=st(W4, M5)))
    under = dict(ArmR=(-146, -10, 0), ArmL=(-40, -20, 0), Torso=(16, 0, 0), Head=(10, 0, -18)); RC = (-4.12, -1.4)
    seg(at('L05b'), nxt('L05b'), 'lounge', kids(RC, Mir=st(RC, yaw=14, pose=under)))
    seg(at('L05c'), nxt('L05c'), 'lounge', kids(W4, Wayne=st(W4, yaw=-12, pose=dict(ArmR=(-92, 0, -14), ArmL=(-70, 24, 0), Torso=(-6, 0, 0)))))
    seg(at('L06'), PICK + 6, 'lounge', kids(W4, Michael=st(M5, yaw=12, pose=dict(Torso=(46, 0, 0), ArmR=(-70, 0, 0), ArmL=(-10, -18, 0), Head=(-8, 0, 0))), Wayne=st(W4, M5)))
    hf = at('L06', .72)
    seg(PICK + 6, hf, 'lounge', kids(W4, Michael=st(M5, yaw=14, pose=dict(ArmR=(-118, 0, 8), ArmL=(-60, 24, 0))), Wayne=st(W4, yaw=-8, pose=dict(ArmR=(-120, 0, 44), ArmL=(-40, 10, 0)))))
    seg(hf, nxt('L06'), 'lounge', kids(W4, Michael=st(M5, yaw=20, pose=dict(ArmR=(-98, 0, -20), ArmL=(-128, -14, 0), Torso=(8, 0, 0))), Wayne=st(W4, yaw=-8, pose=dict(ArmR=(-120, 0, 44), ArmL=(-40, 10, 0)))))
    seg(at('L06b'), BURST, 'lounge', kids(W4, Wayne=st(W4, yaw=-4, pose=dict(HUG, Torso=(4, 0, 0)))))
    rec = lambda p, q: dict(kind='flinch', p0=L(p), yaw=face(p, q), at=0)
    cf = CUTS('L06b')
    seg(BURST, cf[2], 'lounge', kids(W4, Wayne=st(W4, yaw=0, pose=dict(ArmR=(-150, -40, 0), ArmL=(-150, 40, 0), Torso=(-12, 0, 0))), KC=rec(K4, W4), Michael=rec(M5, W4), Mir=rec(R4, W4)))
    seg(cf[2], cf[3], 'lounge', kids((-.5, -7), Michael=st(M5, yaw=-6, pose=scared), KC=st(K4, yaw=6), Mir=st((-2.95, -1.3), yaw=10, pose=flail), Wayne=st(W4, yaw=-10, pose=HUG)))
    # ---- L07 the Donation Army
    c = CUTS('L07'); capL = lambda **k: dict(dict(kind='stand', p0=L(G(-.45, TANKY + .45)), yaw=0, z=1.42, pose=dict(ArmR=(-118, 0, 34), ArmL=(-95, 0, 0))), **k)
    def ranks(lid, k, spots, **kw):
        out = {}
        for n, p in zip(RN, flank(lid, k, spots)): out[n] = st(p, yaw=kw.get('yaw', 0), pose=dict(kw.get('pose', OUT)))
        return out
    seg(c[0], c[1], 'lawn', dict(Bell=capL(), **ranks('L07', 0, [(-.82, 6.3), (.8, 7.4), (-.9, 7.8), (.66, 9.4)])))
    seg(c[1], c[2], 'lawn', dict(Bell=capL(pose=dict(ArmR=(-104, 0, 36), ArmL=(-120, 0, 0))), **ranks('L07', 1, [(-.8, 7.6), (.84, 7.4), (.66, 9.4)])))
    seg(c[2], c[3], 'lawn', dict(Bell=capL(pose=dict(ArmR=(-96, 0, -6), ArmL=(-130, 0, 0))), **ranks('L07', 2, [(-.85, 8.2), (.9, 6.4), (-.9, 6.0)])))
    for n in ('Bell', *RN): RING.append((n, at('L07'), nxt('L07')))
    # ---- L07b squashed at the window (seen from outside)
    RW, MW, KW = (-3.3, 5.33), (-4.66, 5.2), (-4.0, 4.3); press = dict(ArmR=(-106, 0, 0), ArmL=(-134, 0, 0), Torso=(2, 0, 0), Head=(0, 0, 0))
    seg(at('L07b'), nxt('L07b'), 'lounge', dict(Mir=st(RW, yaw=180, pose=press), Michael=st(MW, yaw=172, pose=dict(ArmR=(-30, 10, 0), ArmL=(-30, -10, 0))), KC=st(KW, yaw=180, pose=dict(ArmR=(-20, 0, 0), ArmL=(-20, 0, 0)))))
    # ---- L08 the ringing hits the dorm
    c = CUTS('L08')
    seg(c[0], c[1], 'lounge', dict(Michael=go('sprint', (-.6, 1.2), (-.5, -2.0), linear=True, pose=scared), Mir=go('sprint', (-2.2, 1.2), (-2.0, -1.7), linear=True, pose=flail), KC=go('sprint', (1.3, .8), (1.15, -2.4), linear=True), Wayne=go('sprint', (-3.95, .8), (-3.5, -2.3), linear=True, pose=HUG)))
    COWER = dict(ArmR=(-158, 16, 0), ArmL=(-158, -16, 0), Torso=(24, 0, 0), Head=(-20, 0, 0)); dk = lambda p, yaw=0, **k: dict(kind='crouch', p0=L(p), yaw=yaw, pose=dict(COWER), **k); cr = lambda p, yaw=0, **k: dict(kind='crouch', p0=L(p), yaw=yaw, **k)
    PEEK = dict(ArmR=(-60, 10, 0), ArmL=(-158, -16, 0), Torso=(16, 0, 0), Head=(-14, 0, 24)); md = c[1] + 15
    seg(c[1], md, 'lounge', dict(Michael=dk(M8), KC=dk(K8, 8), Wayne=dk(W8, -6), Mir=dk(R8, -12)))
    seg(md, c[2], 'lounge', dict(Michael=dk(M8, 6), KC=cr(K8, -10, pose=PEEK), Wayne=cr(W8, 8, pose=PEEK), Mir=dk(R8, 4)))
    seg(c[2], c[3], 'lounge', dict(Michael=cr(M8, 0, pose=dict(ArmR=(-150, 0, 40), ArmL=(-150, 0, -40), Torso=(30, 0, 0), Head=(-22, 0, 0))), KC=cr(K8, 8), Wayne=cr(W8, -6), Mir=cr(R8, -12)))
    show = dict(ArmR=(-78, 0, 24), ArmL=(-78, 0, -24), Torso=(24, 0, 0), Head=(-18, 0, 10))
    hb = c8 = at('L08b', .4); seg(at('L08b'), hb, 'lounge', dict(Wayne=cr(W8, -10, pose=dict(show, ArmR=(-92, 0, 24), ArmL=(-92, 0, -24))), KC=cr(K8, 8), Michael=cr(M8), Mir=cr(R8, -20)))
    seg(hb, nxt('L08b'), 'lounge', dict(Wayne=cr(W8, 4, pose=show), KC=cr(K8, 8), Michael=cr(M8), Mir=cr(R8, -20, pose=dict(ArmR=(-150, 14, 0), ArmL=(-150, -14, 0), Torso=(22, 0, 0), Head=(-16, 0, 0)))))
    for n in RN: RING.append((n, at('L09b'), BIG - 4))
    # ---- L09 the phone call, seen from both ends
    c = CUTS('L09'); ear = dict(ArmR=(-90, 0, 40)); d0 = (DX + .9, .6)
    hd = c[0] + 17; seg(c[0], hd, 'dining', dict(DeanPJ=st(d0, (DX + .6, -4), pose=dict(ear, ArmL=(-25, 20, 0))))); seg(hd, c[1], 'dining', dict(DeanPJ=st(d0, (DX + .2, -4), pose=dict(ear, ArmL=(-52, 8, 0), Torso=(12, 0, 0)))))
    seg(c[1], c[2], 'dining', dict(DeanPJ=st(d0, (DX + .5, -4), pose=dict(ear, ArmL=(-34, -24, 0)))))
    seg(c[2], c[3], 'lounge', dict(KC=cr(K8, 4, pose=dict(ArmR=(-112, -42, 0), ArmL=(-150, 0, -40), Torso=(26, 0, 0), Head=(-16, 0, 26))), Michael=cr(M8), Wayne=cr(W8, -6), Mir=cr(R8, -12)))
    # ---- L09b ring the BIG one
    c = CUTS('L09b')
    seg(c[0], c[1], 'lawn', dict(Bell=capL(pose=dict(ArmR=(-164, -12, 0), ArmL=(-60, 0, 0))), **ranks('L09b', 0, [(.84, 7.0), (-.86, 7.4), (.66, 9.6)])))
    seg(c[1], c[2], 'lawn', dict(Bell=capL(pose=dict(ArmR=(-92, 0, 0), ArmL=(-60, 0, 0))), **ranks('L09b', 1, [(-.88, 8.6), (.84, 5.95), (-.92, 7.0)], pose=dict(ArmR=(-150, 0, 44), ArmL=(-150, 0, -44)))))
    seg(c[2], c[3], 'lounge', dict(KC=dk(K8, 8), Michael=dk(M8), Wayne=dk(W8, -6), Mir=dk(R8, -12), Bell=capt()))
    # ---- L10 KC works it out
    c = CUTS('L10'); K10 = (-.6, -2.3)
    seg(c[0], c[1], 'lounge', dict(KC=st(K8, yaw=10, pose=dict(ArmR=(-100, 0, -10), ArmL=(-20, 0, 0))), Michael=cr(M8), Wayne=cr(W8, -6), Mir=cr(R8, -12), Bell=capt()))
    seg(c[1], c[2], 'mall', dict(KC=st(KB, KET, pose=drop), Bell=st(BP, yaw=-14, pose=dict(SALUTE, ArmL=(-60, 0, 0))), Wayne=st(WB, KET, pose=dict(Torso=(12, 0, 0))), Mir=st(MB, KET)))
    W10 = (.98, -2.5); reach = dict(ArmR=(-70, 0, 16), ArmL=(-70, 0, -16))
    seg(c[2], SNATCH, 'lounge', dict(KC=st(K10, yaw=48, pose=dict(reach, Head=(0, 0, -14))), Wayne=st(W10, yaw=-24, pose=HUG), Michael=cr((-2.2, -1.75), 12), Mir=cr(R8, -12), Bell=capt()))
    seg(SNATCH, c[3], 'lounge', dict(KC=st(K10, yaw=12, pose=dict(ArmR=(-166, 0, 12), ArmL=(-166, 0, -12))), Wayne=st(W10, yaw=-30, pose=dict(ArmR=(-70, -20, 0), ArmL=(-70, 20, 0))), Michael=st((-2.2, -1.75), yaw=14, pose=dict(ArmR=(-140, -14, 0))), Mir=st((2.35, -1.5), yaw=-14, pose=flail), Bell=capt()))
    # ---- L11 always return the investment, with interest
    c = CUTS('L11'); up = dict(ArmR=(-170, 0, 10), ArmL=(-170, 0, -10)); lean = dict(ArmR=(-118, -30, 0), ArmL=(-100, 0, 0), Torso=(-14, 0, 0))
    seg(c[0], c[1], 'lawn', dict(KC=go('sprint', G(2.4, -8.0), G(2.35, -4.1), linear=True, pose=up), Bell=capL(), **ranks('L11', 0, [(-.8, 5.2), (.8, 5.4), (.62, 6.6)], yaw=180)))
    seg(c[1], TAKE, 'lawn', dict(KC=go('sprint', G(2.3, -4.6), G(2.2, -3.2), linear=True, pose=up), Bell=capL(), **ranks('L11', 1, [(-.78, 8.2), (.72, 8.6), (.42, 9.6)], yaw=60, pose=lean)))
    jump = lambda: dict(kind='leap', p0=L(G(2.2, -3.2)), p1=L(G(.85, TANKY - .98)), yaw=168, h=1.6, pose=dict(up, LegR=(-50, 0, 0), LegL=(30, 0, 0)))
    S.append((TAKE, c[2], 'lawn', dict(KC=jump(), Bell=capL(pose=dict(ArmR=(-100, 0, -50), ArmL=(-95, 0, 0))), **ranks('L11', 1, [(-.78, 8.2), (.72, 8.6), (.42, 9.6)], yaw=60, pose=lean))))
    deck = G(.85, TANKY - .98)
    look = lambda pose: ranks('L11', 2, [(-.9, 8.6), (-.55, 10.0), (.86, 8.4)], yaw=170, pose=pose)
    seg(c[2], LANDF, 'lawn', dict(KC=jump(), Bell=capL(yaw=-60, pose=dict(ArmR=(-130, -30, 0), ArmL=(-95, 0, 0))), **look(lean)))
    seg(LANDF, c[3], 'lawn', dict(KC=dict(kind='stand', p0=(*deck, 0), yaw=180, ground=1.2, pose=dict(ArmR=(-98, 0, 10), ArmL=(-98, 0, -10), Torso=(26, 0, 0), Head=(-10, 0, 0))), Bell=capL(yaw=-70, pose=dict(ArmR=(-150, -30, 0), ArmL=(-60, 0, 0))), **look(lean)))
    seg(c[3], c[4], 'lawn', dict(KC=dict(kind='stand', p0=(*deck, 0), yaw=14, ground=1.2, pose=dict(ArmR=(-70, 0, 62), ArmL=(-64, 0, -62))), Bell=capL(yaw=12, pose=dict(SALUTE, ArmL=(-10, 0, 0))), **ranks('L11', 3, [(-.56, 8.4), (.84, 4.7), (-.8, 9.2)], pose=SALUTE)))
    for n in ('Bell', *RN): RING.append((n, at('L11'), DUNK))
    # ---- L12 twenty dollars short
    c = CUTS('L12'); BG, WG2, KG, RG, MG = G(-1.0, -2.95), G(.6, -3.0), G(1.98, -2.6), G(-2.45, -2.5), G(3.3, -2.3)
    def court(lid, k, spots, **kw):
        d = dict(Bell=st(BG, yaw=38, pose=dict(ArmR=(-60, 0, 44), ArmL=(-14, 0, 0))), Wayne=st(WG2, BG, pose=dict(Torso=(14, 0, 0), Head=(18, 0, 0), ArmR=(-8, 6, 0), ArmL=(-8, -6, 0))), KC=st(KG, WG2)); d.update(ranks(lid, k, spots, pose=dict(ArmL=(-12, 0, 0)))); d.update(kw); return d
    seg(c[0], c[1], 'lawn', court('L12', 0, [(-.8, 6.6), (.9, 6.8), (-.74, 8.6)], Mir=st(RG, WG2), Michael=st(MG, WG2)))
    seg(c[1], c[2], 'lawn', court('L12', 1, [(-.8, 5.0), (-.55, 6.6), (-.66, 8.4)], Bell=st(BG, yaw=12, pose=dict(ArmR=(-52, 0, 30), ArmL=(-14, 0, 0)))))
    seg(c[2], c[3], 'lawn', court('L12', 2, [(.8, 9.2), (.9, 6.0), (.7, 7.6)], Wayne=st(WG2, yaw=-4, pose=dict(ArmL=(-95, 0, 0), ArmR=(-20, 10, 0), Head=(-4, 0, 0)))))
    c = CUTS('L12b'); seg(c[0], c[1], 'lawn', court('L12b', 0, [(-.45, 7.3), (.8, 5.2), (.6, 6.8)], KC=st(KG, yaw=-12, pose=dict(ArmR=(-56, 0, 60), ArmL=(-50, 0, -60)))))
    RING += [('Wayne', HAT + 8, nxt('L12')), ('Wayne', at('L13'), MISSING - 4)]
    # ---- L13 karma at the mall
    c = CUTS('L13'); WP = M(4.6, -.45); th = lambda f: M(lerp(6.9, -.2, (f - c[0]) / (c[1] - 1 - c[0])), -1.5); fs = min(c[1] - 1, STEAL)
    seg(c[0], c[1], 'mall', dict(Wayne=st(WP, yaw=-12, pose=dict(ArmL=(-100, 0, 0), ArmR=(-10, 8, 0))), S2=go('walk', M(-.5, .6), M(1.0, .6))))
    S.append((c[0], STEAL, 'mall', dict(S1=go('sprint', M(-.6, -1.7), M(2.72, -1.05), linear=True)))); S.append((STEAL, c[1], 'mall', dict(S1=go('sprint', M(2.72, -1.05), M(2.05, -1.9), linear=True))))
    seg(c[1], c[2], 'mall', dict(Wayne=st(WP, yaw=-22, pose=dict(ArmR=(-84, 0, -8), ArmL=(-40, -20, 0)))))
    march = lambda a, b, **k: go('sprint', M(*a), M(*b), linear=True, pose=ringer(), **k)
    seg(c[2], END - 3, 'mall', dict(Wayne=go('sprint', M(3.2, -2.5), M(2.75, -5.7), linear=True, pose=flail), Bell=march((2.9, .4), (2.8, -3.3)), R1=march((1.3, .2), (1.3, -3.4)), R2=march((4.6, .1), (4.4, -3.5)), R3=march((2.05, 1.25), (1.95, -1.8)), R4=march((3.8, 1.6), (3.65, -2.1)), R5=march((0., 1.2), (.0, -2.4))))
    for n in ('Bell', *RN): RING.append((n, c[2], END - 3))
    return S


# ------------------------------------------------------------------ motion the performer has no move for
def tank_path(T):
    def k(f, p, ip='LINEAR', r=(0, 0, 0)): A.key(T, 'location', f, p, ip); A.key(T, 'rotation_euler', f, r, ip)
    for f in range(1, HOOK, 1):
        u = smooth(f / 46.); y = lerp(6.7, 4.6, u) - (.35 * smooth((f - 80) / 36.) if f > 80 else 0); sh = math.exp(-f / 26.)
        k(f, (TANKX, y, .05 * sh * abs(math.sin(f * .9)) + .008 * math.sin(f * 1.9)), 'LINEAR', (.05 * sh * math.sin(f * .7), 0, .012 * math.sin(f * .5)))
    for a, b in ((at('L07'), nxt('L07')), (at('L09b'), W2), (at('L11'), nxt('L12b'))):
        k(a, (LX, TANKY, 0), 'CONSTANT')
    for a in (at('L07'), nxt('L07b')): pass
    for f in range(BIG - 8, BIG + 14):      # the recoil
        if f >= W2: break
        u = f - BIG; kick = .35 * math.exp(-max(0, u) / 5.) * (1 if u >= 0 else 0); k(f, (LX, TANKY + kick, 0), 'LINEAR', (-.05 * math.exp(-max(0, u) / 5.) * (u >= 0), 0, 0))
    k(W2, (TANKX, 8.4, 0), 'CONSTANT'); k(at('L11'), (LX, TANKY, 0), 'CONSTANT')
    for f in range(DUNK, DUNK + 12): u = f - DUNK; k(f, (LX, TANKY, 0), 'LINEAR', (.02 * math.exp(-u / 3.) * math.cos(u * 1.3), .02 * math.exp(-u / 3.) * math.sin(u * 1.3), 0))
    k(DUNK + 12, (LX, TANKY, 0), 'CONSTANT')


TWO = []                                 # frames in which Captain Bell rings with both hands
def ring_arms(cast, X):
    """hand bells really ring: the left arm pumps and the bell rocks in the fist"""
    for n, a, b in RING:
        if n not in cast: continue
        arm, e = cast[n]['ArmL'], X['bell ' + n]; ph = (sum(map(ord, n)) % 7) * .9; R0 = -100 if n != 'Wayne' else -104
        a, b = max(1, a), min(b, END - 3)
        for f in range(a, b):
            w = math.sin((f + ph) * .8); env = min(1., (f - a) / 4., (b - f) / 3.) if b - a > 8 else 1.
            if env < .15: continue
            A.key(arm, 'rotation_euler', f, (math.radians(R0 + 17 * w), math.radians(-4), 0), 'LINEAR'); A.key(e, 'rotation_euler', f, (.75 * math.sin((f + ph) * .8 - 1.1), 0, 0), 'LINEAR')
        A.key(e, 'rotation_euler', b, (0, 0, 0), 'CONSTANT')
    arm, e = cast['Bell']['ArmR'], X['bellR Bell']
    for a, b in TWO:
        for f in range(max(1, a), min(b, END - 3)):
            w = math.sin(f * .8 + 2.6); A.key(arm, 'rotation_euler', f, (math.radians(-112 + 17 * w), math.radians(10), 0), 'LINEAR'); A.key(e, 'rotation_euler', f, (.75 * math.sin(f * .8 + 1.5), 0, 0), 'LINEAR')


def custom_motion(cast, T):
    # Captain rides his tank in the hook
    root_keys(cast['Bell'], 1, HOOK, lambda f, l, r: (Vector((TANKX - .45, A.cur(T, 'location', f)[1] + .45, 1.42 + A.cur(T, 'location', f)[2])), r))
    for a, b in ((W2, CUTS('L10')[1]), (CUTS('L10')[2], nxt('L10'))): root_keys(cast['Bell'], a, b, lambda f, l, r: (Vector((TANKX - .45, 8.85, 1.42)), r))
    # KC's flight onto the deck
    p0, p1 = Vector((LX + 2.2, -3.2, .03)), Vector((LX + .85, TANKY - .98, 1.23)); n = LANDF - TAKE
    def fly(f, l, r):
        u = min(1., (f - TAKE) / n); p = p0.lerp(p1, u); p.z = lerp(p0.z, p1.z, u) + 4 * 1.75 * u * (1 - u); return p, Vector((math.radians(-8 * math.sin(math.pi * u)), 0, math.radians(lerp(160, 180, u))))
    root_keys(cast['KC'], TAKE, LANDF, fly)
    # Wayne shakes like a kettle before the coat goes
    a = at('L06b'); root_keys(cast['Wayne'], a, BURST, lambda f, l, r: (l, Vector((r.x, math.radians(3.2 * smooth((f - a) / 14.)) * math.sin(f * 2.1), r.z))))


def ballistic(o, f0, p, v, spin, floor=.02, end=None, g=9.8, bounce=.34, step=2, rot0=(0, 0, 0)):
    """key a thrown object: one arc, two small bounces, then it lies flat on the floor"""
    end = end or END; p = Vector(p); v = Vector(v); t = 0.; dt = 1 / 30.; q = p.copy(); rest = 0; r = Vector(rot0); f = f0
    while f < min(end, f0 + 75):
        if (f - f0) % step == 0 or rest == 3: A.key(o, 'location', f, q, 'LINEAR'); A.key(o, 'rotation_euler', f, tuple(r), 'LINEAR')
        if rest == 3: break
        for _ in range(1):
            v.z -= g * dt; q = q + v * dt; r = r + Vector(spin) * dt
            if q.z < floor and v.z < 0:
                q.z = floor; v.z = -v.z * bounce; v.x *= .55; v.y *= .55; rest += 1
                if rest == 3 or v.z < .35: rest = 3; r.x = round(r.x / math.pi) * math.pi; r.y = 0
        f += 1


class Coins:
    """one shared coin mesh, many linked objects"""
    def __init__(s, c): s.c = c; o = cyl('Coin', c, .062, .016, (0, 0, -5), coin_mat(), verts=14); s.me = o.data; bpy.data.objects.remove(o, do_unlink=True)
    def one(s, name='Coin'):
        o = bpy.data.objects.new(name, s.me); s.c.objects.link(o); o['noclip'] = True; return o
    def burst(s, f0, src, n, vel, win_end, seed=1, floor=.012, over=1, spread=(1.6, 1.6, 1.2)):
        rnd = random.Random(seed)
        for i in range(n):
            o = s.one(); f = f0 + (i * over // max(1, n)); p = src(f) if callable(src) else Vector(src)
            v = Vector(vel) + Vector((rnd.gauss(0, spread[0]), rnd.gauss(0, spread[1]), rnd.uniform(-.3, 1) * spread[2])); v.x += (.9 if v.x >= 0 else -.9) if abs(v.x) < .9 and over == 16 else 0; ballistic(o, f, p + Vector((rnd.uniform(-.1, .1), rnd.uniform(-.1, .1), 0)), v, (rnd.uniform(-14, 14), rnd.uniform(-14, 14), rnd.uniform(-5, 5)), floor, win_end, rot0=(rnd.uniform(0, 3), 0, 0)); V._FX.append([o, [(f, win_end)]]) if f0 >= BURST else V.show_window(o, [(f, win_end)], END)


# ------------------------------------------------------------------ effects
def poof(p, f, hexes, n=16, r=.15, spread=.8, dur=13, seed=1):
    rnd = random.Random(seed * 100 + f); c = coll('EP44 poofs')
    for i in range(n):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, .6), rnd.uniform(-.5, 1))).normalized() * spread * rnd.uniform(.5, 1.2); h = hexes[i % len(hexes)]
        o = V._ball(c, 'FX poof', r * rnd.uniform(.6, 1.2), p, V._fx_mat('FX poof ' + h, rig.srgb(h), 1.6), [(f, f + dur)], segs=8)
        for k, u in ((0, .15), (3, .7), (7, .95), (dur - 1, 1.1)): V.kf(o, 'location', f + k, Vector(p) + d * u); V.kf(o, 'scale', f + k, (.5 + 1.1 * u,) * 3 if k < dur - 1 else (.05,) * 3)


def wave(c, p0, p1, f0, f1, r0, r1, th=.045, hexs='FFAA00', nm='Sound ring'):
    """a ring of sound flying p0 -> p1 while it grows"""
    p0, p1 = Vector(p0), Vector(p1); o = rig.torus(nm, c, 1., th, (0, 0, 0), V._fx_mat('FX ring ' + hexs, rig.srgb(hexs), 4., alpha=.8), None, seg=40, rseg=6); o['noclip'] = True
    o.rotation_euler = (p1 - p0).to_track_quat('Z', 'Y').to_euler()
    for f in range(f0, f1 + 1, 1):
        u = (f - f0) / max(1, f1 - f0); r = lerp(r0, r1, u) * (1 + .05 * math.sin(f * 2.2)); A.key(o, 'location', f, p0.lerp(p1, u), 'LINEAR'); A.key(o, 'scale', f, (r, r, 1 / max(.4, r) if r > 1 else 1), 'LINEAR')
    V._FX.append([o, [(f0, f1)]]); return o


def effects(scene, cast, c, X, T, swap, hole):
    pos = lambda o: o.matrix_world.translation.copy(); white = color('Prop white', 'FFFFFF'); coins = Coins(c); rnd = random.Random(44)
    win = lambda o, w: V.show_window(o, w, END)
    whole, broken, tb = swap; HOLE = [(1, HOOK), (WALL, END - 3), LOOP]
    for o in whole: win(o, [(HOOK, WALL)])
    for o in broken: win(o, HOLE)
    for o in tb: win(o, [(HOOK, nxt('L06b'))])
    for o in hole: win(o, [(WALL, END)])
    win(T, [(1, HOOK), (at('L07'), nxt('L07')), (at('L09b'), nxt('L10')), (at('L11'), nxt('L12b')), LOOP])
    # ---- Wayne's clothes
    for o in X['coat']: win(o, [(at('L02'), BURST)])
    for o in X['uni']: win(o, [(at('L13'), END - 3)])
    win(X['tiny'], [(HAT, END - 3)]); win(X['bell Wayne'], [(HAT, END - 3)])
    win(X['bellR Bell'], [(1, HOOK), (W2, CUTS('L10')[1]), (CUTS('L10')[2], nxt('L10')), (at('L07'), nxt('L07')), (at('L09b'), W2), (at('L11'), DUNK), (RUN - 4, END - 3)])
    for k, v in ((0, .05), (2, .8), (4, .55), (7, .62)): A.key(X['tiny'], 'scale', HAT + k, (v,) * 3, 'LINEAR')
    for k, z in ((0, .75), (3, .33), (5, .4), (7, .34)): A.key(X['tiny'], 'location', HAT + k, (0, 0, z), 'LINEAR')
    L = X['lump']; A.key(L, 'scale', 1, (.35,) * 3, 'CONSTANT'); A.key(L, 'scale', GRAB + 6, (1, 1, 1), 'CONSTANT')
    for f in range(at('L04'), BURST, 3): j = .035 * math.sin(f * 1.3) + (.34 * smooth((f - at('L06b')) / (BURST - at('L06b'))) if f > at('L06b') else 0); A.key(L, 'scale', f, (1 + j, 1 + j, 1 + j * .8), 'LINEAR')
    # ---- buckets
    bk = bucket(c, 'Mall bucket', heap=False); bk.location = (KET[0], KET[1], BZ); win(bk, [(at('L02'), GRAB + 1), (FB0, FB1), (at('L13'), STEAL)]); nc(bk)
    for f in range(COIN, COIN + 24): A.key(bk, 'rotation_euler', f, (.1 * math.exp(-(f - COIN) / 8.) * math.sin((f - COIN) * .7), 0, 0), 'LINEAR')
    hb = bucket(c, 'Wayne bucket', cast['Wayne']['Torso']); hb.location = (0, -.5, .1); win(hb, [(1, HOOK), (BURST, COUCH), (FB1, SNATCH), LOOP]); nc(hb)
    fb = bucket(c, 'Floor bucket'); fb.location = (1.62, -3.2, 0); win(fb, [(COUCH, FB0)]); nc(fb)
    def flying(name, frames, fn, w):
        e = bucket(c, name); nc(e)
        for f in frames: p, r = fn(f); A.key(e, 'location', f, p, 'LINEAR'); A.key(e, 'rotation_euler', f, r, 'LINEAR')
        win(e, w); return e
    def two(n, f, dz=0., fw=.0):
        scene.frame_set(f); a, b = pos(cast[n].hand('R')), pos(cast[n].hand('L')); y = cast[n]['Root'].rotation_euler.z; return (a + b) / 2 + Vector((math.sin(y) * fw, -math.cos(y) * fw, dz)), y
    def grab(f): u = smooth((f - GRAB) / 8.); p, y = two('Wayne', f, -.2, .1); return Vector((KET[0], KET[1], BZ)).lerp(p, u) + Vector((0, 0, .18 * math.sin(math.pi * u))), (0, .5 * math.sin(math.pi * u), 0)
    flying('Grabbed bucket', range(GRAB, GRAB + 10), grab, [(GRAB + 1, GRAB + 9)])
    def kcb(f):
        if f < at('L11'): p, y = two('KC', f, -.02); return p, (0, 0, y)
        return two('KC', f, .0)[0], (0, 0, math.pi)
    slot = Vector((LX + .6, TANKY - .2, 2.1)); K = range(SNATCH, DUNK)
    def dunk(f):
        if f < DUNK - 5: return kcb(f)
        u = (f - DUNK + 5) / 5.; return kcb(f)[0].lerp(slot + Vector((0, 0, .34)), smooth(u)), (0, 0, math.pi)
    kb = flying('KC bucket', [f for f in K if f < nxt('L10') or f >= at('L11')], dunk, [(SNATCH, nxt('L10')), (at('L11'), nxt('L12b'))])
    for k, z in ((0, .3), (2, .0), (5, .05), (8, .0)): A.key(kb, 'location', DUNK + k, slot + Vector((0, 0, z)), 'LINEAR')
    flying('Stolen bucket', range(STEAL, MISSING + 6), lambda f: ((lambda h: (h + Vector((0, 0, -.42)), (0, .25, 0)))(two('S1', f)[0] if False else (scene.frame_set(f), pos(cast['S1'].hand('R')))[1])), [(STEAL, MISSING - 2)])
    # ---- coins everywhere
    bkt = lambda f: (scene.frame_set(f), pos(hb) + Vector((0, 0, .42)))[1]
    coins.burst(1, bkt, 30, (0, 1.6, 2.3), 41, 3, over=38, spread=(.9, .7, 1.6)); coins.burst(41, bkt, 26, (1.3, 0, 2.1), 80, 4, over=36, spread=(.8, .8, 1.4))
    o = coins.one('Donated coin'); h = Vector((KET[0] - .1, KET[1] - .02, 1.16)); e = Vector((KET[0], KET[1], BZ + .36))
    for w0 in (COIN, FB0 + 10):
        for k in range(-30, 7):
            f = w0 + k; u = max(0., k / 5.); scene.frame_set(f); hnd = cast['KC'].hand('R').matrix_world @ Vector((0, 0, -.1)); A.key(o, 'location', f, hnd if k <= 0 else hnd.lerp(e, min(1, u)) + Vector((0, 0, .06 * math.sin(math.pi * min(1, u)))), 'LINEAR'); A.key(o, 'rotation_euler', f, (1.57, u * 5, 0), 'LINEAR')
    o.scale = (1.5,) * 3; win(o, [(COIN - 12, COIN + 6), (FB0, FB0 + 16)])
    sleeve = lambda f: (scene.frame_set(f), pos(cast['Wayne'].hand('R')))[1]
    coins.burst(SLEEVE, sleeve, 5, (-.5, -.35, .2), at('L06'), 6, over=12, spread=(.35, .25, .3))
    # the coin that gives him away rolls to Michael's shoe
    r = coins.one('Rolling coin'); r.scale = (1.7,) * 3; a0 = at('L06'); p0, p1 = Vector((.62, -2.75, .105)), Vector((-.3, -1.95, .105)); d = p1 - p0
    for f in range(a0, PICK + 1): u = smooth((f - a0) / (PICK - a0)); A.key(r, 'location', f, p0.lerp(p1, u), 'LINEAR'); A.key(r, 'rotation_euler', f, (math.pi / 2, -u * d.length / .105, math.atan2(d.y, d.x)), 'LINEAR')
    for f in range(PICK + 1, nxt('L06')): scene.frame_set(f); p = cast['Michael'].hand('R').matrix_world @ Vector((0, -.02, -.12)); A.key(r, 'location', f, p1.lerp(p, smooth((f - PICK) / 7.)), 'LINEAR'); A.key(r, 'rotation_euler', f, (math.pi / 2, 0, .25 * math.sin(f * .3)), 'LINEAR')
    win(r, [(a0, nxt('L06'))])
    chest = Vector((W4[0], W4[1] - .1, 1.1)); coins.burst(BURST, chest, 90, (0, -.2, 3.0), COUCH, 7, over=16, spread=(2.2, 1.7, 2.0)); coins.burst(BURST + 3, Vector((W4[0], W4[1] - .45, .75)), 30, (0, -1.0, 1.0), COUCH, 8, over=22, spread=(1.1, .7, .7))
    poof(chest, BURST, ('FFD23F', 'FFF2B0', 'B8793A'), 22, .1, 1.3)
    for i in range(12):                     # scraps of coat
        s = box('Coat scrap', c, (rnd.uniform(.14, .34), .04, rnd.uniform(.14, .32)), (0, 0, 0), color('Coat B8793A', 'B8793A', rough=.8)); s['noclip'] = True; a = i * math.tau / 12
        ballistic(s, BURST, chest + Vector((.3 * math.cos(a), .2 * math.sin(a), 0)), (3.4 * math.cos(a), 2.2 * math.sin(a) - .4, rnd.uniform(1.5, 4.2)), (rnd.uniform(-9, 9), rnd.uniform(-9, 9), 3), .03, COUCH); win(s, [(BURST, COUCH)])
    coins.burst(DUNK, slot + Vector((0, 0, .4)), 34, (0, 0, 3.4), nxt('L12b'), 9, over=4, spread=(1.5, 1.5, 1.4))
    # ---- shopping
    def hand_item(actor, side, name, build, w):
        e = empty(name, c, (0, 0, 0), cast[actor].hand(side)); build(e)
        for o in [e, *e.children_recursive]: o['noclip'] = True; o['actor'] = actor
        win(e, w); return e
    def socks(e):
        for k, (x, hx) in enumerate(((-.1, 'E63946'), (.1, 'E63946'))):
            for j in range(5): box('Sock stripe', c, (.13, .07, .07), (x, -.02 - .07 * 0, -.14 - .07 * j) if False else (x, .06 + .068 * j, -.12), color('Sock ' + ('E63946', 'FFFFFF')[j % 2], ('E63946', 'FFFFFF')[j % 2]), e)
            box('Sock foot', c, (.13, .07, .2), (x, .06 + .068 * 5, -.18), color('Sock ' + hx, hx), e)
    cu = CUTS('L03'); hand_item('KC', 'R', 'KC socks', socks, [(cu[0], cu[1])])
    def gel(e):
        cyl('Gel bottle', c, .07, .26, (0, .02, -.14), color('Gel teal', '12CFC0', rough=.2), e, axis='Y', verts=18); cyl('Gel cap', c, .035, .08, (0, -.15, -.14), white, e, axis='Y')
    hand_item('Mir', 'R', 'Mir gel', gel, [(cu[1], cu[2])])
    gb = [sphere('Gel blob', c, .06 + .02 * (k % 2), (.1 * math.cos(k), .08 * math.sin(k * 1.7), .46 + .05 * (k % 3)), color('Gel teal', '12CFC0', rough=.2), cast['Mir']['Head'], segs=10) for k in range(7)]
    for o in gb: nc(o); win(o, [(cu[1], cu[2])])
    G = empty('Green shirt', c, (0, 0, 0)); gm, gd = color('Shirt green', '1F9E55', rough=.9), color('Shirt green dark', '14603A', rough=.9)
    box('Green shirt body', c, (.56, .05, .56), (0, 0, 0), gm, G, bevel=.03); box('Green shirt neck', c, (.22, .06, .06), (0, 0, .28), gd, G); box('Green shirt tag', c, (.1, .02, .14), (.24, -.04, -.2), color('Price tag', 'FFD23F'), G)
    for s in (-1, 1): box('Green shirt sleeve', c, (.2, .05, .34), (.36 * s, 0, .1), gm, G, rot=(0, -.5 * s, 0))
    for f in range(cu[2], cu[3]): scene.frame_set(f); p, y = pos(cast['Michael'].hand('L')) + Vector((0, -.1, -.3)), 0; A.key(G, 'location', f, p, 'LINEAR'); A.key(G, 'rotation_euler', f, (0, 0, y), 'LINEAR')
    nc(G); win(G, [(cu[2], cu[3])])
    # ---- lounge props
    def cushion(e): box('Couch pillow', c, (.62, .5, .16), (0, 0, -.14), color('Couch blue', '2F6FDE'), e, bevel=.06, rot=(0, 0, 0))
    hand_item('Mir', 'R', 'Lifted pillow', cushion, [(at('L05b'), nxt('L05b'))])
    Q = empty('Mir present', c, (0, 0, 0)); box('Present box', c, (.3, .22, .12), (0, 0, 0), color('Present navy', '1D2B53'), Q); box('Present lid', c, (.31, .03, .22), (0, .11, .12), color('Present navy', '1D2B53'), Q, rot=(-.35, 0, 0)); box('Present velvet', c, (.26, .18, .02), (0, 0, .06), color('Present velvet', 'E63946'), Q); box('Present tag', c, (.1, .01, .07), (.1, -.117, .0), color('Price tag', 'FFD23F'), Q)
    for k in range(13): a = math.pi * k / 12; rig.torus('Present chain link', c, .022, .007, (.1 * math.cos(a), -.02, .1 + .0 - .0 * a + .055 * math.sin(a) - .01), coin_mat(), Q, rot=(math.pi / 2 * (k % 2), 0, 0))
    for f in range(at('L08b'), nxt('L08b')): p, y = two('Wayne', f, -.16, .12); A.key(Q, 'location', f, p, 'LINEAR'); A.key(Q, 'rotation_euler', f, (.5, 0, y), 'LINEAR')
    nc(Q); win(Q, [(at('L08b'), nxt('L08b'))])
    def dean_phone(e):
        t = empty('Dean phone turn', c, (0, 0, 0), e); t.rotation_euler = (0, math.radians(45), 0); box('Dean phone case', c, (.17, .32, .04), (0, -.06, 0), color('Phone black', '1A1C20'), t); box('Dean phone screen', c, (.15, .28, .01), (0, -.06, .022), emit_mat('Dean phone glow', rig.srgb('8EC5FF'), 2.5), t)
    cd = CUTS('L09'); hand_item('DeanPJ', 'R', 'Dean phone', dean_phone, [(cd[0], cd[2])])
    def phone(e): box('Phone case', c, (.17, .04, .32), (0, -.02, -.1), color('Phone black', '1A1C20'), e); box('Phone screen', c, (.15, .012, .28), (0, -.045, -.1), emit_mat('KC phone glow', rig.srgb('8EC5FF'), 2.5), e)
    hand_item('KC', 'R', 'KC phone', phone, [(cd[2], cd[3])])
    for k in range(5): wave(c, (K8[0] - .5, -2.15, 1.3), (K8[0] - .2, -1.95, 1.35), cd[2] + 5 * k, cd[2] + 5 * k + 9, .05, .34, .05, '8EC5FF', 'Phone yell')
    # ---- the couch is shoved across as a barricade
    C = empty('Flipped couch', c, (E39.COUCH[0], E39.COUCH[1], .53)); parts = [o for o in bpy.data.objects if o.name.startswith('Couch ') and 'pillow' not in o.name]
    bpy.context.view_layer.update()
    for o in parts: mw = o.matrix_world.copy(); o.parent = C; o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_basis = Matrix.Translation(-C.location) @ mw
    q0, q1 = Vector(C.location), Vector((COUCH1[0], COUCH1[1], .53)); n = 24; A.key(C, 'location', 1, q0, 'CONSTANT'); A.key(C, 'rotation_euler', 1, (0, 0, 0), 'CONSTANT')
    for k in range(n + 1): u = k / n; A.key(C, 'location', COUCH + k, q0.lerp(q1, u) + Vector((0, .5 * math.sin(math.pi * u), 2.5 * math.sin(math.pi * u))), 'LINEAR'); A.key(C, 'rotation_euler', COUCH + k, (0, math.radians(360) * u, -math.pi / 2 * smooth(u * 1.3)), 'LINEAR')
    for k, z, ip in ((n + 2, .14, 'LINEAR'), (n + 4, 0, 'CONSTANT')): A.key(C, 'location', COUCH + k, q1 + Vector((0, 0, z)), ip)
    A.key(C, 'rotation_euler', COUCH + n + 4, (0, 0, -math.pi / 2), 'CONSTANT')
    A.key(C, 'location', END - 3, q0, 'CONSTANT'); A.key(C, 'rotation_euler', END - 3, (0, 0, 0), 'CONSTANT')
    poof(q1 - Vector((0, .6, .4)), COUCH + n, ('E8D5B5', 'FFFFFF'), 16, .16, 1.5, 14)
    # ---- rings of sound
    for k, wx in enumerate((-4.0, 3.0, -4.0, 3.0, -4.0, 3.0)):
        f0 = RINGS - 5 + 7 * k; wave(c, (wx, 8.5, 2.5), (wx * .55, -3.2, 4.0), f0, f0 + 18, .9, 1.4, .045)
    for k in range(6): f0 = COUCH + 12 + 10 * k; wave(c, ((-4, 3)[k % 2], 8, 2.6), ((-1.4, 1.4)[k % 2], -3.4, 4.1), f0, f0 + 20, .9, 1.4, .045)
    for lid, a, b in (('L07', at('L07') + 6, nxt('L07')), ('L11', at('L11'), DUNK - 2)):
        for f0 in range(a, b, 13): wave(c, (LX, -1.5, 1.55), (LX - .4, -8.2, 2.1), f0, min(b, f0 + 24), .7, 2.1, .04)
    for k in range(4): wave(c, (LX, -1.5, 1.55), (LX + .4, -9.5, 2.0), BIG + 2 * k, BIG + 2 * k + 12, .9, 4.6, .06, ('FFD23F', 'FFFFFF')[k % 2])
    for k in range(2): wave(c, (TANKX, 5.3, 1.7), (TANKX, -6.6, 2.1), WALL - 2 + 5 * k, WALL + 14 + 5 * k, 1.0, 4.4, .035)
    for o in X['glasses']:
        b0 = o.location.copy()
        for f in range(RINGS, nxt('L08')): A.key(o, 'location', f, b0 + Vector((.012 * math.sin(f * 2.7), 0, .014 * math.sin(f * 3.4 + 1))), 'LINEAR')
        A.key(o, 'location', RINGS - 1, b0, 'CONSTANT'); A.key(o, 'location', nxt('L08'), b0, 'CONSTANT')
    # ---- broken glass, flying wall
    glass = V._fx_mat('FX glass', rig.srgb('CFEFFF'), 1.8, alpha=.8)
    for i in range(46):
        wx = (-4., 3.)[i % 2]; s = box('Glass shard', c, (rnd.uniform(.06, .2), .012, rnd.uniform(.08, .24)), (0, 0, 0), glass, bevel=0); s['noclip'] = True
        ballistic(s, RINGS, (wx + rnd.uniform(-1.2, 1.2), 5.85, rnd.uniform(1.3, 3.3)), (rnd.gauss(0, 1.3), rnd.uniform(-6.5, -1.5), rnd.uniform(-.5, 3)), (rnd.uniform(-12, 12), rnd.uniform(-12, 12), 4), .015, at('L10')); win(s, [(RINGS, at('L10'))])
    ms = [color('Dorm brick', 'A5432F'), color('Lounge pine paint', '176B57'), color('Broken lath', 'D9A066')]
    for f0, ends, nn in ((1, HOOK, 34), (WALL, nxt('L10'), 40)):
        for i in range(nn):
            s = box('Wall chunk', c, (rnd.uniform(.18, .6), rnd.uniform(.12, .26), rnd.uniform(.16, .5)), (0, 0, 0), ms[i % 3]); s['noclip'] = True; x = rnd.uniform(-2.4, 1.4); z = rnd.uniform(.4, 4.6)
            q = Vector((x, 5.9, z)); v = Vector(((x - TANKX) * rnd.uniform(1., 2.2), rnd.uniform(-6.0, -1.8), rnd.uniform(.5, 4.2)))
            if f0 == 1: q += v * .12; v.z -= 1.
            ballistic(s, f0, q, v, (rnd.uniform(-8, 8), rnd.uniform(-8, 8), rnd.uniform(-4, 4)), .1, ends); win(s, [(f0, ends)] + ([LOOP] if f0 == 1 else []))
            if f0 == 1: A.key(s, 'location', END - 3, q, 'CONSTANT')
    poof(Vector((TANKX, 5.2, 1.6)), 1, ('D9A066', 'B5654A', 'F2C98A'), 22, .16, 2.6, 16, 3); poof(Vector((TANKX, 5.4, 1.8)), WALL, ('D9A066', 'B5654A', 'F2C98A'), 36, .18, 3.0, 14, 5)
    poof(slot + Vector((0, 0, .5)), DUNK, ('FFD23F', 'FFFFFF'), 16, .09, 1.2); poof(Vector((W4[0] + .0, W4[1], 1.9)), HAT, ('FFD23F',), 1, .01, .1)
    # ---- searchlights sweep the evening sky behind the army; red alarm light in the lounge
    beam = V._fx_mat('FX searchlight', rig.srgb('FFF3C0'), 1.5, alpha=.16)
    for k, (x, y) in enumerate(((-7.5, 10.5), (7.5, 10.5), (-3.5, 12.5), (3.8, 12.5))):
        e = empty('Searchlight', c, (LX + x, y, .6)); o = V.cone('Searchlight beam', c, .12, 1.7, 24, (0, 0, 12), beam); o.parent = e; b = cyl('Searchlight drum', c, .34, .5, (0, 0, -.1), color('Tank steel', '8D99AE', metal=.5, rough=.35), e); nc(e)
        for f in range(1, END, 5): A.key(e, 'rotation_euler', f, (.25 + .12 * math.sin(f * .03 + k), .55 * math.sin(f * .045 + 1.7 * k), 0), 'LINEAR')
        win(e, [(at('L07'), nxt('L07')), (at('L09b'), W2), (at('L11'), nxt('L12b'))])
    al = bpy.data.lights.new('Alarm red', 'POINT'); al.color = (1, .12, .08); al.shadow_soft_size = .6; al.use_shadow = False; ao = bpy.data.objects.new('Alarm red', al); c.objects.link(ao); ao.location = (-1.0, 4.6, 3.4)
    for f in range(1, END, 3):
        on = BURST + 12 <= f < nxt('L06b') or at('L08') <= f < nxt('L08b') or f < HOOK or f >= END - 3; al.energy = 900 * max(0., math.sin(f * .28)) if on else 0.; al.keyframe_insert('energy', frame=f)


# ------------------------------------------------------------------ build
CAPTION_FIX = {}                        # ECU context -> (shift up, zoom) so mouths stay above the captions (filled after looking at stills)
FILL = ('L03 1', 'L04b 1', 'L05b 1', 'L06 1', 'L07 2', 'L08b 1', 'L09 3', 'L11 3', 'L12 3', 'L13 2')
KFILL = 15.


def face_fill(scene, cov, cast):
    """one soft shadowless light beside the lens on close-ups, so dark faces read; off in every other shot"""
    c = coll('EP44 face fill'); l = bpy.data.lights.new('Face fill', 'POINT'); l.color = (1, .93, .84); l.shadow_soft_size = .5; l.use_shadow = False; l.specular_factor = .2
    o = bpy.data.objects.new('Face fill', l); c.objects.link(o)
    def en(f, v): l.energy = v; l.keyframe_insert('energy', frame=f)
    on = []
    for s in cov.shots:
        if not ('ECU' in s['style'] or any(s['camera'].endswith(' ' + x) for x in FILL)): continue
        cam = bpy.data.objects[s['camera']]
        for f in range(s['f0'], s['f1'], 3):
            scene.frame_set(f); p = cam.matrix_world.translation; h = cast[s['subject']]['Head'].matrix_world.translation; d = max(.8, (p - h).length)
            A.key(o, 'location', f, p + Vector((.15, 0, .35)), 'CONSTANT'); en(f, KFILL * d * d)
        on.append((s['f0'], s['f1']))
    for a, b in on:
        if not any(x == b for x, _ in on): en(b, 0.)
    en(0, 0.)
    for fc in A.fcurves(l):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'


def main():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene; V.render_settings(scene, END)
    V.sky(scene, '1B39C9', 'C04BD8', .8)
    lc = coll('EP44 lounge'); E39.lounge(lc); swap = lounge_extras(lc); mall(coll('EP44 mall')); E39.dining(coll('EP44 dining')); hole = lawn(coll('EP44 lawn'))
    c = coll('EP44 props and effects'); T = tank(coll('EP44 tank')); tank_path(T)
    cast, X = new_cast(); mains = list(cast); kids = ('KC', 'Mir', 'Michael', 'Wayne'); CASTREF.update(cast)
    toy = toy_army(coll('EP44 toy army')); bpy.context.view_layer.update()
    segs = blocking(); perf = V.Perf(scene, fluid=True)
    PANIC_WIN = [(1, HOOK), (BURST, nxt('L06b')), (at('L07b'), nxt('L08')), (W2, at('L10')), (RUN - 4, END - 3)]
    perf.panic = PANIC_WIN; windows = {n: [] for n in mains}; army = ('Bell', *RN)
    for a, b, sid, moves in segs:
        line = next((r for r in P['lines'] if r['f0'] <= a < max(r['f1'], nxt(r['id']))), None)
        spk = WHO.get(line['speaker'], line['speaker']) if line else None
        perf.focus_name = spk; perf.focus = None
        for n, mv in moves.items():
            if n in army or n[0] == 'S' and n[1:].isdigit(): keep = perf.panic; perf.panic = []
            else: keep = None
            perf.run(cast[n], a, b, mv, speaking=(n == spk and (not line['vo'] or n == 'DeanPJ') and 'pose' not in mv), seed=sum(map(ord, n)) + a)
            if keep is not None: perf.panic = keep
            windows[n].append((a, b))
    custom_motion(cast, T); ring_arms(cast, X)
    for k, (pc, e) in enumerate(toy):
        for f in range(1, END, 1):
            quiet = DUNK <= f < at('L13') or BIG - 4 <= f < BIG + 10; A.key(e, 'rotation_euler', f, (math.radians(-12 if quiet else -100 + 17 * math.sin(f * .8 + 1.9 * k)), 0, 0), 'LINEAR')
    V.secondary({n: cast[n] for n in mains}, END)
    effects(scene, cast, c, X, T, swap, hole)
    loopers = ('KC', 'Mir', 'Michael', 'Wayne', 'Bell', 'R1', 'R2')
    own = {}; owner = {}  # props with their own windows keep them: the body is keyed first and the props afterwards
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
    shots = V.Shots(scene, cast, H, shakes=[(4, .10), (BURST, .06), (RINGS, .06), (COUCH + 24, .06), (BIG, .10), (WALL, .12), (DUNK, .10), (RUN, .04)])
    shots.kscale = 1.6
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
            if opt.get('track'):
                cam = shots.cov.shot(f0, f1, st, ctx, (0, 0, 0), (0, 1, 0), opt['lens'], track=opt['track'])
                shots.cov.shots[-1].update(subject=subj, ots=False, stunt=row['id'] in STUNT, set_id=opt['set']); bpy.data.objects[shots.cov.shots[-1]['camera']]['dolly'] = True
            else:
                shots.add(f0, f1, st, subj, ctx, set_id=opt.get('set') or seg_set(f0), stunt=row['id'] in STUNT, fixed=opt.get('fixed'))
    cov = shots.cov
    clear_toys(scene, cov)
    V.camera_fx(scene, cov, END, panic=('L01', 'L06b', 'L08'), footfalls=perf.footfalls, whip=8.)
    loopcam = V.loop_to_opening(scene, cov, {n: cast[n] for n in mains}, END, keep_objects=(T,))
    for o, hid in own.items():  # the loop frames must not reveal props that are hidden in the opening
        for f in range(END - 3, END): A.key(o, 'hide_render', f, hid[1], 'CONSTANT'); A.key(o, 'hide_viewport', f, hid[1], 'CONSTANT')
    V.IMPACTS[:] = [B[k] for k in B if k.startswith('IMPACT')]
    V.hitstop(cast, [BURST, DUNK], 3)
    V.squash(cast, perf)
    V.action_fx(scene, coll('EP44 action FX'), cast, perf, END, heavy=())
    V.fx_finalize(scene, cov, cast, END)
    faces = A.Faces({n: cast[n] for n in mains}, END)
    mood = {k: 5 for k in ('L01', 'L07b', 'L08')}
    for row in P['lines']:
        who = WHO.get(row['speaker'], row['speaker']); e = mood.get(row['id'], 0)
        for n in kids: faces.expr(n, row['f0'], nxt(row['id']), eyes=e, mouth=5 if e == 5 else 0)
        for n in army: faces.expr(n, row['f0'], nxt(row['id']), eyes=4 if row['id'] in ('L01', 'L07', 'L09b', 'L11') else 0, mouth=0)
        if who == 'DeanPJ': faces.expr('DeanPJ', row['f0'], nxt(row['id']), eyes=4, mouth=7)
        if not row['vo'] or who == 'DeanPJ': faces.expr(who, row['f0'], row['f1'], eyes=4 if who in ('Bell', 'DeanPJ') and row['id'] != 'L02b' else e); faces.lipsync(who, str(AUD / row['file']), row['start'])
    calm = ('DeanPJ', *army, 'S1', 'S2', 'S3')
    V.react_faces(faces, segs, mains, skip=calm); V.danger_faces(faces, segs, mains, skip=calm, panic=PANIC_WIN)
    faces.expr('KC', CUTS('L09')[2], nxt('L09'), eyes=5, mouth=5); faces.expr('KC', at('L10'), nxt('L11'), eyes=4); faces.expr('Bell', DUNK, at('L12'), eyes=5, mouth=5); faces.expr('Wayne', at('L03b'), at('L03b', .5), eyes=4)
    faces.finalize()
    V.pop_light(scene, [(0, 4.1, -4.5), (MX + 1, 5., -4.), (LX, 7., -4.)], exposure=-.35)
    for tag_, (up, zoom) in CAPTION_FIX.items():
        cam = next(o for o in bpy.data.objects if o.type == 'CAMERA' and o.name.endswith(' ' + tag_)); cam.data.shift_y = -up; cam.data.lens *= zoom
        for fc in (A.fcurves(cam.data) if cam.data.animation_data else ()):
            if fc.data_path == 'lens':
                for k in fc.keyframe_points: k.co.y *= zoom; k.handle_left.y *= zoom; k.handle_right.y *= zoom
    face_fill(scene, cov, cast)
    scene_audio(scene, P, AUD, 'EP44')
    from kc.sets_ep08 import smooth_materials
    smooth_materials()
    for name, frame in B.items(): scene.timeline_markers.new(name, frame=frame)
    scene['qa_v21'] = json.dumps(dict(spectacle_objects=['Bell tank', 'Giant bell', 'Sound ring'], exception_windows=[], sets=[dict(id=k, kind=v['kind']) for k, v in SETS.items()], vehicles=[], buildings=[]))
    scene['episode'] = 'EP44'; scene['shots'] = json.dumps(cov.shots)
    from kc import camsmooth_ep44; camsmooth_ep44.apply(scene)
    scene.frame_set(1); op = bpy.data.objects[cov.shots[0]['camera']]; loopcam.animation_data_clear(); loopcam.data.animation_data_clear()
    loopcam.matrix_world = op.matrix_world.copy(); loopcam.data.lens = op.data.lens
    scene.frame_set(1); scene.camera = op
    bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'ep44.blend'))
    (REPORT / 'build.log').write_text(f'Built {END - 1} frames, {len(cov.shots)} shots; lawn extras are placed per shot from the lens (flank)', encoding='utf-8')


if __name__ == '__main__':
    try: main()
    except Exception:
        (REPORT / 'build.log').write_text(traceback.format_exc(), encoding='utf-8'); raise
