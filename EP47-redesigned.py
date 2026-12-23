"""EP47: Mir roasts everybody's New Year's resolutions.

Build from EP39's established lounge geometry and the EP47 locked dialogue timeline.
No stakes HUD (EP38+ direction). This is a production scene in progress: inspect
stills and run the unmodified checks before any full render or farm submission.
"""
import json
import math
import random
import sys
import traceback
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kc import anim as A, rig
from kc import v21_show as V
from kc.camera_ep12 import ECU, OTS, TRACK, WIDE
from kc.util import box, coll, cyl, empty, emit_mat, sphere
from kc.sets_ep04 import color, light
from kc.sets_ep06 import label
from kc.v21_show import FRONT, tag
from ep12 import scene_audio
from ep39 import lounge

ROOT = HERE.parents[1]
AUD = ROOT / 'Audio/EP47'
REPORT = HERE / 'renders/EP47'
REPORT.mkdir(parents=True, exist_ok=True)
P = json.loads((AUD / 'timeline.json').read_text())
# A single continuous performance supplies every Mir line. Keep the source
# timeline intact and redirect only this scene's packed takes and lip sync.
for _row in P['lines']:
    if _row['speaker'] == 'Mir':
        _take = AUD / 'unified/locked' / Path(_row['file']).name
        if _take.exists():
            _row['file'] = str(_take.relative_to(AUD))
END = P['end']
ROWS = {r['id']: r for r in P['lines']}
B = P['beats']
IDS = [r['id'] for r in P['lines']]
NAMES = ('KC', 'Mir', 'Wayne', 'Michael', 'Terry')
GIANT = ('L01', 'L01b', 'L06', 'L07', 'L07b', 'L07c', 'L08', 'L08b', 'L08c', 'L09', 'L09b', 'L10', 'L10b', 'L11')
ROAST = ('L07', 'L07b', 'L07c', 'L08', 'L08b', 'L08c', 'L09', 'L09b', 'L10', 'L10b', 'L11')
IMPACTS = [f for k, f in B.items() if k.startswith('IMPACT_')]


def at(lid, t=0):
    r = ROWS[lid]
    return r['f0'] + round((r['f1'] - r['f0']) * t)


def nxt(lid):
    i = IDS.index(lid)
    return P['lines'][i + 1]['f0'] if i + 1 < len(IDS) else END - 3


def face(p, q):
    return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) + 90


