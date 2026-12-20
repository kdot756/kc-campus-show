"""EP36 environment upgrade (Kendal 2026-12-12: "enhance those backgrounds x300" + "all episodes must flow and tell a clear story").

Same contract as kc/env_ep34.py / env_ep35.py: called ONCE from ep36.main() after cameras, extras, faces, HUD, lights and materials
are final; nothing here touches an actor, camera or keyframe. Every piece goes through guard() (from env_ep34; one addition: kind
'ceil' = ceiling tiles, which skip the near-lens rules but are still removed on actor paths and camera sightlines, so the tiles the
Hulk's fists and Wayne's launch pass through become the smashed ceiling holes the script talks about).

All three Miller Hall sets (corridor AX=0, lobby BXX=40, exit hall CX=80) get: tiled ceiling with light panels, sprinklers and smoke
detectors, crown moulding, wainscot + stiles, floor planks, door whiteboards/name stars/handles, side-wall corkboards, posters, RA board,
fire extinguisher + alarm, switches/outlets/thermostat, move-out props (box stacks with labels, suitcases, clothes rack, hand truck,
hamper, bean bag, trash bags, recycling with pizza boxes, desk chair, floor lamp, TV box), curtains/sill plants on the picture window,
a moving truck + trees outside. Lobby: mailbox wall, wall TV, banner, vending machine. Exit hall: push bars, door
glass with daylight, campus-safety sign, bench, umbrella stand, exit mat, wet-floor sign, security camera.
env_ep36_plus adds the set-specific floor inlays, wall features, layered window views, and practicals.
Report: renders/EP36/env_guard.txt."""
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

AX, BXX, CX = 0., 40., 80.   # corridor, lobby, exit hall (ep36.py)
ITEMS = []
_cur = dict(set=None, role='dressing', pid=None, kind='prop', coll=None, decor=False)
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
def env_collection(set_id):
    _cur['coll'] = coll('EP36 ENV ' + set_id)
    return _cur['coll']


def grp(set_id, pid, role='dressing', kind='prop', *, decor=False):
    _cur.update(set=set_id, pid=pid, role=role, kind=kind, decor=decor)


def _register(o, kind=None):
    if _cur['decor']:
        o['noclip'] = True
    ITEMS.append(dict(obj=o, set=_cur['set'], role=_cur['role'], pid=_cur['pid'],
                      kind=kind or _cur['kind'], decor=_cur['decor']))


def _obj(name, bm, loc, rot, m):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if m: me.materials.append(m)
    o = bpy.data.objects.new(name, me); _cur['coll'].objects.link(o)
    o.location = loc; o.rotation_euler = rot
    _register(o)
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
    _register(o)
    return o


def plight(name, loc, watts, hexcol, radius=.15):
    ld = bpy.data.lights.new('ENV practical ' + name, 'POINT'); ld.energy = watts; ld.color = rig.srgb(hexcol)
    ld.shadow_soft_size = radius; ld.use_shadow = False
    o = bpy.data.objects.new('ENV practical ' + name, ld); _cur['coll'].objects.link(o); o.location = loc; return o


def take_vivid(kind='far'):
    """Register what the kc.vivid builders just made."""
    for o in VV.made():
        for x in [o, *o.children_recursive]:
            if x.type in ('MESH', 'FONT'):
                _register(x, kind)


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


def wall_gradient(specs):
    """Shade the existing walls in world space so joints align across the opening."""
    for name, bottom, top, joint in specs:
        m = bpy.data.materials.get(name)
        if not m or not m.use_nodes: continue
        nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
        if not b or b.inputs['Base Color'].is_linked: continue
        geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); mul = nt.nodes.new('ShaderNodeMath')
        mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 1 / 4.2; mul.use_clamp = True
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color = (*rig.srgb(bottom), 1)
        ramp.color_ramp.elements[1].color = (*rig.srgb(top), 1)
        across = nt.nodes.new('ShaderNodeMath')
        across.operation = 'ADD'
        plane = nt.nodes.new('ShaderNodeCombineXYZ')
        bricks = nt.nodes.new('ShaderNodeTexBrick')
        bricks.offset = .5
        bricks.offset_frequency = 2
        bricks.inputs['Scale'].default_value = 1
        bricks.inputs['Brick Width'].default_value = .68
        bricks.inputs['Row Height'].default_value = .28
        bricks.inputs['Mortar Size'].default_value = .009
        bricks.inputs['Mortar Smooth'].default_value = .007
        bricks.inputs['Color1'].default_value = (.73, .73, .73, 1)
        bricks.inputs['Color2'].default_value = (1, 1, 1, 1)
        bricks.inputs['Mortar'].default_value = (*rig.srgb(joint), 1)
        glaze = nt.nodes.new('ShaderNodeMixRGB')
        glaze.blend_type = 'MULTIPLY'
        glaze.inputs[0].default_value = .34
        relief = nt.nodes.new('ShaderNodeBump')
        relief.invert = True
        relief.inputs['Strength'].default_value = .24
        relief.inputs['Distance'].default_value = .035

        link = nt.links.new
        link(geo.outputs['Position'], sep.inputs[0])
        link(sep.outputs['Z'], mul.inputs[0])
        link(mul.outputs[0], ramp.inputs[0])
        link(sep.outputs['X'], across.inputs[0])
        link(sep.outputs['Y'], across.inputs[1])
        link(across.outputs[0], plane.inputs['X'])
        link(sep.outputs['Z'], plane.inputs['Y'])
        link(plane.outputs[0], bricks.inputs['Vector'])
        link(ramp.outputs[0], glaze.inputs[1])
        link(bricks.outputs['Color'], glaze.inputs[2])
        link(glaze.outputs[0], b.inputs['Base Color'])
        link(bricks.outputs['Fac'], relief.inputs['Height'])
        link(relief.outputs[0], b.inputs['Normal'])



