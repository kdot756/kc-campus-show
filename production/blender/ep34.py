"""EP34 We Tried To Catch Santa On Camera At Midnight: roof hook, lounge, quad chase + tackle,
boost onto the roof, ice slide save, KC's flash-boom reveal. Built on kc.v21_show."""
import json, math, os, random, sys, traceback
from pathlib import Path
import bpy
from mathutils import Vector
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kc import anim as A, rig
from kc import v21_show as V
from kc import vivid as VV
from kc.v21_show import tag, asset, pine, lamppost, bench, snowbank, string_lights, cone, FRONT
from kc.camera_ep12 import WIDE, ECU, TRACK, OTS
from kc.util import box, coll, cyl, sphere, empty, emit_mat
from kc.sets_ep04 import color, light, solid
from kc.sets_ep06 import label
from ep12 import scene_audio

ROOT = HERE.parents[1]; AUD = ROOT / 'Audio/EP34'; REPORT = HERE / 'renders/EP34'
P = json.loads((AUD / 'timeline.json').read_text(encoding='utf-8')); END = P['end']
ROWS = {r['id']: r for r in P['lines']}; B = P['beats']
WHO = {'Mr. M': 'MrM', 'Mall Santa': 'Gary'}
def at(lid, t=0): r = ROWS[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
def nxt(lid):
    ids = [r['id'] for r in P['lines']]; i = ids.index(lid)
    return P['lines'][i + 1]['f0'] if i + 1 < len(ids) else END - 3

RX, LX, QX = 0., 40., 80.   # roof, lounge, quad origins


# ------------------------------------------------------------------ sets
def roof_set():
    c = coll('EP34 Miller Hall roof'); s = 'roof'
    deck = color('Roof snow deck', 'B4CFEF'); brick = color('Chimney brick', 'B4533C'); trim = color('Parapet trim', '3E5C8A')
    stone = color('Parapet stone', '8A96B5'); metal = color('Roof vent metal', '9AA7B8'); red = color('Roof red', 'C8323F')
    solid('Roof deck', c, (22, 22, .15), (RX, 0, -.09), deck)
    for y in (-9.5, 9.5):
        tag(solid('Roof parapet', c, (22, .4, .9), (RX, y, .45), stone), s, 'wall_detail', 'parapet-' + str(y))
        tag(box('Parapet trim', c, (22, .44, .1), (RX, y, .95), trim), s, 'wall_detail', 'parapet-trim')
    for x in (-10.8, 10.8):
        solid('Roof parapet side', c, (.4, 19, .9), (RX + x, 0, .45), stone)
    ch = [solid('Brick chimney', c, (1.2, 1.2, 2.5), (RX + 3.5, 6.4, 1.25), brick),
          box('Chimney cap', c, (1.4, 1.4, .18), (RX + 3.5, 6.4, 2.58), color('Chimney cap', '3B3B44')),
          sphere('Chimney snow cap', c, .6, (RX + 3.5, 6.4, 2.7), deck, scale=(1.1, 1.1, .3))]
    tag(ch, s, 'dressing', 'chimney')
    tag([solid('Roof vent', c, (.6, .6, .9), (RX - 6, 5, .45), metal), cyl('Vent hood', c, .4, .2, (RX - 6, 5, 1.0), metal)], s, 'dressing', 'vent')
    wt = [cyl('Water tank', c, 1.1, 2.2, (RX - 7, 7.6, 2.6), color('Tank wood', '9C6B43')),
          cone('Water tank roof', c, 1.25, 0, .8, (RX - 7, 7.6, 4.1), red)]
    for dx in (-.7, .7):
        for dy in (-.7, .7): wt.append(solid('Tank leg', c, (.12, .12, 1.5), (RX - 7 + dx, 7.6 + dy, .75), metal))
    tag(wt, s, 'dressing', 'water-tank')
    tag([solid('Satellite post', c, (.12, .12, 1.4), (RX + 7, 6, .7), metal), sphere('Satellite dish', c, .55, (RX + 7, 5.8, 1.5), metal, scale=(1, .35, 1))], s, 'dressing', 'dish')
    tag([solid('Skylight frame', c, (2.2, 1.4, .35), (RX - 4.5, 1.0, .17), trim), box('Skylight glass', c, (2.0, 1.2, .02), (RX - 4.5, 1.0, .36), emit_mat('Skylight glow', rig.srgb('FFD98A'), 2.5))], s, 'dressing', 'skylight')
    tag([solid('Roof AC unit', c, (1.4, 1.0, 1.0), (RX + 7.5, -1, .5), metal), cyl('AC fan', c, .38, .05, (RX + 7.5, -1, 1.03), color('Fan dark', '2B2F36'))], s, 'dressing', 'ac-unit')
    tag(string_lights(c, (RX - 10.6, 9.3, 1.6), (RX + 10.6, 9.3, 1.6), n=30, sag=.3), s, 'dressing', 'lights-back')
    tag(string_lights(c, (RX - 10.6, -9.3, 1.4), (RX + 10.6, -9.3, 1.4), n=30, sag=.3), s, 'dressing', 'lights-front')
    tag(label(c, 'Roof sign', 'MILLER HALL', (RX, 9.25, 1.55), .55, emit_mat('Roof sign glow', rig.srgb('FF5B6E'), 3), rotation=FRONT), s, 'wall_detail', 'roof-sign')
    tag(snowbank(c, RX - 8.5, -6.5) + snowbank(c, RX + 8.2, 3.2, 1.2, .8, .4), s, 'dressing', 'snow-drifts')
    tag([solid('Roof hatch', c, (1.2, 1.2, .5), (RX + 6.8, -6.5, .25), color('Hatch green', '2E7D5B'))], s, 'dressing', 'hatch')
    far = coll('EP34 distant campus'); win = emit_mat('Distant window glow', rig.srgb('FFD27F'), 2.5); bricks = color('Far brick', 'A55A47')
    for i, x in enumerate(range(-40, 45, 12)):
        h = 6 + (i * 7) % 6; y = 30 + (i % 3) * 6
        box('Far dorm', far, (9, 6, h), (RX + x, y, h / 2 - 9), bricks)
        for zz in range(2):
            for k in (-2.5, 0, 2.5): box('Far window', far, (1.2, .05, 1.0), (RX + x + k, y - 3.03, h - 11 - zz * 2.5), win)
    for x in range(-36, 40, 9): pine(far, RX + x, 22 + (x % 5), z=-9, s=1.6, lights=True)
    stars = emit_mat('Star white', rig.srgb('FFFDF0'), 8); rnd = random.Random(34)
    for i in range(160):
        a = rnd.uniform(-1.2, 1.2); e = rnd.uniform(.15, .9); r = 90
        sphere('Star', far, rnd.uniform(.12, .3), (RX + r * math.sin(a), r * math.cos(a), r * math.sin(e) * .9), stars, segs=6)
    sphere('Moon', far, 6, (RX - 30, 80, 45), emit_mat('Moon glow', rig.srgb('FFF6D8'), 4), segs=24)
    light(c, 'Roof warm key', (RX - 2, -9, 8), (RX, 0, 1.3), 4200, 12, (1, .88, .74))
    light(c, 'Roof magenta rim', (RX + 6, 10, 6), (RX, 0, 1.5), 2500, 8, (1, .55, .8))
    light(c, 'Roof cool fill', (RX + 9, -4, 5), (RX, 0, 1), 1600, 8, (.6, .78, 1))
    return c


def lounge_set():
    c = coll('EP34 Miller Hall lounge'); s = 'lounge'
    teal = color('Lounge teal paint', '2F8F83'); cream = color('Lounge coral paint', 'E07A5F'); trim = color('Lounge trim', 'FFFFFF')
    wood = color('Lounge floor oak', 'A0632E'); red = color('Lounge red', 'C8323F'); navy = color('Lounge navy', '27406B')
    gold = color('Lounge gold', 'E8B84A'); green = color('Lounge green', '2E8B57')
    solid('Lounge floor', c, (14, 16, .15), (LX, -2, -.09), wood)
    tag(solid('Lounge back wall', c, (14, .2, 4.2), (LX, 4.1, 2.1), teal), s, 'wall_surface', None)
    for x in (-7, 7): tag(solid('Lounge side wall', c, (.2, 16, 4.2), (LX + x, -2, 2.1), cream), s, 'wall_surface', None)
    box('Back chair rail', c, (14, .06, .1), (LX, 3.98, 1.0), trim); box('Back baseboard', c, (14, .06, .16), (LX, 3.98, .08), trim)
    win = [box('Window frame', c, (2.6, .08, 2.0), (LX + 4, 3.97, 2.2), trim),
           box('Window night glass', c, (2.3, .02, 1.7), (LX + 4, 3.92, 2.2), emit_mat('Snowy window night', rig.srgb('3F6FD1'), 1.6))]
    for i in range(20):
        win.append(sphere('Window snowflake', c, .03, (LX + 2.95 + (i * .37) % 2.1, 3.9, 1.45 + (i * .53) % 1.5), emit_mat('Flake glow', rig.srgb('FFFFFF'), 3), segs=6))
    tag(win, s, 'wall_detail', 'window')
    tag(label(c, 'Lounge sign', 'MILLER HALL LOUNGE', (LX - 2.5, 4.0, 3.4), .32, gold, rotation=FRONT), s, 'wall_detail', 'sign')
    tag([box('Bulletin cork', c, (1.4, .05, 1.0), (LX - 4.2, 3.98, 1.9), color('Cork', 'C49A6C'))] +
        [box('Flyer', c, (.3, .02, .4), (LX - 4.6 + i * .4, 3.94, 1.95 + (i % 2) * .15), color('Flyer ' + h, h)) for i, h in enumerate(('FF7A7A', 'FFE066', '7AD3FF'))], s, 'wall_detail', 'bulletin')
    tag([rig.torus('Wreath', c, .35, .09, (LX - .3, 3.95, 2.7), green, None, rot=(math.pi / 2, 0, 0)), sphere('Wreath bow', c, .1, (LX - .3, 3.88, 2.4), red)], s, 'wall_detail', 'wreath')
    tag(string_lights(c, (LX - 6.8, 3.9, 3.9), (LX + 6.8, 3.9, 3.9), n=26, sag=.35), s, 'wall_detail', 'string-lights')
    def couch(name, x, y, yaw, col):
        r = empty(name, c, (x, y, 0)); r.rotation_euler.z = math.radians(yaw)
        o = [solid(name + ' seat', c, (2.2, .9, .45), (0, 0, .23), col, r), solid(name + ' back', c, (2.2, .25, .55), (0, .35, .72), col, r)]
        for dx in (-1.05, 1.05): o.append(solid(name + ' arm', c, (.22, .9, .6), (dx, 0, .3), col, r))
        return o
    tag(couch('Red couch', LX - 4.6, 2.9, 0, red), s, 'dressing', 'couch-red')
    tag(couch('Navy couch', LX - 6.1, -.8, -90, navy), s, 'dressing', 'couch-navy')
    tag([solid('Coffee table', c, (1.4, .7, .08), (LX - 4.6, 1.6, .42), wood)] + [solid('Coffee table leg', c, (.07, .07, .38), (LX - 4.6 + dx, 1.6 + dy, .19), navy) for dx in (-.6, .6) for dy in (-.28, .28)], s, 'dressing', 'coffee-table')
    tag([solid('TV stand', c, (2.0, .5, .55), (LX + 1.4, 3.7, .28), navy), box('TV body', c, (1.9, .1, 1.1), (LX + 1.4, 3.8, 1.25), color('TV black', '15171C')),
         box('TV fireplace screen', c, (1.75, .02, .95), (LX + 1.4, 3.74, 1.25), emit_mat('Fireplace screen', rig.srgb('FF8A2A'), 3))], s, 'dressing', 'tv-fireplace')
    tag(V.pine(c, LX + 6.0, 2.6, s=.8), s, 'dressing', 'christmas-tree')
    tag([solid('Floor lamp pole', c, (.06, .06, 1.6), (LX - 6.3, 3.4, .8), gold), cone('Floor lamp shade', c, .35, .2, .4, (LX - 6.3, 3.4, 1.75), cream)], s, 'dressing', 'floor-lamp')
    tag([solid('Bookshelf', c, (1.6, .4, 2.0), (LX + 6.6, -3.0, 1.0), wood)] + [box('Shelf book', c, (.12, .3, .32), (LX + 6.6, -3.6 + i * .18, 1.3 + (i % 2) * .6), color('Book ' + h, h)) for i, h in enumerate(('C8323F', '2F8F83', 'E8B84A', '27406B', '7A1F2B'))], s, 'dressing', 'bookshelf')
    tag([box('Rug', c, (3.6, 2.6, .012), (LX, 0, .01), color('Rug plum', '7B3F8C'))], s, 'dressing', 'rug')
    tag([solid('Mini fridge', c, (.6, .6, .9), (LX + 2.9, 3.6, .45), color('Fridge white', 'E9EEF2'))], s, 'dressing', 'mini-fridge')
    tag([cyl('Plant pot', c, .25, .45, (LX - 6.4, -4.5, .23), color('Pot terracotta', 'C8643C')), sphere('Plant leaves', c, .45, (LX - 6.4, -4.5, .85), green)], s, 'dressing', 'plant')
    tag([sphere('Beanbag', c, .55, (LX + 5.2, -1.2, .33), color('Beanbag orange', 'F08A24'), scale=(1, 1, .6))], s, 'dressing', 'beanbag')
    for o in c.objects:
        if o.name.startswith(('Plant pot', 'Beanbag')): o['solid'] = True
    light(c, 'Lounge warm key', (LX - 1, -6, 5), (LX, 0, 1.3), 2600, 8, (1, .9, .78))
    light(c, 'Lounge fill', (LX + 5, -3, 4), (LX, 1, 1.2), 1300, 6, (1, .95, .9))
    light(c, 'Lounge fireplace glow', (LX + 1.4, 3, 1.6), (LX + 1.4, 0, 1.2), 500, 2, (1, .55, .25))
    return c


def quad_set():
    c = coll('EP34 snowy campus quad'); s = 'quad'
    snow = color('Quad snow', 'B4CFEF'); path = color('Quad path brick', '8A3A30'); brick = color('Miller brick', 'A9483A')  # 2026-12-12: path was B5706A (rendered pale pink; quad shots failed contrast)
    trim = color('Miller trim', 'F4EFE6'); win = emit_mat('Miller window glow', rig.srgb('FFC965'), 2.2); door = color('Miller door', '2E5E4E')
    solid('Quad snow ground', c, (50, 44, .15), (QX, 2, -.09), snow)
    box('Quad brick path', c, (4, 30, .02), (QX, 0, .0), path)
    hall = [solid('Miller Hall facade', c, (28, 1.0, 12), (QX, 16.0, 6), brick), box('Miller cornice', c, (28.4, 1.2, .4), (QX, 15.9, 12.1), trim)]
    asset(hall, 'millerhall', 'body')
    wins = []
    for x in (-11, -7.5, -4, 4, 7.5, 11):
        for z in (2.2, 5.2, 8.2):
            wins += [box('Miller window', c, (1.6, .06, 1.6), (QX + x, 15.47, z), win), box('Miller window trim', c, (1.8, .08, .14), (QX + x, 15.45, z - .87), trim)]
    asset(wins, 'millerhall', 'windows')
    asset([box('Miller doors', c, (2.4, .08, 2.8), (QX, 15.46, 1.4), door), box('Door frame', c, (2.8, .1, .2), (QX, 15.44, 2.9), trim)], 'millerhall', 'doors')
    asset([label(c, 'Miller sign', 'MILLER HALL', (QX, 15.42, 4.2), .9, trim, rotation=FRONT)], 'millerhall', 'signage')
    asset([sphere('Entry lantern', c, .2, (QX + dx, 15.3, 2.6), emit_mat('Lantern glow', rig.srgb('FFE3A3'), 5), segs=10) for dx in (-1.8, 1.8)], 'millerhall', 'lights')
    for x in (-14, 14): solid('Miller side wing', c, (1, 10, 12), (QX + x, 21, 6), brick)
    tag(lamppost(c, QX - 5, 8.5) + lamppost(c, QX + 5, 8.5), s, 'dressing', 'lampposts')
    tag(lamppost(c, QX - 14, 3) + lamppost(c, QX + 14, 3), s, 'dressing', 'lampposts-side')
    tag(pine(c, QX - 11, 10.5) + pine(c, QX + 11, 10.5), s, 'dressing', 'pines-back')
    tag(pine(c, QX - 19, 4, s=1.2) + pine(c, QX + 19, 4, s=1.2), s, 'dressing', 'pines-side')
    tag(bench(c, QX - 8, 12.5) + bench(c, QX + 8, 12.5), s, 'dressing', 'benches')
    tag(snowbank(c, QX - 16, -4) + snowbank(c, QX + 16, -5) + snowbank(c, QX - 5.0, 13.8, 1.2, .6, .4), s, 'dressing', 'snowbanks')
    tag([solid('Bike rack', c, (2.2, .1, .8), (QX + 11, -8, .4), color('Rack steel', '8F9BA8'))], s, 'dressing', 'bike-rack')
    tag([solid('Campus sign post', c, (.15, .15, 1.6), (QX - 11, -8, .8), color('Sign post', '233448')),
         box('Campus sign board', c, (2.2, .1, .8), (QX - 11, -8.06, 1.7), color('Sign navy', '233F73')),
         label(c, 'Campus sign text', 'OAKRIDGE STATE', (QX - 11, -8.13, 1.7), .22, trim, rotation=FRONT)], s, 'wall_detail', 'campus-sign')
    tag(string_lights(c, (QX - 13, 15.3, 10.6), (QX + 13, 15.3, 10.6), n=40, sag=.6), s, 'wall_detail', 'hall-lights')
    light(c, 'Quad warm key', (QX, -9, 8), (QX, 3, 1.4), 5200, 14, (1, .88, .74))
    light(c, 'Quad cool rim', (QX + 10, 14, 7), (QX, 3, 1.4), 2200, 10, (.6, .75, 1))
    return c


def richer_sets():
    """Kendal 2026-12-10 'make better environments': more depth/backdrop on the roof and quad (kept behind the parapet /
    behind Miller Hall or low on the ground, so it cannot block the camera->head sightlines the extras placer relies on),
    and EP12-style wall detail in the lounge. All decor is noclip."""
    c = coll('EP34 environment polish'); made = []
    def N(o):
        for x in [o, *o.children_recursive]: x['noclip'] = True
        made.append(o); return o
    glow = lambda n, h, e: emit_mat(n, rig.srgb(h), e)
    # --- roof backdrop: lit clock tower + big campus tree + a second row of warm-windowed dorms beyond the parapet
    tw = [N(box('Clock tower', c, (4, 4, 22), (RX + 14, 46, 2), color('Tower brick', '8E3B2E'))),
          N(box('Clock tower cap', c, (4.6, 4.6, .6), (RX + 14, 46, 13.3), color('Tower trim', 'F4EFE6'))),
          N(cone('Clock tower spire', c, 3.0, 0, 5, (RX + 14, 46, 16.1), color('Spire teal', '2A9D8F'))),
          N(cyl('Clock face', c, 1.4, .1, (RX + 14, 43.95, 9.5), glow('Clock face glow', 'FFF1C1', 4), axis='Y'))]
    tag(tw, 'roof', 'dressing', 'clock-tower')
    big = pine(c, RX - 14, 38, z=-9, s=3.2, lights=True); [N(o) for o in big]
    tag(big + [N(sphere('Tree star', c, .9, (RX - 14, 38, 7.5), glow('Tree star glow', 'FFD23F', 8), segs=12))], 'roof', 'dressing', 'campus-tree')
    win = glow('Far window warm 2', 'FFB86B', 2.2); far = []
    for i, x in enumerate(range(-46, 50, 15)):
        h = 9 + (i * 5) % 7; y = 55 + (i % 2) * 5
        far.append(N(box('Far dorm row2', c, (11, 6, h), (RX + x + 6, y, h / 2 - 9), color('Far brick 2', '7C4A6B'))))
        for k in (-3, 0, 3):
            far.append(N(box('Far window row2', c, (1.4, .05, 1.1), (RX + x + 6 + k, y - 3.03, h - 12), win)))
    tag(far, 'roof', 'wall_detail', 'far-dorms-2')
    # roof floor: low glowing path tiles + snow ridges along the parapet (all < .2 m tall)
    tag([N(box('Roof walkway tile', c, (1.1, 1.1, .03), (RX - 1.5 + (k % 2) * 3, -7 + k * 1.6, -.012), color('Walkway slate', '4A5A7A'), bevel=0)) for k in range(10)], 'roof', 'dressing', 'walkway')
    # --- quad backdrop: buildings flanking/behind Miller Hall, lit trees, glowing path lights (low)
    for sx in (-1, 1):
        tag([N(box('Quad side hall', c, (12, 10, 9), (QX + sx * 30, 24, 4.5), color('Side hall stone', 'C9B79C'))),
             N(box('Quad side roof', c, (12.6, 10.6, .5), (QX + sx * 30, 24, 9.2), color('Side roof slate', '3C4A63')))] +
            [N(box('Side hall window', c, (1.4, .06, 1.4), (QX + sx * 30 + k, 18.96, z), glow('Side window glow', 'FFD58A', 2.2))) for k in (-4, -1.3, 1.3, 4) for z in (2.5, 6)], 'quad', 'wall_detail', 'side-hall-%d' % sx)
    tag([N(o) for x in (-24, -8, 8, 24) for o in pine(c, QX + x, 28, s=2.0, lights=True)], 'quad', 'dressing', 'back-pines-lit')
    tag([N(sphere('Path light', c, .12, (QX + sx * 2.6, -12 + k * 3, .12), glow('Path light glow', 'FFE3A3', 6), segs=8)) for sx in (-1, 1) for k in range(9)], 'quad', 'dressing', 'path-lights')
    # --- vivid night town (kc/vivid.py): snowy street with lit windows + xmas bulbs below the roof, and on both sides of the quad
    VV.town(c, RX, 14, -7, width=40, rows=1, night=True, seed=34, store='NORTH POLE TOYS', lawn='B4CFEF'); tag(VV.made(), 'roof', 'wall_detail', 'night-town')
    for sx in (-1, 1):
        VV.town(c, QX + sx * 42, 2 if sx > 0 else 9.5, 0, width=14, rows=1, night=True, seed=340 + sx, lawn='B4CFEF', sky=False)  # 2026-12-12: left street was at y=2, i.e. INSIDE the lounge (x 33-47): its road/lawn covered the oak floor and a lamppost stood in lounge shots; y0 9.5 puts road+lamps behind the lounge back wall (y 4.1)
    tag(VV.made(), 'quad', 'wall_detail', 'night-street')
    # --- lounge: wainscot + crown on side walls, picture frames, plank lines, warm sconces
    wains = color('Lounge wainscot wood', '7A4A2A'); trim = color('Lounge crown white', 'FFFFFF')
    for sx in (-1, 1):
        x = LX + sx * 6.88
        tag([N(box('Lounge wainscot', c, (.04, 16, 1.0), (x, -2, .5), wains)), N(box('Lounge side rail', c, (.06, 16, .08), (x, -2, 1.02), trim)),
             N(box('Lounge crown', c, (.06, 16, .14), (x, -2, 4.1), trim))], 'lounge', 'wall_detail', 'wainscot-%d' % sx)
    tag([N(box('Lounge frame', c, (.04, .7, .55), (LX + 6.86, -5.5 + i * 1.1, 2.4 + (i % 2) * .3), color('LFrame ' + h, h))) for i, h in enumerate(('E63946', 'F4A261', '2A9D8F'))], 'lounge', 'wall_detail', 'frames')
    tag([N(box('Lounge plank line', c, (14, .025, .006), (LX, -9.6 + k * .55, -.005), color('Lounge plank dark', '7A4320'), bevel=0)) for k in range(25)], 'lounge', 'dressing', 'planks')
    tag([N(cyl('Lounge sconce', c, .1, .25, (LX + x, 3.95, 2.9), glow('Lounge sconce warm', 'FFC872', 5))) for x in (-6.0, 2.9)], 'lounge', 'wall_detail', 'sconces')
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
    rig.SKIN['Gary'] = rig.srgb('D98A5F')
    rig.CAST['Gary'] = dict(face='dean', hair='none', hair_col=rig.srgb('EDEDED'), shirt=rig.srgb('DC2626'), sleeves='long',
                            pants=rig.srgb('C81E1E'), pants_kind='knit', pants_len='long', shoes=rig.srgb('141414'), sole=rig.srgb('0A0A0A'), tall=1.05)
    rig.SKIN['SantaFig'] = rig.srgb('F2C9B0')
    rig.CAST['SantaFig'] = dict(face='dean', hair='none', hair_col=rig.srgb('FFFFFF'), shirt=rig.srgb('B3121F'), sleeves='long',
                                pants=rig.srgb('B3121F'), pants_kind='canvas', pants_len='long', shoes=rig.srgb('101010'), sole=rig.srgb('101010'), tall=1.55)
    cast = V.build_cast(['KC', 'Mir', 'Michael', 'MrM', 'Gary', 'SantaFig'], {k: dict(v) for k, v in EXTRAS.items()})
    fur = color('Santa fur', 'FFF7E5'); belt = color('Santa belt', '171C26'); buckle = color('Santa buckle', 'EBC85B', metal=.6)
    for n in ('Gary', 'SantaFig'):
        a = cast[n]; c = a['Root'].users_collection[0]
        box(n + ' belt', c, (.62, .33, .1), (0, 0, .2), belt, a['Torso']); box(n + ' buckle', c, (.14, .03, .12), (0, -.17, .2), buckle, a['Torso'])
        box(n + ' coat trim', c, (.62, .33, .07), (0, 0, .03), fur, a['Torso']); box(n + ' placket', c, (.07, .02, .5), (0, -.165, .33), fur, a['Torso'])
        if n == 'SantaFig':
            sphere(n + ' beard', c, .2, (0, -.15, .02), fur, a['Head'], scale=(1, .5, .55))
    # Mall Santa (Gary) close-up face: warm skin, readable eyes, rosy cheeks, beard + moustache BELOW the mouth, red hat
    g = cast['Gary']; c = g['Root'].users_collection[0]; cheek = color('Gary rosy cheek', 'F28B82')
    sphere('Gary beard', c, .2, (0, -.13, -.07), fur, g['Head'], scale=(1.02, .5, .5))
    for sx in (-1, 1):
        sphere('Gary moustache', c, .055, (sx * .055, -.205, .135), fur, g['Head'], scale=(1.5, .5, .55))
        sphere('Gary cheek', c, .04, (sx * .125, -.2, .17), cheek, g['Head'], scale=(1.2, .3, .9))
    gred = color('Gary hat red', 'D41F2C')
    cyl('Gary hat crown', c, .19, .26, (0, 0, .5), gred, g['Head']); cyl('Gary hat rim', c, .205, .06, (0, 0, .38), fur, g['Head'])
    sphere('Gary pompom', c, .075, (.12, 0, .66), fur, g['Head'])
    s = cast['SantaFig']; c = s['Root'].users_collection[0]; red = color('Santa hat red', 'D41F2C')
    cyl('Santa hat crown', c, .19, .26, (0, 0, .5), red, s['Head']); cyl('Santa hat rim', c, .205, .06, (0, 0, .38), fur, s['Head'])
    sphere('Santa pompom', c, .075, (.12, 0, .66), fur, s['Head'])
    for n, a in cast.items(): V.mark_actor(a, n)
    return cast


def blocking(cast):
    S = []
    R = lambda x, y: (RX + x, y, 0)
    L = lambda x, y: (LX + x, y, 0)
    Q = lambda x, y: (QX + x, y, 0)
    end0 = END - 3
    hook = dict(KC=dict(kind='lookup', p0=R(-.4, -1.2), yaw=160), Mir=dict(kind='lookup', p0=R(1.2, -1.6), yaw=170, point=True),
                Michael=dict(kind='lookup', p0=R(-1.9, -1.8), yaw=150),
                SantaFig=dict(kind='leap', p0=R(3.6, 4.3), p1=R(4.4, 3.7), h=4.5, yaw=-150))
    S.append((1, nxt('L01'), 'roof', hook))
    lounge = dict(MrM=dict(kind='stand', p0=L(-2.2, .6), yaw=20), KC=dict(kind='stand', p0=L(-.6, .2), yaw=-10),
                  Mir=dict(kind='stand', p0=L(.9, .5), yaw=-15), Michael=dict(kind='stand', p0=L(2.4, .1), yaw=-25))
    # idle fix: KC strolls up to the group while Mr. M talks (was standing still through L02)
    S.append((at('L02'), nxt('L02'), 'lounge', dict(lounge, KC=dict(kind='walk', p0=L(-1.2, -.8), p1=L(-.6, .2)))))
    # 2026-12-12 story (Kendal: Michael never spoke before Mir's 'Say less, Urkel'): L02b Michael says they need night vision, Mir grins
    S.append((at('L02b'), nxt('L02b'), 'lounge', dict(lounge, KC=dict(kind='stand', p0=L(-.6, .2), yaw=15),
                                                       Mir=dict(kind='stand', p0=L(.9, .5), yaw=35), Michael=dict(kind='stand', p0=L(2.4, .1), yaw=-45))))
    l3 = {k: v for k, v in lounge.items() if k != 'MrM'}
    l3 = dict(l3, Mir=dict(kind='stand', p0=L(.9, .5), yaw=-5, pose=dict(ArmR=(-95, -10, 0))))
    S.append((at('L03'), nxt('L03'), 'lounge', l3))
    # 2026-12-12 story: L04 is Michael's clapback, SEEN: he steps up to Mir and points at him ('Stop calling me that'), then all three
    # turn to the window ('And look - red coat by the quad trees!'). Split = the shot cut (same formula as the shot loop).
    s4 = at('L04') + round((nxt('L04') - at('L04')) / 2)
    S.append((at('L04'), s4, 'lounge', dict(KC=dict(kind='stand', p0=L(-.6, .2), yaw=25), Mir=dict(kind='stand', p0=L(.9, .5), yaw=45),
              Michael=dict(kind='walk', p0=L(2.4, .1), p1=L(2.1, .05), yaw=-70, pose=dict(ArmR=(-90, 0, 0))))))
    S.append((s4, nxt('L04'), 'lounge', dict(KC=dict(kind='stand', p0=L(-.6, .2), yaw=129), Mir=dict(kind='stand', p0=L(.9, .5), yaw=138),
              Michael=dict(kind='stand', p0=L(2.1, .05), yaw=154, pose=dict(ArmR=(-100, -20, 0))))))  # face the window (LX+4, 3.9)
    S.append((at('L04b'), nxt('L04b'), 'quad', dict(
        Gary=dict(kind='sprint', p0=Q(9, 6.5), p1=Q(1.2, 4.0), linear=True),
        KC=dict(kind='sprint', p0=Q(12.4, 2.2), p1=Q(5.2, 2.4), linear=True),
        Mir=dict(kind='sprint', p0=Q(14.5, 1.0), p1=Q(6.6, .6), linear=True),
        Michael=dict(kind='sprint', p0=Q(15.2, 5.0), p1=Q(7.2, 4.4), linear=True))))
    t_split = at('L05a', .55)
    S.append((at('L05a'), t_split, 'quad', dict(
        Gary=dict(kind='sprint', p0=Q(1.2, 4.0), p1=Q(-1.6, 3.7), linear=True),
        KC=dict(kind='sprint', p0=Q(5.2, 2.4), p1=Q(2.6, 2.4), linear=True),
        Mir=dict(kind='sprint', p0=Q(6.6, .6), p1=Q(4.0, .4), linear=True),
        Michael=dict(kind='sprint', p0=Q(7.2, 4.4), p1=Q(4.6, 4.6), linear=True))))
    S.append((t_split, nxt('L05a'), 'quad', dict(
        Gary=dict(kind='sit', p0=Q(-1.8, 3.7), yaw=20),
        KC=dict(kind='dive', p0=Q(2.6, 2.4), p1=Q(1.0, 2.3), yaw=-90, h=.6, ground=.2),  # 2026-12-12: was .12, the book clipped the snow f863-866
        Mir=dict(kind='walk', p0=Q(4.0, .4), p1=Q(3.4, .3), yaw=-60),
        Michael=dict(kind='walk', p0=Q(4.6, 4.6), p1=Q(3.9, 4.6), yaw=-110))))
    q5 = dict(Gary=dict(kind='sit', p0=Q(-1.8, 3.7), yaw=20, pose=dict(ArmR=(-70, -10, 0))),
              KC=dict(kind='stand', p0=Q(.4, 1.4), yaw=-40),
              Mir=dict(kind='stand', p0=Q(3.2, .3), yaw=-50, pose=dict(ArmR=(-95, -5, 0))),
              Michael=dict(kind='stand', p0=Q(3.0, 4.2), yaw=-100))
    S.append((at('L05b'), nxt('L05b'), 'quad', q5))
    S.append((at('L05c'), nxt('L05c'), 'quad', dict(q5, Gary=dict(kind='walk', p0=Q(-1.8, 4.0), p1=Q(-7.5, 6.5)))))
    q6 = dict(KC=dict(kind='stand', p0=Q(.4, 1.4), yaw=-20), Michael=dict(kind='stand', p0=Q(3.0, 4.2), yaw=-60),
              Mir=dict(kind='stagger', p0=Q(3.2, .3), p1=Q(3.6, -.6), yaw=-30))
    S.append((at('L06'), nxt('L06'), 'quad', q6))
    S.append((at('L06b'), nxt('L06b'), 'quad', dict(KC=dict(kind='lookup', p0=Q(.4, 1.4), yaw=-10),
             Michael=dict(kind='lookup', p0=Q(3.0, 4.2), yaw=-40, point=True), Mir=dict(kind='lookup', p0=Q(3.6, -.6), yaw=-20))))
    a7, b7 = at('L07'), nxt('L07')
    j1, j2, j3 = a7 + 22, a7 + 40, a7 + 60
    S.append((a7, j1, 'quad', dict(KC=dict(kind='crouch', p0=Q(-.6, 12.0), yaw=0), Michael=dict(kind='stand', p0=Q(-2.2, 11.8), yaw=20), Mir=dict(kind='stand', p0=Q(1.2, 11.9), yaw=-20))))
    S.append((j1, j2, 'quad', dict(KC=dict(kind='crouch', p0=Q(-.6, 12.0), yaw=0), Michael=dict(kind='jump', p0=Q(-2.2, 11.8), yaw=20, h=9), Mir=dict(kind='stand', p0=Q(1.2, 11.9), yaw=-20))))
    S.append((j2, j3, 'quad', dict(KC=dict(kind='crouch', p0=Q(-.6, 12.0), yaw=0), Mir=dict(kind='jump', p0=Q(1.2, 11.9), yaw=-20, h=9))))
    S.append((j3, b7, 'quad', dict(KC=dict(kind='jump', p0=Q(-.6, 12.0), yaw=0, h=3.5))))
    a8 = at('L07b'); m8 = a8 + 22
    S.append((a8, m8, 'roof', dict(Michael=dict(kind='land', p0=R(-1.4, -.6), h=1.6, yaw=0), Mir=dict(kind='land', p0=R(1.6, .4), h=1.6, yaw=-10),
                                    KC=dict(kind='land', p0=R(-.2, 1.6), h=1.6, yaw=0))))
    S.append((m8, nxt('L07b'), 'roof', dict(Michael=dict(kind='sitslide', p0=R(-1.4, -1.2), p1=R(-1.6, -6.9), yaw=0, ground=.1),
                                             Mir=dict(kind='stand', p0=R(1.6, .4), yaw=-10, pose=dict(ArmL=(-120, 20, 0))),
                                             KC=dict(kind='sprint', p0=R(-.2, 1.6), p1=R(-1.3, -1.6)))))
    S.append((at('L07c'), nxt('L07c'), 'roof', dict(Michael=dict(kind='sit', p0=R(-1.6, -6.9), yaw=0, ground=.1, pose=dict(ArmR=(40, 10, 0))),
                                                     KC=dict(kind='dive', p0=R(-1.3, -1.6), p1=R(-1.4, -4.0), yaw=0, h=.5, ground=.2),
                                                     Mir=dict(kind='sprint', p0=R(1.6, .4), p1=R(1.2, -2.0)))))
    trio = dict(KC=dict(kind='stand', p0=R(-.4, -2.6), yaw=175), Michael=dict(kind='lookup', p0=R(-2.5, -3.4), yaw=160, point=True),
                Mir=dict(kind='stand', p0=R(1.7, -3.0), yaw=-170, pose=dict(ArmR=(-95, -5, 0))),
                SantaFig=dict(kind='stand', p0=R(3.6, 4.3), yaw=-22))  # 2026-12-12: turns to face the kids (was -150, back to them; failed the shots check)
    S.append((at('L08'), nxt('L08'), 'roof', trio))
    S.append((at('L08b'), nxt('L08b'), 'roof', dict(trio, Mir=dict(kind='stagger', p0=R(1.7, -3.0), p1=R(1.7, -3.3), yaw=-170))))
    S.append((at('L08c'), B['REVEAL_FLASH'] + 3, 'roof', dict(trio, KC=dict(kind='stand', p0=R(-.4, -2.6), yaw=170, pose=dict(ArmR=(-92, -4, 0))),
                                                            Mir=dict(kind='stand', p0=R(1.7, -3.0), yaw=-170))))
    S.append((B['REVEAL_FLASH'] + 3, nxt('L08c'), 'roof', dict(KC=dict(kind='stand', p0=R(-.4, -2.6), yaw=170, pose=dict(ArmR=(-70, -4, 0))),
                                                              Michael=dict(kind='stand', p0=R(-2.5, -3.4), yaw=160, pose=dict(ArmR=(-150, -30, 0), ArmL=(-40, 50, 0))),
                                                              Mir=dict(kind='stand', p0=R(1.7, -3.0), yaw=-170, pose=dict(ArmL=(-150, 30, 0))))))
    end9 = dict(KC=dict(kind='stand', p0=R(-.4, -2.6), yaw=0, pose=dict(ArmR=(-80, -4, 0))), Mir=dict(kind='stand', p0=R(1.7, -3.0), yaw=-30),
                Michael=dict(kind='stand', p0=R(-2.5, -3.2), yaw=30))
    S.append((at('L09a'), nxt('L09a'), 'roof', end9))
    S.append((at('L09b'), nxt('L09b'), 'roof', dict(end9, KC=dict(kind='stand', p0=R(-.4, -2.6), yaw=0, pose=dict(ArmL=(-75, 10, 0), ArmR=(-40, 10, 0))))))
    S.append((at('L10a'), nxt('L10a'), 'roof', dict(end9, KC=dict(kind='stand', p0=R(-.4, -2.6), yaw=0, pose=dict(ArmL=(-75, 10, 0))),
                                                     Michael=dict(kind='stand', p0=R(-2.5, -3.2), yaw=40, pose=dict(Head=(15, 0, 20))))))
    S.append((at('L10b'), end0, 'roof', dict(KC=dict(kind='lookup', p0=R(-.4, -2.6), yaw=180), Mir=dict(kind='lookup', p0=R(1.7, -3.0), yaw=170),
                                              Michael=dict(kind='stand', p0=R(-2.5, -3.2), yaw=140, pose=dict(Head=(20, 0, 0))))))  # 2026-12-12: faces the untouched snow (was 10)
    return S


def despike_cams(cov, half=5, tol_loc=.05, tol_rot=math.radians(1.5)):
    """Episode-level fix (shared camera code untouched): per shot, any camera channel value that leaves the rolling median of the
    surrounding +-half frames by more than tol is put back on the median. Monotonic pans/dollies equal their median, so they are
    unchanged; only short V-shaped dips/spikes go. camera_fx then re-keys every frame from these curves (its noise modifiers are
    removed here, as camera_fx does itself)."""
    fixed = 0
    for s in cov.shots:
        cam = bpy.data.objects.get(s['camera']); f0, f1 = s['f0'], s['f1']
        fcs = V._fc(cam, ('location', 'rotation_euler'))
        if len(fcs) < 6 or f1 - f0 < 2 * half: continue
        for fc in fcs:
            for m in list(fc.modifiers): fc.modifiers.remove(m)
            vals = [fc.evaluate(f) for f in range(f0, f1)]
            tol = tol_loc if fc.data_path == 'location' else tol_rot
            out = []
            for i, v in enumerate(vals):
                w = sorted(vals[max(0, i - half):i + half + 1]); med = w[len(w) // 2]
                out.append(med if abs(v - med) > tol else v)
            if out != vals:
                fixed += sum(a != b for a, b in zip(out, vals)); V._set_keys(fc, list(zip(range(f0, f1), out)))
    print('DESPIKE fixed values', fixed, flush=True)


SHOTS = {
    'L01': [(WIDE, 'SantaFig', None), (TRACK, 'Mir', None), (TRACK, 'SantaFig', None), (TRACK, 'KC', None)],
    # 2026-12-12 story context (Kendal: 'people must be able to see what the story is'): open the lounge on a wide (Mr M, the boys, the
    # window), show Michael's setup line, reveal Mir's foil camera, film the clapback and the turn to the window, show the red figure run.
    'L02': [(WIDE, 'MrM', None, dict(fixed=((LX - 2.2, -5.0, 2.3), (LX - .1, 1.0, 1.0), 22))), (ECU, 'MrM', None), (TRACK, 'MrM', None), (ECU, 'MrM', None)],
    'L02b': [(TRACK, 'Michael', None, dict(fixed=((LX + .8, -1.7, 1.5), (LX + 2.3, .15, 1.1), 30))), (ECU, 'Mir', None)],
    'L03': [(WIDE, 'Mir', None, dict(fixed=((LX + .6, -2.0, 1.45), (LX + .9, .5, 1.25), 30))), (ECU, 'Mir', None), (TRACK, 'Mir', None)],
    'L04': [(TRACK, 'Michael', None, dict(fixed=((LX + 1.5, -2.6, 1.45), (LX + 1.6, .3, 1.1), 26))),    # clapback two-shot: Michael points at Mir
            (WIDE, 'Michael', None, dict(fixed=((LX + 3.5, 3.3, 1.75), (LX + 1.2, .3, 1.2), 24)))],    # from the window: all three look out
    'L04b': [(TRACK, 'Gary', None, dict(fixed=((QX + 3.0, 3.2, 1.2), (QX + 7.5, 5.6, 1.1), 24))),     # low, ahead: the red figure runs at us
             (WIDE, 'Gary', None, dict(fixed=((QX - 1.5, -1.0, 3.6), (QX + 3.5, 3.8, .6), 22)))],    # high: he passes the lamppost, the kids chase behind
    'L05a': [(TRACK, 'Mir', None), (WIDE, 'KC', None, dict(fixed=((QX - 3.4, 1.4, 1.0), (QX + .8, 2.4, .9), 22)))],  # 2026-12-12: low front lens on the tackle (auto cam sat under the snow at f864; tested on a copy)
    'L05b': [(TRACK, 'Gary', None), (WIDE, 'Mir', None)], 'L05c': [(TRACK, 'Gary', None)],
    'L06': [(TRACK, 'Mir', None)], 'L06b': [(WIDE, 'Michael', None), (OTS, 'KC', 'Michael')],
    'L07': [(TRACK, 'KC', None), (WIDE, 'KC', None)],
    # 2026-12-12 story clarity: the roof beats were filmed on the wrong kid (the slide and the save were on Mir). Hand-placed lenses,
    # prototyped as stills on a copy of the blend (scratchpad lens34 rounds 1-4), like ep35's L06b/L06c.
    'L07b': [(TRACK, 'Michael', None, dict(fixed=((RX - .2, -8.6, 2.6), (RX - 1.2, -1.5, .8), 22))),    # from the edge: they land, Michael starts sliding at us
             (WIDE, 'Michael', None, dict(fixed=((RX - 3.2, -8.9, 1.3), (RX - 1.4, -4.5, .6), 20)))],   # at the parapet: he slides at us, KC sprints behind
    'L07c': [(TRACK, 'KC', None, dict(fixed=((RX + 1.5, -9.0, 2.2), (RX - 1.5, -4.5, .4), 20)))],      # from the edge: KC dives flat, book out to Michael
    'L08': [(WIDE, 'SantaFig', None, dict(fixed=((RX - 1.0, -7.8, 3.4), (RX + 3.0, 3.8, 1.8), 24)))],  # over the kids: the red figure by the chimney
    'L08b': [(TRACK, 'Mir', None), (WIDE, 'Mir', None)],  # 2026-12-12: 'Somebody aim me!' is Mir's line (was on Michael)
    'L08c': [(TRACK, 'KC', None)],  # KC's flash on his face (side-on lenses could not frame KC + the figure 8 m apart; tested on a copy)
    'L09a': [(TRACK, 'Mir', None), (WIDE, 'KC', None)],
    'L09b': [(TRACK, 'KC', None, dict(fixed=((RX - .2, -5.0, 1.4), (RX - .1, -2.6, 1.3), 24)))],      # low: the gold bell on the book under KC's face
    'L10a': [(TRACK, 'Michael', None)],
    'L10b': [(WIDE, 'Michael', None, dict(fixed=((RX + 2.0, 1.2, .5), (RX - .9, -2.9, 1.3), 32)))],  # from the untouched snow, kids looking up
}
HUD = [('B0_HOOK', 'FOOTPRINTS\n0'), ('B1_STAKES', 'SANTA\n500 FT'), ('flash_charge', 'FLASH\n999%'),
       ('B4_ROOF', 'ROOF\n40 FT UP'), ('REVEAL_FLASH', 'PIXELS\n0'), ('B7_TWIST', 'FOOTPRINTS\n0')]
SETS = {'roof': dict(kind='exterior', area=(RX - 8.5, RX + 8.5, -8, 8.5, 0)),
        'lounge': dict(kind='interior', area=(LX - 5.5, LX + 5.5, -6, 3.2, 0)),
        'quad': dict(kind='exterior', area=(QX - 18, QX + 18, -10, 13.5, 0))}


def effects(cast, c):
    glow = emit_mat('Flash white gold', rig.srgb('FFF6D6'), 12); gold = emit_mat('Sparkle gold', rig.srgb('FFD34D'), 8)
    snow = emit_mat('Snow burst white', rig.srgb('F4FAFF'), 2.5)
    spiral = empty('Hook sparkle spiral', c, (RX + 3.9, 4.6, 3.6))
    for i in range(28):
        a = i * math.tau / 28; r = 1.3 + .2 * math.sin(i)
        o = sphere('Spiral sparkle', c, .08, (r * math.cos(a), r * math.sin(a), (i - 14) * .12), gold, spiral, segs=8); o['noclip'] = True
    for f in range(1, 92, 3):
        A.key(spiral, 'rotation_euler', f, (0, 0, math.radians(f * 6)), 'LINEAR')
        A.key(spiral, 'location', f, (RX + 3.9, 4.6, 3.0 + f * .02), 'LINEAR')
    V.show_window(spiral, [(1, 120), (END - 3, END + 1)], END)
    hf = sphere('Hook camera flash', c, .5, (RX + .4, -2.0, 1.6), glow, segs=16); hf['noclip'] = True
    for f, s in ((1, .2), (6, 2.5), (14, .05)): A.key(hf, 'scale', f, (s, s, s), 'LINEAR')
    V.show_window(hf, [(1, 15)], END)
    mf = sphere('Misfire flash', c, .5, (QX + 3.0, -.3, 1.5), glow, segs=16); mf['noclip'] = True
    r0 = B['REHOOK']
    for f, s in ((r0, .3), (r0 + 4, 3.0), (r0 + 12, .05)): A.key(mf, 'scale', f, (s, s, s), 'LINEAR')
    V.show_window(mf, [(r0, r0 + 13)], END)
    rv = B['REVEAL_FLASH']
    big = sphere('Reveal flash', c, 1, (RX + 3.6, 4.3, 2.4), glow, segs=24); big['noclip'] = True
    for f, s in ((rv, .3), (rv + 4, 2.5), (rv + 10, .8), (rv + 14, .05)): A.key(big, 'scale', f, (s, s, s), 'LINEAR')
    V.show_window(big, [(rv, rv + 15)], END)
    rnd = random.Random(7)
    for i in range(40):
        sp = sphere('Reveal sparkle', c, .07, (0, 0, 0), gold, segs=8); sp['noclip'] = True
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(.2, 1.2))).normalized() * rnd.uniform(3, 6)
        A.key(sp, 'location', rv, (RX + 3.6, 4.3, 2.4), 'LINEAR'); A.key(sp, 'location', rv + 20, Vector((RX + 3.6, 4.3, 2.4)) + d, 'LINEAR')
        V.show_window(sp, [(rv, rv + 21)], END)
    trail = empty('Sparkle trail', c, (RX + 3.6, 6, 4))
    for i in range(24):
        o = sphere('Trail sparkle', c, .06, (i * .5, i * .4, i * .45), gold, trail, segs=8); o['noclip'] = True
    for f in range(at('L09b'), END - 3, 3):
        A.key(trail, 'location', f, (RX + 3.6 - (f - at('L09b')) * .03, 9 + (f - at('L09b')) * .05, 4 + (f - at('L09b')) * .04), 'LINEAR')
    V.show_window(trail, [(at('L09b'), END - 3)], END)
    ti = B['IMPACT_TACKLE']
    for i in range(30):
        o = sphere('Tackle snow burst', c, .09, (0, 0, 0), snow, segs=8); o['noclip'] = True
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(.4, 1.5))).normalized() * rnd.uniform(1, 2.2)
        org = Vector((QX + .5, 2.3, .3))
        for k in range(0, 19, 3):
            u = k / 18; A.key(o, 'location', ti - 2 + k, org + d * u + Vector((0, 0, -1.8 * u * u)), 'LINEAR')
        V.show_window(o, [(ti - 2, ti + 17)], END)
    for i in range(10):
        o = sphere('Rooftop bell glint', c, .12, (QX - 6 + i * 1.3, 15.3, 12.6 + (i % 2) * .3), gold, segs=8); o['noclip'] = True
        V.show_window(o, [(at('L06', .5) + i * 2, at('L06b', .8))], END)
    return spiral


