"""Vivid, layered backdrops (Kendal 2026-12-10, refs: bright Roblox town / storefront shorts).
Builds outside-the-window / beyond-the-parapet worlds: puffy clouds, low-poly pines, round trees, houses with
windows and doors, picket fences, roads with a yellow centre line, sidewalks, black lampposts, mailboxes, bins,
striped storefronts and a hazy skyline. Everything is decor: noclip, never 'solid', meant to sit off character
paths. Materials carry a little self-glow so they stay saturated without adding lights that leak into the sets."""
import math, random
import bpy
from . import rig
from .util import box, cyl, sphere, mat, emit_mat
from .sets_ep06 import label

_made = []


def vc(name, hexcol, glow=.9):
    c = rig.srgb(hexcol)
    return mat('VIV ' + name, c, rough=.6, emission=c, strength=glow)


def _n(o):
    for x in [o, *o.children_recursive]:
        x['noclip'] = True
        if 'solid' in x: del x['solid']
    _made.append(o); return o


def B(c, name, size, loc, m, rot=(0, 0, 0)): return _n(box(name, c, size, loc, m, bevel=0, rot=rot))
def S(c, name, r, loc, m, scale=(1, 1, 1), segs=10): return _n(sphere(name, c, r, loc, m, scale=scale, segs=segs))
def C(c, name, r, h, loc, m, r2=None, verts=12): return _n(cyl(name, c, r, h, loc, m, r2=r2, verts=verts))


def clouds(c, cx, cy, cz, n=7, spread=40, seed=1, night=False):
    rnd = random.Random(seed); m = emit_mat('VIV cloud' + (' night' if night else ''), rig.srgb('5A6FA8' if night else 'FFFFFF'), .5 if night else 1.6)
    for i in range(n):
        x = cx + rnd.uniform(-spread, spread); z = cz + rnd.uniform(-4, 6); y = cy + rnd.uniform(-5, 5)
        for k in range(5):
            S(c, 'Cloud puff', rnd.uniform(2.2, 3.6), (x + (k - 2) * 2.6, y, z + (1.4 if k in (1, 2, 3) else 0) + rnd.uniform(-.4, .4)), m, scale=(1.3, .8, .8), segs=12)


def pine_lp(c, x, y, z, s=1.0, col='0FA958'):
    g = vc('pine ' + col, col, .2); t = vc('trunk', '7A4A26', .1)
    C(c, 'LP pine trunk', .25 * s, 1.2 * s, (x, y, z + .6 * s), t)
    for k, (r, h) in enumerate(((1.9, 2.0), (1.5, 1.8), (1.05, 1.6), (.6, 1.3))):
        C(c, 'LP pine tier', r * s, h * s, (x, y, z + (1.6 + k * 1.15) * s), g, r2=.05 * s, verts=7)


def round_tree(c, x, y, z, s=1.0, col='3BB273'):
    C(c, 'Round tree trunk', .18 * s, 1.4 * s, (x, y, z + .7 * s), vc('trunk', '7A4A26', .1))
    S(c, 'Round tree crown', 1.1 * s, (x, y, z + 2.0 * s), vc('leaf ' + col, col, .22), segs=8)


def lamppost(c, x, y, z, night=False):
    k = vc('lamp black', '1B1B1F', 0)
    C(c, 'Lamppost pole', .07, 3.4, (x, y, z + 1.7), k); B(c, 'Lamppost arm', (.5, .08, .08), (x + .2, y, z + 3.4), k)
    S(c, 'Lamppost lamp', .17, (x + .42, y, z + 3.28), emit_mat('VIV lamp glow', rig.srgb('FFE29A'), 7 if night else 2.5), segs=8)


