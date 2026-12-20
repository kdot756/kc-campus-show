"""EP35 environment upgrade (brief6, Kendal 2026-12-11 08:12: "100x the environment").

Called ONCE from ep35.main() after cameras, extras, faces, HUD, lights and materials are final, so the approved v5
cameras, staging, motion, captions and HUD cannot change (nothing here touches an actor, camera or keyframe).

What it adds (Roblox-chunky, bevelled, saturated):
  vault     : ceiling with steel beams + strip lights, a lit inner vault chamber behind the round door (gold-bar shelves,
              money bags, red alarm glow) instead of the flat red card, deposit-box banks, storage racks with crates,
              wall pipes with valves/gauges, control panel, warning signs, CCTV, conduits, cage lamps, pillar capitals,
              hazard floor tape, walkway lines, drains, extinguisher.
  office    : drop ceiling with light panels, floating shelf + desk set (monitor, lamp, nameplate), curtains/valance,
              wall clock, poster, whiteboard, door with EXIT sign, painting, AC unit, campus map, corner plants,
              water cooler, floor lamp, warm practical lights.
  boardroom : coffered ceiling with light panels and a pendant bar, board-member portraits, world map, credenza set,
              laptops/notepads/glasses/pitcher/nameplate on the table, extra chairs, window mullions + city silhouettes,
              bookshelf, chart board, sconces, corner plants, rug border.
  streets   : (outside the office window and boardroom picture window) parked cars, crosswalk, curbs, benches, bins,
              hydrants, bike racks, bushes, flowers, poplars, house chimneys/dishes/flower boxes/porch lights/awnings,
              store rooftop units + planters + neon, rooftop kits on the skyline, two hazier far skyline layers, cumulus.
  materials : wall paints get a subtle floor-to-ceiling value gradient; prop colours jitter per instance.

Every piece passes guard() before it is kept:
  * removed if it comes within MARGIN of any actor part at any sampled frame (decor stays off character paths);
  * removed if it sits on a camera -> actor sightline (face/head/torso/legs of every on-screen actor) in any shot;
  * removed if a lens is inside it, right in front of it (< 1 m), or if it would fill > 15 % of a frame from < 2.5 m;
  * kept pieces within reach of an actor are marked 'solid' (no 'noclip'), so check_clipping really tests them.
Report: renders/EP35/env_guard.txt."""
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

VX, OX, BX = 0., 40., 80.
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


