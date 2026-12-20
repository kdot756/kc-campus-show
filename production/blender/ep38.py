"""EP38 Santa Laser Shootout (Part 2, Kendal's requested two-parter remake of EP33 in the EP35-v5 / EP36 style): the sedan skids
into the North Pole, Wayne knitting at the frosted window, sobbing Santa, Mir's rizz line, the reindeer laser crossfire, Caldie's
Burna snowballs, KC's boost-and-ramp vault through the window with the textbook, Michael rings the bell, the wish is reversed.
One location: courtyard (y < 6) in front of the workshop, workshop interior behind its front wall (y > 6). Structure follows ep37.py."""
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

ROOT = HERE.parents[1]; AUD = ROOT / 'Audio/EP38'; REPORT = HERE / 'renders/EP38'
REPORT.mkdir(parents=True, exist_ok=True)
P = json.loads((AUD / 'timeline.json').read_text(encoding='utf-8')); END = P['end']
ROWS = {r['id']: r for r in P['lines']}; B = P['beats']
WHO = {'Santa Claus': 'Santa', 'Mrs. Claus': 'MrsClaus', 'Dean Vance': 'Dean'}
OX = 40.0  # Dean Vance's office (Kendal 2026-12-15: L11 must read as a phone call, so we see Dean yelling into his phone)
def at(lid, t=0): r = ROWS[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
def nxt(lid):
    ids = [r['id'] for r in P['lines']]; i = ids.index(lid)
    return P['lines'][i + 1]['f0'] if i + 1 < len(ids) else END - 3
def face(p, q): return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) + 90

CLAUS = 1.6
WALL_Y = 6.0
DOORS = (2.5, WALL_Y); WIN = (-4.0, WALL_Y)
CAR0 = (-6.5, -1.6)
MOUND = (2.0, 1.25)
CONVEYOR = (4.6, .6)
BELL = (-.4, 10.6)
CHAIR = (-6.6, 8.4)
SKID0, SKID1 = at('L02'), at('L02', .3)
WHISTLE, LAND, MOUNT, INSIDE = at('L05', .2), at('L05', .45), at('L05', .55), at('L05', .92)
FIRE0, FIRE1 = at('L06', .5), at('L08a', .95)
GRAB, SHOCK = B['BELL_GRAB'], B['IMPACT_SHOCKWAVE']
VAULT = B['IMPACT_VAULT']
LAND2 = nxt('L08b')
SHRINK0 = at('L09')


def courtyard(c):
    s = 'courtyard'
    solid('courtyard snow', c, (60, 44, .15), (0, -4, -.09), color('North Pole snow', 'B9D4F2'))
    # workshop front wall (y = 6) with the factory-door gap (x 1..4, z 0..4.2) and the tall frosted window (x -5.2..-2.8, z .9..3.6)
    red = color('Workshop red', 'B5172B'); trim = color('Workshop trim', 'FFF4DB'); wood = color('Workshop timber', '7A4A21')
    for nm, size, loc in (('west', (3.8, .3, 6.0), (-7.1, WALL_Y, 3.0)), ('win low', (2.4, .3, .9), (-4.0, WALL_Y, .45)),
                          ('win top', (2.4, .3, 2.4), (-4.0, WALL_Y, 4.8)), ('mid', (3.8, .3, 6.0), (-.9, WALL_Y, 3.0)),
                          ('door top', (3.0, .3, 1.8), (2.5, WALL_Y, 5.1)), ('east', (5.0, .3, 6.0), (6.5, WALL_Y, 3.0))):
        tag(solid(s + ' workshop wall ' + nm, c, size, loc, red), s, 'wall_surface', None)
    roof = box('Workshop roof', c, (19.4, 7, .5), (0, WALL_Y + 3.4, 6.2), color('Roof snow', 'FFFFFF')); roof['noclip'] = True
    box('Roof trim', c, (19.6, .3, .3), (0, WALL_Y - .2, 5.95), trim)['noclip'] = True
    tag([box('Window frame', c, (2.6, .4, .12), (WIN[0], WALL_Y - .02, z), wood) for z in (.88, 3.62)] +
        [box('Window jamb', c, (.12, .4, 2.8), (WIN[0] + dx, WALL_Y - .02, 2.25), wood) for dx in (-1.25, 1.25)] +
        [box('Window frost', c, (.5, .05, .4), (WIN[0] + dx, WALL_Y - .2, z), color('Frost', 'DDF1FF')) for dx in (-1.0, 1.0) for z in (1.1, 3.4)], s, 'wall_detail', 'frosted-window')
    for o in c.objects:
        if o.name.startswith('Window frost'): o['noclip'] = True
    tag([label(c, 'Workshop sign', "SANTA'S WORKSHOP", (0, WALL_Y - .17, 5.45), .45, color('Sign gold', 'F4D35E'), rotation=FRONT)], s, 'wall_detail', 'sign')
    tag(string_lights(c, (-8.8, WALL_Y - .2, 4.4), (8.8, WALL_Y - .2, 4.4), n=34, sag=.3), s, 'wall_detail', 'string-lights')
    tag([box('Door frame', c, (.2, .4, 4.2), (DOORS[0] + dx, WALL_Y - .02, 2.1), wood) for dx in (-1.6, 1.6)], s, 'wall_detail', 'door-frame')
    # props: Santa's snow seat, conveyor, snowbanks, candy-cane lamps, pines, gift piles
    tag([solid('Santa snow seat', c, (1.1, .8, .45), (MOUND[0], MOUND[1], .225), color('Snow seat', 'F4F9FF'))], s, 'dressing', 'snow-seat')
    belt = color('Conveyor belt', '2B2D42'); steel = color('Conveyor steel', 'A8B2BD', metal=.6)
    tag([solid('Conveyor top', c, (3.2, .8, .12), (CONVEYOR[0], CONVEYOR[1], 1.5), belt)] +
        [solid('Conveyor leg', c, (.12, .12, 1.45), (CONVEYOR[0] + dx, CONVEYOR[1] + dy, .72), steel) for dx in (-1.5, 1.5) for dy in (-.35, .35)] +
        [box('Conveyor toy', c, (.3, .3, .3), (CONVEYOR[0] - 1.0 + .7 * k, CONVEYOR[1], 1.71), color('Toy ' + h, h)) for k, h in enumerate(('E63946', '3A86FF', 'FFD23F', '8AC926'))], s, 'dressing', 'toy-conveyor')
    for o in c.objects:
        if o.name.startswith('Conveyor toy'): o['noclip'] = True
    for name, (x, y, sx, sy, sz) in (('bank-west', (-3.0, -1.6, 1.0, .55, .45)), ('bank-mid', (2.4, -2.6, 1.0, .6, .45)), ('bank-east', (5.6, -2.2, 1.0, .6, .45)),
                                     ('ramp', (-4.0, 4.4, 1.0, .6, .45))):
        tag(V.snowbank(c, x, y, sx, sy, sz), s, 'dressing', name)
    tag([o for x in (-8.5, 8.5) for o in V.lamppost(c, x, -3.8)], s, 'dressing', 'lampposts')
    tag([o for x, y, sc in ((-11, 3, 1.3), (11, 3, 1.3), (-13, -3, 1.1), (13, -4, 1.1)) for o in V.pine(c, x, y, s=sc)], s, 'dressing', 'pines')
    tag([o for x in range(-36, 40, 8) for o in V.pine(c, x, 22 + (x % 5), z=-.1, s=1.8)], s, 'wall_detail', 'pine-ridge')
    tag([cyl('Candy pole', c, .1, 3.0, (x, 4.8, 1.5), color('Cane red', 'E63946')) for x in (-1.0, 6.0)] +
        [sphere('Candy pole top', c, .18, (x, 4.8, 3.1), color('Cane white', 'FFFFFF'), segs=10) for x in (-1.0, 6.0)], s, 'dressing', 'candy-poles')
    rnd = random.Random(38); gifts = []
    for i, (gx, gy) in enumerate(((7.4, 4.6), (8.0, 4.4), (-8.4, 4.6), (-7.6, 4.8), (7.2, -4.6))):
        h = rnd.uniform(.4, .65); hx = ('D62828', '2A9D8F', 'F4D35E', '7B2CBF', 'FF7A00')[i % 5]
        gifts.append(solid('Gift box', c, (.6, .55, h), (gx, gy, h / 2), color('Gift ' + hx, hx)))
    tag(gifts, s, 'dressing', 'gift-piles')
    VV.made(); VV.clouds(c, 0, 30, 14, n=7, spread=50, seed=38); tag(VV.made(), s, 'wall_detail', 'clouds')
    # south side: a row of lit elf cottages facing the workshop, so shots looking south are not bare snow
    hues = ('E63946', '2A9D8F', 'F4A261', '7B2CBF', '3A86FF', 'FF006E', '8AC926', 'FFB703', 'D62828')
    glow = emit_mat('Cottage window glow', rig.srgb('FFD27A'), 3)
    cott = []
    for i, x in enumerate(range(-20, 21, 5)):
        y = -11.5 + (.6 if i % 2 else 0); hx = hues[i % len(hues)]
        cott += [box('Cottage', c, (3.4, 2.6, 2.8), (x, y, 1.4), color('Cottage ' + hx, hx)),
                 box('Cottage roof snow', c, (3.8, 3.0, .45), (x, y, 3.0), color('Roof snow', 'FFFFFF')),
                 box('Cottage door', c, (.8, .06, 1.5), (x, y + 1.31, .75), color('Cottage door', '7A4A21')),
                 box('Cottage window', c, (.7, .06, .6), (x - 1.0, y + 1.31, 1.7), glow), box('Cottage window', c, (.7, .06, .6), (x + 1.0, y + 1.31, 1.7), glow),
                 box('Cottage chimney', c, (.4, .4, .9), (x + .9, y - .5, 3.5), color('Chimney', '9C2A2A'))]
    cott += string_lights(c, (-21, -10.1, 2.9), (21, -10.1, 2.9), n=40, sag=.25)
    for o in cott: o['noclip'] = True
    tag(cott, s, 'wall_detail', 'elf-cottages')
    tag([o for x in range(-28, 30, 7) for o in V.pine(c, x, -17 - (x % 3), z=0, s=1.6)], s, 'wall_detail', 'pine-ridge-south')
    # candy-stripe path from the parking spot to the factory doors (decor, flat)
    path = [box('Candy path tile', c, (.9, .9, .012), (-5.0 + .9 * k * .82, -1.2 + .9 * k * .55, .008), color('Path ' + ('red' if k % 2 else 'white'), 'E63946' if k % 2 else 'FFF4F4')) for k in range(12)]
    for o in path: o['noclip'] = True
    tag(path, s, 'dressing', 'candy-path')
    light(c, s + ' key', (-2, -10, 8), (0, 1, 1.2), 3800, 13, (1, .92, .82))
    light(c, s + ' fill', (8, -5, 5), (0, 1, 1.2), 1600, 8, (.85, .92, 1))
    light(c, s + ' rim red', (-8, 5, 5), (0, 0, 1.4), 1300, 7, (1, .5, .5))
    light(c, s + ' rim green', (8, 5, 5), (0, 0, 1.4), 1300, 7, (.55, 1, .65))