# ------------------------------------------------------------------ EP34 builders (Kendal 2026-12-12: "enhance those backgrounds x300")
BULBS = ('FF3B3B', 'FFD23F', '3BE37A', '3BA7FF', 'FF7AE0', 'FFFFFF')


def bulb_line(name, p0, p1, n, rnd, r=.045, s=6., sag=0.):
    for k in range(n):
        t = k / max(1, n - 1)
        x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t
        z = p0[2] + (p1[2] - p0[2]) * t - sag * 4 * t * (1 - t)
        sp(name, r, (x, y, z), E(BULBS[(k + rnd.randrange(2)) % len(BULBS)], s), segs=6)



# ------------------------------------------------------------------ EP36 builders: Miller Hall on move-out day
# hall() geometry (ep36.py): interior x0-6.9..x0+6.9, y -7..4.0 (back wall face y 4.0), walls 4.2 high, picture window
# x0+3.6..6.6 z 1.1..3.1, dorm doors at x0-1.8 / x0+2.2, notice board x0-4.6, corridor left-wall hole y -1.6..2.4.
BOXC = ('C69C6D', 'B88A5A', 'D2A877', 'A97C50')


def box_stack(name, x, y, n, rnd, labels=('BOOKS', 'KITCHEN', 'CLOTHES', 'FRAGILE', 'DORM', 'GAMES', 'SHOES')):
    z = 0.
    for k in range(n):
        w = rnd.uniform(.5, .7); d = rnd.uniform(.45, .6); h = rnd.uniform(.35, .5)
        dx = rnd.uniform(-.05, .05)
        bx(name, (w, d, h), (x + dx, y, z + h / 2), M(jit(BOXC[rnd.randrange(4)], rnd), .8), rot=(0, 0, rnd.uniform(-.12, .12)), bev=.015)
        bx(name + ' tape', (w + .01, .09, .012), (x + dx, y, z + h + .004), M('E9D8A6', .5), bev=0)
        if k == n - 1 or rnd.random() < .5:
            tx(name + ' label', labels[rnd.randrange(len(labels))], (x + dx, y - d / 2 - .006, z + h * .55), .085, M('3A2A1A', .6))
        z += h


def suitcase(name, x, y, rnd, col):
    h = rnd.uniform(.55, .7)
    bx(name, (.42, .26, h), (x, y, h / 2 + .05), M(jit(col, rnd), .35), bev=.04)
    for dx in (-.14, .14): cy(name + ' wheel', .04, .04, (x + dx, y, .04), M('1B1B1B', .5), axis='X', verts=8)
    for dx in (-.1, .1): cy(name + ' handle rod', .012, .35, (x + dx, y + .1, h + .2), M('9AA7B8', .3, .7), verts=6)
    bx(name + ' handle', (.24, .03, .03), (x, y + .1, h + .38), M('1B1B1B', .5), bev=0)
    for dz in (.3, .6): bx(name + ' rib', (.43, .27, .02), (x, y, h * dz + .05), M(jit(col, rnd, .12), .35), bev=0)


def clothes_rack(name, x, y, rnd, axis='X'):
    m = M('C0C6CC', .3, .7)
    L = 1.3
    for s in (-1, 1):
        p = (x + s * L / 2, y) if axis == 'X' else (x, y + s * L / 2)
        cy(name + ' post', .02, 1.5, (p[0], p[1], .8), m, verts=6); bx(name + ' foot', (.08, .4, .03) if axis == 'X' else (.4, .08, .03), (p[0], p[1], .02), m, bev=0)
    cy(name + ' bar', .018, L, (x, y, 1.55), m, axis='X' if axis == 'X' else 'Y', verts=6)
    for k in range(6):
        u = -L / 2 + .15 + k * (L - .3) / 5
        p = (x + u, y) if axis == 'X' else (x, y + u)
        col = jit(('E63946', '2A9D8F', 'FFD23F', '3A86FF', 'FF70A6', 'F4F1DE')[k], rnd)
        bx(name + ' shirt', (.06, .42, .62) if axis == 'X' else (.42, .06, .62), (p[0], p[1], 1.18), M(col, .8), bev=.01)


def hand_truck(name, x, y, rnd):
    m = M('D62828', .4, .3)
    for dx in (-.18, .18): cy(name + ' rail', .02, 1.2, (x + dx, y + .1, .65), m, verts=6, rot=(-.18, 0, 0))
    bx(name + ' nose', (.45, .3, .03), (x, y - .05, .03), M('9AA7B8', .3, .7), bev=0)
    for dx in (-.24, .24): cy(name + ' wheel', .1, .06, (x + dx, y + .18, .1), M('1B1B1B', .6), axis='X', verts=10)
    box_stack(name + ' box', x, y - .02, 2, rnd)


def floor_lamp(name, x, y):
    cy(name + ' base', .16, .04, (x, y, .02), M('2B2F36', .4, .4), verts=12)
    cy(name + ' pole', .015, 1.5, (x, y, .78), M('2B2F36', .4, .4), verts=6)
    cy(name + ' shade', .22, .3, (x, y, 1.6), E('FFE3A3', 1.6), verts=14, r2=.14)


def bean_bag(name, x, y, col):
    sp(name, .45, (x, y, .3), M(col, .85), scale=(1, 1, .65), segs=12)


