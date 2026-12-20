"""Miller Hall finishes and move-out dressing for the three EP36 sets."""
import math
import random
from dataclasses import dataclass

import bmesh

from . import rig, vivid as VV
from .env_ep36 import (
    E, HALLS, M, _obj, books, box_stack, bx, cy, env_collection, grp, hand_truck, plant_tall,
    plight, sp, suitcase, take_vivid, tx,
)
from .util import mat


WALL_PAINT = (
    ('Corridor teal paint', '084B4A', '188372', '62BBA3'),
    ('Corridor coral paint', '92372C', 'D36042', 'F1A685'),
    ('Lobby purple paint', '352151', '694298', 'B192CE'),
    ('Lobby gold paint', '895018', 'CE922F', 'F2C973'),
    ('Exit blue paint', '112E59', '2462A3', '679CD7'),
    ('Exit sky paint', '16527D', '3A8FBD', '88C5E2'),
)


@dataclass(frozen=True)
class Palette:
    ink: str
    accent: str
    foil: str
    tile_dark: str
    tile_light: str
    lamp: str


PALETTES = {
    'corridor': Palette('133B42', '178778', 'F7AD49', '71350E', 'B86A27', 'FFCA8A'),
    'lobby': Palette('38294F', '7849AD', 'F4C35B', '280D38', 'D8B077', 'FFD998'),
    'exit': Palette('133D63', '206EA8', 'B8D85A', '071B40', 'BB8019', '9DDCFF'),
}
PAPER = 'FFF3D9'
BRASS = 'D49B55'
SET_ACCENTS = {
    'corridor': (-5.94, -2.80, 'FFB879'),
    'lobby': (-5.88, -4.55, 'D9A5FF'),
    'exit': (5.94, -5.04, '86D8FF'),
}


@dataclass(frozen=True)
class Wall:
    """Local panel coordinates. U reads left to right when facing the wall."""

    x: float
    face: str

    @property
    def angle(self):
        return {'back': 0, 'front': math.pi, 'left': math.pi / 2, 'right': -math.pi / 2}[self.face]

    def point(self, u, z, depth):
        offsets = {
            'back': (u, 3.967 - depth),
            'front': (-u, -12.032 + depth),
            'left': (-6.878 + depth, u),
            'right': (6.878 - depth, -u),
        }
        dx, y = offsets[self.face]
        return self.x + dx, y, z

    def panel(self, name, u, z, width, height, depth, material, thickness=.022):
        return bx(name, (width, thickness, height), self.point(u, z, depth), material,
                  rot=(0, 0, self.angle), bev=.008)

    def text(self, name, value, u, z, size, material, depth=.077):
        return tx(name, value, self.point(u, z, depth), size, material,
                  rot=(math.pi / 2, 0, self.angle))

    def graphic(self, name, points, depth, material):
        bm = bmesh.new()
        bm.faces.new([bm.verts.new(self.point(u, z, depth)) for u, z in points])
        return _obj('ENV ' + name, bm, (0, 0, 0), (0, 0, 0), material)


def begin(set_id, prop_id, role='wall_detail', kind='prop'):
    grp(set_id, prop_id, role, kind, decor=True)


def floor_tiles(palette):
    """Lay square terrazzo with narrow joints, aligned across both floor fields."""
    material = mat('ENV inset terrazzo ' + palette.ink, rig.srgb(palette.tile_dark), rough=.44)
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    if nodes.get('Terrazzo squares'):
        return material
    coords = nodes.new('ShaderNodeNewGeometry')
    checker = nodes.new('ShaderNodeTexChecker')
    checker.name = 'Terrazzo squares'
    checker.inputs['Color1'].default_value = (*rig.srgb(palette.tile_dark), 1)
    checker.inputs['Color2'].default_value = (*rig.srgb(palette.tile_light), 1)
    checker.inputs['Scale'].default_value = 1 / .85

    grout = nodes.new('ShaderNodeTexBrick')
    grout.offset = 0
    grout.inputs['Scale'].default_value = 1
    grout.inputs['Brick Width'].default_value = .85
    grout.inputs['Row Height'].default_value = .85
    grout.inputs['Mortar Size'].default_value = .01
    grout.inputs['Mortar Smooth'].default_value = .007

    grain = nodes.new('ShaderNodeTexVoronoi')
    grain.inputs['Scale'].default_value = 68
    specks = nodes.new('ShaderNodeMath')
    specks.operation = 'LESS_THAN'
    specks.inputs[1].default_value = .17
    fleck_tint = nodes.new('ShaderNodeMath')
    fleck_tint.operation = 'MULTIPLY'
    fleck_tint.inputs[1].default_value = .44
    terrazzo = nodes.new('ShaderNodeMixRGB')
    terrazzo.inputs[2].default_value = (*rig.srgb('B69A7C'), 1)
    seams = nodes.new('ShaderNodeMixRGB')
    seams.inputs[2].default_value = (*rig.srgb(palette.ink), 1)

    links.new(coords.outputs['Position'], checker.inputs['Vector'])
    links.new(coords.outputs['Position'], grout.inputs['Vector'])
    links.new(coords.outputs['Position'], grain.inputs['Vector'])
    links.new(grain.outputs['Distance'], specks.inputs[0])
    links.new(specks.outputs[0], fleck_tint.inputs[0])
    links.new(fleck_tint.outputs[0], terrazzo.inputs[0])
    links.new(checker.outputs['Color'], terrazzo.inputs[1])
    links.new(grout.outputs['Fac'], seams.inputs[0])
    links.new(terrazzo.outputs[0], seams.inputs[1])
    surface = nodes.get('Principled BSDF')
    surface.inputs['Specular IOR Level'].default_value = .27
    links.new(seams.outputs[0], surface.inputs['Base Color'])
    return material


