"""EP34 environment upgrade (Kendal 2026-12-12: "i love everything about that video we can enhance those backgrounds x300 ... for the other videos").

Same contract as kc/env_ep35.py (EP35's approved pass): called ONCE from ep34.main() after cameras, extras, faces, HUD, lights and
materials are final; nothing here touches an actor, camera or keyframe. Every piece goes through guard() (copied unchanged from
env_ep35): removed if it is on an actor path, on a camera->actor sightline, at/inside a lens or filling > 15 % of a frame; kept pieces
within reach of an actor are marked solid for check_clipping. Report: renders/EP34/env_guard.txt.

roof   : parapet snow caps + icicles + bulb garlands, snow drifts/glints/seams, pipes, mushroom vents, antenna beacon, solar rack,
         chimney light spiral + wreath, light-sculpture reindeer, presents, a ring of lit neighbour buildings on every side,
         ferris wheel, church, mountains, distant snowfall.
lounge : ceiling with beams + pendant lamps, hanging paper snowflakes, fireplace with fire/stockings/garland/candles, painted night
         street in the window + curtains/valance/radiator, wall garlands, presents, kitchenette, vending machine, posters, clock,
         board games, side tables, pillows/blanket, door + exit sign + wreath, rug border.
quad   : Miller Hall wreaths/sill snow/icicles/dormers/chimneys/entry columns/door swag, lit hedges, big decorated tree + presents,
         snowmen, reindeer, WINTER FEST light arch, lamp banners, over-path string lights, bulb-wrapped trees, glints/sled tracks,
         a south campus backdrop (road, snowy cars, library + clock tower, chapel, gate, lit pines, road lamps), snowfall, mountains."""
import colorsys, json, math, random
from pathlib import Path
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
from . import rig, vivid as VV
from .util import coll, mat, emit_mat
from .sets_ep06 import label
from .v21_show_v5 import tag, FRONT

RX, LX, QX = 0., 40., 80.   # roof, lounge, quad (ep34.py)
ITEMS = []
_cur = dict(set=None, role='dressing', pid=None, kind='prop', coll=None)
LEFT_FACING = (math.pi / 2, 0, math.pi / 2)    # text on a -X wall, reading toward +X
RIGHT_FACING = (math.pi / 2, 0, -math.pi / 2)  # text on a +X wall, reading toward -X


# ------------------------------------------------------------------ materials
_MC = {}
def M(hexcol, rough=.55, metal=0., glow=0.):
    key = (hexcol.upper(), round(rough, 2), round(metal, 2), round(glow, 2))
    if key not in _MC:
        c = rig.srgb(hexcol)
        _MC[key] = mat('ENV %s r%.2f m%.2f g%.2f' % key, c, rough=rough, metal=metal, emission=c if glow else None, strength=glow)
    return _MC[key]


def E(hexcol, s):
    return emit_mat('ENV glow %s %.1f' % (hexcol.upper(), s), rig.srgb(hexcol), s)


def jit(hexcol, rnd, amt=.06):
    r, g, b = (int(hexcol[i:i + 2], 16) / 255 for i in (0, 2, 4))
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    h = (h + rnd.uniform(-amt, amt) * .4) % 1; s = min(1, max(0, s + rnd.uniform(-amt, amt))); v = min(1, max(0, v + rnd.uniform(-amt, amt)))
    return '%02X%02X%02X' % tuple(round(x * 255) for x in colorsys.hsv_to_rgb(h, s, v))


# ------------------------------------------------------------------ geometry (bevel baked into the mesh so pieces can be joined)
def grp(set_id, pid, role='dressing', kind='prop'):
    _cur.update(set=set_id, pid=pid, role=role, kind=kind)


def _obj(name, bm, loc, rot, m):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if m: me.materials.append(m)
    o = bpy.data.objects.new(name, me); _cur['coll'].objects.link(o)
    o.location = loc; o.rotation_euler = rot
    ITEMS.append(dict(obj=o, set=_cur['set'], role=_cur['role'], pid=_cur['pid'], kind=_cur['kind']))
    return o


def bx(name, size, loc, m, rot=(0, 0, 0), bev=.025):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if bev and min(size) > bev * 2.5:
        try: bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=bev, offset_type='OFFSET', segments=2, profile=.5, affect='EDGES')
        except Exception: pass
    return _obj('ENV ' + name, bm, loc, rot, m)


def cy(name, r, h, loc, m, axis='Z', verts=12, r2=None, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r if r2 is None else r2, depth=h)
    if axis == 'X': bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(math.pi / 2, 3, 'Y'))
    elif axis == 'Y': bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(math.pi / 2, 3, 'X'))
    if verts >= 10:
        for f in bm.faces: f.smooth = len(f.verts) == 4
    return _obj('ENV ' + name, bm, loc, rot, m)