def workshop(c):
    s = 'workshop'
    solid('workshop floor', c, (18.6, 10, .15), (0, 11, -.08), color('Workshop floor', 'B5172B'))
    tiles = [box('Workshop floor tile', c, (1.0, 1.0, .012), (-8.5 + i, 6.6 + j, .006), color('Workshop tile', 'F0E7D0')) for i in range(18) for j in range(9) if (i + j) % 2 == 0]
    for o in tiles: o['noclip'] = True
    green = color('Workshop green paint', '1E7A46'); cream = color('Workshop cream paint', 'F2E3C6')
    tag(solid(s + ' back wall', c, (18.6, .3, 6), (0, 16, 3), green), s, 'wall_surface', None)
    for sx in (-1, 1): tag(solid(s + ' side wall', c, (.3, 10, 6), (9.3 * sx, 11, 3), cream), s, 'wall_surface', None)
    tag([label(c, 'Workshop banner', 'NICE LIST HQ', (0, 15.83, 4.3), .4, color('Banner gold', 'F4D35E'), rotation=FRONT)], s, 'wall_detail', 'banner')
    tag(string_lights(c, (-9, 15.8, 5.0), (9, 15.8, 5.0), n=30, sag=.3), s, 'wall_detail', 'string-lights')
    tag([rig.torus('Wreath', c, .4, .1, (x, 15.82, 3.0), color('Wreath green', '2D6A4F'), None, rot=(math.pi / 2, 0, 0)) for x in (-5, 5)], s, 'wall_detail', 'wreaths')
    shelf = color('Shelf wood', '8D5A3B')
    tag([solid('Toy shelf', c, (3.2, .6, 2.4), (x, 15.4, 1.2), shelf) for x in (-6.0, 6.0)] +
        [box('Shelf toy', c, (.35, .35, .35), (x + dx, 15.05, z), color('Toy ' + h, h)) for x in (-6.0, 6.0) for dx, h in ((-1.0, 'E63946'), (0, '3A86FF'), (1.0, 'FFD23F')) for z in (.9, 1.8)], s, 'dressing', 'toy-shelves')
    tag([solid('Bell pedestal', c, (.6, .6, 1.0), (BELL[0], BELL[1], .5), color('Pedestal', 'F4D35E'))], s, 'dressing', 'bell-pedestal')
    tag([solid('Workbench', c, (2.4, .9, .85), (5.4, 9.6, .43), shelf)] + [box('Bench toy', c, (.3, .3, .3), (4.8 + .6 * k, 9.6, 1.01), color('Toy ' + h, h)) for k, h in enumerate(('8AC926', 'FF006E', '3A86FF'))], s, 'dressing', 'workbench')
    tag([solid('Cookie table', c, (1.2, .8, .8), (7.4, 13.0, .4), color('Cookie table', 'C1121F'))] + [cyl('Cookie jar', c, .22, .45, (7.4, 13.0, 1.03), color('Jar glass', 'BFE3FF'))], s, 'dressing', 'cookie-jar')
    tag([solid('Knitting chair seat', c, (.8, .8, .45), (CHAIR[0], CHAIR[1], .225), color('Chair plum', '6A4C93')), solid('Knitting chair back', c, (.8, .15, 1.0), (CHAIR[0], CHAIR[1] + .45, .7), color('Chair plum', '6A4C93'))], s, 'dressing', 'knitting-chair')
    tag(V.pine(c, -7.6, 14.0, s=.95), s, 'dressing', 'workshop-tree')
    rnd = random.Random(381); gifts = []
    for i, (gx, gy) in enumerate(((-8.4, 12.0), (8.4, 7.2), (-2.6, 15.2), (2.6, 15.2))):
        h = rnd.uniform(.4, .6); hx = ('7B2CBF', 'FF7A00', '2A9D8F', 'D62828')[i]
        gifts.append(solid('Workshop gift', c, (.6, .55, h), (gx, gy, h / 2), color('Gift ' + hx, hx)))
    tag(gifts, s, 'dressing', 'gift-piles')
    tag([box('Workshop rug', c, (5, 3, .012), (0, 10.4, .015), color('Rug red', 'D62828'))], s, 'dressing', 'rug')
    light(c, s + ' key', (0, 7.0, 5.5), (0, 11, 1.2), 2600, 9, (1, .88, .7))
    light(c, s + ' fill', (6, 8, 4.5), (0, 11, 1.2), 1300, 6, (1, .95, .9))
    light(c, s + ' rim red', (-7, 15, 4.5), (0, 10, 1.4), 1000, 6, (1, .5, .5))
    light(c, s + ' rim gold', (7, 15, 4.5), (0, 10, 1.4), 1000, 6, (1, .85, .5))


def office(c):
    """Dean Vance's campus office, far from the North Pole (x = OX). Only used for his L11 phone call."""
    s = 'office'
    paint = color('Dean office royal blue', '3A5BA0'); side = color('Dean office teal', '1F7A8C'); trim = color('Dean office trim', 'FFFFFF')
    wood = color('Dean office walnut', '8B5A2B'); navy = color('Dean office navy', '264653'); green = color('Dean office wainscot', '6B4226')
    solid('Dean office floor', c, (12, 10, .15), (OX, 0, -.08), wood)
    tag(solid(s + ' back wall', c, (12, .3, 4.2), (OX, 4.15, 2.1), paint), s, 'wall_surface', None)
    for sx in (-1, 1): tag(solid(s + ' side wall', c, (.3, 10, 4.2), (OX + 6 * sx, 0, 2.1), side), s, 'wall_surface', None)
    win = [box('Dean window view', c, (3.6, .04, 2.2), (OX + 3.0, 3.98, 2.2), emit_mat('Dean window snowy sky', rig.srgb('8FD3FF'), 1.6))]
    win += [box('Dean window frame', c, (3.8, .08, .12), (OX + 3.0, 3.95, z), trim) for z in (1.1, 3.3)]
    win += [box('Dean window mullion', c, (.1, .08, 2.3), (OX + 3.0 + x, 3.95, 2.2), trim) for x in (-1.85, 0, 1.85)]
    tag(win, s, 'wall_detail', 'window')
    tag([label(c, 'Dean plaque', 'DEAN OF HOUSING', (OX - 2.2, 3.98, 3.4), .26, color('Dean plaque gold', 'E9C46A', metal=.5), rotation=FRONT)], s, 'wall_detail', 'plaque')
    tag([box('Dean photo', c, (.55, .04, .45), (OX - 3.4 + i * .75, 3.98, 2.3 + (i % 2) * .45), color('Dean frame ' + h, h)) for i, h in enumerate(('1D3557', 'E63946', '457B9D'))], s, 'wall_detail', 'photos')
    tag([box('Dean wainscot', c, (12, .04, 1.0), (OX, 3.98, .5), green), box('Dean chair rail', c, (12, .06, .08), (OX, 3.97, 1.02), trim)], s, 'wall_detail', 'wainscot')
    tag([solid('Dean desk top', c, (1.8, .9, .07), (OX - 2.6, 2.5, .76), color('Dean desk oak', 'B07A45'))] +
        [solid('Dean desk leg', c, (.08, .8, .72), (OX - 2.6 + dx, 2.5, .36), navy) for dx in (-.84, .84)], s, 'dressing', 'desk')
    tag([cyl('Dean desk mug', c, .06, .14, (OX - 3.1, 2.4, .87), color('Dean mug white', 'FFFFFF')), box('Dean pink slips', c, (.24, .16, .03), (OX - 2.2, 2.4, .81), color('Dean slip pink', 'FF8FB8'))], s, 'dressing', 'desk-props')
    tag([solid('Dean chair seat', c, (.55, .55, .1), (OX - 2.6, 3.3, .42), navy), solid('Dean chair back', c, (.55, .1, .6), (OX - 2.6, 3.6, .8), navy)], s, 'dressing', 'chair')
    tag([solid('Dean bookshelf', c, (1.4, .4, 2.0), (OX - 5.4, 3.6, 1.0), wood)] + [box('Dean book', c, (.12, .3, .3), (OX - 5.9 + i * .3, 3.55, 1.3 + (i % 2) * .6), color('Dean book ' + h, h)) for i, h in enumerate(('E63946', '2A9D8F', 'E9C46A', '264653'))], s, 'dressing', 'bookshelf')
    tag([solid('Dean filing', c, (.6, .6, 1.2), (OX - 5.4, 1.6, .6), color('Dean filing grey', '8D99AE'))], s, 'dressing', 'filing')
    tag([cyl('Dean plant pot', c, .25, .45, (OX + 5.2, 3.4, .23), color('Dean pot', 'D35400')), sphere('Dean plant', c, .5, (OX + 5.2, 3.4, .9), green)], s, 'dressing', 'plant')
    tag([solid('Dean coat rack', c, (.06, .06, 1.8), (OX + 4.4, 3.6, .9), color('Dean rack brass', 'C9A227', metal=.5)), sphere('Dean rack hat', c, .2, (OX + 4.4, 3.6, 1.85), color('Dean hat grey', '6C757D'))], s, 'dressing', 'coat-rack')
    tag([box('Dean rug', c, (4.0, 3.0, .012), (OX, .6, .01), color('Dean rug crimson', 'B5303C'))], s, 'dressing', 'rug')
    tag([solid('Dean lamp pole', c, (.05, .05, 1.5), (OX + 5.2, 1.4, .75), color('Dean lamp brass', 'C9A227')), V.cone('Dean lamp shade', c, .3, .18, .35, (OX + 5.2, 1.4, 1.65), side)], s, 'dressing', 'lamp')
    tag([solid('Dean trophy shelf', c, (1.2, .4, 1.0), (OX - .9, 3.7, .5), wood), cyl('Dean trophy', c, .12, .35, (OX - .9, 3.7, 1.18), color('Dean trophy gold', 'F4D35E', metal=.6))], s, 'dressing', 'trophy')
    light(c, 'Dean office key', (OX + 2, -6, 5), (OX, 1, 1.3), 2000, 8, (1, .93, .8))
    light(c, 'Dean office fill', (OX - 5, -3, 4), (OX, 1, 1.2), 900, 6, (1, .95, .9))
    light(c, 'Dean office red rim', (OX - 4, 3.5, 4), (OX, 1, 1.5), 1200, 5, (1, .4, .35))
    light(c, 'Dean office window glow', (OX + 3, 3.5, 3), (OX, 1, 1.5), 900, 4, (.7, .85, 1))


EXTRAS = {  # background: two North Pole elves (a little shorter) + two campus kids who came along from EP37 (same outfits as there)
    'ExtraElfJingle': dict(skin='D6A579', face='toby', hair='waves', hair_col=rig.srgb('3B2314'), shirt=rig.srgb('2A9D8F'), sleeves='long', tall=.9,
                           pants=rig.srgb('E63946'), pants_kind='canvas', pants_len='long', shoes=rig.srgb('2B2D42'), sole=rig.srgb('111111'), outfit='teal-red-elf'),
    'ExtraElfSprout': dict(skin='C68642', face='wayne', hair='lowcut', hair_col=rig.srgb('2A1B12'), shirt=rig.srgb('8AC926'), sleeves='long', tall=.9,
                           pants=rig.srgb('7B2CBF'), pants_kind='denim', pants_len='long', shoes=rig.srgb('F4F1DE'), sole=rig.srgb('E0DCC8'), outfit='lime-purple-elf'),
    'ExtraNoel': dict(skin='C68642', face='toby', hair='bedhead', hair_col=rig.srgb('3B2314'), shirt=rig.srgb('C1121F'), sleeves='long',
                      pants=rig.srgb('F2E3C6'), pants_kind='canvas', pants_len='long', shoes=rig.srgb('FFFFFF'), sole=rig.srgb('DDDDDD'), outfit='red-cream'),
    'ExtraSky': dict(skin='8D5524', face='mir', hair='locs', hair_col=rig.srgb('1A1110'), shirt=rig.srgb('90E0EF'), sleeves='long',
                     pants=rig.srgb('3D405B'), pants_kind='denim', pants_len='long', shoes=rig.srgb('F4F1DE'), sole=rig.srgb('E0DCC8'), outfit='ice-slate'),
}


