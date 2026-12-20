"""EP46 Never Interrupt Thayah's Prayer: Michael's lunch money, Mir's dream girl Thayah, a cafe that freezes when she prays, a hollow Bible
with a pizza cutter, Mir Vision, a white-and-gold toy laser cannon, KC wins with her own rule (nobody blessed the dessert), campus police wait
for the Amen, and she looks at the camera from the back of the police car. Cafe and curb are new, the hallway is the EP39 set (imported),
Mir Vision is its own pink cloud set. Structure follows ep45.py. No overlay text (EP38+ rule)."""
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

ROOT = HERE.parents[1]; AUD = ROOT / 'Audio/EP46'; REPORT = HERE / 'renders/EP46'
REPORT.mkdir(parents=True, exist_ok=True)
P = json.loads((AUD / 'timeline.json').read_text(encoding='utf-8')); END = P['end']
ROWS = {r['id']: r for r in P['lines']}; B = P['beats']
def who(row): return {'Campus Officer': 'Cop1'}.get(row['speaker'], row['speaker'])
def at(lid, t=0): r = ROWS[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
def nxt(lid):
    ids = [r['id'] for r in P['lines']]; i = ids.index(lid)
    return P['lines'][i + 1]['f0'] if i + 1 < len(ids) else END - 3
def lerp(a, b, t): return a + (b - a) * t

HX, VX, CX = 40., 80., 120.                           # EP39 hallway, Mir Vision, dorm curb (the cafe is at x = 0)
HOOK = ROWS['L02']['f0']; LOOP = (END - 3, END + 1)
UNF, DIVE, CASH, DOORS, TRAY = B['B1_UNFREEZE'], B['IMPACT_DIVE'], B['CASH'], B['IMPACT_DOORS'], B['TRAY']
FRZ1, RING, CHAIR, CUTTER, SLICE = B['FREEZE1'], B['RING'], B['IMPACT_CHAIR'], B['CUTTER'], B['SLICE']
VIS1, VIS2, BEHIND, UNFOLD = ROWS['L07']['f0'], B['VISION2'], B['B6_BEHIND'], B['UNFOLD']
BEAMS = (B['IMPACT_BEAM1'], B['IMPACT_BEAM2'], B['BEAM3'], B['BEAM4'])
SLIDE, SPIN, STOP, FRZ2, BURST, HATS, AMEN, CLICK, CURB, LOOK = B['SLIDE'], B['SPIN'], B['IMPACT_STOP'], B['FREEZE2'], B['IMPACT_BURST'], B['HATS'], B['B9_AMEN'], B['CLICK'], B['B10_CURB'], B['LOOK']
TRIM = B['BEAM3'] - 4                                 # the beam that trims one hair off Mir
GRAB = SLIDE - 15                                     # KC's hand passes the dessert pizza
PULL = at('L12b', .5)                                 # Michael pulls the chair leg out of his afro
DN = ('D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', 'D8')
T0 = (0., -1.5)                                       # the high-top lunch table
LT_Y, LT_TOP = 1.8, .80                               # long cafeteria table (they run on it)
W1 = (3.3, -3.3)                                      # small table the beams blow up (hook + BEAM1)
SODA, CHEF = (-5.7, 4.6), (6.1, 2.9)
FT = (4.85, -.75)                                     # the table they flip for cover
TH_CHASE = (-3.4, .2)                                 # Thayah's mark in the chase
TH_HOOK = (-2.6, LT_Y)                                # on the long table in the poster
DESSERT = (3.4, 4.02, 1.09)
CAR = (CX + 5.6, -1.7)                                # police car centre, nose +x


def nc(objs):
    for o in objs if isinstance(objs, (list, tuple)) else [objs]:
        for x in [o, *o.children_recursive]: x['noclip'] = True
    return objs
def glow(name, hexs, s): return emit_mat(name, rig.srgb(hexs), s)


# ------------------------------------------------------------------ sets
def pizza(c, name, loc, r=.32, parent=None, slices=False, dessert=False):
    """a pizza: crust disc + sauce/cheese + toppings; returns root (and slice roots when slices=True)"""
    e = empty(name, c, loc, parent); crust = color('Pizza crust', 'E9A93C'); cheese = color('Pizza cheese', 'FFD447') if not dessert else color('Dessert icing', 'FFF1F6')
    top = color('Pepperoni', 'C8102E') if not dessert else color('Sprinkle pink', 'FF4FA3')
    if not slices:
        cyl(name + ' crust', c, r, .035, (0, 0, .018), crust, e, verts=28); cyl(name + ' cheese', c, r * .88, .012, (0, 0, .04), cheese, e, verts=28)
        rnd = random.Random(len(name))
        for k in range(9 if not dessert else 16):
            a, d = rnd.uniform(0, 6.28), rnd.uniform(.05, r * .7)
            if dessert: box(name + ' sprinkle', c, (.05, .015, .012), (d * math.cos(a), d * math.sin(a), .05), color('Sprinkle ' + ('FF4FA3', '3A86FF', 'FFD23F')[k % 3], ('FF4FA3', '3A86FF', 'FFD23F')[k % 3]), e, bevel=0, rot=(0, 0, a))
            else: cyl(name + ' pepperoni', c, .045, .012, (d * math.cos(a), d * math.sin(a), .052), top, e, verts=12)
        return nc(e)
    out = []
    for k in range(8):
        a = (k + .5) * math.tau / 8; s = empty(name + ' slice', c, (0, 0, 0), e); s['ang'] = a
        me = bpy.data.meshes.new('Slice wedge'); n = 6; vs = [(0, 0, 0)] + [(r * math.cos(a + (j / n - .5) * math.tau / 8), r * math.sin(a + (j / n - .5) * math.tau / 8), 0) for j in range(n + 1)]
        vs += [(x, y, .045) for x, y, _ in vs]; m = len(vs) // 2
        fs = [tuple(range(m))[::-1], tuple(range(m, 2 * m))] + [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)] + [(m - 1, 0, m, 2 * m - 1)]
        me.from_pydata(vs, [], fs); me.materials.append(cheese); ob = bpy.data.objects.new(name + ' slice mesh', me); c.objects.link(ob); ob.parent = s
        cyl(name + ' slice crust', c, .03, r * .38, (r * .93 * math.cos(a), r * .93 * math.sin(a), .02), crust, s, axis='Z', verts=8).scale = (1, 1, .9)
        cyl(name + ' pepperoni', c, .04, .012, (r * .55 * math.cos(a), r * .55 * math.sin(a), .052), top, s, verts=12); out.append(s)
    nc(e); return e, out


def table_round(c, name, x, y, r=.45, h=.76, top_hex='F4F1E8', solid_=True, parent=None):
    e = empty(name, c, (x, y, 0), parent); mk = (lambda *a, **k: solid(*a, **k)) if solid_ else box
    t = cyl(name + ' top', c, r, .05, (0, 0, h - .025), color('Table ' + top_hex, top_hex), e, verts=28)
    if solid_: t['solid'] = True
    p = cyl(name + ' post', c, .06, h - .05, (0, 0, (h - .05) / 2), color('Table chrome', 'C9D2DE', metal=.7, rough=.3), e, verts=12); b = cyl(name + ' foot', c, .26, .04, (0, 0, .02), color('Table chrome', 'C9D2DE', metal=.7, rough=.3), e, verts=20)
    if solid_: p['solid'] = True
    else: nc([t, p])
    nc(b); return e


def chair(c, name, x, y, yaw, hexs='FF7A00', legs=4):
    e = empty(name, c, (x, y, 0)); e.rotation_euler.z = yaw; m = color('Chair ' + hexs, hexs, rough=.4); st = color('Table chrome', 'C9D2DE', metal=.7, rough=.3)
    box(name + ' seat', c, (.44, .42, .05), (0, 0, .46), m, e, bevel=.02); box(name + ' back', c, (.44, .05, .42), (0, .2, .72), m, e, bevel=.02)
    for k, (a, b) in enumerate(((-.19, -.18), (.19, -.18), (-.19, .18), (.19, .18))[:legs]): cyl(name + ' leg', c, .018, .45, (a, b, .225), st, e, verts=8)
    return nc(e)


