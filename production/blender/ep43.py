"""EP43 Never Wear Mrs. Claus's Ugly Sweaters: Wayne hands out cursed knitwear, everybody becomes whatever is stitched on the front
(reindeer Michael, snowman Mir, candy-cane Caldie, ten-foot yeti Wayne), the hallway mail-cart chase, KC slides between the yeti's legs,
hooks the loose thread on the cart and the sweater unravels row by row. Sets are the EP39 lounge and hallway (imported, not copied).
Structure follows ep39.py. No overlay text (EP38+ rule)."""
import json, math, os, random, sys, traceback
from pathlib import Path
import bpy
from mathutils import Vector, Matrix, Euler
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kc import anim as A, rig
from kc import v21_show as V
from kc.v21_show import tag, string_lights, FRONT
from kc.camera_ep12 import WIDE, ECU, TRACK, OTS
from kc.util import box, coll, cyl, sphere, empty, emit_mat
from kc.sets_ep04 import color, light, solid
from kc.sets_ep06 import label
from ep12 import scene_audio
import ep39 as E39
from ep39 import face, smooth, root_keys, line_pts

ROOT = HERE.parents[1]; AUD = ROOT / 'Audio/EP43'; REPORT = HERE / 'renders/EP43'
REPORT.mkdir(parents=True, exist_ok=True)
P = json.loads((AUD / 'timeline.json').read_text(encoding='utf-8')); END = P['end']
ROWS = {r['id']: r for r in P['lines']}; B = P['beats']
WHO = {'Yeti Wayne': 'Yeti'}
def at(lid, t=0): r = ROWS[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
def nxt(lid):
    ids = [r['id'] for r in P['lines']]; i = ids.index(lid)
    return P['lines'][i + 1]['f0'] if i + 1 < len(ids) else END - 3
def lerp(a, b, t): return a + (b - a) * t

HX, HW = 40., 2.9
TY = 2.1                                # yeti Wayne: 3.4 m with his horns
HOOK = nxt('L01'); LOOP = (END - 3, END + 1)
NOSE, SNOW, CANE, GROW, TOP = B['POP_NOSE'], B['POP_SNOW'], B['POP_CANE'], B['IMPACT_GROW'], B['IMPACT_TOP']
FLIP, DOORS, ROAR, SLIDE, PULL, LAND = B['IMPACT_COUCH'], B['IMPACT_DOORS'], B['IMPACT_ROAR'], B['IMPACT_SLIDE'], B['IMPACT_PULL'], B['IMPACT_LAND']
HEADPOP, SHADOW = B['HEADPOP'], B['SHADOW']
DRESS_MIK, DRESS_MIR = at('L02b', .42), at('L02b', .58)
PX = (at('L12', .03), at('L12', .12), at('L12', .21))      # KC yanks Michael's, Mir's, Caldie's last thread
THREAD = 'FFC21A'                       # the loose thread is always the same gold yarn
# ---- lounge spots
CAL0, CAL1, WAY1, WAY3, MIK0, MIR0, KC0 = (.35, -2.5), (3.5, -.9), (-.2, -1.5), (-.5, 1.4), (-2.15, -1.5), (-3.6, -1.0), (1.85, -1.4)
MIKS = (-1.85, -1.5)
SK, SK2 = (-.2, -3.05), (3.7, -.5)      # the red sack
ROD = (2.9, 5.45, 3.78)                 # curtain rod Caldie hooks onto
YF, YT = (-3.1, .9), (3.45, -1.6)       # yeti at the couch, yeti at the cookie table
COUCH1 = (1.9, -5.05)                   # where the couch lands
# ---- hallway spots
CARTX, MIKX = HX + .12, HX - .3
DOORY = 17.0
K10, YSTOP, KOUT = (HX + .1, 8.9), (HX, 11.0), (HX + 1.1, 14.0)
MPARK = 4.25                            # Michael's y while the cart is parked
TER9 = (HX + 2.2, 5.0)
YROAR = (HX + .2, 5.9)
GAP = 2.05                              # cart centre behind Michael


# ------------------------------------------------------------------ sets (additions to the EP39 ones)
def lounge_extras(c):
    red = color('Curtain red', 'C1121F'); brass = color('Rod brass', 'E0A526', metal=.6, rough=.3)
    for wx in (-4.0, 3.0):
        o = [cyl('Curtain rod', c, .045, 3.5, (wx, ROD[1], ROD[2]), brass, axis='X')] + [sphere('Curtain rod ball', c, .09, (wx + s * 1.75, ROD[1], ROD[2]), brass, segs=10) for s in (-1, 1)]
        for s in (-1, 1):
            for k in range(4): o.append(box('Curtain fold', c, (.13, .1 + .05 * (k % 2), 2.75), (wx + s * (1.66 - .13 * k), ROD[1] + .18, 2.36), red))
        for x in o: x['noclip'] = True
        tag(o, 'lounge', 'wall_detail', 'curtains')
    b = []
    for k, h in enumerate(('E63946', '1B7F5B', 'FFD23F', '3A86FF', 'E63946', '1B7F5B', 'FFD23F')):   # party bunting on the front of the beam
        b.append(V.cone('Party bunting', c, .16, .005, .3, (-3.9 + 1.3 * k, -.95, 4.5), color('Bunting ' + h, h))); b[-1].rotation_euler = (math.pi, 0, 0)
    for x in b: x['noclip'] = True
    tag(b, 'lounge', 'dressing', 'party-bunting')


def hall_extras(c):
    """The yeti is taller than the EP39 ceiling decorations: those strings move up against the ceiling and the ornaments to the walls."""
    for o in list(bpy.data.collections['EP39 hall'].objects if 'EP39 hall' in bpy.data.collections else c.objects):
        if o.name.startswith('Hall ornament') or (o.name.startswith('String bulb') and abs(o.location.x - HX) < HW - .4): bpy.data.objects.remove(o, do_unlink=True)
    cols = ('E63946', 'FFD23F', '2EC4B6', '3A86FF', 'FF70A6'); hb = []; white = color('Hall trim', 'FFFFFF')
    for k in range(13):
        y = -6.5 + 2 * k; hb += string_lights(c, (HX - HW, y, 3.69), (HX + HW, y, 3.69), n=12, sag=.05)
        for j, s in enumerate((-1, 1)):
            d = .3 + .16 * ((k + j) % 3)
            hb += [cyl('Hall ornament string', c, .007, d, (HX + 2.66 * s, y + 1, 3.7 - d / 2), white, verts=5), sphere('Hall ornament', c, .12, (HX + 2.66 * s, y + 1, 3.6 - d), color('Ornament ' + cols[(k + j) % 5], cols[(k + j) % 5], rough=.25), segs=12)]
    for o in hb: o['noclip'] = True
    tag(hb, 'hall', 'dressing', 'hall-ceiling-decor')
    red = color('Hall end red', 'B5172B'); gold = color('Sign gold', 'F4D35E')
    for s in (-1, 1): tag(solid('Double door wall', c, (1.05, .22, 3.7), (HX + 2.4 * s, DOORY, 1.85), red), 'hall', 'wall_surface', None)
    fr = [box('Double door jamb', c, (.1, .3, 3.6), (HX + 1.9 * s, DOORY, 1.8), gold) for s in (-1, 1)] + [box('Double door header', c, (3.8, .3, .1), (HX, DOORY, 3.66), gold)]
    for o in fr: o['noclip'] = True
    tag(fr, 'hall', 'wall_detail', 'double-door-frame')
    # Terry's open doorway (right wall, y 5.0)
    X = HX + HW - .09
    tw = [box('Terry doorway', c, (.06, 1.22, 2.42), (X, 5.0, 1.22), emit_mat('Terry room glow', rig.srgb('FFB45E'), 1.1)), box('Terry room poster', c, (.07, .5, .7), (X, 4.75, 1.75), color('Terry poster', 'CF2A2F')),
          box('Terry room lamp', c, (.07, .22, .22), (X, 5.35, 1.55), emit_mat('Terry lamp', rig.srgb('FFF0C0'), 4))]
    for o in tw: o['noclip'] = True
    tag(tw, 'hall', 'wall_detail', 'terry-doorway')


def door_panels(c):
    """the double doors the yeti blows off their hinges at L08"""
    rnd = random.Random(8); blue = color('Double door blue', '2E6FD0'); glass = emit_mat('Double door glass', rig.srgb('CFEFFF'), 1.2); brass = color('Rod brass', 'E0A526', metal=.6, rough=.3)
    for s in (-1, 1):
        e = empty('Double door %d' % s, c, (HX + .92 * s, DOORY, 1.75))
        box('Door leaf', c, (1.8, .09, 3.45), (0, 0, 0), blue, e); box('Door leaf window', c, (.7, .11, .9), (0, 0, .7), glass, e); box('Door leaf bar', c, (1.2, .16, .1), (0, -.06, -.35), brass, e)
        rest = Vector((HX + 1.75 * s, 13.6 + .9 * s, .09))
        A.key(e, 'location', at('L08'), (HX + .92 * s, DOORY, 1.75), 'CONSTANT'); A.key(e, 'rotation_euler', at('L08'), (0, 0, 0), 'CONSTANT')
        for k in range(0, 23):
            u = k / 22; p = Vector((HX + .92 * s, DOORY, 1.75)).lerp(rest, u) + Vector((.5 * s * math.sin(math.pi * u), 0, 1.0 * math.sin(math.pi * u) * (1 - .4 * u)))
            A.key(e, 'location', DOORS + k, p, 'LINEAR'); A.key(e, 'rotation_euler', DOORS + k, (-(math.pi / 2 + math.tau * .5 * 2) * u, 0, .5 * s * u), 'LINEAR')
        for o in [e, *e.children_recursive]: o['noclip'] = True
        V.show_window(e, [(at('L08'), nxt('L08c'))], END)
    for i in range(26):
        h = ('2E6FD0', 'CFEFFF', 'F4D35E')[i % 3]; o = box('Door splinter', c, (rnd.uniform(.06, .26), .05, rnd.uniform(.1, .5)), (0, 0, 0), color('Splinter ' + h, h), bevel=0); o['noclip'] = True
        p0 = Vector((HX + rnd.uniform(-1.6, 1.6), DOORY - .1, rnd.uniform(.4, 3.2))); v = Vector((rnd.uniform(-1.6, 1.6), -rnd.uniform(4, 11), rnd.uniform(.5, 4)))
        for k in range(0, 27, 2):
            t = k / 30; q = p0 + v * t + Vector((0, 0, -4.9 * t * t)); q.z = max(.04, q.z); q.x = max(HX - 2.7, min(HX + 2.7, q.x))
            A.key(o, 'location', DOORS + k, q, 'LINEAR'); A.key(o, 'rotation_euler', DOORS + k, (k * .4 * (1 if q.z > .05 else 0), k * .3, i), 'LINEAR')
        V.show_window(o, [(DOORS, DOORS + 27)], END)


# ------------------------------------------------------------------ sweaters
def sweater(c, act, n, base, trim, dots, emblem, rows=7, srows=4):
    """knitted rows over the rig's torso and sleeves; returns {'torso': [[objs] per row, bottom first], 'arms': [[objs] per row, cuff first], 'emblem': [objs]}"""
    hv = rig.CAST[n].get('heavy'); tw, td, ad = (.78, .42, .34) if hv else (.6, .3, .3); T = act['Torso']; h = .575 / rows
    bm, tm, dm = (color('Knit ' + x, x, rough=.95) for x in (base, trim, dots)); out = dict(torso=[], arms=[], emblem=[])
    pat = {0: tm, rows - 1: tm}
    for k in range(rows):
        z = .02 + h * (k + .5); hem = .075 if k == 0 else .05
        ob = [box(n + ' knit row', c, (tw + hem, td + hem, h + .001), (0, 0, z), pat.get(k, bm), T, bevel=.018)]
        if k in (1, rows - 2):
            for j in range(6):
                x = -tw * .42 + tw * .168 * j
                ob.append(box(n + ' knit stitch', c, (.04, .012, .04), (x, -(td + .05) / 2 - .002, z), dm, T, bevel=0, rot=(0, math.pi / 4, 0)))
        out['torso'].append(ob)
    out['torso'][-1].append(box(n + ' knit collar', c, (.3, td * .82, .07), (0, 0, .605), tm, T, bevel=.02))
    sh = .43 / srows
    for k in range(srows):
        ob = []
        for side in 'RL':
            z = -.43 + sh * (k + .5); hem = .06 if k == 0 else .036
            ob.append(box(n + ' knit sleeve', c, (.3 + hem, ad + hem, sh + .001), (0, 0, z), tm if k in (0, 2) else bm, act['Arm' + side], bevel=.016))
        out['arms'].append(ob)
    y = -(td + .05) / 2 - .008
    def disc(x, z, r, hexs, dy=0, sx=1, sz=1): o = cyl(n + ' emblem', c, r, .014, (x, y - dy, z), color('Emblem ' + hexs, hexs), T, axis='Y', verts=20); o.scale = (sx, 1, sz); out['emblem'].append(o)
    def bar(x, z, w, hh, hexs, dy=0, rot=0): out['emblem'].append(box(n + ' emblem', c, (w, .014, hh), (x, y - dy, z), color('Emblem ' + hexs, hexs), T, bevel=0, rot=(0, rot, 0)))
    emblem(disc, bar)
    # the loose thread on the left cuff
    e = empty(n + ' loose thread', c, (.1, -ad / 2 - .03, -.41), act['ArmL'])
    cu = bpy.data.curves.new(n + ' thread curve', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .016; cu.bevel_resolution = 2; sp = cu.splines.new('NURBS'); pts = [(0, 0, 0), (.03, -.02, -.07), (-.04, -.02, -.15), (.05, -.02, -.23), (-.03, -.02, -.31), (.06, -.02, -.37), (.02, -.02, -.4)]
    sp.points.add(len(pts) - 1); sp.order_u = 3; sp.use_endpoint_u = True
    for q, p in zip(sp.points, pts): q.co = (*p, 1)
    o = bpy.data.objects.new(n + ' thread', cu); c.objects.link(o); o.parent = e; cu.materials.append(emit_mat('Loose thread gold', rig.srgb(THREAD), 1.1)); o['noclip'] = True
    out['thread'] = e
    return out


def sweater_objs(s): return [o for k in ('torso', 'arms') for r in s[k] for o in r] + s['emblem']


def em_deer(disc, bar):
    disc(0, .27, .105, '8A5A2B'); disc(0, .215, .07, 'C89B66', .004); disc(0, .205, .04, 'FF2020', .012)
    for s in (-1, 1): disc(.045 * s, .3, .018, '15100C', .006); bar(.1 * s, .41, .022, .14, 'F2D9A8', 0, .35 * s); bar(.145 * s, .43, .02, .08, 'F2D9A8', .003, -.7 * s); bar(.12 * s, .345, .07, .035, '8A5A2B', .002, -.3 * s)
def em_snowman(disc, bar):
    disc(0, .2, .115, 'FFFFFF'); disc(0, .35, .08, 'FFFFFF', .004); bar(0, .43, .15, .02, '15100C', .006); bar(0, .47, .09, .07, '15100C', .005); bar(.02, .345, .06, .02, 'FF7A00', .012)
    for s in (-1, 1): disc(.03 * s, .37, .012, '15100C', .01)
    for k in range(2): disc(0, .17 + .06 * k, .013, '15100C', .01)
def em_cane(disc, bar):
    for k in range(7): bar(-.05, .12 + .045 * k, .06, .044, ('E31B2E', 'FFFFFF')[k % 2], 0)
    for k in range(6): a = math.pi - k * math.pi / 5; bar(.025 + .075 * math.cos(a), .44 + .075 * math.sin(a), .05, .06, ('E31B2E', 'FFFFFF')[(k + 1) % 2], .002, math.pi / 2 - a)
def em_yeti(disc, bar):
    disc(0, .29, .17, 'FFFFFF'); disc(0, .28, .12, '7CC4F0', .004)
    for s in (-1, 1): disc(.05 * s, .32, .026, 'FFFFFF', .008); disc(.05 * s, .32, .012, '15100C', .014); bar(.15 * s, .44, .04, .1, '4B6B8A', 0, .5 * s); bar(.035 * s, .22, .03, .045, 'FFFFFF', .014)
    bar(0, .235, .13, .03, '15100C', .008)
def em_rex(disc, bar):
    bar(.02, .36, .2, .12, '2FA84F'); bar(-.11, .33, .13, .06, '2FA84F', .002); bar(-.1, .275, .14, .035, '2FA84F', .002); bar(.06, .22, .16, .2, '2FA84F', .003); bar(.16, .16, .16, .05, '2FA84F', .001, .4); bar(-.04, .23, .07, .025, '2FA84F', .004)
    for k in range(4): bar(-.155 + .035 * k, .302, .016, .026, 'FFFFFF', .006)
    disc(0, .385, .017, 'FFE600', .006); bar(.03, .1, .05, .06, '2FA84F', .003); bar(.11, .1, .05, .06, '2FA84F', .003)


# ------------------------------------------------------------------ cast
def body_objs(act):
    """everything on the rig except the head and the empties"""
    out = []
    for p in ('Torso', 'LegR', 'LegL'):
        st = [act[p]]
        while st:
            o = st.pop()
            if o is act['Head']: continue
            st += list(o.children)
            if o.type != 'EMPTY': out.append(o)
    return out


def new_cast():
    fur = rig.srgb('E4F1FF')
    rig.SKIN['Yeti'] = rig.SKIN['Wayne']
    rig.CAST['Yeti'] = dict(rig.CAST['Wayne'], shirt=fur, pants=fur, pants_kind='fuzz', sleeves='long', lanyard=False, cuffs=None, shoes=rig.srgb('8CCBF5'), sole=rig.srgb('5FA6DB'), tall=TY)
    cast = V.build_cast(['KC', 'Mir', 'Michael', 'Wayne', 'Caldie', 'Terry', 'Yeti'], {})
    X = {}
    for n, a in cast.items(): X[n + ' body'] = body_objs(a)
    cc = lambda n: cast[n]['Root'].users_collection[0]
    X['hood'] = [o for o in X['Caldie body'] if o.parent is cast['Caldie']['Torso'] and o.name != 'Caldie_TorsoMesh']
    X['sw Michael'] = sweater(cc('Michael'), cast['Michael'], 'Michael', '1B7F4B', 'E63946', 'FFF4DB', em_deer)
    X['sw Mir'] = sweater(cc('Mir'), cast['Mir'], 'Mir', '2F6FDE', 'FFFFFF', 'FFD23F', em_snowman)
    X['sw Caldie'] = sweater(cc('Caldie'), cast['Caldie'], 'Caldie', '1FA34A', 'FFFFFF', 'E63946', em_cane)
    X['sw Wayne'] = sweater(cc('Wayne'), cast['Wayne'], 'Wayne', 'D62839', 'FFF4DB', '1B7F4B', em_yeti, 8, 5)
    X['sw Terry'] = sweater(cc('Terry'), cast['Terry'], 'Terry', '7B2CBF', 'FFD23F', 'FF70A6', em_rex)
    # ---- the yeti
    g = cast['Yeti']; c = cc('Yeti'); X['sw Yeti'] = sweater(c, g, 'Yeti', 'D62839', 'FFF4DB', '1B7F4B', em_yeti, 8, 5)
    fm = color('Yeti fur', 'E4F1FF', rough=.95); fs = color('Yeti fur shade', 'B9D9F5', rough=.95); ice = color('Yeti ice', '7CC4F0', rough=.5); horn = color('Yeti horn', '3F5C7A', rough=.5); tooth = color('Yeti tooth', 'FFFFFF')
    rnd = random.Random(43)
    def tuft(par, loc, d, L=.13, r=.045, m=None):
        o = V.cone('Yeti tuft', c, r, .004, L, loc, m or (fm if rnd.random() < .62 else fs)); o.parent = par; o.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); o['noclip'] = True; return o
    for side, s in (('R', -1), ('L', 1)):
        box('Yeti mitt', c, (.34, .38, .2), (0, 0, -.5), ice, g['Arm' + side], bevel=.06)
        for k in range(3): tuft(g['Arm' + side], (-.1 + .1 * k, -.14, -.62), (0, -.35, -1), .1, .035, tooth)
        box('Yeti foot', c, (.4, .56, .16), (0, -.05, -.515), ice, g['Leg' + side], bevel=.05)
        for k in range(3): tuft(g['Leg' + side], (-.12 + .12 * k, -.34, -.54), (0, -1, -.15), .1, .035, tooth)
        for k in range(14): a = rnd.uniform(0, math.tau); z = rnd.uniform(-.4, -.08); tuft(g['Leg' + side], (.195 * math.cos(a) * 1.02, .21 * math.sin(a) * 1.05, z), (math.cos(a) * .7, math.sin(a) * .7, -1), .16, .055)
        for k in range(7): a = k * math.tau / 7; tuft(g['Arm' + side], (.165 * math.cos(a), .185 * math.sin(a), -.42), (math.cos(a) * .8, math.sin(a) * .8, -1), .14, .05)
        for k in range(5): tuft(g['Arm' + side], (-.14 + .07 * k, -.1 + .05 * (k % 3), .0), (s * .5, 0, 1), .13, .05)
        o = V.cone('Yeti horn', c, .06, .006, .22, (.17 * s, .0, .44), horn); o.parent = g['Head']; o.rotation_euler = (0, .55 * s, 0)
        o = V.cone('Yeti tusk', c, .022, .003, .075, (.065 * s, -.2, .1), tooth); o.parent = g['Head']
    for k in range(18): a = k * math.tau / 18; tuft(g['Torso'], (.3 * math.cos(a), .18 * math.sin(a) + .01, .6), (math.cos(a) * 1.2, math.sin(a) * 1.2, .55), .17, .06)
    for k in range(16): a = k * math.tau / 16; tuft(g['Torso'], (.37 * math.cos(a), .2 * math.sin(a), .0), (math.cos(a) * .55, math.sin(a) * .55, -1), .17, .06)
    # fur bursting out of Wayne's collar just before he grows
    w = cast['Wayne']; wc = cc('Wayne'); X['burst'] = []
    for k in range(16):
        a = k * math.tau / 16; o = V.cone('Wayne fur burst', wc, .05, .004, .2, (.2 * math.cos(a), .15 * math.sin(a), .6), fm); o.parent = w['Torso']; o.rotation_euler = Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, .7)).to_track_quat('Z', 'Y').to_euler(); o['noclip'] = True; X['burst'].append(o)
    tu = empty('Wayne last tuft', wc, (.02, .0, .44), w['Head']); X['tuft'] = tu
    for k in range(6): a = k * math.tau / 6; o = V.cone('Wayne last tuft fur', wc, .05, .004, .2, (.04 * math.cos(a), .04 * math.sin(a), .02), fm); o.parent = tu; o.rotation_euler = (math.sin(a) * -.45, math.cos(a) * .45, 0); o['noclip'] = True
    # ---- reindeer Michael
    m = cast['Michael']; c = cc('Michael'); horn = color('Antler tan', 'E0B877'); br = color('Deer brown', '7A4A24'); hoof = color('Hoof dark', '2A1A10')
    D = empty('Michael antlers', c, (0, .03, .5), m['Head']); X['deer'] = [D]
    for s in (-1, 1):
        box('Antler', c, (.05, .05, .3), (.17 * s, 0, .16), horn, D, rot=(0, .45 * s, 0)); box('Antler', c, (.045, .045, .24), (.3 * s, 0, .37), horn, D, rot=(0, -.1 * s, 0))
        box('Antler', c, (.04, .04, .2), (.33 * s, -.02, .26), horn, D, rot=(0, 1.05 * s, 0)); box('Antler', c, (.04, .04, .17), (.17 * s, -.02, .31), horn, D, rot=(0, -.6 * s, 0)); box('Antler', c, (.035, .035, .14), (.38 * s, 0, .44), horn, D, rot=(0, .8 * s, 0))
        o = box('Deer ear', c, (.2, .04, .1), (.34 * s, -.02, -.13), br, D, rot=(0, -.35 * s, 0))
    N = empty('Michael nose', c, (0, -.235, .17), m['Head']); sphere('Red nose', c, .062, (0, 0, 0), emit_mat('Red nose glow', rig.srgb('FF1010'), 7), N, segs=14); X['deer'].append(N)
    for p in ('ArmR', 'ArmL'): X['deer'].append(box('Michael hoof', c, (.33, .33, .17), (0, 0, -.525), hoof, m[p], bevel=.03))
    for p in ('LegR', 'LegL'): X['deer'].append(box('Michael hoof', c, (.315, .33, .14), (0, 0, -.528), hoof, m[p], bevel=.03))
    nl = bpy.data.lights.new('Nose light', 'POINT'); nl.color = (1, .08, .05); nl.shadow_soft_size = .1; X['noselight'] = nl; no = bpy.data.objects.new('Nose light', nl); c.objects.link(no); no.parent = m['Head']; no.location = (0, -.42, .17)
    # ---- snowman Mir (head stays)
    m = cast['Mir']; c = cc('Mir'); snow = color('Snowman white', 'F3F8FF', rough=.85); coal = color('Coal', '14161A'); stick = color('Stick', '6B4423'); sc = color('Snow scarf', 'E63946')
    S0 = empty('Mir snow base', c, (0, 0, 0), m['Root']); sphere('Snow ball', c, .42, (0, 0, .4), snow, S0, segs=24); S1 = empty('Mir snow chest', c, (0, 0, 0), m['Torso']); sphere('Snow ball', c, .33, (0, 0, .3), snow, S1, segs=24)
    X['snow'] = [S0, S1]
    for k in range(3): sphere('Coal button', c, .034, (0, -.32 + .015 * abs(k - 1), .18 + .11 * k), coal, S1, segs=8)
    rig.torus('Snow scarf', c, .19, .055, (0, 0, .585), sc, S1); box('Snow scarf tail', c, (.11, .05, .3), (.14, -.27, .45), sc, S1, rot=(.25, .15, 0))
    for side, s in (('R', -1), ('L', 1)):
        e = empty('Mir stick ' + side, c, (0, 0, 0), m['Arm' + side]); X['snow'].append(e); e.location = (-.12 * s, 0, -.12)
        cyl('Stick arm', c, .026, .66, (0, 0, -.3), stick, e, verts=7)
        for k in (-1, 1): cyl('Stick finger', c, .016, .18, (.05 * k, 0, -.66), stick, e, verts=6, rot=(0, .6 * -k, 0))
    # ---- candy-cane Caldie (head stays)
    m = cast['Caldie']; c = cc('Caldie'); r_, w_ = color('Cane red', 'E31B2E', rough=.25), color('Cane white', 'FFFFFF', rough=.25); K = empty('Caldie cane', c, (0, 0, 0), m['Root']); X['cane'] = [K]
    for k in range(11): cyl('Cane ring', c, .18, .108, (0, 0, .055 + .108 * k), (r_, w_)[k % 2], K, verts=24)
    for k in range(5): cyl('Cane ring', c, .085, .13, (0, .255, 1.12 + .125 * k), (r_, w_)[(k + 1) % 2], K, verts=18)
    cyl('Cane foot', c, .085, .2, (0, .2, 1.12), w_, K, axis='Y', verts=18)
    for k in range(9): a = math.pi - k * math.pi / 8; cyl('Cane ring', c, .085, .115, (0, .515 + .26 * math.cos(a), 1.74 + .26 * math.sin(a)), (r_, w_)[k % 2], K, verts=18, rot=(a - math.pi, 0, 0))
    # ---- Terry: Santa hat until the roar
    m = cast['Terry']; c = cc('Terry'); H = empty('Terry hat', c, (0, 0, .33), m['Head']); X['hat'] = H
    santa_hat(c, H); X['locs'] = [o for o in bpy.data.objects if o.name.startswith('Terry_LocUp')]
    for n, x in cast.items(): V.mark_actor(x, n)
    return cast, X