def oak_floor(palette):
    """Stagger the board joints and stretch the grain along the length of the hall."""
    material = mat('ENV corridor honey oak', rig.srgb(palette.tile_dark), rough=.46)
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    if nodes.get('Oak boards'):
        return material

    coords = nodes.new('ShaderNodeNewGeometry').outputs['Position']
    axes = nodes.new('ShaderNodeSeparateXYZ')
    along_hall = nodes.new('ShaderNodeCombineXYZ')
    boards = nodes.new('ShaderNodeTexBrick')
    boards.name = 'Oak boards'
    boards.offset = .5
    boards.offset_frequency = 2
    boards.inputs['Scale'].default_value = 1
    boards.inputs['Brick Width'].default_value = 2.35
    boards.inputs['Row Height'].default_value = .34
    boards.inputs['Mortar Size'].default_value = .005
    boards.inputs['Mortar Smooth'].default_value = .003
    boards.inputs['Color1'].default_value = (*rig.srgb(palette.tile_dark), 1)
    boards.inputs['Color2'].default_value = (*rig.srgb(palette.tile_light), 1)
    boards.inputs['Mortar'].default_value = (*rig.srgb('3B210F'), 1)
    streaks = nodes.new('ShaderNodeVectorMath')
    streaks.operation = 'MULTIPLY'
    streaks.inputs[1].default_value = (5., .38, 1.)
    grain = nodes.new('ShaderNodeTexNoise')
    grain.inputs['Scale'].default_value = 3.0
    grain.inputs['Detail'].default_value = 2.0
    glaze = nodes.new('ShaderNodeMixRGB')
    glaze.blend_type = 'MULTIPLY'
    glaze.inputs[0].default_value = .25
    surface = nodes.get('Principled BSDF')
    surface.inputs['Specular IOR Level'].default_value = .28

    links.new(coords, axes.inputs[0])
    links.new(axes.outputs['Y'], along_hall.inputs['X'])
    links.new(axes.outputs['X'], along_hall.inputs['Y'])
    links.new(along_hall.outputs[0], boards.inputs['Vector'])
    links.new(coords, streaks.inputs[0])
    links.new(streaks.outputs['Vector'], grain.inputs['Vector'])
    links.new(boards.outputs['Color'], glaze.inputs[1])
    links.new(grain.outputs['Fac'], glaze.inputs[2])
    links.new(glaze.outputs[0], surface.inputs['Base Color'])
    return material


def floor_details(set_id, x, p):
    corridor = set_id == 'corridor'
    begin(set_id, 'oak-floor' if corridor else 'terrazzo', 'dressing', 'decal')
    material = oak_floor(p) if corridor else floor_tiles(p)
    for y, length in ((-1.5, 11.0), (-9.5, 5.0)):
        bx('Oak plank field' if corridor else 'Terrazzo field',
           (13.78, length, .002), (x, y, .006), material, bev=0)

    begin(set_id, 'floor-border', 'dressing', 'decal')
    border = M('392316' if corridor else p.ink, .55)
    for y, length in ((-1.5, 10.94), (-9.62, 5.19)):
        for s in (-1, 1):
            bx('Floor border', (.56, length, .001), (x + s * 6.42, y, .008), border, bev=0)
            bx('Floor inlay', (.045, length, .001), (x + s * 6.16, y, .009), M(p.foil, .66), bev=0)
            for j in range(int(length / 1.25)):
                yy = y - length / 2 + .63 + j * 1.25
                bx('Floor inset', (.18, .18, .001), (x + s * 6.45, yy, .009),
                   M(p.accent, .75), rot=(0, 0, math.pi / 4), bev=0)

    begin(set_id, 'miller-hall-rug', 'dressing', 'decal')
    rug_colors = {'corridor': ('154E51', '25877D'), 'lobby': ('41184D', '773B87'),
                  'exit': ('123555', '235688')}
    rug_body, rug_trim = (M(color, .89) for color in rug_colors[set_id])
    bx('Miller Hall rug weave', (4.94, 2.94, .001), (x, .2, .0168), rug_body, bev=0)
    for s in (-1, 1):
        bx('Rug edge stripe', (4.7, .065, .001), (x, .2 + s * 1.30, .018), M(p.foil, .9), bev=0)
        bx('Rug edge stripe', (.065, 2.66, .001), (x + s * 2.32, .2, .018), M(p.foil, .9), bev=0)
        bx('Runner stripe', (.17, 2.38, .001), (x + s * 2.1, .2, .018), rug_trim, bev=0)
    bx('Woven diamond', (1.42, 1.42, .001), (x, .2, .018),
       rug_trim, rot=(0, 0, math.pi / 4), bev=0)
    tx('Woven monogram', 'MH', (x, .2, .019), .42, M(PAPER, .9), rot=(0, 0, 0))
    floor_inlays(set_id, x, p)
    floor_runner(set_id, x)


def floor_graphic(name, x, y, points, material, *, z):
    bm = bmesh.new()
    bm.faces.new([bm.verts.new((u, v, 0)) for u, v in points])
    return _obj('ENV ' + name, bm, (x, y, z), (0, 0, 0), material)


def floor_inlays(set_id, x, p):
    begin(set_id, 'hall-floor-inlays', 'dressing', 'decal')
    border = M({'corridor': '392316', 'lobby': '291036', 'exit': '112A49'}[set_id], .65)
    enamel = M(p.accent, .76)
    line = M(p.foil, .72)
    for y, length in ((-4.25, 4.85), (-9.30, 4.48), (2.72, 1.66)):
        for side in (-1, 1):
            xx = x + side * 2.83
            bx('Inlaid aisle edge', (.20, length, .001), (xx, y, .008), border, bev=0)
            bx('Aisle pinstripe', (.030, length, .001), (xx + side * .049, y, .009), line, bev=0)
    if set_id == 'lobby':
        y = -4.62
        cy('Miller Hall mosaic border', 1.18, .002, (x, y, .013), border, verts=16)
        cy('Miller Hall mosaic ring', 1.09, .001, (x, y, .0147), line, verts=16)
        cy('Miller Hall mosaic field', .98, .001, (x, y, .016), M('773B87', .72), verts=16)
        shield = [(-.46, .37), (-.46, -.17), (0, -.53), (.46, -.17), (.46, .37)]
        floor_graphic('Miller Hall mosaic shield', x, y, shield, border, z=.017)
        tx('Miller Hall mosaic monogram', 'MH', (x, y, .018), .40, M(PAPER, .82), rot=(0, 0, 0))
        return

    chevron = [(-.29, -.09), (0, .08), (.29, -.09), (.29, .025), (0, .22), (-.29, .025)]
    for y in (-10.9, -8.32, -6.10, -3.97, -2.64):
        for side in (-1, 1):
            xx = x + side * 3.33
            if set_id == 'exit':
                floor_graphic('Shuttle route arrow', xx, y, chevron, line, z=.009)
            else:
                bx('Residence hall motif', (.30, .30, .001), (xx, y, .008), enamel,
                   rot=(0, 0, math.pi / 4), bev=0)
                bx('Residence hall motif center', (.12, .12, .001), (xx, y, .009), line,
                   rot=(0, 0, math.pi / 4), bev=0)