def house(c, x, y, z, w=4.0, d=4.0, h=3.0, wall='F6D55C', roof='C0392B', door='2E86DE', night=False, lights=False):
    """Facing -Y (towards the camera side)."""
    B(c, 'House wall', (w, d, h), (x, y, z + h / 2), vc('wall ' + wall, wall))
    # pitched roof from two slanted slabs
    for sx in (-1, 1):
        B(c, 'House roof', (w / 2 * 1.18, d + .4, .18), (x + sx * w / 4, y, z + h + w * .16), vc('roof ' + roof, roof), rot=(0, sx * .62, 0))
    B(c, 'House door', (.8, .05, 1.6), (x, y - d / 2 - .03, z + .8), vc('door ' + door, door))
    wm = emit_mat('VIV window ' + ('night' if night else 'day'), rig.srgb('FFC64D' if night else 'BFE8FF'), 3.2 if night else 1.2)
    fr = vc('frame white', 'FFFFFF', .15)
    for dx in (-w * .3, w * .3):
        B(c, 'House window frame', (.9, .04, .9), (x + dx, y - d / 2 - .02, z + h * .55), fr)
        B(c, 'House window', (.75, .05, .75), (x + dx, y - d / 2 - .04, z + h * .55), wm)
    if lights:
        cols = ('FF3B3B', '3BFF6E', 'FFD23B', '3BB5FF')
        for i in range(9):
            S(c, 'House xmas bulb', .07, (x - w / 2 + .2 + i * (w - .4) / 8, y - d / 2 - .1, z + h - .05), emit_mat('VIV bulb ' + cols[i % 4], rig.srgb(cols[i % 4]), 8), segs=6)


def fence(c, x0, x1, y, z):
    w = vc('fence white', 'FFFFFF', .2); n = int(abs(x1 - x0) / .35)
    B(c, 'Fence rail', (abs(x1 - x0), .05, .08), ((x0 + x1) / 2, y, z + .55), w)
    for i in range(n + 1): B(c, 'Fence picket', (.1, .05, .8), (x0 + i * (x1 - x0) / n, y, z + .4), w)


def road(c, x0, x1, y, z, width=6.0, night=False):
    L = abs(x1 - x0); cx = (x0 + x1) / 2
    B(c, 'Road asphalt', (L, width, .04), (cx, y, z + .02), vc('asphalt', '3A3D45', .05))
    for s in (-1, 1): B(c, 'Sidewalk', (L, 1.6, .12), (cx, y + s * (width / 2 + .8), z + .06), vc('sidewalk', 'C9CCD1', .12))
    for i in range(int(L / 3)): B(c, 'Road centre dash', (1.6, .18, .01), (x0 + 1.5 + i * 3, y, z + .045), emit_mat('VIV yellow line', rig.srgb('FFD23F'), 1.0 if night else .6))


def storefront(c, x, y, z, w=7.0, h=4.2, text='SNACKS', stripe=('E63946', 'FFD23F'), wall='FFFFFF', night=False):
    B(c, 'Store wall', (w, 1.0, h), (x, y, z + h / 2), vc('store ' + wall, wall))
    n = 9
    for i in range(n): B(c, 'Store awning stripe', (w / n, 1.4, .14), (x - w / 2 + (i + .5) * w / n, y - .9, z + h * .62), vc('stripe ' + stripe[i % 2], stripe[i % 2], .3), rot=(.35, 0, 0))
    B(c, 'Store window', (w * .7, .05, h * .35), (x, y - .53, z + h * .3), emit_mat('VIV shop glass', rig.srgb('FFE9B0' if night else 'A9E4FF'), 2.5 if night else 1.0))
    B(c, 'Store sign board', (w * .8, .1, .8), (x, y - .56, z + h * .88), vc('sign ' + stripe[0], stripe[0], .35))
    lab = label(c, 'Store sign text', text, (x, y - .64, z + h * .88), .5, emit_mat('VIV sign ink', rig.srgb('FFFFFF'), 2.0), rotation=(math.pi / 2, 0, 0)); _n(lab)