def santa_hat(c, H):
    red, wh = color('Santa hat red', 'D5101F'), color('Santa hat fur', 'FFFFFF')
    cyl('Santa hat', c, .215, .44, (0, 0, .2), red, H, r2=.03); cyl('Santa hat brim', c, .24, .08, (0, 0, .0), wh, H); sphere('Santa hat ball', c, .065, (0, 0, .44), wh, H, segs=10)


# ------------------------------------------------------------------ blocking
RIDES = []                              # (f0, f1, Michael y0, Michael y1) while the cart rolls
CLAW = dict(ArmR=(-112, -8, 0), ArmL=(-92, 10, 0))


def blocking():
    S = []; L = lambda p: (p[0], p[1], 0)
    st = lambda p, q=None, yaw=None, **k: dict(kind=k.pop('kind', 'stand'), p0=L(p), yaw=yaw if yaw is not None else (face(p, q) if q else 0), **k)
    go = lambda kind, p, q, **k: dict(kind=kind, p0=L(p), p1=L(q), **k)
    def ride(a, b, y0, y1, yeti=None, kc=None, kind='sprint', extra=None):
        """Michael gallops y0 -> y1; the cart (and everybody on it) is re-keyed from his root afterwards"""
        RIDES.append((a, b, y0, y1)); m = dict(Michael=go(kind, (MIKX, y0), (MIKX, y1), linear=True) if abs(y1 - y0) > .2 else st((MIKX, y0)),
                                                Mir=st((CARTX + .4, y0 + GAP), yaw=8, pose=dict(ArmR=(-70, 55, 0), ArmL=(-110, -40, 0))), Caldie=st((CARTX - .5, y0 + GAP), yaw=0, pose=dict(Torso=(0, 0, 0))))
        if kc is not False: m['KC'] = st((CARTX, y0 + GAP), yaw=(kc or {}).get('yaw', 0), pose=(kc or {}).get('pose', dict(ArmR=(-150, -18, 0), ArmL=(-32, 28, 0), Torso=(12, 0, 0))))
        if yeti: m['Yeti'] = yeti
        m.update(extra or {}); S.append((a, b, 'hall', m))
    ych = lambda y0, y1, **k: go('sprint', (HX, y0), (HX, y1), linear=True, ay=10, pose=dict(CLAW), **k)
    # ---- L01 hook (flash-forward): the hallway chase
    h1 = 70
    ride(1, h1, 10.5, -2.3, ych(15.6, 2.8)); ride(h1, HOOK, 10.5, -2.3, ych(15.4, 2.6))
    # ---- L02 the party: Caldie spins in, everyone dances
    c1, c2 = at('L02', .3), at('L02', .62)
    dance = lambda p, yaw, k: st(p, yaw=yaw, pose=dict(ArmR=((-150, -24, 0), (-60, 30, 0), (-118, -10, 0))[k], ArmL=((-60, -28, 0), (-148, 22, 0), (-118, 10, 0))[k]))
    party = lambda: dict(KC=dance(KC0, -8, 1), Michael=st(MIK0, yaw=14, pose=dict(ArmR=(-22, 18, 0), ArmL=(-70, -24, 0))), Mir=dance(MIR0, 22, 0), Wayne=st(WAY3, yaw=4, pose=dict(ArmR=(-112, 18, 0))))
    S.append((at('L02'), c1, 'lounge', dict(party(), Caldie=go('run', (.05, .15), CAL0))))
    S.append((c1, c2, 'lounge', dict(party(), Caldie=st(CAL0, yaw=0, pose=dict(ArmR=(-118, -34, 0), ArmL=(-118, 34, 0))))))
    S.append((c2, nxt('L02'), 'lounge', dict(party(), Caldie=st(CAL0, yaw=6, pose=dict(ArmR=(-40, 40, 0), ArmL=(-78, -40, 0))))))
    # ---- L02b Wayne dumps the glowing sack
    d1 = at('L02b', .14)
    catch = dict(ArmR=(-120, 14, 0), ArmL=(-120, -14, 0))
    base = lambda q, **k: dict(dict(KC=st(KC0, q), Michael=st(MIK0, q), Mir=st(MIR0, q), Caldie=st(CAL1, q)), **k)
    S.append((at('L02b'), d1, 'lounge', base(WAY1, Wayne=go('walk', (-.35, -1.15), WAY1, yaw=0, pose=dict(ArmR=(-120, 6, 0), ArmL=(-120, -6, 0))))))
    S.append((d1, nxt('L02b'), 'lounge', base(WAY1, Wayne=st(WAY1, yaw=0, pose=dict(ArmR=(-86, -46, 0), ArmL=(-52, 46, 0))), Michael=st(MIK0, WAY1, pose=dict(catch)), Mir=st(MIR0, WAY1, pose=dict(catch)), KC=st(KC0, WAY1, pose=dict(ArmR=(-84, 18, 0), ArmL=(-84, -18, 0))))))
    # ---- L03 the loose thread on Michael's sleeve; L03b Wayne slaps the hand away, same thread on his own sleeve
    hold_kc = dict(ArmR=(-70, 16, 0), ArmL=(-70, -16, 0)); WAYS = (.1, -1.5); slap = at('L03b', .10)
    MIKY = 8
    S.append((at('L03'), nxt('L03'), 'lounge', dict(KC=st(KC0, MIK0, pose=hold_kc), Mir=st(MIR0, MIK0), Caldie=st(CAL1, MIK0), Wayne=st((.0, -1.45), MIK0), Michael=st(MIKS, yaw=MIKY, pose=dict(ArmL=(-86, -6, 22), ArmR=(-60, 0, 34), Head=(4, 0, 10))))))
    S.append((at('L03b'), slap + 8, 'lounge', dict(KC=st(KC0, MIK0, pose=hold_kc), Mir=st(MIR0, MIK0), Caldie=st(CAL1, MIK0), Wayne=dict(kind='swing', p0=L(WAYS), yaw=face(WAYS, MIKS), side='R', impact=slap, hold=2), Michael=dict(kind='flinch', p0=L(MIKS), yaw=40, at=slap - at('L03b')))))
    S.append((slap + 8, nxt('L03b'), 'lounge', dict(KC=st(KC0, MIK0, pose=hold_kc), Mir=st(MIR0, WAYS), Caldie=st(CAL1, WAYS), Wayne=st(WAYS, yaw=-14, pose=dict(ArmL=(-70, 30, 0), ArmR=(-35, -30, 0))), Michael=st(MIKS, yaw=8, pose=dict(ArmR=(-60, 10, 50), ArmL=(-55, 0, -50))))))
    # ---- L04 Mir cackles; Wayne strolls to the back for a cookie
    S.append((at('L04'), nxt('L04'), 'lounge', dict(KC=st(KC0, MIR0, pose=hold_kc), Mir=st(MIR0, yaw=34, pose=dict(ArmR=(-95, 22, 0), ArmL=(-45, 0, -46))), Caldie=st(CAL1, MIR0), Wayne=go('walk', WAYS, WAY3), Michael=st(MIKS, MIR0))))
    cook = dict(ArmR=(-112, 18, 0)); way = lambda q=None: st(WAY3, yaw=6, pose=dict(cook))
    S.append((at('L04b'), NOSE, 'lounge', dict(KC=st(KC0, MIKS, pose=hold_kc), Mir=st(MIR0, MIKS), Caldie=st(CAL1, MIKS), Wayne=way(), Michael=st(MIKS, yaw=-22, pose=dict(ArmR=(-62, -34, 0))))))
    S.append((NOSE, SNOW, 'lounge', dict(KC=st(KC0, MIKS, pose=hold_kc), Mir=st(MIR0, MIKS, pose=dict(ArmR=(-70, 10, 0), ArmL=(-70, -10, 0))), Caldie=st(CAL1, MIKS), Wayne=way(), Michael=st(MIKS, yaw=4, pose=dict(ArmR=(-146, -12, 0), ArmL=(-108, 36, 0))))))
    # ---- L05 snowman Mir hops on the spot; L05b candy-cane Caldie springs onto the curtain rod, KC hurls his sweater away
    flail = dict(ArmR=(-122, 50, 0), ArmL=(-82, -50, 0)); MIR1 = MIR0
    S.append((SNOW, nxt('L05'), 'lounge', dict(KC=st(KC0, MIR1, pose=hold_kc), Mir=st(MIR1, yaw=14, pose=dict(ArmR=(-80, 50, 0), ArmL=(-150, 14, 0))), Caldie=st(CAL1, MIR1), Wayne=way(), Michael=st(MIKS, yaw=-12, pose=dict(ArmR=(-66, 16, 0), ArmL=(-50, -8, 0))))))
    CALR = (ROD[0], ROD[1] - .515); hook = at('L05b', .58); thr = at('L05b', .82)
    stiff = dict(Torso=(0, 0, 0), Head=(0, 0, 0), ArmR=(0, 0, 0), ArmL=(0, 0, 0), LegR=(0, 0, 0), LegL=(0, 0, 0))
    pan5 = lambda q: dict(Mir=st(MIR1, q, pose=flail), Michael=st(MIKS, q, pose=dict(ArmR=(-118, -20, 0), ArmL=(-118, 20, 0))), Wayne=way())
    S.append((at('L05b'), CANE, 'lounge', dict(pan5(CAL1), KC=st(KC0, CAL1, pose=hold_kc), Caldie=st(CAL1, yaw=-14, pose=dict(ArmR=(-60, 20, 0), ArmL=(-60, -20, 0))))))
    S.append((CANE, hook, 'lounge', dict(pan5(CAL1), KC=st(KC0, CAL1, pose=hold_kc), Caldie=st(CAL1, yaw=-14, pose=stiff))))
    S.append((hook, thr - 9, 'lounge', dict(pan5(CALR), KC=st(KC0, CALR, pose=hold_kc), Caldie=st(CALR, yaw=0, pose=stiff))))
    S.append((thr - 9, nxt('L05b'), 'lounge', dict(pan5(KC0), KC=dict(kind='swing', p0=L(KC0), yaw=-30, side='R', impact=thr, hold=3), Caldie=st(CALR, yaw=0, pose=stiff))))
    # ---- L06 hush: everyone turns to Wayne
    KC6 = KC0; hang = lambda: st(CALR, yaw=0, pose=stiff)
    S.append((at('L06'), nxt('L06'), 'lounge', dict(KC=st(KC6, WAY3), Mir=st(MIR1, WAY3), Michael=st(MIKS, WAY3), Caldie=hang(), Wayne=way())))
    S.append((at('L06b'), GROW, 'lounge', dict(KC=st(KC6, WAY3), Mir=st(MIR1, WAY3), Michael=st(MIKS, WAY3), Caldie=hang(), Wayne=st(WAY3, yaw=6, pose=dict(Head=(26, 0, 0), ArmR=(-42, -24, 0), ArmL=(-42, 24, 0))))))
    KC7, MIK2, MIR2 = (2.0, -2.6), (-1.5, -2.9), (-3.3, -2.3)
    S.append((GROW, nxt('L06b'), 'lounge', dict(KC=go('stagger', KC6, KC7, yaw=face(KC7, WAY3)), Michael=go('stagger', MIKS, MIK2, yaw=face(MIK2, WAY3)), Mir=go('stagger', MIR1, MIR2, yaw=face(MIR2, WAY3)), Caldie=hang(), Yeti=st(WAY3, yaw=4, pose=dict(ArmR=(-150, -34, 0), ArmL=(-150, 34, 0), Torso=(-8, 0, 0))))))
    # ---- L07 the rampage: roar, couch pancake, cookie plate
    f2, f3 = FLIP - 4, at('L07', .70)
    S.append((at('L07'), f2, 'lounge', dict(Yeti=st(WAY3, yaw=2, pose=dict(ArmR=(-95, -55, 0), ArmL=(-95, 55, 0), Torso=(16, 0, 0))), Caldie=hang())))
    KD0, KD1 = (-2.5, -2.3), (-2.4, -4.4); MIK3, MIR3 = (.85, -.5), (-1.0, -.95)
    S.append((f2, f3, 'lounge', dict(Yeti=dict(kind='swing', p0=L(YF), yaw=face(YF, (-3.9, -1.7)), side='R', arc='up', impact=FLIP, hold=1), KC=dict(kind='dive', p0=L(KD0), p1=L(KD1), yaw=face(KD0, KD1), h=.5), Michael=dict(kind='duck', p0=L(MIK3), yaw=-40, at=3), Mir=st(MIR3, YF, pose=flail), Caldie=hang())))
    S.append((f3, nxt('L07'), 'lounge', dict(Yeti=st(YT, yaw=64, pose=dict(ArmR=(-128, 14, 0), ArmL=(-128, -14, 0), Torso=(-14, 0, 0), Head=(-18, 0, 0))), Caldie=hang())))
    # ---- L07b everybody out
    YB = (-2.4, 2.5); o1 = at('L07b', .40); drop = at('L07b', .12); KC8, MIK4, MIR4 = (-.6, -2.1), (-2.6, -1.5), (1.0, -1.1)
    yb = lambda: st(YB, yaw=14, pose=dict(ArmR=(-140, -30, 0), ArmL=(-140, 30, 0)))
    S.append((at('L07b'), o1, 'lounge', dict(KC=st(KC8, yaw=6, pose=dict(ArmR=(-96, 42, 0), ArmL=(-150, 14, 0))), Michael=st(MIK4, KC8), Mir=st(MIR4, KC8, pose=flail), Caldie=hang(), Yeti=yb())))
    up = dict(ArmR=(-178, 3, 0), ArmL=(-178, -3, 0))
    S.append((o1, nxt('L07b'), 'lounge', dict(KC=go('sprint', (-1.6, -2.05), (4.2, -2.05), pose=up), Mir=dict(kind='stand', p0=L((-1.6, -2.05)), yaw=60, pose=flail), Michael=go('sprint', (-3.7, -1.1), (2.2, -1.1)), Caldie=st((.4, .0), yaw=60, pose=stiff), Yeti=yb())))
    # ---- L08 the mail cart; the yeti comes through the double doors
    f8 = DOORS - 2
    ride(at('L08'), f8, 11.2, 7.0, kc=dict(pose=dict(ArmR=(-150, -18, 0), ArmL=(-32, 28, 0), Torso=(12, 0, 0))))
    ride(f8, nxt('L08'), 10.6, 3.6, ych(18.9, 9.3))
    # ---- L08c Mir's head pops off and KC catches it
    h2 = at('L08c', .33)
    ride(at('L08c'), h2, 10.8, 5.4, ych(16.2, 10.8)); ride(h2, nxt('L08c'), 10.8, -1.9, ych(16.2, 3.5), kc=dict(pose=dict(ArmR=(-172, -5, 0), ArmL=(-32, 28, 0), Torso=(-4, 0, 0))))
    # ---- L09 Terry does not care; L09b the yeti does
    lean = lambda **k: dict(dict(kind='stand', p0=L(TER9), yaw=-42, pose=dict(ArmR=(-92, 12, 0), ArmL=(-10, 0, 0), Torso=(-5, 0, 0))), **k)
    S.append((at('L09'), nxt('L09'), 'hall', dict(Terry=lean(), Yeti=go('sprint', (HX - .55, 14.2), (HX - .55, 4.0), linear=True, ay=10, pose=dict(CLAW)))))
    S.append((at('L09b'), nxt('L09b'), 'hall', dict(Terry=lean(yaw=-90), Yeti=st(YROAR, TER9, pose=dict(ArmR=(8, 14, 0), ArmL=(8, -14, 0), Torso=(44, 0, 0), Head=(-30, 0, 0))))))
    # ---- L10 the thread; L10b the bait
    f10 = at('L10', .46)
    ride(at('L10'), f10, 9.4, 6.4, kc=dict(yaw=180, pose=dict(ArmR=(-98, 14, 0), ArmL=(-30, 20, 0))), kind='run')
    ride(f10, nxt('L10'), 8.4, 4.3, go('sprint', (HX, 13.9), (HX, 9.9), linear=True, ay=10, pose=dict(ArmR=(-50, 6, 0), ArmL=(-68, -6, 0))), kc=dict(yaw=180, pose=dict(ArmR=(-98, 14, 0), ArmL=(-30, 20, 0))), kind='run')
    f11 = at('L10b', .60); plate = dict(ArmR=(-158, -26, 0), ArmL=(-40, 34, 0))
    S.append((at('L10b'), f11, 'hall', dict(KC=st(K10, yaw=180, pose=plate))))
    S.append((f11, at('L11'), 'hall', dict(KC=st(K10, yaw=180, pose=dict(plate, Torso=(10, 0, 0))), Yeti=go('sprint', (HX, 15.8), (YSTOP[0], YSTOP[1] + .25), linear=True, ay=10, pose=dict(CLAW)))))
    # ---- L11 slide, fling the thread onto the cart, "Michael, RUN!", unravel
    s1, s2, s3 = SLIDE + 20, at('L11', .42), PULL - 4
    splay = dict(LegR=(0, 24, 0), LegL=(0, -24, 0))
    RIDES.append((at('L11'), s3, MPARK, MPARK)); RIDES.append((s3, nxt('L11'), MPARK, -5.6))
    park = lambda: dict(Michael=st((MIKX, MPARK), yaw=46, pose=dict(ArmR=(-70, -10, 0), ArmL=(-70, 10, 0))), Mir=st((CARTX + .4, MPARK + GAP), yaw=170, pose=flail), Caldie=st((CARTX - .5, MPARK + GAP), pose=stiff))
    S.append((at('L11'), s1, 'hall', dict(park(), KC=dict(kind='stand', p0=L(K10), yaw=180, pose=dict(ArmR=(-176, -4, 0), ArmL=(-176, 4, 0), Torso=(0, 0, 0), LegR=(0, 0, 0), LegL=(0, 0, 0), Head=(22, 0, 0))),
                                          Yeti=st(YSTOP, yaw=0, pose=dict(splay, ArmR=(-52, -10, 0), ArmL=(-52, 10, 0), Torso=(30, 0, 0), Head=(20, 0, 0))))))
    ylost = lambda **k: st(YSTOP, yaw=0, pose=dict(splay, ArmR=(-30, 34, 0), ArmL=(-70, -40, 0), Torso=(22, 0, 0), Head=(24, 0, 0)), **k)
    S.append((s1, s2, 'hall', dict(park(), KC=st(KOUT, yaw=-12, pose=dict(ArmR=(-100, 10, 0), ArmL=(-35, 20, 0))), Yeti=ylost())))
    S.append((s2, s3, 'hall', dict(park(), KC=st(KOUT, yaw=-12, pose=dict(ArmR=(-160, -20, 0), ArmL=(-96, 12, 0))), Yeti=ylost())))
    S.append((s3, LAND, 'hall', dict(Michael=go('sprint', (MIKX, MPARK), (MIKX, -5.2)), Mir=park()['Mir'], Caldie=park()['Caldie'], KC=st((HX + 1.7, 13.3), YSTOP, pose=dict(ArmR=(-120, 12, 0), ArmL=(-60, -20, 0))), Yeti=st(YSTOP, yaw=0, pose=dict(ArmR=(-176, -8, 0), ArmL=(-176, 8, 0), Torso=(-6, 0, 0))))))
    S.append((LAND, nxt('L11'), 'hall', dict(Wayne=dict(kind='sit', p0=L(YSTOP), yaw=0), KC=st((HX + 1.7, 13.3), YSTOP))))
    S.append((at('L11b'), nxt('L11b'), 'hall', dict(Wayne=dict(kind='sit', p0=L(YSTOP), yaw=0), KC=st((HX + 1.5, 12.2), YSTOP, pose=dict(ArmR=(28, 14, 0), ArmL=(28, -14, 0))))))
    # ---- L12 the last threads; L12b Terry's free sweater
    K12, M12, R12, C12, W12 = (-.25, -1.2), (1.25, -.45), (-1.72, -1.8), (2.02, -1.95), (-3.0, -.5); g1, g2 = PX[2] + 7, at('L12', .70)
    yank = dict(ArmR=(-70, -48, 0), ArmL=(-70, 48, 0), Torso=(-10, 0, 0))
    S.append((at('L12'), g1, 'lounge', dict(KC=st(K12, yaw=0, pose=yank), Michael=st(M12, yaw=-10, pose=dict(ArmR=(-40, 20, 0), ArmL=(-40, -20, 0))), Mir=st(R12, yaw=10, pose=flail), Caldie=st(C12, yaw=-10, pose=stiff), Wayne=st(W12, yaw=24, pose=dict(ArmR=(-112, 18, 0))))))
    hug = dict(kind='sit', p0=L(R12), yaw=12, pose=dict(ArmR=(-66, 0, 14), ArmL=(-66, 0, -14), Torso=(14, 0, 0)))
    aft = lambda **k: dict(dict(KC=st(K12, R12), Michael=st(M12, R12), Mir=dict(hug), Caldie=st(C12, R12), Wayne=st(W12, yaw=40, pose=dict(ArmR=(-112, 18, 0)))), **k)
    S.append((g1, g2, 'lounge', aft()))
    S.append((g2, nxt('L12'), 'lounge', dict(KC=st(K12, SK2), Michael=st(M12, SK2), Mir=st(R12, SK2, pose=dict(ArmL=(-80, -4, 0), ArmR=(-24, 20, 0))), Caldie=st(C12, SK2), Wayne=st(W12, SK2, pose=dict(ArmR=(-112, 18, 0))))))
    T0, T1 = (5.5, -3.5), (4.6, -3.3); sh0, sh1 = SHADOW - 8, SHADOW + 15
    sip = dict(ArmR=(-92, 12, 0))
    look = lambda q, **k: dict(dict(KC=st(K12, q), Michael=st(M12, q), Mir=st(R12, q), Caldie=st((2.6, -1.2), q), Wayne=st(W12, q, pose=dict(ArmR=(-112, 18, 0)))), **k)
    S.append((at('L12b'), sh0, 'lounge', look(T1, Terry=go('walk', T0, T1, yaw=-30, pose=sip))))
    S.append((sh0, sh1, 'lounge', look((-1, 6), KC=st(K12, yaw=8, pose=dict(ArmR=(-30, 10, 0), ArmL=(-30, -10, 0))), Terry=st(T1, yaw=-30, pose=sip))))
    S.append((sh1, END - 3, 'lounge', dict(KC=go('sprint', K12, (-1.1, -4.9)), Michael=go('sprint', M12, (.4, -3.9)), Mir=go('sprint', R12, (-2.65, -4.6)), Caldie=go('sprint', (2.6, -1.2), (2.5, -2.6)), Wayne=go('run', (-3.3, -.5), (-4.5, -3.8)), Terry=st(T1, yaw=-30, pose=sip))))
    return S