def floor_runner(set_id, x):
    """An inset runner and a few painted wayfinding marks, all below 1 cm."""
    dx, y, width, length, body, edge, mark = {
        'corridor': (1.35, -5.38, 2.20, 7.42, '125B58', '1F8580', 'D9A052'),
        'lobby': (0, -8.72, 4.28, 4.60, '491C53', '7C305A', 'D7AA64'),
        'exit': (-1.38, -6.65, 2.60, 10.10, '881930', 'B33146', 'DAAA56'),
    }[set_id]
    begin(set_id, 'move-out-runner', 'dressing', 'decal')
    center = x + dx
    bx('Inset runner', (width, length, .001), (center, y, .008), M(body, .9), bev=0)
    for side in (-1, 1):
        bx('Runner woven edge', (.16, length - .10, .001),
           (center + side * (width / 2 - .13), y, .009), M(edge, .89), bev=0)
        bx('Runner end stripe', (width - .58, .045, .001),
           (center, y + side * (length / 2 - .16), .009), M(mark, .88), bev=0)
    arrow = [(-.085, -.32), (.085, -.32), (.085, .06), (.27, .06),
             (0, .34), (-.27, .06), (-.085, .06)]
    for offset in (-length * .30, length * .26):
        floor_graphic('Painted wayfinding arrow', center, y + offset, arrow, M(mark, .82), z=.0096)


def wainscot(set_id, x, p):
    for face in ('left', 'right', 'front', 'back'):
        wall = Wall(x, face)
        begin(set_id, 'inlaid-wainscot-' + face)
        if face == 'back':
            centers = (-6.15, -5.15, -4.15, -3.15, -.65, .4, 1.25, 4.05, 5.05, 6.05)
        elif face == 'front':
            centers = (-6.1, -5, -1.9, -.85, .25, 1.3, 2.15, 5.15, 6.2)
        else:
            centers = (-6.35, -5.25, -4.15, -3.05, -1.95, -.85, .25, 1.35, 2.45, 3.35)
            if face == 'right':
                centers = tuple(-u for u in centers)
            elif set_id == 'corridor':
                centers = tuple(u for u in centers if u < -2.1 or u > 2.9)
        for u in centers:
            wall.panel('Recessed millwork', u, .49, .82, .62, .025, M(p.ink, .64))
            wall.panel('Millwork inner field', u, .49, .66, .47, .038, M(p.accent, .7), thickness=.012)
            wall.panel('Millwork bead', u, .70, .64, .028, .048, M(p.foil, .55), thickness=.012)


def sign(wall, u, z, width, title, p):
    wall.panel('Enamel sign', u, z, width, .32, .028, M(p.ink, .38))
    wall.panel('Sign keyline', u, z - .116, width - .10, .025, .050, M(p.foil, .5))
    wall.text('Hall sign lettering', title, u, z - .014, .125, E(PAPER, .62))


def display(wall, u, z, title, entries, p):
    wall.panel('Display surround', u, z, 2.23, 1.33, .03, M(p.ink, .42), thickness=.045)
    wall.panel('Display backing', u, z - .018, 2.11, 1.22, .056, M(PAPER, .72), thickness=.014)
    wall.panel('Display header', u, z + .38, 2.08, .35, .067, M(p.accent, .53), thickness=.012)
    wall.text('Display title', title, u, z + .375, .16, E('FFFFFF', .55), depth=.083)
    for i, (entry, fill) in enumerate(zip(entries, (p.foil, p.accent, 'E46355'))):
        xx = u + (i - 1) * .67
        wall.panel('Display card', xx, z - .11, .59, .55, .074, M(fill, .68), thickness=.016)
        wall.panel('Display card title field', xx, z - .25, .57, .17, .085, M(p.ink, .62), thickness=.010)
        wall.text('Display card lettering', entry, xx, z - .267, .083, E(PAPER, .45), depth=.095)
        if i == 0:
            wall.panel('Pictogram box', xx, z - .025, .22, .19, .089, M(p.ink, .58), thickness=.012)
            wall.panel('Pictogram tape', xx, z - .025, .025, .19, .098, M(PAPER, .6), thickness=.008)
        elif i == 1:
            for j in range(2):
                wall.panel('Pictogram form', xx + j * .045, z - .025 + j * .028,
                           .12, .19, .089 + j * .008, M(PAPER if j else p.ink, .6), thickness=.008)
        else:
            wall.graphic('Pictogram arrow',
                         [(xx-.14, z-.06), (xx+.012, z-.06), (xx+.012, z-.13),
                          (xx+.15, z-.02), (xx+.012, z+.09), (xx+.012, z+.02),
                          (xx-.14, z+.02)], .093, M(PAPER, .6))


def campus_art(wall, u, z, p, title, width=1.66):
    wall.panel('Campus print frame', u, z, width, 1.10, .024, M(p.ink, .48), thickness=.039)
    wall.panel('Campus print paper', u, z, width - .10, 1.00, .047, M(PAPER, .7), thickness=.012)
    wall.panel('Campus print sky', u, z + .10, width - .18, .69, .057, M('66B8DC', .64), thickness=.010)
    for i, (du, h, col) in enumerate(((-.44, .25, 'F4AE4D'), (-.12, .41, 'D4514C'), (.23, .32, p.accent), (.46, .22, p.ink))):
        ux = u + du
        wall.panel('Campus print building', ux, z - .22 + h / 2, .27, h, .067, M(col, .7), thickness=.012)
        if i != 3:
            wall.graphic('Campus print roof',
                         [(ux-.16, z-.22+h), (ux+.16, z-.22+h), (ux, z-.07+h)], .075, M(p.ink, .65))
        for dx in (-.058, .058):
            wall.panel('Campus print window', ux + dx, z - .13, .065, .082, .078, M(PAPER, .62), thickness=.009)
    wall.text('Campus print title', title, u, z - .4, .11, M(p.ink, .72), depth=.068)