def new_cast():
    rig.SKIN['Santa'] = rig.srgb('F5D0B5')
    rig.CAST['Santa'] = dict(rig.CAST['Wayne'], face='dean', hair='none', hair_col=rig.srgb('FFFFFF'), shirt=rig.srgb('DC2626'), pants=rig.srgb('DC2626'),
                             shoes=rig.srgb('171C26'), sole=rig.srgb('171C26'), lanyard=False, sleeves='long', tall=1.2)
    rig.CAST['Santa'].pop('cuffs', None)
    rig.SKIN['MrsClaus'] = rig.srgb('F3D2C1')
    rig.CAST['MrsClaus'] = dict(face='kc', hair='none', hair_col=rig.srgb('DCE2E8'), shirt=rig.srgb('B91C1C'), sleeves='long', pants=rig.srgb('B91C1C'),
                                pants_kind='canvas', pants_len='long', shoes=rig.srgb('F8FAFC'), sole=rig.srgb('D8DDE4'), glasses=True, wire=True, tall=CLAUS, heavy=True)
    for i, (shirt, pants) in enumerate((('23966F', '36516D'), ('A92D47', '36516D'))):
        n = 'Elf' + str(i + 1); rig.SKIN[n] = rig.srgb('D6A579')
        rig.CAST[n] = dict(rig.CAST['Toby'], hair='waves', shirt=rig.srgb(shirt), pants=rig.srgb(pants), stripes=None, checks=None, slippers=False, tall=.75)
    cast = V.build_cast(['KC', 'Mir', 'Michael', 'Wayne', 'Caldie', 'Terry', 'Santa', 'MrsClaus', 'Elf1', 'Elf2', 'Dean'], {k: dict(v) for k, v in EXTRAS.items()})
    a = cast['MrsClaus']; c = a['Root'].users_collection[0]
    silver = color('Mrs Claus silver bun', 'DCE2E8'); fur = color('Mrs Claus white fur', 'F8FAFC')
    sphere('Silver hair cap', c, .205, (0, .02, .31), silver, a['Head'], scale=(1.03, 1, .53))
    sphere('Silver bun', c, .15, (0, .18, .41), silver, a['Head'])
    box('Coat fur hem', c, (.59, .34, .09), (0, 0, .035), fur, a['Torso'])
    box('Coat fur placket', c, (.06, .015, .48), (0, -.17, .32), fur, a['Torso'])
    box('Coat belt front', c, (.58, .018, .09), (0, -.18, .21), color('Mrs Claus belt', '20252A'), a['Torso'])
    box('Coat buckle', c, (.13, .02, .10), (0, -.198, .21), color('Mrs Claus buckle', 'EABD4F'), a['Torso'])
    s = cast['Santa']; c = s['Root'].users_collection[0]; white = color('Santa fur', 'FFFFFF')
    sphere('Santa beard', c, .19, (0, -.17, .0), white, s['Head'], scale=(1.0, .45, .6))
    sphere('Santa moustache', c, .08, (0, -.215, .13), white, s['Head'], scale=(1.5, .45, .4))
    cyl('Santa hat', c, .2, .3, (0, 0, .42), color('Santa hat red', 'DC2626'), s['Head'], r2=.04)
    sphere('Santa hat pom', c, .06, (0, 0, .6), white, s['Head'], segs=10)
    box('Santa coat hem', c, (.6, .35, .08), (0, 0, .03), white, s['Torso']); box('Santa belt', c, (.6, .36, .08), (0, 0, .22), color('Santa belt', '1A1C20'), s['Torso'])
    for n in ('Elf1', 'Elf2'):
        e = cast[n]; c = e['Root'].users_collection[0]
        cyl(n + ' hat', c, .2, .32, (0, 0, .42), color('Elf hat ' + n, '1E7A46' if n == 'Elf1' else 'C1121F'), e['Head'], r2=.03)
        sphere(n + ' hat bell', c, .05, (0, 0, .6), color('Elf bell', 'F4D35E', metal=.6), e['Head'], segs=8)
    for n, x in cast.items(): V.mark_actor(x, n)
    return cast


def reindeer(c):
    r = empty('Reindeer', c, (0, 0, 0))
    brown = color('Reindeer brown', '8B5A2B'); tan = color('Reindeer tan', 'C89B6D'); dark = color('Antler', '5C3A1E')
    box('Reindeer body', c, (1.5, .6, .62), (0, 0, 1.15), brown, r); box('Reindeer belly', c, (1.2, .5, .12), (0, 0, .82), tan, r)
    box('Reindeer neck', c, (.3, .3, .6), (.7, 0, 1.55), brown, r, rot=(0, -.5, 0)); box('Reindeer head', c, (.46, .3, .3), (.98, 0, 1.86), brown, r)
    sphere('Reindeer nose', c, .08, (1.23, 0, 1.84), emit_mat('Reindeer nose glow', rig.srgb('FF2020'), 4), r, segs=10)
    for sy in (-1, 1):
        cyl('Antler', c, .03, .45, (.9, .12 * sy, 2.18), dark, r, rot=(.45 * sy, 0, 0))
        cyl('Antler tine', c, .025, .22, (.98, .2 * sy, 2.3), dark, r, rot=(.2 * sy, .6, 0))
        sphere('Reindeer eye', c, .035, (1.12, .13 * sy, 1.93), color('Eye black', '111111'), r, segs=8)
    box('Reindeer saddle', c, (.55, .64, .08), (-.05, 0, 1.5), color('Saddle red', 'C1121F'), r)
    sphere('Reindeer tail', c, .09, (-.78, 0, 1.3), color('Tail white', 'FFFFFF'), r, segs=8)
    legs = []
    for lx in (-.55, .55):
        for ly in (-.2, .2):
            p = empty('Reindeer hip', c, (lx, ly, .9), r); legs.append(p)
            box('Reindeer leg', c, (.13, .13, .88), (0, 0, -.44), brown, p); box('Reindeer hoof', c, (.15, .15, .06), (0, 0, -.87), dark, p)
    for o in [r, *r.children_recursive]: o['noclip'] = True
    return r, legs


def rd_state(f):
    """Reindeer (position, heading radians, flying, galloping) at frame f, or None when off screen."""
    def lerp(a, b, u): return tuple(x + (y - x) * u for x, y in zip(a, b))
    def ease(u): return u * u * (3 - 2 * u)
    if f < nxt('L01'):
        a = f * .05; p = (1.0 + 3.4 * math.cos(a), 1.6 + 2.6 * math.sin(a), 3.6 + .3 * math.sin(f * .2))
        return p, a + math.pi / 2, True, False
    h_land = math.atan2(2.6 - 9, 0 + 8)  # flies in from the north-west, landing nose toward the camera side
    if WHISTLE <= f < LAND:
        u = ease((f - WHISTLE) / (LAND - WHISTLE)); p = lerp((-8, 9, 7), (0, 2.6, 0), u)
        return p, h_land, True, False
    if LAND <= f < MOUNT: return (0, 2.6, 0), h_land, False, False
    if MOUNT <= f < INSIDE:
        u = (f - MOUNT) / (INSIDE - MOUNT)
        p = lerp((0, 2.6, 0), (2.5, 5.0, 0), u / .4) if u < .4 else lerp((2.5, 5.0, 0), (2.5, 9.5, 0), (u - .4) / .6)
        h1, h2 = math.atan2(2.4, 2.5), math.pi / 2
        hd = h_land + (h1 - h_land) * ease(min(1, u / .15))  # turn toward the doors over the first steps
        if u > .3: hd = h1 + (h2 - h1) * ease(min(1, (u - .3) / .2))  # ease round the corner
        return p, hd, False, True
    if at('L06') <= f < LAND2:
        u = f - at('L06'); burst = at('L06', .45) - at('L06')
        if u < burst * .5: return lerp((2.5, 9.5, 0), (2.5, 4.4, 0), u / (burst * .5)), -math.pi / 2, False, True
        if u < burst: return lerp((2.5, 4.4, 0), (2.5, 3.0, 3.0), ease((u - burst * .5) / (burst * .5))), -math.pi / 2, True, False
        patrol = lambda ff: (2.5 + 3.0 * math.sin((ff - at('L06') - burst) * .035), -math.pi / 2 + .35 * math.cos((ff - at('L06') - burst) * .035))
        if f >= at('L08a', .2) and f < at('L08b', .5):  # turn and hover in front of the window, firing at KC
            v = ease(min(1, (f - at('L08a', .2)) / 25)); x0, h0 = patrol(at('L08a', .2))
            return (x0 * (1 - v) - 4.0 * v, 3.0 * (1 - v) + 2.4 * v, 3.0 + .2 * math.sin(f * .2)), h0 * (1 - v) + (math.pi / 2) * v, True, False
        if f >= at('L08b', .5):
            u2 = ease((f - at('L08b', .5)) / (LAND2 - at('L08b', .5)))
            return lerp((-4.0, 2.4, 3.0 + .2 * math.sin(at('L08b', .5) * .2)), (5.8, 3.6, 0), u2), math.pi / 2 + (math.pi / 2) * u2, True, False
        x, hd = patrol(f)  # Santa faces the kids while strafing
        return (x, 3.0, 3.0 + .3 * math.sin(f * .2)), hd, True, False
    if f >= LAND2: return (5.8, 3.6, 0), math.pi, False, False
    return None


def animate_reindeer(r, legs):
    vis = []; cur = None
    for f in range(1, END + 1):
        s = rd_state(f)
        if s is None:
            if cur: vis.append((cur, f)); cur = None
            continue
        if cur is None: cur = f
        (x, y, z), hd, fly, gallop = s
        A.key(r, 'location', f, (x, y, z), 'LINEAR'); A.key(r, 'rotation_euler', f, (0, .12 if fly else 0, hd), 'LINEAR')
        for i, p in enumerate(legs):
            sw = (35 if gallop else 20 if fly else 0) * math.sin(f * (.6 if gallop else .25) + (0 if i in (0, 3) else math.pi))
            A.key(p, 'rotation_euler', f, (0, math.radians(sw + (25 if fly else 0)), 0), 'LINEAR')
    if cur: vis.append((cur, END + 1))
    V.show_window(r, vis, END)
    return vis


