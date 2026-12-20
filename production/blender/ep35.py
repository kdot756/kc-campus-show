"""EP35 Our Hall Director Got Fired Protecting Us: Golem hook, office firing, vault crack, Golem lockdown,
pillar chase, Mr. M's shoulder-check, KC's laser slide, boardroom delivery, Golem-at-the-window twist."""
import json, math, random, sys, traceback
from pathlib import Path
import bpy
from mathutils import Vector
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kc import anim as A, rig
from kc import v21_show_v5 as V  # frozen at the approved v5 motion (see kc/v21_show_v5.py)
from kc import vivid as VV
from kc.v21_show_v5 import tag, asset, string_lights, cone, FRONT
from kc.camera_ep12 import WIDE, ECU, TRACK, OTS
from kc.util import box, coll, cyl, sphere, empty, emit_mat
from kc.sets_ep04 import color, light, solid
from kc.sets_ep06 import label
from ep12 import scene_audio

ROOT = HERE.parents[1]; AUD = ROOT / 'Audio/EP35'; REPORT = HERE / 'renders/EP35'
P = json.loads((AUD / 'timeline.json').read_text(encoding='utf-8')); END = P['end']
ROWS = {r['id']: r for r in P['lines']}; B = P['beats']
WHO = {'Mr. M': 'MrM', 'Dean Vance': 'Dean', 'Vault Golem': 'Golem'}
def at(lid, t=0): r = ROWS[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
def nxt(lid):
    ids = [r['id'] for r in P['lines']]; i = ids.index(lid)
    return P['lines'][i + 1]['f0'] if i + 1 < len(ids) else END - 3

VX, OX, BX = 0., 40., 80.   # vault, office, boardroom
GOLEM_TALL = 1.6


def wall_with_hole(c, name, x0, x1, y, h, hx0, hx1, hz0, hz1, mat, s, th=.2):
    """Back wall split around an opening (x range hx0..hx1, z range hz0..hz1)."""
    parts = [solid(name + ' left', c, (hx0 - x0, th, h), ((x0 + hx0) / 2, y, h / 2), mat),
             solid(name + ' right', c, (x1 - hx1, th, h), ((hx1 + x1) / 2, y, h / 2), mat),
             solid(name + ' top', c, (hx1 - hx0, th, h - hz1), ((hx0 + hx1) / 2, y, (hz1 + h) / 2), mat)]
    if hz0 > .01: parts.append(solid(name + ' bottom', c, (hx1 - hx0, th, hz0), ((hx0 + hx1) / 2, y, hz0 / 2), mat))
    for p in parts: tag(p, s, 'wall_surface', None)
    return parts


# ------------------------------------------------------------------ sets
def vault_set():
    c = coll('EP35 sub-level vault'); s = 'vault'
    stone = color('Vault floor slate', '2F6690'); wallc = color('Vault wall teal', '1F7A8C'); trim = color('Vault trim brass', 'D9A441', metal=.5)
    steel = color('Vault steel', 'A7B1BE', metal=.7, rough=.3); dark = color('Vault dark', '2A2F3A'); red = color('Vault red', 'D62839')
    solid('Vault floor', c, (16, 16, .15), (VX, 0, -.09), stone)
    wall_with_hole(c, 'Vault back wall', VX - 8, VX + 8, 6.1, 5.0, VX - 5.6, VX - 2.4, 0, 3.6, wallc, s)
    for x in (-8, 8): tag(solid('Vault side wall', c, (.2, 16, 5.0), (VX + x, -2, 2.5), color('Vault side paint', '2D8FA3')), s, 'wall_surface', None)
    box('Vault rail', c, (16, .06, .12), (VX, 5.98, 1.1), trim)
    # round vault door, hinged open at the zap
    hinge = empty('Vault door hinge', c, (VX - 2.35, 5.9, 1.8))
    door = [cyl('Vault door disc', c, 1.55, .35, (-1.6, -.25, 0), steel, hinge, axis='Y', verts=40)]
    for k in range(6):
        a = k * math.pi / 3; door.append(cyl('Vault bolt', c, .12, .5, (-1.6 + 1.2 * math.cos(a), -.3, 1.2 * math.sin(a)), trim, hinge, axis='Y'))
    door.append(rig.torus('Vault wheel', c, .45, .06, (-1.6, -.48, 0), trim, hinge, rot=(math.pi / 2, 0, 0)))
    for o in door: o['noclip'] = True
    tag(door, s, 'dressing', 'vault-door')
    zap = B['IMPACT_ZAP']
    A.key(hinge, 'rotation_euler', 1, (0, 0, 0), 'CONSTANT'); A.key(hinge, 'rotation_euler', zap, (0, 0, 0), 'BEZIER')
    A.key(hinge, 'rotation_euler', zap + 14, (0, 0, math.radians(-100)), 'BEZIER')
    A.key(hinge, 'rotation_euler', END - 4, (0, 0, math.radians(-100)), 'CONSTANT'); A.key(hinge, 'rotation_euler', END - 3, (0, 0, 0), 'CONSTANT')
    box('Vault behind dark', c, (4, .1, 4), (VX - 4, 9.5, 2), emit_mat('Vault depth glow', rig.srgb('FF3B3B'), .6))
    for x, y in ((-2.4, 1.2), (2.4, 1.2), (-5.6, -6.2), (5.6, -6.2)):
        tag([solid('Stone pillar', c, (.8, .8, 5.0), (VX + x, y, 2.5), color('Pillar stone', 'D4A373')),
             box('Pillar band', c, (.84, .84, .12), (VX + x, y, 1.2), trim)], s, 'dressing', 'pillar-%d-%d' % (x, y))
    tag([solid('Trophy pedestal', c, (.7, .7, 1.0), (VX + 4.5, 4.4, .5), dark), box('Pedestal cap', c, (.8, .8, .06), (VX + 4.5, 4.4, 1.03), trim)], s, 'dressing', 'pedestal')  # story fix 2026-12-11: at the end of KC's slide (was x 7.0, y 4.6)
    for x in (3.0, 6.0):
        tag([solid('Laser post', c, (.18, .18, 2.0), (VX + x, 3.4, 1.0), steel)], s, 'dressing', 'laser-posts')
    tag([solid('Filing cabinet', c, (.6, .7, 1.4), (VX - 7.4, 3.6 - i * .75, .7), color('Cabinet olive', '6B8E23')) for i in range(3)], s, 'dressing', 'cabinets')
    tag([solid('Records shelf', c, (.5, 2.6, 2.4), (VX + 7.5, 1.0, 1.2), color('Shelf oak', 'A0703C'))] +
        [box('Record box', c, (.42, .4, .3), (VX + 7.45, -.1 + i * .55, .5 + (i % 3) * .75), color('Box ' + h, h)) for i, h in enumerate(('E9C46A', 'F4A261', '2A9D8F', 'E76F51'))], s, 'dressing', 'records-shelf')
    tag([solid('Crate', c, (.8, .8, .8), (VX + 6.6, -4.6, .4), color('Crate pine', 'C8A165')), solid('Crate', c, (.6, .6, .6), (VX + 6.7, -4.6, 1.1), color('Crate pine 2', 'B88B4A'))], s, 'dressing', 'crates')
    tag([cyl('Ceiling pipe', c, .12, 16, (VX, 5.6, 4.5), color('Pipe copper', 'B87333', metal=.6), axis='X'),
         cyl('Ceiling pipe', c, .09, 16, (VX, 5.3, 4.2), color('Pipe red', 'C0392B'), axis='X')], s, 'dressing', 'pipes')
    tag([solid('Deposit box wall', c, (2.8, .3, 2.4), (VX + 1.0, 5.85, 1.2), steel)] +
        [box('Deposit door', c, (.36, .02, .26), (VX - .15 + (i % 6) * .46, 5.69, .35 + (i // 6) * .4), trim) for i in range(30)], s, 'dressing', 'deposit-boxes')
    tag([cyl('Cage lamp', c, .14, .3, (VX + x, 5.8, 3.3), emit_mat('Cage lamp glow', rig.srgb('FFD27A'), 4)) for x in (-6.5, 3.5)], s, 'dressing', 'cage-lamps')
    tag(label(c, 'Vault sign', 'SUB-LEVEL VAULT', (VX - 4, 5.98, 4.2), .42, emit_mat('Vault sign glow', rig.srgb('FFE08A'), 2.5), rotation=FRONT), s, 'wall_detail', 'vault-sign')
    tag([box('Hazard stripe', c, (.5, .04, .12), (VX - 7.6 + i * .6, 5.99, .12), (color('Hazard yellow', 'F2C230') if i % 2 else color('Hazard black', '222222'))) for i in range(9)], s, 'wall_detail', 'hazard-stripes')
    tag(label(c, 'Records sign', 'RECORDS 1984', (VX + 1.0, 5.68, 2.65), .22, color('Records ink', 'FFFFFF'), rotation=FRONT), s, 'wall_detail', 'records-sign')
    light(c, 'Vault warm key', (VX - 1, -7, 6), (VX, 1, 1.3), 4200, 12, (1, .88, .76))
    light(c, 'Vault magenta rim', (VX + 6, 5, 4.5), (VX, 0, 1.4), 1800, 6, (1, .45, .7))
    light(c, 'Vault teal fill', (VX - 6, -3, 4), (VX, 0, 1.2), 1600, 6, (.5, .9, 1))
    return c


def office_set():
    c = coll('EP35 Mr M office'); s = 'office'
    paint = color('Office mustard paint', 'E8B04B'); side = color('Office cream paint', 'F4A261'); trim = color('Office trim', 'FFFFFF')
    wood = color('Office floor walnut', '8B5A2B'); navy = color('Office navy', '264653'); green = color('Office green', '2A9D8F')
    solid('Office floor', c, (14, 14, .15), (OX, -1, -.09), wood)
    wall_with_hole(c, 'Office back wall', OX - 7, OX + 7, 4.1, 4.2, OX + 1.6, OX + 6.2, .9, 3.6, paint, s)  # wider window onto the street (Kendal: vivid backgrounds)
    for x in (-7, 7): tag(solid('Office side wall', c, (.2, 14, 4.2), (OX + x, -1, 2.1), side), s, 'wall_surface', None)
    tag([box('Window sill', c, (4.6, .3, .08), (OX + 3.9, 4.0, .88), trim), box('Window head', c, (4.6, .3, .08), (OX + 3.9, 4.0, 3.62), trim),
         box('Window outside sky', c, (400, .05, 200), (OX, 170, 40), emit_mat('Office window sky', rig.srgb('6FB8FF'), 1.4))], s, 'wall_detail', 'window')
    tag([box('Photo frame', c, (.55, .04, .45), (OX - 4.8 + i * .75, 4.0, 2.4 + (i % 2) * .5), color('Frame ' + h, h)) for i, h in enumerate(('1D3557', 'E63946', '457B9D'))], s, 'wall_detail', 'photos')
    tag([box('Corkboard', c, (1.3, .05, .9), (OX - .8, 4.0, 2.2), color('Office cork', 'C49A6C'))] +
        [box('Pinned note', c, (.22, .02, .22), (OX - 1.2 + i * .35, 3.96, 2.25 + (i % 2) * .2), color('Pin ' + h, h)) for i, h in enumerate(('FFE066', 'FF8FB8', '9BF6FF'))], s, 'wall_detail', 'corkboard')
    tag(label(c, 'Office plaque', 'HALL DIRECTOR', (OX - 3.2, 4.0, 3.5), .28, color('Plaque gold', 'E9C46A', metal=.5), rotation=FRONT), s, 'wall_detail', 'plaque')
    tag([solid('Desk top', c, (1.6, .9, .07), (OX - 2.8, 2.4, .76), color('Desk oak', 'B07A45'))] +
        [solid('Desk leg', c, (.08, .8, .72), (OX - 2.8 + dx, 2.4, .36), navy) for dx in (-.74, .74)], s, 'dressing', 'desk')
    tag([cyl('Desk mug', c, .06, .14, (OX - 3.2, 2.3, .87), color('Desk mug white', 'FFFFFF')), box('Desk pink slip', c, (.2, .14, .005), (OX - 2.5, 2.2, .8), color('Desk slip pink', 'FF8FB8'))], s, 'dressing', 'desk-props')
    tag([solid('Office chair seat', c, (.55, .55, .1), (OX - 2.8, 3.25, .42), navy), solid('Office chair back', c, (.55, .1, .6), (OX - 2.8, 3.55, .8), navy),
         cyl('Office chair post', c, .04, .37, (OX - 2.8, 3.25, .19), color('Chair chrome', 'C0C6CC', metal=.7))], s, 'dressing', 'chair')
    tag([solid('Office bookshelf', c, (1.4, .4, 2.0), (OX - 6.6, 1.0, 1.0), wood)] + [box('Office book', c, (.12, .3, .3), (OX - 6.6, .5 + i * .2, 1.3 + (i % 2) * .6), color('OBook ' + h, h)) for i, h in enumerate(('E63946', '2A9D8F', 'E9C46A', '264653'))], s, 'dressing', 'bookshelf')
    tag([solid('Office filing', c, (.6, .6, 1.2), (OX - 6.5, 3.2, .6), color('Office filing grey', '8D99AE'))], s, 'dressing', 'filing')
    tag([cyl('Office plant pot', c, .25, .45, (OX + 6.3, 3.4, .23), color('Office pot', 'D35400')), sphere('Office plant', c, .5, (OX + 6.3, 3.4, .9), green)], s, 'dressing', 'plant')
    tag([solid('Office couch seat', c, (2.0, .8, .45), (OX + 6.3, -.6, .23), color('Office couch', '6A4C93')), solid('Office couch back', c, (.25, 2.0, .55), (OX + 6.75, -.6, .7), color('Office couch', '6A4C93'))], s, 'dressing', 'couch')
    tag([solid('Coat rack pole', c, (.06, .06, 1.8), (OX + 1.3, 3.6, .9), color('Rack brass', 'C9A227', metal=.5)), sphere('Coat rack hat', c, .2, (OX + 1.3, 3.6, 1.85), color('Hat red', 'C1121F'))], s, 'dressing', 'coat-rack')
    tag([box('Office rug', c, (4.0, 3.0, .012), (OX, .6, .01), color('Office rug teal', '43AA8B'))], s, 'dressing', 'rug')
    tag([solid('Office lamp pole', c, (.05, .05, 1.5), (OX - 5.4, 3.6, .75), color('Lamp brass', 'C9A227')), cone('Office lamp shade', c, .3, .18, .35, (OX - 5.4, 3.6, 1.65), side)], s, 'dressing', 'lamp')
    tag([solid('Office mini fridge', c, (.6, .6, .85), (OX + 6.4, 2.2, .43), color('Fridge red', 'E63946'))], s, 'dressing', 'fridge')
    for o in c.objects:
        if o.name.startswith(('Office plant pot',)): o['solid'] = True
    light(c, 'Office sun key', (OX + 2, -6, 5), (OX, 1, 1.3), 2800, 8, (1, .93, .8))
    light(c, 'Office fill', (OX - 5, -3, 4), (OX, 1, 1.2), 1400, 6, (1, .95, .9))
    light(c, 'Office window glow', (OX + 4, 6, 3), (OX + 3, 0, 1.5), 900, 4, (.7, .85, 1))
    return c


def boardroom_set():
    c = coll('EP35 housing boardroom'); s = 'boardroom'
    paint = color('Board deep blue paint', '1D4ED8'); side = color('Board ocean paint', '0096C7'); trim = color('Board trim', 'FFFFFF')
    solid('Board floor', c, (14, 14, .15), (BX, -1, -.09), color('Board carpet', '4F6BD8'))
    wall_with_hole(c, 'Board back wall', BX - 7, BX + 7, 4.1, 4.2, BX - 2.4, BX + 2.4, 1.2, 3.2, paint, s)  # picture window onto the town
    tag([box('Board window frame', c, (5.0, .25, .1), (BX, 4.0, z), trim) for z in (1.15, 3.25)] + [box('Board window jamb', c, (.1, .25, 2.2), (BX + x, 4.0, 2.2), trim) for x in (-2.45, 0, 2.45)], s, 'wall_detail', 'picture-window')
    for x in (-7, 7): tag(solid('Board side wall', c, (.2, 14, 4.2), (BX + x, -1, 2.1), side), s, 'wall_surface', None)
    tag(label(c, 'Board banner', 'OAKRIDGE HOUSING BOARD', (BX, 4.0, 3.5), .3, color('Banner gold', 'F4D35E'), rotation=FRONT), s, 'wall_detail', 'banner')
    tag([box('Board screen', c, (2.2, .05, 1.2), (BX + 3.6, 4.0, 2.0), emit_mat('Board screen glow', rig.srgb('7FDBFF'), 1.5))], s, 'wall_detail', 'screen')
    tag([box('Board clock', c, (.5, .04, .5), (BX - 3.8, 4.0, 2.8), color('Clock white', 'FFFFFF'))], s, 'wall_detail', 'clock')
    tag([solid('Conference table', c, (3.6, 1.2, .07), (BX, 1.5, .76), color('Table cherry', '9C2C2C'))] +
        [solid('Table pedestal', c, (.4, .6, .72), (BX + dx, 1.5, .36), color('Table base', '2B2D42')) for dx in (-1.2, 1.2)], s, 'dressing', 'table')
    for i, x in enumerate((-2.6, 1.4, 2.6)):
        tag([solid('Board chair seat', c, (.5, .5, .1), (BX + x, .4, .45), color('Board chair', '1B263B')),
             solid('Board chair back', c, (.5, .08, .6), (BX + x, .17, .85), color('Board chair', '1B263B'))], s, 'dressing', 'chair-%d' % i)
    tag([solid('Trophy case', c, (1.6, .5, 2.0), (BX - 5.8, 3.5, 1.0), color('Case walnut', '6F4518')),
         box('Trophy case glass', c, (1.5, .02, 1.6), (BX - 5.8, 3.24, 1.1), color('Case glass', 'CDE7F0'))], s, 'dressing', 'trophy-case')
    tag([cyl('Board plant pot', c, .25, .45, (BX + 6.2, 3.3, .23), color('Board pot', 'F4A261')), sphere('Board plant', c, .5, (BX + 6.2, 3.3, .9), color('Board leaves', '2D6A4F'))], s, 'dressing', 'plant')
    tag([solid('Water cooler', c, (.4, .4, 1.0), (BX + 6.3, 1.4, .5), color('Cooler white', 'F1FAEE')), cyl('Cooler jug', c, .17, .4, (BX + 6.3, 1.4, 1.2), color('Cooler blue', '90E0EF'))], s, 'dressing', 'cooler')
    tag([solid('Flag pole', c, (.05, .05, 2.2), (BX - 4.0, 3.6, 1.1), color('Flag brass', 'C9A227')), box('Flag', c, (.7, .02, .45), (BX - 3.6, 3.6, 1.9), color('Flag red', 'D62828'))], s, 'dressing', 'flag')
    tag([box('Board rug', c, (5.0, 3.6, .012), (BX, 1.2, .01), color('Board rug', 'F7C59F'))], s, 'dressing', 'rug')
    tag([solid('Side credenza', c, (1.8, .5, .8), (BX + 3.6, 3.6, .4), color('Credenza', 'A47148'))], s, 'dressing', 'credenza')
    light(c, 'Board key', (BX - 1, -6, 5), (BX, 1, 1.3), 2800, 8, (1, .92, .82))
    light(c, 'Board fill', (BX + 5, -3, 4), (BX, 1, 1.2), 1400, 6, (.85, .92, 1))
    light(c, 'Board magenta rim', (BX + 5, 3.5, 4.5), (BX, 0, 1.4), 1600, 6, (1, .45, .7))
    light(c, 'Board teal rim', (BX - 5, 3.5, 4), (BX, 0, 1.4), 1400, 6, (.5, .9, 1))
    return c


def richer_sets():
    """Kendal 2026-12-10 'make better environments': EP12-style depth and detail on top of the three sets.
    Decor only (wall panels, trim, wainscot, checker/plank floors, skyline backdrops, pendant lamps, accent lights);
    everything is noclip and sits on walls/floor away from the blocking paths."""
    c = coll('EP35 environment polish'); made = []
    def B(*a, **k):
        o = box(*a, **k); o['noclip'] = True; made.append(o); return o
    # --- vault: two-tone checker floor, panelled side walls, baseboard + crown, pendant lamps, glowing floor strip
    t1 = color('Vault tile navy', '23507A'); t2 = color('Vault tile steel', '3D7EA6')
    tag([B('Vault floor tile', c, (.98, .98, .012), (VX - 7.5 + i, -7.5 + j, -.004), t1 if (i + j) % 2 else t2, bevel=0) for i in range(16) for j in range(16)], 'vault', 'dressing', 'checker-floor')
    pan = color('Vault panel deep teal', '155E6E'); brass = color('Vault polish brass', 'E0A82E', metal=.5)
    for sx in (-1, 1):
        x = VX + sx * 7.88
        tag([B('Vault wall panel', c, (.04, .08, 4.4), (x, -9.5 + k * 1.2, 2.3), pan) for k in range(13)] +
            [B('Vault baseboard', c, (.05, 16, .25), (x, -2, .125), brass), B('Vault crown', c, (.05, 16, .16), (x, -2, 4.8), brass)], 'vault', 'wall_detail', 'side-panels-%d' % sx)
    for x in (-5.0, -1.0, 3.0):
        tag([cyl('Vault lamp cord', c, .015, 1.6, (VX + x, 4.6, 5.1), color('Cord black', '1A1A1A')),
             cone('Vault lamp shade', c, .35, .08, .3, (VX + x, 4.6, 4.15), color('Shade red', 'D62839')),
             sphere('Vault lamp bulb', c, .1, (VX + x, 4.6, 4.0), emit_mat('Vault bulb glow', rig.srgb('FFD9A0'), 6))], 'vault', 'dressing', 'pendant-%d' % x)
    for o in c.objects:
        if o.name.startswith('Vault lamp'): o['noclip'] = True
    tag(B('Vault floor glow strip', c, (15.6, .08, .02), (VX, 5.7, .01), emit_mat('Vault strip cyan', rig.srgb('3DF2FF'), 3), bevel=0), 'vault', 'dressing', 'floor-glow')
    # --- office: walnut planks, wainscot + chair rail, skyline behind the window, warm wall sconces
    plank = color('Office plank dark', '6E4320')
    tag([B('Office plank line', c, (14, .025, .006), (OX, -7.8 + k * .55, -.005), plank, bevel=0) for k in range(23)], 'office', 'dressing', 'planks')
    wains = color('Office wainscot green', '2A6F5F'); rail = color('Office chair rail', 'FFFFFF')
    for sx in (-1, 1):
        x = OX + sx * 6.88
        tag([B('Office wainscot', c, (.04, 14, 1.1), (x, -1, .55), wains), B('Office chair rail', c, (.06, 14, .08), (x, -1, 1.12), rail),
             B('Office crown', c, (.06, 14, .14), (x, -1, 4.1), rail)], 'office', 'wall_detail', 'wainscot-%d' % sx)
    tag([B('Office back wainscot', c, (14, .04, 1.0), (OX, 3.98, .5), wains), B('Office back rail', c, (14, .06, .08), (OX, 3.97, 1.02), rail)], 'office', 'wall_detail', 'back-wainscot')
    # vivid street outside the office window and the boardroom picture window (kc/vivid.py)
    VV.town(c, OX + 3.9, 9.0, -.6, width=26, rows=2, seed=35, store='CAMPUS EATS'); tag(VV.made(), 'office', 'wall_detail', 'street-view')
    VV.town(c, BX, 9.0, -.6, width=26, rows=2, seed=36, store='TROPHY SHOP'); tag(VV.made(), 'boardroom', 'wall_detail', 'street-view')
    tag([cyl('Office sconce', c, .1, .25, (OX + x, 3.95, 2.6), emit_mat('Sconce warm', rig.srgb('FFC872'), 5)) for x in (-5.6, -.2)], 'office', 'wall_detail', 'sconces')
    # --- boardroom: wood wainscot, tall side windows with skyline, vertical accent light bars, ceiling-height trim
    oak = color('Board wainscot oak', '8C5A2B'); gold = color('Board gold trim', 'F2C14E', metal=.5)
    tag([B('Board back wainscot', c, (14, .04, 1.1), (BX, 3.98, .55), oak), B('Board back rail', c, (14, .06, .08), (BX, 3.97, 1.12), gold),
         B('Board crown', c, (14, .06, .14), (BX, 3.97, 4.1), gold)], 'boardroom', 'wall_detail', 'wainscot')
    for sx in (-1, 1):
        x = BX + sx * 6.88
        tag([B('Board side wainscot', c, (.04, 14, 1.1), (x, -1, .55), oak),
             B('Board window glow', c, (.03, 1.4, 2.2), (x, 1.2, 2.3), emit_mat('Board window dusk', rig.srgb('FF9E6D'), 1.6)),
             B('Board window glow', c, (.03, 1.4, 2.2), (x, -2.4, 2.3), emit_mat('Board window dusk', rig.srgb('FF9E6D'), 1.6)),
             B('Board window frame', c, (.05, .08, 2.4), (x, 1.2, 2.3), gold), B('Board window frame', c, (.05, .08, 2.4), (x, -2.4, 2.3), gold)], 'boardroom', 'wall_detail', 'side-windows-%d' % sx)
    tag([B('Board light bar', c, (.08, .04, 2.6), (BX + x, 3.97, 2.4), emit_mat('Board bar magenta', rig.srgb('FF4FD8'), 3)) for x in (-1.9, 1.9)], 'boardroom', 'wall_detail', 'light-bars')
    return made


EXTRAS = {
    'ExtraNia': dict(skin='C68642', face='toby', hair='bedhead', hair_col=rig.srgb('3B2314'), shirt=rig.srgb('E4572E'), sleeves='long',
                     pants=rig.srgb('F2C14E'), pants_kind='canvas', pants_len='long', shoes=rig.srgb('FFFFFF'), sole=rig.srgb('DDDDDD'), outfit='coral-mustard'),
    'ExtraOwen': dict(skin='F1C27D', face='terry', hair='tousled', hair_col=rig.srgb('7A4A21'), shirt=rig.srgb('8AC926'), sleeves='long',
                      pants=rig.srgb('B5179E'), pants_kind='knit', pants_len='long', shoes=rig.srgb('222222'), sole=rig.srgb('111111'), outfit='lime-magenta'),
    'ExtraJada': dict(skin='8D5524', face='mir', hair='locs', hair_col=rig.srgb('1A1110'), shirt=rig.srgb('FF70A6'), sleeves='long',
                      pants=rig.srgb('3D405B'), pants_kind='denim', pants_len='long', shoes=rig.srgb('F4F1DE'), sole=rig.srgb('E0DCC8'), outfit='pink-slate'),
    'ExtraLeo': dict(skin='E0AC69', face='wayne', hair='lowcut', hair_col=rig.srgb('2A1B12'), shirt=rig.srgb('06D6A0'), sleeves='long',
                     pants=rig.srgb('7F5539'), pants_kind='canvas', pants_len='long', shoes=rig.srgb('3A86FF'), sole=rig.srgb('FFFFFF'), outfit='mint-brown'),
}


def new_cast():
    rig.SKIN['Golem'] = rig.srgb('8C6A3E')
    rig.CAST['Golem'] = dict(face='terry', hair='none', hair_col=rig.srgb('57534E'), shirt=rig.srgb('92400E'), sleeves='long', heavy=True,
                             pants=rig.srgb('57534E'), pants_kind='canvas', pants_len='long', shoes=rig.srgb('3F3B37'), sole=rig.srgb('2B2825'), tall=GOLEM_TALL)
    cast = V.build_cast(['KC', 'Mir', 'Michael', 'Wayne', 'MrM', 'Dean', 'Golem'], {k: dict(v) for k, v in EXTRAS.items()})
    g = cast['Golem']; c = g['Root'].users_collection[0]
    brass = color('Golem brass', 'C2872B', metal=.6, rough=.35); stone = color('Golem stone', '78716C'); visor = emit_mat('Golem visor red', rig.srgb('EF4444'), 4)
    box('Golem faceplate', c, (.44, .03, .36), (0, -.225, .2), stone, g['Head'])
    box('Golem visor slit', c, (.34, .02, .06), (0, -.245, .26), visor, g['Head'])
    box('Golem chestplate', c, (.86, .05, .6), (0, -.245, .35), brass, g['Torso'])
    for sx in (-.32, .32):
        for z in (.12, .58): sphere('Golem rivet', c, .03, (sx, -.275, z), color('Rivet dark', '3B2A1A'), g['Torso'], segs=8)
    for side in ('R', 'L'):
        box('Golem piston fist', c, (.36, .36, .3), (0, 0, -.62), brass, g['Arm' + side])
    for n, a in cast.items(): V.mark_actor(a, n)
    return cast


def blocking(cast):
    S = []
    Vv = lambda x, y: (VX + x, y, 0)
    O = lambda x, y: (OX + x, y, 0)
    Bb = lambda x, y: (BX + x, y, 0)
    end0 = END - 3
    # L01 hook (flash-forward): Mr. M braces against the Golem, squad grabs the trophy
    hook = dict(Golem=dict(kind='stand', p0=Vv(-1.0, 3.0), yaw=-15, yaw1=25, pose=dict(ArmR=(-150, -20, 0), ArmL=(-140, 20, 0))),
                MrM=dict(kind='stand', p0=Vv(-.8, 1.0), yaw=175, pose=dict(ArmR=(-85, -15, 0), ArmL=(-85, 15, 0))),
                KC=dict(kind='lookup', p0=Vv(4.5, 2.6), yaw=170, point=True),  # Grok's L01 tweak, as in the committed ep35.blend (kept per Kendal 2026-12-11)
                Mir=dict(kind='lookup', p0=Vv(5.8, 2.1), yaw=-160),
                Michael=dict(kind='stand', p0=Vv(3.3, 2.1), yaw=150, pose=dict(ArmL=(-120, 20, 0))))
    S.append((1, nxt('L01'), 'vault', hook))
    # office firing
    dean_out = at('L02', .82)
    off = dict(MrM=dict(kind='stand', p0=O(-1.0, 2.5), yaw=0),
               KC=dict(kind='stand', p0=O(1.4, -.6), yaw=-130), Mir=dict(kind='stand', p0=O(2.65, -.1), yaw=-120),
               Michael=dict(kind='stand', p0=O(3.6, -1.15), yaw=-115), Wayne=dict(kind='stand', p0=O(-.4, -2.0), yaw=-150))
    S.append((at('L02'), dean_out, 'office', dict(off, Dean=dict(kind='stand', p0=O(.4, 1.6), yaw=-125, pose=dict(ArmR=(-70, -10, 0))))))
    S.append((dean_out, nxt('L02'), 'office', dict(off, Dean=dict(kind='walk', p0=O(.4, 1.6), p1=O(-3.0, -2.6)))))
    S.append((at('L03'), nxt('L03'), 'office', dict(off, MrM=dict(kind='stand', p0=O(-1.0, 2.5), yaw=0, pose=dict(Head=(20, 0, 0))))))
    S.append((at('L04a'), nxt('L04a'), 'office', dict(off, KC=dict(kind='walk', p0=O(1.4, -.6), p1=O(.6, .3), yaw=-130))))
    S.append((at('L04b'), nxt('L04b'), 'office', dict(off, KC=dict(kind='stand', p0=O(.6, .3), yaw=-120), Wayne=dict(kind='stand', p0=O(-.4, -2.0), yaw=-160))))
    # vault crack
    zap = B['IMPACT_ZAP']
    dormant = dict(kind='stand', p0=Vv(-4.0, 7.6), yaw=0, pose=dict(Head=(28, 0, 0), ArmR=(8, -6, 0), ArmL=(8, 6, 0)))  # head down, powered off
    crack = dict(Mir=dict(kind='crouch', p0=Vv(-4.0, 4.4), yaw=-50), KC=dict(kind='stand', p0=Vv(-2.0, 3.0), yaw=160),
                 Michael=dict(kind='stand', p0=Vv(-5.9, 2.9), yaw=-150), Wayne=dict(kind='stand', p0=Vv(-4.2, 1.6), yaw=175))
    S.append((at('L05'), zap, 'vault', crack))
    S.append((zap, nxt('L05'), 'vault', dict(crack, Mir=dict(kind='stagger', p0=Vv(-4.0, 4.4), p1=Vv(-3.9, 2.9), yaw=-30),
                                               Michael=dict(kind='stagger', p0=Vv(-5.9, 2.9), p1=Vv(-6.0, 1.6), yaw=-160),
                                               Wayne=dict(kind='stagger', p0=Vv(-4.2, 1.6), p1=Vv(-3.6, .2), yaw=160),  # yaw 160: flung right arm clears the stone pillar
                                               KC=dict(kind='stagger', p0=Vv(-2.0, 3.0), p1=Vv(-1.4, 1.8), yaw=160),
                                               Golem=dormant)))
    # story fix 2026-12-11 (Kendal: 'the golem needs a better introduction'): the squad stares into the open vault; Michael spots it
    # ("The gold's got eyes"), the visor ignites at GOLEM_WAKE, the Golem lifts its head and arms, the kids flinch; L06 it stomps out
    wake = B['GOLEM_WAKE']
    stare = dict(Mir=dict(kind='lookup', p0=Vv(-3.9, 2.9), yaw=180), Wayne=dict(kind='stand', p0=Vv(-3.6, .2), yaw=175),
                 KC=dict(kind='stand', p0=Vv(-1.4, 1.8), yaw=160))  # stands: lookup arms clipped the stone pillars
    S.append((at('L05b'), wake, 'vault', dict(stare, Golem=dormant, Michael=dict(kind='stand', p0=Vv(-6.0, 1.6), yaw=162, pose=dict(ArmL=(-115, 20, 0))))))
    S.append((wake, nxt('L05b'), 'vault', dict(Golem=dict(kind='stand', p0=Vv(-4.0, 7.6), yaw=0, pose=dict(ArmR=(-40, -30, 0), ArmL=(-40, 30, 0))),
                                               Mir=dict(kind='flinch', p0=Vv(-3.9, 2.9), p1=Vv(-3.9, 2.9), yaw=180, at=3),
                                               Wayne=dict(kind='flinch', p0=Vv(-3.6, .2), p1=Vv(-3.6, .2), yaw=175, at=4),
                                               KC=dict(kind='flinch', p0=Vv(-1.4, 1.8), p1=Vv(-1.4, 1.8), yaw=160, at=5),
                                               Michael=dict(kind='flinch', p0=Vv(-6.0, 1.6), p1=Vv(-6.0, 1.6), yaw=162, at=2))))
    # Golem stomps out
    S.append((at('L06'), nxt('L06'), 'vault', dict(Golem=dict(kind='stomp', p0=Vv(-4.0, 7.6), p1=Vv(-4.0, 4.0), yaw=0, ay=6),  # narrow arms through the door
                                                   Mir=dict(kind='walk', p0=Vv(-3.9, 2.9), p1=Vv(-4.0, -.4), yaw=180),
                                                   Michael=dict(kind='walk', p0=Vv(-6.0, 1.6), p1=Vv(-5.8, .2), yaw=-160),
                                                   Wayne=dict(kind='walk', p0=Vv(-3.6, .2), p1=Vv(-2.2, -.6), yaw=175),
                                                   KC=dict(kind='walk', p0=Vv(-1.4, 1.8), p1=Vv(-.6, .8), yaw=160))))
    # v5 staging: Mir stops at (-4.0,-.4) and flinches back to (-4.0,-.8), out of the L06b 1 high-angle lens line
    # round 3 staging (word frames: "swinging" 1021, "Duck," 1039, "duck," 1046, "duck!" 1053; L06b ends 1063, L06c 1065):
    # A) Golem coils (10-frame hold) and swings the forehand at IMPACT_SWING 1023 = near miss; kids flinch and stagger back.
    # B) on "Duck," (1039) everyone drops HARD within 3 frames and stays down cowering; the heavy BACKHAND whips over their
    #    heads at 1049 (3-frame snap, hit-stop, follow-through that drags the Golem round); they pop up at 1061 and sprint at 1065.
    hit = B['IMPACT_SWING']; split = hit + 13; duck_at = at('L06b') + 38; back = at('L06b') + 48; pop = at('L06b') + 60  # were 1039/1049/1061 with L06b at 1001
    kids0 = dict(Mir=(Vv(-4.0, -.4), Vv(-4.0, -.8), 180), Michael=(Vv(-5.8, .2), Vv(-6.0, -.2), 155),
                 Wayne=(Vv(-2.2, -.6), Vv(-2.05, -1.0), -159), KC=(Vv(-.6, .8), Vv(-.3, .5), -133))
    A_ = dict(Golem=dict(kind='swing', p0=Vv(-4.0, 4.0), p1=Vv(-4.2, 3.6), yaw=0, side='R', impact=hit, hold=10))
    B_ = dict(Golem=dict(kind='swing', p0=Vv(-4.2, 3.6), p1=Vv(-4.4, 3.1), yaw=0, side='R', arc='back', impact=back, hold=8))
    for n, (q0, q1, y) in kids0.items():
        A_[n] = dict(kind='flinch', p0=q0, p1=q1, yaw=y, at=hit - at('L06b'))
        B_[n] = dict(kind='duck', p0=q1, yaw=y, at=duck_at - split, up=pop - split)
    S.append((at('L06b'), split, 'vault', A_))
    S.append((split, nxt('L06b'), 'vault', B_))
    # scatter around the pillars (sprints start where each kid ducked; Golem path kept clear of the pillars)
    S.append((at('L06c'), nxt('L06c'), 'vault', dict(Golem=dict(kind='stomp', p0=Vv(-4.4, 3.1), p1=Vv(-4.6, .3), yaw=0, ay=10),
                                                      KC=dict(kind='sprint', p0=Vv(-.3, .5), p1=Vv(4.2, -1.2)),
                                                      Mir=dict(kind='sprint', p0=Vv(-4.0, -.8), p1=Vv(.0, -4.6)),
                                                      Michael=dict(kind='sprint', p0=Vv(-6.0, -.2), p1=Vv(-1.6, -5.4)),
                                                      Wayne=dict(kind='sprint', p0=Vv(-2.05, -1.0), p1=Vv(1.8, -4.0)))))
    S.append((at('L06d'), nxt('L06d'), 'vault', dict(Golem=dict(kind='stomp', p0=Vv(-4.6, .3), p1=Vv(-4.4, -1.2), yaw=0, ay=10, pose=dict(ArmR=(-110, -25, 0), ArmL=(-110, 25, 0))),
                                                      Wayne=dict(kind='stagger', p0=Vv(1.8, -4.0), p1=Vv(2.2, -4.6), yaw=170),
                                                      KC=dict(kind='stand', p0=Vv(4.2, -1.2), yaw=60), Mir=dict(kind='stand', p0=Vv(.0, -4.6), yaw=120),
                                                      Michael=dict(kind='stand', p0=Vv(-1.6, -5.4), yaw=150))))
    # Mr. M walks in, hush, shoulder-check
    smash = B['SMASH']; l7 = ROWS['L07']
    calm = dict(KC=dict(kind='stand', p0=Vv(4.2, -1.2), yaw=80), Mir=dict(kind='stand', p0=Vv(.0, -4.6), yaw=130),
                Michael=dict(kind='stand', p0=Vv(-1.6, -5.4), yaw=160))
    # story fix 2026-12-11: the Golem turns to face Mr. M as he walks in (two heavy steps), so the shoulder-check is face to face
    mid = at('L07', .5)
    S.append((at('L07'), mid, 'vault', dict(calm, MrM=dict(kind='walk', p0=Vv(5.4, -3.4), p1=Vv(2.0, -2.8)),
                                             Golem=dict(kind='stand', p0=Vv(-4.4, -1.2), yaw=-60, pose=dict(ArmR=(-140, -25, 0))),
                                             Wayne=dict(kind='sprint', p0=Vv(2.2, -4.6), p1=Vv(3.4, -6.4)))))
    S.append((mid, l7['f1'], 'vault', dict(calm, MrM=dict(kind='walk', p0=Vv(2.0, -2.8), p1=Vv(-1.4, -2.2)),
                                            Golem=dict(kind='stomp', p0=Vv(-4.4, -1.2), p1=Vv(-4.3, -1.3), yaw=-60, yaw1=80, ay=10, pose=dict(ArmR=(-120, -25, 0), ArmL=(-100, 25, 0))),
                                            Wayne=dict(kind='stand', p0=Vv(3.4, -6.4), yaw=170))))
    S.append((l7['f1'], smash, 'vault', dict(calm, MrM=dict(kind='run', p0=Vv(-1.4, -2.2), p1=Vv(-2.75, -1.75), yaw=-110),
                                              Golem=dict(kind='stand', p0=Vv(-4.3, -1.3), yaw=80, pose=dict(ArmR=(-140, -25, 0), ArmL=(-120, 25, 0))),
                                              Wayne=dict(kind='stand', p0=Vv(3.4, -6.4), yaw=170))))
    S.append((smash, nxt('L07'), 'vault', dict(calm, MrM=dict(kind='stand', p0=Vv(-2.75, -1.75), yaw=-110, pose=dict(ArmL=(-40, 30, 0))),
                                                Golem=dict(kind='stagger', p0=Vv(-4.3, -1.3), p1=Vv(-5.3, -.8), yaw=80, yaw1=40),
                                                Wayne=dict(kind='stand', p0=Vv(3.4, -6.4), yaw=170))))
    down = dict(kind='crouch', p0=Vv(-5.3, -.8), yaw=40)  # knocked to its knees, still facing Mr. M
    S.append((at('L07b'), nxt('L07b'), 'vault', dict(calm, Golem=down, MrM=dict(kind='stand', p0=Vv(-2.75, -1.75), yaw=-110, pose=dict(ArmL=(-40, 30, 0))),
                                                      Wayne=dict(kind='stand', p0=Vv(3.4, -6.4), yaw=170))))  # "SYSTEM... OFFLINE." visor dies
    S.append((at('L08'), nxt('L08'), 'vault', dict(Golem=down, MrM=dict(kind='stand', p0=Vv(-2.75, -1.75), yaw=-150),
                                                    Michael=dict(kind='stand', p0=Vv(-1.0, -4.4), yaw=150, pose=dict(ArmL=(-130, 30, 0))),
                                                    Mir=dict(kind='stand', p0=Vv(.6, -3.6), yaw=130), KC=dict(kind='walk', p0=Vv(4.2, -1.2), p1=Vv(4.5, 1.2)),
                                                    Wayne=dict(kind='walk', p0=Vv(3.4, -6.4), p1=Vv(2.4, -5.0)))))
    S.append((at('L08b'), nxt('L08b'), 'vault', dict(Mir=dict(kind='stand', p0=Vv(3.2, -.2), yaw=150, pose=dict(ArmR=(-100, -10, 0))),
                                                      KC=dict(kind='stand', p0=Vv(4.5, 1.2), yaw=180),
                                                      Michael=dict(kind='stand', p0=Vv(5.9, .7), yaw=-150))))
    go = at('L08c', .45)
    S.append((at('L08c'), go, 'vault', dict(KC=dict(kind='crouch', p0=Vv(4.5, 1.2), yaw=180), Mir=dict(kind='stand', p0=Vv(3.2, -.2), yaw=150),
                                             Michael=dict(kind='stand', p0=Vv(5.9, .7), yaw=-150))))
    s_end, reach, lift = at('L08c', .70), at('L08c', .76), at('L08c', .82)  # story fix 2026-12-11: a visible pickup, not a prop pop
    watch = dict(Mir=dict(kind='lookup', p0=Vv(3.2, -.2), yaw=160), Michael=dict(kind='lookup', p0=Vv(5.9, .7), yaw=-160))
    S.append((go, s_end, 'vault', dict(watch, KC=dict(kind='sitslide', p0=Vv(4.5, 1.2), p1=Vv(4.5, 3.0), yaw=180, ground=.1, pose=dict(ArmR=(35, -25, 0), ArmL=(35, 25, 0))))))
    S.append((s_end, reach, 'vault', dict(watch, KC=dict(kind='walk', p0=Vv(4.5, 3.0), p1=Vv(4.5, 3.1), yaw=180, pose=dict(ArmR=(-120, -8, 0), ArmL=(-115, 8, 0))))))  # up and one step to the pedestal
    S.append((reach, lift, 'vault', dict(watch, KC=dict(kind='stand', p0=Vv(4.5, 3.1), yaw=180, pose=dict(ArmR=(-125, -8, 0), ArmL=(-120, 8, 0))))))  # both hands on it
    S.append((lift, nxt('L08d'), 'vault', dict(Mir=dict(kind='lookup', p0=Vv(3.2, -.2), yaw=160, pose=dict(ArmR=(-160, -20, 0), ArmL=(-160, 20, 0))),
                                               Michael=dict(kind='lookup', p0=Vv(5.9, .7), yaw=-160, pose=dict(ArmL=(-165, 20, 0))),
                                               KC=dict(kind='stand', p0=Vv(4.5, 3.1), yaw=180, pose=dict(ArmR=(-168, -12, 0), ArmL=(-100, 30, 0))))))  # trophy overhead, squad cheers
    # boardroom delivery
    room = dict(Mir=dict(kind='stand', p0=Bb(1.2, -.9), yaw=-170), Michael=dict(kind='stand', p0=Bb(2.6, -1.0), yaw=-160),
                Wayne=dict(kind='stand', p0=Bb(-2.6, -.8), yaw=160), MrM=dict(kind='stand', p0=Bb(-1.8, -2.0), yaw=175))
    S.append((at('L09a'), nxt('L09a'), 'boardroom', dict(room, KC=dict(kind='walk', p0=Bb(-.5, -1.4), p1=Bb(-.5, .2), yaw=180, pose=dict(ArmR=(-75, -5, 0))),
                                                          Dean=dict(kind='stand', p0=Bb(.4, 2.85), yaw=10))))
    S.append((at('L09b'), nxt('L09b'), 'boardroom', dict(room, KC=dict(kind='stand', p0=Bb(-.5, .2), yaw=170),
                                                          Dean=dict(kind='stand', p0=Bb(.4, 2.85), yaw=0, pose=dict(ArmR=(-80, -5, 0), ArmL=(-165, 15, 0))))))
    fin = dict(MrM=dict(kind='stand', p0=O(-.8, 1.4), yaw=-20, pose=dict(ArmL=(-60, 25, 0))), KC=dict(kind='stand', p0=O(.4, .2), yaw=-40),
               Mir=dict(kind='stand', p0=O(2.05, .75), yaw=-60), Michael=dict(kind='stand', p0=O(2.9, -.2), yaw=-60), Wayne=dict(kind='stand', p0=O(-.95, -1.3), yaw=-100))
    S.append((at('L10a'), nxt('L10a'), 'office', fin))
    S.append((at('L10b'), end0, 'office', dict(MrM=dict(kind='lookup', p0=O(-.8, 1.4), yaw=170), KC=dict(kind='stand', p0=O(.4, .2), yaw=-190),
                                               Mir=dict(kind='lookup', p0=O(2.05, .75), yaw=-185), Michael=dict(kind='stand', p0=O(2.9, -.2), yaw=-20, pose=dict(ArmR=(-120, -20, 0))),
                                               Wayne=dict(kind='lookup', p0=O(-.95, -1.3), yaw=170),
                                               Golem=dict(kind='stand', p0=O(3.9, 5.4), yaw=0, pose=dict(ArmR=(-172, -25, 0))))))
    return S


SHOTS = {
    'L01': [(WIDE, 'Golem', None), (ECU, 'MrM', None), (WIDE, 'KC', None), (TRACK, 'Golem', None)],
    'L02': [(WIDE, 'Dean', None), (ECU, 'Dean', None), (OTS, 'Dean', 'MrM'), (WIDE, 'Dean', None)],
    'L03': [(ECU, 'MrM', None), (TRACK, 'MrM', None), (ECU, 'MrM', None)],
    'L04a': [(TRACK, 'KC', None)], 'L04b': [(ECU, 'Wayne', None), (TRACK, 'Wayne', None), (OTS, 'Wayne', 'KC')],
    # action lines open WIDE on the threat (Golem + kids, whole bodies); L05 no longer ends WIDE so L06's opener isn't flipped
    # story fix 2026-12-11 (Kendal: 'I don't see them finding the vault'): door + Mir's whisk, Mir's brag, then the door bursting open on the gold
    'L05': [(WIDE, 'Mir', None, dict(fixed=((VX - 4.9, 2.0, 3.0), (VX - 4.0, 5.4, .4), 20))), (ECU, 'Mir', None),
            (TRACK, 'Mir', None, dict(fixed=((VX - 4.6, 0.0, 3.8), (VX - 4.0, 5.4, .9), 24)))],
    # round 3: L06b 2 (the duck) = low-angle WIDE on the Golem that sees the ducking kids + the backhand over their heads; the
    # styles around it are re-ordered so no two consecutive shots share a preset (Coverage rule)
    # Golem intro (Kendal 2026-12-11): Michael spots it, then a low hero lens frames the dormant Golem in the vault door as its visor
    # ignites; L06 a low side lens as it stomps out under the SUB-LEVEL VAULT sign, then the wide slam
    'L05b': [(ECU, 'Michael', None), (WIDE, 'Golem', None, dict(fixed=((VX - 4.6, 3.5, .45), (VX - 4.0, 7.0, 1.1), 18)))],
    'L06': [(TRACK, 'Golem', None, dict(fixed=((VX - 1.2, 2.6, .5), (VX - 4.0, 5.2, 1.3), 20))), (WIDE, 'Golem', None)], 'L06b': [(ECU, 'Golem', None, dict(fixed=((VX - 4.6, -1.3, 3.4), (VX - 3.9, 3.4, 1.2), 24))), (WIDE, 'Golem', None, dict(fixed=((VX - 5.0, -4.4, 3.6), (VX - 4.4, 1.6, 1.94), 20)))],  # v4: staged low-angle lenses: forehand near-miss, then the duck + backhand over the kids  # v4: no OTS shoulder clutter; duck shot tighter, 3/4 side so the backhand over the kids reads
    'L06c': [(TRACK, 'KC', None, dict(fixed=((VX + 6.4, -2.8, 1.1), (VX + 1.22, -.42, 1.0)))), (WIDE, 'Golem', None, dict(fixed=((VX + 1.5, -9.6, 4.6), (VX - 3.2, 1.0, .9), 24)))], 'L06d': [(TRACK, 'Golem', None), (ECU, 'Wayne', None)],
    # story fix 2026-12-11 (Kendal: 'what happened to Cam in that fight'): Mr. M walks at the Golem, his line, then the shoulder-check in one
    # frame with both bodies (the smash used to land inside his ECU), then the Golem crumpled + visor dark with Mr. M over it
    'L07': [(WIDE, 'MrM', None, dict(fixed=((VX - 2.6, -1.0, 2.0), (VX + 3.5, -3.3, 1.4), 22))), (ECU, 'MrM', None),
            (TRACK, 'Golem', None, dict(fixed=((VX - .2, -4.6, 2.4), (VX - 3.8, -1.3, 1.5), 20)))],  # Golem now faces Mr. M as he charges in
    'L07b': [(ECU, 'Golem', None, dict(fixed=((VX - 2.6, -3.6, 1.5), (VX - 4.84, -1.33, 1.1), 24)))],  # kneeling, its visor dying
    'L08': [(WIDE, 'Golem', None, dict(fixed=((VX - 2.8, -5.2, 2.6), (VX - 4.2, -1.2, .9), 24))), (ECU, 'Michael', None)],  # Mr. M standing over the dark Golem
    # story fix: the reward on screen - trophy big in the foreground behind the lit laser grid, KC slides under it to the pedestal
    'L08b': [(TRACK, 'Mir', None), (WIDE, 'Mir', None, dict(fixed=((VX + 5.4, 5.5, 1.3), (VX + 3.8, 1.0, 1.6), 20)))],  # beside the pedestal at trophy height: the reward big, grid + kids beyond
    'L08c': [(ECU, 'KC', None), (WIDE, 'KC', None, dict(fixed=((VX + 2.6, 5.4, 2.4), (VX + 5.3, 2.4, .6), 22))),  # the slide under the bars (high, left of the pedestal)
             (TRACK, 'Mir', None, dict(fixed=((VX + 6.6, 5.4, 1.2), (VX + 4.14, 2.25, 1.6), 18)))],  # KC hoists the trophy, Mir + Michael cheer (KC's face passes behind the cup as he reaches, so Mir is the framed face)
    'L08d': [(ECU, 'Mir', None)],
    'L09a': [(TRACK, 'KC', None, dict(fixed=((BX - 2.0, 1.8, 1.6), (BX - .5, -.6, 1.2), 24))), (WIDE, 'Dean', None)], 'L09b': [(TRACK, 'Dean', None), (OTS, 'Dean', 'KC'), (TRACK, 'Dean', None)],
    'L10a': [(TRACK, 'MrM', None), (ECU, 'MrM', None), (TRACK, 'MrM', None, dict(prefer=[30, -30, 45, -45, 15]))],  # retime moved an extra's arm into the old WIDE
    'L10b': [(ECU, 'Michael', None), (WIDE, 'Golem', None, dict(fixed=((OX+3.0, 1.8, 1.0), (OX+3.9, 5.4, 1.9), 24)))],  # 2026-12-12: auto ECU on the Golem was a chest slab; low lens through the window
}
HUD = [('B0_HOOK', 'VAULT GOLEM\n100%'), ('B1_STAKES', 'FIRED AT\n5:00 PM'), ('B3_VAULT', 'VAULT LOCKS\n3'), ('GOLEM_WAKE', 'VAULT GOLEM\nONLINE'),
       ('SMASH', 'VAULT GOLEM\n0%'), ('B7_DELIVER', 'TROPHY\n1984')]
SETS = {'office': dict(kind='interior', area=(OX - 5.5, OX + 5.5, -4, 3.0, 0)),
        'boardroom': dict(kind='interior', area=(BX - 5.5, BX + 5.5, -3.5, 3.0, 0))}


def effects(cast, c):
    gold = emit_mat('Spark gold', rig.srgb('FFD34D'), 8); laser = emit_mat('Laser red', rig.srgb('FF2D2D'), 10)
    white = emit_mat('Zap white', rig.srgb('E8F6FF'), 12)
    beacon = empty('Alarm beacon spin', c, (VX - 1.0, 5.6, 4.0))
    cyl('Alarm beacon base', c, .18, .2, (VX - 1.0, 5.75, 4.0), color('Beacon base', '333333'), axis='Y')
    for k in range(2):
        o = box('Alarm beam', c, (1.4, .05, .12), (0, 0, 0), laser, beacon, rot=(0, 0, k * math.pi / 2)); o['noclip'] = True
    for f in range(1, END, 3):
        A.key(beacon, 'rotation_euler', f, (0, math.radians(f * 12), 0), 'LINEAR')
    bars = []
    for z in (1.55, 1.75, 1.95, 2.15):
        o = box('Laser bar', c, (2.8, .06, .06), (VX + 4.5, 2.4, z), laser); o['noclip'] = True; bars.append(o)
    b0 = at('L08b'); on = [(b0, b0 + 40), (b0 + 45, b0 + 85), (b0 + 90, at('L08c', 1))]  # story fix: lit from Mir's laser-grid line (blink = reset), steady through the slide
    for o in bars: V.show_window(o, on, END)
    zap = B['IMPACT_ZAP']
    for i in range(24):
        o = sphere('Zap spark', c, .05, (0, 0, 0), white, segs=6); o['noclip'] = True; rnd = random.Random(i)
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, -.2), rnd.uniform(-.5, 1))).normalized() * rnd.uniform(.6, 1.6)
        org = Vector((VX - 4.0, 5.3, 1.4))
        A.key(o, 'location', zap, org, 'LINEAR'); A.key(o, 'location', zap + 12, org + d, 'LINEAR')
        V.show_window(o, [(zap, zap + 13)], END)
    smash = B['SMASH']
    ring = empty('Impact ring', c, (VX - 3.6, -1.4, 1.8))
    for i in range(20):
        a = i * math.tau / 20; o = sphere('Impact spark', c, .07, (math.cos(a), 0, math.sin(a)), gold, ring, segs=6); o['noclip'] = True
    for f, s in ((smash, .2), (smash + 6, 2.2), (smash + 14, 3.2)): A.key(ring, 'scale', f, (s, s, s), 'LINEAR')
    V.show_window(ring, [(smash, smash + 15)], END)
    for i in range(30):
        o = sphere('Dust burst', c, .1, (0, 0, 0), color('Dust beige', 'D8C3A5'), segs=6); o['noclip'] = True; rnd = random.Random(100 + i)
        d = Vector((rnd.uniform(-1, .3), rnd.uniform(-1, 1), rnd.uniform(.2, 1.4))).normalized() * rnd.uniform(1, 2.4)
        org = Vector((VX - 5.4, -.7, .5))
        for k in range(0, 21, 4):
            u = k / 20; A.key(o, 'location', smash + 2 + k, org + d * u + Vector((0, 0, -1.2 * u * u)), 'LINEAR')
        V.show_window(o, [(smash + 2, smash + 23)], END)
    slam = B['IMPACT_SLAM']
    for i in range(16):
        a = i * math.tau / 16; o = sphere('Slam shock', c, .08, (0, 0, 0), gold, segs=6); o['noclip'] = True
        org = Vector((VX - 4.0, 3.2, .15))
        A.key(o, 'location', slam, org, 'LINEAR'); A.key(o, 'location', slam + 12, org + Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, 0)), 'LINEAR')
        V.show_window(o, [(slam, slam + 13)], END)
    return beacon


TRO = 2.2  # trophy prop scale (story fix 2026-12-11)


def visor_power():
    """Story fix 2026-12-11: the Golem's red visor flickers out after Mr. M's shoulder-check (it is beaten) and relights for the L10b twist."""
    sock = bpy.data.materials['Golem visor red'].node_tree.nodes['Emission'].inputs['Strength']; sm = B['SMASH']; wk = B['GOLEM_WAKE']; o7 = at('L07b')
    keys = [(1, 4), (nxt('L01'), 0), (wk, 2.5), (wk + 2, 0), (wk + 4, 5), (wk + 7, 4),  # intro: dormant, then the eyes ignite
            (sm + 1, 4), (sm + 3, .3), (sm + 6, 4),  # jolt on the shoulder-check
            (o7 + 3, 1.5), (o7 + 7, 4), (o7 + 11, .6), (o7 + 15, 3), (o7 + 19, .4), (o7 + 24, 2), (o7 + 29, .5), (o7 + 33, .15), (o7 + 37, 0),  # SYSTEM... OFFLINE.
            (at('L10b') - 1, 0), (at('L10b'), 4)]
    for f, v in keys: sock.default_value = v; sock.keyframe_insert('default_value', frame=f)
    glow = bpy.data.objects.new('Golem eye glow', bpy.data.lights.new('Golem eye glow', 'POINT')); bpy.context.scene.collection.objects.link(glow)
    glow.data.color = (1, .12, .1); glow.data.shadow_soft_size = .15; glow.parent = bpy.data.objects['Golem_Head']; glow.location = (0, -.55, .26)
    for f, v in keys: glow.data.energy = v * 30; glow.data.keyframe_insert('energy', frame=f)
    for fc in A.fcurves(glow.data):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    for fc in A.fcurves(bpy.data.materials['Golem visor red'].node_tree):  # Blender 5 slotted actions
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'


def main():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene; V.render_settings(scene, END)
    V.sky(scene, '2F80ED', '9AD0FF', .75)  # was 1.0: flat ambient washed the sets out (EP12 uses .55)
    vault_set(); office_set(); boardroom_set(); richer_sets()
    cast = new_cast(); mains = [n for n in cast if n not in EXTRAS]
    c = coll('EP35 props and effects')
    mug = V.handprop(cast['MrM'], 'L', 'Mr M blank mug', 'mug')
    slip = V.handprop(cast['Dean'], 'R', 'Dean pink slip', 'slip')
    whisk = V.handprop(cast['Mir'], 'R', 'Mir vault cracker', 'whisk')
    V.handprop(cast['Wayne'], 'L', 'Wayne trail mix', 'trailmix')
    kc_tro = V.handprop(cast['KC'], 'R', 'KC carries trophy', 'trophy')
    dean_tro = V.handprop(cast['Dean'], 'L', 'Dean hugs trophy', 'trophy')
    ped = empty('Pedestal trophy', c, (VX + 4.5, 4.4, 1.47)); tro_c = coll('EP35 placed trophies')
    for o in V.handprop(cast['KC'], 'L', 'Pedestal trophy prop', 'trophy', tro_c).children_recursive: pass
    pt = bpy.data.objects['Pedestal trophy prop']; pt.parent = ped; pt.location = (0, 0, 0)
    for o in pt.children_recursive: o['actor'] = ''; o['noclip'] = True
    tab = empty('Table trophy', c, (BX - .4, 1.25, 1.23))
    tt = V.handprop(cast['KC'], 'L', 'Table trophy prop', 'trophy', tro_c); tt.parent = tab; tt.location = (0, 0, 0)
    for o in tt.children_recursive: o['actor'] = ''; o['noclip'] = True
    for o in (kc_tro, dean_tro, pt, tt): o.scale = (TRO, TRO, TRO)  # story fix: the 0.3 m trophy was unreadable; 2.2x so the reward reads
    grab = at('L08c', .80); place = at('L09a', .75); take = at('L09b', .12)
    V.show_window(pt, [(1, grab), (END - 3, END + 1)], END)
    V.show_window(kc_tro, [(grab, place)], END)
    V.show_window(tt, [(place, take)], END)
    V.show_window(dean_tro, [(take, nxt('L09b'))], END)
    V.show_window(slip, [(at('L02'), B['IMPACT_SLIP'])], END)
    V.show_window(whisk, [(1, END + 1)], END)
    segs = blocking(cast)
    perf = V.Perf(scene, fluid=True)  # Kendal: more fluid animation
    perf.panic = PANIC_WIN = [(at('L06'), nxt('L06d'))]  # round 3: scared acting / gestures / faces through the Golem attack
    windows = {n: [] for n in mains}
    for a, b, sid, moves in segs:
        line = next((r for r in P['lines'] if r['f0'] <= a < max(r['f1'], nxt(r['id']))), None)
        spk = WHO.get(line['speaker'], line['speaker']) if line else None
        perf.focus_name = 'Golem' if 'Golem' in moves and any(x <= a < y for x, y in PANIC_WIN) else spk  # heads turn to threat/speaker
        perf.focus = Vector(moves[perf.focus_name]['p0']) if perf.focus_name in moves else None
        for n, mv in moves.items():
            perf.run(cast[n], a, b, mv, speaking=(n == spk and not line['vo']), seed=sum(map(ord, n)) + a)
            windows[n].append((a, b))
    V.secondary({n: cast[n] for n in mains}, END)  # KC's chain swings as a pendulum
    for n in mains:
        V.visibility(cast[n], windows[n] + ([(END - 3, END + 1)] if n in ('KC', 'Mir', 'Michael', 'MrM', 'Golem') else []), END)
    # story fix 2026-12-11: V.visibility re-keys every child of an actor, so KC's carried trophy (and Dean's) showed in their hands all
    # episode (a stray trophy beside KC before the pickup). Re-key them to their own windows: the L01 hook + loop tail, the pickup to the
    # boardroom table; Dean only once he takes it.
    for o, w in ((kc_tro, [(1, nxt('L01')), (grab, place), (END - 3, END + 1)]), (dean_tro, [(take, nxt('L09b'))])):
        for x in [o, *o.children_recursive]:
            if x.animation_data: x.animation_data_clear()
        V.show_window(o, w, END)
    beacon = effects(cast, c)
    visor_power()
    for n in EXTRAS: V.visibility(cast[n], [(END + 5, END + 6)], END)
    H = V.sample_heads(scene, {n: cast[n] for n in mains}, END)
    shots = V.Shots(scene, cast, H, shakes=[(B['IMPACT_SLIP'], .03), (B['IMPACT_ZAP'], .04), (B['IMPACT_SLAM'], .06), (B['IMPACT_SWING'], .05),
                                             (B['SMASH'], .08), (B['IMPACT_SLIDE'], .04), (8, .04)])
    shots.kscale = 1.6  # Kendal: smoother, eased camera tracking (wider subject-track smoothing window)
    seg_set = lambda f: next(s for a, b, s, m in segs if a <= f < b)
    def inwin(n, f0, f1):  # contiguous performance windows count as one (a shot may straddle two segments)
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
            if opt.get('fixed') and shots.cov.shots and shots.cov.shots[-1]['style'] == st:  # story fix: a hand-placed lens takes whichever label
                st = TRACK if st == WIDE else WIDE  # the previous auto shot did not use (Coverage rule); v5 lenses never hit this
            if not inwin(subj, f0, f1):
                subj = next((m for m in ('KC', 'Mir', 'Michael', 'Wayne', 'MrM', 'Dean', 'Golem') if inwin(m, f0, f1)), None)
                if subj is None:
                    subj = next(m for m in ('KC', 'Mir', 'Michael', 'Golem', 'MrM') if any(x <= f0 + 1 < y for x, y in windows[m]))
            shots.add(f0, f1, st, subj, row['id'] + ' ' + str(k + 1), listener=lis if lis and inwin(lis, f0, f1) else None,
                      set_id=seg_set(f0), stunt=row['id'] in ('L06', 'L06b', 'L06c', 'L06d', 'L07', 'L08c'),
                      prefer=opt.get('prefer', [0, 15, -15, 30, -30, 45, -45] if row['id'] == 'L08c' else None), dist=opt.get('dist'), fixed=opt.get('fixed'))
    cov = shots.cov
    BACKHAND = at('L06b') + 48  # the Golem's backhand over the ducking kids (L06b; was 1049 before the story-fix retime)
    V.camera_fx(scene, cov, END, panic=('L06b', 'L06c', 'L06d'), extra_shakes=[(BACKHAND, .07)], footfalls=perf.footfalls)
    V.loop_to_opening(scene, cov, {n: cast[n] for n in mains}, END, keep_objects=[beacon])
    V.IMPACTS[:] = [B[k] for k in ('IMPACT_ZAP', 'IMPACT_SLAM', 'IMPACT_SWING', 'SMASH', 'IMPACT_SLIDE') if k in B] + [BACKHAND]
    rep = V.place_extras(scene, cov.shots, cast, {n: cast[n] for n in EXTRAS}, SETS, H, END, None)
    V.hitstop(cast, [B['IMPACT_SLAM'], B['IMPACT_SWING'], BACKHAND, B['SMASH']], 3)
    V.squash(cast, perf)
    V.action_fx(scene, coll('EP35 action FX'), cast, perf, END, heavy=('Golem',))
    V.fx_finalize(scene, cov, cast, END)
    V.hud(scene, coll('EP35 stakes HUD'), cov.shots, HUD, B, END, hold=45, plate=False)  # stakes card only ~2.5 s per change (Kendal: no title the whole time)
    faces = A.Faces({n: cast[n] for n in mains + list(EXTRAS)}, END)
    mood = {'L01': 5, 'L02': 0, 'L03': 1, 'L06': 5, 'L06b': 5, 'L06d': 5, 'L07': 6, 'L08': 5, 'L09b': 5, 'L10b': 5}
    faces.expr('Golem', 1, END, eyes=6, mouth=0)
    for row in P['lines']:
        who = WHO.get(row['speaker'], row['speaker'])
        e = mood.get(row['id'], 0)
        for n in ('KC', 'Mir', 'Michael', 'Wayne'): faces.expr(n, row['f0'], nxt(row['id']), eyes=e, mouth=5 if e == 5 else 0)
        if row['id'] == 'L03': faces.expr('MrM', row['f0'], nxt(row['id']), eyes=6)
        if row['id'] in ('L10a',): faces.expr('MrM', row['f0'], nxt(row['id']), eyes=2)
        faces.expr(who, row['f0'], row['f1'], eyes=6 if who == 'Golem' else e)
        faces.lipsync(who, str(AUD / row['file']), row['start'])
    V.react_faces(faces, segs, mains, skip=('Gary', 'SantaFig', 'Golem', 'Hulk', 'Officer'))
    V.danger_faces(faces, segs, mains, skip=('Gary', 'SantaFig', 'Golem', 'Hulk', 'Officer'), panic=PANIC_WIN)
    faces.finalize()
    V.pop_light(scene, [(VX, 6.1, -3.0), (OX, 4.1, -3.0), (BX, 4.1, -3.0)])
    scene_audio(scene, P, AUD, 'EP35')
    from kc.sets_ep08 import smooth_materials
    smooth_materials()
    # brief6 "100x the environment": added LAST, after cameras/extras/faces/lights are final, so v5 cameras + motion can't change.
    from kc import env_ep35
    env_ep35.build(scene, cov.shots, END, str(REPORT / 'env_guard.txt'))
    for name, frame in B.items(): scene.timeline_markers.new(name, frame=frame)
    meta = dict(spectacle_objects=['Golem_Root', 'Alarm beacon spin'], exception_windows=[],
                sets=[dict(id='vault', kind='interior'), dict(id='office', kind='interior'), dict(id='boardroom', kind='interior')], vehicles=[], buildings=[])
    scene['qa_v21'] = json.dumps(meta)
    scene['episode'] = 'EP35'; scene['shots'] = json.dumps(cov.shots)
    scene.frame_set(1); scene.camera = bpy.data.objects[cov.shots[0]['camera']]
    bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'ep35.blend'))
    (REPORT / 'build.log').write_text(f'Built {END - 1} frames, {len(cov.shots)} shots; extras gaps {rep}', encoding='utf-8')


if __name__ == '__main__':
    try: main()
    except Exception:
        (REPORT / 'build.log').write_text(traceback.format_exc(), encoding='utf-8'); raise
