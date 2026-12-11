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