# ------------------------------------------------------------------ lenses. follow() lenses travel with the cart (offsets from Michael's y)
CART = {}
def my(f): return A.cur(CART['o'], 'location', f)[1] - GAP
def follow(pos, tgt, lens, push=.0):
    def fn(f, t):
        y = my(f); w = f / 30.
        p = Vector((HX + pos[0], y + pos[1], pos[2])) + Vector((.03 * math.sin(w * 2.3), .02 * math.sin(w * 1.7), .025 * math.sin(w * 2.9))); q = Vector((HX + tgt[0], y + tgt[1], tgt[2])); return p.lerp(q, push * smooth(t)), q
    return dict(track=fn, lens=lens, set='hall')
hf = lambda p, q, l: dict(set='hall', fixed=((HX + p[0], p[1], p[2]), (HX + q[0], q[1], q[2]), l))

SHOTS = {
    'L01': [(WIDE, 'Yeti', None, follow((.15, -3.7, 1.35), (.0, 2.6, 1.85), 25)), (TRACK, 'Michael', None, follow((.75, -2.3, 1.55), (-.15, .6, 1.38), 30)), (WIDE, 'Yeti', None, follow((1.75, .25, 2.2), (.0, 2.9, 1.75), 23)), (TRACK, 'Yeti', None, follow((-2.2, 1.5, 1.2), (.1, 4.9, 2.45), 23))],
    'L02': [(WIDE, 'Caldie', None, dict(fixed=((.2, -6.9, 1.6), (1.1, -1.6, 1.2), 24))), (TRACK, 'Caldie', None), (ECU, 'Caldie', None), (TRACK, 'Caldie', None, dict(fixed=((.0, -5.7, 1.3), (.2, -2.0, 1.2), 27)))],
    'L02b': [(WIDE, 'Wayne', None, dict(fixed=((-.9, -6.5, 1.5), (-.9, -1.4, 1.2), 24))), (ECU, 'Wayne', None)],
    'L03': [(TRACK, 'Michael', None, dict(fixed=((-1.45, -3.75, 1.35), (-1.72, -1.5, 1.2), 34))), (ECU, 'Michael', None, dict(fixed=((-1.6, -2.85, 1.42), (-1.86, -1.5, 1.3), 38)))],
    'L03b': [(WIDE, 'Michael', None, dict(fixed=((-1.0, -5.2, 1.45), (-1.0, -1.5, 1.15), 28))), (TRACK, 'Wayne', None, dict(fixed=((-.75, -4.0, 1.35), (-.05, -1.5, 1.22), 34)))],
    'L04': [(ECU, 'Mir', None, dict(fixed=((-2.85, -2.15, 1.4), (-3.6, -1.02, 1.3), 42))), (WIDE, 'Mir', None, dict(fixed=((-2.2, -5.6, 1.35), (-2.65, -1.2, 1.2), 28))), (TRACK, 'Michael', None)],
    'L04b': [(ECU, 'Michael', None, dict(fixed=((-2.2, -2.95, 1.42), (-1.84, -1.5, 1.3), 34))), (TRACK, 'Michael', None, dict(fixed=((-1.5, -3.55, 1.5), (-1.8, -1.5, 1.45), 33))), (WIDE, 'Michael', None, dict(fixed=((-1.0, -5.4, 1.4), (-1.9, -1.2, 1.35), 27)))],
    'L05': [(TRACK, 'Mir', None, dict(fixed=((-2.35, -4.2, 1.1), (-3.5, -1.1, 1.0), 26))), (ECU, 'Mir', None, dict(fixed=((-2.6, -2.38, 1.45), (-3.6, -1.02, 1.34), 26))), (WIDE, 'Mir', None, dict(fixed=((-2.7, -5.9, 1.2), (-2.85, -1.2, 1.15), 25)))],
    'L05b': [(ECU, 'Caldie', None, dict(fixed=((3.0, -3.5, 1.45), (3.5, -.9, 1.25), 34))), (WIDE, 'Caldie', None, dict(fixed=((4.3, -1.6, 1.5), (2.95, 4.7, 2.7), 26))), (TRACK, 'KC', None, dict(fixed=((1.2, -4.7, 1.3), (1.75, -1.4, 1.2), 27)))],
    'L06': [(ECU, 'KC', None, dict(fixed=((.72, -.45, 1.46), (1.9, -1.42, 1.3), 42))), (TRACK, 'Wayne', None, dict(fixed=((-.3, -2.2, 1.5), (-.5, 1.4, 1.2), 36)))],
    'L06b': [(ECU, 'Wayne', None, dict(fixed=((-.35, -.75, 1.42), (-.5, 1.4, 1.14), 34))), (WIDE, 'Yeti', None, dict(fixed=((.25, -3.5, .8), (-.5, 1.4, 2.0), 23)))],
    'L07': [(TRACK, 'Yeti', None, dict(fixed=((-.1, -2.3, 1.2), (-.5, 1.2, 2.75), 25))), (WIDE, 'Yeti', None, dict(fixed=((.2, -6.7, 1.5), (-2.1, -1.3, 1.75), 21))), (TRACK, 'Yeti', None, dict(fixed=((6.2, -4.3, 1.5), (3.75, -1.6, 2.6), 24)))],
    'L07b': [(ECU, 'KC', None), (WIDE, 'KC', None, dict(fixed=((6.45, -3.0, 1.45), (1.0, -1.7, 1.75), 24)))],
    'L08': [(TRACK, 'Michael', None, follow((.75, -2.7, 1.45), (-.05, 1.0, 1.4), 28)), (WIDE, 'Michael', None, follow((.1, -3.3, 1.5), (.05, 4.5, 1.75), 26))],
    'L08c': [(ECU, 'Mir', None, follow((.85, -.1, 1.95), (.5, 1.7, 1.9), 34)), (TRACK, 'KC', None, follow((1.15, -1.1, 1.75), (.15, 2.3, 2.25), 25)), (ECU, 'Mir', None, follow((1.35, -.15, 1.9), (.42, 1.8, 1.82), 32))],
    'L09': [(TRACK, 'Terry', None, hf((1.15, 2.3, 1.5), (2.05, 5.2, 1.35), 25))],
    'L09b': [(WIDE, 'Yeti', None, hf((.6, .1, 1.55), (1.05, 5.5, 1.9), 25)), (TRACK, 'Yeti', None, hf((2.45, 3.3, 1.5), (1.05, 5.7, 2.2), 24)), (ECU, 'Terry', None, hf((.95, 4.5, 1.6), (2.2, 5.0, 1.36), 30))],
    'L10': [(TRACK, 'KC', None, follow((.65, 5.0, 2.2), (.1, 2.5, 2.1), 33)), (WIDE, 'Yeti', None, follow((-1.0, 2.4, 1.7), (.3, 5.5, 2.25), 24))],
    'L10b': [(ECU, 'KC', None, hf((.35, 11.0, 1.5), (.1, 8.9, 1.42), 32)), (WIDE, 'Yeti', None, hf((-1.1, 6.2, 1.1), (.15, 11.5, 1.75), 24))],
    'L11': [(TRACK, 'Yeti', None, hf((-.5, 6.5, .75), (.05, 11.4, 1.6), 24)), (WIDE, 'KC', None, hf((1.85, 12.15, 1.5), (1.1, 14.0, 1.22), 27)), (TRACK, 'Michael', None, hf((1.3, 1.6, 1.35), (-.1, 5.6, 1.25), 25)), (WIDE, 'KC', None, hf((1.15, 7.6, 1.25), (.4, 11.2, 1.75), 22)), (TRACK, 'Wayne', None, hf((.35, 8.3, 1.0), (.0, 11.0, .85), 28))],
    'L11b': [(WIDE, 'Wayne', None, hf((-.5, 7.6, 1.1), (.3, 11.2, .95), 29)), (ECU, 'Wayne', None, hf((.15, 9.2, 1.02), (.0, 11.0, .93), 34))],
    'L12': [(WIDE, 'KC', None, dict(fixed=((.12, -6.7, 1.5), (.12, -1.2, 1.15), 21.5))), (ECU, 'Mir', None), (TRACK, 'Mir', None, dict(fixed=((-1.1, -4.6, .95), (-1.45, -1.8, .72), 30))), (WIDE, 'Mir', None, dict(fixed=((1.6, -4.1, 1.4), (-1.1, -1.6, 1.15), 27)))],
    'L12b': [(TRACK, 'Terry', None, dict(fixed=((3.1, -6.3, 1.4), (4.85, -3.3, 1.2), 28))), (WIDE, 'KC', None, dict(fixed=((-.6, -6.8, 1.05), (-.7, 1.5, 1.95), 22))), (TRACK, 'KC', None, dict(fixed=((-.85, -7.15, 1.3), (-.8, .5, 1.55), 20)))],
}
SPLIT = {'L01': (36, 70, 104), 'L02': (at('L02', .3), at('L02', .55), at('L02', .80)), 'L02b': (at('L02b', .62),), 'L03b': (at('L03b', .42),), 'L04b': (NOSE - 3, NOSE + 28), 'L05b': (at('L05b', .455), at('L05b', .82) - 8), 'L06b': (GROW,), 'L07': (FLIP - 4, at('L07', .70)),
         'L07b': (at('L07b', .40),), 'L08': (DOORS - 2,), 'L08c': (at('L08c', .33), HEADPOP + 34), 'L09b': (ROAR + 17, ROAR + 35), 'L10': (at('L10', .46),), 'L10b': (at('L10b', .60),), 'L11': (SLIDE + 20, at('L11', .42), PULL - 4, LAND), 'L12': (PX[2] + 16, at('L12', .52), at('L12', .72)), 'L12b': (SHADOW - 8, SHADOW + 15)}