# ------------------------------------------------------------------ vault
def vault(rnd):
    _cur['coll'] = c = coll('EP35 ENV vault'); S = 'vault'
    steel = M('4A5A6A', .45, .6); dsteel = M('2E3A46', .5, .5); yellow = M('F2C230', .5); black = M('222222', .6)
    brass = M('D9A441', .35, .6); red = M('D62839', .45); copper = M('B87333', .35, .6); orange = M('F77F00', .5)
    # ceiling (doesn't cast shadows, so the existing key lights above it still light the room)
    grp(S, 'ceiling', 'wall_detail', 'struct')
    bx('Vault ceiling', (16.4, 17.2, .2), (VX, -2.3, 5.1), M('2F7A90', .7, 0, .5), bev=0)
    grp(S, 'ceiling-beams', 'wall_detail')
    for y in (-6.5, -3.5, -.5, 2.5): bx('Vault ceiling beam', (16.0, .32, .34), (VX, y, 4.83), M('5B8BA8', .45, .3), bev=.02)
    for x in (-4.0, 4.0): bx('Vault ceiling girder', (.3, 16.6, .26), (VX + x, -2.3, 4.87), M('5B8BA8', .45, .3), bev=.02)
    grp(S, 'ceiling-lights', 'wall_detail')
    for x in (-6.0, -2.0, 2.0, 6.0):
        for y in (-8.0, -5.0, -2.0, 1.0, 4.2):
            bx('Vault strip light', (2.0, .42, .05), (VX + x, y, 4.965), E('E6FAFF', 5.0), bev=0)
            bx('Vault strip housing', (2.12, .54, .03), (VX + x, y, 4.985), dsteel, bev=0)
    grp(S, 'ceiling-conduits', 'wall_detail')
    for x in (-7.45, 7.45):
        cy('Vault conduit', .07, 16.4, (VX + x, -2.3, 4.6), M('7C8B99', .4, .6), axis='Y', verts=10)
        cy('Vault conduit', .05, 16.4, (VX + x, -2.3, 4.42), M('C0392B', .5), axis='Y', verts=10)
    # inner vault chamber behind the round door (was a flat red emissive card)
    dark = bpy.data.objects.get('Vault behind dark')
    if dark: dark.hide_render = True; dark.hide_viewport = True
    grp(S, 'inner-vault', 'dressing', 'struct')
    bx('Inner vault floor', (4.8, 2.65, .15), (VX - 4, 9.33, -.09), M('2A2F3A', .6), bev=0)
    bx('Inner vault back', (5.2, .2, 5.0), (VX - 4, 10.6, 2.5), M('6A1222', .6, 0, .35), bev=0)
    for x in (-6.5, -1.5): bx('Inner vault side', (.2, 4.6, 5.0), (VX + x, 8.35, 2.5), M('4A1724', .6, 0, .28), bev=0)
    bx('Inner vault ceiling', (5.2, 4.8, .2), (VX - 4, 8.35, 5.1), M('2A1018', .7, 0, .2), bev=0)
    grp(S, 'inner-vault-gold', 'dressing')
    gold = M('F5C542', .25, .85, .35)
    for k, z in enumerate((.9, 1.8, 2.7)):
        bx('Inner vault shelf', (4.3, .55, .06), (VX - 4, 10.2, z), steel, bev=.01)
        for j in range(6):
            x0 = VX - 5.85 + j * .7; gz = z + .03
            for lvl, cnt in enumerate((3, 2, 1)):
                for i in range(cnt):
                    bx('Gold bar', (.26, .12, .085), (x0 + (i - (cnt - 1) / 2) * .27, 10.18, gz + .045 + lvl * .088), gold, bev=.012)
    for x in (-6.0, -2.0): bx('Inner vault upright', (.08, .55, 3.0), (VX + x, 10.2, 1.5), steel, bev=.01)
    for x, y in ((-5.9, 9.7), (-5.5, 10.0), (-2.2, 9.8)):
        sp('Money bag', .3, (VX + x, y, .3), M('C9A66B', .8), scale=(1, 1, 1.1), segs=10)
        cy('Money bag tie', .09, .14, (VX + x, y, .66), M('8D6E63', .8), verts=8)
        tx('Money bag sign', '$', (VX + x, y - .31, .36), .26, M('2E7D32', .6))
    grp(S, 'inner-vault-alarm', 'wall_detail')
    for x in (-6.38, -1.62): bx('Inner alarm strip', (.04, 4.2, .1), (VX + x, 8.35, 3.9), E('FF2D2D', 5), bev=0)
    for i in range(5): bx('Inner laser grid', (4.6, .02, .03), (VX - 4, 10.48, 3.4 + i * .3), E('FF4D4D', 4), rot=(0, (.18 if i % 2 else -.18), 0), bev=0)
    plight('inner vault red', (VX - 4, 9.0, 3.6), 450, 'FF3B3B', .4)
    # back wall: pipes with valves + gauges, control panel, signs, CCTV, alarm bell
    grp(S, 'wall-pipes', 'wall_detail')
    for x, m in ((-7.3, copper), (-6.65, M('C0392B', .45)), (2.75, copper), (5.05, M('2A9D8F', .45, .3))):
        cy('Wall pipe', .11, 5.0, (VX + x, 5.82, 2.5), m, verts=12)
        for z in (.6, 3.0): cy('Pipe bracket', .14, .08, (VX + x, 5.82, z), dsteel, verts=12)
        cy('Valve wheel', .22, .05, (VX + x, 5.66, 1.5), red, axis='Y', verts=14); cy('Valve hub', .06, .12, (VX + x, 5.68, 1.5), dsteel, axis='Y', verts=8)
        cy('Gauge', .14, .06, (VX + x, 5.68, 2.15), M('F5F5F5', .4), axis='Y', verts=14)
        bx('Gauge needle', (.02, .01, .11), (VX + x, 5.645, 2.17), black, rot=(0, .6, 0), bev=0)
    grp(S, 'control-panel', 'wall_detail')
    bx('Control panel', (1.3, .25, .9), (VX + 4.0, 5.85, 1.55), dsteel, bev=.03)
    bx('Control screen', (.5, .02, .3), (VX + 4.3, 5.72, 1.75), E('7FDBFF', 2.0), bev=0)
    for i in range(3):
        for j in range(3):
            bx('Control button', (.09, .03, .07), (VX + 3.55 + j * .16, 5.715, 1.85 - i * .17), E(('3BFF6E', 'FFD23B', 'FF3B3B')[(i + j) % 3], 3), bev=0)
    bx('Control lever base', (.2, .06, .12), (VX + 4.4, 5.71, 1.35), black, bev=0)
    grp(S, 'warning-signs', 'wall_detail')
    for x, z in ((-7.0, 3.3), (3.6, 3.05)):
        cy('Warning sign', .34, .03, (VX + x, 5.95, z), M('F2C230', .5, 0, .2), axis='Y', verts=3, rot=(0, -math.pi / 2, 0))
        tx('Warning mark', '!', (VX + x, 5.925, z - .07), .32, black)
    bx('Danger plate', (1.7, .04, .46), (VX - 6.8, 5.97, 2.25), M('C62828', .5, 0, .2), bev=.01)
    tx('Danger text', 'DANGER', (VX - 6.8, 5.945, 2.25), .26, M('FFFFFF', .5, 0, .5))
    tx('Level stencil', 'B2', (VX + 6.6, 5.97, 3.6), .9, M('F2C230', .5, 0, .25))
    grp(S, 'cctv', 'wall_detail')
    for x, y, yaw in ((-7.45, 5.55, .5), (7.45, 5.55, -.5), (7.6, -2.0, -1.2), (-7.6, -6.0, 1.2)):
        bx('CCTV body', (.24, .45, .2), (VX + x, y, 4.5), M('ECEFF1', .4), rot=(0, 0, yaw), bev=.02)
        sp('CCTV LED', .035, (VX + x + math.sin(yaw) * .1, y - math.cos(yaw) * .24, 4.47), E('FF2D2D', 6), segs=6)
    sp('Alarm bell', .18, (VX + 2.95, 5.9, 3.6), M('E53935', .35, .3), scale=(1, .55, 1), segs=12)
    # left wall: deposit-box banks, conduits, cage lamps, extinguisher, hazard band
    grp(S, 'deposit-banks', 'dressing')
    for k, y in enumerate((-9.3, -8.1, -6.9, -5.7, -4.5, -3.3, -2.1, -.9)):
        bx('Deposit bank', (.32, 1.15, 2.4), (VX - 7.74, y, 1.3), M(jit('8E9AAF', rnd, .03), .35, .7), bev=.02)
        for i in range(6):
            for j in (-1, 1):
                bx('Deposit door', (.03, .5, .3), (VX - 7.565, y + j * .28, .35 + i * .38), M(jit('D9A441', rnd, .04), .3, .7), bev=.006)
                cy('Deposit keyhole', .025, .02, (VX - 7.545, y + j * .28 + .16, .35 + i * .38), black, axis='X', verts=8)
    grp(S, 'wall-conduits-L', 'wall_detail')
    for z, m in ((2.85, M('7C8B99', .4, .6)), (3.05, M('F2C230', .5))): cy('Wall conduit', .05, 12.6, (VX - 7.83, -3.9, z), m, axis='Y', verts=10)
    for i in range(20): bx('Hazard band', (.03, .5, .14), (VX - 7.875, -9.75 + i * .5, 2.62), yellow if i % 2 else black, bev=0)
    grp(S, 'cage-lamps-side', 'wall_detail')
    for sx in (-1, 1):
        for y in (-8.0, -4.0, 0.0):
            cy('Cage lamp', .12, .26, (VX + sx * 7.74, y, 3.5), E('FFD27A', 5), verts=10)
            bx('Cage lamp guard', (.3, .3, .05), (VX + sx * 7.74, y, 3.66), dsteel, bev=0)
    grp(S, 'extinguisher', 'dressing')
    cy('Extinguisher', .1, .5, (VX - 7.7, 1.2, .95), M('E53935', .35, .2), verts=12)
    cy('Extinguisher top', .04, .1, (VX - 7.7, 1.2, 1.25), black, verts=8)
    bx('Extinguisher sign', (.02, .3, .3), (VX - 7.88, 1.2, 1.6), M('E53935', .5, 0, .3), bev=0)
    # right wall: storage racks with crates / boxes / bags / barrels
    grp(S, 'storage-racks', 'dressing')
    for k, y in enumerate((-9.2, -7.85, -6.5, -5.15, -3.8, -2.45)):
        for dy in (-.6, .6):
            for dx in (-.24, .24): bx('Rack upright', (.06, .06, 2.6), (VX + 7.58 + dx, y + dy, 1.3), orange, bev=0)
        for z in (.15, .85, 1.55, 2.25):
            bx('Rack shelf', (.55, 1.3, .05), (VX + 7.58, y, z), M('9AA5B1', .4, .5), bev=0)
            for i in range(rnd.randint(1, 3)):
                yy = y - .45 + i * .45; kind = rnd.random()
                if kind < .4: crate('Rack crate', (VX + 7.58, yy, z + .2), .36, rnd)
                elif kind < .65: bx('Rack box', (.4, .34, .3), (VX + 7.58, yy, z + .175), M(jit(('E9C46A', 'F4A261', '2A9D8F', 'E76F51')[rnd.randrange(4)], rnd), .7), bev=.02)
                elif kind < .85: cy('Rack barrel', .17, .4, (VX + 7.58, yy, z + .225), M(jit('1E5EFF', rnd), .45, .3), verts=12)
                else: sp('Rack bag', .2, (VX + 7.58, yy, z + .21), M('C9A66B', .8), scale=(1, 1, 1.1), segs=8)
    grp(S, 'archive-sign', 'wall_detail')
    tx('Archive sign', 'ARCHIVE B2', (VX + 7.86, -5.8, 3.4), .38, M('F2C230', .5, 0, .3), rot=RIGHT_FACING)
    # pillar capitals (top of the pillars only, out of reach)
    grp(S, 'pillar-capitals', 'dressing')
    for x, y in ((-2.4, 1.2), (2.4, 1.2), (-5.6, -6.2), (5.6, -6.2)):
        bx('Pillar capital', (1.1, 1.1, .2), (VX + x, y, 4.8), brass, bev=.03); bx('Pillar collar', (.94, .94, .12), (VX + x, y, 4.62), M('B5835A', .5), bev=.02)
    # floor: hazard tape around the door zone, walkway lines, drains, stencil
    grp(S, 'floor-markings', 'dressing', 'decal')
    for i in range(11):
        for yy in (4.6, 5.9):
            bx('Floor hazard tape', (.4, .12, .006), (VX - 6.0 + i * .42, yy, .004), yellow if i % 2 else black, bev=0)
    for i in range(4):
        for xx in (-6.2, -1.8): bx('Floor hazard tape', (.12, .4, .006), (VX + xx, 4.75 + i * .42, .004), yellow if i % 2 else black, bev=0)
    for xx in (-6.7, 6.7): bx('Walkway line', (.1, 14.5, .006), (VX + xx, -2.4, .004), yellow, bev=0)
    for x, y in ((VX, -6.6), (VX + 3.6, -3.0), (VX - 3.0, -4.0)):
        bx('Drain grate', (.6, .6, .006), (x, y, .004), M('2B2D42', .6, .4), bev=0)
        for i in range(4): bx('Drain slot', (.06, .5, .007), (x - .18 + i * .12, y, .0045), black, bev=0)
    tx('Floor stencil', 'VAULT ACCESS', (VX - 4.0, 3.7, .006), .34, M('F2C230', .6), rot=(0, 0, 0))