def blocking():
    S = []
    L = lambda x, y: (x, y, 0)
    st = lambda p, q=None, yaw=None, **k: dict(kind='stand', p0=L(*p), yaw=yaw if yaw is not None else (face(p, q) if q else 0), **k)
    sky = (1.0, 1.6)
    ride = lambda: dict(kind='sit', p0=L(1.0, 1.6), yaw=0, pose=dict(ArmR=(-95, -10, 0), ArmL=(-95, 10, 0)))
    # L01 hook (flash-forward of the battle): Santa circles on the reindeer firing, the squad dives behind snowbanks
    S.append((1, nxt('L01'), 'courtyard', dict(Santa=ride(),
        KC=dict(kind='dive', p0=L(-3.4, -4.3), p1=L(-3.4, -5.0), yaw=face((-3.4, -4.3), sky), h=.3, ground=.2),
        Mir=dict(kind='dive', p0=L(.4, -3.2), p1=L(.4, -4.0), yaw=face((.4, -3.2), sky), h=.3, ground=.2),
        Michael=dict(kind='dive', p0=L(4.4, -3.9), p1=L(4.4, -4.7), yaw=face((4.4, -3.9), sky), h=.3, ground=.2),
        Caldie=dict(kind='dive', p0=L(-1.6, -3.2), p1=L(-1.6, -4.0), yaw=face((-1.6, -3.2), sky), h=.3, ground=.2),
        Terry=dict(kind='dive', p0=L(-5.6, -3.2), p1=L(-5.6, -4.0), yaw=face((-5.6, -3.2), sky), h=.3, ground=.2))))
    # L02: Wayne bangs on the frosted window from inside (the squad is still in the skidding sedan)
    WAYW = (WIN[0], 6.7)
    S.append((at('L02'), nxt('L02'), 'courtyard', dict(Wayne=st(WAYW, None, yaw=0, pose=dict(ArmR=(-150, -10, 0), ArmL=(-90, 20, 0))))))
    knit = lambda: dict(kind='sit', p0=L(*CHAIR), yaw=0, ground=.45, pose=dict(ArmR=(-60, -15, 0), ArmL=(-60, 15, 0)))
    sob = dict(kind='sit', p0=L(*MOUND), yaw=face(MOUND, (-2, -1)), ground=.45, pose=dict(ArmR=(-140, -30, 0), ArmL=(-60, 20, 0)))
    CARD = dict(KC=(-6.8, .8), Mir=(-5.0, 1.8), Michael=(-5.4, .2), Caldie=(-2.6, 1.4), Terry=(-9.2, -1.4))
    MEET = dict(KC=(-3.0, .8), Mir=(.6, .9), Michael=(-1.4, -.4), Caldie=(-.6, -2.6), Terry=(-9.2, -1.4))
    walkers = {n: (dict(kind='walk', p0=L(*CARD[n]), p1=L(*MEET[n])) if n != 'Terry' else st(CARD[n], MOUND)) for n in CARD}
    S.append((at('L03'), nxt('L03'), 'courtyard', dict(walkers, Santa=sob, Wayne=knit())))
    MIR1 = (.5, -1.6)
    near = lambda **o: {**{n: st(MEET[n], MOUND) for n in MEET}, **o}
    S.append((at('L04a'), nxt('L04a'), 'courtyard', near(Santa=sob, Wayne=knit(), KC=st(MEET['KC'], MIR1, pose=dict(ArmL=(-40, 25, 0))),
                                                          Mir=dict(kind='walk', p0=L(*MEET['Mir']), p1=L(*MIR1)))))
    calm = dict(kind='sit', p0=L(*MOUND), yaw=face(MOUND, MIR1), ground=.45)
    S.append((at('L04b'), nxt('L04b'), 'courtyard', near(Santa=calm, Wayne=knit(), Mir=st(MIR1, MOUND, pose=dict(ArmR=(-70, -30, 0), ArmL=(-30, 20, 0))))))
    rd = (0, 2.6)
    S.append((at('L05'), LAND, 'courtyard', near(Wayne=knit(), Mir=st(MIR1, MOUND), Michael=st(MEET['Michael'], MOUND, pose=dict(ArmR=(-150, -20, 0), ArmL=(-70, 20, 0))),
                                                  Santa=st((1.4, .1), (5, 5), pose=dict(ArmR=(-150, -30, 0))))))
    lm = (LAND + MOUNT) // 2  # Santa walks around the west end of his snow seat to the reindeer
    S.append((LAND, lm, 'courtyard', near(Wayne=knit(), Mir=st(MIR1, rd), Michael=st(MEET['Michael'], rd), Santa=dict(kind='walk', p0=L(1.4, .1), p1=L(.7, .2)))))
    S.append((lm, MOUNT, 'courtyard', near(Wayne=knit(), Mir=st(MIR1, rd), Michael=st(MEET['Michael'], rd), Santa=dict(kind='walk', p0=L(.7, .2), p1=L(.5, 2.0)))))
    duck = lambda n, p, k=4: dict(kind='duck', p0=L(*p), yaw=face(p, DOORS), at=k)
    S.append((MOUNT, INSIDE, 'courtyard', dict(Wayne=knit(), Santa=dict(kind='sit', p0=L(*rd), yaw=0), **{n: duck(n, (MIR1 if n == 'Mir' else MEET[n])) for n in MEET})))
    S.append((INSIDE, nxt('L05'), 'courtyard', dict(Wayne=knit(), **{n: dict(kind='crouch', p0=L(*(MIR1 if n == 'Mir' else MEET[n])), yaw=face(MIR1 if n == 'Mir' else MEET[n], DOORS)) for n in MEET})))
    # L06 the re-hook: Santa bursts out on the reindeer, two armed elves run out of the doors, bolts rain
    E1, E2 = (1.6, 4.4), (3.6, 4.4)
    S.append((at('L06'), nxt('L06'), 'courtyard', dict(Santa=ride(), Wayne=knit(), Elf1=dict(kind='run', p0=L(1.7, 8.0), p1=L(*E1)), Elf2=dict(kind='run', p0=L(3.1, 8.0), p1=L(*E2)),
                                                    **{n: dict(kind='flinch', p0=L(*(MIR1 if n == 'Mir' else MEET[n])), yaw=face(MIR1 if n == 'Mir' else MEET[n], DOORS), at=12) for n in MEET})))
    aim = lambda p: dict(kind='stand', p0=L(*p), yaw=face(p, (0, -3)), pose=dict(ArmR=(-90, -5, 0), ArmL=(-80, 15, 0)))
    elves = lambda: dict(Elf1=aim(E1), Elf2=aim(E2))
    # L06a: KC dives behind the sedan, Mir power-slides down the east lane, Michael leaps down the west lane, Caldie and Terry take cover
    KCa, KCb = (-2.9, .6), (-4.4, -.3)  # KC dives behind the sedan's nose
    MIRa, MIRb = (4.0, -1.0), (4.0, -3.2)  # Mir slides down the lane between the middle and east banks
    MIKa, MIKb = (-.6, -1.2), (-.6, -3.6)  # Michael leaps down the lane between the west and middle banks
    CALc, TERc = (-2.4, -3.4), (-9.4, -3.0)
    a6, b6 = at('L06a', .4), at('L06a', .7)
    S.append((at('L06a'), a6, 'courtyard', dict(elves(), Santa=ride(), Wayne=knit(), KC=dict(kind='sprint', p0=L(*MEET['KC']), p1=L(*KCa)),
                                                Mir=dict(kind='sprint', p0=L(*MIR1), p1=L(*MIRa)), Michael=dict(kind='run', p0=L(*MEET['Michael']), p1=L(*MIKa)),
                                                Caldie=dict(kind='walk', p0=L(*MEET['Caldie']), p1=L(*CALc)), Terry=dict(kind='run', p0=L(*MEET['Terry']), p1=L(*TERc)))))
    S.append((a6, b6, 'courtyard', dict(elves(), Santa=ride(), Wayne=knit(), KC=dict(kind='dive', p0=L(*KCa), p1=L(*KCb), yaw=face(KCa, KCb), h=.8, ground=.42),
                                        Mir=dict(kind='sitslide', p0=L(*MIRa), p1=L(*MIRb), yaw=face(MIRa, MIRb)), Michael=dict(kind='leap', p0=L(*MIKa), p1=L(*MIKb), h=1.0, yaw=face(MIKa, MIKb)),
                                        Caldie=dict(kind='duck', p0=L(*CALc), yaw=face(CALc, DOORS), at=2), Terry=dict(kind='crouch', p0=L(*TERc), yaw=face(TERc, DOORS)))))
    cover = lambda: dict(KC=dict(kind='crouch', p0=L(*KCb), yaw=face(KCb, DOORS), pose=dict(ArmL=(-110, 15, 0))),  # book held up, off the snow Mir=dict(kind='crouch', p0=L(*MIRb), yaw=face(MIRb, DOORS)),
                         Michael=dict(kind='crouch', p0=L(*MIKb), yaw=face(MIKb, DOORS)), Terry=dict(kind='crouch', p0=L(*TERc), yaw=face(TERc, DOORS)))
    S.append((b6, nxt('L06a'), 'courtyard', dict(**elves(), **cover(), Santa=ride(), Wayne=knit(), Caldie=dict(kind='crouch', p0=L(*CALc), yaw=face(CALc, DOORS)))))
    # L07 Burna Mode: Caldie stands, flames, two snowballs knock the elves' blasters away
    throw = B['IMPACT_SNOWBALL'] - 8
    E2s = (E2[0] + .45, E2[1] - .1)  # Elf2 strafes while firing (idle check: no still hold before the snowball)
    strafe2 = dict(kind='walk', p0=L(*E2), p1=L(*E2s), yaw=face(E2, (0, -3)), pose=dict(ArmR=(-90, -5, 0), ArmL=(-80, 15, 0)))
    S.append((at('L07'), B['IMPACT_SNOWBALL'], 'courtyard', dict(**{**elves(), 'Elf2': strafe2}, **cover(), Santa=ride(), Wayne=knit())))
    # Kendal 2026-12-15 "fix burna mode, it's not how it was the last episode": EP18-style power-up. Caldie stands up mad on "singed",
    # throws both arms up as the flame wall erupts on "Burna Mode", then winds up the snowball throw.
    BURN = 964  # the word "Burna" (word-times.json)
    pw = throw - 16  # wind-up starts here (7-frame ease + 6-frame coil hold + 3-frame snap)
    S.append((at('L07'), BURN, 'courtyard', dict(Caldie=st(CALc, E1, pose=dict(ArmR=(-35, -25, 0), ArmL=(-35, 25, 0))))))
    pm = (BURN + pw) // 2  # arms up, pumping: one fist higher, then the other (a frozen symmetric hold reads as a T-pose)
    S.append((BURN, pm, 'courtyard', dict(Caldie=st(CALc, E1, pose=dict(ArmR=(-172, -35, 0), ArmL=(-140, 35, 0), Head=(-12, 0, 0))))))
    S.append((pm, pw, 'courtyard', dict(Caldie=st(CALc, E1, pose=dict(ArmR=(-140, -35, 0), ArmL=(-172, 35, 0), Head=(-12, 0, 0))))))
    S.append((pw, B['IMPACT_SNOWBALL'], 'courtyard', dict(Caldie=dict(kind='swing', p0=L(*CALc), yaw=face(CALc, E1), side='R', impact=throw, hold=6))))
    E1b, E2b = (E1[0] - 1.6, E1[1] + .3), (E2[0] + 1.6, E2[1] + .3)
    shaky = lambda: dict(Elf1=dict(kind='flinch', p0=L(*E1b), yaw=face(E1b, CALc), at=6), Elf2=dict(kind='flinch', p0=L(*E2b), yaw=face(E2b, CALc), at=9))
    imp = B['IMPACT_SNOWBALL']; st14 = min(imp + 14, nxt('L07') - 2)  # short knock-back stagger, then the elves keep flinching (no still hold)
    cal_hit = lambda: dict(cover(), Santa=ride(), Wayne=knit(), Caldie=st(CALc, E2, pose=dict(ArmR=(-150, -20, 0), ArmL=(-120, 20, 0))))
    S.append((imp, st14, 'courtyard', dict(cal_hit(), Elf1=dict(kind='stagger', p0=L(*E1), p1=L(*E1b), yaw=face(E1, CALc)),
                                                  Elf2=dict(kind='stagger', p0=L(*E2s), p1=L(*E2b), yaw=face(E2s, CALc)))))
    S.append((st14, nxt('L07'), 'courtyard', dict(cal_hit(), Elf1=dict(kind='flinch', p0=L(*E1b), yaw=face(E1b, CALc), at=4),
                                                  Elf2=dict(kind='walk', p0=L(*E2b), p1=L(E2b[0] + .5, E2b[1] - .4), yaw=face(E2b, CALc)))))  # Elf2 backs off (no still hold)
    # L07a: Mir yanks Michael clear, then runs for the boost spot beside the ramp
    MIRy, MIKy, MIRw, BOOST = (1.2, -4.5), (-.6, -4.0), (.2, -1.4), (-5.4, 2.4)
    y0, y1 = at('L07a', .4), at('L07a', .6)
    S.append((at('L07a'), y0, 'courtyard', dict(shaky(), Santa=ride(), Wayne=knit(), KC=dict(kind='crouch', p0=L(*KCb), yaw=face(KCb, DOORS)), Terry=dict(kind='crouch', p0=L(*TERc), yaw=face(TERc, DOORS)),
                                                Caldie=st(CALc, E1), Mir=dict(kind='sprint', p0=L(*MIRb), p1=L(*MIRy)), Michael=dict(kind='crouch', p0=L(*MIKb), yaw=face(MIKb, DOORS)))))
    S.append((y0, y1, 'courtyard', dict(shaky(), Santa=ride(), Wayne=knit(), KC=dict(kind='crouch', p0=L(*KCb), yaw=face(KCb, DOORS)), Terry=dict(kind='crouch', p0=L(*TERc), yaw=face(TERc, DOORS)),
                                        Caldie=st(CALc, E1), Mir=st(MIRy, MIKb, pose=dict(ArmR=(-80, -10, 0))), Michael=dict(kind='stagger', p0=L(*MIKb), p1=L(*MIKy), yaw=face(MIKb, MIRy)))))
    S.append((y1, nxt('L07a'), 'courtyard', dict(shaky(), Santa=ride(), Wayne=knit(), KC=st(KCb, MIRw, pose=dict(ArmR=(-90, -10, 0))), Terry=dict(kind='crouch', p0=L(*TERc), yaw=face(TERc, DOORS)),
                                                 Caldie=st(CALc, E1), Mir=dict(kind='run', p0=L(*MIRy), p1=L(*MIRw)), Michael=st(MIKy, MIRy))))
    # L11 Dean on speaker: KC runs for the ramp phone at his ear, Mir sets the boost, Michael heads for the doors
    KCw, KCr = (-5.8, .4), (-3.2, 1.0)
    MIKd = (2.0, 4.6)
    m11 = at('L11', .5)
    S.append((at('L11'), m11, 'courtyard', dict(shaky(), Santa=ride(), Wayne=knit(), Terry=dict(kind='crouch', p0=L(*TERc), yaw=face(TERc, DOORS)), Caldie=st(CALc, E1),
                                                KC=dict(kind='run', p0=L(*KCb), p1=L(*KCw), pose=dict(ArmR=(-70, -20, 40))), Mir=dict(kind='run', p0=L(*MIRw), p1=L(*BOOST)),
                                                Michael=dict(kind='sprint', p0=L(*MIKy), p1=L(-.2, .8)))))
    S.append((m11, nxt('L11'), 'courtyard', dict(shaky(), Santa=ride(), Wayne=knit(), Terry=dict(kind='crouch', p0=L(*TERc), yaw=face(TERc, DOORS)), Caldie=st(CALc, E1),
                                                 KC=dict(kind='run', p0=L(*KCw), p1=L(*KCr), pose=dict(ArmR=(-70, -20, 40))), Mir=dict(kind='crouch', p0=L(*BOOST), yaw=face(BOOST, KCr), pose=dict(ArmR=(-60, -20, 0), ArmL=(-60, 20, 0))),
                                                 Michael=dict(kind='sprint', p0=L(-.2, .8), p1=L(*MIKd)))))
    # L11 the other end of the call: Dean Vance in his office yelling into his phone on speaker; steps in on "You're all FIRED!"
    DEAN0, DEAN1 = (OX + .3, 1.0), (OX, .3)
    phone_ear = dict(ArmR=(-90, 0, 40))  # phone held out ~0.42 m in front of his mouth, speakerphone style (block arm cannot reach the ear; probe deanpose3)
    d1 = at('L11', .55); d2 = 1226
    S.append((at('L11'), d1, 'office', dict(Dean=st(DEAN0, (OX - .4, -4), pose=dict(phone_ear, ArmL=(-25, 20, 0))))))
    S.append((d1, d2, 'office', dict(Dean=dict(kind='walk', p0=L(*DEAN0), p1=L(*DEAN1), yaw=face(DEAN0, DEAN1), pose=phone_ear))))
    S.append((d2, nxt('L11'), 'office', dict(Dean=st(DEAN1, (OX - .2, -4), pose=dict(phone_ear, ArmL=(-32, 30, 0))))))
    # L08a: boost + ramp + through the window; KC blocks the bolts with the textbook; Michael runs in to the bell
    KCin = (-4.0, 9.2)
    l0, l1 = at('L08a', .3), at('L08a', .62)
    MIKin, MIKb2 = (2.0, 8.2), (BELL[0], BELL[1] - 1.15)
    big = dict(kind='stand', p0=L(2.2, 12.2), yaw=face((2.2, 12.2), (-4, 8)), pose=dict(ArmR=(-120, -30, 0), ArmL=(-120, 30, 0)))
    S.append((at('L08a'), l0, 'courtyard', dict(shaky(), Santa=ride(), Wayne=knit(), MrsClaus=big, Terry=dict(kind='crouch', p0=L(*TERc), yaw=face(TERc, DOORS)), Caldie=st(CALc, E1),
                                                KC=dict(kind='sprint', p0=L(*KCr), p1=L(-3.6, 2.6)), Mir=dict(kind='crouch', p0=L(*BOOST), yaw=face(BOOST, KCr), pose=dict(ArmR=(-70, -20, 0), ArmL=(-70, 20, 0))),
                                                Michael=dict(kind='sprint', p0=L(*MIKd), p1=L(*MIKin)))))
    S.append((l0, l1, 'workshop', dict(shaky(), Santa=ride(), Wayne=knit(), MrsClaus=big, Terry=dict(kind='crouch', p0=L(*TERc), yaw=face(TERc, DOORS)), Caldie=st(CALc, WIN),
                                       KC=dict(kind='leap', p0=L(-3.6, 2.6), p1=L(*KCin), h=1.9, yaw=180, pose=dict(ArmL=(-140, 20, 0))),
                                       Mir=dict(kind='stand', p0=L(*BOOST), yaw=face(BOOST, WIN), pose=dict(ArmR=(-160, -20, 0), ArmL=(-160, 20, 0))),
                                       Michael=dict(kind='walk', p0=L(*MIKin), p1=L(*MIKb2)))))
    shield = dict(ArmL=(-130, 10, 0), ArmR=(-40, -20, 0))
    S.append((l1, nxt('L08a'), 'workshop', dict(shaky(), Santa=ride(), Wayne=knit(), MrsClaus=big, Terry=dict(kind='crouch', p0=L(*TERc), yaw=face(TERc, DOORS)),
                                                Caldie=st(CALc, WIN), KC=dict(kind='stand', p0=L(*KCin), yaw=0, pose=shield), Mir=st(BOOST, WIN),
                                                Michael=dict(kind='stand', p0=L(*MIKb2), yaw=180, pose=dict(ArmR=(-120, -10, 0))))))
    # L08b: Michael rings the bell, golden shockwave, the giant spell breaks
    ring = dict(kind='stand', p0=L(*MIKb2), yaw=face(MIKb2, (0, 7)), pose=dict(ArmR=(-172, -10, 0)))
    inside = lambda **o: {**dict(KC=st(KCin, MIKb2), Wayne=dict(kind='stand', p0=L(CHAIR[0] + .9, CHAIR[1] - 1.0), yaw=face(CHAIR, MIKb2))), **o}
    out_c = lambda: dict(Terry=st(TERc, DOORS), Caldie=st(CALc, DOORS), Mir=st(BOOST, WIN))
    S.append((at('L08b'), nxt('L08b'), 'workshop', dict(**inside(), **out_c(), Santa=ride(), Michael=ring,
                                                        MrsClaus=dict(kind='stagger', p0=L(2.2, 12.2), p1=L(2.6, 12.8), yaw=face((2.2, 12.2), MIKb2)),
                                                        Elf1=dict(kind='lookup', p0=L(*E1b), yaw=face(E1b, DOORS)), Elf2=dict(kind='lookup', p0=L(*E2b), yaw=face(E2b, DOORS)))))
    # L09 at the doors: Mrs. Claus (normal size again) walks out to hug Santa, Wayne tumbles out in cookie crumbs
    MC1, SAN1, SAN0 = (3.35, 6.3), (3.5, 4.8), (3.0, 3.4)
    h0 = at('L09', .45)
    S.append((at('L09'), h0, 'workshop', dict(out_c(), KC=st(KCin, (1.6, 7.6)), Michael=st(MIKb2, MC1), MrsClaus=dict(kind='walk', p0=L(2.6, 12.8), p1=L(*MC1)),
                                              Santa=dict(kind='walk', p0=L(*SAN0), p1=L(*SAN1)), Wayne=dict(kind='walk', p0=L(CHAIR[0] + .9, CHAIR[1] - 1.0), p1=L(1.95, 7.6)),
                                              Elf1=st(E1b, SAN1), Elf2=st(E2b, SAN1))))
    hugpose = dict(ArmR=(-90, -40, 0), ArmL=(-90, 40, 0))
    S.append((h0, nxt('L09'), 'workshop', dict(out_c(), KC=st(KCin, (1.6, 4.0)), Michael=st(MIKb2, MC1), MrsClaus=st(MC1, SAN1, pose=hugpose), Santa=st(SAN1, MC1, pose=hugpose),
                                               Wayne=dict(kind='walk', p0=L(1.95, 7.6), p1=L(1.95, 3.6), yaw=0), Elf1=st(E1b, SAN1), Elf2=st(E2b, SAN1))))
    # L10a/L10b/L12 by the sedan; Santa and Mrs. Claus wave from the doors, then Santa starts the snowball chase
    CURB = dict(Wayne=(-4.6, .4), KC=(-3.2, 0.), Mir=(-1.8, .8), Michael=(-1.0, -.4), Caldie=(-2.9, 2.2), Terry=(-4.4, 2.0))
    gang = lambda **o: {**{n: st(p, CURB['Wayne'] if n != 'Wayne' else (-2.6, -1.0)) for n, p in CURB.items()}, **o}
    doors = lambda: dict(Santa=st(SAN1, (-3, -1), pose=dict(ArmR=(-160, -25, 0))), MrsClaus=st((1.4, 5.4), (-3, -1), pose=dict(ArmL=(-150, 20, 0))),
                         Elf1=st((0., 4.6), (-3, -1)), Elf2=st((5.2, 4.5), (-3, -1)))
    S.append((at('L10a'), nxt('L10a'), 'courtyard', gang(**doors(), Wayne=st(CURB['Wayne'], (-2.6, -1.0), pose=dict(ArmR=(-135, -40, 0))))))
    S.append((at('L10b'), nxt('L10b'), 'courtyard', gang(**doors(), Terry=st(CURB['Terry'], CURB['Wayne'], pose=dict(ArmR=(-60, -20, 0), ArmL=(-30, 20, 0))))))
    d = doors(); d['Santa'] = dict(kind='swing', p0=L(*SAN1), yaw=face(SAN1, (-3, -1)), side='R', impact=END - 10)
    S.append((at('L12'), END - 3, 'courtyard', gang(**d, Wayne=st(CURB['Wayne'], (-2.6, -1.0), pose=dict(ArmR=(-140, -10, 0))))))
    return S