STUNT = ('L01', 'L05b', 'L06b', 'L07', 'L07b', 'L08', 'L08c', 'L10b', 'L11')
SETS = {'lounge': dict(kind='interior', area=(-6.5, 6.5, -6.5, 5.0, 0)), 'hall': dict(kind='interior', area=(HX - 2.5, HX + 2.5, -7, 20, 0))}


# ------------------------------------------------------------------ the mail cart and everybody on it
DECK = .5
def mail_cart(c):
    e = empty('Mail cart', c, (CARTX, 0, 0)); e.rotation_mode = 'XYZ'
    red = color('Cart red', 'D62839'); blue = color('Cart blue', '2457B8'); metal = color('Cart metal', 'B9C2CE', metal=.6, rough=.35); dark = color('Cart tyre', '191B20'); white = color('Prop white', 'FFFFFF'); kraft = color('Parcel kraft', 'C98B4B')
    def s(n, size, loc, m, **k): o = box(n, c, size, loc, m, e, **k); o['solid'] = True; return o
    s('Cart deck', (1.75, 1.95, .1), (0, 0, DECK - .06), blue)
    for x in (-1, 1): s('Cart side rail', (.07, 1.95, .2), (.87 * x, 0, DECK + .1), red)
    s('Cart front board', (1.75, .07, .34), (0, -.98, DECK + .12), red); s('Cart crate', (.72, .5, .34), (0, .66, DECK + .17), kraft)
    box('Cart crate tape', c, (.12, .51, .345), (0, .66, DECK + .17), color('Tape', 'F2E3C6'), e)
    label(c, 'Cart label', 'CAMPUS MAIL', (0, -1.02, DECK + .12), .2, white, e, rotation=FRONT)
    for x in (-1, 1):
        for y in (-.68, .68):
            cyl('Cart wheel', c, .21, .12, (.72 * x, y, .21), dark, e, axis='X', verts=20); cyl('Cart hub', c, .09, .14, (.72 * x, y, .21), metal, e, axis='X', verts=10)
        cyl('Cart handle post', c, .035, .8, (.8 * x, .98, DECK + .4), metal, e)
        # reins to the reindeer
        a = Vector((.5 * x, -1.0, .62)); b = Vector((MIKX - CARTX + .3 * x, -GAP + .12, .86)); d = b - a
        o = cyl('Cart rein', c, .022, d.length, (a + b) / 2, color('Rein leather', '6B3E1E'), e, verts=8); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    cyl('Cart handle bar', c, .035, 1.6, (0, .98, DECK + .8), metal, e, axis='X')
    for o in e.children_recursive:
        if not o.get('solid'): o['noclip'] = True
    CART['o'] = e; return e