def trash_bags(name, x, y, rnd, n=3):
    for k in range(n):
        r = rnd.uniform(.22, .3)
        sp(name, r, (x + rnd.uniform(-.25, .25), y + rnd.uniform(-.15, .15), r * .8 + (.25 if k == n - 1 else 0)), M('1E1E24', .25), scale=(1, 1, .85), segs=10)


def recycling(name, x, y, rnd):
    bx(name, (.5, .45, .7), (x, y, .35), M('1D4ED8', .5), bev=.03)
    tx(name + ' sign', 'RECYCLE', (x, y - .23, .5), .07, M('FFFFFF', .5))
    for k in range(3): bx(name + ' pizza box', (.46, .46, .05), (x + rnd.uniform(-.04, .04), y, .74 + k * .05), M(('F4E1C1', 'E9D3B0')[k % 2], .7), rot=(0, 0, rnd.uniform(-.3, .3)), bev=0)


def desk_chair(name, x, y, col):
    cy(name + ' base', .3, .04, (x, y, .08), M('1B1B1B', .5), verts=5)
    cy(name + ' post', .03, .35, (x, y, .28), M('9AA7B8', .3, .7), verts=6)
    bx(name + ' seat', (.5, .48, .1), (x, y, .5), M(col, .6), bev=.03)
    bx(name + ' back', (.48, .08, .55), (x, y + .22, .85), M(col, .6), bev=.03)


def hamper(name, x, y, rnd):
    cy(name, .25, .6, (x, y, .3), M('E9D8A6', .9), verts=12)
    for k in range(3): sp(name + ' laundry', .12, (x + rnd.uniform(-.1, .1), y + rnd.uniform(-.1, .1), .62), M(('3A86FF', 'FF70A6', 'F4F1DE')[k], .9), scale=(1.3, 1, .6), segs=8)


def tv_box(name, x, y, rnd):
    bx(name, (1.1, .2, .7), (x, y, .36), M('F4F1DE', .7), rot=(0, 0, rnd.uniform(-.1, .1)), bev=.02)
    bx(name + ' print', (.8, .005, .45), (x, y - .105, .38), M('1B1B1B', .5), bev=0)
    tx(name + ' text', '55" TV', (x, y - .11, .66), .07, M('E63946', .5))


def ceiling(S, x0, base, panel, rnd):
    grp(S, 'ceiling-tiles', 'wall_detail', 'ceil')
    # Pattern the tiles individually so the guard can still open the launch path.
    bands = {'corridor': '187472', 'lobby': '5C4787', 'exit': '1F507C'}
    bezel = M(bands[S], .52, .22)
    for i in range(14):
        for j in range(11):
            x = x0 - 6.4 + i * .985; y = -6.5 + j * 1.0
            lit = (i % 4 == 1 and j % 3 == 1)
            color = bezel if lit else M(jit(base, rnd, .03), .8)
            height, center = (.048, 4.246) if lit else (.06, 4.24)
            tile = bx('Ceiling tile', (.985, 1.0, height), (x, y, center), color, bev=.012)
            if lit:
                tile.data.materials.append(E(panel, 1.65))
                # Keep the light inside its bezel and on the same guarded object.
                bm = bmesh.new()
                bm.from_mesh(tile.data)
                lens = bmesh.ops.create_cube(bm, size=1.0)['verts']
                bmesh.ops.scale(bm, vec=Vector((.78, .80, .012)), verts=lens)
                bmesh.ops.translate(bm, vec=Vector((0, 0, -.030)), verts=lens)
                for face in {face for vert in lens for face in vert.link_faces}:
                    face.material_index = 1
                bm.to_mesh(tile.data)
                bm.free()
    grp(S, 'ceiling-fixtures', 'wall_detail', 'ceil')
    for k in range(5):
        x = x0 - 5 + k * 2.5; y = -5 + (k % 2) * 4
        cy('Sprinkler head', .04, .05, (x, y, 4.19), M('C0C6CC', .3, .7), verts=8)
    for x, y in ((x0 - 3, -2), (x0 + 3, 1)):
        cy('Smoke detector', .1, .04, (x, y, 4.19), M('F4F1DE', .5), verts=12); sp('Smoke led', .012, (x + .05, y, 4.17), E('FF3B3B', 6), segs=4)


def walls(S, x0, paint_hex, wood_hex, rnd, skip_left=None):
    grp(S, 'crown-moulding', 'wall_detail')
    for k in range(7): bx('Crown moulding', (2.0, .1, .12), (x0 - 6 + k * 2.0, 3.94, 4.12), M('FFFFFF', .5), bev=.02)
    for s in (-1, 1):
        for k in range(6): bx('Crown moulding', (.1, 2.0, .12), (x0 + s * 6.84, -6 + k * 2.0, 4.12), M('FFFFFF', .5), bev=.02)
    grp(S, 'wainscot', 'wall_detail', 'decal')
    dark = M(wood_hex, .6)
    for a, b in ((-6.9, -2.4), (-1.2, 1.6), (2.8, 6.9)):   # gaps for the two dorm doors
        bx('Wainscot', (b - a, .02, .95), (x0 + (a + b) / 2, 3.985, .5), dark, bev=0)
        n = int((b - a) / .9)
        for k in range(n + 1): bx('Wainscot stile', (.05, .03, .95), (x0 + a + k * (b - a) / max(1, n), 3.975, .5), M('FFFFFF', .5), bev=0)
    for s in (-1, 1):
        for a, b in ((-7.0, -3.5), (-3.5, 0.0), (0.0, 4.0)):
            if s == -1 and skip_left and not (b <= skip_left[0] or a >= skip_left[1]):
                a2, b2 = (a, skip_left[0]) if a < skip_left[0] else (skip_left[1], b)
                if b2 - a2 < .3: continue
                a, b = a2, b2
            bx('Wainscot', (.02, b - a, .95), (x0 + s * 6.885, (a + b) / 2, .5), dark, bev=0)
            bx('Chair rail', (.05, b - a, .06), (x0 + s * 6.875, (a + b) / 2, 1.0), M('FFFFFF', .5), bev=0)
    grp(S, 'floor-planks', 'dressing', 'decal')
    for k in range(37): bx('Floor plank line', (13.8, .02, .004), (x0, -6.9 + k * .3, .002), M(jit(wood_hex, rnd, .04), .7), bev=0)
    for k in range(10): bx('Floor plank joint', (.02, .3, .004), (x0 + rnd.uniform(-6.5, 6.5), -6.75 + rnd.randrange(36) * .3, .003), M(wood_hex, .7), bev=0)