def skyline(c, cx, y, z, width=80, seed=3, night=False):
    rnd = random.Random(seed); cols = ('5B8DEF', '6FA0FF', '4A7BE0', '86AEFF') if not night else ('2B3566', '35407A', '252E5A', '3C4888')
    wm = emit_mat('VIV skyline window', rig.srgb('FFD27F'), 2.5)
    x = cx - width / 2
    while x < cx + width / 2:
        w = rnd.uniform(3, 7); h = rnd.uniform(8, 26); col = cols[rnd.randrange(4)]
        B(c, 'Skyline tower', (w, 4, h), (x + w / 2, y + rnd.uniform(-3, 3), z + h / 2), vc('sky ' + col, col, .45 if not night else .3))
        if night:
            for k in range(int(h / 3)):
                if rnd.random() < .55: B(c, 'Skyline window', (w * .6, .05, .5), (x + w / 2, y - 2.05, z + 1.5 + k * 3), wm)
        x += w + rnd.uniform(.3, 1.5)


HOUSE_COLS = [('FFC800', 'D7263D', '1E5EFF'), ('FFFFFF', '2E3A59', 'E63946'), ('C2452D', '263238', 'FFD000'),
              ('2EC4F1', 'FF7A00', 'FFFFFF'), ('FF5DA2', '7B2CBF', '00B050'), ('7ED957', 'E85D04', '1E5EFF')]


def town(c, cx, y0, z, width=36, rows=2, night=False, seed=7, store=None, lawn=None, sky=True):
    """Street scene running along X at depth y0 (facing -Y): sidewalk+road, then rows of houses with lawns, fences,
    trees, lampposts, mailbox/bin, low-poly pines and a skyline + clouds behind."""
    rnd = random.Random(seed)
    lc = lawn or ('3CB043' if not night else '2F6B3A')
    B(c, 'Town lawn', (width + 30, 70, .05), (cx, y0 + 32, z - .03), vc('lawn ' + lc, lc, .2 if not night else .08))
    road(c, cx - width / 2 - 10, cx + width / 2 + 10, y0, z, night=night)
    for i in range(int(width / 6) + 2):
        lamppost(c, cx - width / 2 - 4 + i * 6, y0 - 4.2, z, night)
    for r in range(rows):
        yy = y0 + 8 + r * 9
        x = cx - width / 2 - 4
        while x < cx + width / 2 + 4:
            wall, roof, door = HOUSE_COLS[rnd.randrange(len(HOUSE_COLS))]
            w = rnd.uniform(3.6, 4.8)
            if store and r == 0 and abs(x - cx) < 4:
                storefront(c, x + 3.5, yy, z, text=store, night=night); x += 8; continue
            house(c, x + w / 2, yy, z, w, 4.2, rnd.uniform(2.8, 3.6), wall, roof, door, night, lights=night)
            if r == 0: fence(c, x + .2, x + w - .2, yy - 3.4, z)
            if rnd.random() < .6: round_tree(c, x + w + .8, yy - 1.5, z, rnd.uniform(.9, 1.3))
            if r == 0 and rnd.random() < .4:
                B(c, 'Mailbox', (.3, .5, .3), (x + .5, yy - 3.8, z + 1.0), vc('mailbox', '1F4E9C', .2)); B(c, 'Mailbox post', (.08, .08, .9), (x + .5, yy - 3.8, z + .45), vc('post', '5B3A1E', .1))
            if r == 0 and rnd.random() < .35: B(c, 'Wheelie bin', (.5, .5, .8), (x + w - .4, yy - 3.0, z + .4), vc('bin red', 'D7263D', .25))
            x += w + 1.6
    for i in range(int(width / 5) + 4):
        pine_lp(c, cx - width / 2 - 8 + i * 5 + rnd.uniform(-1, 1), y0 + 28 + rnd.uniform(0, 6), z, rnd.uniform(1.2, 1.9))
    if not sky: return
    skyline(c, cx, y0 + 60, z - 1, width + 60, seed, night)
    clouds(c, cx, y0 + 80, z + 30, n=6, spread=width, seed=seed, night=night)


def made():
    out = list(_made); _made.clear(); return out


# ------------------------------------------------------------------ brief6 (2026-12-11): richer street builders
# New functions only; the builders above keep their behaviour (EP34/EP36 call them).
def haze_hex(hexcol, toward='9AD0FF', t=.4):
    """Blend a colour toward the sky horizon: cheap atmospheric depth for far layers."""
    a = [int(hexcol[i:i + 2], 16) for i in (0, 2, 4)]; b = [int(toward[i:i + 2], 16) for i in (0, 2, 4)]
    return ''.join('%02X' % round(x + (y - x) * t) for x, y in zip(a, b))