SHOTS = {
    'L01': [(WIDE, 'Santa', None), (TRACK, 'Caldie', None, dict(fixed=((0.4, 0.44, 1.14), (-0.96, -2.24, 0.69), 28))), (WIDE, 'Michael', None, dict(fixed=((-0.55, 4.02, 0.9), (2.91, -1.12, -0.19), 20))), (TRACK, 'Mir', None, dict(fixed=((0.67, 1.57, 0.9), (0.88, -2.23, -0.09), 24)))],
    'L02': [(WIDE, 'Wayne', None, dict(fixed=((-3.76, 1.54, 2.26), (-3.99, 6.54, 0.81), 20))), (ECU, 'Wayne', None, dict(fixed=((-3.85, 5.21, 1.41), (-3.98, 6.5, 1.13), 35)))],
    'L03': [(WIDE, 'Santa', None, dict(fixed=((-2.43, -1.2, 2.6), (1.9, 1.31, 1.15), 20))), (ECU, 'Santa', None), (TRACK, 'KC', None)],
    'L04a': [(WIDE, 'KC', None, dict(fixed=((3.19, -2.13, 2.72), (-2.44, 0.47, 0.65), 20))), (ECU, 'KC', None)],
    'L04b': [(ECU, 'Mir', None), (TRACK, 'Santa', None), (ECU, 'Santa', None)],
    'L05': [(TRACK, 'Michael', None, dict(fixed=((1.37, 1.14, 2.22), (-2.05, -0.52, 0.89), 24))), (WIDE, 'Santa', None, dict(fixed=((1.71, 5.75, 2.51), (1.99, 0.76, 1.06), 20))), (WIDE, 'Wayne', None, dict(fixed=((-3.33, 5.99, 2.87), (-6.57, 8.34, 1.02), 22))), (WIDE, 'Santa', None, dict(fixed=((2.92, 11.74, 3.33), (2.44, 5.56, 1.76), 20))), (WIDE, 'Wayne', None, dict(fixed=((-3.31, 6.06, 2.37), (-6.6, 8.34, 1.02), 22)))],
    'L06': [(WIDE, 'Santa', None), (WIDE, 'Elf1', None, dict(fixed=((0.23, 1.1, 1.82), (1.62, 4.85, 0.47), 22)))],
    # EP38 sample pass 12-15: KC shouts facing camera; high wide shows Santa+elves firing over the three stunts; Michael+Caldie faces in cover
    'L06a': [(TRACK, 'KC', None, dict(fixed=((-2.82, -1.35, 1.45), (-2.82, 0.44, 0.95), 28))), (WIDE, 'Michael', None, dict(fixed=((-0.6, -7.2, 2.4), (-0.2, 1.5, 1.4), 20))), (TRACK, 'Michael', None, dict(fixed=((0.1, -0.3, 1.6), (-1.35, -3.1, 0.4), 22)))],
    'L07': [(ECU, 'Caldie', None, dict(fixed=((-1.03, -2.4, 1.45), (-2.4, -3.4, 0.85), 35))), (WIDE, 'Caldie', None, dict(fixed=((-0.03, -0.62, 1.05), (-2.2, -3.55, 1.35), 26))), (TRACK, 'Elf2', None, dict(fixed=((1.98, 2.48, 1.07), (3.52, 4.32, 0.68), 24)))],
    'L07a': [(WIDE, 'Mir', None, dict(fixed=((-3.2, -5.98, 2.16), (1.53, -4.35, 0.71), 22))), (ECU, 'Michael', None, dict(fixed=((0.92, -3.28, 1.42), (-0.11, -4.07, 1.14), 35)))],
    # Kendal 2026-12-15: the call has to read as a phone call -> cut to Dean on his phone, KC running with his, Dean fires them
    'L11': [(TRACK, 'Dean', None, dict(set='office', fixed=((OX + 2.2, -1.15, 2.0), (OX + 0.2, 1.0, 1.1), 28))), (WIDE, 'KC', None, dict(fixed=((0.76, 2.49, 2.18), (-3.96, 0.83, 0.73), 22))), (ECU, 'Dean', None, dict(set='office', fixed=((OX + 1.4, -1.1, 1.95), (OX, 0.3, 1.2), 32)))],
    'L08a': [(TRACK, 'KC', None), (WIDE, 'KC', None), (ECU, 'KC', None, dict(fixed=((-3.95, 7.81, 1.84), (-3.98, 9.11, 1.16), 35)))],
    'L08b': [(WIDE, 'Michael', None, dict(fixed=((3.0, 5.36, 3.42), (-0.27, 9.14, 0.77), 22))), (TRACK, 'Michael', None, dict(fixed=((-0.12, 7.02, 1.42), (-0.38, 9.41, 1.03), 28)))],
    'L09': [(WIDE, 'MrsClaus', None, dict(fixed=((3.27, 5.94, 0.97), (2.85, 9.92, 0.42), 22))), (ECU, 'Santa', None, dict(fixed=((3.23, 6.34, 1.68), (3.47, 5.06, 1.4), 35))), (TRACK, 'Wayne', None)],
    'L10a': [(ECU, 'Wayne', None)],
    'L10b': [(TRACK, 'Terry', None), (ECU, 'Terry', None)],
    'L12': [(ECU, 'Wayne', None)],
}
STUNT = ('L01', 'L05', 'L06', 'L06a', 'L07', 'L07a', 'L08a', 'L08b')
HUD = [('B0_HOOK', 'LASER FIGHT\n100%'), ('B1_STAKES', 'HOSTAGES\n1'), ('B3_RIZZ', 'SANTA RAGE\n100%'), ('REHOOK', 'SANTA RAGE\n200%'), ('B6_BURNA', 'BURNA MODE\n1000%'), ('B10_REVERSE', 'WISH UNDONE\n100%')]
SETS = {'courtyard': dict(kind='exterior', area=(-11, 11, -7.5, 5.5, 0)),
        'workshop': dict(kind='interior', area=(-8.5, 8.5, 6.5, 15.4, 0)),
        'office': dict(kind='interior', area=(OX - 5.5, OX + 5.5, -4.5, 3.8, 0))}