def doors_detail(S, x0, rnd, names):
    grp(S, 'door-decor', 'wall_detail')
    for k, dx in enumerate((-1.8, 2.2)):
        x = x0 + dx
        bx('Door frame', (1.3, .08, .1), (x, 3.98, 2.35), M('FFFFFF', .5), bev=0)
        for sx in (-.6, .6): bx('Door jamb', (.08, .08, 2.35), (x + sx, 3.98, 1.17), M('FFFFFF', .5), bev=0)
        sp('Door handle', .05, (x + .38, 3.95, 1.05), M('C9A227', .3, .7), segs=8)
        bx('Door whiteboard', (.5, .02, .36), (x, 3.955, 1.6), M('FAFAFA', .3), bev=0)
        bx('Whiteboard doodle', (.3, .01, .03), (x - .05, 3.944, 1.66), M(('3A86FF', 'E63946')[k], .5), bev=0)
        bx('Whiteboard doodle', (.2, .01, .03), (x + .02, 3.944, 1.55), M('2A9D8F', .5), bev=0)
        for j, nm in enumerate(names[k]):
            sp('Name star', .1, (x - .2 + j * .4, 3.95, 2.05), M(('FFD23F', 'FF70A6')[j % 2], .5), scale=(1, .2, 1), segs=8)
            tx('Name tag', nm, (x - .2 + j * .4, 3.925, 2.05), .06, M('1B1B1B', .5))


def side_walls(S, x0, rnd, poster_cols, skip_left=False):
    grp(S, 'corkboards', 'wall_detail')
    for s, y in ((1, -3.2), (-1, -4.6)):
        if s == -1 and skip_left: y = skip_left
        fx = x0 + s * 6.87
        framed('Corkboard', (fx, y, 2.0), 1.6, 1.0, '7A4A2A', 'C49A6C', face='XR' if s == 1 else 'XL')
        for k in range(5):
            bx('Cork flyer', (.02, .26, .33), (fx - s * .04, y - .55 + k * .27, 2.0 + rnd.uniform(-.2, .2)), M(jit(('FF7A7A', 'FFE066', '7AD3FF', 'B5E48C', 'FFFFFF')[k], rnd), .6), rot=(rnd.uniform(-.15, .15), 0, 0), bev=0)
    grp(S, 'posters', 'wall_detail')
    framed('Poster', (x0 + 6.87, -5.6, 2.3), .8, 1.1, 'FFFFFF', poster_cols[0], face='XR')
    tx('Poster text', 'CHECK OUT BY NOON', (x0 + 6.83, -5.6, 2.3), .07, M('FFFFFF', .4), rot=RIGHT_FACING)
    framed('Poster', (x0 - 6.87, -6.2, 2.4), .8, 1.1, 'FFFFFF', poster_cols[1], face='XL')
    tx('Poster text', 'QUIET HOURS', (x0 - 6.83, -6.2, 2.4), .08, M('FFFFFF', .4), rot=LEFT_FACING)
    grp(S, 'safety', 'wall_detail')
    bx('Extinguisher cabinet', (.06, .5, .8), (x0 + 6.87, -.9, 1.25), M('FFFFFF', .4), bev=.01)
    cy('Fire extinguisher', .1, .5, (x0 + 6.78, -.9, 1.2), M('D62828', .35), verts=12)
    bx('Fire alarm', (.06, .14, .2), (x0 + 6.87, -1.6, 1.4), M('D62828', .35), bev=.01)
    tx('Fire alarm text', 'FIRE', (x0 + 6.83, -1.6, 1.43), .045, M('FFFFFF', .4), rot=RIGHT_FACING)
    bx('Exit sign side', (.06, .5, .2), (x0 + 6.86, -6.3, 3.7), E('3BE37A', 3), bev=0)
    grp(S, 'switches', 'wall_detail', 'decal')
    for s in (-1, 1):
        for y in (-2.6, -.4) if s == 1 else (-3.2, -5.6):
            bx('Light switch', (.02, .09, .14), (x0 + s * 6.89, y, 1.2), M('F4F1DE', .4), bev=0)
            bx('Outlet', (.02, .08, .12), (x0 + s * 6.89, y + .4, .35), M('F4F1DE', .4), bev=0)
    bx('Thermostat', (.03, .14, .14), (x0 + 6.89, -2.3, 1.5), M('F4F1DE', .4), bev=0)