def cafe(c):
    s = 'cafe'; wall = color('Cafe wall coral', 'FF6B4A'); trim = color('Cafe trim', 'FFFFFF'); low = color('Cafe wainscot teal', '0B4F4E'); X = {}
    solid('Cafe floor', c, (16, 13.2, .15), (0, -.25, -.09), color('Cafe floor', 'F2C14E'))
    nc([box('Cafe tile', c, (.98, .98, .012), (-7.5 + i, -6.3 + j, .006), color('Cafe tile red', '9E1E3F')) for i in range(16) for j in range(13) if (i + j) % 2])
    for sx in (-1, 1):
        tag(solid('cafe side wall', c, (.2, 13.2, 3.9), (7.1 * sx, -.25, 1.95), wall), s, 'wall_surface', None)
        tag(nc([box('cafe wainscot', c, (.05, 13, 1.0), (7.0 * sx - .0, -.25, .5), low), box('cafe rail', c, (.07, 13, .08), (6.99 * sx, -.25, 1.04), trim)]), s, 'wall_detail', 'wainscot-%d' % sx)
    tag(solid('cafe back wall', c, (14.4, .2, 3.9), (0, 6.1, 1.95), wall), s, 'wall_surface', None)
    tag(solid('cafe front wall', c, (14.4, .2, 3.9), (0, -6.6, 1.95), wall), s, 'wall_surface', None)
    tag(nc([box('cafe front wainscot', c, (14, .05, 1.0), (0, -6.48, .5), low), box('cafe back wainscot', c, (14, .05, 1.0), (0, 5.98, .5), low)]), s, 'wall_detail', 'wainscot-fb')
    nc(box('Cafe ceiling', c, (14.4, 13.2, .1), (0, -.25, 3.95), color('Cafe ceiling', '0F6E6C')))
    lamps = nc([box('Cafe ceiling lamp', c, (1.4, .5, .06), (x, y, 3.86), glow('Cafe lamp glow', 'FFF3D6', 3)) for x in (-4.2, 0, 4.2) for y in (-3.6, .2, 3.6)]); tag(lamps, s, 'dressing', 'ceiling-lamps')
    # ceiling fan (stops during every prayer)
    fan = empty('Ceiling fan', c, (0, -.4, 3.55)); cyl('Fan rod', c, .03, .35, (0, 0, .2), color('Fan gold', 'F0B429', metal=.6, rough=.25), fan); cyl('Fan hub', c, .14, .12, (0, 0, 0), color('Fan gold', 'F0B429', metal=.6, rough=.25), fan, verts=18)
    rot = empty('Fan blades', c, (0, 0, -.02), fan)
    for k in range(5): a = k * math.tau / 5; box('Fan blade', c, (.75, .16, .025), (.45 * math.cos(a), .45 * math.sin(a), 0), color('Fan blade', '8B5A2B'), rot, rot=(0, 0, a))
    nc(fan); tag([fan, *fan.children_recursive], s, 'dressing', 'ceiling-fan'); X['fan'] = rot
    # double doors on the left wall (slam open twice)
    dm = color('Cafe door', '2E86DE'); X['doors'] = []
    for k, (y, sgn) in enumerate(((-2.0, 1), (0.0, -1))):
        hinge = empty('Cafe door hinge', c, (-6.97, y, 0)); box('Cafe door leaf', c, (.07, .98, 2.5), (0, .5 * sgn, 1.25), dm, hinge); box('Cafe door window', c, (.08, .5, .7), (0, .5 * sgn, 1.75), glow('Door window', 'BFE8FF', 1.2), hinge)
        box('Cafe door bar', c, (.12, .7, .06), (.05, .5 * sgn, 1.05), color('Table chrome', 'C9D2DE', metal=.7, rough=.3), hinge); nc(hinge); X['doors'].append((hinge, sgn))
    tag(nc([box('Cafe door frame', c, (.06, 2.2, .12), (-6.99, -1.0, 2.56), trim)] + [box('Cafe door frame', c, (.06, .1, 2.6), (-6.99, -1.0 + 1.05 * a, 1.3), trim) for a in (-1, 1)]), s, 'wall_detail', 'doors')
    tag([nc(box('Cafe exit sign', c, (.04, .8, .26), (-6.98, -1.0, 3.0), glow('Exit glow', 'FF4D4D', 3)))], s, 'wall_detail', 'exit')
    # counter + menu board + register + pizza boxes
    tag([solid('Cafe counter', c, (9.0, .8, 1.0), (.8, 4.3, .5), color('Counter teal', '0E8F8A')), nc(box('Cafe counter top', c, (9.1, .9, .06), (.8, 4.3, 1.03), color('Counter top', 'FFF8EC')))] +
        nc([box('Counter panel', c, (.9, .03, .7), (-3.2 + 1.0 * k, 3.88, .5), color('Counter panel', '19B5AE')) for k in range(9)]), s, 'dressing', 'counter')
    tag(nc([box('Menu board', c, (4.6, .06, 1.4), (.8, 5.98, 2.75), color('Menu board', '1C2440')), box('Menu frame', c, (4.75, .04, 1.55), (.8, 6.0, 2.75), color('Fan gold', 'F0B429', metal=.6, rough=.25)),
            label(c, 'Menu text', 'CAMPUS SLICE', (.8, 5.94, 3.15), .32, glow('Menu neon', 'FFD23F', 3), rotation=FRONT), label(c, 'Menu text', 'CHEESE  PEPPERONI  DESSERT', (.8, 5.94, 2.65), .16, glow('Menu white', 'FFFFFF', 2), rotation=FRONT)]), s, 'wall_detail', 'menu')
    tag(nc([box('Register', c, (.45, .35, .3), (-2.6, 4.3, 1.21), color('Register', '2B2D42')), box('Register screen', c, (.36, .04, .2), (-2.6, 4.12, 1.43), glow('Register screen', '8FE3FF', 1.5))]), s, 'dressing', 'register')
    tag(nc([box('Pizza box', c, (.5, .5, .07), (-.9, 4.3, 1.1 + .075 * k), color('Pizza box', 'F2E3C6'), rot=(0, 0, .1 * k)) for k in range(5)]), s, 'dressing', 'pizza-boxes')
    tag(nc([cyl('Cup stack', c, .05, .3, (-1.7 + .14 * k, 4.4, 1.21), color('Cup red', 'E63946'), r2=.06) for k in range(3)]), s, 'dressing', 'cups')
    X['dessert'] = pizza(c, 'Dessert pizza', DESSERT, .3, dessert=True)
    # long cafeteria table + benches
    tag([solid('Long table top', c, (9.6, .9, .08), (0, LT_Y, LT_TOP - .04), color('Long table', 'FFD23F'))] + [solid('Long table leg', c, (.1, .7, LT_TOP - .08), (x, LT_Y, (LT_TOP - .08) / 2), color('Table chrome', 'C9D2DE', metal=.7, rough=.3)) for x in (-4.4, -2.2, 2.2, 4.4)], s, 'dressing', 'long-table')
    bn = []
    for y in (LT_Y - .85, LT_Y + .85):
        for x0, x1 in ((-4.6, -.5), (.5, 4.6)):
            bn += [box('Bench seat', c, (x1 - x0, .36, .05), ((x0 + x1) / 2, y, .44), color('Bench blue', '3A86FF')), box('Bench leg', c, (.05, .3, .42), (x0 + .1, y, .21), color('Table chrome', 'C9D2DE', metal=.7, rough=.3)), box('Bench leg', c, (.05, .3, .42), (x1 - .1, y, .21), color('Table chrome', 'C9D2DE', metal=.7, rough=.3))]
    tag(nc(bn), s, 'dressing', 'benches')
    # the high-top lunch table + small tables + chairs
    X['T0'] = table_round(c, 'Lunch table', *T0, r=.5, h=1.05, top_hex='FFFFFF'); tag([X['T0'], *X['T0'].children_recursive], s, 'dressing', 'lunch-table')
    nap = nc(empty('Napkin holder', c, (T0[0] + .18, T0[1] + .22, 1.05))); box('Napkin chrome', c, (.16, .1, .14), (0, 0, .07), color('Table chrome', 'C9D2DE', metal=.9, rough=.12), nap); box('Napkins', c, (.13, .08, .1), (0, 0, .15), color('Prop white', 'FFFFFF'), nap); nc(nap)
    for k, (x, y, hx) in enumerate(((-3.3, -3.4, '8AC926'), (6.3, -3.2, 'FF70A6'), (-5.6, .9, '9B5DE5'))):
        e = table_round(c, 'Small table', x, y, top_hex=hx); tag([e, *e.children_recursive], s, 'dressing', 'table-%d' % k)
    for k, (x, y, yaw, hx) in enumerate(((-2.75, -3.9, .6, 'FF7A00'), (-3.85, -2.9, 3.6, '3A86FF'), (6.6, -2.65, 2.2, 'FFD23F'), (-6.1, .4, -.6, 'FF7A00'), (-5.1, 1.0, 3.4, '8AC926'))):
        tag([chair(c, 'Cafe chair', x, y, yaw, hx)], s, 'dressing', 'chair-%d' % k)
    # wreck targets: W1 small table, soda machine, cardboard chef (whole + pieces)
    X['W1'] = table_round(c, 'Hook table', *W1, top_hex='FF3EA5', solid_=False)
    X['W1p'] = []
    for k, (dx, a) in enumerate(((-.18, 0), (.18, math.pi))):
        e = empty('Hook table half', c, (W1[0] + dx, W1[1], .74)); half = cyl('Table half', c, .45, .05, (0, 0, 0), color('Table FF3EA5', 'FF3EA5'), e, verts=28); half.scale = (.5, 1, 1); half.location.x = .22 * (1 if k else -1)
        nc(e); X['W1p'].append(e)
    post = empty('Hook table post piece', c, (W1[0], W1[1], .35)); cyl('Post piece', c, .06, .7, (0, 0, 0), color('Table chrome', 'C9D2DE', metal=.7, rough=.3), post, verts=12); nc(post); X['W1p'].append(post)
    sd = empty('Soda machine', c, (*SODA, 0)); sm = solid('Soda body', c, (1.2, .9, 2.0), (0, 0, 1.0), color('Soda red', 'D62828'), sd)
    nc([box('Soda front', c, (.9, .04, 1.2), (0, -.46, 1.2), glow('Soda glow', 'FFE3E3', 1.4), sd), label(c, 'Soda text', 'FIZZ', (0, -.49, 1.85), .22, color('Prop white', 'FFFFFF'), sd, rotation=FRONT)])
    X['soda'] = sd; tag([sd, *sd.children_recursive], s, 'dressing', 'soda-machine')
    X['sodap'] = []
    for k, (z, h) in enumerate(((.5, 1.0), (1.5, 1.0))):
        e = empty('Soda half', c, (SODA[0], SODA[1], z)); box('Soda half body', c, (1.2, .9, h), (0, 0, 0), color('Soda red', 'D62828'), e); box('Soda half glow', c, (.9, .04, h * .6), (0, -.46, 0), glow('Soda glow', 'FFE3E3', 1.4), e); nc(e); X['sodap'].append(e)
    ch = empty('Cardboard chef', c, (*CHEF, 0)); ch.rotation_euler.z = math.radians(-60)
    box('Chef board body', c, (.62, .03, 1.05), (0, 0, .6), color('Chef white', 'FFFFFF'), ch); sphere('Chef face', c, .2, (0, -.01, 1.3), color('Chef skin', 'E2B48F'), ch, scale=(1, .15, 1), segs=14)
    box('Chef hat', c, (.3, .03, .3), (0, 0, 1.6), color('Chef white', 'FFFFFF'), ch); box('Chef stand', c, (.3, .4, .04), (0, .15, .02), color('Cardboard', 'C69C6D'), ch); label(c, 'Chef sign', 'TRY IT!', (0, -.02, .5), .1, color('Soda red', 'D62828'), ch, rotation=FRONT)
    nc(ch); X['chef'] = ch; tag([ch, *ch.children_recursive], s, 'dressing', 'cardboard-chef')
    X['chefp'] = []
    for k, z in enumerate((.45, 1.25)):
        e = empty('Chef half', c, (CHEF[0], CHEF[1], z)); e.rotation_euler.z = math.radians(-60); box('Chef half board', c, (.62, .03, .8), (0, 0, 0), color('Chef white', 'FFFFFF'), e)
        if k: sphere('Chef half face', c, .2, (0, -.01, .1), color('Chef skin', 'E2B48F'), e, scale=(1, .15, 1), segs=14)
        nc(e); X['chefp'].append(e)
    # the flip-over cover table (upright before, on its side after)
    up = empty('Cover table', c, (*FT, 0)); box('Cover top', c, (.9, 1.7, .05), (0, 0, .76), color('Cover wood', 'B5651D'), up)
    for a in (-.35, .35):
        for b in (-.75, .75): box('Cover leg', c, (.05, .05, .74), (a, b, .37), color('Table chrome', 'C9D2DE', metal=.7, rough=.3), up)
    nc(up); X['ft_up'] = up
    fl = empty('Cover table flipped', c, (*FT, 0)); box('Cover top', c, (.05, 1.7, .9), (0, 0, .47), color('Cover wood', 'B5651D'), fl); box('Cover scorch', c, (.01, .5, .4), (-.03, .3, .6), color('Scorch', '1A1210'), fl)
    for b in (-.75, .75):
        for z in (.1, .84): box('Cover leg', c, (.4, .05, .05), (.22, b, z), color('Table chrome', 'C9D2DE', metal=.7, rough=.3), fl)
    nc(fl); X['ft_fl'] = fl
    tag(nc([cyl('Cafe plant pot', c, .25, .45, (6.5, -5.8, .23), color('Pot orange', 'D35400')), sphere('Cafe plant', c, .48, (6.5, -5.8, .9), color('Plant green', '1E9E5A'), segs=10)]), s, 'dressing', 'plant')
    tag(nc([cyl('Cafe clock', c, .3, .05, (4.6, 5.98, 2.9), color('Prop white', 'FFFFFF'), axis='Y', verts=28), box('Clock hand', c, (.025, .02, .2), (4.6, 5.94, 2.98), color('Cone dark', '14161C')), box('Clock hand', c, (.14, .02, .025), (4.66, 5.94, 2.9), color('Cone dark', '14161C'))]), s, 'wall_detail', 'clock')
    tag(nc([box('Cafe window', c, (.06, 1.6, 1.4), (7.0, -2.8, 2.0), glow('Day window', 'BFE6FF', 1.6)), box('Cafe window', c, (.06, 1.6, 1.4), (7.0, 1.4, 2.0), glow('Day window', 'BFE6FF', 1.6))]), s, 'wall_detail', 'windows')
    tag(nc([box('Cafe poster', c, (.9, .04, 1.2), (-4.4, 5.98, 2.2), color('Poster pink', 'FF70A6')), label(c, 'Poster text', 'SLICE NIGHT', (-4.4, 5.94, 2.45), .13, color('Prop white', 'FFFFFF'), rotation=FRONT), cyl('Poster pizza', c, .25, .02, (-4.4, 5.95, 2.0), color('Pizza cheese', 'FFD447'), axis='Y', verts=20)]), s, 'wall_detail', 'poster')
    for k, (x, y) in enumerate(((-4.2, -3.6), (0, .2), (4.2, -3.6), (4.2, 3.0))): light(c, s + ' lamp %d' % k, (x, y, 3.7), (x, y, 0), 260, 2.4, (1, .93, .8))
    light(c, s + ' key', (1.8, -6.2, 3.4), (0, 0, 1.2), 900, 4, (1, .93, .85)); light(c, s + ' fill', (-5, -5.5, 2.8), (0, 1, 1.2), 220, 6, (1, .8, .85))
    light(c, s + ' rim pink', (-6.4, 5.2, 3.2), (0, 0, 1.2), 600, 3, (1, .45, .7)); light(c, s + ' rim cyan', (6.4, 5.2, 3.2), (0, 0, 1.2), 600, 3, (.4, .9, 1))
    return X


def vision(c):
    """Mir Vision: pink clouds, gold light, a harp, angels with pizza halos"""
    s = 'vision'; X = {}
    sky = sphere('Vision sky', c, 13., (VX, 0, 0), glow('Vision pink', 'C2286E', 1.5), segs=24); nc(sky); tag([sky], s, 'wall_surface', None)
    solid('Vision floor', c, (16, 16, .1), (VX, 0, -.06), glow('Vision cloud floor', 'FFE3F1', 1.0))
    rnd = random.Random(46); cl = []
    for k in range(70):
        a = rnd.uniform(0, 6.28); d = rnd.uniform(2.6, 9.5); x, y = VX + d * math.cos(a), d * math.sin(a)
        if abs(x - VX) < 1.8 and -3.8 < y < 3.4: continue
        cl.append(sphere('Vision cloud', c, rnd.uniform(.45, 1.1), (x, y, rnd.uniform(-.2, 2.6)), glow('Vision cloud', ('FFD1EA', 'FFB3DA', 'FFE08A')[k % 3], 2.0), segs=12))
    for k in range(24): x, y = VX + rnd.uniform(-1.6, 1.6), rnd.uniform(3.4, 5.2); cl.append(sphere('Vision cloud', c, rnd.uniform(.4, .8), (x, y, rnd.uniform(-.2, .4)), glow('Vision cloud', 'FFC2E2', 2.0), segs=12))
    tag(nc(cl), s, 'dressing', 'clouds')
    gold = color('Harp gold', 'FFC93C', metal=.7, rough=.25); hp = empty('Harp', c, (VX - 1.6, 2.8, 0)); rig.torus('Harp frame', c, .55, .05, (0, 0, 1.1), gold, hp, rot=(math.pi / 2, 0, 0), seg=28)
    cyl('Harp column', c, .05, 1.6, (-.5, 0, .8), gold, hp); cyl('Harp base', c, .3, .1, (0, 0, .05), gold, hp)
    for k in range(8): cyl('Harp string', c, .008, .9 - abs(k - 3.5) * .1, (-.35 + .1 * k, 0, 1.1), glow('Harp string', 'FFFFFF', 2), hp)
    tag(nc([hp, *hp.children_recursive]), s, 'dressing', 'harp')
    X['angels'] = []
    for k, (x, y, z) in enumerate(((VX + 1.9, 3.1, 1.9), (VX - 2.4, 3.8, 2.6), (VX + .5, 4.6, 3.1), (VX + 2.6, 1.6, 2.9))):
        e = empty('Angel', c, (x, y, z)); sk = color('Angel skin', ('8A5636', 'E2B48F', '5A3420', 'C98F68')[k]); sphere('Angel head', c, .2, (0, 0, .25), sk, e, segs=14)
        V.cone('Angel robe', c, .24, .05, .5, (0, 0, -.05), color('Angel robe', 'FFFFFF')).parent = e
        for sx in (-1, 1): sphere('Angel wing', c, .3, (.28 * sx, .08, .1), glow('Angel wing', 'FFFFFF', 1.6), e, scale=(1, .25, .6), segs=12)
        hal = empty('Pizza halo', c, (0, 0, .58), e); pz = pizza(c, 'Halo pizza', (0, 0, 0), .2, hal); hal.rotation_euler.x = .25
        rig.torus('Halo ring', c, .22, .02, (0, 0, .03), glow('Halo gold', 'FFD23F', 4), hal, seg=24)
        nc(e); e['base'] = (x, y, z); X['angels'].append(e)
    for k, e in enumerate(X['angels']): tag([e, *e.children_recursive], s, 'dressing', 'angel-%d' % k)
    tag(nc([box('Vision carpet', c, (1.4, 7, .02), (VX, 3.0, .01), color('Carpet red', 'D62246'))]), s, 'dressing', 'carpet')
    bl = []
    for k, (x, y, hx) in enumerate(((VX - 2.6, 1.8, 'FF2E7E'), (VX + 2.9, 2.4, 'FFD23F'), (VX - 3.4, 3.6, 'FF70A6'))):
        bl += [sphere('Heart balloon', c, .3, (x, y, 2.2), glow('Balloon ' + hx, hx, 1.2), scale=(1, .7, 1.1), segs=14), cyl('Balloon string', c, .006, 1.6, (x, y, 1.3), color('Prop white', 'FFFFFF'), verts=6)]
    tag(nc(bl), s, 'dressing', 'heart-balloons')
    fs_ = [pizza(c, 'Floating slice', (VX + x, y, z), .22) for x, y, z in ((-1.9, .6, 1.9), (2.1, .2, 1.4), (1.2, 3.4, 2.8))]
    tag(fs_, s, 'dressing', 'floating-pizzas')
    tag(nc([cyl('Vision candle', c, .06, .4, (VX + a, 1.4, .2), color('Candle white', 'FFF8EC')) for a in (-.9, .9)] + [sphere('Vision flame', c, .05, (VX + a, 1.4, .45), glow('Flame', 'FFB000', 6), segs=8) for a in (-.9, .9)]), s, 'dressing', 'candles')
    tag(nc([sphere('Vision sun', c, 1.4, (VX, 9.5, 3.5), glow('Vision gold', 'FFE08A', 3), segs=20)]), s, 'wall_detail', 'sun')
    tag(nc([rig.torus('Vision ring', c, 2.6 + .8 * k, .05, (VX, 9.2, 3.5), glow('Vision ring', 'FFD23F', 2.5), None, rot=(math.pi / 2, 0, 0), seg=40) for k in range(3)]), s, 'wall_detail', 'rays')
    light(c, s + ' key', (VX + 1.5, -4.5, 3.2), (VX, 1, 1.2), 700, 4, (1, .85, .9)); light(c, s + ' rim gold', (VX, 4.5, 3.4), (VX, 0, 1.2), 900, 3, (1, .8, .4)); light(c, s + ' fill', (VX - 3, -3, 2.5), (VX, 0, 1.2), 400, 6, (1, .7, .9))
    return X


def police_car(c):
    e = empty('Police car', c, (*CAR, 0)); e.rotation_euler.z = math.radians(90); L, W = 4.4, 1.9
    wh, bk = color('Police white', 'F4F6FA', rough=.25), color('Police black', '15171C', rough=.3); gl = V._fx_mat('FX car glass', rig.srgb('9FC4FF'), .25, alpha=.22); X = {}
    for nm, sz, loc, m in (('body low', (W, L, .55), (0, 0, .58), color('Police blue body', '2B59C3', rough=.25)), ('body door stripe', (W + .02, 2.2, .18), (0, .1, .62), bk), ('cabin pillar fl', (.1, .12, .9), (-(W / 2 - .06), -.75, 1.3), wh), ('cabin pillar fr', (.1, .12, .9), (W / 2 - .06, -.75, 1.3), wh), ('cabin pillar rl', (.1, .12, .9), (-(W / 2 - .06), 1.3, 1.3), wh), ('cabin pillar rr', (.1, .12, .9), (W / 2 - .06, 1.3, 1.3), wh), ('roof', (W - .1, 2.2, .08), (0, .27, 1.79), wh), ('back seat', (W - .3, .55, .1), (0, .95, .78), bk)):
        box('Police ' + nm, c, sz, loc, m, e, bevel=.04)
    for a in (-1, 1): box('Police pillar mid', c, (.1, .1, .9), (a * (W / 2 - .05), .3, 1.3), wh, e)
    for a in (-1, 1):
        for b in (-1, 1): cyl('Police wheel', c, .38, .26, (a * (W / 2 - .06), b * L * .31, .38), bk, e, axis='X', verts=22); cyl('Police rim', c, .22, .28, (a * (W / 2 - .055), b * L * .31, .38), color('Table chrome', 'C9D2DE', metal=.7, rough=.3), e, axis='X', verts=10)
    for a in (-1, 1): label(c, 'Police door text', 'CAMPUS POLICE', (a * (W / 2 + .02), .1, .62), .17, color('Police blue', '1F3A7A'), e, rotation=(math.pi / 2, 0, -a * math.pi / 2))
    bar = empty('Light bar', c, (0, .2, 1.88), e); box('Light bar base', c, (1.3, .25, .08), (0, 0, 0), bk, bar)
    X['red'] = box('Light red', c, (.55, .22, .14), (-.33, 0, .09), glow('Siren red', 'FF1E3C', 8), bar); X['blue'] = box('Light blue', c, (.55, .22, .14), (.33, 0, .09), glow('Siren blue', '2B6BFF', 8), bar)
    for a in (-1, 1): cyl('Police headlight', c, .12, .05, (a * W * .36, -L / 2 - .01, .7), glow('Headlight warm', 'FFE7A0', 6), e, axis='Y', verts=16); box('Police taillight', c, (.3, .04, .12), (a * W * .36, L / 2 + .01, .72), glow('Taillight', 'FF2A2A', 4), e)
    nc(e); X['root'] = e; return X