def bolts(c, scene, shots_list):
    """laser bolts: (frame, source point, target point, colour). Each flies 5 frames, then a spark puff at the target."""
    mats = {'R': emit_mat('Laser red', rig.srgb('FF2D55'), 8), 'G': emit_mat('Laser green', rig.srgb('39FF14'), 8)}
    puff = emit_mat('Laser puff', rig.srgb('FFF3B0'), 5)
    for i, (f, p0, p1, col) in enumerate(shots_list):
        d = p1 - p0; L_ = d.length
        o = cyl('Laser bolt', c, .045, .9, (0, 0, 0), mats[col], verts=8); o['noclip'] = True
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
        for k in range(6): A.key(o, 'location', f + k, p0.lerp(p1, k / 5), 'LINEAR')
        V.show_window(o, [(f, f + 6)], END)
        s = sphere('Laser spark', c, .12, p1, puff, segs=6); s['noclip'] = True
        for k, sc in ((5, .3), (8, 1.6), (12, .2)): A.key(s, 'scale', f + k, (sc,) * 3, 'LINEAR')
        V.show_window(s, [(f + 5, f + 13)], END)


def effects(scene, cast, c, rdeer):
    red = color('Cane red', 'E63946'); white = color('Cane white', 'FFFFFF')
    # factory doors: open in the hook, shut from L02, open when Santa rides in (L05) and stay open
    hinges = []
    for sx in (-1, 1):
        h = empty('Factory door hinge', c, (DOORS[0] + 1.5 * sx, WALL_Y - .05, 0)); hinges.append(h)
        box('Factory door leaf', c, (1.45, .1, 4.1), (-.74 * sx, 0, 2.05), color('Factory door', '2E6F40'), h)
        box('Factory door stripe', c, (1.45, .11, .2), (-.74 * sx, 0, 2.6), color('Door stripe gold', 'F4D35E'), h)
        for o in [h, *h.children_recursive]: o['noclip'] = True
        op = math.radians(95) * sx  # swing into the workshop (+y)
        for f, a, mode in ((1, op, 'CONSTANT'), (nxt('L01'), 0, 'CONSTANT'), (MOUNT - 4, 0, 'LINEAR'), (MOUNT + 4, op, 'BEZIER')):
            A.key(h, 'rotation_euler', f, (0, 0, a), mode)
    # wish bell: on the pedestal until Michael grabs it, then in his hand
    bell_rest = empty('Wish bell on pedestal', c, (BELL[0], BELL[1], 1.25))
    gold = color('Wish bell gold', 'FBD56B', metal=.65)
    cyl('Pedestal bell body', c, .14, .18, (0, 0, 0), gold, bell_rest, verts=20); cyl('Pedestal bell lip', c, .17, .03, (0, 0, -.1), gold, bell_rest, verts=20)
    sphere('Pedestal bell glow', c, .25, (0, 0, 0), emit_mat('Bell glow', rig.srgb('FFE58A'), 3), bell_rest, segs=10)
    for o in [bell_rest, *bell_rest.children_recursive]: o['noclip'] = True
    V.show_window(bell_rest, [(1, GRAB)], END)
    bell = V.handprop(cast['Michael'], 'R', 'Wish bell', 'bell', c); V.show_window(bell, [(GRAB, END - 3)], END)
    def hand_item(actor, side, name, build, win):
        e = empty(name, c, (0, 0, 0), cast[actor].hand(side)); build(e)
        for o in [e, *e.children_recursive]: o['noclip'] = True; o['actor'] = actor
        V.show_window(e, win, END); return e
    def blaster(e):
        box('Blaster body', c, (.1, .4, .14), (0, -.12, -.05), color('Blaster white', 'F8F8F8'), e)
        cyl('Blaster stripe', c, .055, .1, (0, -.3, -.05), red, e, axis='Y')
        sphere('Blaster tip', c, .05, (0, -.36, -.05), emit_mat('Blaster tip glow', rig.srgb('FF2D55'), 4), e, segs=8)
    ride_win = [(1, nxt('L01')), (at('L06'), LAND2)]
    for side in ('R', 'L'): hand_item('Santa', side, 'Santa blaster ' + side, blaster, ride_win)
    elf_win = (at('L06', .5), B['IMPACT_SNOWBALL'])
    hand_item('Elf1', 'R', 'Elf1 blaster', blaster, [elf_win])
    hand_item('Elf2', 'R', 'Elf2 blaster', blaster, [(elf_win[0], elf_win[1] + 9)])
    book = V.handprop(cast['KC'], 'L', 'KC Business Law', 'book', c); V.show_window(book, [(at('L03'), END - 3)], END)
    def kerchief(e): box('Santa handkerchief', c, (.32, .04, .32), (0, -.08, -.05), color('Kerchief red', 'D62828'), e)
    hand_item('Santa', 'R', 'Santa handkerchief', kerchief, [(at('L03'), at('L04b', .6))])
    def sweater(e):
        box('Ugly sweater', c, (.42, .05, .36), (0, -.1, -.12), color('Sweater green', '1E7A46'), e)
        for k in range(3): box('Sweater stripe', c, (.43, .055, .04), (0, -.1, -.24 + .1 * k), (red, white, red)[k], e)
    hand_item('Wayne', 'R', 'Wayne ugly sweater', sweater, [(at('L02'), nxt('L08a'))])
    def phone(e):
        box('Phone case', c, (.13, .035, .25), (0, 0, -.06), color('Phone black', '1A1C20'), e)
        box('Phone screen', c, (.11, .01, .21), (0, -.025, -.06), emit_mat('KC phone glow', rig.srgb('8EC5FF'), 2), e)
    hand_item('KC', 'R', 'KC phone', phone, [(at('L11'), nxt('L11'))])
    def dean_phone(e):  # upright in front of his mouth, screen turned to his face (axes from probe deanpose3 at ArmR=(-90,0,40))
        r = empty('Dean phone turn', c, (0, 0, 0), e); r.rotation_euler = (0, math.radians(45), 0)
        box('Dean phone case', c, (.17, .32, .04), (0, -.06, 0), color('Phone black', '1A1C20'), r)
        box('Dean phone screen', c, (.15, .28, .01), (0, -.06, .022), emit_mat('Dean phone glow', rig.srgb('8EC5FF'), 2.5), r)
        box('Dean phone lens', c, (.04, .04, .01), (.04, -.18, -.022), color('Phone lens grey', '5C6370'), r)
    hand_item('Dean', 'R', 'Dean phone', dean_phone, [(at('L11'), nxt('L11'))])
    def cookie(e):
        cyl('Gingerbread cookie', c, .1, .03, (0, -.06, -.06), color('Gingerbread', 'B5651D'), e, axis='Y')
        for dx in (-.03, .03): sphere('Cookie eye', c, .012, (dx, -.08, -.03), white, e, segs=6)
    hand_item('Wayne', 'R', 'Wayne cookie', cookie, [(at('L12'), END - 3)])
    crumbs = empty('Cookie crumbs', c, (0, 0, 0), cast['Wayne']['Torso'])
    for k in range(9): sphere('Cookie crumb', c, .025, (.18 * math.cos(k * 1.7), -.17, .1 + .05 * (k % 4)), color('Gingerbread', 'B5651D'), crumbs, segs=6)
    for o in [crumbs, *crumbs.children_recursive]: o['noclip'] = True; o['actor'] = 'Wayne'
    V.show_window(crumbs, [(at('L09', .45), END - 3)], END)
    # Santa's eyes glow red after Mir's rizz line (L04b) through the re-hook
    eye = emit_mat('Rage eyes', rig.srgb('FF1A1A'), 6)
    eyes = empty('Santa rage eyes', c, (0, 0, 0), cast['Santa']['Head'])
    for dx in (-.07, .07): box('Rage eye', c, (.07, .02, .045), (dx, -.215, .22), eye, eyes)
    for o in [eyes, *eyes.children_recursive]: o['noclip'] = True; o['actor'] = 'Santa'
    V.show_window(eyes, [(at('L04b', .7), nxt('L06'))], END)
    # Caldie's Burna Mode (Kendal 2026-12-15: match the EP18 look): a wall of layered cartoon flame tongues (red edge, amber, yellow core),
    # tall behind her and short in front so her face stays clear, rising embers, red fire light, and her skin flushes crimson.
    # The aura follows her Root through a constraint (not as a child), so V.visibility never re-keys it.
    red_f = emit_mat('Burna red saturated edges', rig.srgb('EA342D'), 1.64); amber = emit_mat('Burna gold and orange', rig.srgb('FF783B'), 2.4)
    hot = emit_mat('Burna hot creamy core', rig.srgb('FFCE63'), 2.95)  # EP18 strengths (stronger washed them out to peach)
    BURN = 964; w1 = nxt('L07a')
    aura = empty('Burna aura', c, (0, 0, 0))
    cn = aura.constraints.new('COPY_TRANSFORMS'); cn.target = cast['Caldie']['Root']
    TONGUE = [(-.24, 0), (-.46, .21), (-.43, .54), (-.26, .86), (-.39, 1.08), (-.17, 1.34), (-.15, 1.78), (.10, 1.59), (.25, 1.36), (.27, 1.10), (.47, .86), (.43, .39), (.28, .07)]
    def tongue(name, parent, mat_, s, off, rz):
        me = bpy.data.meshes.new(name); me.from_pydata([(x * s, 0, y * s) for x, y in TONGUE], [], [tuple(range(len(TONGUE)))]); me.materials.append(mat_)
        o = bpy.data.objects.new(name, me); c.objects.link(o); o.parent = parent; o.location.y = off; o.rotation_euler.z = rz; return o
    blades = []
    for i, (x, y, z, h, s) in enumerate(((-.90, .37, 0, 1.40, .92), (-.58, .55, 0, 1.47, .92), (-.24, .63, 0, 1.61, .92), (.14, .68, 0, 1.64, 1.06),
                                         (.52, .55, 0, 1.62, .97), (.88, .44, 0, 1.48, .94), (-.88, -.02, 0, .80, .72), (.91, -.025, 0, .81, .76),
                                         (-.49, -.39, 0, .68, .57), (.48, -.39, 0, .62, .55))):
        root = empty('Burna flame blade', c, (x, y, z), aura); blades.append((root, h))
        for rz in (0, math.pi / 2):  # two crossed cards so the flames read from every camera angle
            tongue('Burna crimson flame', root, red_f, s, 0, rz)
            tongue('Burna amber tongue', root, amber, s * .77, -.01, rz)
            tongue('Burna yellow core', root, hot, s * .48, -.02, rz)
    for i, (root, h) in enumerate(blades):
        A.key(root, 'scale', BURN - 1, (.1, 1, .05), 'BEZIER')
        for f in range(BURN + 4, w1 + 1, 3):
            t = f / 30; d = .5 + .5 * math.sin(t * 17.3 + i * .82)
            A.key(root, 'scale', f, (.85 + .19 * d, 1., h * (.86 + .27 * d + .081 * math.sin(t * 28 + i))), 'BEZIER')
            A.key(root, 'rotation_euler', f, A.rad((4 * math.sin(t * 7 + i), 13 * math.sin(t * 12 + i), 7 * math.cos(t * 14 + i))), 'BEZIER')
    rng = random.Random(39)
    for i in range(22):  # embers swirling up around her
        t0 = rng.uniform(0, math.tau)
        em = box('Burna ember', c, (.05, .05, .09), (0, 0, 0), (amber, red_f, hot)[i % 3], aura)
        for f in range(BURN, w1 + 1, 4):
            hgt = ((f + (i + 4) * 17) % 60) / 60; a_ = t0 + f / 30 * (1.1 + .03 * i)
            A.key(em, 'location', f, ((.9 + .4 * hgt) * math.cos(a_), (.7 + .3 * hgt) * math.sin(a_), .1 + 2.6 * hgt), 'LINEAR')
    for o in [aura, *aura.children_recursive]: o['noclip'] = True
    V.show_window(aura, [(BURN, w1)], END)
    for k, (dx, pw_) in enumerate(((.8, 900), (-.8, 700))):  # red fire light on the snow and on her
        ld = bpy.data.lights.new('Burna fire light', 'POINT'); ld.color = (1., .22 + .08 * k, .06); ld.shadow_soft_size = .6; ld.use_shadow = False
        lo = bpy.data.objects.new('Burna fire light', ld); c.objects.link(lo); lo.parent = aura; lo.location = (dx, .3, 1.3)
        for f in (1, BURN - 1): A.light_key(lo, f, 0., 'CONSTANT')
        for f in range(BURN, w1, 6): A.light_key(lo, f, pw_ * (.75 + .4 * math.sin(f * .31 + k) ** 2), 'BEZIER')
        A.light_key(lo, w1, 0., 'CONSTANT')
    sk = bpy.data.materials['Caldie_Skin'].node_tree
    bsdf = next(n for n in sk.nodes if n.type == 'BSDF_PRINCIPLED'); base = tuple(bsdf.inputs['Base Color'].default_value)
    for f, col_ in ((1, base), (925, base), (958, (*rig.srgb('A72A3C'), 1.)), (BURN, (*rig.srgb('CB302F'), 1.)), (w1 - 1, (*rig.srgb('CB302F'), 1.)), (w1, base)):
        bsdf.inputs['Base Color'].default_value = col_; bsdf.inputs['Base Color'].keyframe_insert('default_value', frame=f)
    A.set_interp(sk, bsdf.inputs['Base Color'].path_from_id('default_value'), w1, 'CONSTANT')
    # snowballs (Caldie -> the elves' blasters) and the knocked-away blasters
    hit1, hit2 = B['IMPACT_SNOWBALL'], B['IMPACT_SNOWBALL'] + 9
    snowm = color('Snowball', 'FFFFFF')
    for k, (elf, hit) in enumerate((('Elf1', hit1), ('Elf2', hit2))):
        sb = sphere('Giant snowball', c, .28, (0, 0, 0), snowm, segs=12); sb['noclip'] = True
        f0 = hit - 9; scene.frame_set(f0); p0 = cast['Caldie'].hand('R').matrix_world.translation.copy()
        scene.frame_set(hit); p1 = cast[elf].hand('R').matrix_world.translation.copy()
        for j in range(10): A.key(sb, 'location', f0 + j, p0.lerp(p1, j / 9) + Vector((0, 0, .8 * math.sin(math.pi * j / 9))), 'LINEAR')
        V.show_window(sb, [(f0, hit + 1)], END)
        fly = empty('Knocked blaster ' + elf, c, p1); blaster(fly)
        for o in [fly, *fly.children_recursive]: o['noclip'] = True
        tgt = p1 + Vector((1.6 if k else -1.6, 2.0, 0)); tgt.z = .1
        for j in range(0, 15):
            u = j / 14; A.key(fly, 'location', hit + j, p1.lerp(tgt, u) + Vector((0, 0, 1.4 * math.sin(math.pi * u))), 'LINEAR')
            A.key(fly, 'rotation_euler', hit + j, (u * 9, u * 4, 0), 'LINEAR')
        V.show_window(fly, [(hit, nxt('L08b'))], END)
    # window crash shards at the vault
    for i in range(16):
        rnd = random.Random(500 + i)
        sh = box('Window shard', c, (.12, .02, .16), (0, 0, 0), color('Frost glass', 'DDF1FF')); sh['noclip'] = True
        p0 = Vector((WIN[0] + rnd.uniform(-1, 1), WALL_Y, rnd.uniform(1.2, 3.2))); p1 = p0 + Vector((rnd.uniform(-1.5, 1.5), rnd.uniform(1.5, 3.5), 0)); p1.z = .05
        for j in range(0, 13, 2):
            u = j / 12; A.key(sh, 'location', VAULT + j, p0.lerp(p1, u) + Vector((0, 0, .6 * math.sin(math.pi * u))), 'LINEAR')
            A.key(sh, 'rotation_euler', VAULT + j, (u * 7, u * 3, u * 5), 'LINEAR')
        V.show_window(sh, [(VAULT, VAULT + 14)], END)
    # golden shockwave from the bell
    gw = emit_mat('Shockwave gold', rig.srgb('FFD34D'), 9)
    for tagn, delay in (('a', 0), ('b', 5)):
        ringo = empty('Golden shockwave ' + tagn, c, (BELL[0], BELL[1] - .7, 1.8))
        for i in range(24):
            a = i * math.tau / 24; o = sphere('Golden spark', c, .09, (math.cos(a), math.sin(a), 0), gw, ringo, segs=6); o['noclip'] = True
        for f, s in ((SHOCK + delay, .3), (SHOCK + delay + 8, 3.0), (SHOCK + delay + 16, 5.0)): A.key(ringo, 'scale', f, (s, s, s), 'LINEAR')
        V.show_window(ringo, [(SHOCK + delay, SHOCK + delay + 17)], END)
    # Mrs. Claus shrinks back to normal size when the spell breaks
    mr = cast['MrsClaus']['Root']
    A.key(mr, 'scale', 1, (1, 1, 1), 'CONSTANT'); A.key(mr, 'scale', SHRINK0, (1, 1, 1), 'BEZIER'); A.key(mr, 'scale', SHRINK0 + 18, (1 / CLAUS,) * 3, 'BEZIER')
    # the sedan skids in (L02) and stays parked
    VV.made(); VV.car(c, 0, 0, 0, body='2E86DE'); parts = VV.made()
    car = empty('Mr M sedan', c, (CAR0[0], CAR0[1], 0))
    for o in parts: o.parent = car; o.matrix_parent_inverse = Matrix.Identity(4); o['noclip'] = True
    tag(parts, 'courtyard', 'dressing', 'sedan')
    for f, x, rz, mode in ((1, CAR0[0], 0, 'CONSTANT'), (nxt('L01'), -18, 0, 'CONSTANT'), (SKID0, -18, 0, 'BEZIER'), (SKID1 - 4, CAR0[0] - .6, .25, 'BEZIER'), (SKID1, CAR0[0], 0, 'BEZIER')):
        A.key(car, 'location', f, (x, CAR0[1], 0), mode); A.key(car, 'rotation_euler', f, (0, 0, rz), mode)
    spray = emit_mat('Snow spray', rig.srgb('FFFFFF'), 1.5)
    for i in range(14):
        rnd = random.Random(600 + i); o = sphere('Skid spray', c, .12, (0, 0, 0), spray, segs=6); o['noclip'] = True
        p0 = Vector((CAR0[0] - 1.6, CAR0[1] + rnd.uniform(-.8, .8), .1)); p1 = p0 + Vector((rnd.uniform(-1.5, .5), rnd.uniform(-1.4, 1.4), 0))
        for j in range(0, 11, 2): A.key(o, 'location', SKID1 - 6 + j, p0.lerp(p1, j / 10) + Vector((0, 0, .9 * math.sin(math.pi * j / 10))), 'LINEAR')
        V.show_window(o, [(SKID1 - 6, SKID1 + 5)], END)
    return hinges, car