# ------------------------------------------------------------------ office
def office(rnd):
    _cur['coll'] = c = coll('EP35 ENV office'); S = 'office'
    wood = M('A0703C', .6); white = M('FFFFFF', .45); dark = M('263238', .5); brass = M('C9A227', .35, .6)
    grp(S, 'ceiling', 'wall_detail', 'struct')
    bx('Office ceiling', (14.2, 12.6, .2), (OX, -2.0, 4.3), M('F3E9DA', .8, 0, .32), bev=0)
    grp(S, 'ceiling-grid', 'wall_detail')
    for k in range(10): bx('Ceiling T-bar', (13.8, .05, .04), (OX, -7.2 + k * 1.2, 4.18), M('D8CDBE', .6), bev=0)
    for k in range(12): bx('Ceiling T-bar', (.05, 12.2, .04), (OX - 6.6 + k * 1.2, -2.0, 4.18), M('D8CDBE', .6), bev=0)
    grp(S, 'ceiling-lights', 'wall_detail')
    for x in (-4.8, -1.2, 2.4, 6.0):
        for y in (-4.8, -1.2, 2.4): bx('Ceiling light panel', (1.1, 1.1, .03), (OX + x - .6, y, 4.185), E('FFF6E0', 4.5), bev=0)
    bx('Office back crown', (14.0, .08, .14), (OX, 3.96, 4.12), white, bev=0)
    # back wall: floating shelf, wall shelves, clock, poster, curtains
    grp(S, 'floating-shelf', 'wall_detail')
    bx('Floating shelf', (2.8, .28, .05), (OX - 3.4, 3.86, 3.05), wood, bev=.01)
    p = books('Shelf book', OX - 4.7, 3.86, 3.075, 7, rnd)
    cy('Shelf trophy cup', .08, .18, (OX - 3.6, 3.86, 3.17), M('F5C542', .25, .85, .2), r2=.11, verts=12); cy('Shelf trophy base', .07, .06, (OX - 3.6, 3.86, 3.105), dark, verts=10)
    cy('Shelf plant pot', .09, .14, (OX - 2.9, 3.86, 3.145), M('E76F51', .6), verts=10); sp('Shelf plant', .14, (OX - 2.9, 3.86, 3.3), M('2D9C4A', .7), segs=8)
    sp('Shelf globe', .12, (OX - 2.35, 3.86, 3.22), M('1E88E5', .4), segs=12); cy('Shelf globe stand', .05, .05, (OX - 2.35, 3.86, 3.1), brass, verts=8)
    grp(S, 'corner-shelves', 'wall_detail')
    for z in (2.0, 2.7):
        bx('Corner wall shelf', (.9, .25, .04), (OX - 6.3, 3.87, z), wood, bev=.008)
        books('Corner book', OX - 6.7, 3.87, z + .02, 4, rnd)
        cy('Corner pot', .07, .12, (OX - 6.0, 3.87, z + .08), M(jit('F4A261', rnd), .6), verts=10); sp('Corner leaves', .11, (OX - 6.0, 3.87, z + .22), M('43AA8B', .7), segs=8)
    grp(S, 'wall-clock', 'wall_detail')
    cy('Clock rim', .3, .06, (OX + .75, 3.96, 3.3), dark, axis='Y', verts=20); cy('Clock face', .26, .02, (OX + .75, 3.92, 3.3), M('FFFDF5', .4, 0, .3), axis='Y', verts=20)
    bx('Clock hand', (.02, .01, .18), (OX + .75, 3.905, 3.36), dark, bev=0); bx('Clock hand', (.13, .01, .02), (OX + .81, 3.905, 3.3), dark, bev=0)
    grp(S, 'poster', 'wall_detail')
    framed('Poster', (OX + .75, 3.97, 2.05), .62, .82, '1D3557', 'FFB703')
    tx('Poster text', 'TEAM\nHALL', (OX + .75, 3.93, 2.05), .14, M('1D3557', .5))
    grp(S, 'curtains', 'wall_detail')
    cur = M('8E2C48', .8)
    for x in (OX + 1.42, OX + 6.38): bx('Curtain', (.32, .1, 2.95), (x, 3.88, 2.33), cur, bev=.03); bx('Curtain tie', (.36, .12, .06), (x, 3.86, 1.6), brass, bev=0)
    bx('Curtain valance', (5.4, .14, .32), (OX + 3.9, 3.86, 3.76), cur, bev=.03)
    for i in range(4): bx('Window blind', (4.5, .04, .035), (OX + 3.9, 3.97, 3.38 + i * .055), M('F5F5F5', .5), bev=0)
    for x in (OX + 2.0, OX + 5.8):
        cy('Sill cactus pot', .09, .14, (x, 3.9, .96), M('E76F51', .6), verts=10); cy('Sill cactus', .06, .24, (x, 3.9, 1.15), M('2E7D32', .7), verts=10)
    # left wall: door + EXIT sign, whiteboard, diplomas
    grp(S, 'door', 'wall_detail')
    for dy in (-.58, .58): bx('Door frame jamb', (.12, .1, 2.3), (OX - 6.88, -5.8 + dy, 1.15), white, bev=.01)
    bx('Door frame head', (.12, 1.26, .1), (OX - 6.88, -5.8, 2.33), white, bev=.01)
    bx('Door panel', (.06, 1.04, 2.24), (OX - 6.9, -5.8, 1.12), M('8B5A2B', .55), bev=.015)
    for z in (.6, 1.6): bx('Door inset', (.02, .8, .7), (OX - 6.86, -5.8, z), M('7A4A21', .6), bev=0)
    sp('Door knob', .05, (OX - 6.84, -5.42, 1.0), brass, segs=8)
    bx('Exit sign', (.06, .5, .2), (OX - 6.86, -5.8, 2.6), E('2ECC71', 3), bev=0); tx('Exit text', 'EXIT', (OX - 6.82, -5.8, 2.6), .12, M('FFFFFF', .5, 0, 1), rot=LEFT_FACING)
    grp(S, 'whiteboard', 'wall_detail')
    bx('Whiteboard frame', (.06, 2.2, 1.3), (OX - 6.86, -2.6, 1.65), M('B0BEC5', .3, .6), bev=.01)
    bx('Whiteboard', (.02, 2.08, 1.18), (OX - 6.82, -2.6, 1.65), M('FAFAFA', .2, 0, .3), bev=0)
    for i, (col, z, w) in enumerate((('E53935', 2.0, 1.1), ('1E88E5', 1.8, .8), ('43A047', 1.6, 1.3), ('1E88E5', 1.4, .6))):
        bx('Whiteboard scribble', (.005, w, .045), (OX - 6.807, -2.95 + w / 2, z), M(col, .5), bev=0)
    bx('Whiteboard tray', (.12, 1.6, .04), (OX - 6.8, -2.6, 1.02), M('B0BEC5', .3, .6), bev=0)
    grp(S, 'diplomas', 'wall_detail')
    for y in (-4.1, -.2):
        framed('Diploma', (OX - 6.87, y, 2.75), .55, .42, '3E2723', 'FFF8E1', face='XL')
    # right wall: painting, shelf, AC unit, campus map
    grp(S, 'painting', 'wall_detail')
    bx('Painting frame', (.05, 1.6, 1.0), (OX + 6.86, -.6, 2.35), M('C9A227', .35, .6), bev=.015)
    bx('Painting sky', (.02, 1.46, .5), (OX + 6.83, -.6, 2.58), M('64B5F6', .6, 0, .3), bev=0)
    bx('Painting hill', (.02, 1.46, .38), (OX + 6.83, -.6, 2.08), M('66BB6A', .6, 0, .3), bev=0)
    sp('Painting sun', .12, (OX + 6.83, -.2, 2.62), M('FFD54F', .5, 0, .8), scale=(.15, 1, 1), segs=10)
    grp(S, 'fridge-shelf', 'wall_detail')
    bx('Fridge wall shelf', (.28, 1.0, .04), (OX + 6.76, 2.2, 1.6), wood, bev=.008)
    books('Fridge shelf book', OX + 6.76, 1.8, 1.62, 4, rnd, axis='Y')
    cy('Fridge shelf pot', .08, .13, (OX + 6.76, 2.5, 1.685), M('F4A261', .6), verts=10); sp('Fridge shelf leaves', .13, (OX + 6.76, 2.5, 1.84), M('2D9C4A', .7), segs=8)
    grp(S, 'ac-unit', 'wall_detail')
    bx('AC unit', (.26, 1.0, .34), (OX + 6.77, -4.0, 3.65), M('F5F5F5', .4), bev=.03)
    for i in range(4): bx('AC vent slat', (.02, .9, .02), (OX + 6.635, -4.0, 3.55 + i * .05), M('B0BEC5', .5), bev=0)
    sp('AC LED', .02, (OX + 6.635, -3.6, 3.76), E('3BFF6E', 6), segs=6)
    grp(S, 'campus-map', 'wall_detail')
    framed('Campus map', (OX + 6.87, -3.9, 2.1), 1.2, .8, '264653', 'A5D6A7', face='XR')
    for dy, dz, col in ((-.25, .1, '1E88E5'), (.15, -.1, 'E9C46A'), (.3, .18, 'E76F51')): bx('Map block', (.01, .22, .16), (OX + 6.835, -3.9 + dy, 2.1 + dz), M(col, .6), bev=0)
    # floor: corner plants, water cooler, bin, floor lamp, desk set, rug border
    grp(S, 'corner-plants', 'dressing')
    plant_tall('Office corner plant', OX - 6.0, -6.6, rnd); plant_tall('Office corner plant', OX + 6.0, -6.6, rnd, pot='2A9D8F')
    grp(S, 'water-cooler', 'dressing')
    bx('Office cooler', (.4, .4, 1.0), (OX + 6.3, -3.0, .5), M('F1FAEE', .4), bev=.03); cy('Office cooler jug', .17, .42, (OX + 6.3, -3.0, 1.21), M('90E0EF', .15, 0, .25), verts=14)
    for dz in (.0, .03): cy('Office cooler cups', .04, .1, (OX + 6.3, -2.74, .75 + dz), M('FFFFFF', .5), verts=8)
    grp(S, 'waste-bin', 'dressing')
    cy('Office bin', .17, .36, (OX - 4.1, 3.6, .18), M('78909C', .4, .5), r2=.2, verts=12)
    grp(S, 'floor-lamp', 'dressing')
    cy('Floor lamp base', .17, .04, (OX + 5.4, 1.05, .02), dark, verts=12); cy('Floor lamp pole', .025, 1.6, (OX + 5.4, 1.05, .82), brass, verts=8)
    cy('Floor lamp shade', .26, .3, (OX + 5.4, 1.05, 1.72), E('FFE0A3', 1.6), r2=.17, verts=14)
    plight('office floor lamp', (OX + 5.4, 1.05, 1.6), 60, 'FFC872', .2)
    grp(S, 'desk-set', 'dressing')
    cy('Monitor stand', .08, .02, (OX - 3.25, 2.72, .805), dark, verts=10); bx('Monitor neck', (.04, .04, .22), (OX - 3.25, 2.74, .92), dark, bev=0)
    bx('Monitor', (.64, .05, .4), (OX - 3.25, 2.74, 1.15), dark, bev=.012); bx('Monitor screen', (.58, .01, .34), (OX - 3.25, 2.71, 1.15), E('9BD8FF', 1.2), bev=0)
    bx('Keyboard', (.42, .14, .025), (OX - 3.42, 2.13, .808), M('37474F', .5), bev=.005)
    cy('Banker lamp base', .07, .03, (OX - 2.15, 2.72, .81), brass, verts=10); cy('Banker lamp stem', .015, .25, (OX - 2.15, 2.72, .95), brass, verts=6)
    cy('Banker lamp shade', .1, .32, (OX - 2.15, 2.65, 1.08), M('1B5E20', .3, .2, .4), axis='X', verts=12)
    bx('Paper stack', (.24, .3, .05), (OX - 2.45, 2.62, .82), M('FAFAFA', .6), bev=0)
    cy('Pen cup', .04, .1, (OX - 3.75, 2.55, .845), M('E63946', .5), verts=10)
    bx('Nameplate', (.42, .05, .1), (OX - 2.8, 1.98, .84), M('3E2723', .4), bev=.008); tx('Nameplate text', 'MR. M', (OX - 2.8, 1.953, .84), .07, M('F5C542', .3, .8, .5))
    grp(S, 'rug-border', 'dressing', 'decal')
    gold = M('F2C14E', .6)
    for y in (-.86, 2.06): bx('Rug border', (3.96, .1, .006), (OX, y, .019), gold, bev=0)
    for x in (-1.96, 1.96): bx('Rug border', (.1, 2.82, .006), (OX + x, .6, .019), gold, bev=0)
    for sx in (-1, 1): plight('office sconce %d' % sx, (OX + (-5.6 if sx < 0 else -.2), 3.7, 2.6), 35, 'FFC872', .12)