def curb(c):
    s = 'curb'; x0 = CX
    solid('Curb road', c, (60, 14, .15), (x0, -6.0, -.09), color('Road asphalt', '262A66', rough=.6))
    nc([box('Road dash', c, (1.6, .14, .012), (x0 - 20 + 3.2 * k, -5.6, .0), color('Road paint', 'FFD23F')) for k in range(13)])
    tag([solid('Curb sidewalk', c, (60, 6.2, .15), (x0, 3.1, -.09), color('Sidewalk', 'B0744E')), nc(box('Curb kerb', c, (60, .3, .06), (x0, .05, .0), color('Kerb', 'F2EFE6')))], s, 'dressing', 'sidewalk')
    nc([box('Sidewalk seam', c, (.04, 6.0, .012), (x0 - 18 + 2.0 * k, 3.1, .0), color('Sidewalk seam', 'B7B2A6')) for k in range(19)])
    fac = [solid('Curb dorm', c, (30, .8, 9), (x0, 6.6, 4.5), color('Dorm brick', '7A2A22'))]
    fac += nc([box('Dorm window', c, (1.4, .06, 1.5), (x0 - 12 + 3.4 * i, 6.18, 2.4 + 2.9 * j), glow('Dorm window day', 'BFE6FF', 1.4)) for i in range(8) for j in range(3) if not (i in (3, 4) and j == 0)])
    fac += nc([box('Dorm door', c, (2.2, .08, 2.5), (x0 - .1, 6.18, 1.25), color('Dorm door', '1F3A7A')), box('Dorm awning', c, (3.2, 1.0, .12), (x0 - .1, 5.8, 2.75), color('Awning teal', '0E8F8A')), label(c, 'Dorm sign', 'MILLER HALL', (x0 - .1, 6.15, 3.4), .45, color('Sign gold', 'F4D35E'), rotation=FRONT)])
    tag(fac, s, 'dressing', 'dorm')
    for k, px in enumerate((-7.5, 7.8)): tag(V.lamppost(c, x0 + px, 4.6), s, 'dressing', 'lamp-%d' % k)
    tag(nc([cyl('Curb tree trunk', c, .14, 1.6, (x0 + a, 5.0, .8), color('Bark', '6B3E1E')) for a in (-4.6, 4.9)] + [sphere('Curb tree', c, 1.0, (x0 + a, 5.0, 2.3), color('Hedge', '1E8E4E'), segs=12) for a in (-4.6, 4.9)]), s, 'dressing', 'trees')
    tag(V.bench(c, x0 - 6.2, 4.4), s, 'dressing', 'bench')
    far = []
    for k, (dx, w, h, hx) in enumerate(((-15, 7, 7, '2E86AB'), (-7.5, 6, 5, 'F6AE2D'), (0, 7.5, 8, '8E7DBE'), (8, 6, 6, '3BB273'), (15.5, 7, 7.5, 'E76F51'))):
        far.append(solid('Far building', c, (w, 4, h), (x0 + dx, -16, h / 2), color('Far ' + hx, hx)))
        far += nc([box('Far window', c, (1.0, .06, 1.1), (x0 + dx - w / 2 + 1.2 + 1.7 * i, -13.97, 1.6 + 2.2 * j), glow('Dorm window day', 'BFE6FF', 1.4)) for i in range(int((w - 1) / 1.7)) for j in range(int((h - 1) / 2.2))])
    tag(far, s, 'wall_detail', 'far-side')
    light(c, 'Curb key', (x0 - 3, -8, 6), (x0, 1, 1.2), 2600, 6, (1, .93, .82)); light(c, 'Curb fill', (x0 + 6, -6, 4), (x0, 1, 1.3), 1200, 7, (.75, .85, 1)); light(c, 'Curb rim', (x0, 5.2, 5), (x0, 0, 1.2), 1500, 6, (1, .8, .6))
    return police_car(c)


# ------------------------------------------------------------------ cast
def new_cast():
    h = rig.srgb
    rig.SKIN['Thayah'] = h('8A5232'); rig.CAST['Thayah'] = dict(face='toby', hair='none', hair_col=h('1A110C'), shirt=h('FF3E8E'), crop=True, sleeves='short', pants=h('3D6FD1'), pants_kind='denim', pants_len='shorts', shoes=h('FFFFFF'), sole=h('FF3E8E'), tall=.93)
    cops = dict(Cop1=('C98F68', 'wayne', 'lowcut', '1F3A7A', '14161C'), Cop2=('5A3420', 'dean', 'waves', '2B4C9B', '232A3D'), Cop3=('E2B48F', 'mrm', 'bedhead', '24407F', '3B3F47'))
    for n, (sk, fc, hr, sh, pn) in cops.items(): rig.SKIN[n] = h(sk); rig.CAST[n] = dict(face=fc, hair=hr, hair_col=h('1C130D'), shirt=h(sh), sleeves='long', pants=h(pn), pants_kind='canvas', pants_len='long', shoes=h('0E0E10'), sole=h('050505'), shoe_h=.08)
    rig.SKIN['Wk'] = h('D79B74'); rig.CAST['Wk'] = dict(face='terry', hair='tousled', hair_col=h('2A1A10'), shirt=h('E63946'), sleeves='short', pants=h('1B1B1F'), pants_kind='knit', pants_len='long', shoes=h('2B2D42'), sole=h('FFFFFF'))
    look = dict(D1=('8A5636', '8AC926', '4A2C6B', 'kc', 'lowcut'), D2=('E2B48F', 'FFD23F', '264653', 'mir', 'bedhead'), D3=('5A3420', '3A86FF', 'F2EAD8', 'michael', 'waves'), D4=('C98F68', '9B5DE5', '343A40', 'wayne', 'locs'),
                D5=('6B4226', 'FF6F59', '1D3557', 'dean', 'afro'), D6=('F1C27D', '06D6A0', '6D597A', 'terry', 'bedhead'), D7=('4E2A1E', 'F4A261', '2A9D8F', 'toby', 'tousled'), D8=('D9A066', 'E9C46A', '8D0801', 'mrm', 'locs_up'))
    for n, (skin, shirt, pants, fc, hair) in look.items():
        rig.SKIN[n] = h(skin); rig.CAST[n] = dict(face=fc, hair=hair, hair_col=h('1C130D'), shirt=h(shirt), sleeves='long' if n in ('D1', 'D3') else 'short', pants=h(pants), pants_kind='canvas', pants_len='long', shoes=h('EFE6CF'), sole=h('FBFAF6'), headband=h('F4D35E'), streak=h('C0C0C0'))
    names = ['KC', 'Mir', 'Michael', 'Thayah', 'Cop1', 'Cop2', 'Cop3', 'Wk', *DN]
    cast = V.build_cast(names, {}); X = {}; cc = lambda n: cast[n]['Root'].users_collection[0]
    for n in (*DN, 'Wk', 'Cop2', 'Cop3'): cast[n]['Root']['qa_background_extra'] = True; cast[n]['Root']['qa_outfit_id'] = n + '-outfit'
    gold = color('Chain gold', 'FFB81C', metal=.85, rough=.2); dark = color('Cone dark', '14161C')
    # Thayah: big curly puff, edges, gold hoops, lashes, Bible
    c = cc('Thayah'); a = cast['Thayah']; H = a['Head']; hc = color('Thayah hair', '1A110C', rough=.9); rnd = random.Random(46)
    sphere('Thayah hair cap', c, .232, (0, .03, .3), hc, H, scale=(1, 1, .62), segs=22)
    for k in range(22):
        u, v = rnd.uniform(0, 6.28), rnd.uniform(.0, 1.0); r = .19 * math.sqrt(v)
        sphere('Thayah puff curl', c, rnd.uniform(.08, .11), (r * math.cos(u), .07 + r * math.sin(u) * .7, .42 + .12 * (1 - v) + rnd.uniform(-.02, .02)), hc, H, segs=10)
    cyl('Thayah scrunchie', c, .13, .05, (0, .07, .37), color('Scrunchie gold', 'FFD23F'), H, verts=18)
    for s in (-1, 1):
        rig.torus('Thayah hoop', c, .055, .011, (.21 * s, -.02, .07), gold, H, rot=(0, math.pi / 2, 0), seg=18)
        for k in range(3): box('Thayah lash', c, (.022, .012, .006), (s * (.04 + .025 * k), -.205, .262 + .006 * (k == 1)), dark, H, bevel=0, rot=(0, s * (.5 - .35 * k), 0))
    T = a['Torso']; box('Thayah crop hem', c, (.62, .32, .03), (0, 0, .43), color('Crop hem', 'FFFFFF'), T)
    box('Thayah belt', c, (.62, .32, .05), (0, 0, .03), color('Belt white', 'FFFFFF'), T)
    for s in 'RL': rig.torus('Thayah bracelet', c, .14, .02, (0, 0, -.42), gold, a['Arm' + s], seg=20)
    X['bible'] = bible(c, a)
    # Mir: heart eyes (Mir Vision and the hook)
    c = cc('Mir'); H = cast['Mir']['Head']; hm = glow('Heart pink', 'FF2E7E', 4); X['hearts'] = []
    for s in (-1, 1):
        e = empty('Heart eye', c, (.066 * s, -.215, .22), H)
        for dx in (-.022, .022): sphere('Heart lobe', c, .03, (dx, 0, .012), hm, e, scale=(1, .4, 1), segs=10)
        box('Heart tip', c, (.043, .02, .043), (0, 0, -.014), hm, e, bevel=0, rot=(0, math.radians(45), 0)); nc(e); X['hearts'].append(e)
    # Michael's chair leg (in the afro)
    c = cc('Michael'); X['leg_afro'] = nc(cyl('Chair leg in afro', c, .022, .5, (.12, .05, .52), color('Table chrome', 'C9D2DE', metal=.7, rough=.3), cast['Michael']['Head'], rot=(.4, .9, 0), verts=8))
    X['glasses'] = [o for o in cast['Michael']['Root'].children_recursive if '_Gl' in o.name]
    # officers: caps with badges (on the head, then held at the chest)
    X['caps'] = {}
    for n in ('Cop1', 'Cop2', 'Cop3'):
        c = cc(n); m = color('Cap navy', '1B2A56')
        def cap(par, loc, rot):
            e = empty(n + ' cap', c, loc, par); e.rotation_euler = rot; cyl('Cap crown', c, .235, .14, (0, .0, .05), m, e, verts=26); box('Cap bill', c, (.3, .18, .025), (0, -.27, -.01), color('Cone dark', '14161C'), e, bevel=.01)
            box('Cap badge', c, (.07, .01, .08), (0, -.235, .07), gold, e); return e
        X['caps'][n] = (cap(cast[n]['Head'], (0, 0, .3), (0, 0, 0)), cap(cast[n]['Torso'], (0, -.22, .42), (math.radians(80), 0, 0)))
        T = cast[n]['Torso']; box(n + ' badge', c, (.07, .01, .09), (-.12, -.158, .45), gold, T); box(n + ' belt', c, (.62, .32, .06), (0, 0, .04), color('Cone dark', '14161C'), T); box(n + ' radio', c, (.06, .04, .11), (.15, -.165, .46), color('Cone dark', '14161C'), T)
    # cafe worker: apron + cap
    c = cc('Wk'); T = cast['Wk']['Torso']; box('Worker apron', c, (.5, .02, .52), (0, -.158, .24), color('Prop white', 'FFFFFF'), T); cyl('Worker cap', c, .23, .1, (0, 0, .33), color('Soda red', 'D62828'), cast['Wk']['Head'], verts=24)
    tray = empty('Worker tray', c, (0, -.42, .28), T); box('Tray', c, (.5, .36, .03), (0, 0, 0), color('Tray brown', '8B5A2B'), tray)
    for k, hx in enumerate(('E63946', '3A86FF', 'FFD23F')): cyl('Tray cup', c, .045, .14, (-.15 + .15 * k, 0, .085), color('Cup ' + hx, hx), tray)
    X['tray'] = tray
    # KC: white church usher gloves; soot + cheese after the chase (KC and Michael)
    X['gloves'] = []; X['soot'] = []
    for s in 'RL':
        for o in cast['KC']['Arm' + s].children_recursive:
            pass
        X['gloves'].append(box('Usher glove', cc('KC'), (.32, .32, .15), (0, 0, -.52), color('Glove white', 'FFFFFF', rough=.7), cast['KC']['Arm' + s], bevel=.03))
    for n in ('KC', 'Michael'):
        c = cc(n); T = cast[n]['Torso']; H = cast[n]['Head']; soot = color('Soot', '2A211C', rough=.95); ch_ = color('Melted cheese', 'FFC928', rough=.4)
        X['soot'] += [box(n + ' soot', c, (.22, .01, .16), (.12, -.158, .38), soot, T, bevel=0), box(n + ' soot', c, (.12, .01, .1), (-.14, -.158, .2), soot, T, bevel=0),
                      box(n + ' cheese drip', c, (.16, .012, .22), (-.05, -.16, .48), ch_, T, bevel=0), box(n + ' cheese drip', c, (.05, .012, .14), (-.08, -.162, .32), ch_, T, bevel=0),
                      box(n + ' face soot', c, (.06, .01, .04), (-.1, -.2, .12), soot, H, bevel=0), sphere(n + ' cheese blob', c, .05, (.15, -.05, .36), ch_, H, segs=8)]
    nc(X['soot'])
    for n, x in cast.items(): V.mark_actor(x, n)
    return cast, X


def bible(c, a):
    """big black Bible under her arm (left hand); hollow inside; the cover swings open"""
    e = empty('Bible', c, (0, -.02, -.12), a.hand('L')); e.rotation_euler = (0, math.radians(90), 0)
    blk = color('Bible black', '15131A', rough=.5); gold = color('Bible gold', 'F4C542', metal=.6, rough=.3)
    box('Bible back cover', c, (.36, .025, .46), (0, .07, 0), blk, e); box('Bible spine', c, (.03, .16, .46), (-.18, 0, 0), blk, e)
    for z in (-.2, .2): box('Bible page edge', c, (.33, .13, .025), (0, 0, z), gold, e)
    box('Bible page side', c, (.025, .13, .41), (.165, 0, 0), gold, e); box('Bible hollow', c, (.28, .1, .38), (0, .005, 0), color('Bible hollow', '6B0F1A'), e)
    hinge = empty('Bible cover hinge', c, (-.18, -.07, 0), e); box('Bible front cover', c, (.36, .025, .46), (.18, 0, 0), blk, hinge)
    box('Bible cross v', c, (.035, .008, .2), (.18, -.016, .03), gold, hinge); box('Bible cross h', c, (.12, .008, .035), (.18, -.016, .07), gold, hinge)
    for o in [e, *e.children_recursive]: o['actor'] = 'Thayah'
    return dict(root=e, hinge=hinge)