def roll_cart(cast):
    """cart follows Michael's root; riders are re-keyed to their spot on the deck with a little bounce"""
    e = CART['o']; bump = HEADPOP - 2; seats = dict(Mir=(.4, -.42, DECK + .03), Caldie=(-.52, -.42, DECK + .03), KC=(0., .66, DECK + .37))
    off = {}
    for a, b, y0, y1 in RIDES:
        roll = abs(y1 - y0) > .2
        for f in range(a, b):
            y = A.cur(cast['Michael']['Root'], 'location', f)[1] + GAP; k = 1. if roll and not (f > SLIDE and f < PULL) else 0.
            hop = .16 * math.sin(math.pi * max(0., min(1., (f - bump) / 8.))) if bump <= f <= bump + 8 else 0.
            z = .035 * k * abs(math.sin(f * .8)) + hop; rx = math.radians(1.2) * k * math.sin(f * .8) + .5 * hop; ry = math.radians(1.4) * k * math.sin(f * .55)
            A.key(e, 'location', f, (CARTX, y, z), 'LINEAR'); A.key(e, 'rotation_euler', f, (rx, ry, 0), 'LINEAR'); off[f] = (Vector((CARTX, y, z)), Euler((rx, ry, 0)))
    segs = {n: [] for n in seats}
    for n, s in seats.items():
        for a, b, y0, y1 in RIDES:
            if n == 'KC' and a >= at('L10b'): continue
            def sit(f, l, r, n=n, s=s):
                o, eu = off[f]; p = o + eu.to_matrix() @ Vector(s); w = dict(Mir=.05, Caldie=.06, KC=.02)[n]
                return p, Vector((eu.x + w * math.sin(f * .42 + len(n)), eu.y + w * math.sin(f * .37 + len(n) * 2), r.z if n != 'Caldie' else 1.15 + .12 * math.sin(f * .2)))
            root_keys(cast[n], a, b, sit)
    V.show_window(e, [(1, HOOK), (at('L08'), nxt('L08c')), (at('L10'), nxt('L10')), (SLIDE + 20, nxt('L11')), LOOP], END)


def custom_motion(cast):
    """root motion the performer has no move for"""
    R = lambda d: math.radians(d)
    # party bounce
    for n, ph in (('KC', 0.), ('Mir', 1.1), ('Wayne', 2.), ('Michael', 2.6)):
        root_keys(cast[n], at('L02'), nxt('L02'), lambda f, l, r, ph=ph: (Vector((l.x, l.y, l.z + .07 * abs(math.sin(f * .209 + ph)))), Vector((r.x, R(4) * math.sin(f * .209 + ph), r.z))))
    c1, c2 = at('L02', .3), at('L02', .62); spin = lambda f: smooth((f - c1 - 2) / 16.) * 360
    root_keys(cast['Caldie'], c1, c2, lambda f, l, r: (l, Vector((r.x, r.y, r.z - R(spin(f))))))
    root_keys(cast['Caldie'], c2, nxt('L02'), lambda f, l, r: (Vector((l.x, l.y, l.z + .07 * abs(math.sin(f * .209)))), r))
    # snowman Mir hops and wobbles
    for a, b in ((SNOW, GROW), (GROW, at('L07b', .40)), (at('L12'), PX[1])):
        root_keys(cast['Mir'], a, b, lambda f, l, r, a=a: (Vector((l.x, l.y, .02 + .16 * min(1, (f - a) / 6.) * abs(math.sin((f - a) * .3)))), Vector((0, R(8) * math.sin((f - a) * .3), r.z))))
    # candy-cane Caldie: pop, teeter, spring to the curtain rod, pendulum
    tip, hook = at('L05b', .42), at('L05b', .58); spot = Vector((*CAL1, .02)); top = Vector((ROD[0], ROD[1] - .515, ROD[2] + .045 - 1.74 - .175))
    def teeter(f, l, r):
        if f < tip: k = min(1, (f - CANE) / 5.); return Vector((spot.x, spot.y, .02 + .2 * math.sin(math.pi * k))), Vector((R(9) * math.sin((f - CANE) * .42), R(12) * math.sin((f - CANE) * .33), r.z))
        u = min(1., (f - tip) / (hook - tip - 1)); p = spot.lerp(top, smooth(u) * .4 + u * .6) + Vector((.75 * math.sin(math.pi * u), -.3 * math.sin(math.pi * u), 1.5 * math.sin(math.pi * u) * (1 - .55 * u)))
        a = R(360) * smooth((u - .35) / .65); mid = Vector((0, 0, .85)); return p + mid - Matrix.Rotation(a, 3, 'Y') @ mid, Vector((0, a, r.z * (1 - u)))
    root_keys(cast['Caldie'], CANE, hook, teeter)
    def swing(f, l, r):  # pendulum about the rod
        e = max(.3, math.exp(-(f - hook) / 40.)) if f < GROW else .45; a = R(20) * e * math.sin((f - hook) * .24); piv = Vector((ROD[0], ROD[1], ROD[2])); q = Matrix.Rotation(a, 3, 'Y') @ (top - piv)
        return piv + q, Vector((0, a, 0))
    drop = at('L07b', .12)
    root_keys(cast['Caldie'], hook, drop, swing)
    def fall(f, l, r):
        u = (f - drop) / 10.; z = top.z - 4.9 * ((f - drop) / 30.) ** 2 * 3; return Vector((top.x, top.y - .3 * min(1, u), max(.03, z))), Vector((0, R(6) * math.sin(f), 0))
    o1 = at('L07b', .40); root_keys(cast['Caldie'], drop, o1, fall)
    def pogo(f, l, r):
        u = (f - o1) / (nxt('L07b') - o1); return Vector((lerp(.3, 4.35, u), .05, .03 + .75 * abs(math.sin((f - o1) * .22)))), Vector((R(7) * math.sin((f - o1) * .22), 0, R(62)))
    root_keys(cast['Caldie'], o1, nxt('L07b'), pogo)
    # KC runs with the snowman over his head
    def carried(f, l, r):
        k = A.cur(cast['KC']['Root'], 'location', f); return Vector((k[0] + .1, k[1], k[2] + 1.86 + .03 * math.sin(f * .7))), Vector((R(6) * math.sin(f * .5), R(6) * math.sin(f * .37), R(70)))
    root_keys(cast['Mir'], o1, nxt('L07b'), carried)
    # candy-cane Caldie back home
    root_keys(cast['Caldie'], at('L12'), PX[2], lambda f, l, r: (Vector((l.x, l.y, .02)), Vector((R(5) * math.sin(f * .4), R(7) * math.sin(f * .3), r.z))))
    # KC's slide: on his back, feet first, under the yeti
    s1 = SLIDE + 20; a = at('L11')
    def slide(f, l, r):
        u = (f - a) / (s1 - a - 1); k = smooth((f - a + 2) / 6.); y = lerp(K10[1], 14.35, 1 - (1 - u) ** 1.35)
        return Vector((lerp(K10[0], HX, k), y, lerp(.05, .21, k))), Vector((R(-80) * k, 0, R(180)))
    root_keys(cast['KC'], a, s1, slide)
    # yeti: wide stance for the slide, spinning top for the unravel
    for p, s in (('LegR', -1), ('LegL', 1)):
        for f, x in ((1, .195), (SLIDE - 4, .195), (SLIDE, .42), (PULL - 4, .42), (PULL + 2, .195)): A.key(cast['Yeti'][p], 'location', f, (x * s, 0, rig.LEG_H), 'LINEAR')
    def top_spin(f, l, r):
        u = max(0., (f - PULL) / (LAND - PULL)); return Vector((l.x, l.y, l.z + .05 * abs(math.sin(f * 1.3)) * (u > 0))), Vector((r.x + R(5) * math.sin(f * 1.1) * (u > 0), r.y + R(5) * math.cos(f * 1.1) * (u > 0), r.z + R(360 * 4) * u ** 1.15))
    root_keys(cast['Yeti'], PULL - 4, LAND, top_spin)
    sk = [(1, TY), (GROW - 1, TY), (GROW, 1.05)] + [(GROW + 4, 1.5), (GROW + 8, 1.38), (GROW + 14, 1.95), (GROW + 18, 1.8), (TOP, 2.22), (TOP + 5, TY), (PULL, TY)]
    for f, s in sk: A.key(cast['Yeti']['Root'], 'scale', f, (s,) * 3, 'CONSTANT' if f in (1, GROW - 1) else 'BEZIER')
    n = 8
    for k in range(n):
        f = PULL + 2 + round(k * (LAND - PULL - 2) / n); s = lerp(TY, 1.06, (k + 1) / n); A.key(cast['Yeti']['Root'], 'scale', f, (lerp(TY, 1.06, k / n),) * 3, 'LINEAR'); A.key(cast['Yeti']['Root'], 'scale', f + 3, (s,) * 3, 'LINEAR')
    A.key(cast['Yeti']['Root'], 'scale', END - 3, (TY,) * 3, 'CONSTANT')
    # Michael paws the ground while the cart waits
    root_keys(cast['Michael'], at('L11'), PULL - 4, lambda f, l, r: (Vector((l.x, l.y, l.z + .09 * abs(math.sin(f * .33)))), Vector((r.x + R(6) * math.sin(f * .33), r.y, r.z + R(9) * math.sin(f * .165)))))
    # Wayne lands on his butt
    def thump(f, l, r):
        u = (f - LAND) / 4.; return Vector((l.x, l.y, l.z + (.55 * (1 - u) ** 1 if u < 1 else .12 * abs(math.sin((f - LAND - 4) * .6)) * math.exp(-(f - LAND - 4) / 4.)))), Vector((r.x, R(9) * math.sin((f - LAND) * .25) * math.exp(-(f - LAND) / 30.), r.z))
    root_keys(cast['Wayne'], LAND, nxt('L11b'), thump)