def car(c, x, y, z, body='E63946', yaw=0.0, night=False):
    """Chunky parked car, long axis along X (yaw rotates it)."""
    import mathutils
    R = mathutils.Matrix.Rotation(yaw, 3, 'Z')
    def P(dx, dy, dz): v = R @ mathutils.Vector((dx, dy, dz)); return (x + v.x, y + v.y, z + v.z)
    B(c, 'Car body', (3.4, 1.6, .7), P(0, 0, .65), vc('car ' + body, body, .35), rot=(0, 0, yaw))
    B(c, 'Car cabin', (1.9, 1.45, .62), P(-.2, 0, 1.3), vc('car ' + body, body, .35), rot=(0, 0, yaw))
    gl = emit_mat('VIV car glass', rig.srgb('BFE8FF'), .9)
    B(c, 'Car window', (1.7, 1.48, .42), P(-.2, 0, 1.33), gl, rot=(0, 0, yaw))
    tire = vc('tire', '1B1B1F', 0)
    for dx in (-1.1, 1.1):
        for dy in (-.75, .75):
            _n(cyl('Car wheel', c, .34, .26, P(dx, dy, .34), tire, axis='Y', verts=12, rot=(0, 0, yaw)))
    for dy in (-.5, .5):
        B(c, 'Car headlight', (.06, .3, .16), P(1.72, dy, .8), emit_mat('VIV headlight', rig.srgb('FFF3C4'), 6 if night else 1.5), rot=(0, 0, yaw))
        B(c, 'Car taillight', (.06, .3, .14), P(-1.72, dy, .8), emit_mat('VIV taillight', rig.srgb('FF2D2D'), 4 if night else 1.2), rot=(0, 0, yaw))


def bench(c, x, y, z, col='C0392B'):
    w = vc('bench ' + col, col, .25); k = vc('lamp black', '1B1B1F', 0)
    for i in range(3): B(c, 'Bench slat', (1.6, .14, .06), (x, y - .2 + i * .17, z + .48), w)
    B(c, 'Bench back', (1.6, .06, .36), (x, y + .26, z + .74), w)
    for dx in (-.7, .7): B(c, 'Bench leg', (.08, .5, .46), (x + dx, y, z + .23), k)


def hydrant(c, x, y, z):
    r = vc('hydrant', 'E53935', .35)
    C(c, 'Hydrant body', .16, .6, (x, y, z + .3), r); S(c, 'Hydrant cap', .17, (x, y, z + .62), r, segs=8)
    C(c, 'Hydrant nozzle', .07, .4, (x, y, z + .4), r)


def bike_rack(c, x, y, z, n=4):
    k = vc('rack steel', '9AA5B1', .2)
    for i in range(n):
        for dx in (-.18, .18): B(c, 'Bike rack bar', (.05, .05, .7), (x + i * .55 + dx, y, z + .35), k)
        B(c, 'Bike rack top', (.41, .05, .05), (x + i * .55, y, z + .7), k)


def trash_can(c, x, y, z, col='2E7D32'):
    g = vc('can ' + col, col, .3)
    C(c, 'Trash can', .26, .8, (x, y, z + .4), g); C(c, 'Trash lid', .3, .08, (x, y, z + .84), vc('lamp black', '1B1B1F', 0))


def bush(c, x, y, z, s=1.0, col='2FA84F', seed=0):
    rnd = random.Random(seed); g = vc('bush ' + col, col, .22)
    for k in range(3):
        S(c, 'Bush puff', rnd.uniform(.45, .65) * s, (x + (k - 1) * .5 * s, y + rnd.uniform(-.15, .15), z + .4 * s), g, segs=8)