def wall_details(set_id, x, p):
    headers = {
        'corridor': ('RESIDENCE LIFE', ('PACK', 'CHECKLIST', 'DROP-OFF'), 'MILLER HALL', 'ROOMS 100–120'),
        'lobby': ('MOVE-OUT DESK', ('CARTS', 'KEY RETURN', 'PICKUP'), 'OAKRIDGE STATE', 'RESIDENCE SERVICES'),
        'exit': ('CAMPUS SHUTTLE', ('BAGS', 'TIMETABLE', 'PICKUP'), 'CAMPUS LOOP', 'SHUTTLE  •  PARKING'),
    }
    title, entries, print_title, back_title = headers[set_id]
    wainscot(set_id, x, p)
    begin(set_id, 'side-hall-directory')
    left = Wall(x, 'left')
    right = Wall(x, 'right')
    if set_id == 'corridor':
        # Keep the drywall patch and Mr. M's opening clear.
        sign(left, -4.65, 3.36, 2.55, 'MILLER HALL  •  LEVEL 1', p)
        campus_art(left, -2.76, 2.97, p, print_title, width=1.35)
    else:
        display(left, .55, 2.37, title, entries, p)
        campus_art(left, 2.85, 2.23, p, print_title, width=1.55)
    display(right, -1.21, 2.36, title, entries, p)
    map_titles = {'corridor': 'MILLER HALL LEVEL 1', 'lobby': 'OAKRIDGE CAMPUS', 'exit': 'PICKUP AND PARKING'}
    campus_map(right, 1.19, 2.38, p, map_titles[set_id])
    sign(right, 4.8, 3.60, 2.48, back_title, p)

    front = Wall(x, 'front')
    begin(set_id, 'return-wall-gallery')
    campus_art(front, -2.0, 2.34, p, print_title, width=1.42)
    campus_art(front, 1.92, 2.34, p, 'MOVE-OUT WEEK', width=1.42)
    sign(front, 4.65, 3.22, 2.4, back_title, p)
    back = Wall(x, 'back')
    begin(set_id, 'window-wall-gallery')
    campus_art(back, .21, 2.06, p, print_title)
    sign(back, -4.66, 2.83, 2.30, 'MILLER HALL NOTICES', p)
    wall_millwork(set_id, x, p)
    wall_features(set_id, x, p)
    return_wall_mural(set_id, left, p)
    wall_notices(set_id, x, p)


def wall_millwork(set_id, x, p):
    back = Wall(x, 'back')
    lacquer = M(p.ink, .47)
    gold = M(p.foil, .45, .18)
    for face in ('left', 'right'):
        wall = Wall(x, face)
        begin(set_id, 'painted-chair-rail-' + face)
        if face == 'right':
            spans = ((-3.72, 6.76),)
        elif set_id == 'corridor':
            spans = ((-6.76, -.45), (2.42, 3.72))
        else:
            spans = ((-6.76, 3.72),)
        for a, b in spans:
            for i in range(math.ceil((b - a) / 1.6)):
                first = a + 1.6 * i
                width = min(1.6, b - first) - .014
                u = first + width / 2
                wall.panel('Painted chair rail cap', u, 1.075, width, .052, .037, lacquer)
                wall.panel('Chair rail inlay', u, 1.095, width, .016, .051, gold, thickness=.012)

        begin(set_id, 'pilasters-' + face)
        for y in (-6.70, -3.72, 3.70):
            if set_id == 'lobby' and face == 'left' and y == -3.72:
                continue  # the original mailboxes extend almost to this post
            u = y if face == 'left' else -y
            wall.panel('Fluted pilaster', u, 2.56, .23, 2.89, .035, lacquer, thickness=.045)
            for du in (-.057, 0, .057):
                wall.panel('Painted flute', u + du, 2.56, .026, 2.70, .065, M(p.accent, .58))
            for z in (1.16, 3.99):
                wall.panel('Pilaster collar', u, z, .31, .055, .067, gold, thickness=.039)
    begin(set_id, 'window-apron')
    for u in (3.64, 4.61, 5.59, 6.56):
        back.panel('Window apron corbel', u, .95, .12, .19, .065, lacquer, thickness=.071)
    for u in (-6.62, -5.76, -3.42, 3.31, 6.72):
        back.panel('Back gallery stile', u, 2.23, .105, 2.05, .027, lacquer)
        back.panel('Stile brass bead', u, 2.24, .025, 1.89, .043, gold, thickness=.013)


def campus_map(wall, u, z, p, title):
    wall.panel('Campus map surround', u, z, 2.46, 1.41, .031, M(p.ink, .46), thickness=.052)
    wall.panel('Campus map paper', u, z, 2.29, 1.24, .060, M('E5D4A5', .77))
    wall.panel('Map title field', u, z + .49, 2.29, .26, .077, M(p.accent, .60), thickness=.013)
    wall.text('Campus map title', title, u, z + .466, .14, E(PAPER, .47), depth=.090)
    wall.graphic('Map river', [(u-.68, z-.60), (u-.48, z-.60), (u-.29, z-.33),
                             (u+.26, z-.13), (u+.94, z+.19), (u+.76, z+.30),
                             (u+.19, z-.02), (u-.44, z-.23)], .076, M('57A6C2', .68))
    for du, dz, width, height, color in (
        (-.81, -.12, .28, .26, '4A986F'), (-.47, .15, .36, .28, 'CB7552'),
        (-.03, .20, .24, .19, p.accent), (.44, -.35, .34, .28, '71954E'),
        (.82, -.20, .32, .24, 'D58D51'), (.07, -.46, .20, .14, p.ink),
    ):
        wall.panel('Campus map block', u + du, z + dz, width, height, .081, M(color, .68), thickness=.013)
    wall.panel('Campus map pin', u - .03, z + .20, .11, .11, .093, E('FC6A55', 1.25))
    wall.panel('Campus map legend', u + .70, z - .49, .67, .17, .080, M(p.ink, .65))
    wall.text('Campus map legend text', 'YOU ARE HERE', u + .70, z - .50, .071, E(PAPER, .5), depth=.098)