# ------------------------------------------------------------------ boardroom
def boardroom(rnd):
    _cur['coll'] = c = coll('EP35 ENV boardroom'); S = 'boardroom'
    gold = M('E9C46A', .35, .45); dark = M('263238', .5); wood = M('8C5A2B', .55); white = M('FFFFFF', .45)
    grp(S, 'ceiling', 'wall_detail', 'struct')
    bx('Board ceiling', (14.2, 12.6, .2), (BX, -2.0, 4.3), M('F4F1EA', .8, 0, .32), bev=0)
    grp(S, 'ceiling-coffers', 'wall_detail')
    for y in (-6.0, -3.0, 0.0, 3.0): bx('Coffer beam', (14.0, .25, .18), (BX, y, 4.11), gold, bev=.02)
    for x in (-4.0, 0.0, 4.0): bx('Coffer beam', (.25, 12.4, .18), (BX + x, -2.0, 4.11), gold, bev=.02)
    grp(S, 'ceiling-lights', 'wall_detail')
    for x in (-5.45, -2.0, 2.0, 5.45):
        for y in (-4.5, -1.5, 1.5): bx('Coffer light', (1.9 if abs(x) < 3 else 1.4, 1.6, .03), (BX + x, y, 4.185), E('FFF4E0', 4.5), bev=0)
    grp(S, 'pendant', 'wall_detail')
    for x in (-1.2, 1.2): cy('Pendant rod', .015, .72, (BX + x, 1.5, 3.83), dark, verts=6)
    bx('Pendant bar', (3.0, .24, .1), (BX, 1.5, 3.42), dark, bev=.02); bx('Pendant glow', (2.9, .18, .02), (BX, 1.5, 3.365), E('FFF0D0', 4), bev=0)
    plight('board pendant', (BX, 1.5, 3.2), 90, 'FFE6B0', .3)
    # back wall: board-member portraits, world map, credenza set
    grp(S, 'portraits', 'wall_detail')
    for i, (x, bg, skin, suit) in enumerate(((-6.6, '5C6BC0', 'C68642', '263238'), (-5.8, '26A69A', 'F1C27D', '4E342E'), (-5.0, 'AB47BC', '8D5524', '1A237E'))):
        bx('Portrait frame', (.6, .05, .74), (BX + x, 3.97, 2.7), gold, bev=.012); bx('Portrait bg', (.48, .02, .62), (BX + x, 3.94, 2.7), M(bg, .6, 0, .2), bev=0)
        bx('Portrait shoulders', (.36, .015, .16), (BX + x, 3.925, 2.47), M(suit, .6), bev=0); bx('Portrait head', (.2, .015, .2), (BX + x, 3.925, 2.68), M(skin, .6), bev=0)
    grp(S, 'world-map', 'wall_detail')
    framed('World map', (BX + 5.75, 3.97, 2.65), 1.4, .9, '3E2723', '4FC3F7')
    for dx, dz, w, h in ((-.4, .1, .3, .3), (-.3, -.15, .15, .2), (.05, .12, .3, .2), (.1, -.12, .15, .24), (.42, .05, .2, .25)):
        bx('Map continent', (w, .01, h), (BX + 5.75 + dx, 3.935, 2.65 + dz), M('66BB6A', .6), bev=0)
    grp(S, 'credenza-set', 'dressing')
    cy('Credenza pitcher', .09, .26, (BX + 3.1, 3.6, .93), M('B3E5FC', .1, 0, .3), verts=14)
    for i in range(3): cy('Credenza glass', .045, .12, (BX + 3.35 + i * .12, 3.55, .86), M('E1F5FE', .1, 0, .3), verts=10)
    books('Credenza book', BX + 3.9, 3.62, .8, 5, rnd)
    cy('Credenza pot', .1, .16, (BX + 4.3, 3.6, .88), M('E76F51', .6), verts=10); sp('Credenza leaves', .17, (BX + 4.3, 3.6, 1.08), M('2D9C4A', .7), segs=8)
    # table set (kept clear of the trophy spot at x-0.4 and Dean's hands)
    grp(S, 'table-set', 'dressing')
    for x, y, yaw in ((1.25, 1.15, 0.0), (-1.35, 1.85, math.pi)):
        bx('Laptop base', (.36, .26, .02), (BX + x, y, .806), M('B0BEC5', .3, .6), rot=(0, 0, yaw), bev=.004)
        sgn = 1 if yaw == 0 else -1
        bx('Laptop lid', (.36, .02, .25), (BX + x, y + sgn * .14, .93), M('90A4AE', .3, .6), rot=(-sgn * .3, 0, yaw), bev=.004)
        bx('Laptop screen', (.32, .005, .21), (BX + x, y + sgn * .125, .93), E('9BD8FF', 1.1), rot=(-sgn * .3, 0, yaw), bev=0)
    for x, y in ((.8, .95), (1.55, 1.85), (-1.3, 1.05)): bx('Notepad', (.21, .3, .012), (BX + x, y, .801), M('FFF59D', .7), bev=0)
    for x, y in ((1.65, 1.05), (-1.55, 1.0), (1.0, 1.9)): cy('Water glass', .045, .13, (BX + x, y, .86), M('E1F5FE', .1, 0, .3), verts=10)
    cy('Table pitcher', .09, .26, (BX + .9, 1.6, .925), M('B3E5FC', .1, 0, .3), verts=14)
    bx('Dean nameplate', (.5, .05, .1), (BX + .4, 2.02, .84), M('3E2723', .4), bev=.008); tx('Dean nameplate text', 'DEAN VANCE', (BX + .4, 1.993, .84), .065, M('F5C542', .3, .8, .5))
    grp(S, 'extra-chairs', 'dressing')
    ch = M('1B263B', .5)
    for x in (-2.0, 2.2):
        bx('Board chair seat', (.5, .5, .1), (BX + x, 2.62, .45), ch, bev=.02); bx('Board chair back', (.5, .08, .6), (BX + x, 2.85, .85), ch, bev=.02)
        cy('Board chair post', .04, .4, (BX + x, 2.62, .2), M('C0C6CC', .3, .7), verts=8)
    for sx in (-1, 1):
        x = BX + sx * 2.3
        bx('Board chair seat', (.5, .5, .1), (x, 1.5, .45), ch, bev=.02); bx('Board chair back', (.08, .5, .6), (x + sx * .23, 1.5, .85), ch, bev=.02)
        cy('Board chair post', .04, .4, (x, 1.5, .2), M('C0C6CC', .3, .7), verts=8)
    # side walls: window trim + city silhouettes, bookshelf, chart board, sconces
    grp(S, 'window-trim', 'wall_detail')
    for sx in (-1, 1):
        x = BX + sx * 6.86
        for y in (1.2, -2.4):
            bx('Board sill', (.18, 1.6, .06), (x - sx * .04, y, 1.17), white, bev=.01)
            bx('Board mullion', (.04, 1.4, .05), (x - sx * .03, y, 2.3), gold, bev=0)
            for i, (dy, h) in enumerate(((-.5, .5), (-.25, .8), (.05, .6), (.3, .95), (.52, .45))):
                bx('Board city silhouette', (.01, .22, h), (x - sx * .02, y + dy, 1.2 + h / 2), E('A8503A', 1.3), bev=0)
            for dy in (-.82, .82): bx('Board curtain', (.08, .26, 2.5), (x - sx * .06, y + dy, 2.3), M('8E2C48', .8), bev=.02)
    grp(S, 'bookshelf', 'dressing')
    bx('Board bookcase', (.42, 1.8, 2.4), (BX - 6.68, -5.6, 1.2), wood, bev=.02)
    for z in (.3, .9, 1.5, 2.1):
        bx('Board bookcase shelf', (.38, 1.7, .04), (BX - 6.66, -5.6, z), M('6D4C41', .6), bev=0)
        books('Board book', BX - 6.6, -6.4, z + .02, 9, rnd, axis='Y', depth=.25)
    grp(S, 'chart-board', 'wall_detail')
    bx('Chart board', (.05, 1.8, 1.2), (BX + 6.86, -5.6, 1.9), M('FAFAFA', .3, 0, .3), bev=.01)
    for i, (h, col) in enumerate(((.35, '1E88E5'), (.55, '43A047'), (.75, 'FB8C00'), (.95, 'E53935'))):
        bx('Chart bar', (.01, .22, h), (BX + 6.83, -6.2 + i * .38, 1.4 + h / 2), M(col, .5), bev=0)
    tx('Chart title', 'Q4 HOUSING', (BX + 6.83, -5.6, 2.35), .12, M('263238', .5), rot=RIGHT_FACING)
    grp(S, 'sconces', 'wall_detail')
    for sx in (-1, 1):
        x = BX + sx * 6.82
        bx('Sconce plate', (.05, .18, .3), (x + sx * .03, -.6, 2.7), gold, bev=.01); cy('Sconce glow', .09, .22, (x - sx * .05, -.6, 2.78), E('FFD9A0', 4), verts=12)
        plight('board sconce %d' % sx, (x - sx * .25, -.6, 2.8), 30, 'FFC872', .12)
    grp(S, 'corner-plants', 'dressing')
    plant_tall('Board corner plant', BX - 6.0, -6.6, rnd, pot='F4A261'); plant_tall('Board corner plant', BX + 6.0, -6.6, rnd, pot='264653')
    grp(S, 'rug-border', 'dressing', 'decal')
    r = M('9C2C2C', .7)
    for y in (-.56, 2.96): bx('Board rug border', (4.96, .12, .006), (BX, y, .019), r, bev=0)
    for x in (-2.44, 2.44): bx('Board rug border', (.12, 3.52, .006), (BX + x, 1.2, .019), r, bev=0)