def flowers(c, x0, x1, y, z, seed=0):
    rnd = random.Random(seed); cols = ('FF4D6D', 'FFD23F', 'FFFFFF', 'B983FF', 'FF8C42')
    B(c, 'Flower bed soil', (abs(x1 - x0), .5, .12), ((x0 + x1) / 2, y, z + .06), vc('soil', '6D4C41', .05))
    n = int(abs(x1 - x0) / .28)
    for i in range(n):
        S(c, 'Flower', .09, (x0 + (i + .5) * (x1 - x0) / n, y + rnd.uniform(-.15, .15), z + .2 + rnd.uniform(0, .08)), vc('flower ' + cols[i % 5], cols[i % 5], .5), segs=6)


def poplar(c, x, y, z, s=1.0, col='1E9E5A'):
    C(c, 'Poplar trunk', .14 * s, 1.0 * s, (x, y, z + .5 * s), vc('trunk', '7A4A26', .1))
    S(c, 'Poplar crown', .8 * s, (x, y, z + 2.6 * s), vc('leaf ' + col, col, .22), scale=(1, 1, 2.2), segs=8)


def rooftop_kit(c, x, y, z, w, d, seed=0):
    """AC units, a vent stack, an antenna and sometimes a water tank on a flat roof at height z."""
    rnd = random.Random(seed); grey = vc('roof unit', 'B0BEC5', .2); dark = vc('roof dark', '546E7A', .1)
    for k in range(rnd.randint(1, 3)):
        B(c, 'Roof AC unit', (.9, .7, .6), (x + rnd.uniform(-w * .35, w * .35), y + rnd.uniform(-d * .3, d * .3), z + .3), grey)
    C(c, 'Roof vent', .15, .8, (x + rnd.uniform(-w * .3, w * .3), y, z + .4), dark)
    C(c, 'Roof antenna', .03, 2.4, (x + w * .3, y + d * .2, z + 1.2), dark)
    if rnd.random() < .5:
        wt = vc('water tank', 'A0522D', .2)
        C(c, 'Water tank', .7, 1.2, (x - w * .25, y - d * .1, z + 1.3), wt)
        C(c, 'Water tank roof', .75, .5, (x - w * .25, y - d * .1, z + 2.15), wt, r2=.05)
        for dx in (-.4, .4): B(c, 'Water tank leg', (.08, .08, .7), (x - w * .25 + dx, y - d * .1, z + .35), dark)


def skyline_layer(c, cx, y, z, width=120, seed=11, haze=.45, sky='9AD0FF', night=False, hmin=10, hmax=34):
    """A further skyline band, tinted toward the horizon colour (hazier with distance), with window bands + roof kit."""
    rnd = random.Random(seed); base = ('5B8DEF', '6FA0FF', '4A7BE0', '86AEFF', '7B9CFF', '5FA8D3') if not night else ('2B3566', '35407A', '252E5A', '3C4888')
    x = cx - width / 2
    while x < cx + width / 2:
        w = rnd.uniform(4, 9); h = rnd.uniform(hmin, hmax); col = haze_hex(base[rnd.randrange(len(base))], sky, haze)
        yy = y + rnd.uniform(-4, 4)
        B(c, 'Skyline far tower', (w, 5, h), (x + w / 2, yy, z + h / 2), vc('skyfar ' + col, col, .5))
        wcol = haze_hex('FFE08A' if night else 'D8F1FF', sky, haze * .6)
        for k in range(int(h / 2.2)):
            if rnd.random() < .5: B(c, 'Skyline far window band', (w * .7, .05, .35), (x + w / 2, yy - 2.55, z + 1.2 + k * 2.2), emit_mat('VIV far win ' + wcol, rig.srgb(wcol), 1.3))
        if rnd.random() < .45: C(c, 'Skyline far spire', .12, rnd.uniform(2, 5), (x + w / 2, yy, z + h + 1.5), vc('skyfar ' + col, col, .5))
        x += w + rnd.uniform(.5, 2.5)