def wall_features(set_id, x, p):
    left = Wall(x, 'left')
    begin(set_id, 'hall-wayfinding')
    if set_id == 'corridor':
        sign(left, .97, 3.72, 2.55, 'RESIDENCE WING', p)
        left.panel('Packing bench notice board', -2.74, 1.68, 1.75, .74, .040, M(p.ink, .48))
        for i, (text, color) in enumerate((('PACK', p.accent), ('LABEL', p.foil), ('DONATE', 'C95A43'))):
            u = -3.28 + i * .54
            left.panel('Packing station placard', u, 1.69, .47, .56, .057, M(color, .66))
            left.text('Packing placard lettering', text, u, 1.68, .092, E(p.ink, .50), depth=.075)
    elif set_id == 'lobby':
        mail_u = -4.60
        for side in (-1, 1):
            left.panel('Mail cabinet cheek', mail_u + side * 1.08, 1.82, .085, 1.28, .072, M(p.ink, .50), thickness=.103)
        for z in (1.17, 2.45):
            left.panel('Mail cabinet cap', mail_u, z, 2.23, .066, .073, M(p.ink, .50), thickness=.102)
            left.panel('Mail cabinet pinstripe', mail_u, z, 2.06, .019, .133, M(p.foil, .52, .24))
        sign(left, mail_u, 3.25, 2.47, 'MILLER HALL MAIL', p)
    else:
        campus_map(left, -2.10, 1.95, p, 'CAMPUS SHUTTLE MAP')
        for u in (2.43, 3.34):
            left.panel('Shuttle bay color block', u, 3.32, .66, .38, .040, M(p.ink, .49))
        left.text('Shuttle bay A', 'BAY A', 2.43, 3.31, .14, E(p.foil, .66))
        left.text('Shuttle bay B', 'BAY B', 3.34, 3.31, .14, E(p.foil, .66))


def return_wall_mural(set_id, wall, p):
    """Give the long reverse-angle wall a landmark beyond the close-up actors."""
    begin(set_id, 'return-hall-mural')
    u, z = -9.22, 2.34
    sky, hill, near = {
        'corridor': ('5FB9AD', '376E64', 'CF673F'),
        'lobby': ('957CB8', '634B8D', 'D2933F'),
        'exit': ('5599C7', '2E6390', '89A64F'),
    }[set_id]
    wall.panel('Mural surround', u, z, 3.22, 1.72, .033, M(p.ink, .53), thickness=.062)
    wall.panel('Mural matte', u, z, 3.02, 1.52, .068, M(PAPER, .72), thickness=.024)
    wall.panel('Mural sky', u, z, 2.88, 1.38, .085, M(sky, .72), thickness=.017)
    wall.panel('Mural sun', u + .87, z + .39, .29, .29, .105, M(p.foil, .69), thickness=.018)
    wall.graphic('Mural hillside', [(u-1.44, z-.68), (u+1.44, z-.68), (u+1.44, z-.17),
                                  (u+.54, z+.13), (u+.01, z-.03), (u-.66, z+.28),
                                  (u-1.44, z-.08)], .103, M(hill, .74))
    for du, h, color in ((-.9, .32, near), (-.42, .55, p.ink), (.10, .42, near), (.63, .29, p.accent)):
        wall.panel('Mural campus silhouette', u + du, z - .67 + h / 2, .31, h, .113, M(color, .72), thickness=.014)
        for k in (-1, 1):
            wall.panel('Mural campus window', u + du + k * .075, z - .74 + h, .062, .08,
                       .124, M(PAPER, .72), thickness=.012)


def wall_notices(set_id, x, p):
    """Fill the wall bays visible beside the existing signs, doors and corkboards."""
    posters, shelf = {
        'corridor': ((('right', 8.3, 2.48, 'DONATION DROP', '315C61'),),
                     ('right', 8.3, 1.34)),
        'lobby': ((('back', -3.01, 2.14, 'KEY RETURN', '49375F'),),
                  ('left', -1.04, 1.35)),
        'exit': ((('left', -11.30, 2.48, 'PICKUP', '234A68'),
                  ('left', -4.64, 3.15, 'SHUTTLE', '28445E')),
                 ('left', -4.60, 1.30)),
    }[set_id]
    for face, u, z, title, color in posters:
        begin(set_id, 'poster-' + title.lower().replace(' ', '-'))
        wall = Wall(x, face)
        wall.panel('Poster frame', u, z, .76, .60, .034, M(p.ink, .52), thickness=.048)
        wall.panel('Poster stock', u, z, .67, .51, .061, M(color, .69), thickness=.015)
        wall.panel('Poster rule', u, z - .024, .51, .018, .073, M(p.foil, .63))
        wall.text('Poster heading', title, u, z + .103, .076, M(PAPER, .60), depth=.084)
        for i, width in enumerate((.40, .29)):
            wall.panel('Poster information line', u - (.40 - width) / 2,
                       z - .101 - i * .054, width, .014, .076, M('95A9B0', .72))

    if set_id == 'lobby':
        begin(set_id, 'lobby-cart-return-board')
        wall = Wall(x, 'back')
        u, z = .68, 2.96
        wall.panel('Cart return notice board', u, z, 1.42, .52, .038, M(p.ink, .59), thickness=.060)
        wall.panel('Cart return cork field', u, z, 1.32, .43, .075, M('816557', .91))
        wall.text('Cart return notice title', 'CART RETURN', u, z + .13, .083, M(PAPER, .65), depth=.095)
        for i, color in enumerate(('B9AF99', '93B0B7', 'B0A1C1')):
            slot = u + (i - 1) * .34
            wall.panel('Pinned move-out card', slot, z - .069, .27, .184, .091, M(color, .80))
            wall.panel('Notice pin', slot, z + .010, .032, .028, .108, M(BRASS, .44))
            wall.panel('Notice lettering', slot, z - .06, .17, .016, .108, M(p.ink, .74))

    begin(set_id, 'wall-flyer-shelf', 'dressing')
    face, u, z = shelf
    wall = Wall(x, face)
    wall.panel('Flyer shelf', u, z, .92, .047, .096, M(p.ink, .55), thickness=.18)
    wall.panel('Flyer shelf brass lip', u, z + .019, .85, .030, .176, M(BRASS, .48))
    for i, color in enumerate((p.accent, 'A1B5B7', p.foil)):
        slot = u + (i - 1) * .27
        wall.panel('Folded leaflet', slot, z + .092, .20, .15, .070, M(color, .71), thickness=.038)
        wall.panel('Leaflet header', slot, z + .129, .146, .020, .092, M(p.ink, .66))