# ------------------------------------------------------------------ streets outside the windows
def street(S, cx, seed, keep=None, y0=9.0, z=-.6, width=26):
    _cur['coll'] = c = coll('EP35 ENV streets'); grp(S, 'street-dressing', 'wall_detail', 'far')
    rnd = random.Random(seed); ok = lambda x: not keep or not (keep[0] <= x <= keep[1])
    VV.crosswalk(c, cx - 9.5, y0, z); VV.curb(c, cx - 26, cx + 26, y0 - 3.0, z); VV.curb(c, cx - 26, cx + 26, y0 + 3.0, z)
    cols = ('E63946', '1E88E5', 'FFD23F', 'F4F1DE', '2A9D8F', 'FF7A00')
    for i, (x, lane) in enumerate(((cx - 13.5, -1.6), (cx - 6.0, 1.6), (cx + 1.0, -1.6), (cx + 8.5, 1.6), (cx + 14.0, -1.6))):
        if ok(x): VV.car(c, x, y0 + lane, z, cols[(i + seed) % len(cols)])
    for x in (cx - 7.0, cx + 5.0): VV.bench(c, x, y0 + 4.0, z + .12)
    for x in (cx - 5.2, cx + 9.0): VV.trash_can(c, x, y0 + 3.6, z + .12)
    VV.hydrant(c, cx + 2.2, y0 + 3.4, z + .12); VV.bike_rack(c, cx - 14.0, y0 + 3.9, z + .12)
    for x in (cx - 11.0, cx + 11.5):
        if ok(x): VV.hydrant(c, x, y0 - 3.4, z + .12)
    for k in range(9):
        x = cx - 20 + k * 5 + rnd.uniform(-1, 1)
        if ok(x): VV.bush(c, x, y0 + 4.5, z, rnd.uniform(.8, 1.2), ('2FA84F', '1E9E5A', '43AA8B')[k % 3], seed + k)
    for k in range(4): VV.flowers(c, cx - 18 + k * 9, cx - 15.5 + k * 9, y0 + 4.95, z, seed + k)
    for k in range(6): VV.poplar(c, cx - 22 + k * 8.5 + rnd.uniform(-1, 1), y0 + 12.5 + (k % 2) * 9, z, rnd.uniform(1.0, 1.4), ('1E9E5A', '3BB273', '0FA958')[k % 3])
    for k, o in enumerate(sorted((o for o in bpy.data.objects if o.name.startswith('House wall') and abs(o.location.x - cx) < 18 and y0 + 5 < o.location.y < y0 + 30), key=lambda o: o.name)):
        VV.house_extras(c, o, seed=seed + k)
    for o in bpy.data.objects:
        if o.name.startswith('Store wall') and abs(o.location.x - cx) < 6 and abs(o.location.y - (y0 + 8)) < 2: VV.store_extras(c, o, seed)
    for k, o in enumerate(sorted((o for o in bpy.data.objects if o.name.startswith('Skyline tower') and abs(o.location.x - cx) < 40 and abs(o.location.y - (y0 + 60)) < 6), key=lambda o: o.name)):
        if k % 2 == 0: VV.rooftop_kit(c, o.location.x, o.location.y, o.location.z + o.dimensions.z / 2, o.dimensions.x, o.dimensions.y, seed + k)
    VV.skyline_layer(c, cx, y0 + 92, z - 1, 150, seed + 1, haze=.42, hmin=12, hmax=36)
    VV.skyline_layer(c, cx, y0 + 128, z - 1, 200, seed + 2, haze=.68, hmin=18, hmax=48)
    for k in range(3): VV.cloud_cluster(c, cx - 30 + k * 30 + rnd.uniform(-6, 6), y0 + 140 + k * 6, z + 24 + rnd.uniform(0, 10), rnd.uniform(1.0, 1.4), seed + k)
    take_vivid('far')