def window_dress(S, x0, rnd, curtain):
    grp(S, 'window-dress', 'wall_detail')
    wx = x0 + 5.1
    for sx in (-1, 1): bx('Curtain', (.45, .08, 2.5), (wx + sx * 1.75, 3.93, 2.05), M(curtain, .8), bev=.03)
    bx('Valance', (3.9, .12, .3), (wx, 3.93, 3.35), M(jit(curtain, rnd, .1), .8), bev=.02)
    bx('Window sill', (3.2, .22, .07), (wx, 3.9, 1.06), M('FFFFFF', .5), bev=.01)
    for k in range(3):
        cy('Sill pot', .08, .14, (wx - .9 + k * .9, 3.86, 1.17), M(('D35400', 'E9C46A', '2A9D8F')[k], .6), verts=10)
        sp('Sill plant', .12, (wx - .9 + k * .9, 3.86, 1.33), M(jit('2D9C4A', rnd), .7), segs=8)
    grp(S, 'outside', 'wall_detail', 'far', decor=True)
    tx_ = x0 + 5.0; ty = 6.6; z = -.6
    bx('Moving truck box', (3.4, 1.7, 2.1), (tx_ + .6, ty, z + 1.55), M('314D65', .62, glow=.12), bev=.05)
    bx('Moving truck stripe', (3.42, .02, .35), (tx_ + .6, ty - .86, z + 1.6), M('4F6F80', .59), bev=0)
    tx('Moving truck text', 'MOVE-IT', (tx_ + .6, ty - .87, z + 2.1), .32, M('E5BC70', .58))
    bx('Moving truck cab', (1.2, 1.6, 1.5), (tx_ - 1.75, ty, z + 1.2), M('9E4A31', .63), bev=.06)
    bx('Moving truck windshield', (.05, 1.3, .55), (tx_ - 2.36, ty, z + 1.55), M('9FD6FF', .2, .2), bev=0)
    for dx in (-1.7, .1, 1.6): cy('Truck wheel', .32, .3, (tx_ + dx, ty - .75, z + .32), M('1B1B1B', .6), axis='Y', verts=12)
    bx('Truck ramp', (.9, .05, 1.6), (tx_ + 2.6, ty - .2, z + .45), M('9AA7B8', .3, .6), rot=(0, -.5, 0), bev=0)
    for dx in (-3.0, 3.6): sp('Street tree', .9, (x0 + 5.1 + dx, 7.6, z + 2.6), M(jit('3BB273', rnd), .7), scale=(1, 1, 1.1), segs=10); cy('Street trunk', .1, 2.0, (x0 + 5.1 + dx, 7.6, z + 1.0), M('6D4C41', .8), verts=8)


def props_corridor(S, x0, rnd):
    grp(S, 'move-out-boxes')
    box_stack('Box stack', x0 - 3.3, 3.4, 3, rnd); box_stack('Box stack', x0 + .6, 3.45, 2, rnd); box_stack('Box stack', x0 - 6.3, -5.6, 3, rnd)
    grp(S, 'suitcases'); suitcase('Suitcase', x0 - 2.7, 3.55, rnd, 'E63946'); suitcase('Suitcase', x0 + 1.2, 3.6, rnd, '3A86FF')
    grp(S, 'clothes-rack'); clothes_rack('Clothes rack', x0 + 6.4, -5.4, rnd, axis='Y')
    grp(S, 'hand-truck'); hand_truck('Hand truck', x0 + 3.2, 3.4, rnd)
    grp(S, 'trash-bags'); trash_bags('Trash bags', x0 + 6.3, -6.4, rnd)
    grp(S, 'recycling'); recycling('Recycling', x0 - 6.4, -6.5, rnd)
    grp(S, 'floor-lamp'); floor_lamp('Floor lamp', x0 - 4.0, 3.6)
    grp(S, 'ra-board', 'wall_detail')
    framed('RA board', (x0 - 6.87, -3.0, 2.1), 1.0, .7, 'C9A227', '264653', face='XL')
    tx('RA board text', 'YOUR RA: MR. M', (x0 - 6.83, -3.0, 2.2), .08, M('FFFFFF', .4), rot=LEFT_FACING)
    tx('RA board text', 'NO WALL DAMAGE!', (x0 - 6.83, -3.0, 1.98), .065, M('FFD23F', .4), rot=LEFT_FACING)
    grp(S, 'dark-room', 'wall_detail', 'far')   # through Mr. M's hole: a dark dorm room (bed, desk, poster) beside his flight line
    bx('Dark room bed', (.9, 2.0, .45), (x0 - 9.0, 2.8, .25), M('3D2E56', .7), bev=.03)
    bx('Dark room pillow', (.6, .35, .15), (x0 - 9.0, 3.5, .55), M('6B5A8E', .8), bev=.04)
    bx('Dark room desk', (1.0, .5, .75), (x0 - 9.2, -1.4, .38), M('4A3A2A', .6), bev=.02)
    bx('Dark room screen', (.5, .04, .32), (x0 - 9.2, -1.3, .95), E('7AD3FF', 1.2), bev=0)