def main():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene; V.render_settings(scene, END)
    V.sky(scene, '1D3C8F', '5E8FE0', 1.1)
    sun = bpy.data.lights.new('Moon sun', 'SUN'); sun.energy = 2.2; sun.color = (.82, .88, 1)
    so = bpy.data.objects.new('Moon sun', sun); scene.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(-30))
    roof_set(); lounge_set(); quad_set(); richer_sets()
    cast = new_cast(); mains = [n for n in cast if n not in EXTRAS]
    c = coll('EP34 props and effects')
    book = V.handprop(cast['KC'], 'L', 'KC Business Law', 'book')
    cam_mir = V.handprop(cast['Mir'], 'R', 'Mir quantum camera', 'camera')
    cam_kc = V.handprop(cast['KC'], 'R', 'KC takes the camera', 'camera')
    V.handprop(cast['MrM'], 'R', 'Mr M mug', 'mug')
    V.handprop(cast['Gary'], 'R', 'Gary coffee', 'coffee')
    bl = V.handprop(cast['KC'], 'L', 'Golden sleigh bell', 'bell'); bl.parent = book; bl.location = (-.06, -.17, -.2); bl.rotation_euler = (-math.pi / 2, 0, 0)
    nt = V.handprop(cast['KC'], 'L', 'Gold ink note', 'note'); nt.parent = book; nt.location = (.07, -.085, -.26)
    handoff = at('L08c', .3)
    PROP_WINDOWS = [(cam_mir, 'Mir', [(1, handoff), (END - 3, END + 1)]), (cam_kc, 'KC', [(handoff, END - 3)]),
                    (bl, 'KC', [(B['REVEAL_FLASH'], END - 3)]), (nt, 'KC', [(B['REVEAL_FLASH'], END - 3)])]
    segs = blocking(cast)
    perf = V.Perf(scene, fluid=True)  # Kendal: more fluid animation
    perf.panic = PANIC_WIN = [(at('L07b'), nxt('L07c'))]  # round 3: scared acting / faces while Michael slides off the icy roof edge
    windows = {n: [] for n in mains}
    for a, b, sid, moves in segs:
        line = next((r for r in P['lines'] if r['f0'] <= a < max(r['f1'], nxt(r['id']))), None)
        spk = WHO.get(line['speaker'], line['speaker']) if line else None
        perf.focus_name = spk; perf.focus = Vector(moves[spk]['p0']) if spk in moves else None  # heads turn to the speaker
        for n, mv in moves.items():
            perf.run(cast[n], a, b, mv, speaking=(n == spk and not line['vo']), seed=sum(map(ord, n)) + a)
            windows[n].append((a, b))
    V.secondary({n: cast[n] for n in mains}, END)  # KC's chain swings as a pendulum
    rv = B['REVEAL_FLASH']
    windows['SantaFig'] = [(a, min(b, rv + 4)) for a, b in windows['SantaFig'] if a < rv + 4]
    vis = {}
    for n in mains:
        vis[n] = windows[n] + ([(END - 3, END + 1)] if n in ('KC', 'Mir', 'Michael', 'SantaFig') else [])
        V.visibility(cast[n], vis[n], END)
    spiral = effects(cast, c)
    for n in EXTRAS: V.visibility(cast[n], [(END + 5, END + 6)], END)
    # 2026-12-12: prop windows keyed AFTER V.visibility - it re-keys every child of KC/Mir (hand props included), which showed the
    # golden bell + note on KC's book from frame 1 and spoiled the reveal. Each window is still clipped to its owner's visibility.
    for o, owner, w in PROP_WINDOWS:
        V.show_window(o, [(max(a, x), min(b, y)) for a, b in w for x, y in vis[owner] if max(a, x) < min(b, y)], END)
    H = V.sample_heads(scene, {n: cast[n] for n in mains}, END)
    shots = V.Shots(scene, cast, H, shakes=[(B['IMPACT_TACKLE'], .05), (B['REHOOK'], .04), (B['IMPACT_BOOST'], .045), (B['REVEAL_FLASH'], .07), (8, .03)])
    shots.kscale = 1.6  # Kendal: smoother, eased camera tracking (wider subject-track smoothing window)
    seg_set = lambda f: next(s for a, b, s, m in segs if a <= f < b)
    inwin = lambda n, f0, f1: any(x <= f0 and f1 <= y for x, y in windows.get(n, []))  # brief 3: contiguous-merge inwin reverted (placement test)
    for i, row in enumerate(P['lines']):
        a = row['f0'] if i else 1; b = nxt(row['id'])
        plan = SHOTS[row['id']]; cap = 45 if row['id'] == 'L01' else 72
        n = max(min(len(plan), (b - a) // 24), math.ceil((b - a) / cap), 1)
        cuts = [a + round((b - a) * k / n) for k in range(n + 1)]
        for k in range(n):
            st, subj, lis, *opt = plan[k % len(plan)]; opt = opt[0] if opt else {}  # 2026-12-12: optional dict(fixed=...) like ep35
            f0, f1 = cuts[k], cuts[k + 1]
            if opt.get('fixed') and shots.cov.shots and shots.cov.shots[-1]['style'] == st:  # a hand-placed lens takes whichever label
                st = TRACK if st == WIDE else WIDE  # the previous auto shot did not use (Coverage rule)
            if not inwin(subj, f0, f1):
                subj = next((m for m in ('KC', 'Mir', 'Michael', 'Gary', 'MrM') if inwin(m, f0, f1)), None)
                if subj is None:  # someone visible at the start, e.g. during the boost launches
                    subj = next(m for m in ('KC', 'Mir', 'Michael') if any(x <= f0 + 1 < y for x, y in windows[m]))
            shots.add(f0, f1, st, subj, row['id'] + ' ' + str(k + 1), listener=lis if lis and inwin(lis, f0, f1) else None,
                      set_id=seg_set(f0), stunt=row['id'] in ('L04b', 'L05a', 'L07', 'L07b', 'L07c'), allow_ecu=seg_set(f0) == 'lounge',
                      fixed=opt.get('fixed'))
    cov = shots.cov
    despike_cams(cov)  # 2026-12-12 Kendal 'camera glitches': 3-5 frame dips of the auto track path (0.4 m / 10 deg) removed before camera_fx
    V.camera_fx(scene, cov, END, panic=('L04b', 'L05a', 'L07b', 'L07c'), extra_shakes=[(B['IMPACT_GRAB'], .05)], footfalls=perf.footfalls)
    V.loop_to_opening(scene, cov, {n: cast[n] for n in mains}, END, keep_objects=[spiral])
    V.IMPACTS[:] = [B[k] for k in ('IMPACT_TACKLE', 'IMPACT_MISFIRE', 'IMPACT_BOOST', 'IMPACT_GRAB', 'REVEAL_FLASH') if k in B]
    rep = [] if os.environ.get('KC_PREVIEW_NO_EXTRAS') else V.place_extras_framed(scene, cov.shots, cast, {n: cast[n] for n in EXTRAS}, SETS, H, END, defer_verify=True)  # env flag only for quick look-dev stills; pipeline never sets it
    V.hitstop(cast, [B['IMPACT_TACKLE'], B['IMPACT_BOOST'], B['IMPACT_GRAB'], B['REVEAL_FLASH']], 3)  # round 3: big hits freeze 3 frames
    V.squash(cast, perf)
    _fc = scene.frame_current; scene.frame_set(0)  # 2026-12-12: size stakes labels with each camera's START lens (ECU push-in keys end at 1.16x; sized at the pushed lens the L02 1 label was 84 px < 86 at its first frame)
    V.hud(scene, coll('EP34 stakes HUD'), cov.shots, HUD, B, END, hold=45, plate=False); scene.frame_set(_fc)  # stakes card only ~2.5 s per change (Kendal: no title the whole time)
    faces = A.Faces({n: cast[n] for n in mains + list(EXTRAS)}, END)
    mood = {'L01': 5, 'L05a': 4, 'L06': 5, 'L06b': 5, 'L07b': 5, 'L08': 5, 'L08b': 4, 'L09a': 5, 'L09b': 5, 'L10a': 5, 'L10b': 5}
    faces.expr('SantaFig', 1, END, eyes=2, mouth=0); faces.expr('Gary', 1, END, eyes=2, mouth=8)
    for row in P['lines']:
        who = WHO.get(row['speaker'], row['speaker'])
        e = mood.get(row['id'], 0)
        for n in ('KC', 'Mir', 'Michael'): faces.expr(n, row['f0'], nxt(row['id']), eyes=e, mouth=5 if e == 5 else 0)
        faces.expr(who, row['f0'], row['f1'], eyes=2 if who == 'Gary' else e)
        faces.lipsync(who, str(AUD / row['file']), row['start'])
    V.react_faces(faces, segs, mains, skip=('Gary', 'SantaFig', 'Golem', 'Hulk', 'Officer'))
    V.danger_faces(faces, segs, mains, skip=('Gary', 'SantaFig', 'Golem', 'Hulk', 'Officer'), panic=PANIC_WIN)
    s4 = at('L04') + round((nxt('L04') - at('L04')) / 2)
    faces.expr('Michael', at('L04'), s4, eyes=6)  # 2026-12-12: clapback look while he points at Mir
    faces.finalize()
    if not os.environ.get('KC_PREVIEW_NO_EXTRAS'):  # extras verify AFTER faces exist (face/hair meshes can block the check's ray)
        rep += V.LAST_VERIFY()
        from kc import camsmooth_ep34; camsmooth_ep34.nudge_extra('ExtraNia', at('L07c'), nxt('L07c'), dx=-.7)  # 2026-12-12: KC's L07c slide ran into her arm (clipping f1522-1536)
    if os.environ.get('KC_PLACE_TEST'):  # scratch placement test only: print gaps, never save
        print('PLACETEST', [(r['shot'], r['placed']) for r in rep], flush=True); print('PLACEWHY', rep, flush=True); return
    # round 3 FX after the extras verify (so the verify's rays never see FX; fx_finalize then clears FX off every check ray)
    V.action_fx(scene, coll('EP34 action FX'), cast, perf, END, heavy=())
    V.fx_finalize(scene, cov, cast, END)
    V.pop_light(scene, [(RX, 7.6, -7.0), (LX, 4.1, -5.0), (QX + 3.0, 7.0, -2.0), (QX + 1.0, 14.0, 9.0)])  # night stays night: coloured rims + harder moon key
    scene_audio(scene, P, AUD, 'EP34')
    from kc.sets_ep08 import smooth_materials
    smooth_materials()
    # 2026-12-12 Kendal "enhance those backgrounds x300": env pass added LAST (after cameras/extras/faces/lights), like env_ep35.
    if not os.environ.get('KC_NO_ENV'):
        from kc import env_ep34
        env_ep34.build(scene, cov.shots, END, str(REPORT / 'env_guard.txt'))
    for name, frame in B.items(): scene.timeline_markers.new(name, frame=frame)
    meta = dict(spectacle_objects=['SantaFig_Root', 'Hook sparkle spiral'], exception_windows=[],
                sets=[dict(id=k, kind=v['kind']) for k, v in SETS.items()], vehicles=[], buildings=[dict(id='millerhall')])
    scene['qa_v21'] = json.dumps(meta)
    scene['episode'] = 'EP34'; scene['shots'] = json.dumps(cov.shots)
    from kc import camsmooth_ep34; camsmooth_ep34.apply(scene)  # 2026-12-12: final camera smoothing (stair-step/dip glitches); last camera step
    scene.frame_set(1); scene.camera = bpy.data.objects[cov.shots[0]['camera']]
    bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0
    if os.environ.get('KC_PREVIEW_NO_EXTRAS'):  # look-dev preview only: never touches the pipeline blend/report
        bpy.ops.wm.save_as_mainfile(filepath='/workspace/kc-renders/diag/ep34-preview.blend'); return
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'ep34.blend'))
    (REPORT / 'build.log').write_text(f'Built {END - 1} frames, {len(cov.shots)} shots; extras gaps {rep}', encoding='utf-8')


if __name__ == '__main__':
    try: main()
    except Exception:
        (REPORT / 'build.log').write_text(traceback.format_exc(), encoding='utf-8'); raise