def ride_santa(scene, cast, rdeer, wins):
    """Santa rides the reindeer: his Root follows the saddle (keys written after all performances)."""
    sa = cast['Santa']; root = sa['Root']
    for a, b in wins:
        for f in range(a, b + 1):
            scene.frame_set(f)
            M = rdeer.matrix_world
            hip = (sa['LegR'].matrix_world.translation + sa['LegL'].matrix_world.translation) / 2
            delta = hip - root.matrix_world.translation
            p = M @ Vector((-.05, 0, 1.56)) - delta
            A.key(root, 'location', f, p, 'LINEAR')
            A.key(root, 'rotation_euler', f, (0, 0, M.to_euler().z + math.pi / 2), 'LINEAR')


def battle_bolts(scene, cast):
    """crossfire list: Santa (both hands) from the hook and the battle, the elves until Caldie disarms them; targets are snow near the kids."""
    rnd = random.Random(38); out = []
    targets = [Vector(t) for t in ((-3.0, -.2, 0), (1.4, -1.0, 0), (3.8, .2, 0), (-1.6, -1.6, 0), (0, .8, 0), (-5.6, -.4, 0), (2.6, -3.0, 0), (-2.0, 1.4, 0))]
    def src(n, side, f):
        scene.frame_set(f); return cast[n].hand(side).matrix_world.translation + Vector((0, 0, -.05))
    for f in range(10, nxt('L01') - 8, 6):
        out.append((f, src('Santa', 'R' if f % 12 else 'L', f), targets[rnd.randrange(len(targets))] + Vector((rnd.uniform(-.6, .6), rnd.uniform(-.6, .6), 0)), 'R' if f % 12 else 'G'))
    for f in range(FIRE0, at('L08a', .2), 5):
        out.append((f, src('Santa', 'R' if f % 10 else 'L', f), targets[rnd.randrange(len(targets))] + Vector((rnd.uniform(-.6, .6), rnd.uniform(-.6, .6), 0)), 'R' if f % 10 else 'G'))
    for n, last in (('Elf1', B['IMPACT_SNOWBALL']), ('Elf2', B['IMPACT_SNOWBALL'] + 9)):
        for f in range(at('L06', .6) + (3 if n == 'Elf2' else 0), last - 4, 7):
            out.append((f, src(n, 'R', f), targets[rnd.randrange(len(targets))] + Vector((rnd.uniform(-.8, .8), rnd.uniform(-.8, .8), 0)), 'G' if n == 'Elf1' else 'R'))
    for f in range(at('L08a', .66), at('L08a', .97), 5):  # through the window at KC's raised textbook (sparks on the book)
        scene.frame_set(f); bk = cast['KC'].hand('L').matrix_world.translation + Vector((0, -.25, .1))
        out.append((f, src('Santa', 'R', f), bk, 'R'))
    return out