def perimeter_garlands(set_id, x, p):
    # Short runs along solid side walls leave the central Hulk and Wayne breaks open.
    spans = {
        'corridor': (('right', 5.08, 9.37), ('left', -10.98, -7.02)),
        'lobby': (('left', -6.62, -3.94), ('right', -3.32, -.49)),
        'exit': (('left', -11.13, -7.35), ('left', -5.75, -3.84), ('right', -.37, 2.55)),
    }
    flags = (p.accent, 'E8AA46', 'AB4A64', '4C9B9B')
    bulbs = ('F8C377', '90D5F3', 'EC9BBF')
    for face, start, end in spans[set_id]:
        wall = Wall(x, face)
        begin(set_id, 'ceiling-perimeter-garland', kind='ceil')
        marks = []
        for i in range(9):
            t = i / 8
            marks.append((start + (end - start) * t, 3.96 - .19 * 4 * t * (1 - t)))
        cord = M(p.ink, .69)
        for (u0, z0), (u1, z1) in zip(marks, marks[1:]):
            wall.graphic('Garland cord', [(u0, z0), (u0, z0 - .012),
                                         (u1, z1 - .012), (u1, z1)], .24, cord)
        for i, (u, z) in enumerate(marks[1:-1]):
            if i % 2 == 0:
                wall.graphic('Campus pennant', [(u - .095, z), (u, z - .215), (u + .095, z)],
                             .245, M(flags[i // 2], .76))
            else:
                sp('Festoon bulb', .034, wall.point(u, z - .021, .253), E(bulbs[i // 2], 1.9), segs=8)

        u, _ = marks[2]
        begin(set_id, 'ceiling-perimeter-lantern', kind='ceil')
        cy('Paper lantern hanger', .012, .44, wall.point(u, 3.93, .42), cord, verts=8)
        sp('Paper lantern', .15, wall.point(u, 3.59, .42), M(p.lamp, .76, glow=.55),
           scale=(1, 1, 1.19), segs=12)
        for z in (3.43, 3.75):
            cy('Paper lantern cap', .066, .024, wall.point(u, z, .42), M(BRASS, .46), verts=12)


def corridor_room(set_id, x, p):
    # Behind the animated wall opening and beyond the end of Mr. M's flight.
    begin(set_id, 'dorm-room-backdrop', 'wall_surface', 'far')
    bx('Dorm room backdrop', (.075, 8.0, 4.22), (x - 10.58, .35, 2.07),
       M('382E4E', .87, glow=.15), bev=0)
    begin(set_id, 'dorm-room-inlay', kind='far')
    # The original dark wall is at x - 9.5. Dress its visible, hall-facing side.
    bx('Dorm room wainscot', (.028, 3.94, .76), (x - 9.428, 1.0, .52), M(p.ink, .72, glow=.18), bev=0)
    for z in (.92, 3.77):
        bx('Dorm room trim', (.028, 3.94, .067), (x - 9.421, 1.0, z), M('BA8857', .64, glow=.21), bev=0)
    for y in (-.48, 1.18, 2.66):
        bx('Dorm room art frame', (.036, .77, .97), (x - 9.40, y, 2.24), M('BB8B60', .61, glow=.14), bev=.014)
        bx('Dorm room print', (.019, .65, .81), (x - 9.374, y, 2.24), M('397678', .7, glow=.24), bev=.008)
        bx('Dorm room print accent', (.014, .53, .19), (x - 9.357, y, 2.04), M('D49853', .72, glow=.18), bev=0)
    begin(set_id, 'dorm-room-bookshelf', 'dressing', 'far')
    bx('Dorm wall shelf', (.27, .89, .07), (x - 9.29, 2.45, 1.23), M('9F744B', .66, glow=.15), bev=.012)
    books('Dorm shelf books', x - 9.29, 2.06, 1.265, 8, random.Random(3628), axis='Y', depth=.20)


def fixtures(set_id, x, p):
    begin(set_id, 'ceiling-edge-tracks', kind='ceil')
    for side in (-1, 1):
        for j, y in enumerate((-10.81, -8.46, -6.16, -3.84, -1.49, .86, 3.11)):
            xx = x + side * 5.7
            bx('Ceiling service track', (.28, 2.21, .11), (xx, y, 4.18), M(p.ink, .55), bev=.016)
            bx('Ceiling track metal', (.055, 2.08, .035), (xx + side * .084, y, 4.107), M(BRASS, .38, .4), bev=.008)
            if j % 2 == 0:
                bx('Recessed luminaire', (.15, 1.36, .039), (xx, y, 4.108), E(p.lamp, 1.8), bev=.009)
            else:
                for k in range(5):
                    bx('Vent louver', (.14, .042, .022), (xx, y + (k - 2) * .12, 4.111), M(p.accent, .52), bev=0)
    begin(set_id, 'ceiling-perimeter-cornice', kind='ceil')
    for side in (-1, 1):
        xx = x + side * 6.54
        for y in (-11.02, -8.62, -6.22, -3.82, -1.42, .98, 3.22):
            bx('Perimeter ceiling beam', (.19, 1.96, .11), (xx, y, 4.15), M(p.ink, .52), bev=.018)
            bx('Perimeter ceiling bead', (.045, 1.78, .032), (xx - side * .09, y, 4.091),
               M(p.foil, .48, .22), bev=.007)

    begin(set_id, 'hall-sconces')
    for wall, u in ((Wall(x, 'back'), -3.55), (Wall(x, 'right'), -2.83),
                    (Wall(x, 'left'), -5.98), (Wall(x, 'front'), 5.47)):
        wall.panel('Sconce escutcheon', u, 3.05, .30, .54, .039, M(p.ink, .45), thickness=.048)
        wall.panel('Sconce diffuser', u, 3.05, .16, .41, .086, E(p.lamp, 1.65), thickness=.048)
        for z in (2.83, 3.27):
            wall.panel('Sconce cap', u, z, .23, .046, .092, M(BRASS, .36, .44), thickness=.07)

    begin(set_id, 'window-millwork')
    back = Wall(x, 'back')
    for u in (3.49, 6.71):
        back.panel('Window casing', u, 2.1, .075, 2.13, .039, M(p.ink, .53), thickness=.105)
        back.panel('Window casing bead', u, 2.1, .025, 2.02, .103, M(p.foil, .48), thickness=.019)
    for u in (4.34, 5.86):
        back.panel('Window mullion', u, 2.10, .031, 1.97, .036, M(p.ink, .53), thickness=.065)
    back.panel('Window transom', 5.1, 2.64, 3.08, .048, .055, M(p.ink, .53), thickness=.082)
    for u in (4.02, 5.11, 6.18):
        back.panel('Sill bracket', u, .92, .15, .22, .073, M(BRASS, .44, .4), thickness=.099)


def props(set_id, x, p, rnd):
    begin(set_id, 'setback-move-out', 'dressing')
    if set_id == 'corridor':
        box_stack('Supply boxes', x - 6.39, -3.46, 2, rnd, ('TAPE', 'LABELS'))
        suitcase('Packed carry-on', x + 6.49, -.27, rnd, '2DA4AF')
    elif set_id == 'lobby':
        hand_truck('Return trolley', x - 6.40, 1.47, rnd)
        suitcase('Pickup carry-on', x + 6.43, -.28, rnd, 'E04F83')
        box_stack('Key desk supplies', x - .35, 3.52, 2, rnd, ('KEYS', 'FORMS'))
    else:
        box_stack('Shuttle luggage boxes', x - 6.40, -.98, 2, rnd, ('PICKUP', 'FRAGILE'))
        suitcase('Shuttle carry-on', x + 6.41, -.26, rnd, 'F59A2A')
        suitcase('Pickup duffel case', x - .30, 3.62, rnd, '239D96')
    begin(set_id, 'return-wall-furniture', 'dressing')
    if set_id == 'corridor':
        box_stack('Packing station supplies', x + .85, -11.6, 3, rnd, ('TAPE', 'DONATE', 'LINENS'))
    elif set_id == 'lobby':
        bx('Lobby settee seat', (1.92, .61, .20), (x, -11.55, .43), M(p.accent, .81), bev=.06)
        bx('Lobby settee back', (1.92, .18, .48), (x, -11.80, .69), M(p.accent, .81), bev=.06)
        for dx in (-.83, .83):
            bx('Lobby settee arm', (.22, .64, .19), (x + dx, -11.54, .59), M(p.ink, .76), bev=.036)
            bx('Lobby settee foot', (.13, .37, .34), (x + dx, -11.54, .17), M(p.ink, .60), bev=.025)
        bx('Lobby settee pillow', (.34, .19, .32), (x - .52, -11.66, .66), M(p.foil, .84),
           rot=(0, .15, .12), bev=.046)
    else:
        hand_truck('Shuttle luggage trolley', x + .75, -11.57, rnd)
    begin(set_id, 'return-wall-planter', 'dressing')
    for dx in (-2.15, 2.24):
        plant_tall('Leafy ceramic planter', x + dx, -11.65, rnd, p.accent)
    begin(set_id, 'window-planter-detail')
    for i, dx in enumerate((-.50, .49)):
        xx = x + 5.1 + dx
        cy('Window herb pot', .09, .13, (xx, 3.88, 1.171), M(p.foil, .64), verts=10)
        for j in range(3):
            sp('Window herb foliage', .085, (xx + .056 * (j - 1), 3.88, 1.30 + (j % 2) * .07),
               M(('21774F', '44A34C', '65AE45')[(i + j) % 3], .75), scale=(.8, .6, 1.25), segs=8)

    begin(set_id, 'window-side-move-out-storage', 'dressing')
    # Hang the cabinet above the existing floor props and below the back-wall art.
    station = {
        'corridor': (-.42, 'PACKING SUPPLIES', ('F37244', '208C7E', 'D28D43')),
        'lobby': (.36, 'KEY RETURN', ('8148AD', 'D4A53E', '3C91A6')),
        'exit': (-.37, 'SHUTTLE TAGS', ('258398', 'A6B748', 'D87349')),
    }
    dx, label, bins = station[set_id]
    xx = x + dx
    for z in (1.04, 1.45):
        bx('Move-out cabinet shelf', (1.38, .19, .05), (xx, 3.85, z), M(p.ink, .54), bev=.010)
    for offset in (-.65, .65):
        bx('Move-out cabinet end', (.075, .19, .37), (xx + offset, 3.85, 1.245), M(p.ink, .56), bev=.013)
    for j, hue in enumerate(bins):
        xx_bin = xx + (j - 1) * .42
        bx('Move-out supply bin', (.36, .13, .24), (xx_bin, 3.84, 1.185), M(hue, .68), bev=.019)
        bx('Supply bin handle', (.15, .026, .033), (xx_bin, 3.764, 1.21), M(p.ink, .54), bev=.006)
    bx('Move-out cabinet label strip', (1.06, .027, .104), (xx, 3.74, 1.40), M(p.accent, .65), bev=.005)
    tx('Move-out cabinet label', label, (xx, 3.72, 1.40), .067, E(PAPER, .58))


def street(set_id, x, p, c):
    begin(set_id, 'campus-street-detail', kind='far')
    wx = x + 5.1
    VV.flowers(c, wx - 1.65, wx + 1.65, 5.12, -.46, seed=int(x) + 36)
    VV.bush(c, wx - 1.8, 5.45, -.48, s=.43, col='22995A', seed=36)
    VV.bush(c, wx + 2.0, 5.5, -.48, s=.47, col='58B543', seed=37)
    VV.lamppost(c, wx + 2.65, 13.2, -.48)
    VV.bench(c, wx - 1.73, 13.28, -.48, col=p.accent)
    VV.bike_rack(c, wx + 1.2, 13.45, -.48, n=3)
    VV.poplar(c, wx - 3.0, 14.3, -.53, s=.92, col='28AA68')
    VV.cloud_cluster(c, wx + 2.8, 26.0, 7.5, s=.73, seed=36 + int(x))
    VV.crosswalk(c, wx - 2.8, 9.0, -.60)
    VV.curb(c, wx - 4.8, wx + 4.8, 5.95, -.58)
    VV.round_tree(c, wx + 2.9, 12.95, -.50, s=1.28, col='28A45A')
    VV.flowers(c, wx + 1.4, wx + 3.4, 13.4, -.48, seed=72 + int(x))
    VV.round_tree(c, wx - 4.1, 15.65, -.53, s=1.34, col='3A9D4D')
    VV.poplar(c, wx + 1.26, 16.1, -.52, s=1.23, col='318F62')
    VV.house(c, wx + 3.16, 21.25, -.55, w=3.3, d=3.1, h=4.25,
             wall='F0B752', roof='BB493D', door='2D708E')
    VV.house(c, wx - 7.2, 21.10, -.55, w=3.6, d=3.05, h=4.55,
             wall='63B6AE', roof='394B7B', door='EEB843')
    VV.cloud_cluster(c, wx - 4.6, 40.0, 10.2, s=.96, seed=67 + int(x))
    if set_id == 'lobby':
        # The open ceiling stays open. A distant cloud gives the upward shot depth.
        VV.cloud_cluster(c, x - 7.7, 8.9, 13.0, s=.85, seed=360)
        VV.cloud_cluster(c, x + 2.0, 1.6, 23.0, s=.88, seed=371)
    take_vivid()
    window_vista(set_id, wx, p)


def window_vista(set_id, wx, p):
    begin(set_id, 'campus-plaza', kind='far')
    pavilion = {
        'corridor': ('MOVE-OUT', 'BC553D', 1.50),
        'lobby': ('OAKRIDGE', '7447A4', .35),
        'exit': ('SHUTTLE STOP', '256D9A', -1.40),
    }
    label, hue, offset = pavilion[set_id]
    xx = wx + offset
    for u in (-1.22, 1.22):
        bx('Campus pavilion post', (.16, .16, 2.65), (xx + u, 12.60, .87), M(hue, .58, glow=.12))
        bx('Campus pavilion plinth', (.32, .32, .35), (xx + u, 12.60, -.31), M('AF866F', .72))
    bx('Campus pavilion roof', (3.05, 1.64, .18), (xx, 12.95, 2.39), M(hue, .57, glow=.20), bev=.043)
    bx('Campus pavilion signboard', (2.69, .14, .37), (xx, 12.15, 2.18), M(hue, .54, glow=.14))
    bx('Campus pavilion fascia', (2.86, .09, .056), (xx, 12.06, 2.38), M(p.foil, .58, glow=.25), bev=.008)
    tx('Campus pavilion lettering', label, (xx, 12.065, 2.185), .19, E(PAPER, .83))
    roof = {'corridor': '2F676F', 'lobby': 'AA3D51', 'exit': 'C65A39'}[set_id]
    gable = bmesh.new()
    gable.faces.new([gable.verts.new(v) for v in ((-1.49, 0, 0), (1.49, 0, 0), (0, 0, .76))])
    _obj('ENV Campus pavilion gable', gable, (xx, 12.12, 2.48), (0, 0, 0), M(hue, .67, glow=.28))
    for side in (-1, 1):
        bx('Campus pavilion pitched roof', (1.82, 1.90, .13), (xx + side * .77, 12.89, 2.91),
           M(roof, .59, glow=.58), rot=(0, side * .45, 0), bev=.026)
    cy('Campus pavilion attic window surround', .167, .04, (xx, 12.089, 2.82),
       M('E5C484', .53, glow=.32), axis='Y', verts=12)
    cy('Campus pavilion attic window', .112, .04, (xx, 12.066, 2.82),
       E('81CCE4', .83), axis='Y', verts=12)

    begin(set_id, 'campus-clock-tower', kind='far')
    xx = wx - 2.48
    bx('Clock tower brickwork', (2.44, 2.36, 6.10), (xx, 22.7, 2.45), M('A95143', .67, glow=.18))
    for z in (3.15, 4.25, 5.39):
        bx('Clock tower stone belt', (2.53, 2.42, .105), (xx, 22.7, z), M('DEB786', .63, glow=.22))
    bx('Clock tower cornice', (2.67, 2.62, .19), (xx, 22.7, 5.52), M('F1D3A6', .54, glow=.21))
    cy('Clock tower slate roof', 1.92, 1.55, (xx, 22.7, 6.35), M('254B6C', .55, glow=.24),
       r2=.06, verts=4, rot=(0, 0, math.pi / 4))
    cy('Clock surround', .47, .075, (xx, 21.48, 4.84), M('294861', .55, glow=.20), axis='Y', verts=16)
    cy('Clock face', .39, .055, (xx, 21.43, 4.84), E('F5DBAD', .73), axis='Y', verts=16)
    bx('Clock minute hand', (.041, .026, .25), (xx + .046, 21.387, 4.936), M('294861', .58),
       rot=(0, .44, 0), bev=0)
    bx('Clock hour hand', (.041, .026, .19), (xx - .068, 21.386, 4.888), M('294861', .58),
       rot=(0, -.96, 0), bev=0)


def build_decor():
    for set_id, x, *_ in HALLS:
        p = PALETTES[set_id]
        c = env_collection(set_id)
        floor_details(set_id, x, p)
        wall_details(set_id, x, p)
        if set_id == 'corridor':
            corridor_room(set_id, x, p)
        fixtures(set_id, x, p)
        perimeter_garlands(set_id, x, p)
        props(set_id, x, p, random.Random(3607 + int(x)))
        street(set_id, x, p, c)


def light_sets():
    lights = []
    for set_id, x, *_ in HALLS:
        p = PALETTES[set_id]
        dx, y, accent = SET_ACCENTS[set_id]
        env_collection(set_id)
        begin(set_id, 'practical-light')
        for name, location, watts, color, radius in (
            ('Gallery sconce', (x - 3.55, 3.64, 3.08), 64, p.lamp, .25),
            ('Side sconce', (x + 6.53, 2.83, 3.08), 64, p.lamp, .25),
            ('Window rim', (x + 5.2, 3.52, 2.66), 128, '8BCFFF', .60),
            ('Hall accent', (x + dx, y, 3.26), 83, accent, .47),
        ):
            light = plight(set_id + ' ' + name, location, watts, color, radius=radius)
            # The shared tag() filters out light objects.
            light['qa_set'] = set_id
            light['qa_role'] = 'wall_detail'
            light['qa_prop_id'] = 'practical-light'
            light['env'] = True
            light['noclip'] = True
            lights.append(light)
    return lights