def head_pop(scene, cast):
    """Mir's head comes off at the bump, spins, KC catches it one-handed and puts it back"""
    M, T = cast['Mir']['Head'], cast['Mir']['Torso']; a, c, h, e = HEADPOP, HEADPOP + 20, HEADPOP + 34, HEADPOP + 43; neck = Vector((0, 0, rig.TORSO_H))
    keys = []
    for f in range(a, e + 1):
        scene.frame_set(f); tm = T.matrix_world.copy(); n = tm @ neck; hd = cast['KC'].hand('R').matrix_world; palm = hd.translation + (hd.to_quaternion() @ Vector((0, 0, -1))) * .12
        if f <= c: u = (f - a) / (c - a); w = n.lerp(palm, smooth(u)) + Vector((.25 * math.sin(math.pi * u), -.15 * math.sin(math.pi * u), 1.05 * math.sin(math.pi * u))); rot = (math.radians(360) * smooth(u), 0, math.radians(360) * u)
        elif f <= h: w = palm; rot = (0, 0, .25 * math.sin(f * .6))
        else: u = (f - h) / (e - h); w = palm.lerp(n, smooth(u)) + Vector((.1 * math.sin(math.pi * u), 0, .35 * math.sin(math.pi * u))); rot = (0, 0, 0)
        keys.append((f, tm.inverted() @ w, rot))
    A.key(M, 'location', 1, neck, 'CONSTANT'); A.key(M, 'location', a - 1, neck, 'LINEAR')
    for f, w, rot in keys: A.key(M, 'location', f, w, 'LINEAR'); A.key(M, 'rotation_euler', f, rot, 'LINEAR')
    A.key(M, 'location', e + 1, neck, 'CONSTANT')


def clear_floor(scene, act, objs, frames, margin=.015):
    """raise the root (smoothly) wherever one of these parts would dip under the floor"""
    fr = list(frames); need = {}
    for f in fr:
        scene.frame_set(f); need[f] = max(0., margin - min((o.matrix_world @ Vector(v)).z for o in objs for v in o.bound_box))
    mx = {f: max(need.get(f + d, 0.) for d in (-2, -1, 0, 1, 2)) for f in fr}
    R = act['Root']; z = {f: A.cur(R, 'location', f) for f in fr}
    for f in fr:
        up = max(need[f], sum(mx.get(f + d, 0.) for d in (-2, -1, 0, 1, 2)) / 5)
        if up > 0: A.key(R, 'location', f, (z[f][0], z[f][1], z[f][2] + up), 'LINEAR')
    print('LIFT', act['Root'].name, 'max %.3f' % max(need.values()), sum(v > 0 for v in need.values()), 'frames', flush=True)


def hang(scene, obj, frames, L=1.):
    """a loose thread hangs straight down whatever the arm does, with a little sway"""
    par = obj.parent
    for f in frames:
        scene.frame_set(f); q = par.matrix_world.to_quaternion().inverted() @ Euler((.16 * math.sin(f * .21), .2 * math.sin(f * .17 + 1), 0)).to_quaternion()
        A.key(obj, 'rotation_euler', f, q.to_euler('XYZ', obj.rotation_euler), 'LINEAR')


class Yarn:
    """thick yarn: a round NURBS curve keyed from points"""
    def __init__(s, c, name, n=12, r=.028):
        cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 2; cu.resolution_u = 4; sp = cu.splines.new('NURBS'); sp.points.add(n - 1); sp.order_u = 4; sp.use_endpoint_u = True
        s.o = bpy.data.objects.new(name, cu); c.objects.link(s.o); cu.materials.append(emit_mat('Loose thread gold', rig.srgb(THREAD), 1.1)); s.sp = sp; s.n = n; s.o['noclip'] = True
    def key(s, f, pts):
        for p, q in zip(s.sp.points, pts): p.co = (q.x, q.y, q.z, 1.); p.keyframe_insert('co', frame=f)


def yarns(scene, cast, c, X):
    Y = cast['Yeti']; pos = lambda o: o.matrix_world.translation.copy(); cuff = lambda: Y['ArmL'].matrix_world @ Vector((.1, -.2, -.41)); hook = lambda: CART['o'].matrix_world @ Vector((.25, .98, DECK + .8))
    ln = Yarn(c, 'Yarn line', 14); a, b = SLIDE + 12, nxt('L11'); s2 = at('L11', .42); fly0, fly1 = s2 + 1, s2 + 13
    for f in range(a, b):
        scene.frame_set(f); h = pos(cast['KC'].hand('R')); k = hook()
        if f < fly0: p, q, w = cuff(), h, .05
        elif f < fly1: u = (f - fly0) / (fly1 - fly0); q = h.lerp(k, u) + Vector((1.0 * math.sin(math.pi * u), 0, .8 * math.sin(math.pi * u))); p = cuff(); w = .12
        elif f < PULL: p, q, w = cuff(), k, .10 * (1 - (f - fly1) / max(1, PULL - fly1))
        else:
            u = min(1., (f - PULL) / (LAND - PULL)); s = Y['Root'].scale.z if f < LAND else 1.; z = (rig.LEG_H + .05 + .5 * u) * s; an = f * 1.2
            p = Vector((YSTOP[0] + .42 * s * math.cos(an), YSTOP[1] - .3 * s, z)) if f < LAND else k.lerp(Vector((YSTOP[0], YSTOP[1] - 2, .1)), max(0, 1 - (f - LAND) / 8.)); q, w = k, .05
        ln.key(f, line_pts(p, q, ln.n, f, wave=w, arch=-.12 if f < PULL else 0.))
    V.show_window(ln.o, [(a, LAND + 6)], END)
    out = [ln.o]
    for n, px, side in (('Michael', PX[0], 'L'), ('Mir', PX[1], 'R'), ('Caldie', PX[2], 'L')):  # the last threads in L12
        y = Yarn(c, 'Last thread ' + n, 8, .02)
        for f in range(at('L12'), px + 7):
            scene.frame_set(f); h = pos(cast['KC'].hand(side)); t = pos(cast[n]['Torso']) + Vector((0, -.2, .25)); u = max(0., (f - px) / 7.); y.key(f, line_pts(h, t.lerp(h, u), y.n, f, wave=.04 + .2 * u))
        V.show_window(y.o, [(at('L12'), px + 6)], END); out.append(y.o)
    # yarn scraps drift down around Wayne
    rnd = random.Random(11)
    for i in range(34):
        o = rig.torus('Yarn curl', c, rnd.uniform(.07, .14), .014, (0, 0, 0), (emit_mat('Loose thread gold', rig.srgb(THREAD), 1.1), color('Knit D62839', 'D62839', rough=.95), color('Knit FFF4DB', 'FFF4DB', rough=.95))[i % 3], None, seg=14, rseg=5); o['noclip'] = True
        x, y, z, v = HX + rnd.uniform(-2.3, 2.3), YSTOP[1] + rnd.uniform(-1.6, 2.2), rnd.uniform(1.0, 3.5), rnd.uniform(.016, .03)
        if abs(x - HX) < .8 and abs(y - YSTOP[1]) < .6: y += 1.3
        for f in range(LAND, nxt('L11b') + 1, 3):
            zz = max(.03, z - v * (f - LAND)); s = min(1., (f - LAND + 1) / 5.); A.key(o, 'location', f, (x + (.16 * math.sin(f * .09 + i) if zz > .04 else 0), y, zz), 'LINEAR'); A.key(o, 'rotation_euler', f, (f * .07 + i, f * .05, i) if zz > .04 else (0, 0, i), 'LINEAR'); A.key(o, 'scale', f, (s,) * 3, 'LINEAR')
        V.show_window(o, [(LAND, nxt('L11b'))], END)
    return out


def poof(p, f, hexes, n=16, r=.15, spread=.8, dur=13, seed=1):
    """a soft burst of puffs (snow, fur, red sparks); fx_finalize drops any puff that would hide a face on a check frame"""
    rnd = random.Random(seed * 100 + f); c = coll('EP43 poofs')
    for i in range(n):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, .6), rnd.uniform(-.5, 1))).normalized() * spread * rnd.uniform(.5, 1.2); h = hexes[i % len(hexes)]
        o = V._ball(c, 'FX poof', r * rnd.uniform(.6, 1.2), p, V._fx_mat('FX poof ' + h, rig.srgb(h), 2.0), [(f, f + dur)], segs=8)
        for k, u in ((0, .15), (3, .7), (7, .95), (dur - 1, 1.1)): V.kf(o, 'location', f + k, Vector(p) + d * u); V.kf(o, 'scale', f + k, (.5 + 1.1 * u,) * 3 if k < dur - 1 else (.05,) * 3)


# ------------------------------------------------------------------ props and effects
def pop_in(e, f, s=1.25):
    A.key(e, 'scale', 1, (1, 1, 1), 'CONSTANT'); A.key(e, 'scale', HOOK, (1, 1, 1), 'CONSTANT')  # full size in the hook, then small until it pops
    for k, v in ((-1, .02), (0, .3), (2, s), (4, .9), (6, 1.06), (8, 1.)): A.key(e, 'scale', f + k, (v,) * 3, 'LINEAR')


