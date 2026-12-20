"""EP36 Never Roast The Strongest Resident On Move-Out Day: Hulk uppercut hook, roast + growth, Mr. M through the
drywall, Wayne launched into the sky, fridge throw at the cart barricade, KC's bat-vault collar snap, re-roast chase."""
import json, math, random, sys, traceback
from pathlib import Path
import bpy
from mathutils import Vector
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kc import anim as A, rig
from kc import v21_show as V
from kc import vivid as VV
from kc.v21_show import tag, string_lights, cone, FRONT
from kc.camera_ep12 import WIDE, ECU, TRACK, OTS
from kc.util import box, coll, cyl, sphere, empty, emit_mat
from kc.sets_ep04 import color, light, solid
from kc.sets_ep06 import label
from ep12 import scene_audio

ROOT = HERE.parents[1]; AUD = ROOT / 'Audio/EP36'; REPORT = HERE / 'renders/EP36'
P = json.loads((AUD / 'timeline.json').read_text(encoding='utf-8')); END = P['end']
ROWS = {r['id']: r for r in P['lines']}; B = P['beats']
WHO = {'Mr. M': 'MrM', 'Crazy Chris': 'Chris', 'Campus Officer': 'Officer'}
def at(lid, t=0): r = ROWS[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
def nxt(lid):
    ids = [r['id'] for r in P['lines']]; i = ids.index(lid)
    return P['lines'][i + 1]['f0'] if i + 1 < len(ids) else END - 3

AX, BXX, CX = 0., 40., 80.
HULK = 1.9


def hall(c, s, x0, paint, side, floor, label_text, hole=False):
    trim = color('Hall trim', 'FFFFFF')
    solid(s + ' floor', c, (16, 12, .15), (x0, -1, -.09), floor)
    # back wall with a picture window (x0+3.6..x0+6.6, z 1.1..3.1) onto a vivid street (Kendal 2026-12-10)
    for nm, size, loc in (('left', (11.6, .2, 4.2), (x0 - 2.2, 4.1, 2.1)), ('right', (1.4, .2, 4.2), (x0 + 7.3, 4.1, 2.1)),
                          ('top', (3.0, .2, 1.1), (x0 + 5.1, 4.1, 3.65)), ('bottom', (3.0, .2, 1.1), (x0 + 5.1, 4.1, .55))):
        tag(solid(s + ' back wall ' + nm, c, size, loc, paint), s, 'wall_surface', None)
    tag([box(s + ' window frame', c, (3.1, .26, .1), (x0 + 5.1, 4.0, z), color('Hall trim', 'FFFFFF')) for z in (1.08, 3.12)] +
        [box(s + ' window jamb', c, (.1, .26, 2.1), (x0 + x, 4.0, 2.1), color('Hall trim', 'FFFFFF')) for x in (3.58, 5.1, 6.62)], s, 'wall_detail', 'window')
    VV.town(c, x0 + 5.1, 9.0, -.6, width=22, rows=2, seed=int(x0) + 36, store={'corridor': 'MOVE-OUT SALE', 'lobby': 'PIZZA', 'exit': 'BUS STOP'}.get(s))
    tag(VV.made(), s, 'wall_detail', 'street-view')
    tag(solid(s + ' right wall', c, (.2, 12, 4.2), (x0 + 7, -1, 2.1), side), s, 'wall_surface', None)
    if hole:  # left wall with a man-sized opening hidden by a drywall patch until the impact
        for nm, size, loc in (('low', (.2, 5.6, 4.2), (x0 - 7, -4.2, 2.1)), ('high', (.2, 1.8, 4.2), (x0 - 7, 3.1, 2.1)),
                              ('top', (.2, 2.4, 1.4), (x0 - 7, 1.0, 3.5))):
            tag(solid(s + ' left wall ' + nm, c, size, loc, side), s, 'wall_surface', None)
        box('Dark dorm room', c, (.1, 4, 4), (x0 - 9.5, 1.0, 2), color('Dark room', '2A2238'))
    else:
        tag(solid(s + ' left wall', c, (.2, 12, 4.2), (x0 - 7, -1, 2.1), side), s, 'wall_surface', None)
    box(s + ' rail', c, (16, .06, .1), (x0, 3.98, 1.0), trim); box(s + ' base', c, (16, .06, .16), (x0, 3.98, .08), trim)
    tag(label(c, s + ' sign', label_text, (x0, 4.0, 3.45), .34, color('Sign gold', 'F4D35E'), rotation=FRONT), s, 'wall_detail', 'sign')
    tag([box('Notice board', c, (1.4, .05, .9), (x0 - 4.6, 4.0, 2.0), color('Notice cork', 'C49A6C'))] +
        [box('Notice flyer', c, (.28, .02, .36), (x0 - 5.0 + i * .4, 3.96, 2.05), color('Flyer ' + h, h)) for i, h in enumerate(('FF7A7A', 'FFE066', '7AD3FF'))], s, 'wall_detail', 'notice')
    tag([box('Dorm door', c, (1.1, .06, 2.3), (x0 + dx, 4.0, 1.15), color('Door ' + h, h)) for dx, h in ((-1.8, '3A86FF'), (2.2, 'FF006E'))], s, 'wall_detail', 'doors')
    tag([box('Room number', c, (.3, .03, .2), (x0 + dx, 3.96, 2.55), trim) for dx in (-1.8, 2.2)], s, 'wall_detail', 'room-numbers')
    tag(string_lights(c, (x0 - 6.8, 3.9, 3.9), (x0 + 6.8, 3.9, 3.9), n=26, sag=.3), s, 'wall_detail', 'string-lights')
    rnd = random.Random(int(x0) + 3); boxes = []
    for i, (bx, by) in enumerate(((-6.2, 3.2), (-5.4, 3.3), (6.2, 3.2), (6.1, 2.3), (5.9, -3.8), (-6.2, -4.4))):
        h = rnd.uniform(.4, .6)
        boxes.append(solid('Moving box', c, (.6, .55, h), (x0 + bx, by, h / 2), color('Cardboard', 'C69C6D')))
        boxes.append(box('Box tape', c, (.62, .08, .01), (x0 + bx, by, h + .005), color('Tape', 'E9D8A6')))
    tag(boxes, s, 'dressing', 'boxes')
    tag([solid('Laundry cart', c, (1.0, .6, .7), (x0 + 6.2, .8, .45), color('Cart blue', '1D4ED8')), solid('Cart wheels', c, (.9, .5, .1), (x0 + 6.2, .8, .05), color('Wheel', '222222'))], s, 'dressing', 'cart-side')
    tag([solid('Desk lamp box', c, (.4, .4, .9), (x0 - 6.4, -2.2, .45), color('Lamp box', 'F28482'))], s, 'dressing', 'lamp-box')
    tag([cyl('Rolled rug', c, .18, 1.6, (x0 + 5.0, 3.5, .18), color('Rolled rug', '7B2CBF'), axis='X')], s, 'dressing', 'rolled-rug')
    tag([solid('Mini fridge stack', c, (.55, .55, .8), (x0 + 6.3, -1.8, .4), color('Fridge white', 'E9EEF2'))], s, 'dressing', 'fridge-stack')
    tag([cyl('Hall plant pot', c, .22, .4, (x0 - 6.3, .2, .2), color('Pot', 'D35400')), sphere('Hall plant', c, .42, (x0 - 6.3, .2, .8), color('Leaves', '2D6A4F'))], s, 'dressing', 'plant')
    for o in c.objects:
        if o.name.startswith(('Hall plant pot', 'Rolled rug')): o['solid'] = True
    tag([solid('Duffel bag', c, (.8, .4, .35), (x0 - 5.0, 3.4, .18), color('Duffel', '06D6A0'))], s, 'dressing', 'duffel')
    tag([box('Hall rug', c, (5, 3, .012), (x0, .2, .01), color('Hall rug', 'FFB703'))], s, 'dressing', 'rug')
    light(c, s + ' key', (x0 - 1, -7, 5.5), (x0, 1, 1.3), 3200, 10, (1, .92, .8))
    light(c, s + ' fill', (x0 + 5, -3, 4.5), (x0, 1, 1.2), 1500, 6, (1, .95, .9))
    light(c, s + ' rim', (x0 - 5, 3, 4.5), (x0, 0, 1.4), 1200, 6, (.8, .6, 1))


def sets():
    hall(coll('EP36 corridor'), 'corridor', AX, color('Corridor teal paint', '2A9D8F'), color('Corridor coral paint', 'E76F51'), color('Corridor floor', '9C6644'), 'MILLER HALL  MOVE-OUT DAY', hole=True)
    hall(coll('EP36 lobby'), 'lobby', BXX, color('Lobby purple paint', '6A4C93'), color('Lobby gold paint', 'E9C46A'), color('Lobby floor', '8D5A3B'), 'MILLER HALL LOBBY')
    hall(coll('EP36 exit hall'), 'exit', CX, color('Exit blue paint', '1D4E89'), color('Exit sky paint', '5FA8D3'), color('Exit floor', 'A47148'), 'EXIT')
    # 2026-12-13 look check: bright move-out banners behind the two pale close-ups (Chris L02a 2, Michael L06c 2) - wall decor only
    for cn, sid, x0, x1, z0, z1 in (('EP36 corridor', 'corridor', AX + 2.7, AX + 6.4, 3.15, 3.75), ('EP36 lobby', 'lobby', BXX - 3.6, BXX - .6, 2.72, 3.22)):
        cc = coll(cn); w, h, xm, zm = x1 - x0, z1 - z0, (x0 + x1) / 2, (z0 + z1) / 2
        parts = [box(sid + ' move-out banner', cc, (w, .03, h), (xm, 3.97, zm), color('Banner orange', 'FF7A00')),
                 box(sid + ' banner stripe', cc, (w, .035, h * .22), (xm, 3.955, z0 + h * .2), color('Banner teal', '00B4D8')),
                 label(cc, sid + ' banner text', 'MOVE-OUT DAY!', (xm, 3.94, zm + h * .12), h * .42, color('Banner ink', 'FFF3B0'), rotation=FRONT)]
        parts += [box(sid + ' pennant', cc, (.22, .02, .26), (x0 + .2 + k * (w - .4) / 7, 3.95, z1 + .2), color('Pennant ' + hx, hx)) for k, hx in enumerate(('FF006E', 'FFBE0B', '3A86FF', '8AC926', 'FF006E', 'FFBE0B', '3A86FF', '8AC926'))]
        for o in parts: o['noclip'] = True
        tag(parts, sid, 'wall_detail', 'banner')
    c = coll('EP36 barricade')
    tag([solid('Barricade cart', c, (1.2, .7, .9), (BXX + x, -.6, .5), color('Barricade ' + h, h)) for x, h in ((-5.0, 'F94144'), (-3.6, 'F3722C'), (-2.4, 'F9C74F'))], 'lobby', 'dressing', 'barricade')
    tag([box('Exit door leaf', c, (1.0, .06, 2.4), (CX + 2.6 + dx, 4.0, 1.2), color('Exit door', 'BC4749')) for dx in (-.52, .52)] +
        [label(c, 'Exit glow', 'EXIT', (CX + 2.6, 3.96, 2.75), .3, emit_mat('Exit sign glow', rig.srgb('FF4D4D'), 3), rotation=FRONT)], 'exit', 'wall_detail', 'exit-doors')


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
    chris = dict(face='toby', hair='afro', hair_col=rig.srgb('0E0B0A'), shirt=rig.srgb('52525B'), sleeves='long',
                 pants=rig.srgb('18181B'), pants_kind='knit', pants_len='long', shoes=rig.srgb('DC2626'), sole=rig.srgb('FFFFFF'))
    rig.SKIN['Chris'] = rig.srgb('6F4334'); rig.CAST['Chris'] = dict(chris, tall=1.06)
    rig.SKIN['Hulk'] = rig.srgb('6F4334'); rig.CAST['Hulk'] = dict(chris, heavy=True, tall=HULK)
    rig.SKIN['Officer'] = rig.srgb('D4A373')
    rig.CAST['Officer'] = dict(face='terry', hair='lowcut', hair_col=rig.srgb('3B2A1E'), shirt=rig.srgb('1E3A8A'), sleeves='long',
                               pants=rig.srgb('1E3A8A'), pants_kind='canvas', pants_len='long', shoes=rig.srgb('0B0B0B'), sole=rig.srgb('0B0B0B'))
    cast = V.build_cast(['KC', 'Mir', 'Michael', 'Wayne', 'MrM', 'Chris', 'Hulk', 'Officer'], {k: dict(v) for k, v in EXTRAS.items()})
    gl = emit_mat('Gamma green glow', rig.srgb('39FF14'), 5)
    h = cast['Hulk']; c = h['Root'].users_collection[0]
    for sx in (-.08, .08): box('Hulk eye glow', c, (.08, .02, .05), (sx, -.2, .27), gl, h['Head'])
    for side in ('R', 'L'):
        for z in (-.15, -.35): box('Gamma vein', c, (.02, .01, .16), (0, -.17, z), gl, h['Arm' + side])
    for x, z in ((-.15, .45), (.12, .3), (0, .15)): box('Gamma vein', c, (.02, .01, .18), (x, -.215, z), gl, h['Torso'])
    o = cast['Officer']; c = o['Root'].users_collection[0]; navy = color('Officer cap navy', '172554')
    cyl('Officer cap', c, .2, .1, (0, 0, .43), navy, o['Head']); box('Officer brim', c, (.3, .14, .02), (0, -.18, .39), navy, o['Head'])
    box('Officer badge', c, (.08, .02, .09), (.14, -.165, .45), color('Badge gold', 'EBC85B', metal=.6), o['Torso'])
    box('Officer belt', c, (.62, .33, .07), (0, 0, .04), color('Belt black', '111111'), o['Torso'])
    for n, a in cast.items(): V.mark_actor(a, n)
    return cast


MIR_CART = ((AX - 1.4, -1.8, 0), (AX - 1.0, -.6, 0))   # Mir pushes his junk cart from here to here in L02a
CART_HIT = at('L02a', .3)                              # ...and it bumps Chris's mini-fridge here


def story_props(scene, cast, c):
    """2026-12-12 story pass (Kendal: 'all episodes must flow and tell a clear story'): beats that were only SAID are now SEEN."""
    from mathutils import Matrix
    wheel = color('Wheel', '222222'); chrome = color('Toaster chrome', 'D9DEE6', metal=.8, rough=.2)
    # 1) L02a: Mir's junk cart (with the toaster he later builds the collar from) rolls into Chris's mini-fridge
    d = Vector(MIR_CART[1]) - Vector(MIR_CART[0]); d.z = 0; d.normalize(); yaw = math.atan2(d.y, d.x)
    cart = empty('Mir junk cart', c, (0, 0, 0))
    box('Junk cart basket', c, (.75, 1.0, .55), (0, 0, .55), color('Junk cart blue', '1D4ED8'), cart)
    box('Junk cart base', c, (.7, .95, .08), (0, 0, .2), wheel, cart)
    for sx in (-.3, .3):
        for sy in (-.42, .42): cyl('Junk cart wheel', c, .07, .05, (sx, sy, .07), wheel, cart, axis='Y', verts=10)
    box('Junk cart handle', c, (.05, 1.0, .05), (-.42, 0, 1.0), chrome, cart)
    box('Junk toaster', c, (.3, .22, .2), (.12, -.22, .92), chrome, cart)
    box('Junk box', c, (.4, .4, .35), (-.08, .22, .97), color('Cardboard', 'C69C6D'), cart)
    cyl('Junk lamp pole', c, .02, .7, (.2, .32, 1.17), wheel, cart)
    cyl('Junk lamp shade', c, .14, .2, (.2, .32, 1.52), color('Junk lamp shade', 'FFD23F'), cart, r2=.08)
    root = cast['Mir']['Root']; last = None
    for f in list(range(at('L02a'), CART_HIT, 2)) + [CART_HIT]:
        scene.frame_set(f); r = root.matrix_world.translation
        last = Vector((r.x, r.y, 0)) + d * .8
        A.key(cart, 'location', f, last, 'LINEAR'); A.key(cart, 'rotation_euler', f, (0, 0, yaw), 'LINEAR')
    A.key(cart, 'location', CART_HIT + 2, last - d * .07, 'BEZIER'); A.key(cart, 'location', CART_HIT + 6, last - d * .04, 'BEZIER')
    fr = empty('Chris mini fridge', c, last + d * .69)
    box('Chris fridge body', c, (.55, .55, .8), (0, 0, .4), color('Thrown fridge', 'F1F5F9'), fr)
    box('Chris fridge door line', c, (.56, .01, .015), (0, -.28, .55), color('Fridge seam', '9AA7B8'), fr)
    box('Chris fridge scratch', c, (.012, .34, .03), (-.28, 0, .5), color('Scratch dark', '3A3F47'), fr, rot=(.25, 0, 0))
    label(c, 'Chris fridge name', 'CHRIS', (0, -.285, .65), .09, color('Fridge name red', 'D62828'), fr, rotation=FRONT)
    A.key(fr, 'rotation_euler', CART_HIT, (0, 0, yaw - math.pi / 2), 'BEZIER'); A.key(fr, 'rotation_euler', CART_HIT + 2, (0, .06, yaw - math.pi / 2 + .14), 'BEZIER')
    A.key(fr, 'rotation_euler', CART_HIT + 7, (0, 0, yaw - math.pi / 2 + .08), 'BEZIER')
    for o in (cart, fr):
        for x in [o, *o.children_recursive]: x['noclip'] = True
        V.show_window(o, [(at('L02a'), nxt('L03c'))], END)
    # 2) L03c: Mr. M's arm pokes out of the drywall hole, mug upright and still steaming
    mm = cast['MrM']; arm = mm['ArmL']; scene.frame_set(at('L03a'))
    e = empty('MrM wall arm', c, (AX - 7.3, 1.0, 1.75)); e.rotation_euler = (0, math.radians(-90), 0); e.scale = (1.5, 1.5, 1.5)  # 1.5x so it reads in a wide
    bpy.context.view_layer.update()
    inv = arm.matrix_world.inverted()
    for o in [arm, *arm.children_recursive]:
        if o.type != 'MESH' or o.name.startswith('Mr M blank mug'): continue
        cp = o.copy(); cp.animation_data_clear(); c.objects.link(cp)
        for k in ('actor', 'solid'):
            if k in cp.keys(): del cp[k]
        cp['noclip'] = True; cp.parent = e; cp.matrix_parent_inverse = Matrix.Identity(4); cp.matrix_basis = inv @ o.matrix_world
        cp.hide_render = cp.hide_viewport = False
    tip = e.matrix_world @ (inv @ mm.hand('L').matrix_world).translation
    mug = empty('MrM wall mug', c, tip + Vector((.07, 0, .07))); mug.scale = (1.4, 1.4, 1.4)
    ivory = color('Prop ivory', 'FFF4DB')
    cyl('Wall mug cup', c, .075, .17, (0, 0, .09), ivory, mug); box('Wall mug handle', c, (.03, .1, .1), (0, .1, .09), ivory, mug)
    cyl('Wall mug coffee', c, .068, .01, (0, 0, .175), color('Coffee', '4B2E1E'), mug)
    steam = color('Steam', 'F4F6F8')
    for k in range(3): sphere('Wall mug steam', c, .035 + k * .01, (.01 * k, 0, .24 + k * .09), steam, mug, segs=8)
    for x in [e, mug, *e.children_recursive, *mug.children_recursive]: x['noclip'] = True
    V.show_window(e, [(at('L03c'), nxt('L03c'))], END); V.show_window(mug, [(at('L03c'), nxt('L03c'))], END)
    # 3) L06c: the bat really is bent in half after KC's vault (scale swap, so Michael's visibility keys are untouched)
    bat = bpy.data.objects['Michael bat']; snap = B['COLLAR_SNAP']
    straight = bpy.data.objects['Bat barrel']; alu = straight.active_material
    low = cyl('Bat bent low', c, .045, .37, (0, -.02, .11), alu, bat, r2=.036)
    up = cyl('Bat bent high', c, .036, .4, (0, -.208, .355), alu, bat, rot=(math.radians(70), 0, 0), r2=.025)
    l6, l6e = at('L06c'), nxt('L06c')   # 2026-12-12: for L06c the bent bat is held up in front of his chest (hand bat hidden)
    grip = bpy.data.objects['Bat grip']
    show = empty('Bent bat show', c, (0, 0, 0)); show.parent = bpy.data.objects['Michael_Torso']; show.matrix_parent_inverse = Matrix.Identity(4)
    show.location = (0, -.3, .22)   # torso space: front is -Y
    cyl('Bent bat show A', c, .045, .36, (.09, 0, .205), alu, show, rot=(0, math.radians(-30), 0), r2=.036)
    cyl('Bent bat show B', c, .036, .36, (-.09, 0, .205), alu, show, rot=(0, math.radians(30), 0), r2=.025)
    sphere('Bent bat show kink', c, .05, (0, 0, .36), alu, show, segs=10)
    cyl('Bent bat show grip', c, .03, .16, (.2, 0, .0), grip.active_material, show, rot=(0, math.radians(-30), 0))
    for x in [show, *show.children_recursive]: x['noclip'] = True
    V.show_window(show, [(l6, l6e)], END)
    for o, vis in ((straight, [(1, snap), (END - 3, END + 2)]), (low, [(snap, l6), (l6e, END - 3)]), (up, [(snap, l6), (l6e, END - 3)]),
                   (grip, [(1, l6), (l6e, END + 2)])):
        o['actor'] = 'Michael'; prev = None
        for f in range(1, END + 2):
            v = any(a <= f < b for a, b in vis)
            if v != prev: A.key(o, 'scale', f, (1, 1, 1) if v else (0, 0, 0), 'CONSTANT'); prev = v


def blocking():
    S = []
    Aa = lambda x, y: (AX + x, y, 0); Bb = lambda x, y: (BXX + x, y, 0); Cc = lambda x, y: (CX + x, y, 0)
    end0 = END - 3
    grow, wall, upper, regrow, snap = B['IMPACT_GROW'], B['IMPACT_WALL'], B['IMPACT_UPPERCUT'], B['IMPACT_REGROW'], B['COLLAR_SNAP']
    # 2026-12-12 story pass: the hook is a flash-forward of the L04 uppercut, so it plays in the LOBBY at the same spot (Wayne's ceiling hole matches)
    S.append((1, nxt('L01'), 'lobby', dict(Hulk=dict(kind='stand', p0=Bb(1.8, 1.8), yaw=-15, yaw1=20, pose=dict(ArmR=(-172, -8, 0), ArmL=(-60, 30, 0))),
                                          Wayne=dict(kind='jump', p0=Bb(-.6, 1.8), yaw=0, h=7),
                                          KC=dict(kind='lookup', p0=Bb(-2.4, -2.2), yaw=150), Mir=dict(kind='lookup', p0=Bb(-.9, -2.4), yaw=-150),
                                          Michael=dict(kind='lookup', p0=Bb(-5.0, -2.6), yaw=170, point=True))))
    sq = dict(KC=dict(kind='stand', p0=Aa(-2.4, -1.0), yaw=115), Michael=dict(kind='stand', p0=Aa(-4.0, -2.2), yaw=121))  # facing fix: watch Chris vs Mir
    push = dict(ArmR=(-75, -5, 0), ArmL=(-75, 5, 0))
    S.append((at('L02a'), CART_HIT, 'corridor', dict(sq, Chris=dict(kind='stand', p0=Aa(1.2, 1.4), yaw=-48),
                                                    Mir=dict(kind='walk', p0=MIR_CART[0], p1=MIR_CART[1], yaw=162, pose=push))))
    S.append((CART_HIT, nxt('L02a'), 'corridor', dict(sq, Chris=dict(kind='stand', p0=Aa(1.2, 1.4), yaw=-48, pose=dict(ArmR=(-80, -10, 0))),
                                                     Mir=dict(kind='stand', p0=MIR_CART[1], yaw=132, pose=push))))
    S.append((at('L02b'), nxt('L02b'), 'corridor', dict(sq, Chris=dict(kind='stand', p0=Aa(1.2, 1.4), yaw=-48),
                                                        Mir=dict(kind='stand', p0=Aa(-1.0, -.6), yaw=132, pose=dict(ArmR=(-95, -10, 0))))))
    S.append((at('L02c'), grow, 'corridor', dict(sq, Chris=dict(kind='crouch', p0=Aa(1.2, 1.4), yaw=-55), Mir=dict(kind='stand', p0=Aa(-1.0, -.6), yaw=135))))
    S.append((grow, nxt('L02c'), 'corridor', dict(Hulk=dict(kind='stand', p0=Aa(1.2, 1.4), yaw=-55, pose=dict(ArmR=(-150, -30, 0), ArmL=(-150, 30, 0))),
                                                  Mir=dict(kind='stagger', p0=Aa(-1.0, -.6), p1=Aa(-1.6, -1.6), yaw=135),
                                                  KC=dict(kind='stagger', p0=Aa(-2.4, -1.0), p1=Aa(-2.8, -1.8), yaw=130),
                                                  Michael=dict(kind='stagger', p0=Aa(-4.0, -2.2), p1=Aa(-4.4, -3.0), yaw=129))))
    late = dict(Mir=dict(kind='stand', p0=Aa(-1.6, -1.6), yaw=139), KC=dict(kind='stand', p0=Aa(-2.8, -1.8), yaw=130), Michael=dict(kind='stand', p0=Aa(-4.4, -3.0), yaw=129))  # facing fix: toward the Hulk
    hk = dict(kind='stand', p0=Aa(1.2, 1.4), yaw=-90, pose=dict(ArmR=(-110, -20, 0)))
    S.append((at('L03a'), at('L03a', .55), 'corridor', dict(late, Hulk=hk, MrM=dict(kind='walk', p0=Aa(-4.6, .4), p1=Aa(-1.3, 1.5), yaw=90))))
    S.append((at('L03a', .55), nxt('L03a'), 'corridor', dict(late, Hulk=hk, MrM=dict(kind='stand', p0=Aa(-1.3, 1.5), yaw=90, pose=dict(ArmR=(-88, -6, 0))))))
    fly0 = wall - 10
    shove = dict(kind='swing', p0=Aa(1.2, 1.4), yaw=-105, side='R', impact=fly0)  # big hit: Mr. M launches at fly0
    S.append((at('L03b'), fly0, 'corridor', dict(late, Hulk=shove,
                                                 MrM=dict(kind='stand', p0=Aa(-1.3, 1.5), yaw=90, pose=dict(ArmR=(-88, -6, 0))))))
    S.append((fly0, wall + 6, 'corridor', dict(late, Hulk=shove,
                                               MrM=dict(kind='run', p0=Aa(-1.3, 1.5), p1=Aa(-9.0, 1.0), yaw=90, linear=True,
                                                        pose=dict(ArmR=(-160, 20, 0), ArmL=(-160, -20, 0), LegR=(20, 0, 0), LegL=(-20, 0, 0))))))
    S.append((wall + 6, nxt('L03b'), 'corridor', dict(late, Hulk=dict(kind='stand', p0=Aa(1.2, 1.4), yaw=-90))))
    S.append((at('L03c'), nxt('L03c'), 'corridor', dict(late, Hulk=dict(kind='stand', p0=Aa(1.2, 1.4), yaw=-60, pose=dict(ArmR=(-150, -30, 0), ArmL=(-150, 30, 0))),
                                                        Michael=dict(kind='stand', p0=Aa(-4.4, -3.0), yaw=-120, pose=dict(ArmR=(-100, -40, 0))))))  # Michael faces front-left, right arm toward the hole
    # lobby: Wayne squares up and gets launched
    behind = dict(KC=dict(kind='stand', p0=Bb(-2.4, -2.2), yaw=150), Mir=dict(kind='stand', p0=Bb(-.6, -2.6), yaw=170), Michael=dict(kind='stand', p0=Bb(-5.0, -2.6), yaw=160))
    hulkB = dict(kind='swing', p0=Bb(1.8, 1.8), yaw=-90, side='R', arc='up', impact=upper)  # uppercut: guard, wind-up, launch
    S.append((at('L04'), upper - 4, 'lobby', dict(behind, Hulk=hulkB, Wayne=dict(kind='stand', p0=Bb(-.6, 1.8), yaw=90, pose=dict(ArmR=(-45, -25, 0), ArmL=(-25, 25, 0))))))
    S.append((upper - 4, nxt('L04b'), 'lobby', dict(behind, Hulk=hulkB,
                                                    Wayne=dict(kind='jump', p0=Bb(-.6, 1.8), yaw=90, h=14))))
    S.append((at('L04c'), nxt('L04c'), 'lobby', dict(behind, Hulk=dict(kind='stand', p0=Bb(1.8, 1.8), yaw=-120, pose=dict(ArmR=(-160, -40, 0), ArmL=(-160, 40, 0))))))
    S.append((at('L05a'), nxt('L05a'), 'lobby', dict(behind, Hulk=dict(kind='walk', p0=Bb(1.8, 1.8), p1=Bb(1.4, 1.6), yaw=-120),
                                                     KC=dict(kind='stand', p0=Bb(-2.4, -2.2), yaw=110, pose=dict(ArmR=(-100, -20, 0))))))
    S.append((at('L05b'), nxt('L05b'), 'lobby', dict(behind, Mir=dict(kind='crouch', p0=Bb(-.6, -2.6), yaw=-20), Hulk=dict(kind='stand', p0=Bb(1.4, 1.6), yaw=-130, pose=dict(ArmR=(-140, -30, 0), ArmL=(-140, 30, 0))))))
    thr = B['IMPACT_FRIDGE']
    S.append((at('L05c'), thr, 'lobby', dict(behind, Hulk=dict(kind='stand', p0=Bb(1.4, 1.6), yaw=-130, pose=dict(ArmR=(-170, 0, 0), ArmL=(-170, 0, 0))))))
    S.append((thr, nxt('L05c'), 'lobby', dict(Hulk=dict(kind='stand', p0=Bb(1.4, 1.6), yaw=-130, pose=dict(ArmR=(-60, -10, 0), ArmL=(-60, 10, 0))),
                                              KC=dict(kind='dive', p0=Bb(-2.4, -2.2), p1=Bb(-2.7, -3.4), yaw=0, h=.3, ground=.2),
                                              Mir=dict(kind='dive', p0=Bb(-.6, -2.6), p1=Bb(-.4, -3.6), yaw=0, h=.3, ground=.2),
                                              Michael=dict(kind='dive', p0=Bb(-5.0, -2.6), p1=Bb(-5.2, -3.8), yaw=0, h=.3, ground=.2))))
    S.append((at('L05d'), nxt('L05d'), 'lobby', dict(Hulk=dict(kind='walk', p0=Bb(1.4, 1.6), p1=Bb(1.8, 1.4), yaw=-120),
                                                     KC=dict(kind='stand', p0=Bb(-2.7, -3.2), yaw=60, pose=dict(ArmR=(-110, -10, 0))),
                                                     Mir=dict(kind='stand', p0=Bb(-.4, -3.4), yaw=-60, pose=dict(ArmR=(-120, 10, 0))),
                                                     Michael=dict(kind='stand', p0=Bb(-5.0, -3.6), yaw=60))))
    j0 = at('L06', .35)
    S.append((at('L06'), j0, 'lobby', dict(Hulk=dict(kind='stand', p0=Bb(1.8, 1.4), yaw=-110, pose=dict(ArmR=(-140, -30, 0))),
                                           KC=dict(kind='sprint', p0=Bb(-2.7, -3.2), p1=Bb(.2, -.4)),
                                           Michael=dict(kind='crouch', p0=Bb(-1.2, 1.4), yaw=60, pose=dict(ArmR=(-70, -10, 0), ArmL=(-70, 10, 0))),
                                           Mir=dict(kind='lookup', p0=Bb(-.4, -3.4), yaw=150))))
    S.append((j0, snap, 'lobby', dict(Hulk=dict(kind='stand', p0=Bb(1.8, 1.4), yaw=-110, pose=dict(ArmR=(-140, -30, 0))),
                                      KC=dict(kind='leap', p0=Bb(.2, -.4), p1=Bb(.4, .9), h=1.9, yaw=-120, pose=dict(ArmR=(-160, -10, 0), ArmL=(-160, 10, 0))),
                                      Michael=dict(kind='stand', p0=Bb(-1.2, 1.4), yaw=60, pose=dict(ArmR=(-150, -10, 0))),
                                      Mir=dict(kind='lookup', p0=Bb(-.4, -3.4), yaw=150))))
    calmB = dict(Michael=dict(kind='stand', p0=Bb(-1.2, 1.4), yaw=40), Mir=dict(kind='stand', p0=Bb(-.4, -3.4), yaw=150))
    S.append((snap, nxt('L06'), 'lobby', dict(calmB, Hulk=dict(kind='stagger', p0=Bb(1.8, 1.4), p1=Bb(2.0, 1.6), yaw=-110),
                                              KC=dict(kind='land', p0=Bb(.2, .6), h=1.9, yaw=-120))))
    S.append((at('L06b'), nxt('L06b'), 'lobby', dict(calmB, Hulk=dict(kind='stand', p0=Bb(2.0, 1.6), yaw=-110, pose=dict(Head=(15, 0, 10))),
                                                     KC=dict(kind='stand', p0=Bb(-.2, .3), yaw=-120))))
    S.append((at('L06c'), nxt('L06c'), 'lobby', dict(calmB, Chris=dict(kind='stand', p0=Bb(2.0, 1.6), yaw=-110, pose=dict(Head=(15, 0, 10))),
                                                     KC=dict(kind='stand', p0=Bb(-.2, .3), yaw=-80),
                                                     Michael=dict(kind='stand', p0=Bb(-1.2, 1.4), yaw=10, pose=dict(ArmR=(-72, -12, 0), ArmL=(-36, 16, 0))))))  # holds up the bent bat (asymmetric: idle arms_out rule)
    # exit hall
    S.append((at('L07'), nxt('L07'), 'exit', dict(Officer=dict(kind='walk', p0=Cc(-.8, .2), p1=Cc(1.4, 1.2)), Chris=dict(kind='walk', p0=Cc(.6, 1.6), p1=Cc(3.2, 2.2)),
                                                  KC=dict(kind='walk', p0=Cc(-3.2, -.8), p1=Cc(-2.2, -.6), yaw=60), Michael=dict(kind='walk', p0=Cc(-4.2, -.2), p1=Cc(-3.4, .6), yaw=70),
                                                  Mir=dict(kind='stand', p0=Cc(-.7, -2.0), yaw=40))))
    ex = dict(Officer=dict(kind='stand', p0=Cc(1.4, 1.2), yaw=-120), Chris=dict(kind='stand', p0=Cc(3.2, 2.2), yaw=180),
              KC=dict(kind='stand', p0=Cc(-2.2, -.6), yaw=-60), Michael=dict(kind='stand', p0=Cc(-3.4, .6), yaw=-50))
    S.append((at('L07b'), nxt('L07b'), 'exit', dict(ex, Mir=dict(kind='stand', p0=Cc(-.7, -2.0), yaw=-80), MrM=dict(kind='walk', p0=Cc(-6.0, 1.4), p1=Cc(-4.6, 1.6), yaw=60))))
    S.append((at('L08'), regrow, 'exit', dict(ex, Chris=dict(kind='stand', p0=Cc(3.2, 2.2), yaw=-150), Mir=dict(kind='stand', p0=Cc(-.7, -2.0), yaw=140, pose=dict(ArmR=(-110, -20, 0))),
                                              MrM=dict(kind='stand', p0=Cc(-4.6, 1.6), yaw=60))))
    S.append((regrow, nxt('L08b'), 'exit', dict(Hulk=dict(kind='stand', p0=Cc(3.2, 2.2), yaw=-140, pose=dict(ArmR=(-160, -40, 0), ArmL=(-160, 40, 0))),
                                                Officer=dict(kind='stagger', p0=Cc(1.4, 1.2), p1=Cc(.2, 1.8), yaw=-120),
                                                Mir=dict(kind='stagger', p0=Cc(-.7, -2.0), p1=Cc(-.8, -2.8), yaw=140),
                                                KC=dict(kind='stand', p0=Cc(-2.2, -.6), yaw=120), Michael=dict(kind='stand', p0=Cc(-3.4, .6), yaw=120),
                                                MrM=dict(kind='stand', p0=Cc(-4.6, 1.6), yaw=90))))
    S.append((at('L09a'), nxt('L09a'), 'exit', dict(Hulk=dict(kind='run', p0=Cc(3.2, 2.2), p1=Cc(1.6, .8)),
                                                    Mir=dict(kind='sprint', p0=Cc(-.8, -2.8), p1=Cc(-3.8, -4.9)), KC=dict(kind='sprint', p0=Cc(-2.2, -.6), p1=Cc(-5.0, -2.4)),
                                                    Michael=dict(kind='sprint', p0=Cc(-3.4, .6), p1=Cc(-6.0, -.6)), MrM=dict(kind='stand', p0=Cc(-4.6, 1.6), yaw=120))))
    S.append((at('L09b'), end0, 'corridor', dict(Hulk=dict(kind='run', p0=Aa(4.2, 1.5), p1=Aa(.6, .6), linear=True),
                                                 KC=dict(kind='sprint', p0=Aa(2.4, -1.2), p1=Aa(-3.6, -2.4), linear=True),
                                                 Mir=dict(kind='sprint', p0=Aa(3.2, -2.6), p1=Aa(-2.6, -3.8), linear=True),
                                                 Michael=dict(kind='sprint', p0=Aa(1.2, -.2), p1=Aa(-5.0, -1.2), linear=True))))
    return S


SHOTS = {  # 2026-12-10 re-plan (Kendal: 'show more of the action'): action beats WIDE/TRACK full body, ECUs only on dialogue
    'L01': [(WIDE, 'Hulk', None), (TRACK, 'KC', None, dict(fixed=((40.96, 1.97, 2.0), (40.47, 1.13, 1.76), 28))), (WIDE, 'Hulk', None)],
    # 2026-12-12 camera pass: hand-placed lenses from scratchpad lens_search.py (subject faces lens, unblocked, no void/foreground), stills opened
    'L02a': [(WIDE, 'Mir', None, dict(fixed=((0.4, 3.3, 1.6), (-0.9, -0.6, 0.95), 22))), (ECU, 'Chris', None, dict(fixed=((-0.24, -0.04, 1.45), (0.6, 0.55, 1.5), 28)))],
    'L02b': [(OTS, 'Mir', 'Chris', dict(fixed=((3.61, 1.37, 1.5), (2.67, 1.11, 1.27), 26))), (ECU, 'Mir', None)],
    'L02c': [(WIDE, 'Hulk', None), (TRACK, 'Michael', None)],  # kids face the growing Hulk: auto finds the facing lens
    'L03a': [(TRACK, 'MrM', None, dict(fixed=((0.2, 3.1, 2.4), (-2.6, 0.9, 1.0), 20))), (WIDE, 'MrM', None, dict(fixed=((-0.2, 2.8, 1.7), (-1.2, 1.5, 1.35), 30)))],
    'L03b': [(TRACK, 'Hulk', None, dict(fixed=((-4.39, 0.41, 3.1), (-3.54, 0.64, 2.85), 22))), (WIDE, 'Hulk', None, dict(fixed=((-6.45, -2.63, 1.8), (-5.61, -2.14, 1.56), 20)))],
    'L03c': [(ECU, 'Michael', None, dict(fixed=((-5.99, -1.64, 1.4), (-5.3, -2.33, 1.2), 35))), (WIDE, 'Michael', None, dict(fixed=((-6.5, -1.7, 1.9), (-4.5, -2.9, 1.2), 22)))],
    'L04': [(ECU, 'Wayne', None), (TRACK, 'Wayne', None, dict(fixed=((41.3, 0.6, 1.0), (39.6, 1.77, 1.3), 28))), (WIDE, 'Hulk', None, dict(fixed=((38.0, 3.3, 3.2), (41.0, 1.7, 1.7), 22)))],  # over Wayne's shoulder: Hulk swings at camera
    # L04b: low lens looking up so Wayne is SEEN flying toward the ceiling before Michael reacts
    'L04b': [(TRACK, 'Hulk', None, dict(fixed=((38.0, -0.2, 0.8), (40.2, 2.1, 3.2), 16))), (ECU, 'Michael', None, dict(fixed=((35.6, -1.4, 1.5), (35.0, -2.6, 1.2), 26)))],  # medium, face above captions
    'L04c': [(WIDE, 'Hulk', None)], 'L05a': [(TRACK, 'KC', None, dict(fixed=((40.6, -1.0, 1.5), (37.6, -2.2, 1.3), 30)))],
    'L05b': [(ECU, 'Mir', None, dict(fixed=((37.42, -5.06, 1.2), (38.05, -4.25, 1.03), 30))), (TRACK, 'Mir', None), (WIDE, 'Mir', None)],
    'L05c': [(TRACK, 'Hulk', None), (WIDE, 'Hulk', None)], 'L05d': [(TRACK, 'Mir', None, dict(fixed=((37.34, -4.7, 1.6), (39.3, -3.9, 1.2), 24)))],
    'L06': [(WIDE, 'Hulk', None, dict(fixed=((35.0, -0.1, 2.6), (35.9, 0.08, 2.17), 20))), (TRACK, 'KC', None, dict(fixed=((35.0, 0.74, 3.6), (35.92, 0.74, 3.21), 22)))],
    'L06b': [(WIDE, 'Hulk', None), (TRACK, 'Hulk', None, dict(fixed=((36.17, 2.32, 2.4), (37.08, 2.08, 2.06), 24)))],
    'L06c': [(TRACK, 'Michael', None, dict(fixed=((38.3, -0.9, 1.2), (38.95, 1.2, 1.45), 20))), (ECU, 'Michael', None, dict(fixed=((39.11, -0.79, 1.3), (38.8, 0.16, 1.38), 24)))],
    'L07': [(WIDE, 'Officer', None), (ECU, 'Officer', None)], 'L07b': [(TRACK, 'MrM', None)],
    'L08': [(ECU, 'Mir', None), (TRACK, 'Mir', None)], 'L08b': [(WIDE, 'Mir', None, dict(fixed=((82.16, 0.02, 3.1), (81.39, -0.30, 2.85), 20)))], 'L09a': [(TRACK, 'Hulk', None, dict(fixed=((75.57, -6.72, 1.8), (76.06, -5.88, 1.56), 20)))],  # L09a: kids run at the lens, Hulk chasing behind
    'L09b': [(WIDE, 'KC', None)], 'L09c': [(TRACK, 'Mir', None)],
}
HUD = [('B0_HOOK', 'GAMMA RAGE\n200%'), ('B1_STAKES', 'DORM CHAOS\n100%'), ('B4_ORBIT', 'ALTITUDE\n9000 FT'),
       ('COLLAR_SNAP', 'CALM COLLAR\n100%'), ('IMPACT_REGROW', 'GAMMA RAGE\n300%')]
SETS = {'corridor': dict(kind='interior', area=(AX - 5.8, AX + 5.8, -5.5, 3.2, 0)),
        'lobby': dict(kind='interior', area=(BXX - 5.8, BXX + 5.8, -5.5, 3.2, 0)),
        'exit': dict(kind='interior', area=(CX - 5.8, CX + 5.8, -5.5, 3.2, 0))}


def effects(cast, c, hulk_vis):
    gold = emit_mat('Star gold', rig.srgb('FFD34D'), 9); green = emit_mat('Gamma burst', rig.srgb('39FF14'), 6)
    blue = emit_mat('Calm blue', rig.srgb('4CC9F0'), 7); dust = color('Drywall dust', 'EDE0D4')
    spin = empty('Star burst spin', c, (BXX - .6, 1.8, 4.6))  # story pass: hook is in the lobby now
    for i in range(16):
        a = i * math.tau / 16; o = sphere('Star spark', c, .09, (1.1 * math.cos(a), 0, 1.1 * math.sin(a)), gold, spin, segs=8); o['noclip'] = True
    for f in range(1, 140, 3): A.key(spin, 'rotation_euler', f, (0, math.radians(f * 8), 0), 'LINEAR')
    for f in range(1, 140, 3): A.key(spin, 'location', f, (BXX - .6, 1.8, 3.6 + f * .04), 'LINEAR')
    V.show_window(spin, [(1, 135), (END - 3, END + 1)], END)
    patch = box('Drywall patch', c, (.12, 1.8, 2.8), (AX - 7, 1.0, 1.4), color('Corridor coral paint', 'E76F51')); patch['noclip'] = True
    wall = B['IMPACT_WALL']
    V.show_window(patch, [(1, wall)], END)
    hole = box('Drywall hole edge', c, (.14, 1.9, .1), (AX - 7, 1.0, 2.83), dust); hole['noclip'] = True
    V.show_window(hole, [(wall, END - 3)], END)
    for i in range(28):
        o = box('Drywall chunk', c, (.12, .12, .05), (0, 0, 0), dust); o['noclip'] = True; rnd = random.Random(200 + i)
        d = Vector((rnd.uniform(-.2, 1), rnd.uniform(-1, 1), rnd.uniform(.2, 1.2))).normalized() * rnd.uniform(1, 2.4)
        org = Vector((AX - 6.8, 1.0, 1.4))
        for k in range(0, 19, 3): u = k / 18; A.key(o, 'location', wall + k, org + d * u + Vector((0, 0, -1.4 * u * u)), 'LINEAR')
        V.show_window(o, [(wall, wall + 19)], END)
    for tag_, beat, pos in (('grow', B['IMPACT_GROW'], (AX + 1.2, 1.6, 1.6)), ('regrow', B['IMPACT_REGROW'], (CX + 3.2, 2.2, 1.6))):
        ring = empty('Gamma ring ' + tag_, c, pos)
        for i in range(18):
            a = i * math.tau / 18; o = sphere('Gamma spark', c, .07, (math.cos(a), math.sin(a), 0), green, ring, segs=6); o['noclip'] = True
        for f, s in ((beat, .3), (beat + 8, 2.4), (beat + 16, 3.4)): A.key(ring, 'scale', f, (s, s, s), 'LINEAR')
        V.show_window(ring, [(beat, beat + 17)], END)
    snap = B['COLLAR_SNAP']
    wave = empty('Calm shockwave', c, (BXX + 1.8, 1.4, 2.6))
    for i in range(22):
        a = i * math.tau / 22; o = sphere('Calm spark', c, .08, (math.cos(a), math.sin(a), 0), blue, wave, segs=6); o['noclip'] = True
    for f, s in ((snap, .3), (snap + 8, 3.0), (snap + 16, 4.2)): A.key(wave, 'scale', f, (s, s, s), 'LINEAR')
    V.show_window(wave, [(snap, snap + 17)], END)
    up = B['IMPACT_UPPERCUT']
    tw = sphere('Orbit twinkle', c, .25, (BXX - .6, 1.8, 6.6), gold, segs=10)  # seen through Wayne's ceiling hole; tw['noclip'] = True
    for f, s in ((at('L04b'), .2), (at('L04b', .5), 1.4), (at('L04b', 1), .2)): A.key(tw, 'scale', f, (s, s, s), 'LINEAR')
    V.show_window(tw, [(at('L04b'), nxt('L04b'))], END)
    tw2 = sphere('Callback twinkle', c, .3, (AX + 1.2, 1.6, 5.6), gold, segs=10)  # over the Hulk's fist hole; tw2['noclip'] = True
    V.show_window(tw2, [(at('L09c'), END - 3)], END)
    for i in range(12):
        o = sphere('Uppercut star', c, .08, (0, 0, 0), gold, segs=6); o['noclip'] = True
        a = i * math.tau / 12; org = Vector((BXX - .6, 1.8, 2.0))
        A.key(o, 'location', up, org, 'LINEAR'); A.key(o, 'location', up + 12, org + Vector((math.cos(a) * 1.5, 0, math.sin(a) * 1.5)), 'LINEAR')
        V.show_window(o, [(up, up + 13)], END)
    # thrown fridge: arc from the Hulk's hands to the barricade
    fr = box('Thrown mini fridge', c, (.55, .55, .8), (0, 0, 0), color('Thrown fridge', 'F1F5F9')); fr['noclip'] = True
    label(c, 'Thrown fridge name', 'CHRIS', (0, -.285, .1), .09, color('Fridge name red', 'D62828'), fr, rotation=FRONT)
    thr = B['IMPACT_FRIDGE']; p1 = Vector((BXX - 2.4, -.6, 1.35))
    sc = bpy.context.scene; hk = cast['Hulk']
    def held(f):
        sc.frame_set(f); return (hk.hand('R').matrix_world.translation + hk.hand('L').matrix_world.translation) / 2 + Vector((0, 0, .45))
    for f in list(range(at('L05c'), thr - 16, 2)) + [thr - 16]:  # story pass: the fridge is SEEN overhead before the throw
        A.key(fr, 'location', f, held(f), 'LINEAR'); A.key(fr, 'rotation_euler', f, (0, 0, 0), 'LINEAR')
    p0 = held(thr - 16)
    for k in range(0, 17, 2):
        u = k / 16; q = p0.lerp(p1, u) + Vector((0, 0, 1.2 * math.sin(math.pi * u)))
        A.key(fr, 'location', thr - 16 + k, q, 'LINEAR'); A.key(fr, 'rotation_euler', thr - 16 + k, (u * 4, u * 2, 0), 'LINEAR')
    V.show_window(fr, [(at('L05c'), thr + 1)], END)
    for i in range(24):
        o = sphere('Cart dust', c, .09, (0, 0, 0), dust, segs=6); o['noclip'] = True; rnd = random.Random(300 + i)
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(.3, 1.3))).normalized() * rnd.uniform(.8, 1.8)
        for k in range(0, 17, 4): u = k / 16; A.key(o, 'location', thr + k, p1 + d * u, 'LINEAR')
        V.show_window(o, [(thr, thr + 17)], END)
    return spin