def cannon(c, name, parent=None, loc=(0, 0, 0)):
    """the toy laser cannon: white body, gold rings and fins, glowing muzzle; points along local -Y"""
    e = empty(name, c, loc, parent); wh = color('Cannon white', 'FFFFFF', rough=.25); gold = color('Cannon gold', 'FFC93C', metal=.7, rough=.25)
    cyl(name + ' body', c, .15, 1.0, (0, -.25, 0), wh, e, axis='Y', verts=24); cyl(name + ' back', c, .19, .25, (0, .32, 0), wh, e, axis='Y', verts=24)
    for y in (-.66, -.3, .1): rig.torus(name + ' ring', c, .158, .03, (0, y, 0), gold, e, rot=(math.pi / 2, 0, 0), seg=24)
    cyl(name + ' muzzle', c, .11, .08, (0, -.78, 0), glow('Cannon muzzle', 'FFF1A8', 8), e, axis='Y', verts=20); rig.torus(name + ' muzzle rim', c, .12, .025, (0, -.79, 0), gold, e, rot=(math.pi / 2, 0, 0), seg=20)
    fins = []
    for k in range(4):
        hg = empty(name + ' fin hinge', c, (0, .2, 0), e); hg.rotation_euler.y = k * math.pi / 2
        box(name + ' fin', c, (.03, .3, .22), (.2, 0, 0), gold, hg); fins.append(hg)
    box(name + ' grip', c, (.06, .1, .22), (0, .05, -.2), gold, e); box(name + ' sight', c, (.04, .16, .08), (0, -.4, .18), glow('Cannon sight', '8FE3FF', 3), e)
    mz = empty(name + ' muzzle point', c, (0, -.86, 0), e)
    nc(e)
    return e, mz, fins


# ------------------------------------------------------------------ lenses
mk_ = lambda sid, x0: (lambda p, q, l: dict(set=sid, fixed=((x0 + p[0], p[1], p[2]), (x0 + q[0], q[1], q[2]), l)))
c_, h_, v_, k_ = mk_('cafe', 0.), mk_('hall', HX), mk_('vision', VX), mk_('curb', CX)
SHOTS = {
    'L01': [(WIDE, 'Thayah', None, c_((4.4, -6.1, 2.6), (-.6, .2, 1.3), 19)), (ECU, 'Thayah', None, c_((-1.55, .55, 2.05), (-2.6, 1.8, 1.95), 30))],
    'L01b': [(TRACK, 'KC', None, c_((1.9, -4.8, 1.6), (.6, -2.5, 1.25), 28)), (WIDE, 'Thayah', None, c_((-3.3, -5.8, 2.4), (-1.6, .6, 1.7), 19)), (TRACK, 'KC', None, c_((.3, -6.1, .9), (.3, -3.5, .7), 20))],
    'L02': [(WIDE, 'Michael', None, c_((.6, -5.4, 2.0), (0, -1.3, 1.2), 20)), (ECU, 'Michael', None, c_((1.1, -.35, 1.6), (-.95, -1.35, 1.45), 30))],
    'L02b': [(TRACK, 'Mir', None, c_((0, -3.6, 1.65), (0, -.55, 1.45), 26)), (WIDE, 'Mir', None, c_((-2.6, -4.6, 2.0), (0, -1.3, 1.2), 22))],
    'L03': [(TRACK, 'KC', None, c_((2.1, -3.1, 1.75), (.4, -.7, 1.4), 26))],
    'L03b': [(ECU, 'Michael', None, c_((1.25, -1.7, 1.6), (-.95, -1.35, 1.45), 30))],
    'L04': [(WIDE, 'Thayah', None, c_((-3.0, -3.9, 1.7), (-6.4, -1.0, 1.35), 22)), (TRACK, 'Wk', None, c_((-.6, -3.8, 1.9), (-3.2, -.4, 1.05), 22)), (ECU, 'Thayah', None, c_((-2.0, -1.8, 1.25), (-3.6, -1.1, 1.5), 28))],
    'L04b': [(TRACK, 'KC', None, c_((-2.2, -3.4, 2.0), (0, -1.25, 1.3), 24))],
    'L04c': [(ECU, 'Mir', None, c_((-1.05, .5, 1.65), (0, -.55, 1.5), 32))],
    'L05': [(ECU, 'Thayah', None, c_((0, -2.7, 1.62), (0, -.5, 1.4), 28)), (WIDE, 'Thayah', None, c_((-2.8, -5.6, 2.6), (0, -.8, 1.3), 19))],
    'L05b': [(ECU, 'Thayah', None, c_((.4, -2.1, 1.55), (0, -.5, 1.42), 32)), (WIDE, 'Thayah', None, c_((-1.6, -4.6, 2.0), (0, -.6, 1.3), 20))],
    'L06': [(ECU, 'Michael', None, c_((.6, -1.2, 1.7), (-1.0, -1.9, 1.5), 30)), (TRACK, 'Michael', None, c_((-2.5, -3.7, 1.6), (-1.0, -1.9, 1.45), 28))],
    'L06b': [(ECU, 'Thayah', None, c_((.3, -2.1, 1.55), (0, -.5, 1.42), 33)), (TRACK, 'Thayah', None, c_((1.2, -2.4, 1.9), (0, -.8, 1.2), 26)), (WIDE, 'Thayah', None, c_((-1.8, -4.0, 2.2), (0, -1.2, 1.2), 22))],
    'L07': [(WIDE, 'Mir', None, v_((.3, -3.5, 1.7), (0, .8, 1.5), 24)), (ECU, 'Mir', None, v_((.2, -2.1, 1.55), (0, -.6, 1.48), 34))],
    'L07b': [(WIDE, 'KC', None, h_((0, 1.2, 1.7), (0, 7.0, 1.2), 22)), (TRACK, 'KC', None, h_((.3, 2.8, 1.65), (-1.45, 5.0, 1.45), 26))],
    'L07c': [(ECU, 'Michael', None, h_((1.4, 3.6, 1.65), (.9, 5.0, 1.5), 32))],
    'L08': [(TRACK, 'Mir', None, h_((0, 3.5, 1.6), (0, 5.9, 1.45), 30)), (WIDE, 'Mir', None, v_((0, -3.7, 1.6), (0, 0, 1.25), 22))],
    'L08b': [(WIDE, 'Thayah', None, h_((0, 1.4, 1.6), (0, 5.2, 1.2), 24))],
    'L09': [(ECU, 'Thayah', None, h_((0, 3.7, 1.5), (0, 5.0, 1.35), 32)), (WIDE, 'Thayah', None, h_((1.8, 2.2, 1.9), (0, 5.2, 1.2), 22))],
    'L10': [(WIDE, 'Michael', None, c_((-1.0, -3.8, 1.5), (1.5, 1.8, 1.4), 20)), (TRACK, 'KC', None, c_((3.9, -2.7, 1.9), (2.8, 1.8, 1.5), 24))],
    'L10b': [(TRACK, 'Mir', None, c_((1.0, -3.6, 1.5), (.6, .4, 1.3), 26)), (WIDE, 'Mir', None, c_((3.4, -3.9, 2.0), (1.8, .4, 1.2), 22))],
    'L10c': [(WIDE, 'KC', None, c_((6.75, -3.0, 1.7), (5.6, -.75, .8), 24)), (ECU, 'KC', None, c_((6.55, 1.7, 1.25), (5.95, .2, .95), 30))],
    'L11': [(WIDE, 'KC', None, c_((6.8, 5.6, 1.9), (5.3, 2.6, 1.0), 20)), (WIDE, 'KC', None, c_((-1.0, 2.42, 1.1), (2.0, 3.15, .75), 22)), (WIDE, 'Thayah', None, c_((-1.2, -2.5, 1.25), (-3.0, .3, .9), 24))],
    'L11b': [(WIDE, 'Cop1', None, c_((-2.0, -3.7, 1.75), (-5.4, -.7, 1.2), 20)), (ECU, 'Cop1', None, c_((-3.9, -1.9, 1.55), (-5.2, -.7, 1.45), 32)), (WIDE, 'Cop1', None, c_((-4.4, -4.3, 1.8), (-5.0, -.6, 1.2), 22))],
    'L11c': [(ECU, 'Thayah', None, c_((-4.9, -1.5, 1.55), (-3.4, .2, 1.4), 28)), (WIDE, 'Thayah', None, c_((-3.0, -3.5, 1.6), (-4.2, -.3, 1.1), 22))],
    'L12': [(WIDE, 'Mir', None, k_((-.6, -6.2, 1.5), (-.2, 1.2, 1.1), 20)), (TRACK, 'Mir', None, k_((.9, -2.6, 2.3), (-.6, 1.6, 1.2), 26))],
    'L12b': [(TRACK, 'Michael', None, k_((.3, -2.2, 2.5), (-1.5, 1.6, 1.35), 30)), (WIDE, 'Michael', None, k_((-.8, -4.3, 2.7), (-1.0, 1.3, 1.0), 22))],
    'L13': [(WIDE, 'KC', None, k_((1.8, -3.6, 2.4), (1.0, 1.8, 1.2), 22)), (ECU, 'Thayah', None, k_((1.6, -1.75, 2.8), (5.1, -1.7, 1.1), 30))],
}
SPLIT = {'L01': (60,), 'L01b': (UNF, DIVE - 8), 'L02': (CASH + 10,), 'L02b': (at('L02b', .5),), 'L04': (TRAY, 552), 'L05': (FRZ1,), 'L05b': (775,), 'L06': (822,), 'L06b': (CUTTER, 915),
         'L07': (958,), 'L07b': (1008,), 'L08': (VIS2,), 'L09': (UNFOLD,), 'L10': (BEAMS[1],), 'L10b': (1382,), 'L10c': (1440,), 'L11': (ROWS['L11']['f0'] + 22, SPIN), 'L11b': (1600, HATS), 'L11c': (1690,),
         'L12': (1740,), 'L12b': (1813,), 'L13': (LOOK,)}
STUNT = ('L01', 'L01b', 'L04', 'L05b', 'L09', 'L10', 'L10b', 'L11', 'L11b')
SETS = {'cafe': dict(kind='interior'), 'hall': dict(kind='interior'), 'vision': dict(kind='interior'), 'curb': dict(kind='exterior')}
CUTS = lambda lid: [ROWS[lid]['f0'] if lid != 'L01' else 1, *SPLIT.get(lid, ()), nxt(lid)]
FREEZES = [(1, UNF, ('KC',)), (FRZ1, ROWS['L05b']['f0'], ('Thayah',)), (FRZ2, AMEN, ('Thayah', 'Cop1', 'Cop2', 'Cop3'))]