def effects(scene, cast, c, X):
    white = color('Prop white', 'FFFFFF'); pos = lambda o: o.matrix_world.translation.copy()
    def hand_item(actor, side, name, build, win):
        e = empty(name, c, (0, 0, 0), cast[actor].hand(side)); build(e)
        for o in [e, *e.children_recursive]: o['noclip'] = True; o['actor'] = actor
        V.show_window(e, win, END); return e
    flat = lambda name, size, hexs, m=None: None
    # ---- transformations: what is visible when
    W = dict(deer=[(1, HOOK), (NOSE, PX[0]), LOOP], snow=[(1, HOOK), (SNOW, PX[1]), LOOP], cane=[(1, HOOK), (CANE, PX[2]), LOOP])
    inv = lambda w: [(a, b) for a, b in zip([1] + [x[1] for x in w[:-1]], [x[0] for x in w]) if b > a]
    for o in X['deer']: V.show_window(o, W['deer'], END)
    for o in X['snow']: V.show_window(o, W['snow'], END)
    for o in X['cane']: V.show_window(o, W['cane'], END)
    sw = {'Michael': [(1, HOOK), (DRESS_MIK, PX[0]), LOOP], 'Mir': [(DRESS_MIR, SNOW)], 'Caldie': [(at('L02'), CANE)], 'Wayne': [(at('L02'), GROW)], 'Terry': [(at('L12b'), END - 3)]}
    for n, w in sw.items():
        for o in sweater_objs(X['sw ' + n]): V.show_window(o, w, END)
        V.show_window(X['sw ' + n]['thread'], {'Michael': [(DRESS_MIK, PX[0])], 'Wayne': [(at('L02'), GROW)]}.get(n, [(END + 5, END + 6)]), END)
    for o in X['Mir body']: V.show_window(o, inv(W['snow']), END)
    hood = set(X['hood'])
    for o in X['Caldie body']: V.show_window(o, [(PX[2], END - 3)] if o in hood else inv(W['cane']), END)
    for o in X['burst']: V.show_window(o, [(GROW - 8, GROW)], END)
    for k, o in enumerate(X['burst']):
        for f, s in ((GROW - 8, .05), (GROW - 5, 1.2), (GROW - 2, .9), (GROW, 1.5)): A.key(o, 'scale', f, (s,) * 3, 'LINEAR')
    V.show_window(X['tuft'], [(LAND, nxt('L11b'))], END)
    ys = X['sw Yeti']; nr = len(ys['torso']); step = (LAND - PULL - 2) / nr
    for k, row in enumerate(ys['torso']):  # bottom row goes first
        for o in row: V.show_window(o, [(1, HOOK), (GROW, PULL + 2 + round(step * (k + .6))), LOOP], END)
    for k, row in enumerate(ys['arms']):
        for o in row: V.show_window(o, [(1, HOOK), (GROW, PULL + 2 + round(step * (k * 1.4 + .5))), LOOP], END)
    for o in ys['emblem']: V.show_window(o, [(1, HOOK), (GROW, PULL + 2 + round(step * 3)), LOOP], END)
    V.show_window(ys['thread'], [(1, HOOK), (GROW, SLIDE + 12), LOOP], END)
    ys['thread'].scale = (.8,) * 3
    for n, fr in (('Michael', [*range(DRESS_MIK, PX[0], 2)]), ('Wayne', [*range(at('L02'), GROW, 2)]), ('Yeti', [*range(1, HOOK, 2), *range(GROW, SLIDE + 12, 2)])): hang(scene, X['sw ' + n]['thread'], fr)
    pop_in(X['deer'][0], NOSE); pop_in(X['deer'][1], NOSE, 1.5)
    for o in X['snow'][:2]: pop_in(o, SNOW, 1.12)
    pop_in(X['cane'][0], CANE, 1.1)
    nl = X['noselight']
    for f in range(1, END, 3): nl.energy = (60 * (.5 + .5 * math.sin(f * .45)) + 12) if f < HOOK or NOSE <= f < PX[0] or f >= END - 3 else 0.; nl.energy = max(nl.energy, 260. if NOSE <= f < NOSE + 5 else 0.); nl.keyframe_insert('energy', frame=f)
    # ---- poofs
    def at_f(f, o, dz=0): scene.frame_set(f); return pos(o) + Vector((0, 0, dz))
    sparks = ('FF3B30', 'FFD23F', 'FFFFFF'); sn = ('FFFFFF', 'D7EBFF'); cn = ('E31B2E', 'FFFFFF'); fr = ('FFFFFF', 'D7EBFF', 'B9D9F5')
    poof(at_f(NOSE, cast['Michael']['Head'], .45), NOSE, sparks, 14, .05, .7); poof(at_f(SNOW, cast['Mir']['Torso'], .1), SNOW, sn, 24, .12, 1.0); poof(at_f(CANE, cast['Caldie']['Torso'], .1), CANE, cn, 14, .07, .85)
    poof(at_f(GROW, cast['Wayne']['Torso'], .3), GROW, fr, 26, .2, 1.3); poof(at_f(TOP, cast['Yeti']['Head'], .2), TOP, ('FFD23F', 'FFFFFF'), 10, .12, 1.1); poof(Vector((YSTOP[0], YSTOP[1], .9)), LAND - 1, fr, 30, .12, 1.7, 15)
    poof(at_f(PX[0], cast['Michael']['Head'], .4), PX[0], sparks, 12, .06, .7); poof(at_f(PX[1], cast['Mir']['Torso']), PX[1], sn, 20, .17, 1.0); poof(at_f(PX[2] - 1, cast['Caldie']['Torso']), PX[2], cn, 16, .14, .9)
    poof(Vector((HX, DOORY - .4, 1.8)), DOORS, ('E8D5B5', 'FFFFFF', '2E6FD0'), 30, .26, 2.0, 18)
    # ---- the glowing sack and the flying sweaters
    G = empty('Sweater sack', c, (0, 0, 0)); red = color('Sack red', 'C4122F', rough=.9); glow = emit_mat('Sack glow', rig.srgb('FFC93C'), 3.2)
    s = sphere('Sack body', c, .46, (0, 0, .4), red, G, scale=(1.05, .95, .9), segs=20); s['solid'] = True
    cyl('Sack neck', c, .3, .16, (0, 0, .78), red, G, r2=.36); cyl('Sack mouth', c, .3, .03, (0, 0, .87), glow, G); rig.torus('Sack cord', c, .31, .03, (0, 0, .74), color('Sack cord', 'FFD23F'), G)
    for k in range(5): a = -math.pi / 2 + (k - 2) * .42; sphere('Sack star', c, .055, (.46 * math.cos(a), .43 * math.sin(a), .36 + .14 * (k % 2)), glow, G, segs=8)
    for k, h in enumerate(('2F6FDE', '7B2CBF', '1FA34A')): box('Sack sweater', c, (.26, .12, .2), (-.14 + .14 * k, -.02, .9), color('Knit ' + h, h, rough=.95), G, rot=(.2, .3 * (k - 1), 0))
    for o in G.children_recursive:
        if not o.get('solid'): o['noclip'] = True
    d0 = at('L02b'); d1 = at('L02b', .14)
    for k, y, z in ((0, -1.98, .3), (4, -2.12, .42), (d1 - d0 - 5, -2.3, .3), (d1 - d0 - 2, -2.7, .42), (d1 - d0, SK[1] + .1, 0.), (d1 - d0 + 3, SK[1] + .1, .12), (d1 - d0 + 6, SK[1] + .1, 0.)): A.key(G, 'location', d0 + k, (SK[0], y, z), 'LINEAR')
    for k, sz in ((d1 - d0 - 1, 1.), (d1 - d0 + 1, .72), (d1 - d0 + 4, 1.1), (d1 - d0 + 8, 1.)): A.key(G, 'scale', d0 + k, (1 / math.sqrt(sz), 1 / math.sqrt(sz), sz), 'LINEAR')
    A.key(G, 'location', at('L03') - 1, (SK[0], SK[1] + .1, 0), 'CONSTANT'); A.key(G, 'location', at('L03'), (-2.4, .9, 0), 'CONSTANT')  # out of the way behind the group
    A.key(G, 'location', at('L12'), (SK2[0], SK2[1], 0), 'CONSTANT')
    for f in range(g0 := at('L12', .70), END, 2): A.key(G, 'location', f, (SK2[0], SK2[1], .04 * abs(math.sin(f * .7))), 'LINEAR')
    V.show_window(G, [(d0, at('L07')), (at('L12'), END - 3)], END)
    sl = bpy.data.lights.new('Sack light', 'POINT'); sl.color = (1, .78, .3); sl.energy = 90; sl.shadow_soft_size = .3; so = bpy.data.objects.new('Sack light', sl); c.objects.link(so); so.parent = G; so.location = (0, 0, 1.2)
    def fold(name, base, trim, parent=None):
        e = empty(name, c, (0, 0, 0), parent); b_, t_ = color('Knit ' + base, base, rough=.95), color('Knit ' + trim, trim, rough=.95)
        box(name + ' body', c, (.52, .09, .5), (0, 0, 0), b_, e, bevel=.03); box(name + ' hem', c, (.54, .1, .08), (0, 0, -.22), t_, e); box(name + ' neck', c, (.24, .1, .06), (0, 0, .26), t_, e)
        for s in (-1, 1): box(name + ' sleeve', c, (.17, .08, .42), (.36 * s, 0, .06), b_, e, rot=(0, -.45 * s, 0)); box(name + ' cuff', c, (.18, .09, .07), (.45 * s, 0, -.12), t_, e, rot=(0, -.45 * s, 0))
        for o in e.children_recursive: o['noclip'] = True
        e['noclip'] = True; return e
    def arc(e, f0, f1, p0, p1, h, spin=(5, 3, 6)):
        for f in range(f0, f1 + 1): u = (f - f0) / (f1 - f0); A.key(e, 'location', f, Vector(p0).lerp(Vector(p1), u) + Vector((0, 0, h * math.sin(math.pi * u))), 'LINEAR'); A.key(e, 'rotation_euler', f, tuple(x * u for x in spin), 'LINEAR')
        V.show_window(e, [(f0, f1)], END)
    src = (SK[0], SK[1] + .1, .95)
    arc(fold('Flying sweater a', '1B7F4B', 'E63946'), d1 + 2, DRESS_MIK, src, (MIK0[0], MIK0[1], 1.1), 1.1); arc(fold('Flying sweater b', '2F6FDE', 'FFFFFF'), d1 + 6, DRESS_MIR, src, (MIR0[0], MIR0[1], 1.1), 1.4)
    kr = at('L02b', .5); arc(fold('Flying sweater c', 'FF7A00', 'FFFFFF'), d1 + 4, kr, src, (KC0[0] - .5, KC0[1] - .45, 1.0), 1.2)
    for i, (h, t) in enumerate((('7B2CBF', 'FFD23F'), ('E0A526', 'D62839'), ('FF70A6', 'FFFFFF'), ('12B5A5', 'FFD23F'))): arc(fold('Spare sweater %d' % i, h, t), d1 + 1 + 2 * i, d1 + 24 + i, src, ((-5.2, .2), (2.9, -3.8), (-2.9, -4.1), (.9, 2.6))[i] + (.1,), 1.7, (6 + i, 4, 5))
    # KC's own sweater: held at arm's length, then hurled
    K = fold('KC sweater', 'FF7A00', 'FFFFFF', None); thr = at('L05b', .82)
    for s_ in (-1, 1): cyl('Gingerbread arm', c, .03, .12, (.08 * s_, -.056, .04), color('Gingerbread', '9A5B25'), K, axis='X')
    for z, r in ((.1, .06), (.0, .07)): cyl('Gingerbread man', c, r, .014, (0, -.053, z), color('Gingerbread', '9A5B25'), K, axis='Y')
    for x in (-.02, .02): cyl('Gingerbread eye', c, .009, .01, (x, -.064, .115), white, K, axis='Y')
    for o in K.children_recursive: o['noclip'] = True
    for f in range(kr, thr + 1):
        scene.frame_set(f); a, b = pos(cast['KC'].hand('R')), pos(cast['KC'].hand('L')); m = (a + b) / 2; y = cast['KC']['Root'].rotation_euler.z; fw = Vector((math.sin(y), -math.cos(y), 0))
        if f > thr - 10: m = m.lerp(a, smooth((f - thr + 10) / 5.))
        A.key(K, 'location', f, m + fw * .13 + Vector((0, 0, -.12)), 'LINEAR'); A.key(K, 'rotation_euler', f, (0, 0, y), 'LINEAR')
    p0 = Vector(K.location); p1 = Vector((-6.0, 1.6, .15))
    for k in range(0, 21): u = k / 20; A.key(K, 'location', thr + k, p0.lerp(p1, u) + Vector((0, 0, 1.6 * math.sin(math.pi * u))), 'LINEAR'); A.key(K, 'rotation_euler', thr + k, (6 * u, 5 * u, 7 * u), 'LINEAR')
    V.show_window(K, [(kr, at('L06'))], END)
    # ---- slap spark, cookies, plate, drinks
    def cookie(e):
        cyl('Wayne cookie disc', c, .12, .035, (0, -.06, -.1), color('Sugar cookie', 'F2C879'), e, axis='Y')
        for k in range(6): h = ('D62828', '2A9D8F', 'F4D35E', '7B2CBF', 'FF7A00', '3A86FF')[k]; sphere('Cookie sprinkle', c, .018, (.07 * math.cos(k), -.082, -.1 + .07 * math.sin(k)), color('Sprinkle ' + h, h), e, segs=6)
    hand_item('Wayne', 'R', 'Wayne cookie', cookie, [(at('L02'), nxt('L02')), (at('L04b'), at('L06b')), (at('L12'), END - 3)])
    def platter(e):
        r = empty('Empty plate turn', c, (0, 0, 0), e); r.rotation_euler = (math.radians(95), 0, 0); r.location = (0, 0, -.1)
        cyl('Empty plate', c, .24, .025, (0, 0, 0), white, r, axis='Y', verts=28); rig.torus('Empty plate rim', c, .2, .016, (0, -.016, 0), color('Plate red', 'D62839'), r, rot=(math.pi / 2, 0, 0))
        for k in range(5): sphere('Cookie crumb', c, .02, (.09 * math.cos(k * 1.4), -.03, .09 * math.sin(k * 1.4)), color('Sugar cookie', 'F2C879'), r, segs=6)
    hand_item('KC', 'R', 'KC empty plate', platter, [(at('L10b'), at('L11'))])
    cup = V.handprop(cast['Terry'], 'R', 'Terry cup', 'coffee', c); V.show_window(cup, [(at('L09'), nxt('L09b')), (at('L12b'), END - 3)], END)
    for o in [cup, *cup.children_recursive]: o['noclip'] = True
    # Terry's hat: on until the roar, then it flies
    V.show_window(X['hat'], [(at('L09'), ROAR + 1)], END)
    for o in X['locs']: V.show_window(o, [(ROAR + 1, END + 1)], END)
    F = empty('Flying hat', c, (0, 0, 0)); santa_hat(c, F); p = at_f(ROAR, X['hat'])
    for o in F.children_recursive: o['noclip'] = True
    for k in range(0, 21): u = k / 20; A.key(F, 'location', ROAR + 1 + k, p + Vector((.12 * u, -2.6 * u, 1.5 * u - 2.6 * u * u)), 'LINEAR'); A.key(F, 'rotation_euler', ROAR + 1 + k, (u * 7, u * 2, u * 4), 'LINEAR')
    V.show_window(F, [(ROAR + 1, ROAR + 22)], END)
    rnd = random.Random(3); spit = V._fx_mat('FX roar line', rig.srgb('FFFFFF'), 3, alpha=.6, grad=True)
    for f in range(ROAR, ROAR + 44, 2):  # roar wind from his mouth past Terry
        scene.frame_set(f); m = cast['Yeti']['Head'].matrix_world @ Vector((0, -.3, .12)); t = Vector((HX + 2.75, 5.0, 1.45))
        for j in range(3): d = Vector((0, rnd.uniform(-.55, .55), rnd.uniform(-.5, .6))); V._card(c, scene, 'FX roar', m.lerp(t, .1) + d * .3, m.lerp(t, rnd.uniform(.6, .95)) + d, .05, spit, f, [(f, f + 2)])
    # ---- the couch goes over
    C = empty('Flipped couch', c, (E39.COUCH[0], E39.COUCH[1], .53)); parts = [o for o in bpy.data.objects if o.name.startswith('Couch')]
    bpy.context.view_layer.update()
    for o in parts: mw = o.matrix_world.copy(); o.parent = C; o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_basis = Matrix.Translation(-C.location) @ mw
    q0 = Vector(C.location); q1 = Vector((COUCH1[0], COUCH1[1], .56)); A.key(C, 'location', 1, q0, 'CONSTANT'); A.key(C, 'rotation_euler', 1, (0, 0, 0), 'CONSTANT'); n = 25
    for k in range(n + 1): u = k / n; A.key(C, 'location', FLIP + k, q0.lerp(q1, u) + Vector((0, 0, 3.0 * math.sin(math.pi * min(1, u ** .85)))), 'LINEAR'); A.key(C, 'rotation_euler', FLIP + k, (0, math.radians(540) * u, .06 * math.sin(math.pi * u)), 'LINEAR')
    for k, z in ((n + 2, .18), (n + 4, 0)): A.key(C, 'location', FLIP + k, q1 + Vector((0, 0, z)), 'LINEAR')
    poof(q1 - Vector((0, 0, .4)), FLIP + n, ('E8D5B5', 'FFFFFF'), 18, .2, 1.6, 15)
    # ---- the cookie plate is swallowed whole
    ck = [o for o in bpy.data.objects if o.name.startswith(('Cookie plate', 'Sugar cookie'))]; f3 = at('L07', .70)
    for o in ck: V.show_window(o, [(at('L02'), f3)], END)
    Q = empty('Swallowed plate', c, (0, 0, 0)); cyl('Swallowed plate disc', c, .34, .03, (0, 0, 0), white, Q, verts=28)
    for k in range(9): cyl('Swallowed cookie', c, .08, .035, (.17 * math.cos(k * .7), .17 * math.sin(k * .7), .035 + .03 * (k % 3)), color('Sugar cookie', 'F2C879'), Q)
    for o in Q.children_recursive: o['noclip'] = True
    g1 = nxt('L07')
    for f in range(f3, g1):
        scene.frame_set(f); mouth = cast['Yeti']['Head'].matrix_world @ Vector((0, -.24, .1)); hh = (pos(cast['Yeti'].hand('R')) + pos(cast['Yeti'].hand('L'))) / 2 + Vector((0, 0, .25)); u = (f - f3) / (g1 - f3 - 1); v = smooth((u - .25) / .35)
        A.key(Q, 'location', f, hh.lerp(mouth, v) + Vector((0, 0, .35 * math.sin(math.pi * v))), 'LINEAR'); A.key(Q, 'rotation_euler', f, (.9 * v, 0, 0), 'LINEAR'); A.key(Q, 'scale', f, (max(.02, 1 - smooth((u - .55) / .12)),) * 3, 'LINEAR')
    V.show_window(Q, [(f3, g1)], END); scene.frame_set(f3 + round(.62 * (g1 - f3)))
    poof(cast['Yeti']['Head'].matrix_world @ Vector((0, -.4, .05)), f3 + round(.62 * (g1 - f3)), ('F2C879', 'FFFFFF', 'D62839'), 18, .06, .8, 14)
    # ceiling ornaments shake loose when his head reaches them
    rnd = random.Random(9)
    for i in range(9):
        h = ('E63946', 'FFD23F', '2EC4B6', '3A86FF', 'FF70A6')[i % 5]; o = sphere('Falling ornament', c, .12, (0, 0, 0), color('Ornament ' + h, h, rough=.25), segs=12); o['noclip'] = True; x, y = rnd.uniform(-4, 3), rnd.uniform(-1.8, .2); f0 = TOP + i % 4
        for k in range(0, nxt('L06b') + 20 - f0, 2): t = k / 30; z = 4.4 - 4.9 * t * t; z = z if z > .12 else .12 + .5 * abs(math.sin((t - .93) * 6)) * math.exp(-(t - .93) * 3); A.key(o, 'location', f0 + k, (x, y, z), 'LINEAR')
        V.show_window(o, [(f0, at('L07'))], END)
    # ---- Terry's sweater: a toothy shadow fills the back wall
    rex(c)