def props_lobby(S, x0, rnd):
    grp(S, 'mailboxes', 'wall_detail')
    bx('Mailbox wall', (.12, 2.0, 1.2), (x0 - 6.84, -4.6, 1.8), M('B08D57', .4, .5), bev=.02)
    for r in range(4):
        for q in range(6):
            bx('Mailbox door', (.02, .28, .24), (x0 - 6.77, -5.45 + q * .33, 1.35 + r * .3), M('D4B483', .35, .6), bev=0)
            sp('Mailbox knob', .015, (x0 - 6.75, -5.36 + q * .33, 1.35 + r * .3), M('3A2A1A', .4), segs=4)
    tx('Mailbox sign', 'MAIL', (x0 - 6.83, -4.6, 2.6), .12, M('FFFFFF', .4), rot=LEFT_FACING)
    grp(S, 'wall-tv', 'wall_detail')
    bx('Wall TV', (.08, 1.6, .95), (x0 + 6.84, -4.4, 3.05), M('111111', .3), bev=.02)
    bx('Wall TV screen', (.02, 1.48, .83), (x0 + 6.79, -4.4, 3.05), E('3A86FF', 1.5), bev=0)
    tx('Wall TV text', 'MOVE-OUT DAY', (x0 + 6.77, -4.4, 3.17), .1, E('FFFFFF', 3), rot=RIGHT_FACING)
    tx('Wall TV text2', 'CARTS IN LOBBY', (x0 + 6.77, -4.4, 2.93), .08, E('FFD23F', 3), rot=RIGHT_FACING)
    grp(S, 'welcome-banner', 'wall_detail')
    bx('Banner', (.03, 3.2, .5), (x0 - 6.86, -.9, 3.45), M('E63946', .7), bev=0)
    tx('Banner text', 'SEE YOU NEXT YEAR!', (x0 - 6.83, -.9, 3.45), .17, M('FFFFFF', .4), rot=LEFT_FACING)
    grp(S, 'vending', 'wall_detail')
    bx('Vending machine', (.8, .9, 1.9), (x0 + 6.4, -6.3, .95), M('D62828', .5), bev=.03)
    bx('Vending glass', (.02, .58, 1.2), (x0 + 5.99, -6.35, 1.15), E('BFE9FF', 1.2), bev=0)
    for r in range(4):
        for q in range(3): bx('Vending snack', (.03, .13, .13), (x0 + 5.97, -6.55 + q * .19, .75 + r * .28), M(BULBS[(r + q) % 6], .5), bev=0)
    grp(S, 'move-out-boxes')
    box_stack('Box stack', x0 - 3.3, 3.4, 3, rnd); box_stack('Box stack', x0 + .7, 3.45, 2, rnd); box_stack('Box stack', x0 - 6.3, -6.4, 2, rnd)
    grp(S, 'suitcases'); suitcase('Suitcase', x0 - 2.6, 3.55, rnd, '2A9D8F'); suitcase('Suitcase', x0 + 1.25, 3.6, rnd, 'FF70A6'); suitcase('Suitcase', x0 + 6.3, -2.9, rnd, 'FFD23F')
    grp(S, 'bean-bag'); bean_bag('Bean bag', x0 + 3.2, 3.3, '7B2CBF')
    grp(S, 'tv-box'); tv_box('TV box', x0 + 6.3, -5.2, rnd)
    grp(S, 'hamper'); hamper('Hamper', x0 - 6.3, -1.4, rnd)
    grp(S, 'desk-chair'); desk_chair('Desk chair', x0 - 4.0, 3.4, '3A86FF')


def props_exit(S, x0, rnd):
    grp(S, 'exit-door-kit', 'wall_detail')
    dx = x0 + 2.6
    for s in (-.52, .52):
        bx('Push bar', (.8, .08, .07), (dx + s, 3.94, 1.05), M('C0C6CC', .3, .7), bev=.01)
        bx('Door glass', (.5, .02, .8), (dx + s, 3.965, 1.85), E('CFEFFF', 1.6), bev=0)
    bx('Exit door frame', (2.3, .08, .12), (dx, 3.96, 2.45), M('5B6472', .4, .4), bev=0)
    grp(S, 'exit-mat', 'dressing', 'decal')
    bx('Exit mat', (2.0, 1.0, .012), (dx, 3.2, .008), M('2B2F36', .9), bev=0)
    tx('Exit mat text', 'THANKS FOR A GREAT YEAR', (dx, 3.2, .016), .09, M('FFD23F', .5), rot=(0, 0, 0))
    grp(S, 'safety-sign', 'wall_detail')
    bx('Campus safety sign', (.04, 1.4, .5), (x0 - 6.86, -3.6, 2.9), M('1D4ED8', .5), bev=.01)
    tx('Campus safety text', 'CAMPUS SAFETY', (x0 - 6.83, -3.6, 2.95), .12, M('FFFFFF', .4), rot=LEFT_FACING)
    tx('Campus safety text2', 'NO ROASTING IN HALLS', (x0 - 6.83, -3.6, 2.78), .07, M('FFD23F', .4), rot=LEFT_FACING)
    grp(S, 'security-cam', 'wall_detail')
    bx('Security camera', (.25, .12, .12), (x0 + 6.7, 3.6, 3.7), M('F4F1DE', .4), rot=(0, .3, 2.4), bev=.02)
    sp('Security led', .015, (x0 + 6.6, 3.5, 3.66), E('FF3B3B', 6), segs=4)
    grp(S, 'bench')
    bx('Bench seat', (.5, 1.8, .08), (x0 - 6.5, -5.4, .45), M('7A4A2A', .6), bev=.02)
    for y in (-6.1, -4.7): bx('Bench leg', (.45, .08, .42), (x0 - 6.5, y, .21), M('2B2F36', .4, .4), bev=0)
    grp(S, 'umbrella-stand'); cy('Umbrella stand', .18, .55, (x0 + 6.4, -4.4, .28), M('2A9D8F', .5), verts=12)
    for k, col in enumerate(('E63946', 'FFD23F', '3A86FF')): cy('Umbrella', .03, .9, (x0 + 6.4 + .06 * (k - 1), -4.4, .7), M(col, .5), verts=6, rot=(.1 * (k - 1), 0, 0))
    grp(S, 'wet-floor'); cy('Wet floor sign', .25, .6, (x0 + 5.6, -6.2, .3), M('FFD23F', .5), verts=4, r2=.04)
    grp(S, 'move-out-boxes')
    box_stack('Box stack', x0 - 3.3, 3.4, 2, rnd); box_stack('Box stack', x0 - 6.3, -2.6, 3, rnd); box_stack('Box stack', x0 + 6.3, -2.8, 2, rnd)
    grp(S, 'suitcases'); suitcase('Suitcase', x0 + .6, 3.6, rnd, '6A4C93'); suitcase('Suitcase', x0 + 4.5, 3.5, rnd, 'E63946')
    grp(S, 'trash-bags'); trash_bags('Trash bags', x0 + 6.3, -6.5, rnd, 2)
    grp(S, 'recycling'); recycling('Recycling', x0 - 6.4, -6.5, rnd)
    grp(S, 'clothes-rack'); clothes_rack('Clothes rack', x0 - 4.4, 3.5, rnd)