# ------------------------------------------------------------------ blocking
def blocking():
    S = []; L = lambda p: (p[0], p[1], 0); hx = lambda x, y: (HX + x, y); vx = lambda x, y: (VX + x, y); kx = lambda x, y: (CX + x, y)
    st = lambda q, t=None, yaw=None, **k: dict(kind=k.pop('kind', 'stand'), p0=L(q), yaw=yaw if yaw is not None else (face(q, t) if t else 0), **k)
    go = lambda kind, q, r, **k: dict(kind=kind, p0=L(q), p1=L(r), **k)
    seg = lambda a, e, sid, m: S.append((a, e, sid, m))
    scared = dict(ArmR=(-118, -20, 0), ArmL=(-118, 20, 0)); hold_c = dict(ArmR=(-82, 0, -8), ArmL=(-80, 0, 16)); pray = dict(ArmR=(-62, 0, 34), ArmL=(-62, 0, -34), Head=(14, 0, 0))
    bib = dict(ArmL=(-14, -8, 0)); laugh = dict(ArmR=(-20, 30, 0), ArmL=(-60, -10, 30), Torso=(14, 0, 0))
    # cafe background: worker + diners
    def crowd(a, e, worker=None, frozen_look=None):
        out = dict(D1=st((6.3, -5.2), T0), D2=st((-5.1, -5.2), T0), D3=st((4.8, -4.6), T0), D4=st((-5.4, 3.25), yaw=150))
        out['Wk'] = worker or st((-1.0, 5.45), yaw=0, pose=dict(ArmR=(-50, 0, 10), ArmL=(-50, 0, -10)))
        seg(a, e, 'cafe', out)
    KS, MS, RS = (1.3, -1.45), (-1.3, -1.45), (0, -.15)            # lunch marks: KC, Michael, Mir
    # ---- L01 + L01b: the frozen poster
    c = CUTS('L01b'); crowd(1, HOOK, worker=st((-1.0, 5.42), yaw=0, pose=dict(ArmR=(-165, 0, 12), ArmL=(-35, 0, -8))))
    seg(1, c[2] + 4, 'cafe', dict(Thayah=st(TH_HOOK, W1, ground=LT_TOP, pose=hold_c)))
    seg(1, UNF + 9, 'cafe', dict(Mir=st((2.6, .4), yaw=-20, z=.55, pose=dict(ArmR=(-150, 0, 40), ArmL=(-150, 0, -40), Head=(-10, 0, 0)))))
    seg(c[2] + 4, HOOK, 'cafe', dict(Thayah=st(TH_HOOK, (2.2, -4.6), ground=LT_TOP, pose=hold_c)))
    tip = dict(ArmR=(-70, 0, 12), ArmL=(-74, 0, -14), Torso=(6, 0, 0), Head=(6, 0, 0)); KP = (.62, -2.55)
    seg(1, 130, 'cafe', dict(KC=go('walk', (3.9, -2.2), KP, pose=tip, linear=True)))
    seg(130, 150, 'cafe', dict(KC=st(KP, yaw=-30, pose=dict(tip, Head=(4, 0, 40)))))
    seg(150, c[1], 'cafe', dict(KC=st(KP, yaw=-40, pose=dict(ArmR=(-50, 0, 30), ArmL=(-20, 0, 0), Head=(-4, 0, 46)))))
    seg(c[1], 194, 'cafe', dict(KC=go('sprint', KP, (.3, -2.95), linear=True, pose=scared)))
    seg(194, 212, 'cafe', dict(KC=dict(kind='dive', p0=L((.3, -2.95)), p1=L((.3, -4.0)), yaw=0, h=.7, ground=.06)))
    seg(212, HOOK, 'cafe', dict(KC=dict(kind='crouch', p0=L((.3, -4.0)), yaw=0)))
    seg(1, HOOK, 'cafe', dict(Michael=st((1.2, .3), yaw=0)))                       # root overridden by the dive (custom_motion)
    seg(UNF + 9, HOOK, 'cafe', dict(Mir=dict(kind='flinch', p0=L((2.6, .4)), yaw=-30, at=0)))
    # ---- L02 lunch is on me
    crowd(HOOK, ROWS['L04']['f0'])
    lunch = lambda **k: dict(dict(KC=st(KS, T0), Michael=st(MS, T0), Mir=st(RS, yaw=0)), **k)
    c = CUTS('L02'); seg(c[0], c[1], 'cafe', lunch(Michael=st(MS, T0, pose=dict(ArmR=(-70, 0, -10), Torso=(10, 0, 0)))))
    seg(c[1], c[2], 'cafe', lunch(Michael=st(MS, T0, pose=dict(ArmR=(-40, 20, 0), ArmL=(-30, -20, 0)))))
    c = CUTS('L02b'); hair = dict(ArmR=(-160, 0, -30), ArmL=(-40, -10, 0), Head=(12, 0, 0))
    for k in range(2): seg(c[k], c[k + 1], 'cafe', lunch(Mir=st(RS, yaw=0, pose=hair if k == 0 else dict(ArmR=(-100, 20, 0), ArmL=(-40, -20, 0)))))
    c = CUTS('L03'); KF = (1.35, -.42)
    seg(c[0], c[0] + 12, 'cafe', lunch(KC=go('walk', KS, KF, yaw=face(KF, RS)), Mir=st(RS, yaw=30)))
    seg(c[0] + 12, c[1], 'cafe', lunch(KC=st(KF, RS, pose=dict(ArmR=(-122, 0, 0), Head=(-6, 0, 0))), Mir=st(RS, yaw=30, pose=dict(Head=(-6, 0, 0)))))
    c = CUTS('L03b'); off = at('L03b', .35)
    seg(c[0], off, 'cafe', lunch(KC=st(KF, RS), Michael=st(MS, yaw=90, pose=dict(ArmR=(-30, 10, 0)))))
    seg(off, c[1], 'cafe', lunch(KC=st(KF, RS), Michael=st(MS, yaw=88, pose=dict(ArmR=(-104, 0, -30), Head=(-4, 0, 0)))))
    # ---- L04 the doors
    c = CUTS('L04'); door = (-6.45, -1.0); TH4 = (-3.6, -1.1); look_d = lambda **k: lunch(KC=st(KF, door), Michael=st(MS, door), Mir=st(RS, door), **k)
    wk_tray = dict(ArmR=(-70, 0, 8), ArmL=(-70, 0, -8))
    crowd(ROWS['L04']['f0'], ROWS['L05']['f0'], worker=st((-2.6, .25), door, pose=wk_tray))
    seg(c[0], c[1], 'cafe', look_d(Thayah=st(door, yaw=90, pose=dict(bib, ArmR=(-40, 30, 0)))))
    seg(c[1], c[2] - 8, 'cafe', look_d(Thayah=go('stomp', door, TH4, yaw=90, pose=bib)))
    seg(c[2] - 8, c[3], 'cafe', look_d(Thayah=st(TH4, yaw=88, pose=dict(bib, ArmR=(-120, 20, 0)))))
    c = CUTS('L04b'); seg(c[0], c[1], 'cafe', lunch(KC=st(KF, TH4, pose=laugh), Michael=st(MS, TH4, pose=laugh), Mir=st(RS, TH4), Thayah=st(TH4, yaw=60, pose=bib)))
    c = CUTS('L04c'); stop = dict(ArmR=(-6, 6, 0), ArmL=(-6, -6, 0), Head=(4, 0, 0))
    seg(c[0], c[1], 'cafe', lunch(KC=st(KF, TH4, pose=stop), Michael=st(MS, TH4, pose=stop), Mir=st(RS, yaw=280, pose=dict(ArmR=(-10, 6, 0), ArmL=(-10, -6, 0))), Thayah=st(TH4, yaw=60, pose=bib)))
    # ---- L05 heads down / the freeze
    crowd(ROWS['L05']['f0'], VIS1)
    TH5, MR5, KC5, MI5 = (0, -.08), (1.4, -.45), (1.25, -2.05), (-1.25, -2.05); bow = dict(Head=(24, 0, 0), ArmR=(-50, 0, 28), ArmL=(-50, 0, -28))
    table = lambda **k: dict(dict(Thayah=st(TH5, yaw=0, pose=bib), Mir=st(MR5, TH5), KC=st(KC5, T0), Michael=st(MI5, T0)), **k)
    c = CUTS('L05'); seg(c[0], c[1], 'cafe', table(Thayah=st(TH5, yaw=0, pose=dict(ArmR=(-150, 0, 20), ArmL=(-14, -8, 0)))))
    seg(c[1], c[2], 'cafe', table(Thayah=st(TH5, yaw=0, pose=dict(pray, ArmL=(-62, 0, -34))), KC=st(KC5, T0, pose=bow), Michael=st(MI5, T0, pose=bow), Mir=st(MR5, TH5, pose=dict(bow, Head=(10, 0, 0)))))
    c = CUTS('L05b'); throw = c[1] + 3
    seg(c[0], throw, 'cafe', table(Thayah=st(TH5, yaw=-20, pose=dict(ArmR=(-120, 20, 0), Head=(0, 0, -20))), KC=st(KC5, T0, pose=bow), Michael=st(MI5, TH5, pose=dict(ArmR=(-100, 0, 0))), Mir=st(MR5, TH5)))
    seg(throw, c[2], 'cafe', {k_: v_ for k_, v_ in table(Thayah=st(TH5, yaw=-40, pose=dict(ArmR=(-40, -30, 0), Torso=(14, 0, -20))), KC=dict(kind='flinch', p0=L(KC5), yaw=-20, at=4), Mir=st(MR5, TH5)).items() if k_ != 'Michael'})
    seg(throw, c[2] - 10, 'cafe', dict(Michael=dict(kind='duck', p0=L(MI5), yaw=-30, at=8)))
    seg(c[2] - 10, c[2], 'cafe', dict(Michael=st(MI5, TH5, pose=dict(ArmR=(-60, 0, 0)))))
    c = CUTS('L06'); phone = dict(ArmR=(-150, 10, 0), ArmL=(-110, -20, 0))
    for k in range(2): seg(c[k], c[k + 1], 'cafe', table(Michael=st(MI5, TH5, pose=phone), KC=st(KC5, MI5), Thayah=st(TH5, MI5, pose=bib)))
    c = CUTS('L06b'); open_ = dict(ArmL=(-70, 0, -10), ArmR=(-60, 0, 20), Head=(6, 0, 0)); cut = dict(ArmR=(-98, 0, 0), ArmL=(-70, 0, -10), Head=(-6, 0, 30))
    seg(c[0], c[1], 'cafe', table(Thayah=st(TH5, yaw=0, pose=dict(bib, Head=(-4, 0, 0))), KC=st(KC5, TH5, pose=scared), Michael=st(MI5, TH5, pose=scared)))
    seg(c[1], c[2], 'cafe', table(Thayah=st(TH5, yaw=0, pose=open_), KC=st(KC5, TH5, pose=scared), Michael=st(MI5, TH5, pose=scared)))
    seg(c[2], c[3], 'cafe', table(Thayah=st(TH5, yaw=0, pose=cut), KC=st(KC5, TH5, pose=scared), Michael=st(MI5, TH5, pose=scared), Mir=st(MR5, TH5, pose=dict(ArmR=(-30, 0, 30), ArmL=(-30, 0, -30), Head=(-10, 0, 0)))))
    # ---- L07 Mir Vision
    c = CUTS('L07'); dream = dict(ArmR=(-40, 0, 40), ArmL=(-40, 0, -40), Head=(-14, 0, 10))
    seg(c[0], c[2], 'vision', dict(Mir=st(vx(0, -.6), yaw=0, pose=dream), Thayah=st(vx(0, 2.2), yaw=0, pose=dict(ArmR=(-20, 0, 40), ArmL=(-20, 0, -40)))))
    # ---- L07b / L07c / L08 hallway
    K7, M7, R7 = hx(-1.45, 5.0), hx(1.45, 5.0), hx(0, 6.5); drag = dict(ArmL=(48, 0, 0), ArmR=(-10, 0, 0)); dragM = dict(ArmR=(48, 0, 0), ArmL=(-10, 0, 0))
    c = CUTS('L07b')
    seg(c[0], c[1] + 8, 'hall', dict(KC=go('walk', hx(-1.15, 8.6), K7, yaw=0, pose=drag), Michael=go('walk', hx(1.15, 8.6), M7, yaw=0, pose=dragM), Mir=go('walk', hx(0, 9.9), R7, yaw=0, pose=dream)))
    seg(c[1] + 8, c[2], 'hall', dict(KC=st(K7, M7, pose=dict(ArmR=(-90, 0, 20), ArmL=(-40, 0, 0))), Michael=st(M7, K7), Mir=st(R7, yaw=0, pose=dream)))
    c = CUTS('L07c'); shake = dict(ArmR=(-60, 30, 0), ArmL=(-60, -30, 0))
    seg(c[0], c[1], 'hall', dict(Michael=st(M7, K7, pose=shake), KC=st(K7, M7), Mir=st(R7, yaw=0, pose=dream)))
    c = CUTS('L08'); seg(c[0], c[1], 'hall', dict(Mir=st(R7, yaw=0, pose=dict(ArmR=(-100, 0, 30), ArmL=(-40, 0, -30))), KC=st(K7, R7), Michael=st(M7, R7)))
    thumbs = dict(ArmR=(-110, 0, -10), ArmL=(-20, 0, 0), LegR=(-30, 0, 0), LegL=(10, 0, 0))
    seg(c[1], c[2], 'vision', dict(Mir=st(vx(0, -.8), yaw=0, pose=dream), KC=st(vx(-1.15, -.1), yaw=10, z=.8, pose=thumbs), Michael=st(vx(1.15, -.1), yaw=-10, z=.8, pose=dict(thumbs, ArmR=(-20, 0, 0), ArmL=(-110, 0, 10))),
                                 Thayah=st(vx(0, 2.4), yaw=0, pose=dict(ArmR=(-20, 0, 40), ArmL=(-20, 0, -40)))))
    # ---- L08b / L09 she's right there; the Bible unfolds
    T8 = hx(0, 4.95)
    c = CUTS('L08b'); seg(c[0], c[1], 'hall', dict(Thayah=st(T8, yaw=0, pose=dict(bib, Head=(0, 0, 0))), KC=st(K7, yaw=60, pose=scared), Michael=st(M7, yaw=-60, pose=scared), Mir=st(R7, yaw=0, pose=dream)))
    c = CUTS('L09'); recoil = dict(ArmR=(-140, -30, 0), ArmL=(-140, 30, 0), Torso=(-14, 0, 0))
    seg(c[0], c[1], 'hall', dict(Thayah=st(T8, yaw=0, pose=dict(bib, ArmR=(-140, 0, 20))), KC=st(K7, T8, pose=dict(ArmR=(-70, 0, 0))), Michael=st(M7, T8, pose=scared), Mir=st(R7, yaw=0, pose=dream)))
    seg(c[1], c[2], 'hall', dict(Thayah=st(T8, yaw=0, pose=hold_c), KC=dict(kind='flinch', p0=L(K7), p1=L(hx(-1.7, 4.6)), yaw=40, at=8), Michael=dict(kind='flinch', p0=L(M7), p1=L(hx(1.7, 4.6)), yaw=-40, at=8), Mir=st(R7, yaw=0, pose=dream)))
    # ---- L10 the chase on the long table
    crowd(ROWS['L10']['f0'], CURB, worker=st((-1.0, 5.42), yaw=0, pose=dict(ArmR=(-165, 0, 12), ArmL=(-35, 0, -8))))
    shoot = lambda tgt, **k: dict(Thayah=st(TH_CHASE, tgt, pose=hold_c), **k)
    c = CUTS('L10'); y = LT_Y
    seg(c[0], c[2], 'cafe', dict(Michael=go('run', (.2, y), (4.5, y), ground=LT_TOP, linear=True, yaw=90, pose=scared), KC=go('run', (-1.5, y), (2.7, y), ground=LT_TOP, linear=True, yaw=90, pose=dict(ArmR=(-60, 40, 0), ArmL=(-50, -40, 0)))))
    seg(c[0], c[1], 'cafe', shoot(W1)); seg(c[1], c[2], 'cafe', shoot(SODA))
    seg(c[0], c[2], 'cafe', dict(Mir=st((-1.6, .45), (3.0, 1.8), pose=dict(ArmR=(-40, 0, 40), ArmL=(-40, 0, -40), Head=(-12, 0, 0)))))
    c = CUTS('L10b'); MK, KK = (5.95, -1.45), (5.95, .2)
    seg(c[0], c[1], 'cafe', dict(KC=st(KK, yaw=200), Michael=st(MK, yaw=200)))
    seg(c[0], c[1], 'cafe', dict(Mir=go('walk', (-1.6, .45), (2.6, .45), yaw=90, pose=dict(ArmR=(-120, 0, 30), ArmL=(-120, 0, -30))), **shoot(CHEF)))
    seg(c[1], c[2], 'cafe', dict(Mir=st((2.6, .45), TH_CHASE, pose=dict(ArmR=(-150, 0, 0), ArmL=(-60, 0, 0), Head=(-14, 0, 0))), **shoot(CHEF)))
    seg(c[1], c[2], 'cafe', dict(KC=dict(kind='crouch', p0=L(KK), yaw=270), Michael=dict(kind='crouch', p0=L(MK), yaw=270)))
    c = CUTS('L10c')
    seg(c[0], c[1], 'cafe', dict(KC=dict(kind='crouch', p0=L(KK), yaw=270), Michael=dict(kind='crouch', p0=L(MK), yaw=275), Mir=st((2.6, .45), TH_CHASE, pose=dict(ArmR=(-40, 0, 40), ArmL=(-40, 0, -40))), **shoot(FT)))
    seg(c[1], c[2], 'cafe', dict(KC=dict(kind='crouch', p0=L(KK), yaw=face(KK, DESSERT), pose=dict(Head=(-10, 0, 0))), Michael=dict(kind='crouch', p0=L(MK), yaw=275), Mir=st((2.6, .45), TH_CHASE), **shoot(FT)))
    # ---- L11 know your customer
    c = CUTS('L11'); S0, S1 = (5.5, 3.05), (1.2, 3.05); KN = S1
    seg(c[0], c[0] + 22, 'cafe', dict(KC=go('sprint', KK, S0, linear=True, pose=dict(ArmR=(-60, 40, 0), ArmL=(-50, -40, 0))), Michael=dict(kind='crouch', p0=L(MK), yaw=275), Mir=st((2.6, .45), TH_CHASE), **shoot((5.0, 3.0))))
    S.append((c[0] + 22, SLIDE + 4, 'cafe', dict(KC=dict(kind='sitslide', p0=L(S0), p1=L(S1), yaw=270, ground=0.))))
    seg(c[0] + 22, SPIN - 6, 'cafe', dict(Michael=dict(kind='crouch', p0=L(MK), yaw=300), Mir=st((2.6, .45), KN), **shoot((3.0, 3.1))))
    seg(SLIDE + 4, SPIN - 6, 'cafe', dict(KC=st(KN, yaw=262, kind='crouch', pose=dict(ArmR=(-20, 15, 0)))))
    seg(SPIN - 6, c[3], 'cafe', dict(KC=st(KN, yaw=262, kind='crouch', pose=dict(ArmR=(-80, -12, 0))), Michael=dict(kind='crouch', p0=L(MK), yaw=300), Mir=st((2.6, .45), TH_CHASE)))
    seg(SPIN - 6, STOP, 'cafe', dict(Thayah=st(TH_CHASE, (1.0, 2.8), pose=hold_c)))
    seg(STOP, FRZ2, 'cafe', dict(Thayah=st(TH_CHASE, yaw=100, pose=dict(ArmR=(-30, 0, 0), ArmL=(-30, 0, 0), Head=(30, 0, 0)))))
    seg(FRZ2, c[3], 'cafe', dict(Thayah=st(TH_CHASE, yaw=100, pose=pray)))
    # ---- L11b campus police
    C1, C2, C3 = (-5.2, -.7), (-5.9, -1.95), (-4.6, -3.15); dr = (-6.6, -1.0); pr = lambda: st(TH_CHASE, yaw=100, pose=pray)
    c = CUTS('L11b'); hat = dict(ArmR=(-72, 0, 30), ArmL=(-40, 0, -20))
    seg(c[0], c[0] + 16, 'cafe', dict(Cop1=go('run', (-6.3, -.25), C1, pose=dict(ArmR=(-90, 0, 0))), Cop2=go('run', (-6.5, -1.75), C2), Cop3=go('run', (-6.2, -3.35), C3), Thayah=pr()))
    seg(c[0] + 16, c[1], 'cafe', dict(Cop1=st(C1, TH_CHASE, pose=dict(ArmR=(-90, 0, 0))), Cop2=st(C2, TH_CHASE), Cop3=st(C3, TH_CHASE), Thayah=pr()))
    seg(c[1], c[2], 'cafe', dict(Cop1=st(C1, TH_CHASE, pose=dict(ArmR=(-10, 0, 0), Head=(10, 0, 0))), Cop2=st(C2, TH_CHASE), Cop3=st(C3, TH_CHASE), Thayah=pr()))
    seg(c[2], c[3], 'cafe', dict(Cop1=st(C1, TH_CHASE, pose=hat), Cop2=st(C2, TH_CHASE, pose=hat), Cop3=st(C3, TH_CHASE, pose=hat), Thayah=pr()))
    seg(c[0], c[3], 'cafe', dict(KC=st(KN, yaw=262, kind='crouch'), Michael=dict(kind='crouch', p0=L(MK), yaw=300), Mir=st((2.6, .45), TH_CHASE)))
    # ---- L11c Amen
    c = CUTS('L11c'); wrists = dict(ArmR=(-84, 0, 10), ArmL=(-84, 0, -10)); C1b = (-4.55, -.38)
    seg(c[0], c[1], 'cafe', dict(Thayah=st(TH_CHASE, C1, pose=dict(ArmR=(-20, 0, 20), ArmL=(-20, 0, -20))), Cop1=st(C1, TH_CHASE, pose=hat), Cop2=st(C2, TH_CHASE, pose=hat), Cop3=st(C3, TH_CHASE, pose=hat)))
    seg(c[1], c[2], 'cafe', dict(Thayah=st(TH_CHASE, C1b, pose=wrists), Cop1=go('walk', C1, C1b, yaw=face(C1b, TH_CHASE), pose=dict(ArmR=(-70, 0, 0), ArmL=(-70, 0, 0))), Cop2=st(C2, TH_CHASE, pose=hat), Cop3=st(C3, TH_CHASE, pose=hat)))
    seg(c[0], c[2], 'cafe', dict(KC=st(KN, yaw=262), Michael=st(MK, TH_CHASE), Mir=st((2.6, .45), TH_CHASE, pose=dict(ArmR=(-140, 0, 0), ArmL=(-140, 0, 0)))))
    # ---- L12 / L12b / L13 the curb
    KM, MM, RM = kx(1.3, 1.6), kx(-1.6, 1.5), kx(-.4, .9); CARV = (CAR[0] - CX, CAR[1]); TC = kx(CARV[0] - .5, CARV[1])
    wave = dict(ArmR=(-150, -55, 0), ArmL=(-150, 55, 0))
    crowd_curb = lambda a, e: seg(a, e, 'curb', dict(D1=st(kx(2.6, 2.5), kx(*CARV)), D2=st(kx(-2.9, 2.7), kx(*CARV)), D3=st(kx(4.3, 3.9), kx(*CARV)), D4=st(kx(-1.4, 4.6), kx(*CARV)), Cop1=st(kx(CARV[0] + 1.4, -.4), yaw=180), Cop2=st(kx(CARV[0] - 2.6, .0), kx(-.4, .9)), D5=st(kx(0, 4.4), kx(-.4, .9)), D6=st(kx(-5.6, -.6), kx(-.4, .9)), D7=st(kx(12.4, -.6), kx(*CARV)), D8=st(kx(10.6, -2.9), kx(*CARV)),
                                                   Thayah=dict(kind='sit', p0=L(TC), yaw=90, ground=.40, pose=dict(ArmR=(-60, 0, 10), ArmL=(-60, 0, -10)))))
    crowd_curb(CURB, END - 3)
    done = dict(ArmR=(-6, 8, 0), ArmL=(-6, -8, 0), Head=(10, 0, 0))
    c = CUTS('L12'); seg(c[0], c[2], 'curb', dict(Mir=st(RM, kx(*CARV), pose=wave), KC=st(KM, RM, pose=done), Michael=st(MM, RM, pose=done)))
    c = CUTS('L12b'); give = dict(ArmR=(-80, 0, -20))
    seg(c[0], PULL - 10, 'curb', dict(Michael=st(MM, RM, pose=dict(ArmR=(-90, 30, 0), ArmL=(-40, -20, 0))), Mir=st(RM, kx(*CARV), pose=wave), KC=st(KM, RM, pose=done)))
    seg(PULL - 10, PULL, 'curb', dict(Michael=st(MM, RM, pose=dict(ArmR=(-165, 0, 10))), Mir=st(RM, MM), KC=st(KM, RM, pose=done)))
    seg(PULL, c[2], 'curb', dict(Michael=st(MM, RM, pose=give), Mir=st(RM, MM, pose=dict(ArmL=(-80, 0, 10), ArmR=(-20, 0, 0))), KC=st(KM, RM, pose=done)))
    c = CUTS('L13'); seg(c[0], c[2], 'curb', dict(Mir=st(RM, kx(*CARV), pose=dict(ArmR=(-150, -55, 0), ArmL=(-60, 0, 0))), KC=st(KM, kx(*CARV), pose=done), Michael=st(MM, kx(*CARV), pose=done)))
    return S