def main():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene; V.render_settings(scene, END)
    V.sky(scene, '2F80ED', '5AA9F5', .55)  # less sky fill = deeper shadows (look check contrast)
    courtyard(coll('EP38 courtyard')); workshop(coll('EP38 workshop')); office(coll('EP38 Dean office'))
    cast = new_cast(); mains = [n for n in cast if n not in EXTRAS]
    c = coll('EP38 props and effects')
    rdeer, legs = reindeer(c)
    segs = blocking()
    perf = V.Perf(scene, fluid=True)
    PANIC_WIN = [(1, nxt('L01')), (at('L05', .6), nxt('L08a'))]
    perf.panic = PANIC_WIN
    windows = {n: [] for n in mains}
    for a, b, sid, moves in segs:
        line = next((r for r in P['lines'] if r['f0'] <= a < max(r['f1'], nxt(r['id']))), None)
        spk = WHO.get(line['speaker'], line['speaker']) if line else None
        perf.focus_name = 'Santa' if 'Santa' in moves and any(x <= a < y for x, y in PANIC_WIN) else spk
        perf.focus = Vector(moves[perf.focus_name]['p0']) if perf.focus_name in moves else None
        for n, mv in moves.items():
            perf.run(cast[n], a, b, mv, speaking=(n == spk and (not line['vo'] or n == 'Dean')), seed=sum(map(ord, n)) + a)
            windows[n].append((a, b))
    animate_reindeer(rdeer, legs)
    ride_santa(scene, cast, rdeer, [(1, nxt('L01') - 1), (MOUNT, INSIDE - 1), (at('L06'), LAND2 - 1)])
    V.secondary({n: cast[n] for n in mains}, END)
    hinges, car = effects(scene, cast, c, rdeer)
    bolts(c, scene, battle_bolts(scene, cast))
    loopers = ('KC', 'Mir', 'Michael', 'Caldie', 'Terry', 'Santa')
    for n in mains:
        V.visibility(cast[n], windows[n] + ([(END - 3, END + 1)] if n in loopers else []), END)
    for n in EXTRAS: V.visibility(cast[n], [(END + 5, END + 6)], END)
    H = V.sample_heads(scene, {n: cast[n] for n in mains}, END)
    shots = V.Shots(scene, cast, H, shakes=[(B['IMPACT_SKID'], .04), (B['IMPACT_REINDEER'], .06), (B['IMPACT_FIRE'], .06), (B['IMPACT_DIVE'], .05),
                                             (B['IMPACT_SNOWBALL'], .05), (VAULT, .07), (SHOCK, .07), (8, .04)])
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
                subj = next((m for m in ('KC', 'Mir', 'Michael', 'Caldie', 'Wayne', 'Santa', 'Terry', 'MrsClaus') if inwin(m, f0, f1)), None)
                if subj is None:
                    subj = next(m for m in ('Wayne', 'KC', 'Santa', 'Mir') if any(x <= f0 + 1 < y for x, y in windows[m]))
            shots.add(f0, f1, st, subj, row['id'] + ' ' + str(k + 1), listener=lis if lis and inwin(lis, f0, f1) else None,
                      set_id=opt.get('set') or seg_set(f0), stunt=row['id'] in STUNT, fixed=opt.get('fixed'))
    cov = shots.cov
    V.camera_fx(scene, cov, END, panic=('L01', 'L05', 'L06', 'L06a', 'L07', 'L07a', 'L11', 'L08a'), footfalls=perf.footfalls)
    loopcam = V.loop_to_opening(scene, cov, {n: cast[n] for n in mains}, END, keep_objects=[rdeer, car] + hinges)
    V.IMPACTS[:] = [B[k] for k in ('IMPACT_SKID', 'IMPACT_REINDEER', 'IMPACT_FIRE', 'IMPACT_DIVE', 'IMPACT_SNOWBALL', 'IMPACT_VAULT', 'IMPACT_SHOCKWAVE')]
    rep = V.place_extras_framed(scene, cov.shots, cast, {n: cast[n] for n in EXTRAS}, SETS, H, END, defer_verify=True)
    V.hitstop(cast, [B['IMPACT_SNOWBALL'], VAULT, SHOCK], 3)
    V.squash(cast, perf)
    V.action_fx(scene, coll('EP38 action FX'), cast, perf, END, heavy=('MrsClaus',))
    V.fx_finalize(scene, cov, cast, END)
    # the opening camera moves (dolly + shake) after the loop copy was taken: re-match the loop camera to frame 1 exactly
    # Kendal 2026-12-14: no stakes/HUD text on screen in any future episode (EP38+), captions only. V.hud call removed.
    faces = A.Faces({n: cast[n] for n in mains + list(EXTRAS)}, END)
    mood = {'L01': 5, 'L05': 5, 'L06': 5, 'L06a': 5, 'L07': 5, 'L07a': 5, 'L11': 5}
    faces.expr('MrsClaus', 1, END, eyes=0, mouth=3)
    for row in P['lines']:
        who = WHO.get(row['speaker'], row['speaker']); e = mood.get(row['id'], 0)
        for n in ('KC', 'Mir', 'Michael', 'Wayne', 'Caldie', 'Terry', 'Elf1', 'Elf2'): faces.expr(n, row['f0'], nxt(row['id']), eyes=e, mouth=5 if e == 5 else 0)
        if who:
            faces.expr(who, row['f0'], row['f1'], eyes=6 if who == 'Santa' and row['id'] == 'L06' else (0 if who == 'MrsClaus' else e))
            if who == 'Dean': faces.expr('Dean', row['f0'], nxt(row['id']), eyes=4, mouth=7)  # furious (the swing/attack face set), lipsync still opens the mouth
            faces.lipsync(who, str(AUD / row['file']), row['start'])
    V.react_faces(faces, segs, mains, skip=('MrsClaus', 'Santa', 'Dean'))
    V.danger_faces(faces, segs, mains, skip=('MrsClaus', 'Santa', 'Dean'), panic=PANIC_WIN)
    faces.finalize()
    rep += V.LAST_VERIFY()
    if os.environ.get('KC_PLACE_TEST'):
        print('EXTRAS GAPS', rep); return
    V.pop_light(scene, [(0, 4.1, -4.5), (0, 8.0, 3.0), (OX, 0., 3.0)], exposure=-.35)  # tested: deeper, more saturated colours, contrast up (look check)
    scene_audio(scene, P, AUD, 'EP38')
    from kc.sets_ep08 import smooth_materials
    smooth_materials()
    for name, frame in B.items(): scene.timeline_markers.new(name, frame=frame)
    meta = dict(spectacle_objects=['Reindeer', 'Golden shockwave a', 'MrsClaus_Root'], exception_windows=[],
                sets=[dict(id=k, kind=v['kind']) for k, v in SETS.items()], vehicles=[], buildings=[])
    scene['qa_v21'] = json.dumps(meta)
    scene['episode'] = 'EP38'; scene['shots'] = json.dumps(cov.shots)
    from kc import camsmooth_ep38; camsmooth_ep38.apply(scene)
    scene.frame_set(1); op = bpy.data.objects[cov.shots[0]['camera']]; loopcam.animation_data_clear(); loopcam.data.animation_data_clear()
    loopcam.matrix_world = op.matrix_world.copy(); loopcam.data.lens = op.data.lens
    scene.frame_set(1); scene.camera = bpy.data.objects[cov.shots[0]['camera']]
    bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'ep38.blend'))
    (REPORT / 'build.log').write_text(f'Built {END - 1} frames, {len(cov.shots)} shots; extras gaps {rep}', encoding='utf-8')


if __name__ == '__main__':
    try: main()
    except Exception:
        (REPORT / 'build.log').write_text(traceback.format_exc(), encoding='utf-8'); raise