def rex(c):
    """flat T-Rex silhouette that rises behind the squad, jaws open toward the room"""
    out = [(-2.6, 3.25), (-2.45, 3.62), (-1.9, 3.95), (-1.1, 4.1), (-.4, 3.95), (.05, 3.5), (.3, 2.9), (.75, 2.35), (1.5, 1.9), (2.4, 1.35), (3.3, .6), (3.6, .25), (2.6, .55), (1.75, .75), (1.5, .55), (1.45, .0), (.75, .0), (.7, .45), (.45, .75), (.1, .5), (.0, .0), (-.75, .0), (-.6, .65), (-.75, 1.25), (-.85, 1.6),
           (-1.3, 1.5), (-1.55, 1.2), (-1.7, 1.3), (-1.45, 1.72), (-.95, 1.95), (-.85, 2.25), (-1.15, 2.4), (-1.9, 2.35), (-2.35, 2.5), (-2.3, 2.72), (-1.5, 2.85), (-1.0, 3.0), (-1.6, 3.1)]
    e = empty('T-Rex shadow', c, (-.6, 5.1, 0)); me = bpy.data.meshes.new('T-Rex shadow'); me.from_pydata([(x, 0, z) for x, z in out], [], [tuple(range(len(out)))]); me.materials.append(emit_mat('T-Rex dark', rig.srgb('0E0716'), 1.0))
    o = bpy.data.objects.new('T-Rex silhouette', me); c.objects.link(o); o.parent = e; white = emit_mat('T-Rex tooth', rig.srgb('FFF7E0'), 1.6)
    def tooth(x, z, up, s=.17):
        m = bpy.data.meshes.new('T-Rex tooth'); m.from_pydata([(x - s * .45, -.02, z), (x + s * .45, -.02, z), (x, -.02, z + (s if up else -s) * 1.35)], [], [(0, 1, 2)]); m.materials.append(white); t = bpy.data.objects.new('T-Rex tooth', m); c.objects.link(t); t.parent = e
    for k in range(7): tooth(-2.35 + .21 * k, 3.22 - .03 * k, False)
    for k in range(5): tooth(-2.2 + .21 * k, 2.68 + .025 * k, True, .14)
    cyl('T-Rex eye', c, .13, .02, (-1.3, -.03, 3.72), emit_mat('T-Rex eye glow', rig.srgb('FF2A1F'), 9), e, axis='Y'); cyl('T-Rex pupil', c, .05, .02, (-1.32, -.05, 3.71), emit_mat('T-Rex dark', rig.srgb('0E0716'), 1.0), e, axis='Y')
    for x in [e, *e.children_recursive]: x['noclip'] = True
    for k, (sx, sz) in ((0, (.7, .02)), (5, (1.06, 1.1)), (8, (.97, .96)), (11, (1, 1)), (16, (1.0, 1.0))): A.key(e, 'scale', SHADOW - 2 + k, (sx, 1, sz), 'LINEAR')
    for f in range(SHADOW + 14, END - 3, 2): k = (f - SHADOW - 14) / 22.; A.key(e, 'scale', f, (1 + .18 * k, 1, 1 + .06 * k), 'LINEAR'); A.key(e, 'location', f, (-.6 + .12 * math.sin(f * .6), 5.1 - 1.0 * min(1, k), 0), 'LINEAR')
    V.show_window(e, [(SHADOW - 2, END - 3)], END)
    rl = bpy.data.lights.new('T-Rex rim', 'POINT'); rl.color = (1, .15, .1); rl.shadow_soft_size = .8; ro = bpy.data.objects.new('T-Rex rim', rl); c.objects.link(ro); ro.location = (-1.6, 3.6, 3.4)
    for f, en in ((1, 0), (SHADOW - 3, 0), (SHADOW + 2, 700), (END - 4, 700), (END - 3, 0)): rl.energy = en; rl.keyframe_insert('energy', frame=f)


# ------------------------------------------------------------------ build
CAPTION_FIX = {'L02 3': (.04, 1.), 'L02b 2': (.075, 1.), 'L03 2': (.05, 1.), 'L04 1': (.04, 1.), 'L06 1': (.05, 1.), 'L07b 1': (.04, 1.), 'L10b 1': (.04, 1.), 'L12 2': (.12, .93)}                        # ECU context -> (shift up, zoom) so mouths stay above the captions (filled after looking at stills)


FILL = ('L03 1', 'L11 2', 'L11b 1', 'L05b 3', 'L10 1')   # besides every close-up


def face_fill(scene, cov, cast):
    """one soft shadowless light beside the lens on close-ups, so dark faces read; off in every other shot"""
    c = coll('EP43 face fill'); l = bpy.data.lights.new('Face fill', 'POINT'); l.color = (1, .93, .84); l.shadow_soft_size = .5; l.use_shadow = False; l.specular_factor = .2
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
    act = l.animation_data.action
    for fc in A.fcurves(l):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'


KFILL = 16.


def main():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene; V.render_settings(scene, END)
    V.sky(scene, '2F80ED', '5AA9F5', .55)
    lc = coll('EP43 lounge'); E39.lounge(lc); lounge_extras(lc); hc = coll('EP43 hall'); E39.hall(hc); hall_extras(hc)
    cast, X = new_cast(); mains = list(cast); kids = ('KC', 'Mir', 'Michael', 'Wayne', 'Caldie', 'Terry')
    c = coll('EP43 props and effects')
    segs = blocking(); mail_cart(c)
    perf = V.Perf(scene, fluid=True)
    PANIC_WIN = [(1, HOOK), (NOSE, at('L06')), (GROW, nxt('L07b')), (at('L08'), nxt('L08c')), (SHADOW, END - 3)]
    perf.panic = PANIC_WIN
    windows = {n: [] for n in mains}
    for a, b, sid, moves in segs:
        line = next((r for r in P['lines'] if r['f0'] <= a < max(r['f1'], nxt(r['id']))), None)
        spk = WHO.get(line['speaker'], line['speaker']) if line else None
        perf.focus_name = 'Yeti' if 'Yeti' in moves and any(x <= a < y for x, y in PANIC_WIN) else spk
        perf.focus = Vector(moves[perf.focus_name]['p0']) if perf.focus_name in moves else None
        for n, mv in moves.items():
            perf.run(cast[n], a, b, mv, speaking=(n == spk and not line['vo']), seed=sum(map(ord, n)) + a)
            windows[n].append((a, b))
    custom_motion(cast); roll_cart(cast); head_pop(scene, cast)
    part = lambda n, *w: [o for o in cast[n]['Root'].children_recursive if o.type == 'MESH' and o.name.startswith(w)]
    clear_floor(scene, cast['Yeti'], part('Yeti', 'Yeti foot'), [*range(1, HOOK), *range(GROW, LAND)])
    clear_floor(scene, cast['KC'], part('KC', 'KC_'), range(FLIP - 4, at('L07', .70))); clear_floor(scene, cast['Caldie'], part('Caldie', 'Cane ring'), range(CANE, at('L05b', .58)))
    V.secondary({n: cast[n] for n in mains}, END)
    effects(scene, cast, c, X); door_panels(c); yarns(scene, cast, c, X)
    loopers = ('KC', 'Mir', 'Michael', 'Caldie', 'Yeti')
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
    shots = V.Shots(scene, cast, H, shakes=[(8, .05), (70, .04), (TOP, .09), (FLIP, .07), (FLIP + 25, .05), (DOORS, .10), (HEADPOP - 2, .05), (ROAR, .06), (SLIDE, .04), (PULL, .05), (LAND, .08), (SHADOW, .07)])
    shots.kscale = 1.6
    seg_set = lambda f: next(s for a, b, s, m in segs if a <= f < b)
    def inwin(n, f0, f1):
        cur = None
        for x, y in sorted(windows.get(n, [])):
            cur = [x, y] if cur is None or x > cur[1] else [cur[0], max(cur[1], y)]
            if cur[0] <= f0 and f1 <= cur[1]: return True
        return False
    for i, row in enumerate(P['lines']):
        a = row['f0'] if i else 1; b = nxt(row['id'])
        plan = SHOTS[row['id']]; cap = 45 if row['id'] == 'L01' else 72
        n = max(min(len(plan), (b - a) // 23), math.ceil((b - a) / cap), 1)
        cuts = [a + round((b - a) * k / n) for k in range(n + 1)]
        if row['id'] in SPLIT: cuts = [a, *SPLIT[row['id']], b]; n = len(cuts) - 1
        for k in range(n):
            st, subj, lis, *opt = plan[k % len(plan)]; opt = opt[0] if opt else {}
            f0, f1 = cuts[k], cuts[k + 1]; ctx = row['id'] + ' ' + str(k + 1); last = shots.cov.shots[-1]['style'] if shots.cov.shots else None
            if (opt.get('fixed') or opt.get('track')) and last == st: print('STYLE swap', ctx, st, flush=True); st = TRACK if st == WIDE else WIDE
            if not inwin(subj, f0, f1): print('SUBJECT not present', ctx, subj, f0, f1, flush=True)
            if opt.get('track'):
                cam = shots.cov.shot(f0, f1, st, ctx, (0, 0, 0), (0, 1, 0), opt['lens'], track=opt['track'])
                shots.cov.shots[-1].update(subject=subj, ots=False, stunt=row['id'] in STUNT, set_id='hall'); bpy.data.objects[shots.cov.shots[-1]['camera']]['dolly'] = True
            else:
                shots.add(f0, f1, st, subj, ctx, set_id=opt.get('set') or seg_set(f0), stunt=row['id'] in STUNT, fixed=opt.get('fixed'))
    cov = shots.cov
    V.camera_fx(scene, cov, END, panic=('L01', 'L06b', 'L07', 'L08', 'L08c'), footfalls=perf.footfalls, whip=8.)
    loopcam = V.loop_to_opening(scene, cov, {n: cast[n] for n in mains}, END, keep_objects=(CART['o'],))
    for o, hid in own.items():  # the loop frames must not reveal props that are hidden in the opening
        for f in range(END - 3, END): A.key(o, 'hide_render', f, hid[1], 'CONSTANT'); A.key(o, 'hide_viewport', f, hid[1], 'CONSTANT')
    V.IMPACTS[:] = [B[k] for k in B if k.startswith('IMPACT')]
    V.hitstop(cast, [FLIP, LAND + 1], 3)
    V.squash({k: v for k, v in cast.items()}, perf)
    V.action_fx(scene, coll('EP43 action FX'), cast, perf, END, heavy=('Yeti',))
    V.fx_finalize(scene, cov, cast, END)
    faces = A.Faces({n: cast[n] for n in mains}, END)
    mood = {k: 5 for k in ('L01', 'L05', 'L05b', 'L07', 'L07b', 'L08', 'L08c')}
    for row in P['lines']:
        who = WHO.get(row['speaker'], row['speaker']); e = mood.get(row['id'], 0)
        for n in kids: faces.expr(n, row['f0'], nxt(row['id']), eyes=e, mouth=5 if e == 5 else 0)
        faces.expr('Yeti', row['f0'], nxt(row['id']), eyes=4, mouth=5)
        if not row['vo']: faces.expr(who, row['f0'], row['f1'], eyes=4 if who == 'Yeti' else e); faces.lipsync(who, str(AUD / row['file']), row['start'])
    calm = ('Yeti', 'Terry')
    V.react_faces(faces, segs, mains, skip=calm); V.danger_faces(faces, segs, mains, skip=calm, panic=PANIC_WIN)
    faces.expr('KC', at('L06'), nxt('L06'), eyes=3); faces.expr('KC', at('L10'), nxt('L11'), eyes=4)
    faces.expr('Yeti', SLIDE, PULL, eyes=5, mouth=5); faces.expr('Yeti', PULL, LAND, eyes=5, mouth=5); faces.expr('Terry', 1, END, eyes=2)
    faces.finalize()
    V.pop_light(scene, [(0, 4.1, -4.5), (HX, 6., 3.0)], exposure=-.35)
    for tag_, (up, zoom) in CAPTION_FIX.items():
        cam = next(o for o in bpy.data.objects if o.type == 'CAMERA' and 'ECU' in o.name and o.name.endswith(' ' + tag_)); cam.data.shift_y = -up; cam.data.lens *= zoom
        for fc in (A.fcurves(cam.data) if cam.data.animation_data else ()):
            if fc.data_path == 'lens':
                for k in fc.keyframe_points: k.co.y *= zoom; k.handle_left.y *= zoom; k.handle_right.y *= zoom
    face_fill(scene, cov, cast)
    scene_audio(scene, P, AUD, 'EP43')
    from kc.sets_ep08 import smooth_materials
    smooth_materials()
    for name, frame in B.items(): scene.timeline_markers.new(name, frame=frame)
    scene['qa_v21'] = json.dumps(dict(spectacle_objects=['Yeti_Root', 'Mail cart', 'Yarn line'], exception_windows=[], sets=[dict(id=k, kind=v['kind']) for k, v in SETS.items()], vehicles=[], buildings=[]))
    scene['episode'] = 'EP43'; scene['shots'] = json.dumps(cov.shots)
    from kc import camsmooth_ep43; camsmooth_ep43.apply(scene)
    scene.frame_set(1); op = bpy.data.objects[cov.shots[0]['camera']]; loopcam.animation_data_clear(); loopcam.data.animation_data_clear()
    loopcam.matrix_world = op.matrix_world.copy(); loopcam.data.lens = op.data.lens
    scene.frame_set(1); scene.camera = op
    bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'ep43.blend'))
    (REPORT / 'build.log').write_text(f'Built {END - 1} frames, {len(cov.shots)} shots; no extras (story: only the squad is left in the dorm over the holidays)', encoding='utf-8')


if __name__ == '__main__':
    try: main()
    except Exception:
        (REPORT / 'build.log').write_text(traceback.format_exc(), encoding='utf-8'); raise