def main():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene; V.render_settings(scene, END)
    V.sky(scene, '2F80ED', '9AD0FF', .85)  # vivid daytime sky (was pale CFE8FF @1.0)
    sets()
    cast = new_cast(); mains = [n for n in cast if n not in EXTRAS]
    c = coll('EP36 props and effects')
    V.handprop(cast['MrM'], 'L', 'Mr M blank mug', 'mug')
    V.handprop(cast['KC'], 'L', 'KC Business Law', 'book')
    bat = empty('Michael bat', c, (0, 0, 0), cast['Michael'].hand('R'))
    cyl('Bat barrel', c, .045, .75, (0, -.02, .3), color('Bat aluminium', 'C0C6CC', metal=.8, rough=.25), bat, r2=.025)
    cyl('Bat grip', c, .028, .2, (0, -.02, -.05), color('Bat grip', '111111'), bat)
    for o in bat.children_recursive: o['actor'] = 'Michael'
    snap = B['COLLAR_SNAP']; toss = at('L05d', .55)
    def collar(parent, name, z, r):
        e = empty(name, c, (0, 0, 0), parent)
        o = rig.torus(name + ' ring', c, r, .035, (0, 0, z), color('Collar foil', 'D9DEE6', metal=.8, rough=.25), e)
        g = box(name + ' coil glow', c, (.1, .03, .05), (0, -r - .02, z), emit_mat('Collar glow', rig.srgb('4CC9F0'), 5), e)
        for x in (o, g): x['actor'] = parent.get('actor', '') or ''
        return e
    mir_col = collar(cast['Mir'].hand('R'), 'Mir holds collar', -.05, .12)
    kc_col = collar(cast['KC'].hand('R'), 'KC holds collar', -.05, .12)
    hulk_col = collar(cast['Hulk']['Torso'], 'Hulk collar', .66, .2)
    chris_col = collar(cast['Chris']['Torso'], 'Chris collar', .66, .2)
    for e in (mir_col, kc_col, hulk_col, chris_col):
        for o in e.children_recursive: o['noclip'] = True
    V.show_window(mir_col, [(at('L05b', .8), toss)], END)
    V.show_window(kc_col, [(toss + 8, snap)], END)
    V.show_window(hulk_col, [(snap, nxt('L06b'))], END)
    V.show_window(chris_col, [(nxt('L06b'), B['IMPACT_REGROW'])], END)
    fly = sphere('Tossed collar', c, .12, (0, 0, 0), emit_mat('Collar glow', rig.srgb('4CC9F0'), 5), segs=10); fly['noclip'] = True
    V.show_window(fly, [(toss, toss + 8)], END)
    segs = blocking()
    perf = V.Perf(scene, fluid=True)  # Kendal: more fluid animation
    grow, upper, regrow, fly0, thr = B['IMPACT_GROW'], B['IMPACT_UPPERCUT'], B['IMPACT_REGROW'], B['IMPACT_WALL'] - 10, B['IMPACT_FRIDGE']
    # round 3: scared acting / gestures / faces while the Hulk rages (grow -> wall, uppercut -> WHO'S NEXT, fridge throw, regrow -> run)
    perf.panic = PANIC_WIN = [(grow, nxt('L03c')), (upper - 4, nxt('L04c')), (at('L05c'), nxt('L05c')), (regrow, nxt('L09a'))]
    windows = {n: [] for n in mains}
    for a, b, sid, moves in segs:
        line = next((r for r in P['lines'] if r['f0'] <= a < max(r['f1'], nxt(r['id']))), None)
        spk = WHO.get(line['speaker'], line['speaker']) if line else None
        if spk == 'Chris' and 'Hulk' in moves: spk = 'Hulk'
        perf.focus_name = 'Hulk' if 'Hulk' in moves and any(x <= a < y for x, y in PANIC_WIN) else spk  # heads turn to threat/speaker
        perf.focus = Vector(moves[perf.focus_name]['p0']) if perf.focus_name in moves else None
        for n, mv in moves.items():
            perf.run(cast[n], a, b, mv, speaking=(n == spk and not line['vo']), seed=sum(map(ord, n)) + a)
            windows[n].append((a, b))
    V.secondary({n: cast[n] for n in mains}, END, follow=[(bat, cast['Michael']['ArmR'])])  # chain pendulum + bat follow-through
    # tossed collar path (Mir's hand -> KC's hand) sampled after the performances exist
    for k in range(0, 9):
        f = toss + k; scene.frame_set(f)
        pa = cast['Mir'].hand('R').matrix_world.translation; pb = cast['KC'].hand('R').matrix_world.translation
        q = pa.lerp(pb, k / 8) + Vector((0, 0, .8 * math.sin(math.pi * k / 8)))
        A.key(fly, 'location', f, q, 'LINEAR')
    story_props(scene, cast, c)  # 2026-12-12 story pass: cart bump, Mr. M's arm + mug in the hole, bent bat
    # Hulk grows / shrinks around the swaps
    hr = cast['Hulk']['Root']
    for f0, s0, f1, s1 in ((B['IMPACT_GROW'], 1.1, B['IMPACT_GROW'] + 10, HULK), (snap + 4, HULK, nxt('L06b') - 2, 1.15),
                           (B['IMPACT_REGROW'], 1.1, B['IMPACT_REGROW'] + 10, HULK)):
        A.key(hr, 'scale', f0, (s0,) * 3, 'BEZIER'); A.key(hr, 'scale', f1, (s1,) * 3, 'BEZIER')  # round 3: no linear character motion
    A.key(hr, 'scale', 1, (HULK,) * 3, 'CONSTANT')
    for n in mains:
        V.visibility(cast[n], windows[n] + ([(END - 3, END + 1)] if n in ('KC', 'Mir', 'Michael', 'Hulk', 'Wayne') else []), END)
    spin = effects(cast, c, windows['Hulk'])
    for n in EXTRAS: V.visibility(cast[n], [(END + 5, END + 6)], END)
    H = V.sample_heads(scene, {n: cast[n] for n in mains}, END)
    shots = V.Shots(scene, cast, H, shakes=[(B['IMPACT_GROW'], .05), (B['IMPACT_WALL'], .07), (B['IMPACT_UPPERCUT'], .07), (B['IMPACT_FRIDGE'], .05),
                                             (snap, .07), (B['IMPACT_REGROW'], .06), (8, .04)])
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
            st, subj, lis, *opt = plan[k % len(plan)]; opt = opt[0] if opt else {}  # 2026-12-12: optional dict(fixed=...) like ep34/ep35
            f0, f1 = cuts[k], cuts[k + 1]
            if opt.get('fixed') and shots.cov.shots and shots.cov.shots[-1]['style'] == st:  # a hand-placed lens takes the label
                st = TRACK if st == WIDE else WIDE  # the previous shot did not use (Coverage rule)
            if not inwin(subj, f0, f1):
                subj = next((m for m in ('KC', 'Mir', 'Michael', 'Hulk', 'Chris', 'MrM', 'Officer', 'Wayne') if inwin(m, f0, f1)), None)
                if subj is None:
                    subj = next(m for m in ('KC', 'Mir', 'Michael', 'Hulk', 'Chris') if any(x <= f0 + 1 < y for x, y in windows[m]))
            shots.add(f0, f1, st, subj, row['id'] + ' ' + str(k + 1), listener=lis if lis and inwin(lis, f0, f1) else None,
                      set_id=seg_set(f0), stunt=row['id'] in ('L01', 'L02c', 'L03b', 'L04', 'L04c', 'L05c', 'L06', 'L08b', 'L09a', 'L09b', 'L09c'),
                      fixed=opt.get('fixed'))
    cov = shots.cov
    V.camera_fx(scene, cov, END, panic=('L02c', 'L03b', 'L03c', 'L04b', 'L04c', 'L05c', 'L08b', 'L09a'), extra_shakes=[(fly0, .05)], footfalls=perf.footfalls)
    V.loop_to_opening(scene, cov, {n: cast[n] for n in mains}, END, keep_objects=[spin])
    V.IMPACTS[:] = [B[k] for k in ('IMPACT_GROW', 'IMPACT_WALL', 'IMPACT_UPPERCUT', 'IMPACT_FRIDGE', 'COLLAR_SNAP', 'IMPACT_REGROW') if k in B]
    rep = V.place_extras(scene, cov.shots, cast, {n: cast[n] for n in EXTRAS}, SETS, H, END, None)
    V.hitstop(cast, [fly0, B['IMPACT_WALL'], upper, thr, snap], 3)  # round 3: big hits freeze 3 frames
    V.squash(cast, perf)
    V.action_fx(scene, coll('EP36 action FX'), cast, perf, END, heavy=('Hulk',))
    V.fx_finalize(scene, cov, cast, END)
    V.hud(scene, coll('EP36 stakes HUD'), cov.shots, HUD, B, END, hold=45, plate=False)  # stakes card ~2.5 s per change (Kendal)
    # 2026-12-13: ECU push-ins zoom the lens (e.g. 35->41 mm) but V.hud sizes the label for one lens value, so at the shot's first
    # frame the label was ~14% too small (look: stakes cap height f178/f598). Episode-side fix: key the label (+ outline) scale and
    # height so its on-screen size stays what V.hud intended (ref lens recovered from its placement: y = .35 * (.35*36/lens)).
    for i, sh in enumerate(cov.shots):
        lab = bpy.data.objects.get('STAKES_LABEL_%03d' % i)
        if not lab: continue
        cam = lab.parent; lc = [fc for fc in A.fcurves(cam.data) if fc.data_path == 'lens']
        if not lc: continue
        ref = .35 * 36 / (lab.location.y / .35)
        lens = [lc[0].evaluate(f) for f in range(sh['f0'], sh['f1'] + 1)]
        if max(lens) - min(lens) < .2: continue
        objs = [lab] + [o for o in (bpy.data.objects.get(lab.get('qa_outline', '')),) if o]
        base = {o.name: (o.location.copy(), o.scale.copy()) for o in objs}
        for f, L in zip(range(sh['f0'], sh['f1'] + 1), lens):
            k = ref / L
            for o in objs:
                loc, sc0 = base[o.name]
                A.key(o, 'scale', f, (sc0.x * k, sc0.y * k, sc0.z * k), 'LINEAR')
                A.key(o, 'location', f, (loc.x * k, loc.y * k, loc.z), 'LINEAR')
        print('HUD lens-comp', lab.name, 'ref %.1f lens %.1f-%.1f' % (ref, min(lens), max(lens)))
    faces = A.Faces({n: cast[n] for n in mains + list(EXTRAS)}, END)
    mood = {'L01': 5, 'L02c': 5, 'L03b': 5, 'L03c': 5, 'L04b': 5, 'L04c': 5, 'L05c': 5, 'L08b': 5, 'L09a': 5, 'L09b': 5}
    faces.expr('Hulk', 1, END, eyes=6, mouth=3); faces.expr('Officer', 1, END, eyes=6, mouth=0)
    for row in P['lines']:
        who = WHO.get(row['speaker'], row['speaker'])
        if who == 'Chris' and any(x <= row['f0'] < y for x, y in windows['Hulk']): who = 'Hulk'
        e = mood.get(row['id'], 0)
        for n in ('KC', 'Mir', 'Michael', 'Wayne'): faces.expr(n, row['f0'], nxt(row['id']), eyes=e, mouth=5 if e == 5 else 0)
        faces.expr(who, row['f0'], row['f1'], eyes=6 if who in ('Hulk', 'Officer', 'Chris') else e)
        faces.lipsync(who, str(AUD / row['file']), row['start'])
    V.react_faces(faces, segs, mains, skip=('Gary', 'SantaFig', 'Golem', 'Hulk', 'Officer'))
    V.danger_faces(faces, segs, mains, skip=('Gary', 'SantaFig', 'Golem', 'Hulk', 'Officer'), panic=PANIC_WIN)
    faces.finalize()
    V.pop_light(scene, [(AX, 4.1, -4.5), (BXX, 4.1, -4.5), (CX, 4.1, -4.5)])  # round 3: rims + harder key, stays bright
    scene_audio(scene, P, AUD, 'EP36')
    from kc.sets_ep08 import smooth_materials
    smooth_materials()
    # 2026-12-12 Kendal "enhance those backgrounds x300": env pass added LAST (after cameras/extras/faces/lights), like env_ep34/35
    from kc import env_ep36
    env_ep36.build(scene, cov.shots, END, str(REPORT / 'env_guard.txt'))
    for name, frame in B.items(): scene.timeline_markers.new(name, frame=frame)
    meta = dict(spectacle_objects=['Hulk_Root', 'Star burst spin'], exception_windows=[],
                sets=[dict(id=k, kind=v['kind']) for k, v in SETS.items()], vehicles=[], buildings=[])
    scene['qa_v21'] = json.dumps(meta)
    scene['episode'] = 'EP36'; scene['shots'] = json.dumps(cov.shots)
    from kc import camsmooth_ep36; camsmooth_ep36.apply(scene)  # 2026-12-12: final camera smoothing (as EP34); last camera step
    scene.frame_set(1); scene.camera = bpy.data.objects[cov.shots[0]['camera']]
    bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'ep36.blend'))
    (REPORT / 'build.log').write_text(f'Built {END - 1} frames, {len(cov.shots)} shots; extras gaps {rep}', encoding='utf-8')


if __name__ == '__main__':
    try: main()
    except Exception:
        (REPORT / 'build.log').write_text(traceback.format_exc(), encoding='utf-8'); raise