HALLS = (('corridor', AX, 'Corridor teal paint', '1F6F66', 'FFF6E0', 'F3722C', ('3A86FF', 'E63946'), 'C2410C', (('MIR', 'KC'), ('MIKE', 'CHRIS'))),
         ('lobby', BXX, 'Lobby purple paint', '4A3570', 'FFF1D6', 'FFD23F', ('2A9D8F', 'FF7A00'), '8A5A1A', (('JADA', 'NIA'), ('OWEN', 'LEO'))),
         ('exit', CX, 'Exit blue paint', '163A63', 'E8F4FF', 'E63946', ('FFB703', '7B2CBF'), '0F3057', (('WAYNE', 'TY'), ('ANA', 'SAM'))))


def halls(rnd):
    for S, x0, paint, ceil, panel, curtain, posters, wood, names in HALLS:
        env_collection(S)
        ceiling(S, x0, ceil, panel, rnd)
        walls(S, x0, paint, wood, rnd, skip_left=(-1.7, 2.5) if S == 'corridor' else None)
        doors_detail(S, x0, rnd, names)
        side_walls(S, x0, rnd, posters, skip_left={'corridor': -4.8, 'lobby': -2.4}.get(S))
        window_dress(S, x0, rnd, curtain)
        (props_corridor if S == 'corridor' else props_lobby if S == 'lobby' else props_exit)(S, x0, rnd)



# ------------------------------------------------------------------ guard
REGIONS = {s: (x0 - 10.0, x0 + 9.5, -8.0, 9.0, -.7, 8.0) for s, x0 in (('corridor', AX), ('lobby', BXX), ('exit', CX))}

# ------------------------------------------------------------------ guard: keep only what is safe for the EP36 cameras/motion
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
            if k in ('decal', 'ceil'): continue   # EP36: ceiling tiles only go where they block a face or an actor path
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
    lines = ['EP36 env guard: %d pieces built, %d removed, %d kept (%d legacy pieces within %.1f m of an actor -> solid for check_clipping)' % (len(items), len(removed), len(kept), sum(i in near and not it['decor'] for i, it in kept), reach),
             'sampled %d frames (step %d), actor margin %.2f m' % (len(frames), step, margin),
             'actor max height: ' + ', '.join('%s %.2f' % kv for kv in sorted(actor_top.items())),
             'STRUCT ISSUES: %d' % len(struct_issues)] + ['  ' + x for x in sorted(set(struct_issues))[:60]] + ['REMOVED:'] + ['  ' + x for x in removed]
    Path(report).write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return kept, near, struct_issues


def finish(kept, near):
    """Join survivors per (set, prop id, kind, reach), tag them for the QA dressing check, set clip/shadow flags."""
    groups = {}
    for i, it in kept:
        is_solid = i in near and not it['decor']
        groups.setdefault((it['set'], it['pid'], it['role'], it['kind'], is_solid, it['obj'].type == 'MESH'), []).append(it['obj'])
    out = []
    for (s, pid, role, kind, is_solid, is_mesh), objs in groups.items():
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
            if is_solid: o['solid'] = True; o.pop('noclip', None)
            else: o['noclip'] = True; o.pop('solid', None)
            if 'ceiling' in pid: o.visible_shadow = False
            out.append(o)
    return out


FRONT_SIDE = {'corridor': ('Corridor coral paint', 'Corridor teal paint', 'C2410C', ('ROOM 104', 'ROOM 106'), 'LAUNDRY >'),
         'lobby': ('Lobby gold paint', 'Lobby purple paint', '8A5A1A', ('MAIL ROOM', 'RA OFFICE'), 'STUDY LOUNGE >'),
         'exit': ('Exit sky paint', 'Exit blue paint', '0F3057', ('STAIRS', 'BIKE ROOM'), '< PARKING')}


def front_frame(name, center, w, h, frame_hex, inner_hex, depth=.05):
    x, y, z = center   # picture frame on the front wall (normal +Y)
    bx(name, (w, depth, h), (x, y, z), M(frame_hex, .4, .3), bev=.012); bx(name + ' art', (w - .12, .02, h - .12), (x, y + depth / 2 + .005, z), M(inner_hex, .6), bev=0)