def sp(name, r, loc, m, scale=(1, 1, 1), segs=10):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=max(6, segs // 2), radius=r)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    for f in bm.faces: f.smooth = True
    return _obj('ENV ' + name, bm, loc, (0, 0, 0), m)


def tx(name, text, loc, size, m, rot=FRONT):
    o = label(_cur['coll'], 'ENV ' + name, text, loc, size, m, rotation=rot)
    ITEMS.append(dict(obj=o, set=_cur['set'], role=_cur['role'], pid=_cur['pid'], kind=_cur['kind'])); return o


def plight(name, loc, watts, hexcol, radius=.15):
    ld = bpy.data.lights.new('ENV practical ' + name, 'POINT'); ld.energy = watts; ld.color = rig.srgb(hexcol)
    ld.shadow_soft_size = radius; ld.use_shadow = False
    o = bpy.data.objects.new('ENV practical ' + name, ld); _cur['coll'].objects.link(o); o.location = loc; return o


def take_vivid(kind='far'):
    """Register what the kc.vivid builders just made."""
    for o in VV.made():
        for x in [o, *o.children_recursive]:
            if x.type in ('MESH', 'FONT'):
                ITEMS.append(dict(obj=x, set=_cur['set'], role=_cur['role'], pid=_cur['pid'], kind=kind))


# ------------------------------------------------------------------ shared props
def crate(name, loc, s, rnd, base='C8A165'):
    w = M(jit(base, rnd), .7); d = M('8A6A3C', .7)
    bx(name, (s, s, s), loc, w, bev=.03)
    for dz in (-s * .32, s * .32): bx(name + ' slat', (s + .02, s + .02, .06), (loc[0], loc[1], loc[2] + dz), d, bev=0)


def plant_tall(name, x, y, rnd, pot='D35400'):
    cy(name + ' pot', .3, .55, (x, y, .275), M(jit(pot, rnd), .6), verts=14)
    cy(name + ' soil', .27, .04, (x, y, .54), M('4E342E', .9), verts=14)
    cy(name + ' trunk', .045, 1.0, (x, y, 1.0), M('6D4C41', .8), verts=8)
    for k, (dz, r) in enumerate(((1.25, .42), (1.65, .38), (2.0, .3))):
        sp(name + ' leaves', r, (x + rnd.uniform(-.08, .08), y + rnd.uniform(-.08, .08), dz), M(jit('2D9C4A', rnd, .08), .7), scale=(1, 1, .85), segs=10)


def books(name, x0, y, z, n, rnd, axis='X', depth=.22):
    cols = ('E63946', '2A9D8F', 'E9C46A', '264653', 'F4A261', '6A4C93', '1D3557', 'FF70A6')
    p = 0.
    for i in range(n):
        t = rnd.uniform(.05, .09); h = rnd.uniform(.22, .32)
        loc = (x0 + p + t / 2, y, z + h / 2) if axis == 'X' else (x0, y + p + t / 2, z + h / 2)
        size = (t, depth, h) if axis == 'X' else (depth, t, h)
        bx(name, size, loc, M(jit(cols[rnd.randrange(len(cols))], rnd), .6), bev=.008); p += t + .008
    return p


def framed(name, center, w, h, frame_hex, inner_hex, face='Y', depth=.05):
    """Picture frame flush on a wall. face='Y' = back wall (normal -Y); 'XL' left wall (normal +X); 'XR' right wall (normal -X)."""
    x, y, z = center
    if face == 'Y':
        bx(name, (w, depth, h), (x, y, z), M(frame_hex, .4, .3), bev=.012); bx(name + ' art', (w - .12, .02, h - .12), (x, y - depth / 2 - .005, z), M(inner_hex, .6), bev=0)
    else:
        s = 1 if face == 'XL' else -1
        bx(name, (depth, w, h), (x, y, z), M(frame_hex, .4, .3), bev=.012); bx(name + ' art', (.02, w - .12, h - .12), (x + s * (depth / 2 + .005), y, z), M(inner_hex, .6), bev=0)


def wall_gradient(specs, bottom=.80, top=1.07):
    """Subtle floor-to-ceiling value gradient on existing wall paints (world Z), so walls are not flat slabs."""
    for name, H in specs:
        m = bpy.data.materials.get(name)
        if not m or not m.use_nodes: continue
        nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
        if not b or b.inputs['Base Color'].is_linked: continue
        c = list(b.inputs['Base Color'].default_value)
        geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); mul = nt.nodes.new('ShaderNodeMath')
        mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 1 / H; mul.use_clamp = True
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color = (c[0] * bottom, c[1] * bottom, c[2] * bottom, 1)
        ramp.color_ramp.elements[1].color = (min(1, c[0] * top), min(1, c[1] * top), min(1, c[2] * top), 1)
        nt.links.new(geo.outputs['Position'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mul.inputs[0])
        nt.links.new(mul.outputs[0], ramp.inputs[0]); nt.links.new(ramp.outputs[0], b.inputs['Base Color'])



# ------------------------------------------------------------------ EP34 builders (Kendal 2026-12-12: "enhance those backgrounds x300")
BULBS = ('FF3B3B', 'FFD23F', '3BE37A', '3BA7FF', 'FF7AE0', 'FFFFFF')


def bulb_line(name, p0, p1, n, rnd, r=.045, s=6., sag=0.):
    for k in range(n):
        t = k / max(1, n - 1)
        x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t
        z = p0[2] + (p1[2] - p0[2]) * t - sag * 4 * t * (1 - t)
        sp(name, r, (x, y, z), E(BULBS[(k + rnd.randrange(2)) % len(BULBS)], s), segs=6)


def icicles(name, x0, x1, y, z, n, rnd, axis='X', m=None):
    m = m or M('DDF3FF', .15, 0., .6)
    for k in range(n):
        u = x0 + (x1 - x0) * (k + rnd.uniform(.2, .8)) / n; h = rnd.uniform(.12, .42)
        loc = (u, y, z - h / 2) if axis == 'X' else (y, u, z - h / 2)
        cy(name, rnd.uniform(.025, .05), h, loc, m, verts=6, r2=.003)


def snow_cap(name, size, loc, rnd, lumps=0):
    w = M('F4FAFF', .9)
    bx(name, size, loc, w, bev=min(.05, min(size) / 3))
    for k in range(lumps):
        sp(name + ' lump', rnd.uniform(.12, .25), (loc[0] + rnd.uniform(-size[0] / 2, size[0] / 2) * .9, loc[1] + rnd.uniform(-size[1] / 2, size[1] / 2) * .9, loc[2] + size[2] / 2),
           w, scale=(1.4, 1.2, .45), segs=8)


def window_grid(name, x0, x1, y, zs, w, h, face, rnd, lit=('FFC965', 'FFB04A', 'FFE6A8', '9FD6FF'), dark='26324F', p_lit=.75):
    """Lit/dark windows on a facade. face: +1 = facing +Y (windows at y+.03), -1 = facing -Y, 'X+'/'X-' for X faces (x0..x1 run along Y)."""
    n = max(1, int(abs(x1 - x0) // (w * 1.9)))
    for i in range(n):
        u = x0 + (x1 - x0) * (i + .5) / n
        for z in zs:
            m = E(lit[rnd.randrange(len(lit))], rnd.uniform(1.6, 3.2)) if rnd.random() < p_lit else M(dark, .3)
            if face in (1, -1): bx(name, (w, .04, h), (u, y + .03 * face, z), m, bev=0)
            else: bx(name, (.04, w, h), (y + (.03 if face == 'X+' else -.03), u, z), m, bev=0)


def building(name, x, y, w, d, h, z0, wall, rnd, faces=(-1,), roof_kit=True, lights=True):
    """Mid-rise neighbour: walls, cornice, snow cap, lit windows on the given faces, rooftop kit, roofline bulbs."""
    top = z0 + h
    bx(name, (w, d, h), (x, y, z0 + h / 2), M(jit(wall, rnd), .75), bev=.06)
    bx(name + ' cornice', (w + .3, d + .3, .3), (x, y, top + .05), M('E9E1D3', .6), bev=.05)
    snow_cap(name + ' snow', (w + .2, d + .2, .16), (x, y, top + .25), rnd, lumps=int(w))
    for f in faces:
        if f in (1, -1): window_grid(name + ' win', x - w / 2 + .6, x + w / 2 - .6, y + f * d / 2, [top - 1.4 - 2.2 * k for k in range(int(h / 2.2))], .9, 1.1, f, rnd)
        else: window_grid(name + ' win', y - d / 2 + .6, y + d / 2 - .6, x + (w / 2 if f == 'X+' else -w / 2), [top - 1.4 - 2.2 * k for k in range(int(h / 2.2))], .9, 1.1, f, rnd)
    if roof_kit:
        k = rnd.randrange(3)
        if k == 0:
            cy(name + ' tank', .9, 1.8, (x + w * .2, y, top + 1.6), M('9C6B43', .8), verts=12); cy(name + ' tank roof', 1.0, .7, (x + w * .2, y, top + 2.85), M('C8323F', .6), verts=12, r2=.05)
            for dx in (-.55, .55): bx(name + ' tank leg', (.1, .1, .8), (x + w * .2 + dx, y, top + .6), M('5B6472', .5, .4), bev=0)
        elif k == 1:
            bx(name + ' ac', (1.4, 1.0, .9), (x - w * .2, y, top + .65), M('9AA7B8', .5, .3)); cy(name + ' ac fan', .32, .05, (x - w * .2, y, top + 1.12), M('2B2F36', .5), verts=12)
        else:
            bx(name + ' chimney', (.7, .7, 1.6), (x + w * .3, y, top + 1.0), M(jit('B4533C', rnd), .8)); snow_cap(name + ' chimney snow', (.8, .8, .12), (x + w * .3, y, top + 1.86), rnd)
    if lights:
        f = faces[0]
        if f in (1, -1): bulb_line(name + ' bulbs', (x - w / 2, y + f * (d / 2 + .1), top - .15), (x + w / 2, y + f * (d / 2 + .1), top - .15), int(w * 2.2), rnd, sag=.15)


def reindeer(name, x, y, z, yaw, s, glow='FFE9B0'):
    """Chunky light-sculpture reindeer (Christmas yard decor)."""
    m = E(glow, 2.2); ca, sa = math.cos(yaw), math.sin(yaw)
    P = lambda dx, dy, dz: (x + (dx * ca - dy * sa) * s, y + (dx * sa + dy * ca) * s, z + dz * s)
    R = (0, 0, yaw)
    bx(name + ' body', (.9 * s, .32 * s, .32 * s), P(0, 0, .75), m, rot=R, bev=.02)
    bx(name + ' neck', (.16 * s, .16 * s, .45 * s), P(.45, 0, 1.05), m, rot=(0, .5, yaw), bev=.01)
    bx(name + ' head', (.3 * s, .18 * s, .18 * s), P(.62, 0, 1.3), m, rot=R, bev=.01)
    for dx in (-.35, .35):
        for dy in (-.1, .1): bx(name + ' leg', (.07 * s, .07 * s, .6 * s), P(dx, dy, .3), m, rot=R, bev=0)
    for dy in (-.07, .07): cy(name + ' antler', .02 * s, .35 * s, P(.58, dy, 1.55), m, verts=6, rot=(dy * 4, 0, yaw))
    sp(name + ' nose', .05 * s, P(.78, 0, 1.3), E('FF2A2A', 6), segs=6)


def snowman(name, x, y, rnd, s=1.):
    w = M('F7FBFF', .85)
    for r, z in ((.5, .45), (.36, 1.15), (.25, 1.66)): sp(name, r * s, (x, y, z * s), w, segs=12)
    for dz in (1.05, 1.2, 1.35): sp(name + ' button', .04 * s, (x, y - .34 * s, dz * s), M('1B1B1B', .4), segs=6)
    for dx in (-.08, .08): sp(name + ' eye', .03 * s, (x + dx * s, y - .23 * s, 1.72 * s), M('1B1B1B', .4), segs=6)
    cy(name + ' nose', .035 * s, .2 * s, (x, y - .32 * s, 1.66 * s), M('FF7A00', .5), axis='Y', verts=6, r2=.003)
    cy(name + ' hat brim', .26 * s, .04 * s, (x, y, 1.88 * s), M('1B1B1B', .4), verts=14); cy(name + ' hat', .17 * s, .32 * s, (x, y, 2.06 * s), M('1B1B1B', .4), verts=14)
    cy(name + ' hat band', .175 * s, .06 * s, (x, y, 1.95 * s), M('C8323F', .5), verts=14)
    bx(name + ' scarf', (.5 * s, .5 * s, .1 * s), (x, y, 1.45 * s), M(jit('E63946', rnd), .7), bev=.02)
    for sx in (-1, 1): cy(name + ' arm', .02 * s, .6 * s, (x + sx * .48 * s, y, 1.3 * s), M('6D4C41', .8), verts=6, rot=(0, sx * 1.0, 0))


def present(name, x, y, z, s, rnd):
    col = ('E63946', '2A9D8F', 'FFD23F', '3A86FF', 'FF70A6', '8338EC')[rnd.randrange(6)]
    rib = ('FFD23F', 'FFFFFF', 'E63946')[rnd.randrange(3)]
    h = s * rnd.uniform(.7, 1.1)
    bx(name, (s, s, h), (x, y, z + h / 2), M(jit(col, rnd), .5), bev=.01)
    bx(name + ' ribbon', (s + .01, .05, h + .01), (x, y, z + h / 2), M(rib, .4), bev=0); bx(name + ' ribbon', (.05, s + .01, h + .01), (x, y, z + h / 2), M(rib, .4), bev=0)
    sp(name + ' bow', s * .14, (x, y, z + h + .02), M(rib, .4), scale=(1.4, 1, .6), segs=8)


def wreath(name, loc, r, face='-Y'):
    rot = (math.pi / 2, 0, 0) if face in ('-Y', '+Y') else (math.pi / 2, 0, math.pi / 2)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=16, radius1=r, radius2=r, depth=r * .35)
    _obj('ENV ' + name, bm, loc, rot, M('1E7B45', .8))
    off = {'-Y': (0, -.04, 0), '+Y': (0, .04, 0), '-X': (-.04, 0, 0), '+X': (.04, 0, 0)}[face]
    for k in range(6):
        a = k / 6 * math.tau; ux, uz = math.cos(a) * r, math.sin(a) * r
        p = (loc[0] + (ux if face in ('-Y', '+Y') else 0) + off[0], loc[1] + (0 if face in ('-Y', '+Y') else ux) + off[1], loc[2] + uz)
        sp(name + ' berry', r * .13, p, E(('FF2A2A', 'FFD23F')[k % 2], 3), segs=6)
    sp(name + ' bow', r * .28, (loc[0] + off[0] * 1.5, loc[1] + off[1] * 1.5, loc[2] - r), M('D62828', .4), scale=(1.5, .6, .8), segs=8)


def lit_tree(name, x, y, z, s, rnd, star=True):
    """Big decorated Christmas tree: three stacked cones, ornaments, bulb spiral, star."""
    g = M(jit('1E8E4E', rnd), .8)
    cy(name + ' trunk', .18 * s, .6 * s, (x, y, z + .3 * s), M('6D4C41', .8), verts=10)
    for r, z0, h in ((1.15, .5, 1.3), (.9, 1.25, 1.15), (.62, 1.95, 1.0)):
        cy(name, r * s, h * s, (x, y, z + (z0 + h / 2) * s), g, verts=14, r2=.05 * s)
    for k in range(int(46 * s)):
        t = k / (46 * s); zz = .55 + 2.35 * t; rr = (1.1 - .95 * t) * s
        a = t * 6.5 * math.tau
        sp(name + ' bulb', .055 * s, (x + rr * math.cos(a), y + rr * math.sin(a), z + zz * s), E(BULBS[k % len(BULBS)], 7), segs=6)
    for k in range(int(18 * s)):
        t = rnd.uniform(.05, .9); rr = (1.12 - .95 * t) * s; a = rnd.uniform(0, math.tau)
        sp(name + ' ornament', .09 * s, (x + rr * math.cos(a), y + rr * math.sin(a), z + (.6 + 2.3 * t) * s), M(jit(('E63946', 'FFD23F', '3A86FF', 'F4F1DE')[k % 4], rnd), .2, .6), segs=8)
    if star: sp(name + ' star', .22 * s, (x, y, z + 3.05 * s), E('FFD23F', 9), scale=(1, .4, 1), segs=8)


def far_snow(name, cx, cy_, r0, r1, z0, z1, n, rnd, arc=(0, math.tau)):
    m = E('FFFFFF', 2.5)
    for k in range(n):
        a = rnd.uniform(*arc); r = rnd.uniform(r0, r1)
        sp(name, rnd.uniform(.05, .12), (cx + r * math.cos(a), cy_ + r * math.sin(a), rnd.uniform(z0, z1)), m, segs=4)


def mountains(name, cx, y, z, width, n, rnd, cols=('2B3F78', '3A5596', '4E6AAE')):
    for layer, col in enumerate(cols):
        for k in range(n):
            x = cx - width / 2 + width * (k + rnd.uniform(0, 1)) / n
            h = rnd.uniform(18, 34) * (1 - .18 * layer)
            cy(name, rnd.uniform(14, 24), h, (x, y - layer * 18, z + h / 2), M(col, .95), verts=5, r2=rnd.uniform(.4, 2.5))
            sp(name + ' snowcap', rnd.uniform(3.5, 6), (x, y - layer * 18, z + h * .93), M('E8F1FF', .9), scale=(1, 1, .45), segs=8)


# ------------------------------------------------------------------ roof
def roof(rnd):
    _cur['coll'] = c = coll('EP34 ENV roof'); S = 'roof'
    # parapet snow caps, icicles and bulb garlands (front/back long parapets, both side parapets)
    grp(S, 'parapet-snow', 'wall_detail')
    for y in (-9.5, 9.5): snow_cap('Parapet snow', (21.6, .5, .12), (RX, y, 1.03), rnd, lumps=14)
    for x in (-10.8, 10.8): snow_cap('Side parapet snow', (.5, 18.6, .12), (RX + x, 0, .96), rnd, lumps=12)
    grp(S, 'icicles', 'wall_detail')
    icicles('Icicle', RX - 10.8, RX + 10.8, -9.73, .9, 70, rnd); icicles('Icicle', RX - 10.8, RX + 10.8, 9.73, .9, 70, rnd)
    icicles('Icicle', -9.3, 9.3, RX - 11.03, .9, 50, rnd, axis='Y'); icicles('Icicle', -9.3, 9.3, RX + 11.03, .9, 50, rnd, axis='Y')
    grp(S, 'garland-bulbs', 'wall_detail')
    for x in (-10.8, 10.8):
        cy('Side garland', .07, 18.6, (RX + x, 0, 1.12), M('1E7B45', .8), axis='Y', verts=8)
        bulb_line('Side bulb', (RX + x, -9.2, 1.18), (RX + x, 9.2, 1.18), 40, rnd)
    # deck: snow drifts along the parapet feet, glints, panel seams (flat decals)
    grp(S, 'snow-drifts-2')
    for k in range(26):
        side = k % 4; u = rnd.uniform(-9.5, 9.5)
        p = [(RX + u, -9.0), (RX + u, 9.0), (RX - 10.3, u * .9), (RX + 10.3, u * .9)][side]
        sp('Drift', rnd.uniform(.35, .7), (p[0], p[1], .02), M('F4FAFF', .9), scale=(1.8, 1.0, .35), segs=10)
    grp(S, 'deck-seams', kind='decal')
    for k in range(9): bx('Deck seam', (21.4, .04, .006), (RX, -8 + k * 2, .002), M('A9C1E6', .9), bev=0)
    for k in range(70): sp('Snow glint', .025, (RX + rnd.uniform(-10, 10), rnd.uniform(-9, 9), .01), E('FFFFFF', 4), segs=4)
    # rooftop equipment along the back parapet and corners
    grp(S, 'pipes')
    pm = M('7F8C9D', .45, .5)
    cy('Roof pipe', .09, 13, (RX + 1.5, 8.95, .3), pm, axis='X', verts=10)
    for x in (-5, -1, 3, 7.5): bx('Pipe bracket', (.12, .3, .3), (RX + x, 8.95, .15), M('4E5561', .5, .4), bev=0)
    cy('Pipe riser', .09, 1.6, (RX + 8.0, 8.95, 1.0), pm, verts=10); sp('Pipe elbow', .1, (RX + 8.0, 8.95, .3), pm, segs=8)
    cy('Pipe valve wheel', .16, .04, (RX + 8.0, 8.8, 1.2), M('D62828', .4), axis='Y', verts=12)
    grp(S, 'mushroom-vents')
    for x, y in ((9.6, 2.5), (-2.5, 8.7), (5.5, -8.7)):
        cy('Mush vent', .14, .7, (RX + x, y, .35), pm, verts=10); sp('Mush vent cap', .26, (RX + x, y, .74), pm, scale=(1, 1, .45), segs=10)
        sp('Mush vent snow', .24, (RX + x, y, .84), M('F4FAFF', .9), scale=(1, 1, .3), segs=8)
    grp(S, 'antenna')
    cy('Antenna mast', .05, 5.0, (RX + 10.0, 8.8, 3.4), M('B8C2CF', .4, .6), verts=8)
    for z in (2.2, 3.4, 4.6): cy('Antenna rung', .02, .9, (RX + 10.0, 8.8, z), M('B8C2CF', .4, .6), axis='X', verts=6)
    sp('Antenna beacon', .1, (RX + 10.0, 8.8, 5.95), E('FF2A2A', 12), segs=8); plight('antenna red', (RX + 10.0, 8.6, 5.9), 25, 'FF3030', .1)
    grp(S, 'solar-rack')
    for k in range(4):
        x = RX - 2.2 + k * 1.25
        bx('Solar panel', (1.1, .8, .05), (x, 8.55, .75), M('1F3B73', .15, .4), rot=(.55, 0, 0), bev=.01)
        bx('Solar frame', (.06, .06, .7), (x, 8.85, .4), M('B8C2CF', .4, .6), bev=0)
        snow_cap('Solar snow', (1.0, .3, .05), (x, 8.75, .98), rnd)
    grp(S, 'chimney-lights')
    for k in range(34):
        t = k / 34; a = t * 4 * math.tau
        sp('Chimney bulb', .05, (RX + 3.5 + .64 * math.cos(a), 6.4 + .64 * math.sin(a), .25 + 2.2 * t), E(BULBS[k % 6], 7), segs=6)
    wreath('Chimney wreath', (RX + 3.5, 5.77, 1.75), .3)
    grp(S, 'reindeer-sculptures')
    reindeer('Reindeer', RX - 9.4, 3.0, 0, -math.pi / 2, .9); reindeer('Reindeer', RX - 9.4, 1.4, 0, -math.pi / 2, .8)
    reindeer('Reindeer', RX + 9.2, -5.6, 0, math.pi * .9, .85)
    grp(S, 'roof-presents')
    for k in range(5): present('Roof present', RX + 6.8 + rnd.uniform(-.6, .6), -7.9 + rnd.uniform(-.3, .5), .0, rnd.uniform(.25, .4), rnd)
    # neighbours all around (roofs near deck height), so no camera looks at empty sky/snow
    grp(S, 'neighbour-roofs', 'wall_detail', 'far')
    for i, x in enumerate(range(-30, 31, 10)):
        building('Front block', RX + x + rnd.uniform(-1, 1), -22 - (i % 2) * 5, 8.5, 6, rnd.uniform(8, 13), -10, ('A9483A', '6F4A8E', 'C9B79C', '2F6F8F')[i % 4], rnd, faces=(1,))
    for sx in (-1, 1):
        for k, y in enumerate((-12, -3, 6, 15)):
            building('Side block', RX + sx * (22 + (k % 2) * 4), y, 7, 8, rnd.uniform(8, 12.5), -10, ('8E3B2E', 'D08C60', '5B6C8F', '9E6B8F')[(k + sx) % 4], rnd, faces=('X-' if sx > 0 else 'X+',))
    grp(S, 'far-landmarks', 'wall_detail', 'far')
    # lit ferris wheel + church steeple + mountains on the horizon
    fx, fy, fz = RX - 48, 95, 4
    for k in range(48):
        a = k / 48 * math.tau; sp('Wheel bulb', .35, (fx + 14 * math.cos(a), fy, fz + 14 + 14 * math.sin(a)), E(BULBS[k % 6], 6), segs=6)
    for k in range(12):
        a = k / 12 * math.tau; cy('Wheel spoke', .12, 14, (fx + 7 * math.cos(a), fy, fz + 14 + 7 * math.sin(a)), E('FFE9B0', 1.5), axis='X', verts=6, rot=(0, -a, 0))
        bx('Wheel cabin', (1.4, 1.2, 1.4), (fx + 14 * math.cos(a), fy - .8, fz + 12.8 + 14 * math.sin(a)), M(BULBS[k % 6], .5))
    for dx in (-5, 5): cy('Wheel leg', .35, 30, (fx + dx * .6, fy + .5, fz + 6.5), M('C9D3E0', .5, .5), verts=8, rot=(0, dx * .03, 0))
    bx('Church nave', (10, 18, 9), (RX + 42, 70, -1), M('D9CBB3', .8)); cy('Church steeple', 3.2, 14, (RX + 42, 62, 13), M('2A9D8F', .6), verts=4, r2=.1)
    bx('Church tower', (5, 5, 12), (RX + 42, 62, 0), M('D9CBB3', .8))
    for z in (2, 5.5): bx('Church glass', (2.2, .1, 2.6), (RX + 42, 59.4, z), E('7BC8FF', 2.5), bev=0)
    sp('Church bell glow', .6, (RX + 42, 59.6, 8.5), E('FFD27F', 5), segs=8)
    mountains('Mountain', RX, 170, -12, 320, 9, rnd)
    far_snow('Far flake', RX, 0, 16, 55, -6, 18, 700, rnd)
    take_vivid('far')


# ------------------------------------------------------------------ lounge
def lounge(rnd):
    _cur['coll'] = c = coll('EP34 ENV lounge'); S = 'lounge'
    grp(S, 'ceiling', 'wall_detail', 'struct')
    bx('Lounge ceiling', (14.2, 16.2, .16), (LX, -2, 4.28), M('2B5F75', .8), bev=0)  # deep teal (cream washed out the lounge shots: look check)
    grp(S, 'ceiling-beams', 'wall_detail')
    for k in range(5): bx('Ceiling beam', (14, .3, .26), (LX, -8.6 + k * 3.1, 4.07), M('7A4A2A', .7), bev=.02)
    grp(S, 'pendants', 'wall_detail')
    for x, y in ((-4.6, 1.4), (1.2, -1.0), (4.6, -5.5)):
        cy('Pendant cord', .012, .9, (LX + x, y, 3.75), M('222222', .5), verts=6)
        cy('Pendant shade', .32, .32, (LX + x, y, 3.2), M('E8B84A', .4, .3), verts=16, r2=.12)
        sp('Pendant bulb', .1, (LX + x, y, 3.06), E('FFE3A3', 10), segs=8); plight('pendant %d' % x, (LX + x, y, 2.9), 60, 'FFD9A0', .2)
    grp(S, 'snowflakes-hanging', 'wall_detail')
    for k in range(14):
        x = LX + rnd.uniform(-6.3, 6.3); y = rnd.uniform(-9, 3.5); z = rnd.uniform(3.35, 3.8)
        cy('Paper flake string', .005, 4.2 - z, (x, y, (4.2 + z) / 2), M('DDDDDD', .5), verts=4)
        for a in range(3): bx('Paper flake', (.36, .02, .06), (x, y, z), M('FFFFFF', .6, 0, .3), rot=(0, a * math.pi / 3, rnd.uniform(0, 3)), bev=0)
    # fireplace on the left wall (y -6.5), stockings, garland, mantel decor
    grp(S, 'fireplace', 'wall_detail')
    fx = LX - 6.85; fy = -6.5; brick = M('A9483A', .85)
    bx('Fireplace surround', (.5, 2.4, 1.5), (fx + .2, fy, .75), brick, bev=.04)
    bx('Fireplace mantel', (.75, 2.8, .14), (fx + .32, fy, 1.57), M('5A3A22', .6), bev=.03)
    bx('Firebox', (.12, 1.3, .85), (fx + .46, fy, .55), M('1A1210', .9), bev=0)
    for dy in (-.3, 0, .3): cy('Log', .08, .9, (fx + .55, fy + dy * .2, .2 + abs(dy) * .1), M('6D4C41', .8), axis='Y', verts=8, rot=(dy, 0, 0))
    for k, (dy, h) in enumerate(((-.3, .5), (0, .7), (.3, .45), (-.12, .38), (.15, .55))):
        cy('Flame', .12 - k * .01, h, (fx + .55, fy + dy, .3 + h / 2), E(('FF7A00', 'FFB000', 'FF4500', 'FFD23F', 'FF8C1A')[k], 8), verts=7, r2=.01)
    plight('fireplace', (fx + 1.0, fy, .7), 120, 'FF8A2A', .3)
    bx('Chimney breast', (.35, 1.9, 2.6), (fx + .12, fy, 2.95), M('B4533C', .85), bev=.03)
    framed('Mantel picture', (fx + .32, fy, 2.55), 1.1, .8, 'C9A227', '3A86FF', face='XL')
    for k, col in enumerate(('E63946', '2A9D8F', 'FFD23F', '3A86FF')):
        y = fy - 1.05 + k * .7
        bx('Stocking', (.08, .22, .45), (fx + .72, y, 1.25), M(col, .6), bev=.01); bx('Stocking foot', (.08, .3, .14), (fx + .72, y + .06, 1.07), M(col, .6), bev=.01)
        bx('Stocking cuff', (.09, .25, .1), (fx + .72, y, 1.47), M('FFFFFF', .7), bev=.01)
    cy('Mantel garland', .08, 2.7, (fx + .55, fy, 1.7), M('1E7B45', .8), axis='Y', verts=8)
    bulb_line('Mantel bulb', (fx + .62, fy - 1.3, 1.72), (fx + .62, fy + 1.3, 1.72), 16, rnd)
    for dy in (-1.0, 1.0): cy('Candle', .05, .3, (fx + .3, fy + dy, 1.8), M('FFF8E7', .5), verts=8); sp('Candle flame', .03, (fx + .3, fy + dy, 1.99), E('FFB000', 10), segs=6)
    # window view: painted night street on the glass card + curtains, valance, sill snow, frost
    grp(S, 'window-view', 'wall_detail', 'decal')
    wx, wy = LX + 4, 3.885
    bx('View sky', (2.28, .006, 1.68), (wx, wy, 2.2), E('1F3C88', 1.2), bev=0)
    sp('View moon', .14, (wx - .7, wy - .01, 2.75), E('FFF6D8', 6), segs=10)
    for k in range(6):
        h = rnd.uniform(.35, .75); x = wx - 1.0 + k * .4
        bx('View house', (.36, .006, h), (x, wy - .01, 1.36 + h / 2), M(('6F4A8E', 'A9483A', '2F6F8F')[k % 3], .8), bev=0)
        bx('View roof snow', (.38, .006, .05), (x, wy - .012, 1.36 + h), M('F4FAFF', .9), bev=0)
        bx('View window', (.09, .006, .1), (x, wy - .014, 1.36 + h * .6), E('FFC965', 4), bev=0)
    bx('View snow ground', (2.28, .006, .14), (wx, wy - .012, 1.42), M('E8F1FF', .9), bev=0)
    for k in range(30): sp('View flake', .015, (wx + rnd.uniform(-1.1, 1.1), wy - .02, rnd.uniform(1.45, 3.0)), E('FFFFFF', 4), segs=4)
    grp(S, 'window-frame', 'wall_detail')
    bx('Window mullion v', (.06, .05, 1.7), (wx, wy - .03, 2.2), M('FFFFFF', .5), bev=0); bx('Window mullion h', (2.3, .05, .06), (wx, wy - .03, 2.2), M('FFFFFF', .5), bev=0)
    snow_cap('Sill snow', (2.4, .14, .06), (wx, 3.86, 1.33), rnd)
    bx('Window sill', (2.8, .22, .07), (wx, 3.9, 1.18), M('FFFFFF', .5), bev=.01)
    for sx in (-1, 1): bx('Curtain', (.5, .08, 2.6), (wx + sx * 1.55, 3.92, 2.05), M('9B1D20', .8), bev=.03)
    bx('Valance', (3.6, .12, .35), (wx, 3.92, 3.35), M('7A1518', .8), bev=.02)
    bx('Radiator', (1.6, .14, .55), (wx, 3.93, .5), M('E9EEF2', .4, .3), bev=.02)
    for k in range(9): bx('Radiator fin', (.05, .16, .5), (wx - .7 + k * .175, 3.92, .5), M('D5DCE3', .4, .3), bev=0)
    # garland + bulbs around the top of the side walls
    grp(S, 'wall-garland', 'wall_detail')
    for sx in (-1, 1):
        cy('Wall garland', .07, 15.6, (LX + sx * 6.84, -2, 3.85), M('1E7B45', .8), axis='Y', verts=8)
        bulb_line('Wall bulb', (LX + sx * 6.8, -9.6, 3.8), (LX + sx * 6.8, 5.6, 3.8), 38, rnd, sag=.0)
    # presents + ornaments around the tree (V.pine at LX+6, 2.6, s .8)
    grp(S, 'presents')
    for k in range(7):
        a = k / 7 * math.tau; present('Present', LX + 6.0 + .75 * math.cos(a), 2.6 + .6 * math.sin(a), 0, rnd.uniform(.22, .38), rnd)
    # kitchenette on the right wall (y -7)
    grp(S, 'kitchenette', 'wall_detail')
    kx = LX + 6.6; ky = -7.3
    bx('Counter cabinet', (.6, 2.6, .9), (kx, ky, .45), M('2F6F8F', .6), bev=.02); bx('Counter top', (.66, 2.7, .06), (kx - .02, ky, .93), M('E9E1D3', .3), bev=.01)
    for dy in (-.65, .65): bx('Cabinet door line', (.02, .02, .7), (kx - .31, ky + dy * .5, .45), M('1E4D63', .5), bev=0)
    bx('Upper cabinet', (.4, 2.6, .7), (kx + .1, ky, 2.35), M('2F6F8F', .6), bev=.02)
    bx('Microwave', (.45, .55, .32), (kx, ky - .8, 1.12), M('2B2F36', .4, .3), bev=.02); bx('Microwave glass', (.02, .32, .2), (kx - .23, ky - .85, 1.12), E('6FD0FF', .8), bev=0)
    bx('Coffee maker', (.3, .25, .4), (kx, ky + .1, 1.16), M('C8323F', .4), bev=.02)
    for k in range(4): cy('Mug', .05, .1, (kx - .12, ky + .5 + k * .16, 1.01), M(BULBS[k], .4), verts=10)
    cy('Cookie plate', .16, .02, (kx - .1, ky + 1.05, .97), M('FFFFFF', .3), verts=14)
    for k in range(5): cy('Cookie', .045, .015, (kx - .1 + .07 * math.cos(k), ky + 1.05 + .07 * math.sin(k), .99), M('C68642', .7), verts=8)
    bx('Fridge magnet sign', (.02, .9, .3), (kx + .28, ky, 1.65), M('FFD23F', .5), bev=0)
    # vending machine + arcade cabinet on the left wall
    grp(S, 'vending', 'wall_detail')
    bx('Vending machine', (.8, 1.0, 1.9), (LX - 6.45, 1.7, .95), M('D62828', .5), bev=.03)
    bx('Vending glass', (.02, .62, 1.2), (LX - 6.04, 1.6, 1.15), E('BFE9FF', 1.2), bev=0)
    for r in range(4):
        for q in range(3): bx('Vending snack', (.03, .14, .14), (LX - 6.06, 1.4 + q * .2, .75 + r * .28), M(BULBS[(r + q) % 6], .5), bev=0)
    # posters, clock, board games, side tables, pillows, door + exit sign, mistletoe
    grp(S, 'posters', 'wall_detail')
    framed('Poster winter fest', (LX + 6.86, 1.6 - 5.0, 2.5), .8, 1.1, 'FFFFFF', '3A86FF', face='XR')
    tx('Poster text', 'WINTER FEST', (LX + 6.82, -3.4, 2.55), .12, M('FFFFFF', .4), rot=RIGHT_FACING)
    framed('Poster finals', (LX - 6.86, -2.9, 2.6), .9, 1.1, 'FFFFFF', 'FF7A00', face='XL')
    tx('Poster finals text', 'FINALS SURVIVAL', (LX - 6.82, -2.9, 2.6), .1, M('FFFFFF', .4), rot=LEFT_FACING)
    grp(S, 'clock', 'wall_detail')
    cy('Wall clock', .32, .06, (LX + 1.4, 3.97, 3.25), M('FFFFFF', .4), axis='Y', verts=20); cy('Clock rim', .34, .04, (LX + 1.4, 3.99, 3.25), M('C9A227', .3, .6), axis='Y', verts=20)
    for a in (0, 1.6): bx('Clock hand', (.03, .02, .22), (LX + 1.4, 3.93, 3.3), M('1B1B1B', .4), rot=(0, a, 0), bev=0)
    grp(S, 'game-shelf', 'wall_detail')
    bx('Game shelf', (.35, 1.2, .05), (LX + 6.8, -3.0 + 0, 2.2), M('7A4A2A', .6), bev=0)
    for k in range(5): bx('Board game', (.3, .2, .45), (LX + 6.72, -3.45 + k * .22, 2.45), M(BULBS[k], .5), bev=.01)
    grp(S, 'side-tables')
    for x, y in ((LX - 3.2, 3.2), (LX - 6.1, -2.3)):
        bx('Side table', (.5, .5, .55), (x, y, .28), M('7A4A2A', .6), bev=.02)
        cy('Table lamp base', .08, .25, (x, y, .68), M('C9A227', .3, .5), verts=10); cy('Table lamp shade', .2, .25, (x, y, .92), E('FFE3A3', 1.4), verts=12, r2=.12)
        cy('Mug on table', .05, .1, (x + .14, y - .12, .6), M('FFFFFF', .4), verts=10)
    grp(S, 'pillows')
    for x, y, col in ((-5.3, 2.95, 'FFD23F'), (-3.9, 2.95, '2A9D8F'), (-6.15, -.1, 'E63946'), (-6.15, -1.5, 'FFFFFF')):
        bx('Pillow', (.38, .14, .34), (LX + x, y, .62), M(col, .8), rot=(0, .2, 0), bev=.05)
    bx('Throw blanket', (.7, .95, .04), (LX - 4.0, 2.9, .48), M('7B3F8C', .9), bev=.01)
    grp(S, 'door', 'wall_detail')
    bx('Door', (.08, 1.1, 2.2), (LX + 6.87, .7, 1.1), M('7A4A2A', .6), bev=.02); bx('Door frame', (.1, 1.3, .12), (LX + 6.86, .7, 2.26), M('FFFFFF', .5), bev=0)
    sp('Door knob', .05, (LX + 6.8, .3, 1.05), M('C9A227', .3, .7), segs=8)
    bx('Exit sign', (.06, .45, .18), (LX + 6.84, .7, 2.6), E('3BE37A', 3), bev=0)
    wreath('Door wreath', (LX + 6.8, .7, 1.75), .25, face='-X')
    grp(S, 'rug-border', kind='decal')
    for dx, dy, w, d in ((0, 1.25, 3.6, .12), (0, -1.25, 3.6, .12), (1.75, 0, .12, 2.6), (-1.75, 0, .12, 2.6)):
        bx('Rug border', (w, d, .006), (LX + dx, dy, .017), M('FFD23F', .8), bev=0)
    take_vivid('far')


# ------------------------------------------------------------------ quad
def quad(rnd):
    _cur['coll'] = c = coll('EP34 ENV quad'); S = 'quad'
    # Miller Hall facade: wreath per window, sill snow, icicles, door swag, columns, rooftop
    grp(S, 'hall-wreaths', 'wall_detail', 'far')
    for x in (-11, -7.5, -4, 4, 7.5, 11):
        for z in (2.2, 5.2, 8.2):
            wreath('Window wreath', (QX + x, 15.38, z), .32)
            snow_cap('Window sill snow', (1.8, .22, .08), (QX + x, 15.35, z - .82), rnd)
    grp(S, 'hall-icicles', 'wall_detail', 'far')
    icicles('Cornice icicle', QX - 14, QX + 14, 15.25, 11.9, 90, rnd)
    snow_cap('Cornice snow', (28.6, 1.4, .2), (QX, 15.9, 12.4), rnd, lumps=20)
    grp(S, 'hall-entry', 'wall_detail')
    for dx in (-1.9, 1.9):
        cy('Entry column', .2, 3.4, (QX + dx, 15.15, 1.7), M('F4EFE6', .5), verts=14)
        cy('Column wrap', .22, .1, (QX + dx, 15.15, 3.35), M('C8323F', .5), verts=14)
    cy('Door swag', .09, 3.6, (QX, 15.25, 3.3), M('1E7B45', .8), axis='X', verts=8)
    bulb_line('Door swag bulb', (QX - 1.8, 15.18, 3.3), (QX + 1.8, 15.18, 3.3), 14, rnd, sag=.25)
    wreath('Door wreath', (QX, 15.32, 2.1), .4)
    grp(S, 'hall-roof', 'wall_detail', 'far')
    for x in (-10, -3, 3, 10):
        bx('Dormer', (2.0, 1.6, 1.6), (QX + x, 16.4, 13.3), M('A9483A', .8)); cy('Dormer roof', 1.3, 1.0, (QX + x, 16.4, 14.6), M('3C4A63', .6), verts=4, r2=.05, rot=(0, 0, math.pi / 4))
        bx('Dormer window', (.9, .05, .8), (QX + x, 15.58, 13.3), E('FFC965', 2.6), bev=0); snow_cap('Dormer snow', (1.4, 1.4, .15), (QX + x, 16.4, 15.1), rnd)
    for x in (-13, 13): bx('Hall chimney', (1.0, 1.0, 2.6), (QX + x, 17.0, 13.6), M('8E3B2E', .8)); snow_cap('Hall chimney snow', (1.1, 1.1, .15), (QX + x, 17.0, 15.0), rnd)
    grp(S, 'hedges')
    for x0, x1 in ((QX - 13.5, QX - 3.2), (QX + 3.2, QX + 13.5)):
        bx('Hedge', (x1 - x0, .8, .9), ((x0 + x1) / 2, 14.75, .45), M('1E7B45', .85), bev=.08)
        snow_cap('Hedge snow', (x1 - x0 + .1, .9, .14), ((x0 + x1) / 2, 14.75, .95), rnd, lumps=8)
        bulb_line('Hedge bulb', (x0, 14.3, .85), (x1, 14.3, .85), int((x1 - x0) * 3), rnd)
    # big decorated tree + presents, snowmen, reindeer, light arch, lamppost banners, string lights
    grp(S, 'big-tree')
    lit_tree('Quad tree', QX + 17, 12.2, 0, 2.2, rnd)
    for k in range(9):
        a = k / 9 * math.tau; present('Quad present', QX + 17 + 2.0 * math.cos(a), 12.2 + 1.6 * math.sin(a), 0, rnd.uniform(.35, .6), rnd)
    grp(S, 'snowmen')
    snowman('Snowman', QX - 20, -2, rnd, 1.2); snowman('Snowman', QX + 21, 6.5, rnd, 1.0); snowman('Snowman', QX - 19.5, -11, rnd, .8)
    grp(S, 'reindeer')
    reindeer('Quad reindeer', QX - 17, 7, 0, .3, 1.2); reindeer('Quad reindeer', QX - 15.5, 8.2, 0, .3, 1.0); reindeer('Quad reindeer', QX + 18, -3, 0, math.pi - .3, 1.15)
    grp(S, 'light-arch')
    for k in range(40):
        a = k / 39 * math.pi
        sp('Arch bulb', .08, (QX + 3.4 * math.cos(a), -15.5, 4.6 * math.sin(a) + .1), E(BULBS[k % 6], 7), segs=6)
    tx('Arch sign', 'WINTER FEST', (QX, -15.55, 4.0), .45, E('FFD23F', 4))
    grp(S, 'lamp-banners')
    for x, y in ((QX - 5, 8.5), (QX + 5, 8.5), (QX - 14, 3), (QX + 14, 3)):
        bx('Lamp banner', (.04, .5, .9), (x + .35, y, 2.6), M('C8323F', .6), bev=0); wreath('Lamp wreath', (x, y - .12, 1.9), .2)
    grp(S, 'path-string-lights', 'wall_detail')
    bulb_line('Over-path bulb', (QX - 5, 8.5, 3.7), (QX + 5, 8.5, 3.7), 30, rnd, sag=.4)
    bulb_line('Side bulb', (QX - 14, 3, 3.6), (QX - 5, 8.5, 3.7), 26, rnd, sag=.4); bulb_line('Side bulb', (QX + 5, 8.5, 3.7), (QX + 14, 3, 3.6), 26, rnd, sag=.4)
    grp(S, 'wrapped-trees')
    for x, y in ((-9, -3), (9, -3), (-9, -10), (9, -10), (-22, 12), (22, -9)):
        cy('Wrapped trunk', .16, 2.2, (QX + x, y, 1.1), M('6D4C41', .8), verts=8)
        for k in range(30):
            t = k / 30; a = t * 5 * math.tau; zz = .3 + 1.8 * t
            sp('Trunk bulb', .045, (QX + x + .18 * math.cos(a), y + .18 * math.sin(a), zz), E(BULBS[k % 6], 7), segs=6)
        for k, (r, z0, h) in enumerate(((1.1, 1.9, 1.2), (.85, 2.6, 1.05), (.55, 3.25, .9))):
            cy('Snowy pine', r, h, (QX + x, y, z0 + h / 2), M(jit('1E7B45', rnd), .8), verts=12, r2=.04)
            cy('Snowy pine snow', r * .98, h * .35, (QX + x, y, z0 + h * .62), M('F4FAFF', .9), verts=12, r2=r * .55)
        for k in range(22):
            t = rnd.uniform(.05, .95); rr = 1.12 - .7 * t; a = rnd.uniform(0, math.tau)
            sp('Pine bulb', .05, (QX + x + rr * math.cos(a), y + rr * math.sin(a), 1.95 + 2.1 * t), E(BULBS[k % 6], 7), segs=6)
        sp('Pine star', .14, (QX + x, y, 4.25), E('FFD23F', 8), segs=8)
    grp(S, 'ground-detail', kind='decal')
    for k in range(120): sp('Quad glint', .03, (QX + rnd.uniform(-24, 24), rnd.uniform(-19, 14), .01), E('FFFFFF', 4), segs=4)
    for k in range(14): sp('Sled track', .05, (QX - 12 + k * .5, -6 + .2 * math.sin(k), .004), M('C9D9F0', .9), scale=(4, 1, .1), segs=4)
    # south backdrop (reverse shots look -Y): road with snowy cars, library w/ clock tower, chapel, gate, trees
    grp(S, 'south-campus', 'wall_detail', 'far')
    bx('South road', (60, 7, .04), (QX, -26, -.05), M('3A3F4B', .8), bev=0)
    for k in range(10): bx('Road dash', (1.6, .18, .01), (QX - 27 + k * 6, -26, -.02), M('FFD23F', .6), bev=0)
    for k, x in enumerate((-22, -13, -4, 6, 15, 24)):
        VV.car(c, QX + x, -26 + (1.6 if k % 2 else -1.6), -.05, ('E63946', '1E88E5', 'FFD23F', 'F4F1DE', '2A9D8F', 'FF7A00')[k], night=True)
        snow_cap('Car roof snow', (1.6, 1.2, .12), (QX + x, -26 + (1.6 if k % 2 else -1.6), 1.45), rnd)
    take_vivid('far')
    building('Library', QX - 12, -36, 18, 8, 10, -.1, 'C9B79C', rnd, faces=(1,))
    for dx in range(-8, 9, 2): cy('Library column', .3, 6, (QX - 12 + dx, -31.6, 3), M('F4EFE6', .5), verts=12)
    bx('Library pediment', (18.5, 1.2, .9), (QX - 12, -31.6, 6.4), M('F4EFE6', .5))
    tx('Library sign', 'OAKRIDGE LIBRARY', (QX - 12, -31.0, 6.4), .5, M('8E3B2E', .5))
    bx('Clock tower', (4, 4, 20), (QX - 12, -38, 10), M('B9A587', .8)); cy('Clock tower roof', 3.2, 5, (QX - 12, -38, 22.5), M('2A9D8F', .6), verts=4, r2=.1, rot=(0, 0, math.pi / 4))
    cy('Tower clock', 1.3, .1, (QX - 12, -35.95, 16), E('FFF1C1', 4), axis='Y', verts=24)
    building('Chapel', QX + 14, -36, 10, 9, 8, -.1, 'E9DCC7', rnd, faces=(1,), roof_kit=False)
    cy('Chapel steeple', 2.2, 10, (QX + 14, -36, 13), M('C8323F', .6), verts=4, r2=.1, rot=(0, 0, math.pi / 4))
    for dx in (-2.5, 0, 2.5): bx('Chapel glass', (1.2, .1, 2.6), (QX + 14 + dx, -31.4, 3.5), E(('7BC8FF', 'FF7AE0', 'FFD23F')[int(dx) % 3], 2.6), bev=0)
    for x in (-30, 30): building('South block', QX + x, -34, 12, 8, 12, -.1, ('8E3B2E', '5B6C8F')[x > 0], rnd, faces=(1,))
    for x in (-27, -19, 0, 8, 22, 28): lit_tree('South pine', QX + x, -30.5, 0, 1.3, rnd, star=False)
    for x in (-18, -6, 6, 18):
        cy('Road lamp', .08, 4.5, (QX + x, -22.2, 2.25), M('2B2F36', .5, .4), verts=8); sp('Road lamp glow', .28, (QX + x, -22.2, 4.6), E('FFE3A3', 8), segs=8)
    grp(S, 'gate', 'wall_detail', 'far')
    for dx in (-3.5, 3.5): bx('Gate pillar', (.9, .9, 4.2), (QX + dx, -21.5, 2.1), M('A9483A', .8)); sp('Gate lamp', .3, (QX + dx, -21.5, 4.5), E('FFE3A3', 7), segs=8)
    bx('Gate arch', (8, .5, .7), (QX, -21.5, 4.6), M('2B2F36', .5, .4)); tx('Gate sign', 'OAKRIDGE STATE', (QX, -21.8, 4.6), .4, E('FFD23F', 3))
    VV.fence(c, QX - 30, QX - 4.2, -21.5, 0); VV.fence(c, QX + 4.2, QX + 30, -21.5, 0); take_vivid('far')
    grp(S, 'far-snow', 'wall_detail', 'far')
    far_snow('Quad far flake', QX, 0, 24, 60, 0, 22, 900, rnd)
    mountains('Quad mountain', QX, -150, -6, 360, 9, rnd)
    take_vivid('far')


# ------------------------------------------------------------------ pass 2 (denser: aurora, clouds, neighbour decor, market, rink, floors, lounge toys)
def aurora(name, cx, cy_, z, width, rnd, cols=('3BE3A0', '33C9E8', 'C46BFF')):
    # one smooth curtain per colour: a single subdivided ribbon mesh (the first try, 36 boxes, read as stepped slabs)
    for b, col in enumerate(cols):
        y0 = cy_ + b * 9; ph = rnd.uniform(0, 6); n = 140
        bm = bmesh.new(); top, bot = [], []
        for k in range(n + 1):
            t = k / n; x = cx - width / 2 + width * t; y = y0 + 4 * math.sin(t * 6 + ph)
            zz = z + 10 + 5 * math.sin(t * 4 + ph) + b * 5; h = 10 + 4 * math.sin(t * 8 + ph * 2)
            bot.append(bm.verts.new((x, y, zz))); top.append(bm.verts.new((x, y + 2, zz + h)))
        for k in range(n): bm.faces.new((bot[k], bot[k + 1], top[k + 1], top[k]))
        _obj('ENV ' + name, bm, (0, 0, 0), (0, 0, 0), E(col, .9 - b * .2))


def kiosk(name, x, y, yaw, sign, col, rnd):
    ca, sa = math.cos(yaw), math.sin(yaw)
    P = lambda dx, dy, dz: (x + dx * ca - dy * sa, y + dx * sa + dy * ca, dz)
    R = (0, 0, yaw)
    bx(name + ' hut', (2.4, 1.8, 2.1), P(0, 0, 1.05), M(jit('A0632E', rnd), .8), rot=R)
    bx(name + ' counter', (2.5, .5, .15), P(0, -1.0, 1.1), M('7A4A2A', .7), rot=R)
    bx(name + ' window', (1.9, .05, .8), P(0, -.92, 1.6), E('FFD27F', 2.2), rot=R, bev=0)
    for k in range(6):
        bx(name + ' roof stripe', (.46, 2.3, .14), P(-1.15 + k * .46, 0, 2.3), M((col, 'FFFFFF')[k % 2], .6), rot=(0, 0, yaw), bev=.01)
    snow_cap(name + ' roof snow', (2.7, 2.2, .14), P(0, 0, 2.45), rnd, lumps=4)
    tx(name + ' sign', sign, P(0, -.96, 2.05), .22, E('FFFFFF', 3), rot=(math.pi / 2, 0, yaw))
    bulb_line(name + ' bulbs', P(-1.3, -1.0, 2.2), P(1.3, -1.0, 2.2), 14, rnd, sag=.12)
    for k in range(3): cy(name + ' mug', .06, .12, P(-.5 + k * .5, -1.05, 1.24), M(BULBS[k], .4), verts=10)


def pass2(rnd):
    # ---- roof
    _cur['coll'] = coll('EP34 ENV roof'); S = 'roof'
    grp(S, 'aurora', 'wall_detail', 'far'); aurora('Aurora', RX, 120, 26, 220, rnd)
    grp(S, 'night-clouds', 'wall_detail', 'far')
    for k in range(5): VV.cloud_cluster(_cur['coll'], RX - 80 + k * 40 + rnd.uniform(-8, 8), 110 + k * 7, 30 + rnd.uniform(0, 8), rnd.uniform(1.2, 1.7), 40 + k, night=True)
    take_vivid('far')
    grp(S, 'toy-shop-sleigh', 'wall_detail', 'far')
    building('Toy shop', RX - 15, -16.5, 9, 6, 9, -10, 'C8323F', rnd, faces=(1,), roof_kit=False)
    tx('Toy shop sign', 'NORTH POLE TOYS', (RX - 15, -13.4, -2.6), .5, E('FFD23F', 4))
    top = -1 + .3
    bx('Sleigh body', (2.2, 1.0, .8), (RX - 13.5, -16.5, top + .5), E('E63946', 1.6), bev=.06)
    for dy in (-.5, .5): cy('Sleigh runner', .05, 2.6, (RX - 13.5, -16.5 + dy, top + .05), E('FFD23F', 3), axis='X', verts=6)
    for k in range(4): reindeer('Roof reindeer', RX - 16.3 - k * 1.3, -16.5, top, math.pi, .8)
    grp(S, 'inflatables', 'wall_detail', 'far')
    for x, y, zt in ((RX + 22, -3, 2.3), (RX - 22, 6, 1.9)):
        for r, dz in ((1.0, .9), (.72, 2.3), (.5, 3.3)): sp('Inflatable snowman', r, (x, y, zt + dz), M('F7FBFF', .7), segs=14)
        cy('Inflatable hat', .38, .6, (x, y, zt + 4.0), M('1B1B1B', .4), verts=12); sp('Inflatable nose', .1, (x - .5 if x > 0 else x + .5, y, zt + 3.3), M('FF7A00', .5), segs=8)
    grp(S, 'chimney-strings')
    for cx, cy2 in ((-10.6, 9.3), (10.6, 9.3), (-10.6, 3.0), (10.6, 3.0)):
        bulb_line('Chimney string', (RX + 3.5, 6.4, 2.6), (RX + cx, cy2, 1.15), 22, rnd, sag=.25)
    grp(S, 'deck-drifts')
    for k in range(140):
        x = RX + rnd.uniform(-10.2, 10.2); y = rnd.uniform(-8.9, 8.9)
        sp('Deck drift', rnd.uniform(.15, .4), (x, y, .0), M('F4FAFF', .9), scale=(2.2, 1.4, .18), segs=8)
    grp(S, 'deck-sparkle', kind='decal')
    for k in range(160): sp('Deck sparkle', .035, (RX + rnd.uniform(-10.4, 10.4), rnd.uniform(-9.1, 9.1), .015), E(('FFFFFF', 'BFE9FF', 'FFF1C1')[k % 3], 6), segs=4)
    # ---- quad
    _cur['coll'] = coll('EP34 ENV quad'); S = 'quad'
    grp(S, 'aurora', 'wall_detail', 'far'); aurora('Quad aurora', QX, 110, 30, 240, rnd); aurora('Quad aurora south', QX, -130, 28, 240, rnd, cols=('3BE3A0', 'C46BFF'))
    grp(S, 'night-clouds', 'wall_detail', 'far')
    for k in range(6): VV.cloud_cluster(_cur['coll'], QX - 100 + k * 40, (90 if k % 2 else -100) + rnd.uniform(-10, 10), 32 + rnd.uniform(0, 8), rnd.uniform(1.3, 1.8), 60 + k, night=True)
    take_vivid('far')
    grp(S, 'market')
    for (x, y, yaw, sign, col) in ((QX - 19, 13.5, 0, 'HOT COCOA', 'E63946'), (QX - 24.5, 12.0, .35, 'COOKIES', '2A9D8F'),
                                   (QX + 22.5, 13.0, -.2, 'CAROLS', '3A86FF'), (QX + 24.5, 7.5, -.9, 'GIFTS', 'FF70A6')):
        kiosk('Kiosk', x, y, yaw, sign, col, rnd)
    grp(S, 'ice-rink')
    bx('Rink ice', (8, 5, .04), (QX + 15, -14.5, .02), M('BFE9FF', .05, .1), bev=0)
    for dx, dy, w, d in ((0, 2.55, 8.2, .12), (0, -2.55, 8.2, .12), (4.05, 0, .12, 5.0), (-4.05, 0, .12, 5.0)):
        bx('Rink board', (w, d, .5), (QX + 15 + dx, -14.5 + dy, .25), M('FFFFFF', .5), bev=.01)
    bulb_line('Rink bulbs', (QX + 11, -11.9, .55), (QX + 19, -11.9, .55), 26, rnd); bulb_line('Rink bulbs', (QX + 11, -17.1, .55), (QX + 19, -17.1, .55), 26, rnd)
    tx('Rink sign', 'SKATE NIGHT', (QX + 15, -11.8, 1.1), .3, E('3BE3A0', 4))
    grp(S, 'snow-mounds')
    for k in range(180):
        x = QX + rnd.choice((-1, 1)) * rnd.uniform(2.6, 24); y = rnd.uniform(-19, 14)
        sp('Snow mound', rnd.uniform(.2, .6), (x, y, .0), M('F4FAFF', .9), scale=(2.0, 1.5, .25), segs=8)
    grp(S, 'path-edge-snow', kind='decal')
    for sx in (-1, 1): bx('Path snow edge', (.35, 30, .05), (QX + sx * 2.1, 0, .02), M('F4FAFF', .9), bev=0)
    # ---- lounge
    _cur['coll'] = coll('EP34 ENV lounge'); S = 'lounge'
    grp(S, 'model-train')
    tcx, tcy = LX + 6.0, 2.6
    for k in range(40):
        a = k / 40 * math.tau; bx('Train track', (.08, .26, .02), (tcx + 1.15 * math.cos(a), tcy + .9 * math.sin(a), .012), M('6D4C41', .8), rot=(0, 0, a), bev=0)
    for k, col in enumerate(('E63946', '1E88E5', 'FFD23F', '2A9D8F')):
        a = -1.2 + k * .32; bx('Train car', (.22, .16, .16), (tcx + 1.15 * math.cos(a), tcy + .9 * math.sin(a), .1), M(col, .4), rot=(0, 0, a + math.pi / 2), bev=.01)
    sp('Train lamp', .04, (tcx + 1.15 * math.cos(-1.32), tcy + .9 * math.sin(-1.32), .14), E('FFE9B0', 8), segs=6)
    grp(S, 'coffee-table-treats')
    present('Gingerbread house', LX - 4.6, 1.6, .46, .3, rnd)
    for k in range(3): cy('Cocoa mug', .05, .1, (LX - 5.1 + k * .5, 1.75, .51), M(BULBS[k + 1], .4), verts=10); sp('Marshmallow', .03, (LX - 5.1 + k * .5, 1.75, .57), M('FFFFFF', .6), segs=6)
    grp(S, 'beam-lights', 'wall_detail')
    for k in range(5): bulb_line('Beam bulb', (LX - 6.8, -8.6 + k * 3.1, 3.92), (LX + 6.8, -8.6 + k * 3.1, 3.92), 30, rnd, r=.035, sag=.0)
    grp(S, 'advent-calendar', 'wall_detail')
    bx('Advent board', (.04, .9, .7), (LX - 6.88, -9.0, 2.2), M('C8323F', .6), bev=0)
    for r in range(4):
        for q in range(6): bx('Advent door', (.02, .12, .12), (LX - 6.85, -9.35 + q * .14, 1.98 + r * .15), M(('FFD23F', 'FFFFFF', '2A9D8F')[(r + q) % 3], .5), bev=0)
    grp(S, 'coat-hooks', 'wall_detail')
    bx('Coat rail', (.06, 1.2, .08), (LX + 6.86, 2.0, 1.9), M('7A4A2A', .6), bev=0)
    for k, col in enumerate(('E63946', '264653', 'F4A261')): bx('Hung coat', (.12, .32, .8), (LX + 6.76, 1.6 + k * .4, 1.45), M(col, .85), bev=.03)
    for k, col in enumerate(('FFFFFF', 'E63946', '1B1B1B')): bx('Boot', (.28, .12, .18), (LX + 6.6, 1.55 + k * .35, .09), M(col, .7), bev=.02)


REGIONS = {'roof': (-11.5, 11.5, -10.5, 10.5, -.5, 6.5), 'lounge': (32.5, 47.5, -10.5, 6.5, -.5, 4.6), 'quad': (55.0, 105.0, -20.0, 24.0, -.5, 8.0)}

# ------------------------------------------------------------------ guard: keep only what is safe for the approved EP34 cameras/motion
VOX = .1


def _aabb(o):
    Mw = np.array(o.matrix_world); bb = np.array([tuple(v) for v in o.bound_box])
    w = bb @ Mw[:3, :3].T + Mw[:3, 3]; return w.min(0), w.max(0)


def _owner(o):
    p = o
    while p:
        if p.get('actor'): return p['actor']
        p = p.parent
    return None


def guard(scene, shots, end, report, step=2, margin=.15, reach=.6):
    bpy.context.view_layer.update()
    items = [it for it in ITEMS if it['obj'].name in bpy.data.objects]
    lo = np.zeros((len(items), 3)); hi = np.zeros((len(items), 3))
    for i, it in enumerate(items): lo[i], hi[i] = _aabb(it['obj'])
    kinds = np.array([it['kind'] for it in items])
    parts = [o for o in scene.objects if o.type == 'MESH' and _owner(o) and not o.name.startswith('ENV ')]
    pbb = [(o, np.array([tuple(v) for v in o.bound_box])) for o in parts]
    names = sorted({_owner(o) for o in parts})
    heads = {n: bpy.data.objects.get(n + '_Head') for n in names}
    probes = {n: [bpy.data.objects.get(n + '_' + p) for p in ('Torso', 'LegR', 'LegL')] for n in names}
    grids = {k: np.zeros((int((r[1] - r[0]) / VOX) + 1, int((r[3] - r[2]) / VOX) + 1, int((r[5] - r[4]) / VOX) + 1), bool) for k, r in REGIONS.items()}
    why = {}; struct_issues = []; actor_top = {}
    def mark(i, reason):
        if i not in why: why[i] = reason
    shot_at = lambda f: next((s for s in shots if s['f0'] <= f < s['f1']), None)
    frames = sorted(set(range(1, end, step)) | {s['f0'] for s in shots} | {max(s['f0'], s['f1'] - 1) for s in shots})
    for f in frames:
        scene.frame_set(f)
        # 1) actor occupancy
        for o, bb in pbb:
            if o.hide_render: continue
            Mw = np.array(o.matrix_world); w = bb @ Mw[:3, :3].T + Mw[:3, 3]; a, b = w.min(0), w.max(0)
            n = _owner(o); actor_top[n] = max(actor_top.get(n, 0), b[2])
            for k, r in REGIONS.items():
                if b[0] < r[0] or a[0] > r[1] or b[1] < r[2] or a[1] > r[3]: continue
                g = grids[k]
                i0 = np.clip(((a - margin - np.array(r[0::2])) / VOX).astype(int), 0, np.array(g.shape) - 1)
                i1 = np.clip(((b + margin - np.array(r[0::2])) / VOX).astype(int) + 1, 1, np.array(g.shape))
                g[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]] = True
        # 2) camera: sightlines + proximity
        s = shot_at(f)
        if not s: continue
        cam = bpy.data.objects[s['camera']]; cm = cam.matrix_world; cp = np.array(cm.translation); fwd = np.array(cm.to_quaternion() @ Vector((0, 0, -1)))
        segs = []
        for n in names:
            h = heads.get(n)
            if not h or h.hide_render: continue
            pts = [h.matrix_world @ Vector((0, -.19, .2)), h.matrix_world.translation.copy()] + [p.matrix_world @ (sum((Vector(v) for v in p.bound_box), Vector()) / 8) for p in probes[n] if p]
            for q in pts:
                v = world_to_camera_view(scene, cam, q)
                if 0 < v.x < 1 and 0 < v.y < 1 and v.z > 0: segs.append(np.array(q))
        if segs:
            T = np.array(segs); D = T - cp; L = np.linalg.norm(D, axis=1); tend = 1 - .25 / np.maximum(L, .3)
            D = np.where(np.abs(D) < 1e-9, 1e-9, D); inv = 1 / D
            t1 = (lo[None] - cp[None, None]) * inv[:, None]; t2 = (hi[None] - cp[None, None]) * inv[:, None]
            tmin = np.minimum(t1, t2).max(-1); tmax = np.maximum(t1, t2).min(-1)
            hit = ((tmax >= np.maximum(tmin, 0)) & (tmin <= tend[:, None])).any(0)
            for i in np.nonzero(hit)[0]:
                if kinds[i] == 'struct': struct_issues.append('f%d %s on sightline of %s' % (f, items[i]['obj'].name, s['camera']))
                else: mark(i, 'sightline %s f%d' % (s['camera'], f))
        q = np.clip(cp, lo, hi); dv = q - cp; d = np.linalg.norm(dv, axis=1)
        for i in np.nonzero(d < 2.5)[0]:
            k = kinds[i]
            if k == 'struct':
                if d[i] < .25: struct_issues.append('f%d camera %s inside/at %s (%.2f m)' % (f, s['camera'], items[i]['obj'].name, d[i]))
                continue
            if k == 'decal': continue
            if d[i] < .3: mark(i, 'lens inside/at %s f%d' % (s['camera'], f)); continue
            front = float(np.dot(dv[i] / d[i], fwd))
            if d[i] < 1.6 and front > .2: mark(i, 'within 1.6 m in front of %s f%d' % (s['camera'], f)); continue
            # EP34: area limit .06 (env_ep35 used .15) after a vent filled a corner of L01 1
            cs = [world_to_camera_view(scene, cam, Vector((x, y, z))) for x in (lo[i][0], hi[i][0]) for y in (lo[i][1], hi[i][1]) for z in (lo[i][2], hi[i][2])]
            if all(v.z > 0 for v in cs):
                x0, x1 = max(0, min(v.x for v in cs)), min(1, max(v.x for v in cs)); y0, y1 = max(0, min(v.y for v in cs)), min(1, max(v.y for v in cs))
                if x1 > x0 and y1 > y0 and (x1 - x0) * (y1 - y0) > .06: mark(i, 'fills %.0f%% of %s f%d' % (100 * (x1 - x0) * (y1 - y0), s['camera'], f))
            elif front > 0: mark(i, 'wraps lens %s f%d' % (s['camera'], f))
    # 3) actor paths: anything (except floor decals) that touches the occupied (dilated) volume is removed
    def occ(i, pad):
        for k, r in REGIONS.items():
            a, b = lo[i] - pad, hi[i] + pad
            if b[0] < r[0] or a[0] > r[1] or b[1] < r[2] or a[1] > r[3] or b[2] < r[4] or a[2] > r[5]: continue
            g = grids[k]
            i0 = np.clip(((a - np.array(r[0::2])) / VOX).astype(int), 0, np.array(g.shape) - 1)
            i1 = np.clip(((b - np.array(r[0::2])) / VOX).astype(int) + 1, 1, np.array(g.shape))
            if g[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]].any(): return True
        return False
    near = set()
    for i, it in enumerate(items):
        if kinds[i] == 'decal': continue
        if occ(i, 0.):
            if kinds[i] == 'struct': struct_issues.append('%s touches an actor path' % it['obj'].name)
            else: mark(i, 'on an actor path')
        elif occ(i, reach): near.add(i)
    removed = []
    for i, r in sorted(why.items()):
        o = items[i]['obj']; removed.append('%-40s %-14s %s' % (o.name, items[i]['pid'], r)); bpy.data.objects.remove(o, do_unlink=True)
    kept = [(i, it) for i, it in enumerate(items) if i not in why]
    lines = ['EP34 env guard: %d pieces built, %d removed, %d kept (%d within %.1f m of an actor -> solid for check_clipping)' % (len(items), len(removed), len(kept), len([i for i, _ in kept if i in near]), reach),
             'sampled %d frames (step %d), actor margin %.2f m' % (len(frames), step, margin),
             'actor max height: ' + ', '.join('%s %.2f' % kv for kv in sorted(actor_top.items())),
             'STRUCT ISSUES: %d' % len(struct_issues)] + ['  ' + x for x in sorted(set(struct_issues))[:60]] + ['REMOVED:'] + ['  ' + x for x in removed]
    Path(report).write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return kept, near, struct_issues