# ------------------------------------------------------------------ custom motion
def custom_motion(cast, X):
    kc, mi, mr, th = cast['KC'], cast['Michael'], cast['Mir'], cast['Thayah']
    rk = lambda a, part, f, v: A.key(a[part], 'rotation_euler', f, tuple(math.radians(x) for x in v), 'LINEAR')
    # Michael: frozen mid-dive, then the dive finishes toward the lens
    p0, p1 = Vector((1.5, .3, .86)), Vector((1.6, -1.7, .34))
    def dive(f, l, r):
        u = 0. if f < UNF else min(1., (f - UNF) / (DIVE - UNF)); q = p0.lerp(p1, u); q.z = lerp(p0.z, p1.z, u * u)
        return q, Vector((math.radians(84 - 6 * u), 0, 0))
    root_keys(mi, 1, HOOK, dive)
    for f in range(1, HOOK):
        rk(mi, 'ArmR', f, (-172, -6, 0)); rk(mi, 'ArmL', f, (-166, 8, 0)); rk(mi, 'LegR', f, (14, 0, 0)); rk(mi, 'LegL', f, (24, 0, 0)); rk(mi, 'Head', f, (-38, 0, 0)); rk(mi, 'Torso', f, (0, 0, 0))
    # Mir drops out of the air when everything unfreezes
    def drop(f, l, r): u = min(1., (f - UNF) / 8.); return Vector((l.x, l.y, .55 * (1 - u * u))), r
    root_keys(mr, UNF, UNF + 9, drop)
    # Thayah's eyes (head) follow KC through the frozen poster
    sc = bpy.context.scene
    for f in range(1, UNF):
        sc.frame_set(f); kp = kc['Root'].matrix_world.translation; tp = th['Root'].matrix_world.translation
        yaw = math.degrees(math.atan2(kp.y - tp.y, kp.x - tp.x)) + 90 - 49; yaw = max(-55, min(55, ((yaw + 180) % 360) - 180))
        g = smooth((f - 20) / 90.); rk(th, 'Head', f, (8 * g, 0, yaw * g))
    # vision: tiny angel KC + Michael (scaled down, floating)
    for n in ('KC', 'Michael'):
        R = cast[n]['Root']
        for f, s in ((VIS2 - 1, 1.), (VIS2, .55), (BEHIND - 1, .55), (BEHIND, 1.)): A.key(R, 'scale', f, (s, s, s), 'CONSTANT')
    # Mir skips (a hop every half beat) in the chase
    a, e = CUTS('L10b')[0], CUTS('L10b')[1]
    root_keys(mr, a, e, lambda f, l, r: (l + Vector((0, 0, .18 * abs(math.sin(math.pi * (f - a) / 9.)))), r))
    # KC and Michael jump off the end of the long table to the cover table
    for n, q0, q1, f0 in (('Michael', (4.5, LT_Y), (5.95, -1.45), CUTS('L10')[2]), ('KC', (2.7, LT_Y), (5.95, .2), CUTS('L10')[2])):
        f1 = CUTS('L10b')[1]; act = cast[n]; A0, A1 = Vector((*q0, LT_TOP + .012)), Vector((*q1, .012))
        def jump(f, l, r, f0=f0, f1=f1, A0=A0, A1=A1):
            u = min(1., (f - f0) / (f1 - f0 - 1)); p = A0.lerp(A1, u); p.z += 1.3 * u * (1 - u) * 1.6
            if u >= 1: p = A1.copy()
            return p, Vector((0, 0, math.radians(lerp(90, 200, smooth(u)))))
        root_keys(act, f0, f1, jump)
        for f in range(f0, f1): rk(act, 'ArmR', f, (-40, 0, 0) if n == 'KC' else (-150, -10, 0)); rk(act, 'ArmL', f, (-150, 10, 0) if n == 'KC' else (-120, 20, 0)); rk(act, 'LegR', f, (-30, 0, 0)); rk(act, 'LegL', f, (10, 0, 0))
    # vision bob for the angels + hovering tiny angels
    for k, e in enumerate(X['vis']['angels']):
        b = Vector(e['base'])
        for f in range(VIS1 - 1, BEHIND + 1, 3): A.key(e, 'location', f, b + Vector((.15 * math.sin(f * .09 + k), 0, .18 * math.sin(f * .12 + k))), 'LINEAR')
    for n in ('KC', 'Michael'):
        R = cast[n]['Root']
        root_keys(cast[n], VIS2, BEHIND, lambda f, l, r: (l + Vector((0, 0, .1 * math.sin(f * .3))), r))
    # Thayah in the back seat: the slow owl turn to the camera
    for f in range(CURB, END - 3):
        u = smooth((f - LOOK + 30) / 26.); rk(th, 'Head', f, (0, 0, 128 * u)); rk(th, 'Torso', f, (0, 0, 38 * u))


# ------------------------------------------------------------------ effects
def traj(p, v, spin, n=60, floor=.02, g=9.8, bounce=.3):
    """simple bounce sim; returns per-frame (loc, rot)"""
    q, v, r, out, rest = Vector(p), Vector(v), Vector((0, 0, 0)), [], False
    for i in range(n):
        out.append((q.copy(), r.copy()))
        if rest: continue
        v.z -= g / 30.; q = q + v / 30.; r = r + Vector(spin) / 30.
        if q.z < floor and v.z < 0:
            q.z = floor; v.z = -v.z * bounce; v.x *= .5; v.y *= .5
            if v.z < .5: rest = True; r.x = round(r.x / math.pi) * math.pi; r.y = 0
    return out


def key_traj(o, T, f0, k0=0, f1=None, step=2):
    f1 = f1 or f0 + len(T) - k0
    for f in list(range(f0, f1, step)) + [f1 - 1]:
        i = min(len(T) - 1, k0 + f - f0); A.key(o, 'location', f, tuple(T[i][0]), 'LINEAR'); A.key(o, 'rotation_euler', f, tuple(T[i][1]), 'LINEAR')


def hold(o, lr, f0, f1):
    sp = Vector((.021, .014, .03)) * (1 + (hash(o.name) % 5) * .15)
    for f in sorted({*range(f0, f1 - 1, 10), f1 - 1}): A.key(o, 'location', f, tuple(lr[0] + Vector((0, 0, .0006 * (f - f0)))), 'LINEAR'); A.key(o, 'rotation_euler', f, tuple(lr[1] + sp * (f - f0)), 'LINEAR')


def poof(p, f, hexes, n=16, r=.15, spread=.8, dur=13, seed=1):
    rnd = random.Random(seed * 100 + f); c = coll('EP46 poofs')
    for i in range(n):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, .6), rnd.uniform(-.5, 1))).normalized() * spread * rnd.uniform(.5, 1.2); h = hexes[i % len(hexes)]
        o = V._ball(c, 'FX poof', r * rnd.uniform(.4, .85), p, V._fx_mat('FX poof ' + h, rig.srgb(h), 1.6), [(f, f + dur)], segs=8)
        for k, u in ((0, .15), (3, .7), (7, .95), (dur - 1, 1.1)): V.kf(o, 'location', f + k, Vector(p) + d * u); V.kf(o, 'scale', f + k, (.5 + 1.1 * u,) * 3 if k < dur - 1 else (.05,) * 3)


def beam(c, p0, p1, wins, hexs='FFD23F', r=.06):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; e = empty('Laser beam', c, tuple(p0)); e.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    o = cyl('Laser beam core', c, r * .45, d.length, (0, 0, d.length / 2), V._fx_mat('FX beam white', rig.srgb('FFFFFF'), 9), e, verts=10)
    g = cyl('Laser beam glow', c, r, d.length, (0, 0, d.length / 2), V._fx_mat('FX beam ' + hexs, rig.srgb(hexs), 5, alpha=.55), e, verts=14)
    nc(e); V.show_window(e, wins, END); return e