def stage():
    c = coll('EP47 New Year lounge')
    lounge(c)
    # Repaint the inherited checker and remove unmistakably Christmas props.
    cream = color('EP47 cream tile', 'FFE5C3')
    pink = color('EP47 pink tile', 'D65785')
    coral = color('EP47 coral wall', 'D7675F')
    teal = color('EP47 teal wall', '0D6574')
    for o in list(bpy.data.objects):
        if o.name.startswith(('Stocking', 'Gift ', 'Present', 'Gold box', 'Chute ', 'Steel column', 'Column foot', 'Column stripe', 'Tree ', 'Pine ', 'Lounge sign', 'Ceiling ornament', 'Ornament string', 'Lounge outside snow')):
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        if o.name.startswith('Lounge floor tile') and o.type == 'MESH':
            o.data.materials.clear(); o.data.materials.append(pink)
        elif o.name == 'lounge floor' and o.type == 'MESH':
            o.data.materials.clear(); o.data.materials.append(cream)
        elif o.name.startswith('lounge side wall') and o.type == 'MESH':
            o.data.materials.clear(); o.data.materials.append(coral)
        elif o.name.startswith('lounge back wall') and o.type == 'MESH':
            o.data.materials.clear(); o.data.materials.append(teal)
        if o.type == 'FONT' and 'MERRY CHRISTMAS' in o.data.body:
            o.data.body = 'HAPPY NEW YEAR MILLER HALL'
        elif o.type == 'FONT' and o.data.body == 'COOKIES':
            o.data.body = 'CAMPUS'
    party = coll('EP47 party dressing')
    gold = color('EP47 party gold', 'FFD23F')
    purple = color('EP47 party purple', 'A752DE')
    midnight = color('EP47 midnight blue', '18234E')
    aqua = color('EP47 aqua', '38DAD5')
    pearl = color('EP47 pearl', 'FFF3DE')
    # Architectural party frontage: a readable year and a countdown focal
    # point behind the cast, with depth and warm/cool material contrast.
    tag(box('Countdown fascia', party, (4.1, .16, 1.12), (-.15, 5.67, 2.74), midnight),
        'lounge', 'wall_detail', 'countdown-fascia')
    tag(box('Countdown inset', party, (3.76, .04, .82), (-.15, 5.565, 2.74),
            emit_mat('Countdown inset glow', rig.srgb('242B65'), .55)),
        'lounge', 'wall_detail', 'countdown-inset')
    tag(label(party, 'Countdown headline', 'MIDNIGHT  2027', (-.16, 5.53, 2.86), .29,
              emit_mat('Countdown lettering', rig.srgb('FFE69A'), 1.35), rotation=FRONT),
        'lounge', 'wall_detail', 'countdown-headline')
    tag(label(party, 'Countdown subtitle', 'NEW YEAR  NEW RULES', (-.18, 5.52, 2.49), .16,
              pearl, rotation=FRONT), 'lounge', 'wall_detail', 'countdown-subtitle')
    for side in (-1, 1):
        x = side * 2.43 - .15
        for j in range(5):
            z = 2.18 + j * .28
            bar = box('Countdown equalizer', party, (.09, .07, .08 + .06 * (j % 3)),
                      (x, 5.55, z), aqua if j % 2 else gold)
            bar['noclip'] = True
            tag(bar, 'lounge', 'wall_detail', 'countdown-equalizer')
    # The new outside view reads as a campus after dark rather than a snowy
    # Christmas street. Dark glass, glowing dorm windows and tiny stars sit
    # behind the two existing window frames.
    for wi, wx in enumerate((-4.0, 3.0)):
        pane = box('New Year night window', party, (2.64, .035, 2.29),
                   (wx, 6.07, 2.29), midnight)
        pane['noclip'] = True
        tag(pane, 'lounge', 'wall_detail', f'night-window-{wi}')
        for j in range(9):
            sx = wx - 1.15 + .28 * j
            sz = 1.35 + .31 * ((j * 7 + wi * 3) % 7)
            star = sphere('Night skyline light', party, .025 + .012 * (j % 3),
                          (sx, 6.044, sz), gold if j % 3 else aqua, segs=6)
            star['noclip'] = True
    # A gold mesh party ball adds a second ceiling silhouette and continuous
    # motion without crossing the actors' eyelines.
    ball = sphere('Midnight mirror ball', party, .32, (-.45, -.4, 4.34),
                  color('Mirror ball silver', 'BFE6F2', metal=.55, rough=.2), segs=16)
    ball['noclip'] = True
    for f, turn in ((1, 0), (END, 11.5 * math.pi)):
        A.key(ball, 'rotation_euler', f, (0, 0, turn), 'LINEAR')
    box('Mirror ball hanger', party, (.025, .025, .40), (-.45, -.4, 4.77), pearl)['noclip'] = True
    # A snack station makes the resolution jokes play in a lived-in dorm.
    for i, (x, y) in enumerate(((-5.75, 3.90), (5.50, 3.75))):
        stand = box('Party snack console', party, (1.45, .63, .72),
                    (x, y, .36), midnight)
        tag(stand, 'lounge', 'dressing', f'snack-console-{i}')
        tag(box('Party snack counter', party, (1.60, .77, .09),
                (x, y, .76), pearl), 'lounge', 'dressing', f'snack-counter-{i}')
        for j in range(3):
            cup = cyl('Party cup', party, .082, .19,
                      (x - .36 + j * .35, y, .90), aqua if j % 2 else purple, verts=10)
            cup['noclip'] = True
    # Wall streamers and balloon columns frame the vertical lenses.
    for side in (-1, 1):
        x = side * 6.15
        for j in range(8):
            z = 1.25 + j * .44
            orb = sphere('Party balloon column', party, .22, (x + .08 * (j % 2), 5.42, z),
                         (gold, aqua, purple)[j % 3], segs=12)
            orb['noclip'] = True
        for j in range(7):
            ribbon = box('Midnight streamer', party, (.045, .035, .50 + .08 * (j % 3)),
                         (side * (6.4 - j * .82), 5.71, 4.45), gold if j % 2 else purple)
            ribbon['noclip'] = True
    for k in range(30):
        x = -6.3 + (k % 10) * 1.36
        y = -5.7 + (k // 10) * 4.8
        o = sphere('New Year balloon', party, .18, (x, y, 4.25 + .13 * (k % 3)), gold if k % 2 else purple, segs=12)
        o['noclip'] = True
        base = Vector(o.location)
        drift = .10 if k % 2 else -.10
        for f, dx, dz in ((1, 0, 0), (B['B5_FIRE'], drift, .08),
                          (B['B10_QUESTION'], -drift, -.05), (END, 0, 0)):
            A.key(o, 'location', f, base + Vector((dx, 0, dz)), 'BEZIER')
    tag(label(party, 'New Year banner', 'HAPPY NEW YEAR', (-.4, 5.63, 3.72), .42,
              color('New Year banner gold', 'FFD23F'), rotation=FRONT), 'lounge', 'wall_detail', 'new-year-banner')
    tag(box('2027 resolution board', party, (1.65, .14, .95), (5.65, 5.73, 3.50),
            color('2027 board indigo', '1D265B')), 'lounge', 'wall_detail', 'resolution-board')
    tag(label(party, '2027 neon', '2027', (5.65, 5.60, 3.60), .58,
              emit_mat('2027 sign glow', rig.srgb('FFD23F'), 2.2), rotation=FRONT),
        'lounge', 'wall_detail', '2027-sign')
    trim_gold = emit_mat('EP47 warm LED trim', rig.srgb('FFD23F'), 1.8)
    trim_purple = emit_mat('EP47 violet LED trim', rig.srgb('B953E9'), 1.5)
    for rail_index, (z, mat) in enumerate(((4.72, trim_gold), (4.65, trim_purple))):
        led = box('New Year wall light rail', party, (13.6, .06, .035), (0, 5.75, z), mat)
        led['noclip'] = True
        tag(led, 'lounge', 'wall_detail', f'light-rail-{rail_index}')
    for edge_index, (x, y, sx, sy) in enumerate(((-1.2, -2.91, 6.6, .05), (-1.2, 1.31, 6.6, .05),
                                                (-4.41, -.8, .05, 4.3), (2.01, -.8, .05, 4.3))):
        led = box('Resolution rug LED edge', party, (sx, sy, .018), (x, y, .052), trim_purple)
        led['noclip'] = True
        tag(led, 'lounge', 'dressing', f'rug-light-edge-{edge_index}')
    rim = light(party, 'EP47 purple rim', (1.4, 4.8, 4.2), (0, 1.2, 1.5), 1350, 5, (.55, .22, 1))
    fill = light(party, 'EP47 gold party fill', (-5.2, -.8, 4.5), (-1.2, .1, 1.6), 850, 5,
                 (1, .69, .27))
    for lamp, powers in ((rim, (950, 950, 1700, 1350, 2200)),
                         (fill, (850, 850, 1050, 650, 1000))):
        for f, energy in zip((1, B['B5_FIRE'] - 1, B['B5_FIRE'] + 8,
                              B['B10_QUESTION'], END), powers):
            lamp.data.energy = energy
            lamp.data.keyframe_insert(data_path='energy', frame=f)
    return party


def cast_and_props(c):
    cast = V.build_cast(list(NAMES), {})
    gold = color('EP47 hat gold', 'FFD23F')
    purple = color('EP47 hat purple', 'A752DE')
    for i, n in enumerate(NAMES):
        V.mark_actor(cast[n], n)
        hat = cyl(n + ' party hat', c, .22, .43, (0, 0, .54), gold if i % 2 else purple,
                  cast[n]['Head'], r2=.02)
        hat['noclip'] = True
        tag(hat, 'lounge', 'dressing', n + '-party-hat')
    # The prop remains physically attached to Mir's hand through the giant shots.
    hand = cast['Mir'].hand('R')
    juice = empty('Mir grape juice root', c, (0, -.03, -.07), hand)
    cyl('Mir grape juice can', c, .07, .18, (0, 0, 0), purple, juice, verts=16)
    cyl('Mir grape juice rim', c, .073, .015, (0, 0, .10), gold, juice, verts=16)
    for o in [juice, *juice.children_recursive]: o['noclip'] = True
    wingmat = color('EP47 chicken wing', 'B86725')
    for side in ('L', 'R'):
        w = sphere('Wayne wing ' + side, c, .13, (0, -.05, -.06), wingmat,
                   cast['Wayne'].hand(side), scale=(1.3, .75, .65), segs=10)
        w['noclip'] = True
    paper = V.handprop(cast['KC'], 'R', 'KC waiver clipboard', 'book', c)
    for o in [paper, *paper.children_recursive]: o['noclip'] = True
    phone = empty('Terry trade phone', c, (0, -.04, -.08), cast['Terry'].hand('R'))
    box('Terry phone black', c, (.17, .04, .32), (0, 0, 0), color('Phone black', '1A1C20'), phone)
    box('Terry phone red chart', c, (.14, .01, .27), (0, -.025, .0), emit_mat('Trade chart red', rig.srgb('F35264'), 2), phone)
    for o in [phone, *phone.children_recursive]: o['noclip'] = True
    return cast


BASE = {'KC': (-1.7, -2.0), 'Mir': (.1, 2.05), 'Wayne': (-3.0, .2),
        'Michael': (2.45, .0), 'Terry': (3.75, 1.9)}


def positions(lid):
    p = dict(BASE)
    if lid in ('L01', 'L01b'):
        p.update(KC=(-.9, -2.8), Wayne=(-3.3, .55), Michael=(2.9, .45), Terry=(4.8, 1.1))
    elif lid in ('L07', 'L07b', 'L07c'):
        p['Wayne'] = (-3.85, -1.15)
    elif lid in ('L08', 'L08b', 'L08c'):
        p['Michael'] = (4.35, -.25)
        p['Wayne'] = (-3.85, -1.15)
    elif lid in ('L09', 'L09b'):
        p['Terry'] = (5.8, 2.3)
        p['Michael'] = (4.35, -.25)
        p['Wayne'] = (-3.85, -1.15)
    elif lid in ('L10', 'L10b', 'L11'):
        p.update(KC=(-3.1, -3.05), Wayne=(-3.85, -1.15), Michael=(4.35, -.25), Terry=(5.8, 2.3))
    elif lid in ('L11b', 'L12', 'L13'):
        p.update(KC=(-1.55, -.8), Mir=(.1, .8), Wayne=(-2.9, -.7), Michael=(2.2, -.5), Terry=(3.5, 1.1))
    return p


def blocking():
    segs = []
    for i, row in enumerate(P['lines']):
        lid = row['id']; a = 1 if i == 0 else row['f0']; b = nxt(lid)
        p = positions(lid)
        moves = {}
        for n in NAMES:
            x, y = p[n]
            yaw = face((x, y), (.1, 2.05)) if n != 'Mir' else 0
            if n == row['speaker'] and not row['vo']: yaw = 0
            if lid == 'L03b' and n == 'Michael': yaw = 0
            pose = {}
            if n == row['speaker'] and not row['vo']:
                pose['ArmR'] = (-52, -12, 0)
            if lid in ROAST and n != 'Mir':
                pose['ArmL'] = (-12, 10, 0) if n == row['speaker'] else (-45, 10, 0)
            moves[n] = dict(kind='stand', p0=(x, y, 0), yaw=yaw, pose=pose)
            if lid == 'L01' and n in ('Wayne', 'Michael', 'Terry'):
                moves[n]['z'] = {'Wayne': 1.1, 'Michael': 1.3, 'Terry': 1.15}[n]
                moves[n]['pose'] = dict(ArmL=(-125, 25, 0), ArmR=(-115, -30, 0),
                                        LegL=(-40, 0, 0), LegR=(30, 0, 0))
        if lid == 'L07':
            before = {n: dict(mv) for n, mv in moves.items()}
            before['Wayne'] = dict(kind='stand', p0=(-3.0, .2, 0), yaw=0)
            launch = {n: dict(mv) for n, mv in moves.items()}
            launch['Wayne'] = dict(kind='stagger', p0=(-3.0, .2, 0),
                                   p1=(-3.85, -1.15, 0), yaw=0)
            after = {n: dict(mv) for n, mv in moves.items()}
            after['Wayne'] = dict(kind='duck', p0=(-3.85, -1.15, 0),
                                  yaw=0, at=1, up=max(8, b - 784 - 8))
            segs.extend(((a, 748, 'lounge', before),
                         (748, 784, 'lounge', launch),
                         (784, b, 'lounge', after)))
            continue
        if lid == 'L01b':
            for n, dx in (('KC', -1.4), ('Wayne', -1.0), ('Michael', 1.2), ('Terry', 1.0)):
                x, y = p[n]
                moves[n] = dict(kind='stagger', p0=(x, y, 0), p1=(x + dx, y - 1.0, 0), yaw=0)
        elif lid == 'L07c':
            moves['Wayne'] = dict(kind='duck', p0=(-3.85, -1.15, 0), yaw=0, at=10, up=b-a-8)
        elif lid == 'L08':
            moves['Michael'] = dict(kind='stagger', p0=(2.45, 0, 0), p1=(4.35, -.25, 0), yaw=0)
        elif lid == 'L09':
            moves['Terry'] = dict(kind='stagger', p0=(3.75, 1.9, 0), p1=(5.8, 2.3, 0), yaw=0)
        elif lid == 'L10':
            moves['KC'] = dict(kind='sitslide', p0=(-1.7, -2.0, 0), p1=(-3.1, -3.05, 0), yaw=0)
        elif lid == 'L11':
            moves['KC'] = dict(kind='leap', p0=(-3.1, -3.05, 0), p1=(-.75, .45, 0), yaw=0, h=.7)
        elif lid == 'L13':
            moves['Mir'] = dict(kind='flinch', p0=(.1, .8, 0), yaw=0)
        segs.append((a, b, 'lounge', moves))
    return segs


def transform_story(cast):
    mir = cast['Mir']['Root']
    for f, s in ((1, 2.75), (at('L02') - 1, 2.75), (at('L02'), 1),
                 (B['B5_FIRE'] - 1, 1), (B['B5_FIRE'] + 15, 1.4), (at('L07'), 2.1),
                 (B['IMPACT_SHRINK'] - 1, 2.1), (B['IMPACT_SHRINK'] + 10, 1), (END, 1)):
        A.key(mir, 'scale', f, (s, s, s), 'LINEAR')
    # Michael's shirt is visibly orange before Mir changes it back.
    shirt = bpy.data.materials.get('Michael_Shirt')
    if shirt and shirt.use_nodes:
        bsdf = shirt.node_tree.nodes.get('Principled BSDF')
        if bsdf:
            socket = bsdf.inputs['Base Color']
            for f, h in ((1, '2F6B45'), (B['B3_SHIRT'], 'F47A28'),
                         (B['IMPACT_SHIRT'] - 1, 'F47A28'), (B['IMPACT_SHIRT'] + 10, '2F6B45')):
                socket.default_value = (*rig.srgb(h), 1)
                socket.keyframe_insert('default_value', frame=f)


def performance_accents(cast):
    """Layer deliberate speech gestures and reactions over the fluid base act.

    Each accent starts and finishes at zero so the next acting segment joins
    cleanly. The continuous per-frame curves avoid the old pose-to-pose snap.
    """
    accents = []
    for row in P['lines']:
        if row['speaker'] != 'Mir' or row['vo']:
            continue
        a, b = row['f0'], row['f1']
        if b - a < 18:
            continue
        accents.append(('Mir', a + round((b-a)*.30), 16, 24, -10))
        if b - a > 42:
            accents.append(('Mir', a + round((b-a)*.70), 15, -19, 7))
    for name, beat, span, arm, head in accents:
        actor = cast[name]
        for part, axis, amount in (('ArmL', 0, arm), ('Head', 2, head),
                                   ('Torso', 2, -head * .48)):
            obj = actor[part]
            original = [(f, Vector(A.cur(obj, 'rotation_euler', f)))
                        for f in range(beat-span, beat+span+1)]
            for f, rot in original:
                u = (f - beat + span) / (2 * span)
                w = math.sin(math.pi * u) ** 2
                rot[axis] += math.radians(amount) * w
                A.key(obj, 'rotation_euler', f, rot, 'BEZIER')


def stunt_keys(cast):
    """Add a visible flight/recoil arc over the spoken impact beats."""
    hits = (
        ('Wayne', B['IMPACT_COUCH1'], .55, -.16, -35),
        ('Wayne', B['IMPACT_COUCH2'], .38, -.18, 45),
        ('Michael', B['IMPACT_SHIRT'], .6, .38, 32),
        ('Terry', B['IMPACT_TERRY'], .75, .4, -42),
        ('KC', B['IMPACT_WINDOWS'], .32, -.27, -27),
    )
    for name, impact, rise, side, tilt in hits:
        root = cast[name]['Root']
        a, b = impact - 17, impact + 22
        original = [(f, Vector(A.cur(root, 'location', f)),
                     Vector(A.cur(root, 'rotation_euler', f))) for f in range(a, b + 1)]
        for f, loc, rot in original:
            u = (f - a) / (b - a)
            arc = math.sin(math.pi * u)
            loc.x += side * arc
            loc.z += rise * arc
            rot.y += math.radians(tilt) * arc
            A.key(root, 'location', f, loc, 'LINEAR')
            A.key(root, 'rotation_euler', f, rot, 'LINEAR')
    # At the end of the juice grab KC's hair grazed Mir's extended arm for
    # three frames. Keep KC to the left of that arm until the confession cut.
    kc = cast['KC']['Root']
    for f in range(1725, 1733):
        loc = Vector(A.cur(kc, 'location', f))
        loc.x -= .5 * min(1., (f - 1725) / 4.)
        A.key(kc, 'location', f, loc, 'LINEAR')
    # The phone-call button needs a visible collapse, not an upright flinch.
    mir = cast['Mir']['Root']
    original = [(f, Vector(A.cur(mir, 'location', f)),
                 Vector(A.cur(mir, 'rotation_euler', f)))
                for f in range(B['IMPACT_FAINT'] - 3, END)]
    for f, loc, rot in original:
        u = min(1., max(0., (f - B['IMPACT_FAINT']) / 12.))
        loc.z += .85 * u
        rot.x += math.radians(74) * u
        A.key(mir, 'location', f, loc, 'LINEAR')
        A.key(mir, 'rotation_euler', f, rot, 'LINEAR')


def couch_break():
    """The first Wayne shockwave shakes the couch apart at the contact beat."""
    parts = [o for o in bpy.data.objects if o.name.startswith(('Couch seat', 'Couch back', 'Couch arm'))]
    for i, o in enumerate(parts):
        base = Vector(o.location)
        turn = Vector(o.rotation_euler)
        spread = ((-.65, -.12, .24), (-.85, .22, .37),
                  (-.55, -.65, .3), (-.55, .58, .28))[i % 4]
        for f, u in ((1, 0), (765, 0), (766, .08), (774, .72), (788, 1), (END, 1)):
            loc = base + Vector(spread) * u
            rot = Vector((turn.x, turn.y + math.radians(23 * u) * (1 if i % 2 else -1), turn.z))
            A.key(o, 'location', f, loc, 'LINEAR')
            A.key(o, 'rotation_euler', f, rot, 'LINEAR')


def effects(c):
    purple = emit_mat('EP47 roast purple', rig.srgb('BB2CFF'), 7)
    pink = emit_mat('EP47 roast pink', rig.srgb('FF4BE5'), 5)
    rng = random.Random(47)
    fire_wins = [(1, at('L02')), (B['B5_FIRE'], B['IMPACT_SHRINK'] + 10), (END - 5, END)]
    for i in range(18):
        x = .1 + (i % 9 - 4) * .34 + rng.uniform(-.08, .08)
        z = .75 + (i // 9) * 1.8 + rng.uniform(-.3, .3)
        h = .8 + rng.random() * .75
        o = V.cone('Mir roast flame %02d' % i, c, .17, .008, h,
                   (x, 2.75, z), pink if i % 5 == 0 else purple)
        o['noclip'] = True
        V.show_window(o, fire_wins, END)
    for k, center in (('COUCH1', (-4.4, -1.1, 1.3)), ('COUCH2', (-4.25, -1.15, 1.3)),
                      ('SHIRT', (2.7, .0, 1.35)), ('TERRY', (4.2, 2.0, 1.3)),
                      ('WINDOWS', (-1.4, -2.2, 1.5))):
        f = B['IMPACT_' + k]
        o = rig.torus('Roast shockwave ' + k, c, .6, .05, center, purple, None,
                      rot=(math.pi / 2, 0, 0), seg=36)
        o['noclip'] = True
        for dt, s in ((0, .4), (5, 1.35), (11, 2.2)):
            A.key(o, 'scale', f + dt, (s, s, s), 'LINEAR')
        V.show_window(o, [(f, f + 12)], END)
        # Each roast dislodges a short shower of party confetti. The pieces
        # follow visible arcs instead of popping on for a single frame.
        for j in range(12):
            angle = 2 * math.pi * j / 12 + .17 * rng.random()
            radius = 1.0 + .75 * rng.random()
            start = Vector(center)
            peak = start + Vector((math.cos(angle) * radius * .65,
                                   math.sin(angle) * radius * .45, .55 + .55 * rng.random()))
            land = start + Vector((math.cos(angle) * radius,
                                   math.sin(angle) * radius * .75, -.65))
            mat = (pink, purple, color('EP47 confetti gold', 'FFD23F'))[j % 3]
            bit = box('Roast confetti ' + k, c, (.09, .018, .14), start, mat)
            bit['noclip'] = True
            for tf, loc, turn in ((f, start, 0), (f + 8, peak, 1.1),
                                  (f + 24, land, 3.4)):
                A.key(bit, 'location', tf, loc, 'BEZIER')
                A.key(bit, 'rotation_euler', tf, (turn, .5 * turn, angle), 'LINEAR')
            V.show_window(bit, [(f, f + 25)], END)
    return c


def shots_and_faces(scene, cast, segs, perf):
    windows = {n: [(a, b) for a, b, _, moves in segs if n in moves] for n in NAMES}
    H = V.sample_heads(scene, cast, END)
    shots = V.Shots(scene, cast, H, shakes=[(f, .04) for f in IMPACTS])
    shots.kscale = 1.55
    # Alternate the cut size across the whole timeline. Long lines get enough
    # cuts to hold each view for at most 2.4 seconds.
    cut_index = 0
    def hand_lens(lid, subject, style, shot):
        # EP39's automatic search can choose an empty-floor low angle in this
        # broad lounge. These deliberate lenses keep the actor and the prop or
        # impact area visible in a vertical composition.
        if lid == 'L01' and shot == 0:
            return ((-.2, -5.8, 2.55), (.1, 1.05, 2.15), 23)
        if lid == 'L01b' and shot == 1:
            return ((-3.8, -5.2, 2.4), (-3.8, -.3, 1.25), 22)
        if lid == 'L01b' and shot == 0:
            return ((-1.4, -5.8, 2.2), (-1.7, -2.65, 1.25), 20)
        if lid in ('L07', 'L07c') and shot % 2 == 1:
            if lid == 'L07c':
                return ((-2.5, -5.5, 2.5), (-1.5, .55, 1.9), 21)
            return ((-4.15, -5.45, 2.35), (-4.2, -1.0, 1.25), 27)
        if lid in ('L08', 'L08c') and shot % 2 == 1:
            if lid == 'L08c':
                return ((.7, -4.3, 2.7), (.1, 2.05, 2.9), 23)
            return ((3.6, -4.3, 2.2), (4.2, -.2, 1.25), 20)
        if lid == 'L09' and shot % 2 == 1:
            return ((5.35, -4.3, 2.3), (5.45, 1.85, 1.4), 26)
        if lid == 'L10' and shot % 2 == 1:
            return ((-3.0, -5.7, 1.75), (-3.1, -3.05, .85), 35)
        if lid == 'L11' and shot == 0:
            return ((-1.8, -5.9, 2.35), (-1.8, -1.0, 1.55), 16)
        if lid == 'L11' and shot % 2 == 1:
            return ((-2.3, -5.1, 2.65), (-.6, .4, 2.0), 23)
        if lid == 'L11b' and shot == 0:
            return ((.6, -4.7, 2.55), (.1, 2.05, 2.85), 23)
        if lid == 'L13' and shot == 1:
            return ((-.6, -5.6, 2.25), (.1, .65, 1.35), 23)
        x, y = positions(lid)[subject]
        giant = subject == 'Mir' and lid in GIANT
        if giant:
            return ((x + .55, y - 6.5, 2.4), (x, y, 2.8), 27 if style == TRACK else 23)
        if style == WIDE:
            return ((x + .8, y - 5.1, 2.35), (x, y, 1.35), 29)
        if style == ECU:
            return ((x + .35, y - 2.6, 1.8), (x, y, 1.45), 43)
        return ((x + .55, y - 3.75, 2.05), (x, y, 1.3), 36)
    for i, row in enumerate(P['lines']):
        lid = row['id']; a = 1 if i == 0 else row['f0']; b = nxt(lid)
        n = max(2, math.ceil((b - a) / (45 if i == 0 else 72)))
        cuts = [a + round((b - a) * k / n) for k in range(n + 1)]
        for k in range(n):
            f0, f1 = cuts[k:k+2]
            subject = row['speaker'] if row['speaker'] in NAMES else 'Mir'
            if k % 2 == 1 and lid in ('L01', 'L01b', 'L07', 'L07c', 'L08', 'L09', 'L10', 'L11', 'L12', 'L13'):
                subject = {'L01': 'KC', 'L01b': 'Wayne', 'L07': 'Wayne', 'L07c': 'Wayne',
                           'L08': 'Michael', 'L09': 'Terry', 'L10': 'KC', 'L11': 'KC',
                           'L12': 'Mir', 'L13': 'Mir'}[lid]
            if lid == 'L07c' and k == 1: subject = 'Mir'
            if lid == 'L13' and k == 1: subject = 'KC'
            style = (WIDE, TRACK, ECU, TRACK)[cut_index % 4]
            if lid == 'L13' and k == 1: style = OTS
            if subject == 'Mir' and lid in GIANT and style == ECU: style = TRACK
            if lid == 'L01' and k == 0: subject = 'Mir'
            if cov_shots := shots.cov.shots:
                if cov_shots[-1]['style'] == style:
                    style = WIDE if style == TRACK else TRACK
            shots.add(f0, f1, style, subject, lid + ' ' + str(k + 1),
                      listener='Mir' if style == OTS else None,
                      set_id='lounge', stunt=lid in GIANT,
                      fixed=hand_lens(lid, subject, style, k))
            cut_index += 1
    cov = shots.cov
    V.camera_fx(scene, cov, END, panic=('L07', 'L09', 'L10'),
                footfalls=perf.footfalls, whip=8., dutch=3.5)
    V.IMPACTS[:] = IMPACTS
    V.hitstop(cast, [B[k] for k in ('IMPACT_COUCH1', 'IMPACT_SHIRT',
                                   'IMPACT_TERRY', 'IMPACT_WINDOWS')], 2)
    V.squash(cast, perf)
    V.action_fx(scene, coll('EP47 action FX'), cast, perf, END, heavy=('Wayne',))
    V.fx_finalize(scene, cov, cast, END)
    faces = A.Faces(cast, END)
    for row in P['lines']:
        lid = row['id']
        for n in NAMES:
            scared = lid in ROAST and n != 'Mir'
            faces.expr(n, row['f0'], nxt(lid), eyes=5 if scared else 0,
                       mouth=5 if scared else 0)
        who = row['speaker']
        if who in NAMES:
            faces.expr(who, row['f0'], row['f1'], eyes=6 if who == 'Mir' and lid in GIANT else 0)
            if not row['vo']:
                faces.lipsync(who, str(AUD / row['file']), row['start'])
    V.react_faces(faces, segs, NAMES, skip=())
    V.danger_faces(faces, segs, NAMES, skip=(), panic=[(at('L06'), nxt('L11'))])
    faces.finalize()
    return cov


def main():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene
    V.render_settings(scene, END)
    V.sky(scene, '173D7C', 'B56BCA', .45)
    scene.view_settings.exposure = -.35
    c = stage()
    cast = cast_and_props(c)
    segs = blocking()
    perf = V.Perf(scene, fluid=True)
    perf.panic = [(at('L06'), nxt('L11'))]
    for a, b, _, moves in segs:
        row = next((r for r in P['lines'] if r['f0'] <= a < nxt(r['id'])), None)
        speaker = row['speaker'] if row else None
        perf.focus_name = 'Mir' if a >= at('L06') and a < nxt('L11') else speaker
        perf.focus = Vector(moves[perf.focus_name]['p0']) if perf.focus_name in moves else None
        for n, mv in moves.items():
            perf.run(cast[n], a, b, mv, speaking=n == speaker and not row['vo'],
                     seed=sum(map(ord, n)) + a)
    V.secondary(cast, END)
    for n in NAMES: V.visibility(cast[n], [(1, END + 1)], END)
    performance_accents(cast)
    transform_story(cast)
    stunt_keys(cast)
    couch_break()
    effects(c)
    cov = shots_and_faces(scene, cast, segs, perf)
    V.pop_light(scene, [(0, 4.1, -4.5)], exposure=-.35)
    scene_audio(scene, P, AUD, 'EP47')
    from kc.sets_ep08 import smooth_materials
    smooth_materials()
    for name, frame in B.items(): scene.timeline_markers.new(name, frame=frame)
    scene['qa_v21'] = json.dumps(dict(spectacle_objects=['Mir_Root', 'Roast shockwave COUCH1'],
                                     exception_windows=[], sets=[dict(id='lounge', kind='interior')],
                                     vehicles=[], buildings=[]))
    scene['episode'] = 'EP47'
    scene['shots'] = json.dumps(cov.shots)
    scene.frame_set(1)
    scene.camera = bpy.data.objects[cov.shots[0]['camera']]
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'ep47.blend'))
    (REPORT / 'build.log').write_text(f'Built {END - 1} frames, {len(cov.shots)} shots; staging build, pending checks')


if __name__ == '__main__':
    try:
        main()
    except Exception:
        (REPORT / 'build.log').write_text(traceback.format_exc())
        raise