# ------------------------------------------------------------------ guard: keep only what is safe for the approved v5 cameras/motion
REGIONS = {'vault': (-9.5, 9.5, -12.5, 11.5, -.5, 6.5), 'office': (31.5, 48.5, -10.0, 8.5, -1.0, 6.0), 'boardroom': (71.5, 88.5, -10.0, 5.0, -.5, 5.5)}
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
            if d[i] < 1.0 and front > .3: mark(i, 'within 1 m in front of %s f%d' % (s['camera'], f)); continue
            cs = [world_to_camera_view(scene, cam, Vector((x, y, z))) for x in (lo[i][0], hi[i][0]) for y in (lo[i][1], hi[i][1]) for z in (lo[i][2], hi[i][2])]
            if all(v.z > 0 for v in cs):
                x0, x1 = max(0, min(v.x for v in cs)), min(1, max(v.x for v in cs)); y0, y1 = max(0, min(v.y for v in cs)), min(1, max(v.y for v in cs))
                if x1 > x0 and y1 > y0 and (x1 - x0) * (y1 - y0) > .15: mark(i, 'fills %.0f%% of %s f%d' % (100 * (x1 - x0) * (y1 - y0), s['camera'], f))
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
    lines = ['EP35 env guard: %d pieces built, %d removed, %d kept (%d within %.1f m of an actor -> solid for check_clipping)' % (len(items), len(removed), len(kept), len([i for i, _ in kept if i in near]), reach),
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
    rnd = random.Random(3511)
    ITEMS.clear(); VV.made()
    vault(rnd); office(rnd); boardroom(rnd)
    street('office', OX + 3.9, 351, keep=(OX + 1.6, OX + 6.4)); street('boardroom', BX, 361)
    wall_gradient([('Vault wall teal', 5.0), ('Vault side paint', 5.0), ('Office mustard paint', 4.2), ('Office cream paint', 4.2),
                   ('Board deep blue paint', 4.2), ('Board ocean paint', 4.2)])
    kept, near, issues = guard(scene, shots, end, report)
    objs = finish(kept, near)
    scene.frame_set(1)
    print('ENV built %d objects (%d struct issues); report %s' % (len(objs), len(issues), report), flush=True)
    return objs, issues