def effects(scene, cast, c, X, segs):
    pos = lambda o: o.matrix_world.translation.copy(); win = lambda o, w: V.show_window(o, w, END); rnd = random.Random(46)
    th, kc, mi, mr = cast['Thayah'], cast['KC'], cast['Michael'], cast['Mir']; cf, vs, cu = X['cafe'], X['vis'], X['curb']
    # ---- ceiling fan: spins except while everyone is frozen
    ang = 0.; fz = [(a, b) for a, b, _ in FREEZES]
    for f in range(1, END + 1):
        if not any(a <= f < b for a, b in fz): ang += .35
        A.key(cf['fan'], 'rotation_euler', f, (0, 0, ang), 'LINEAR')
    # ---- doors slam open (her entrance, the police)
    for hinge, sgn in cf['doors']:
        def dk(f, deg): A.key(hinge, 'rotation_euler', f, (0, 0, math.radians(-deg * sgn)), 'LINEAR')
        dk(1, 0); dk(DOORS - 3, 0); dk(DOORS, 96); dk(DOORS + 3, 82); dk(DOORS + 6, 90); dk(DOORS + 60, 88); dk(DOORS + 90, 4); dk(DOORS + 94, 0)
        dk(BURST - 4, 0); dk(BURST - 1, 98); dk(BURST + 2, 84); dk(BURST + 5, 92); dk(END - 4, 92)
    poof(Vector((-6.6, -1.0, 1.0)), DOORS, ('FFFFFF', 'FFD23F'), 14, .12, .9, 12, 2); poof(Vector((-6.6, -1.0, 1.0)), BURST, ('2B6BFF', 'FF1E3C', 'FFFFFF'), 16, .12, 1.0, 12, 3)
    # ---- the cannon: held (hook + from the unfold), dropped at her feet
    hc, mz, fins = cannon(c, 'Held cannon', th['Torso'], (.06, -.42, .3)); win(hc, [(1, HOOK), (UNFOLD, STOP), LOOP])
    for f, s_ in ((UNFOLD - 1, .1), (UNFOLD, .1), (UNFOLD + 6, .7), (UNFOLD + 11, 1.15), (UNFOLD + 15, 1.)): A.key(hc, 'scale', f, (s_,) * 3, 'LINEAR')
    for k, hg in enumerate(fins):
        base = k * math.pi / 2
        for f, extra in ((UNFOLD, 1.4), (UNFOLD + 8, 1.4), (UNFOLD + 14, -.2), (UNFOLD + 17, 0)): A.key(hg, 'rotation_euler', f, (0, base, extra), 'LINEAR')
    poof(Vector((HX, 4.4, 1.2)), UNFOLD + 2, ('FFFFFF', 'FFD23F', 'FFF1A8'), 18, .09, .7, 14, 4)
    dc, _, _ = cannon(c, 'Dropped cannon'); scene.frame_set(STOP - 1); M = hc.matrix_world.copy(); win(dc, [(STOP, CURB)])
    T = traj(M.translation, (.3, .2, .8), (0, 0, 3), 40, floor=.16, bounce=.25); e0 = Vector(M.to_euler()); e1 = Vector((0, 0, e0.z + 1.2))
    for k, (q, r) in enumerate(T):
        if k % 2 == 0 or k == len(T) - 1: A.key(dc, 'location', STOP + k, tuple(q), 'LINEAR'); A.key(dc, 'rotation_euler', STOP + k, tuple(e0.lerp(e1, smooth(k / 12.))), 'LINEAR')
    A.key(dc, 'location', CURB, tuple(T[-1][0]), 'CONSTANT')
    # ---- the Bible: under her arm, opens for the cutter, gone when it unfolds into the cannon
    bb = X['bible']; win(bb['root'], [(ROWS['L04']['f0'], UNFOLD)])
    for f, a in ((CUTTER - 18, 0), (CUTTER - 10, -110), (VIS1 - 1, -110), (VIS1, 0)): A.key(bb['hinge'], 'rotation_euler', f, (0, 0, math.radians(a)), 'LINEAR')
    for f, s_ in ((UNFOLD - 4, 1.), (UNFOLD, 1.3), (UNFOLD + 2, .2)): A.key(bb['root'], 'scale', f, (s_,) * 3, 'LINEAR')
    cut = empty('Pizza cutter', c, (0, -.03, -.08), th.hand('R')); cyl('Cutter handle', c, .03, .26, (0, 0, .05), color('Bible black', '15131A', rough=.5), cut, verts=10)
    box('Cutter fork', c, (.03, .05, .12), (0, 0, -.12), color('Cannon gold', 'FFC93C', metal=.7, rough=.25), cut); cyl('Cutter wheel', c, .18, .02, (0, 0, -.3), color('Cutter steel', 'E6ECF2', metal=.95, rough=.1), cut, axis='X', verts=32)
    for o in [cut, *cut.children_recursive]: o['actor'] = 'Thayah'
    win(cut, [(CUTTER, VIS1)])
    # ---- pizza on the lunch table: whole, sliced without looking
    pz = pizza(c, 'Lunch pizza', (T0[0], T0[1] + .2, 1.055), .3); win(pz, [(ROWS['L05']['f0'], SLICE)])
    pr, sl = pizza(c, 'Sliced pizza', (T0[0], T0[1] + .2, 1.055), .3, slices=True); win(pr, [(1, HOOK), (SLICE, CURB), LOOP])
    for s_ in sl:
        a = s_['ang']
        for f, d in ((SLICE, 0), (SLICE + 4, .05), (SLICE + 9, .035)): A.key(s_, 'location', f, (d * math.cos(a), d * math.sin(a), 0), 'LINEAR')
    poof(Vector((T0[0], T0[1], 1.15)), SLICE, ('FFD447', 'FFFFFF'), 10, .06, .4, 9, 5)
    cash = box('Cash brick', c, (.24, .12, .09), (0, 0, 0), color('Cash green', '3BB273'), bevel=.01); box('Cash band', c, (.05, .125, .095), (0, 0, 0), color('Cash band', 'F4D35E'), cash); nc(cash); win(cash, [(HOOK, ROWS['L05']['f0'])])
    for f, x in ((HOOK, -.45), (CASH - 2, -.45), (CASH + 6, .05), (CASH + 9, .1)): A.key(cash, 'location', f, (x, T0[1] - .1, 1.1), 'LINEAR')
    # ---- worker drops the tray (holds it until TRAY)
    win(X['tray'], [(ROWS['L04']['f0'], TRAY)]); scene.frame_set(TRAY); tp = pos(X['tray'])
    tr = box('Dropped tray', c, (.5, .36, .03), (0, 0, 0), color('Tray brown', '8B5A2B')); nc(tr); key_traj(tr, traj(tp, (.4, -.6, 1.6), (6, 3, 2), 50), TRAY); win(tr, [(TRAY, ROWS['L05']['f0'])])
    for k, hx in enumerate(('E63946', '3A86FF', 'FFD23F')):
        cp = cyl('Flying cup', c, .045, .14, (0, 0, 0), color('Cup ' + hx, hx)); nc(cp); key_traj(cp, traj(tp + Vector((-.15 + .15 * k, 0, .1)), (rnd.uniform(-1, 1), rnd.uniform(-1.5, 0), rnd.uniform(2, 3.4)), (8, 5, 3), 50), TRAY); win(cp, [(TRAY, ROWS['L05']['f0'])])
    # ---- phone that rings + MOM
    ph = empty('Michael phone', c, (0, -.05, -.06), mi.hand('R')); box('Phone body', c, (.1, .02, .19), (0, 0, 0), color('Cone dark', '14161C'), ph, bevel=.01)
    box('Phone screen', c, (.088, .005, .16), (0, -.012, 0), glow('Phone screen', 'BFF5FF', 2.5), ph); label(c, 'Phone caller', 'MOM', (0, -.016, .02), .045, color('Cone dark', '14161C'), ph, rotation=FRONT)
    for o in [ph, *ph.children_recursive]: o['actor'] = 'Michael'; o['noclip'] = True
    win(ph, [(ROWS['L05b']['f0'] + 4, BEHIND)])
    for f in range(ROWS['L05b']['f0'] + 4, BEHIND, 2): A.key(ph, 'rotation_euler', f, (math.radians(-6), 0, math.radians(4 * math.sin(f * 1.7))), 'LINEAR')
    # ---- the chair: thrown past Michael's afro, sticks in the front wall (one leg ends up in the afro)
    ch = chair(c, 'Thrown chair', 0, 0, 0, 'FF7A00', legs=3); scene.frame_set(CHAIR - 18); s0 = pos(th.hand('R')) + Vector((0, -.3, .2))
    scene.frame_set(CHAIR - 8); hd = pos(mi['Head']) + Vector((0, 0, .72)); s2 = Vector((-4.36, -6.4, 1.55))
    for f in range(CHAIR - 18, CHAIR + 1):
        u = (f - CHAIR + 18) / 18.; q = s0.lerp(hd, u / .55) if u < .55 else hd.lerp(s2, (u - .55) / .45)
        A.key(ch, 'location', f, tuple(q), 'LINEAR'); A.key(ch, 'rotation_euler', f, (u * 9, u * 4, u * 6) if f < CHAIR else (math.radians(-70), .3, .2), 'LINEAR')
    A.key(ch, 'location', END, tuple(s2), 'CONSTANT'); A.key(ch, 'rotation_euler', 1, (math.radians(-70), .3, .2), 'CONSTANT'); A.key(ch, 'location', 1, tuple(s2), 'CONSTANT')
    win(ch, [(1, HOOK), (CHAIR - 18, CURB), LOOP]); poof(s2, CHAIR, ('FFFFFF', 'C9D2DE', 'FF7A00'), 14, .1, .7, 12, 6)
    win(X['leg_afro'], [(1, HOOK), (CHAIR, PULL), LOOP])
    lg = cyl('Chair leg in hand', c, .022, .5, (0, -.03, -.12), color('Table chrome', 'C9D2DE', metal=.7, rough=.3), mi.hand('R'), verts=8); lg['actor'] = 'Michael'; nc(lg); win(lg, [(PULL, PULL + 26)])
    lg2 = cyl('Chair leg Mir', c, .022, .5, (0, -.03, -.12), color('Table chrome', 'C9D2DE', metal=.7, rough=.3), mr.hand('L'), verts=8); lg2['actor'] = 'Mir'; nc(lg2); win(lg2, [(PULL + 26, END - 3)])
    # ---- glasses off (L03b)
    off = at('L03b', .35); win_g = [(1, off), (ROWS['L04']['f0'], END + 1)]
    for o in X['glasses']: win(o, win_g)
    gh = empty('Glasses in hand', c, (0, -.06, -.05), mi.hand('R'))
    for dx in (-.07, .07): rig.torus('Hand glasses ring', c, .055, .01, (dx, 0, 0), color('Cone dark', '14161C'), gh, rot=(math.pi / 2, 0, 0), seg=16)
    box('Hand glasses bridge', c, (.04, .01, .01), (0, 0, .01), color('Cone dark', '14161C'), gh); nc(gh); win(gh, [(off, ROWS['L04']['f0'])])
    # ---- offering plate + usher gloves (hook)
    pl = empty('Offering plate', c, (0, -.18, -.04), kc.hand('R')); cyl('Offering plate dish', c, .2, .03, (0, 0, 0), color('Plate brass', 'D4A93C', metal=.8, rough=.25), pl, verts=28)
    cyl('Offering plate felt', c, .15, .005, (0, 0, .017), color('Plate felt', '8B1E2D'), pl, verts=24); pizza(c, 'Offering slice', (0, 0, .02), .12, pl)
    for o in [pl, *pl.children_recursive]: o['actor'] = 'KC'
    nc(pl); win(pl, [(1, 150), LOOP])
    pd = empty('Set-down plate', c, (.32, -1.88, 1.055)); cyl('Offering plate dish', c, .2, .03, (0, 0, .015), color('Plate brass', 'D4A93C', metal=.8, rough=.25), pd, verts=28); pizza(c, 'Offering slice', (0, 0, .035), .12, pd); nc(pd); win(pd, [(150, HOOK)])
    for o in X['gloves']: win(o, [(1, HOOK), LOOP])
    # ---- Mir's heart eyes
    for o in X['hearts']:
        win(o, [(1, HOOK), (VIS1, ROWS['L07b']['f0']), (VIS2, BEHIND), (ROWS['L10b']['f0'], ROWS['L10c']['f0']), LOOP])
        for f in range(1, END, 3): s_ = 1 + .3 * abs(math.sin(f * .35)); A.key(o, 'scale', f, (s_,) * 3, 'LINEAR')
    for k in range(10):
        hh = label(c, 'Floating heart', '\u2665', (0, 0, 0), .22, glow('Heart pink', 'FF2E7E', 4), rotation=FRONT); hh['noclip'] = True
        try: hh.data.font = bpy.data.fonts.load('C:/Windows/Fonts/seguisym.ttf', check_existing=True)
        except RuntimeError: pass
        f0 = VIS1 + 4 * k; scene.frame_set(f0); p0_ = pos(mr['Head']) + Vector((rnd.uniform(-.2, .2), -.25, .1))
        for j in range(0, 22, 3): A.key(hh, 'location', f0 + j, tuple(p0_ + Vector((.12 * math.sin(j * .5 + k), -.02 * j, .05 * j))), 'LINEAR')
        win(hh, [(f0, min(f0 + 22, ROWS['L07b']['f0']))])
    # ---- beams: the frozen poster beam, two after the unfreeze, the four chase beams, the hair trim
    def muzzle_at(f): scene.frame_set(f); return pos(mz)
    m1 = muzzle_at(1); W1p = Vector((W1[0], W1[1], .9)); beam(c, m1, m1.lerp(W1p, .86), [(1, UNF + 3), LOOP])
    for f, tgt in ((UNF + 8, Vector((6.9, -1.2, 1.6))), (UNF + 22, Vector((3.4, -6.5, 1.4)))):
        beam(c, muzzle_at(f), tgt, [(f - 3, f + 3)]); poof(tgt, f, ('FFD23F', 'FFFFFF', 'FF7A00'), 14, .1, .7, 12, f)
    tgts = (W1p, Vector((SODA[0], SODA[1] - .3, 1.2)), Vector((CHEF[0], CHEF[1], 1.0)), Vector((FT[0] - .05, FT[1] + .3, .6)))
    for f, tgt in zip(BEAMS, tgts): beam(c, muzzle_at(f - 2), tgt, [(f - 4, f + 3)]); poof(tgt, f, ('FFD23F', 'FFFFFF', 'FF7A00', 'FFD447'), 20, .12, .9, 14, f)
    scene.frame_set(TRIM); hp_ = pos(mr['Head']) + Vector((0, 0, .38)); mt = muzzle_at(TRIM - 1); beam(c, mt, mt + (hp_ - mt) * 1.6, [(TRIM - 3, TRIM + 3)], r=.04)
    hs = box('Trimmed hair', c, (.012, .012, .09), (0, 0, 0), color('Hair dark', '1D140F')); nc(hs); key_traj(hs, traj(hp_, (.4, .1, 1.2), (3, 5, 2), 40), TRIM); win(hs, [(TRIM, TRIM + 40)])
    # ---- wreckage: hook table (frozen mid-explosion in the hook, blown at BEAM1), soda machine, cardboard chef
    win(cf['W1'], [(HOOK, BEAMS[0])])
    for k, o in enumerate(cf['W1p']):
        o.name = 'Hook table piece %d' % k
        T = traj(o.location, ((-1.6, 1.6, 0)[k] + rnd.uniform(-.3, .3), rnd.uniform(-1.2, .4), rnd.uniform(2.2, 3.4)), (rnd.uniform(-8, 8), rnd.uniform(-8, 8), 2), 70, floor=.05)
        hold(o, T[7], 1, UNF); key_traj(o, T, UNF, 7, HOOK + 1); key_traj(o, T, BEAMS[0], 0, CURB); win(o, [(1, HOOK), (BEAMS[0], CURB), LOOP])
    for k in range(16):
        bit = pizza(c, 'Hook pizza bit %d' % k, (0, 0, 0), .09); T = traj(W1p + Vector((0, 0, .1)), (rnd.uniform(-2.2, 2.2), rnd.uniform(-2.2, 1.6), rnd.uniform(2.2, 4.4)), (rnd.uniform(-9, 9), rnd.uniform(-9, 9), 3), 70)
        hold(bit, T[9], 1, UNF); key_traj(bit, T, UNF, 9, HOOK + 1); key_traj(bit, T, BEAMS[0], 0, CURB); win(bit, [(1, HOOK), (BEAMS[0], CURB), LOOP])
    win(cf['soda'], [(1, BEAMS[1]), LOOP])
    for k, o in enumerate(cf['sodap']):
        T = traj(o.location, (0, rnd.uniform(-.5, .5), 1.0 + 1.6 * k), (0, (-2, 3)[k], 0), 50, floor=(.5, .5)[k], bounce=.2); key_traj(o, T, BEAMS[1], 0, CURB); win(o, [(BEAMS[1], CURB)])
    for k in range(10):
        cn_ = cyl('Soda can', c, .04, .12, (0, 0, 0), color('Can ' + ('E63946', '3A86FF', 'FFD23F')[k % 3], ('E63946', '3A86FF', 'FFD23F')[k % 3])); nc(cn_)
        key_traj(cn_, traj(Vector((SODA[0], SODA[1] - .4, 1.1)), (rnd.uniform(-1.5, 2.5), rnd.uniform(-3, -1), rnd.uniform(1.5, 3.5)), (9, 6, 2), 60), BEAMS[1]); win(cn_, [(BEAMS[1], CURB)])
    win(cf['chef'], [(1, BEAMS[2]), LOOP])
    for k, o in enumerate(cf['chefp']): key_traj(o, traj(o.location, (rnd.uniform(-.6, .6), rnd.uniform(-.8, .2), 1.2 + 1.4 * k), (4, 3, 6), 50, floor=.03), BEAMS[2], 0, CURB); win(o, [(BEAMS[2], CURB)])
    win(cf['ft_up'], [(1, CUTS('L10b')[1]), LOOP]); win(cf['ft_fl'], [(CUTS('L10b')[1], CURB)])
    # ---- the dessert pizza: on the counter, in KC's hand, spinning across the floor, stops at her feet
    dz = cf['dessert']; win(dz, [(1, GRAB), LOOP])
    held = pizza(c, 'Dessert pizza held', (0, -.1, -.05), .3, kc.hand('R'), dessert=True); held.rotation_euler.x = math.radians(90)
    for o in [held, *held.children_recursive]: o['actor'] = 'KC'
    win(held, [(GRAB, SPIN)])
    fl_ = pizza(c, 'Dessert pizza spinning', (0, 0, 0), .3, dessert=True); win(fl_, [(SPIN, CURB)])
    q0, q1 = Vector((KN0[0] - .45, KN0[1] - .3, .01)), Vector((TH_CHASE[0] + .45, TH_CHASE[1] + .1, .01))
    for f in range(SPIN, CURB):
        u = min(1., (f - SPIN) / (STOP - SPIN)); e_ = 1 - (1 - u) ** 2.2; A.key(fl_, 'location', f, tuple(q0.lerp(q1, e_)), 'LINEAR')
        A.key(fl_, 'rotation_euler', f, (0, 0, (f - SPIN) * .9 * (1 - u) + (0 if u < 1 else 0)), 'LINEAR')
        if u >= 1: break
    A.key(fl_, 'location', CURB, tuple(q1), 'CONSTANT')
    # ---- officers: caps on, then held at the chest; cuffs click
    for n, (on, held_) in X['caps'].items(): win(on, [(BURST, HATS), (CURB, END + 1)] if n == 'Cop1' else [(BURST, HATS)]); win(held_, [(HATS, CURB)])
    cf_ = []
    for s in 'RL':
        e = empty('Cuff', c, (0, 0, -.5), th['Arm' + s]); rig.torus('Cuff ring', c, .19, .025, (0, 0, 0), color('Cuff steel', 'DDE3EA', metal=.95, rough=.15), e, seg=20); e['actor'] = 'Thayah'; nc(e); cf_.append(e)
        win(e, [(CLICK, END - 3)])
    poof(Vector((TH_CHASE[0] - .45, TH_CHASE[1] - .25, 1.05)), CLICK, ('FFFFFF', 'DDE3EA'), 8, .05, .3, 8, 7)
    # ---- soot + cheese on KC and Michael at the curb
    for o in X['soot']: win(o, [(CURB, END - 3)])
    # ---- the police car's light bar
    for f in range(CURB - 1, END + 1, 4):
        on = (f // 4) % 2
        for k, o in ((0, cu['red']), (1, cu['blue'])):
            m = o.active_material; n_ = m.node_tree.nodes.get('Emission')
            if n_ is None: continue
            n_.inputs['Strength'].default_value = 9 if on == k else 1.5; n_.inputs['Strength'].keyframe_insert('default_value', frame=f)
    for nm, rgb, x in (('Siren red light', (1, .1, .15), -.4), ('Siren blue light', (.15, .35, 1), .4)):
        l = bpy.data.lights.new(nm, 'POINT'); l.color = rgb; l.use_shadow = False; l.shadow_soft_size = .3; o = bpy.data.objects.new(nm, l); c.objects.link(o); o.location = (CAR[0] + x, CAR[1], 2.0)
        for f in range(CURB - 1, END + 1, 4): l.energy = 260 if ((f // 4) % 2) == (0 if 'red' in nm else 1) else 20; l.keyframe_insert('energy', frame=f)
        l.energy = 0; l.keyframe_insert('energy', frame=CURB - 2)
    # ---- freeze sparkle: a soft white flash when the room stops
    for f0 in (FRZ1, FRZ2): poof(Vector((TH_CHASE if f0 == FRZ2 else (0, -.5))[0:2] + (1.6,)), f0, ('FFFFFF', 'FFF1A8'), 16, .07, 1.2, 14, f0)


KN0 = (1.2, 3.05)
NOTES = []
FORCE = {'L01b 3', 'L04b 1', 'L07b 2', 'L11 1', 'L11 2', 'L12 2', 'L12b 1', 'L12b 2', 'L13 1', 'L13 2'}   # hand lenses kept even when the engine's strict test rejects them (the engine fell back to lenses outside the set); judged by check_shots


# ------------------------------------------------------------------ freeze
def freeze(cast, scene):
    parts = ('Root', 'Torso', 'Head', 'ArmR', 'ArmL', 'LegR', 'LegL')
    for f0, f1, skip in FREEZES:
        scene.frame_set(f0)
        for n, a in cast.items():
            if n in skip: continue
            vals = {p: (a[p].location.copy(), a[p].rotation_euler.copy(), a[p].scale.copy()) for p in parts}
            if n == 'Thayah' and f0 == 1: vals.pop('Head')
            sd = sum(map(ord, n)) * .37
            for f in range(f0, f1):
                t = f - f0; amp = min(1., max(0., (t - 6) / 10.))
                for p, (l, r, s) in vals.items():
                    rr = r.copy()
                    if p == 'Head': rr.x += math.radians(2.6 * amp * math.sin(t * .55 + sd)); rr.z += math.radians(2.2 * amp * math.sin(t * .41 + sd * 2))
                    if p == 'Torso': rr.y += math.radians(1.2 * amp * math.sin(t * .37 + sd))
                    A.key(a[p], 'location', f, l, 'LINEAR'); A.key(a[p], 'rotation_euler', f, rr, 'LINEAR'); A.key(a[p], 'scale', f, s, 'LINEAR')


LISTEN = {'KC': [(1712, 1770), (1815, 1869)], 'Mir': [(350, 397)], 'Michael': [(260, 300), (1708, 1752)], 'Thayah': [(550, 597), (660, 718), (1200, 1250), (1925, END - 3)]}


def alive(cast):
    """listeners nod and settle (idle check: nobody holds dead-still in a dialogue shot)"""
    for n, wins in LISTEN.items():
        Hd = cast[n]['Head']; sd = sum(map(ord, n)) * .21
        for a, b in wins:
            vals = {f: Vector(A.cur(Hd, 'rotation_euler', f)) for f in range(a, b)}
            for f, r in vals.items():
                g = min(1., (f - a) / 8., (b - f) / 8.)
                A.key(Hd, 'rotation_euler', f, r + Vector((math.radians(3.2 * g * math.sin((f - a) * .23 + sd)), 0, math.radians(2.4 * g * math.sin((f - a) * .13 + sd)))), 'LINEAR')


# ------------------------------------------------------------------ build
CAPTION_FIX = {}
FILL = ('L01 1', 'L01b 2', 'L02 1', 'L02b 2', 'L04 1', 'L04 2', 'L05 2', 'L05b 2', 'L06 2', 'L06b 3', 'L07b 1', 'L08b 1', 'L09 2', 'L10 1', 'L10 2', 'L10b 2', 'L10c 1', 'L11 1', 'L11 2', 'L11 3', 'L11b 1', 'L11b 3', 'L11c 2', 'L12 1', 'L12b 2', 'L13 1', 'L13 2')
KFILL = 13.


def hint_ok(shots, subj, f0, f1, fx):
    P0, T0_ = Vector(fx[0]), Vector(fx[1])
    def ffn(f, t):
        w = f / 30.; return P0.lerp(T0_, .1 * smooth(t)) + Vector((.03 * math.sin(w * 2.3), .02 * math.sin(w * 1.7), .025 * math.sin(w * 2.9))), T0_
    top = max(shots.H[subj]); frames = sorted({min(f, top) for f in (f0, f0 + 1, (f0 + f1) // 2, max(f0 + 1, f1 - 2), max(f0, f1 - 1))})
    shots.strict, shots.occl = False, True; good = True
    for f in frames:
        shots.scene.frame_set(f)
        if not shots.ok(ffn, subj, [f], f0, f1, False): good = False; break
    shots.strict = shots.occl = False
    return good


def face_fill(scene, cov, cast):
    c = coll('EP46 face fill'); l = bpy.data.lights.new('Face fill', 'POINT'); l.color = (1, .93, .84); l.shadow_soft_size = .5; l.use_shadow = False; l.specular_factor = .2; o = bpy.data.objects.new('Face fill', l); c.objects.link(o)
    def en(f, v): l.energy = v; l.keyframe_insert('energy', frame=f)
    on = []
    for s in cov.shots:
        if not ('ECU' in s['style'] or any(s['camera'].endswith(' ' + x) for x in FILL)): continue
        cam = bpy.data.objects[s['camera']]
        for f in range(s['f0'], s['f1'], 3): scene.frame_set(f); p = cam.matrix_world.translation; h = cast[s['subject']]['Head'].matrix_world.translation; d = max(.8, (p - h).length); A.key(o, 'location', f, p + Vector((.15, 0, .35)), 'CONSTANT'); en(f, KFILL * d * d)
        on.append((s['f0'], s['f1']))
    for a, b in on:
        if not any(x == b for x, _ in on): en(b, 0.)
    en(0, 0.)
    for fc in A.fcurves(l):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'


def main():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene; V.render_settings(scene, END); V.sky(scene, '4FA8FF', 'BFE6FF', .9)
    X = {'cafe': cafe(coll('EP46 cafe'))}; E39.hall(coll('EP46 hall')); X['vis'] = vision(coll('EP46 vision')); X['curb'] = curb(coll('EP46 curb'))
    c = coll('EP46 props and effects'); cast, CX_ = new_cast(); X.update(CX_); mains = list(cast); kids = ('KC', 'Mir', 'Michael'); bpy.context.view_layer.update()
    segs = blocking(); perf = V.Perf(scene, fluid=True)
    PANIC = [(UNF, HOOK), (ROWS['L06b']['f0'], VIS1), (BEHIND, CURB - 150)]
    perf.panic = PANIC; windows = {n: [] for n in mains}; cool = ('Thayah', 'Cop1', 'Cop2', 'Cop3', 'Wk', *DN)
    for a, b, sid, moves in segs:
        line = next((r for r in P['lines'] if r['f0'] <= a < max(r['f1'], nxt(r['id']))), None); spk = who(line) if line else None; perf.focus_name = spk; perf.focus = None
        for n, mv in moves.items():
            keep = perf.panic if n in cool else None
            if keep is not None: perf.panic = []
            perf.run(cast[n], a, b, mv, speaking=(n == spk and not line['vo'] and 'pose' not in mv), seed=sum(map(ord, n)) + a)
            if keep is not None: perf.panic = keep
            windows[n].append((a, b))
    custom_motion(cast, X); V.secondary({n: cast[n] for n in mains}, END); effects(scene, cast, c, X, segs); freeze(cast, scene); alive(cast)
    loopers = ('KC', 'Mir', 'Michael', 'Thayah', 'Wk', *DN[:4]); own = {}; owner = {}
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
    shots = V.Shots(scene, cast, H, shakes=[(4, .08), (DIVE, .1), (DOORS, .1), (CHAIR, .07), (BEAMS[0], .1), (BEAMS[1], .1), (BEAMS[2], .08), (BEAMS[3], .08), (STOP, .06), (BURST, .1)]); shots.kscale = 1.6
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
            if last == st: NOTES.append('STYLE swap ' + ctx); st = TRACK if st == WIDE else WIDE
            if not inwin(subj, f0, f1): NOTES.append('SUBJECT not present %s %s' % (ctx, subj))
            fx = opt.get('fixed')
            if fx and ctx not in FORCE and not hint_ok(shots, subj, f0, f1, fx): NOTES.append('HINT rejected ' + ctx); fx = None
            shots.add(f0, f1, st, subj, ctx, set_id=opt.get('set') or seg_set(f0), stunt=row['id'] in STUNT, fixed=fx, dist=None if fx else {ECU: 1.9, TRACK: 3.0}.get(st))
    cov = shots.cov
    for sh in cov.shots:
        scene.frame_set((sh['f0'] + sh['f1']) // 2); cm = bpy.data.objects[sh['camera']]; NOTES.append('%s %d-%d %s cam %s' % (sh['camera'], sh['f0'], sh['f1'], sh.get('subject'), tuple(round(v, 2) for v in cm.matrix_world.translation)))
    V.camera_fx(scene, cov, END, panic=('L01b', 'L10', 'L11'), footfalls=perf.footfalls, whip=8.)
    keep = [h for h, _ in X['cafe']['doors']] + list(X['cafe']['W1p'])
    loopcam = V.loop_to_opening(scene, cov, {n: cast[n] for n in mains}, END, keep_objects=keep)
    for o, hid in own.items():
        for f in range(END - 3, END): A.key(o, 'hide_render', f, hid[1], 'CONSTANT'); A.key(o, 'hide_viewport', f, hid[1], 'CONSTANT')
    V.IMPACTS[:] = [B[k] for k in B if k.startswith('IMPACT')]
    V.hitstop(cast, [STOP], 3); V.squash(cast, perf); V.action_fx(scene, coll('EP46 action FX'), cast, perf, END, heavy=()); V.fx_finalize(scene, cov, cast, END)
    faces = A.Faces({n: cast[n] for n in mains}, END)
    mood = {'L01': 3, 'L01b': 5, 'L03': 3, 'L04': 5, 'L04c': 5, 'L05b': 5, 'L06': 3, 'L06b': 5, 'L07b': 4, 'L07c': 3, 'L08b': 5, 'L09': 5, 'L10': 5, 'L10c': 4, 'L11': 4, 'L12b': 4}
    for row in P['lines']:
        w = who(row); e = mood.get(row['id'], 0); f1 = nxt(row['id'])
        for n in kids: faces.expr(n, row['f0'], f1, eyes=e if n == w or e == 5 else 0, mouth=5 if e == 5 and n != w else None)
        for n in DN + ('Wk',): faces.expr(n, row['f0'], f1, eyes=5 if e == 5 else 0, mouth=5 if e == 5 else 0)
        if not row['vo']: faces.lipsync(w, str(AUD / row['file']), row['start'])
    calm = ('Thayah', 'Cop1', 'Cop2', 'Cop3', 'Wk', *DN); V.react_faces(faces, segs, mains, skip=calm); V.danger_faces(faces, segs, mains, skip=calm, panic=PANIC)
    faces.expr('Thayah', 1, UNF, eyes=7, mouth=7); faces.expr('Thayah', ROWS['L04']['f0'], ROWS['L04b']['f0'], eyes=4)
    faces.expr('Thayah', ROWS['L04b']['f0'], ROWS['L05']['f0'], eyes=0, mouth=0); faces.expr('Thayah', ROWS['L05']['f0'], FRZ1, eyes=4)
    faces.expr('Thayah', FRZ1, ROWS['L05b']['f0'], eyes=1); faces.expr('Thayah', ROWS['L05b']['f0'], ROWS['L06']['f0'], eyes=4); faces.expr('Thayah', ROWS['L06b']['f0'], VIS1, eyes=6)
    faces.expr('Thayah', VIS1, ROWS['L07b']['f0'], eyes=2, mouth=0); faces.expr('Thayah', VIS2, BEHIND, eyes=2, mouth=0); faces.expr('Thayah', BEHIND, ROWS['L09']['f0'], eyes=6, mouth=0)
    faces.expr('Thayah', ROWS['L09']['f0'], CURB, eyes=4); faces.expr('Thayah', FRZ2, AMEN, eyes=1, mouth=7); faces.expr('Thayah', AMEN, CURB, eyes=2, mouth=0); faces.expr('Thayah', CURB, END, eyes=7, mouth=8)
    faces.expr('Mir', 1, HOOK, eyes=2, mouth=0); faces.expr('Mir', VIS1, ROWS['L07b']['f0'], eyes=2, mouth=0); faces.expr('Mir', ROWS['L10b']['f0'], ROWS['L10c']['f0'], eyes=2)
    faces.expr('KC', ROWS['L04b']['f0'], ROWS['L04c']['f0'], eyes=2, mouth=3); faces.expr('Michael', ROWS['L04b']['f0'], ROWS['L04c']['f0'], eyes=2, mouth=3)
    faces.expr('KC', CURB, END - 3, eyes=6, mouth=7); faces.expr('Michael', CURB, ROWS['L12b']['f0'], eyes=6, mouth=7)
    for n in ('Cop1', 'Cop2', 'Cop3'): faces.expr(n, BURST, at('L11b', .45), eyes=4); faces.expr(n, at('L11b', .45), AMEN, eyes=3, mouth=7)
    faces.finalize()
    V.pop_light(scene, [(0, 4.5, -4.5), (HX, 8., 2.), (VX, 3., -3.), (CX, 4., -3.)], exposure=-.45)
    vs = scene.view_settings; vs.use_curve_mapping = True; cv = vs.curve_mapping.curves[3]  # mild S-curve on the grade (look check: contrast)
    cv.points.new(.25, .19); cv.points.new(.75, .81); vs.curve_mapping.update()
    face_fill(scene, cov, cast); scene_audio(scene, P, AUD, 'EP46')
    from kc.sets_ep08 import smooth_materials
    smooth_materials()
    for name, frame in B.items(): scene.timeline_markers.new(name, frame=frame)
    scene['qa_v21'] = json.dumps(dict(spectacle_objects=['Held cannon', 'Thrown chair', 'Vision sky'] + ['Hook pizza bit %d' % k for k in range(16)] + ['Hook table piece %d' % k for k in range(3)], exception_windows=[], sets=[dict(id=k, kind=v['kind']) for k, v in SETS.items()], vehicles=[], buildings=[])); scene['episode'] = 'EP46'; scene['shots'] = json.dumps(cov.shots)
    from kc import camsmooth_ep46; camsmooth_ep46.apply(scene)
    scene.frame_set(1); op = bpy.data.objects[cov.shots[0]['camera']]; loopcam.animation_data_clear(); loopcam.data.animation_data_clear(); loopcam.matrix_world = op.matrix_world.copy(); loopcam.data.lens = op.data.lens
    scene.frame_set(1); scene.camera = op; bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'ep46.blend'))
    (REPORT / 'build.log').write_text(f'Built {END - 1} frames, {len(cov.shots)} shots\n' + '\n'.join(NOTES), encoding='utf-8')


if __name__ == '__main__':
    try: main()
    except Exception:
        (REPORT / 'build.log').write_text(traceback.format_exc(), encoding='utf-8'); raise