def finish(kept, near):
    """Join survivors per (set, prop id, kind, reach), tag them for the QA dressing check, set clip/shadow flags."""
    groups = {}
    for i, it in kept:
        groups.setdefault((it['set'], it['pid'], it['role'], it['kind'], i in near, it['obj'].type == 'MESH'), []).append(it['obj'])
    out = []
    for (s, pid, role, kind, is_near, is_mesh), objs in groups.items():
        objs = [o for o in objs if o.name in bpy.data.objects]
        if is_mesh and len(objs) > 1:
            try:
                with bpy.context.temp_override(active_object=objs[0], object=objs[0], selected_objects=objs, selected_editable_objects=objs):
                    bpy.ops.object.join()
                objs = [objs[0]]
            except Exception as e:
                print('ENV join failed', s, pid, e)
        for o in objs:
            if is_mesh and len(objs) == 1: o.name = 'ENV %s %s' % (s, pid)
            tag(o, s, role, pid); o['env'] = True
            if is_near: o['solid'] = True; o.pop('noclip', None)
            else: o['noclip'] = True; o.pop('solid', None)
            if 'ceiling' in pid: o.visible_shadow = False
            out.append(o)
    return out



def build(scene, shots, end, report):
    rnd = random.Random(3411)
    ITEMS.clear(); VV.made()
    roof(rnd); lounge(rnd); quad(rnd); pass2(rnd)
    wall_gradient([('Lounge teal paint', 4.2), ('Lounge coral paint', 4.2), ('Miller brick', 12.0)])
    kept, near, issues = guard(scene, shots, end, report)
    objs = finish(kept, near)
    scene.frame_set(1)
    print('ENV built %d objects (%d struct issues); report %s' % (len(objs), len(issues), report), flush=True)
    return objs, issues