def front_side(rnd):
    """2026-12-12: the near (camera) side of each hall -- floor, ceiling, side walls and a front wall with doors at y -12 --
    so reverse angles and kids' faces seen from the hole/back see a real dorm instead of blue void. Built AFTER the guard
    (actors never go there; the y -9 front cameras only look the other way) and kept as noclip decor."""
    made = []
    for S, x0, paint, ceil, panel, curtain, posters, wood, names in HALLS:
        side_m, front_m, wood_hex, doors, sign = FRONT_SIDE[S]
        fl = bpy.data.objects.get(S + ' floor'); flm = fl.active_material if fl else M(wood_hex, .7)
        mats = {n: bpy.data.materials.get(n) or M('CCCCCC') for n in (side_m, front_m)}
        env_collection(S); grp(S, 'front-side', 'wall_surface', 'far')
        n0 = len(ITEMS)
        bx('Front floor', (16, 5.4, .15), (x0, -9.65, -.09), flm, bev=0)
        for k in range(18): bx('Floor plank line', (13.8, .02, .004), (x0, -7.15 - k * .3, .002), M(jit(wood_hex, rnd, .04), .7), bev=0)
        bx('Front ceiling', (14.2, 5.2, .08), (x0, -9.6, 4.27), M(jit(ceil, rnd, .03), .85), bev=0)
        for i in range(4): bx('Front ceiling light', (.9, .9, .02), (x0 - 4.5 + i * 3, -9.6, 4.22), E(panel, 2.2), bev=0)
        for sx in (-1, 1): bx('Front side wall', (.2, 5.4, 4.3), (x0 + sx * 7, -9.6, 2.1), mats[side_m], bev=0)
        bx('Front wall', (14.2, .2, 4.3), (x0, -12.2, 2.1), mats[front_m], bev=0)
        bx('Front wainscot', (14.0, .03, .95), (x0, -12.08, .5), M(wood_hex, .6), bev=0)
        bx('Front chair rail', (14.0, .05, .06), (x0, -12.07, 1.0), M('FFFFFF', .5), bev=0)
        bx('Front crown', (14.0, .1, .12), (x0, -12.05, 4.12), M('FFFFFF', .5), bev=.02)
        for k, dx in enumerate((-3.6, 3.4)):
            x = x0 + dx
            bx('Front door', (1.1, .05, 2.2), (x, -12.07, 1.1), M(('3A86FF', 'E63946', 'FFB703', '2A9D8F')[(k + len(S)) % 4], .45), bev=.01)
            bx('Front door frame', (1.3, .08, .1), (x, -12.05, 2.25), M('FFFFFF', .5), bev=0)
            for jx in (-.6, .6): bx('Front door jamb', (.08, .08, 2.25), (x + jx, -12.05, 1.12), M('FFFFFF', .5), bev=0)
            sp('Front door handle', .05, (x + .38, -12.02, 1.05), M('C9A227', .3, .7), segs=8)
            bx('Front door plate', (.6, .02, .16), (x, -12.03, 1.75), M('FAFAFA', .3), bev=0)
            tx('Front door label', doors[k], (x, -12.015, 1.75), .075, M('1B1B1B', .5), rot=(math.pi / 2, 0, math.pi))
        front_frame('Front corkboard', (x0, -12.06, 2.1), 1.8, 1.0, 'FFFFFF', 'B5835A')
        for k in range(5):
            bx('Front flyer', (.26, .01, .34), (x0 - .6 + k * .3, -12.0, 2.1 + (k % 2) * .12), M(('FFD23F', 'FF70A6', '8AC926', '3A86FF', 'FFFFFF')[k], .6), bev=0)
        bx('Front sign', (1.6, .04, .3), (x0 + .2, -12.06, 3.35), M('1B1B1B', .5), bev=.01)
        tx('Front sign text', sign, (x0 + .2, -12.03, 3.35), .14, E('F4D35E', 3), rot=(math.pi / 2, 0, math.pi))
        for k in range(2): front_frame('Front poster', (x0 + (-6.0 if k == 0 else 5.9), -12.06, 2.3), .7, .95, 'FFFFFF', posters[k])
        plant_tall('Front plant', x0 - 5.2, -11.6, rnd); plant_tall('Front plant', x0 + 5.0, -11.6, rnd)
        bulb_line('Front bulbs', (x0 - 6.8, -12.0, 3.9), (x0 + 6.8, -12.0, 3.9), 14, rnd, sag=.15)
        plight('Front fill', (x0, -10.0, 3.7), 350, 'FFE8C8', radius=.4)
        for it in ITEMS[n0:]:
            o = it['obj']; tag(o, S, 'wall_surface' if 'wall' in o.name.lower() or 'floor' in o.name.lower() else 'wall_detail', 'front-side')
            o['env'] = True; o['noclip'] = True; o.pop('solid', None)
            if 'ceiling' in o.name.lower(): o.visible_shadow = False
            made.append(o)
    return made


def build(scene, shots, end, report):
    from . import env_ep36_plus

    rnd = random.Random(3611)
    ITEMS.clear(); VV.made()
    halls(rnd)
    wall_gradient(env_ep36_plus.WALL_PAINT)
    env_ep36_plus.build_decor()
    # Tune the gradient installed by ep36.py for the window and ceiling-hole views.
    world = scene.world.node_tree
    sky_color = world.nodes['Background'].inputs['Color']
    if sky_color.is_linked and sky_color.links[0].from_node.type == 'VALTORGB':
        colors = sky_color.links[0].from_node.color_ramp.elements
        colors[0].color = (*rig.srgb('62B5F5'), 1)
        colors[1].color = (*rig.srgb('2578E6'), 1)
    kept, near, issues = guard(scene, shots, end, report)
    objs = finish(kept, near)
    objs += front_side(rnd)  # after the guard: never in an actor path, never in front of a lens
    lights = env_ep36_plus.light_sets()
    objs += lights
    report_path = Path(report)
    with report_path.open('a', encoding='utf-8') as out:
        out.write('\nADDED DECOR KEPT (after the existing path and sightline guard):\n')
        for set_id, *_ in HALLS:
            count = sum(it['set'] == set_id and it['decor'] for _, it in kept)
            light_count = sum(light['qa_set'] == set_id for light in lights)
            out.write('  %s: %d pieces before joining, plus %d practical lights\n' %
                      (set_id, count, light_count))
    scene.frame_set(1)
    print('ENV built %d objects (%d struct issues); report %s' % (len(objs), len(issues), report), flush=True)
    return objs, issues