def cloud_cluster(c, x, y, z, s=1.0, seed=0, night=False):
    """Cumulus: a flat-ish base of wide puffs plus a taller billowing top."""
    rnd = random.Random(seed)
    m = emit_mat('VIV cloud' + (' night' if night else ''), rig.srgb('5A6FA8' if night else 'FFFFFF'), .5 if night else 1.6)
    sh = emit_mat('VIV cloud shade', rig.srgb('DDE9FA'), 1.3)
    for k in range(7):
        S(c, 'Cloud base puff', rnd.uniform(2.4, 3.2) * s, (x + (k - 3) * 2.4 * s, y + rnd.uniform(-2, 2), z + rnd.uniform(-.3, .3) * s), sh if k % 2 else m, scale=(1.4, .9, .55), segs=12)
    for k in range(5):
        S(c, 'Cloud top puff', rnd.uniform(2.6, 3.8) * s, (x + (k - 2) * 2.6 * s + rnd.uniform(-.8, .8), y + rnd.uniform(-1.5, 1.5), z + (1.8 + rnd.uniform(0, 2.2)) * s), m, scale=(1.1, .9, .9), segs=12)


def crosswalk(c, x, y, z, width=6.0):
    w = vc('crosswalk', 'FFFFFF', .35)
    for i in range(7): B(c, 'Crosswalk stripe', (.45, width * .9, .012), (x - 1.5 + i * .5, y, z + .05), w)


def curb(c, x0, x1, y, z):
    B(c, 'Curb', (abs(x1 - x0), .2, .18), ((x0 + x1) / 2, y, z + .09), vc('curb', 'E0E3E8', .2))


def house_extras(c, wall_obj, night=False, seed=0):
    """Dress a house built by house(): chimney, satellite dish, flower box, porch light, upper window, awning."""
    rnd = random.Random(seed); x, y, z0 = wall_obj.location; w, d, h = wall_obj.dimensions; z = z0 - h / 2
    br = vc('chimney', 'A1483C', .2)
    B(c, 'House chimney', (.5, .5, 1.3), (x + w * .28, y + d * .1, z + h + w * .16 + .4), br)
    if rnd.random() < .6:
        C(c, 'House dish', .28, .06, (x - w * .3, y - d / 2 + .3, z + h + .1), vc('dish', 'ECEFF1', .3), r2=.12)
    fb = vc('flower box', '8D6E63', .2)
    for dx in (-w * .3, w * .3):
        B(c, 'House flower box', (.95, .22, .18), (x + dx, y - d / 2 - .12, z + h * .55 - .52), fb)
        for k in range(4):
            col = ('FF4D6D', 'FFD23F', 'FFFFFF', 'B983FF')[(k + seed) % 4]
            S(c, 'House flower', .08, (x + dx - .33 + k * .22, y - d / 2 - .14, z + h * .55 - .38), vc('flower ' + col, col, .5), segs=6)
    S(c, 'House porch light', .1, (x + .6, y - d / 2 - .08, z + 1.75), emit_mat('VIV porch glow', rig.srgb('FFD27A'), 6 if night else 2.5), segs=8)
    if rnd.random() < .5:
        aw = ('2A9D8F', 'E76F51', '264653', 'F4A261')[seed % 4]
        B(c, 'House door awning', (1.2, .7, .1), (x, y - d / 2 - .35, z + 1.85), vc('awning ' + aw, aw, .3), rot=(.3, 0, 0))


def store_extras(c, wall_obj, seed=0, night=False):
    x, y, z0 = wall_obj.location; w, d, h = wall_obj.dimensions; z = z0 - h / 2
    rooftop_kit(c, x, y, z + h, w, d, seed)
    for dx in (-w * .38, w * .38):
        S(c, 'Store planter bush', .38, (x + dx, y - d / 2 - .55, z + .45), vc('bush 2FA84F', '2FA84F', .22), segs=8)
        B(c, 'Store planter', (.7, .7, .4), (x + dx, y - d / 2 - .55, z + .2), vc('planter', 'ECEFF1', .25))
    B(c, 'Store neon OPEN', (.9, .04, .3), (x + w * .25, y - d / 2 - .06, z + h * .32), emit_mat('VIV neon pink', rig.srgb('FF4FD8'), 4))
