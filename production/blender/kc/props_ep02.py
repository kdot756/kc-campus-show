"""EP02 props and pizza-roll creatures; Blender 5.x, data API only.

Units are metres, Z is up, and every front faces local -Y. Furniture roots
are at floor centre. Hand props document their grip origins below. All
coordinates, including ``top_z`` and ``inside``, are relative to the root.
Materials are cached like kc.props; there are no external texture assets.
"""

import math
import random

import bpy
import bmesh
from mathutils import Matrix, Vector

from .util import box, cyl, sphere, empty, mat, emit_mat, fabric
from .props import wood

__all__ = [
    "couch", "armchair", "coffee_table", "beanbag", "floor_lamp",
    "ping_pong_table", "kitchenette", "broken_microwave", "metal_desk",
    "office_chair", "filing_cabinet", "storage_closet", "coffee_mug",
    "chained_microwave", "microwave_shards", "lacrosse_stick",
    "law_textbook", "tool_bag", "dough_goblin", "green_pulse", "crumbs",
]

TAU = math.tau


def _root(col, name, loc, rot_z=0, parent=None):
    r = empty(name, col, loc, parent, size=0.10)
    r.rotation_euler.z = rot_z
    return r


def _paint(label, rgb, rough=0.42, metal=0.0):
    return mat("EP02_" + label, rgb, rough=rough, metal=metal)


def _box(name, col, size, loc, material, parent=None, bevel=0.012, rot=(0, 0, 0)):
    ob = box(name, col, size, loc, material, parent, bevel=bevel, rot=rot)
    # Flat broad faces, rounded edges: avoid smooth-shading a whole steel slab.
    for poly in ob.data.polygons:
        poly.use_smooth = False
    return ob


def _mesh(name, col, vertices, faces, material, parent=None, loc=(0, 0, 0), smooth=False):
    me = bpy.data.meshes.new(name + "_Mesh")
    me.from_pydata(vertices, [], faces)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    if material:
        me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    ob.location = loc
    ob.parent = parent
    for poly in me.polygons:
        poly.use_smooth = smooth
    return ob


def _tube(name, col, points, radius, material, parent=None, cyclic=False, radii=None):
    cu = bpy.data.curves.new(name + "_Curve", "CURVE")
    cu.dimensions = "3D"
    cu.resolution_u = 1
    cu.bevel_depth = radius
    cu.bevel_resolution = 1
    cu.resolution_u = 1
    cu.use_fill_caps = not cyclic
    sp = cu.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for i, point in enumerate(points):
        sp.points[i].co = (*point, 1)
        if radii:
            sp.points[i].radius = radii[i]
    sp.use_cyclic_u = cyclic
    cu.materials.append(material)
    ob = bpy.data.objects.new(name, cu)
    col.objects.link(ob)
    ob.parent = parent
    return ob


def _rod(name, col, a, b, radius, material, parent=None, verts=12):
    a, b = Vector(a), Vector(b)
    ob = cyl(name, col, radius, (b - a).length, (a + b) / 2,
             material, parent, verts=verts)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = (b - a).to_track_quat("Z", "Y")
    return ob


def _torus(name, col, rx, ry, tube, loc, material, parent=None,
           rot=(0, 0, 0), major=20, minor=8):
    vs, fs = [], []
    for i in range(major):
        a = TAU * i / major
        # The ellipse normal preserves a constant thickness at the narrow ends.
        n = Vector((math.cos(a) / rx, math.sin(a) / ry, 0)).normalized()
        c = Vector((rx * math.cos(a), ry * math.sin(a), 0))
        for j in range(minor):
            b = TAU * j / minor
            vs.append(c + tube * math.cos(b) * n + Vector((0, 0, tube * math.sin(b))))
    for i in range(major):
        for j in range(minor):
            fs.append((i * minor + j, ((i + 1) % major) * minor + j,
                       ((i + 1) % major) * minor + (j + 1) % minor,
                       i * minor + (j + 1) % minor))
    ob = _mesh(name, col, vs, fs, material, parent, loc, smooth=True)
    ob.rotation_euler = rot
    return ob


def _lathe(name, col, profile, loc, material, parent=None, segments=24):
    vs, rings, fs = [], [], []
    for r, z in profile:
        if abs(r) < 1e-9:
            rings.append([len(vs)] * segments)
            vs.append((0, 0, z))
        else:
            rings.append(list(range(len(vs), len(vs) + segments)))
            vs.extend((r * math.cos(TAU * j / segments), r * math.sin(TAU * j / segments), z)
                      for j in range(segments))
    for i in range(len(profile) - 1):
        for j in range(segments):
            face = (rings[i][j], rings[i][(j + 1) % segments],
                    rings[i + 1][(j + 1) % segments], rings[i + 1][j])
            unique = tuple(dict.fromkeys(face))
            if len(unique) >= 3:
                fs.append(unique)
    return _mesh(name, col, vs, fs, material, parent, loc, smooth=True)


def _extrude_xz(name, col, outline, thickness, loc, material, parent=None):
    n = len(outline)
    vs = [(x, y, z) for y in (-thickness / 2, thickness / 2) for x, z in outline]
    fs = [tuple(range(n - 1, -1, -1)), tuple(range(n, n * 2))]
    fs.extend((i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n))
    return _mesh(name, col, vs, fs, material, parent, loc)


def _steel():
    return _paint("Steel", (0.43, 0.51, 0.56), 0.27, 0.8)


def _dark():
    return _paint("Graphite", (0.035, 0.048, 0.06), 0.40, 0.15)


def _feet(col, name, parent, w, d, h=0.12):
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        _box(f"{name}_Foot{i}", col, (0.075, 0.075, h),
             (sx * (w / 2 - 0.09), sy * (d / 2 - 0.09), h / 2), _dark(), parent, 0.008)


def couch(col, name, loc=(0, 0, 0), rot_z=0, color=(0.12, 0.48, 0.46),
          seats=3, worn=True, **opts):
    """Default 2.06 W x .86 D x .96 H; seat surface .45. Width=.56*seats+.38."""
    seats = max(1, int(seats))
    w, d = seats * 0.56 + 0.38, 0.86
    r = _root(col, name, loc, rot_z)
    base = fabric(f"{name}_Upholstery", tuple(c * 0.78 for c in color), "canvas", rough=0.72)
    _feet(col, name, r, w, d, 0.15)
    _box(f"{name}_Base", col, (w - 0.09, d - 0.07, 0.23), (0, 0, 0.245), base, r, 0.035)
    _box(f"{name}_BackFrame", col, (w - 0.08, 0.18, 0.65), (0, 0.325, 0.62), base, r, 0.045)
    for side in (-1, 1):
        _box(f"{name}_Arm{side}", col, (0.19, d, 0.39),
             (side * (w / 2 - 0.095), 0, 0.495), base, r, 0.045)
    for i in range(seats):
        x = (i - (seats - 1) / 2) * 0.56
        tint = (0.90, 1.06, 0.83)[i % 3]
        seatmat = fabric(f"{name}_CushionMat{i}", tuple(min(1, c * tint) for c in color), "canvas", rough=0.72)
        tilt = 0.034 if worn and i == seats - 1 else 0
        seat = _box(f"{name}_Seat{i}", col, (0.54, 0.64, 0.12),
                    (x, -0.075, 0.39), seatmat, r, 0.035, rot=(0, tilt, tilt))
        _box(f"{name}_BackCushion{i}", col, (0.54, 0.16, 0.48),
             (x, 0.225, 0.715), seatmat, r, 0.035, rot=(-0.06, 0, -tilt))
        _tube(f"{name}_SeatPiping{i}", col,
              [(-0.24, -0.322, 0.009), (0.24, -0.322, 0.009)],
              0.003, base, seat)
    if worn:
        patch = fabric(f"{name}_PatchMat", (0.78, 0.57, 0.28), "canvas")
        _box(f"{name}_Patch", col, (0.135, 0.005, 0.13),
             (-w / 2 + 0.1, -d / 2 - 0.003, 0.52), patch, r, 0.005, rot=(0, -0.12, 0))
        for j in range(4):
            _box(f"{name}_Stitch{j}", col, (0.006, 0.002, 0.018),
                 (-w / 2 + 0.052 + j * 0.03, -d / 2 - 0.007, 0.578), base, r, 0)
    return r


def armchair(col, name, loc=(0, 0, 0), rot_z=0, color=(0.80, 0.30, 0.12), worn=True, **opts):
    """.94 W x .86 D x .96 H; .45 seat; same chunky construction as the couch."""
    return couch(col, name, loc, rot_z, color, seats=1, worn=worn, **opts)


def coffee_table(col, name, loc=(0, 0, 0), rot_z=0, **opts):
    """1.10 W x .60 D x .40 H, with a low shelf."""
    r = _root(col, name, loc, rot_z)
    oak = wood("EP02_CoffeeOak", (0.64, 0.40, 0.21), 5)
    _box(f"{name}_Top", col, (1.10, 0.60, 0.055), (0, 0, 0.3725), oak, r, 0.018)
    for i, (x, y) in enumerate(((-0.44, -0.21), (0.44, -0.21), (-0.44, 0.21), (0.44, 0.21))):
        _box(f"{name}_Leg{i}", col, (0.065, 0.065, 0.345), (x, y, 0.1725), _dark(), r)
    _box(f"{name}_Shelf", col, (0.94, 0.46, 0.028), (0, 0, 0.14), oak, r, 0.009)
    for i, x in enumerate((-0.20, 0.18)):
        cyl(f"{name}_Coaster{i}", col, 0.045, 0.004, (x, -0.06, 0.402),
            _paint("Cork", (0.72, 0.53, 0.30), 0.85), r, verts=16)
    return r


def beanbag(col, name, loc=(0, 0, 0), rot_z=0, color=(0.43, 0.22, 0.68), **opts):
    """About .74 W x .68 D x .51 H, with a shallow seat dent and stitched seam."""
    r = _root(col, name, loc, rot_z)
    cloth = fabric(f"{name}_Canvas", color, "canvas", rough=0.8)
    vs, fs = [], []
    levels = [(0.0, 0.50), (0.09, 0.86), (0.22, 1), (0.38, 0.92), (0.49, 0.65), (0.45, 0.25)]
    n = 24
    for k, (z, radius) in enumerate(levels):
        for j in range(n):
            a = TAU * j / n
            lump = 1 + 0.035 * math.sin(3 * a + k * 0.2)
            vs.append((0.36 * radius * math.cos(a) * lump,
                       0.33 * radius * math.sin(a) * lump,
                       z + (0.012 * math.sin(2 * a) if k else 0)))
    vs += [(0, 0, 0), (0, 0, 0.435)]
    for k in range(len(levels) - 1):
        for j in range(n):
            fs.append((k * n + j, k * n + (j + 1) % n,
                       (k + 1) * n + (j + 1) % n, (k + 1) * n + j))
    for j in range(n):
        fs += [(len(vs) - 2, (j + 1) % n, j),
               (len(vs) - 1, (len(levels) - 1) * n + j, (len(levels) - 1) * n + (j + 1) % n)]
    _mesh(f"{name}_Body", col, vs, fs, cloth, r, smooth=True)
    seam = _paint("BeanbagSeam", tuple(c * 0.62 for c in color), 0.85)
    _tube(f"{name}_Seam", col,
          [(0.3605 * math.cos(a) * (1 + 0.035 * math.sin(3 * a + 0.4)),
            0.3305 * math.sin(a) * (1 + 0.035 * math.sin(3 * a + 0.4)),
            0.22 + 0.012 * math.sin(2 * a)) for a in (TAU * j / n for j in range(n))],
          0.003, seam, r, cyclic=True)
    return r


def floor_lamp(col, name, loc=(0, 0, 0), rot_z=0, **opts):
    """.48 diameter shade, 1.62 H. Warm emissive shade with an open underside."""
    r = _root(col, name, loc, rot_z)
    metal = _paint("LampOchre", (0.26, 0.23, 0.17), 0.28, 0.65)
    cyl(f"{name}_Base", col, 0.19, 0.04, (0, 0, 0.02), metal, r, bevel=0.008, verts=24)
    cyl(f"{name}_Stem", col, 0.015, 1.33, (0, 0, 0.695), metal, r)
    shade = mat("EP02_WarmShade", (0.98, 0.80, 0.46), rough=0.65,
                emission=(1, 0.66, 0.25), strength=0.65)
    _lathe(f"{name}_Shade", col,
           [(0.24, 1.29), (0.15, 1.62), (0.142, 1.62), (0.231, 1.29), (0.24, 1.29)],
           (0, 0, 0), shade, r)
    sphere(f"{name}_Bulb", col, 0.045, (0, 0, 1.345),
           emit_mat("EP02_LampBulb", (1, 0.72, 0.35), 4), r)
    _torus(f"{name}_LowerRim", col, 0.237, 0.237, 0.006, (0, 0, 1.29), shade, r)
    return r


def _paddle(col, name, parent, loc, color, angle):
    r = _root(col, name, loc, angle, parent)
    ply = wood("EP02_PaddlePly", (0.75, 0.50, 0.25), 10)
    cyl(f"{name}_Blade", col, 0.071, 0.008, (0, 0, 0.004), ply, r, verts=24)
    cyl(f"{name}_Rubber", col, 0.067, 0.003, (0, 0, 0.0095), _paint(f"Paddle{color}", color), r, verts=24)
    _box(f"{name}_Handle", col, (0.027, 0.12, 0.014), (0, -0.106, 0.007), ply, r, 0.007)
    return r


def ping_pong_table(col, name, loc=(0, 0, 0), rot_z=0, **opts):
    """2.74 W x 1.525 D; top_z=.76, net top=.9125; 12 blank notes, 2 paddles, 2 pencils."""
    r = _root(col, name, loc, rot_z)
    r["top_z"] = 0.76
    green = _paint("TableGreen", (0.035, 0.32, 0.20), 0.53)
    white = _paint("CourtWhite", (0.94, 0.97, 0.91), 0.6)
    _box(f"{name}_Top", col, (2.74, 1.525, 0.045), (0, 0, 0.7375), green, r, 0.007)
    for i, y in enumerate((-0.751, 0.751)):
        _box(f"{name}_LongLine{i}", col, (2.72, 0.018, 0.0012), (0, y, 0.7606), white, r, 0)
    for i, x in enumerate((-1.359, 1.359)):
        _box(f"{name}_EndLine{i}", col, (0.018, 1.50, 0.0012), (x, 0, 0.7606), white, r, 0)
    _box(f"{name}_CentreLine", col, (2.71, 0.008, 0.0012), (0, 0, 0.7606), white, r, 0)
    for i, (x, y) in enumerate(((-1.03, -0.54), (-1.03, 0.54), (1.03, -0.54), (1.03, 0.54))):
        _box(f"{name}_Leg{i}", col, (0.055, 0.055, 0.70), (x, y, 0.35), _dark(), r, 0.007)
        _rod(f"{name}_Brace{i}", col, (x, y, 0.10), (math.copysign(0.52, x), y, 0.70), 0.011, _steel(), r)
    for i, y in enumerate((-0.795, 0.795)):
        cyl(f"{name}_NetPost{i}", col, 0.014, 0.18, (0, y, 0.83), _steel(), r)
        _box(f"{name}_NetClamp{i}", col, (0.08, 0.08, 0.06), (0, y, 0.72), _dark(), r, 0.006)
    netmat = _paint("NetCord", (0.72, 0.79, 0.72), 0.7)
    for i in range(33):
        y = -0.7625 + i * 1.525 / 32
        _rod(f"{name}_NetVertical{i}", col, (0, y, 0.767), (0, y, 0.9125), 0.0009, netmat, r, 6)
    for i in range(5):
        z = 0.768 + i * 0.0355
        _rod(f"{name}_NetHorizontal{i}", col, (0, -0.78, z), (0, 0.78, z),
             0.0025 if i == 4 else 0.0009, white if i == 4 else netmat, r, 6)
    rr = random.Random(42)
    papers = [(0.96, 0.96, 0.90), (0.98, 0.85, 0.39), (0.68, 0.84, 0.92), (0.93, 0.69, 0.74)]
    for i in range(12):
        side = -1 if i < 6 else 1
        j = i % 6
        x = side * (0.34 + (j % 3) * 0.31) + rr.uniform(-0.025, 0.025)
        y = (-0.34 if j < 3 else 0.27) + rr.uniform(-0.04, 0.04)
        _box(f"{name}_StudyNote{i}", col, (0.22, 0.15, 0.0018), (x, y, 0.7610),
             _paint(f"Note{i % 4}", papers[i % 4], 0.85), r, 0, rot=(0, 0, rr.uniform(-0.28, 0.28)))
    _paddle(col, f"{name}_Paddle0", r, (-1.15, -0.43, 0.76), (0.72, 0.08, 0.06), -0.4)
    _paddle(col, f"{name}_Paddle1", r, (1.15, 0.43, 0.76), (0.08, 0.22, 0.62), 2.4)
    for i, x in enumerate((-0.72, 0.66)):
        a, b = (x - 0.09, 0.56, 0.7635), (x + 0.08, 0.61, 0.7635)
        _rod(f"{name}_Pencil{i}", col, a, b, 0.0035, _paint("PencilYellow", (0.95, 0.58, 0.04)), r, 6)
        _rod(f"{name}_PencilTip{i}", col, b, (b[0] + 0.018, b[1] + 0.0053, b[2]), 0.0018, _dark(), r, 6)
    return r


def kitchenette(col, name, loc=(0, 0, 0), rot_z=0, length=2.4, **opts):
    """length W x .65 D x 2.10 H; counter .90; sink and mini-fridge included."""
    if length < 1.6:
        raise ValueError("A sink and mini-fridge require kitchenette length >= 1.6 m")
    r = _root(col, name, loc, rot_z)
    paint = _paint("KitchenTeal", (0.12, 0.39, 0.42), 0.38)
    light = _paint("KitchenCream", (0.86, 0.85, 0.72), 0.4)
    counter = _paint("Counter", (0.80, 0.82, 0.77), 0.3)
    _box(f"{name}_ToeKick", col, (length - 0.05, 0.53, 0.10), (0, 0.025, 0.05), _dark(), r)
    start, stop = -length / 2 + 0.57, length / 2
    cabinetw = stop - start
    _box(f"{name}_CabinetCase", col, (cabinetw, 0.59, 0.765), ((start + stop) / 2, 0, 0.475), paint, r)
    ndoors = max(2, round(cabinetw / 0.46))
    dw = cabinetw / ndoors
    for i in range(ndoors):
        hinge = empty(f"{name}_LowerHinge{i}", col, (start + i * dw + 0.01, -0.304, 0.475), r, 0.03)
        _box(f"{name}_LowerDoor{i}", col, (dw - 0.02, 0.025, 0.71), ((dw - 0.02) / 2, 0, 0), paint, hinge)
        _rod(f"{name}_LowerHandle{i}", col, (dw - 0.065, -0.03, 0.10),
             (dw - 0.065, -0.03, 0.25), 0.008, _steel(), hinge)
        for j, z in enumerate((0.10, 0.25)):
            _rod(f"{name}_LowerHandleMount{i}_{j}", col, (dw - 0.065, -0.012, z),
                 (dw - 0.065, -0.03, z), 0.006, _steel(), hinge)
    fx = -length / 2 + 0.275
    fridge = _paint("FridgeMint", (0.71, 0.83, 0.76), 0.29, 0.1)
    _box(f"{name}_FridgeCase", col, (0.52, 0.59, 0.84), (fx, 0, 0.44), fridge, r, 0.025)
    fh = empty(f"{name}_FridgeHinge", col, (fx - 0.245, -0.307, 0.44), r, 0.035)
    _box(f"{name}_FridgeDoor", col, (0.49, 0.035, 0.80), (0.245, 0, 0), fridge, fh, 0.022)
    _rod(f"{name}_FridgeHandle", col, (0.43, -0.035, -0.03), (0.43, -0.035, 0.23), 0.012, _steel(), fh)
    for i, z in enumerate((-0.03, 0.23)):
        _rod(f"{name}_FridgeHandleMount{i}", col, (0.43, -0.017, z), (0.43, -0.035, z), 0.009, _steel(), fh)
    sx, sy, sw, sd = length * 0.10, 0.025, 0.48, 0.355
    xmin, xmax = sx - sw / 2, sx + sw / 2
    for suffix, width, centre in (("Left", xmin + length / 2, (xmin - length / 2) / 2),
                                  ("Right", length / 2 - xmax, (length / 2 + xmax) / 2)):
        _box(f"{name}_Counter{suffix}", col, (width, 0.65, 0.045), (centre, 0, 0.8775), counter, r)
    for suffix, ya, yb in (("Front", -0.325, sy - sd / 2), ("Back", sy + sd / 2, 0.325)):
        _box(f"{name}_Counter{suffix}", col, (sw, yb - ya, 0.045), (sx, (ya + yb) / 2, 0.8775), counter, r, 0.006)
    # A real open basin, below the counter cut-out, rather than a solid silver lid.
    vs = [(sx + x * w, sy + y * d, z) for w, d, z in ((sw / 2, sd / 2, 0.896), (0.19, 0.125, 0.79))
          for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    _mesh(f"{name}_Sink", col, vs, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], _steel(), r)
    cyl(f"{name}_Drain", col, 0.023, 0.0015, (sx, sy, 0.7915), _dark(), r)
    _tube(f"{name}_Faucet", col,
          [(sx, 0.265, 0.90), (sx, 0.265, 1.095), (sx, 0.25, 1.16),
           (sx, 0.21, 1.18), (sx, 0.15, 1.17), (sx, 0.10, 1.12)], 0.012, _steel(), r)
    cyl(f"{name}_TapBase", col, 0.028, 0.016, (sx, 0.265, 0.907), _steel(), r)
    _rod(f"{name}_TapLever", col, (sx + 0.035, 0.26, 0.91), (sx + 0.035, 0.22, 0.97), 0.008, _steel(), r)
    nx = max(6, round(length / 0.18))
    for i in range(nx):
        for j in range(3):
            tile = light if (i + j * 3) % 7 else _paint("TileAccent", (0.27, 0.61, 0.60), 0.3)
            _box(f"{name}_Tile{i}_{j}", col, (length / nx - 0.009, 0.018, 0.19),
                 (-length / 2 + (i + 0.5) * length / nx, 0.324, 1.01 + j * 0.20), tile, r, 0.003)
    _box(f"{name}_UpperCase", col, (length, 0.31, 0.55), (0, 0.19, 1.825), light, r)
    for i in range(max(3, round(length / 0.48))):
        n = max(3, round(length / 0.48))
        width = length / n
        hinge = empty(f"{name}_UpperHinge{i}", col, (-length / 2 + i * width + 0.008, 0.022, 1.825), r, 0.03)
        _box(f"{name}_UpperDoor{i}", col, (width - 0.016, 0.026, 0.525),
             ((width - 0.016) / 2, 0, 0), light, hinge, 0.009)
        _rod(f"{name}_UpperHandle{i}", col, (width - 0.06, -0.028, -0.15),
             (width - 0.06, -0.028, -0.02), 0.007, _steel(), hinge)
        for j, z in enumerate((-0.15, -0.02)):
            _rod(f"{name}_UpperHandleMount{i}_{j}", col, (width - 0.06, -0.012, z),
                 (width - 0.06, -0.028, z), 0.005, _steel(), hinge)
    return r


def _burnt_material(name, root):
    m = bpy.data.materials.new(name + "_ScorchedSteel")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value = 0.82
    b.inputs["Metallic"].default_value = 0.15
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.object = root
    dist = nt.nodes.new("ShaderNodeVectorMath")
    dist.operation = "DISTANCE"
    dist.inputs[1].default_value = (0.12, -0.19, 0.23)
    nt.links.new(tc.outputs["Object"], dist.inputs[0])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 29
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    jitter = nt.nodes.new("ShaderNodeMath")
    jitter.operation = "MULTIPLY"
    jitter.inputs[1].default_value = 0.09
    nt.links.new(noise.outputs["Fac"], jitter.inputs[0])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    nt.links.new(dist.outputs["Value"], add.inputs[0])
    nt.links.new(jitter.outputs[0], add.inputs[1])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.07, (0.012, 0.009, 0.007, 1)
    e[1].position, e[1].color = 0.40, (0.67, 0.68, 0.60, 1)
    e.new(0.20).color = (0.07, 0.043, 0.026, 1)
    e.new(0.29).color = (0.32, 0.27, 0.20, 1)
    nt.links.new(add.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def _microwave_shell(col, name, root, w, d, h, shell):
    t = 0.021
    for i, x in enumerate((-w / 2 + t / 2, w / 2 - t / 2)):
        _box(f"{name}_Side{i}", col, (t, d, h - 0.02), (x, 0, h / 2 + 0.01), shell, root, 0.007)
    for suffix, z in (("Bottom", 0.025), ("Top", h - t / 2)):
        _box(f"{name}_{suffix}", col, (w, d, t), (0, 0, z), shell, root, 0.007)
    _box(f"{name}_Back", col, (w - t, t, h - 0.04), (0, d / 2 - t / 2, h / 2), shell, root, 0.007)
    panelw = w * 0.235
    px = w / 2 - panelw / 2 - 0.008
    _box(f"{name}_ControlPanel", col, (panelw, 0.045, h - 0.042),
         (px, -d / 2 + 0.012, h / 2 + 0.002), shell, root, 0.008)
    dw = w - panelw - 0.033
    hinge = empty(f"{name}_DoorHinge", col, (-w / 2 + 0.012, -d / 2 - 0.006, h / 2 + 0.005), root, 0.035)
    glass = _paint("MicrowaveGlass", (0.012, 0.027, 0.032), 0.22, 0.25)
    _box(f"{name}_DoorFrame", col, (dw, 0.029, h - 0.046), (dw / 2, 0, 0), shell, hinge, 0.011)
    _box(f"{name}_DoorGlass", col, (dw - 0.063, 0.006, h - 0.11),
         (dw / 2 - 0.006, -0.018, 0), glass, hinge, 0.008)
    # Quiet perforations read as a microwave window without external images.
    perforation = _paint("WindowMesh", (0.06, 0.10, 0.11), 0.48, 0.4)
    for i in range(11):
        _box(f"{name}_WindowSlot{i}", col, (0.002, 0.001, h - 0.138),
             (0.045 + i * (dw - 0.10) / 10, -0.022, 0), perforation, hinge, 0)
    _box(f"{name}_DoorHandle", col, (0.022, 0.035, h * 0.43),
         (dw - 0.021, -0.031, 0), _dark(), hinge, 0.008)
    inner = _paint("MicrowaveEnamel", (0.22, 0.25, 0.24), 0.5)
    _box(f"{name}_InteriorFloor", col, (dw - 0.025, d - 0.055, 0.008),
         (-w / 2 + dw / 2 + 0.02, 0, 0.041), inner, root, 0.003)
    cyl(f"{name}_Turntable", col, dw * 0.34, 0.008,
        (-w / 2 + dw / 2 + 0.02, 0, 0.049), _paint("Turntable", (0.50, 0.59, 0.57), 0.25), root, verts=24)
    for i in range(5):
        _box(f"{name}_Vent{i}", col, (0.004, d * 0.35, 0.0015),
             (-w * 0.28 + i * 0.022, 0.015, h + 0.001), _dark(), root, 0)
    for i, (x, y) in enumerate(((-w / 2 + 0.045, -d / 2 + 0.045),
                                (w / 2 - 0.045, -d / 2 + 0.045),
                                (-w / 2 + 0.045, d / 2 - 0.045),
                                (w / 2 - 0.045, d / 2 - 0.045))):
        cyl(f"{name}_Foot{i}", col, 0.018, 0.019, (x, y, 0.0095), _dark(), root, verts=12)
    return hinge, px, dw


def broken_microwave(col, name, loc=(0, 0, 0), rot_z=0, **opts):
    """.52 W x .38 D x .31 H; charred shell, dead display, left-edge DoorHinge."""
    r = _root(col, name, loc, rot_z)
    shell = _burnt_material(name, r)
    hinge, px, dw = _microwave_shell(col, name, r, 0.52, 0.38, 0.31, shell)
    _box(f"{name}_DeadScreen", col, (0.085, 0.005, 0.055),
         (px, -0.203, 0.245), _paint("DeadScreen", (0.0015, 0.002, 0.002), 0.25), r, 0.005)
    for i in range(6):
        cyl(f"{name}_DeadKey{i}", col, 0.009, 0.005,
            (px - 0.022 + i % 2 * 0.044, -0.203, 0.105 + i // 2 * 0.035), _dark(), r, axis="Y", verts=12)
    crack = _paint("GlassCrack", (0.35, 0.40, 0.39), 0.62)
    _tube(f"{name}_Crack", col, [(dw * 0.62, -0.0235, 0.09), (dw * 0.49, -0.0235, 0.035),
                                (dw * 0.58, -0.0235, 0.005), (dw * 0.40, -0.0235, -0.07)], 0.0012, crack, hinge)
    _tube(f"{name}_CrackBranch", col, [(dw * 0.49, -0.0236, 0.035), (dw * 0.32, -0.0236, 0.02),
                                      (dw * 0.25, -0.0236, -0.005)], 0.0009, crack, hinge)
    r["door_hinge"] = hinge.name
    return r


def _drawer(col, name, parent, loc, w, d, h, paint):
    r = empty(name, col, loc, parent, 0.04)
    _box(f"{name}_Front", col, (w, 0.028, h), (0, 0, 0), paint, r, 0.008)
    _box(f"{name}_TrayFloor", col, (w - 0.025, d, 0.012), (0, d / 2, -h / 2 + 0.012), _steel(), r, 0.004)
    for i, x in enumerate((-w / 2 + 0.014, w / 2 - 0.014)):
        _box(f"{name}_TraySide{i}", col, (0.012, d, h * 0.73), (x, d / 2, -0.02), _steel(), r, 0.003)
    _box(f"{name}_TrayBack", col, (w - 0.025, 0.012, h * 0.73), (0, d, -0.02), _steel(), r, 0.003)
    _tube(f"{name}_Handle", col, [(-0.075, -0.017, 0.015), (-0.075, -0.045, 0.015),
                                 (0.075, -0.045, 0.015), (0.075, -0.017, 0.015)], 0.009, _dark(), r)
    return r


def _plant(col, name, parent, loc):
    r = empty(name, col, loc, parent, 0.03)
    terracotta = _paint("PlantPot", (0.62, 0.28, 0.12), 0.58)
    cyl(f"{name}_Pot", col, 0.061, 0.10, (0, 0, 0.05), terracotta, r, r2=0.075, verts=16)
    cyl(f"{name}_Soil", col, 0.067, 0.004, (0, 0, 0.10), _paint("PotSoil", (0.12, 0.08, 0.035), 1), r, verts=16)
    leaf = _paint("PlantLeaf", (0.16, 0.43, 0.12), 0.65)
    for i in range(7):
        a = TAU * i / 7
        end = (0.075 * math.cos(a), 0.075 * math.sin(a), 0.19 + (i % 3) * 0.035)
        _rod(f"{name}_Stem{i}", col, (0, 0, 0.10), end, 0.003, leaf, r, 6)
        ob = sphere(f"{name}_Leaf{i}", col, 0.045, end, leaf, r, scale=(0.45, 0.20, 1.0), segs=10)
        ob.rotation_euler = (0.5 * math.cos(a), 0.5 * math.sin(a), a)
    return r


def metal_desk(col, name, loc=(0, 0, 0), rot_z=0, **opts):
    """1.40 W x .68 D; .76 desktop, about 1.04 H including accessories."""
    r = _root(col, name, loc, rot_z)
    steelpaint = _paint("DeskSteelPaint", (0.46, 0.55, 0.55), 0.4, 0.4)
    top = _paint("DeskTop", (0.16, 0.26, 0.28), 0.34, 0.25)
    _box(f"{name}_Top", col, (1.40, 0.68, 0.044), (0, 0, 0.738), top, r)
    _box(f"{name}_LeftPanel", col, (0.065, 0.57, 0.716), (-0.60, 0, 0.358), steelpaint, r)
    _box(f"{name}_Modesty", col, (1.22, 0.035, 0.38), (0, 0.245, 0.49), steelpaint, r)
    _box(f"{name}_DrawerCase", col, (0.38, 0.58, 0.716), (0.48, 0, 0.358), steelpaint, r)
    for i in range(3):
        _drawer(col, f"{name}_Drawer{i}", r, (0.48, -0.307, 0.14 + i * 0.21), 0.34, 0.51, 0.195, steelpaint)
    laptop = _paint("Laptop", (0.095, 0.13, 0.16), 0.28, 0.55)
    _box(f"{name}_LaptopBase", col, (0.33, 0.24, 0.014), (-0.12, -0.08, 0.767), laptop, r, 0.005)
    _box(f"{name}_LaptopLid", col, (0.33, 0.24, 0.009), (-0.12, -0.08, 0.7785), laptop, r, 0.005)
    _rod(f"{name}_LaptopHinge", col, (-0.26, 0.036, 0.775), (0.02, 0.036, 0.775), 0.006, _steel(), r)
    cup = _paint("PenCup", (0.69, 0.44, 0.16), 0.42, 0.3)
    _lathe(f"{name}_PenCup", col,
           [(0, 0), (0.032, 0), (0.035, 0.09), (0.030, 0.09), (0.028, 0.009), (0, 0.009)],
           (0.38, 0.16, 0.76), cup, r, 16)
    for i in range(4):
        x = 0.365 + (i % 2) * 0.02
        y = 0.145 + (i // 2) * 0.018
        _rod(f"{name}_Pen{i}", col, (x, y, 0.78), (x + (i - 1) * 0.012, y, 0.92 + i * 0.009),
             0.004, _paint(f"Pen{i}", ((0.14, 0.28, 0.6), (0.7, 0.12, 0.10), (0.16, 0.36, 0.16), (0.08, 0.10, 0.13))[i]), r, 8)
    photo = empty(f"{name}_Photo", col, (-0.46, 0.18, 0.76), r, 0.03)
    photo.rotation_euler.x = -0.10
    _box(f"{name}_PhotoFrame", col, (0.18, 0.025, 0.17), (0, 0, 0.085), _dark(), photo, 0.007)
    _box(f"{name}_PhotoImage", col, (0.151, 0.002, 0.141), (0, -0.014, 0.085),
         _paint("PhotoSky", (0.46, 0.69, 0.76)), photo, 0)
    # Abstract sun + mountains; deliberately no faces, text or logos.
    cyl(f"{name}_PhotoSun", col, 0.022, 0.0015, (0.037, -0.016, 0.123),
        _paint("PhotoSun", (0.98, 0.67, 0.16)), photo, axis="Y", verts=16)
    _extrude_xz(f"{name}_PhotoHill", col, [(-0.075, 0.016), (-0.015, 0.11), (0.075, 0.016)],
                0.0015, (0, -0.017, 0), _paint("PhotoHill", (0.20, 0.44, 0.34)), photo)
    _box(f"{name}_PhotoFoot", col, (0.07, 0.08, 0.009), (0, 0.025, 0.0045), _dark(), photo, 0.003)
    _plant(col, f"{name}_Plant", r, (0.56, 0.12, 0.76))
    return r


def office_chair(col, name, loc=(0, 0, 0), rot_z=0, color=(0.15, 0.24, 0.31), **opts):
    """.66 W x .66 D x 1.04 H; seat .45; five caster spokes."""
    r = _root(col, name, loc, rot_z)
    pad = fabric(f"{name}_SeatFabric", color, "canvas", rough=0.7)
    cyl(f"{name}_Stem", col, 0.025, 0.29, (0, 0, 0.235), _steel(), r)
    for i in range(5):
        a = TAU * i / 5
        end = (0.28 * math.cos(a), 0.28 * math.sin(a), 0.065)
        _rod(f"{name}_Spoke{i}", col, (0, 0, 0.105), end, 0.022, _dark(), r)
        cyl(f"{name}_Caster{i}", col, 0.036, 0.042, (end[0], end[1], 0.036), _dark(), r,
            axis="X", verts=12, bevel=0.004, rot=(0, 0, a))
    _box(f"{name}_Seat", col, (0.52, 0.49, 0.11), (0, -0.015, 0.395), pad, r, 0.04)
    _box(f"{name}_BackSupport", col, (0.06, 0.04, 0.49), (0, 0.245, 0.69), _steel(), r)
    _box(f"{name}_Back", col, (0.48, 0.12, 0.51), (0, 0.25, 0.785), pad, r, 0.045, rot=(-0.07, 0, 0))
    for i, x in enumerate((-0.30, 0.30)):
        _tube(f"{name}_ArmSupport{i}", col, [(x, 0.13, 0.40), (x, 0.13, 0.64), (x, -0.15, 0.64)],
              0.016, _dark(), r)
        _box(f"{name}_ArmPad{i}", col, (0.065, 0.31, 0.045), (x, -0.005, 0.66), _dark(), r, 0.017)
    return r


def filing_cabinet(col, name, loc=(0, 0, 0), rot_z=0, drawers=4, **opts):
    """.50 W x .60 D x (.115+.31*drawers) H; Drawer0..N slide toward -Y to open."""
    drawers = max(1, int(drawers))
    h = 0.115 + drawers * 0.31
    r = _root(col, name, loc, rot_z)
    paint = _paint("FilingPaint", (0.35, 0.44, 0.43), 0.40, 0.5)
    _box(f"{name}_Plinth", col, (0.47, 0.56, 0.06), (0, 0, 0.03), _dark(), r)
    for i, x in enumerate((-0.239, 0.239)):
        _box(f"{name}_Side{i}", col, (0.022, 0.60, h - 0.06), (x, 0, (h + 0.06) / 2), paint, r, 0.007)
    _box(f"{name}_Back", col, (0.48, 0.02, h - 0.06), (0, 0.29, (h + 0.06) / 2), paint, r, 0.007)
    _box(f"{name}_Top", col, (0.50, 0.60, 0.025), (0, 0, h - 0.0125), paint, r, 0.008)
    for i in range(drawers):
        z = 0.075 + (i + 0.5) * 0.31
        _box(f"{name}_Rail{i}", col, (0.45, 0.56, 0.01), (0, 0, z - 0.15), _dark(), r, 0)
        _drawer(col, f"{name}_Drawer{i}", r, (0, -0.301, z), 0.447, 0.54, 0.292, paint)
    r["drawer_count"] = drawers
    return r


def _hazards(col, name, parent, loc, w, h):
    _box(name + "_Yellow", col, (w, 0.002, h), loc,
         _paint("HazardYellow", (0.96, 0.63, 0.035), 0.45), parent, 0)

    def clip(poly, axis, bound, greater):
        out = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            ai = a[axis] >= bound if greater else a[axis] <= bound
            bi = b[axis] >= bound if greater else b[axis] <= bound
            if ai:
                out.append(a)
            if ai != bi:
                t = (bound - a[axis]) / (b[axis] - a[axis])
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        return out

    for i in range(-2, int(w / 0.15) + 3):
        x = -w / 2 + i * 0.15
        p = [(x, -h / 2), (x + 0.075, -h / 2), (x + 0.075 + h, h / 2), (x + h, h / 2)]
        p = clip(clip(p, 0, -w / 2, True), 0, w / 2, False)
        if len(p) >= 3:
            _mesh(f"{name}_Stripe{i}", col, [(loc[0] + x, loc[1] - 0.0015, loc[2] + z) for x, z in p],
                  [tuple(range(len(p)))], _dark(), parent)


def _padlock(col, name, parent, loc, scale=1):
    r = empty(name, col, loc, parent, 0.025)
    r.scale = (scale,) * 3
    brass = _paint("PadlockBrass", (0.72, 0.47, 0.12), 0.26, 0.8)
    _box(f"{name}_Body", col, (0.083, 0.035, 0.075), (0, 0, 0), brass, r, 0.009)
    points = [(-0.026, 0, 0.03), (-0.026, 0, 0.059)]
    points += [(0.026 * math.cos(math.pi - j * math.pi / 12), 0,
                0.059 + 0.026 * math.sin(math.pi - j * math.pi / 12)) for j in range(13)]
    points += [(0.026, 0, 0.03)]
    _tube(f"{name}_Shackle", col, points, 0.007, _steel(), r)
    # A small plain circular key recess, without a letter-like keyhole silhouette.
    cyl(f"{name}_KeyRecess", col, 0.008, 0.002, (0, -0.019, -0.006), _dark(), r, axis="Y", verts=12)
    return r


def _lava_lamp(col, name, parent, loc):
    r = empty(name, col, loc, parent, 0.03)
    cyl(f"{name}_Base", col, 0.060, 0.055, (0, 0, 0.0275), _steel(), r, r2=0.043, verts=16)
    glass = bpy.data.materials.get("EP02_LavaGlass")
    if glass is None:
        glass = bpy.data.materials.new("EP02_LavaGlass")
        glass.use_nodes = True
        nt = glass.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        trans = nt.nodes.new("ShaderNodeBsdfTransparent")
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        b.inputs["Base Color"].default_value = (0.25, 0.44, 0.49, 1)
        b.inputs["Roughness"].default_value = 0.18
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value = 0.14
        nt.links.new(trans.outputs[0], mix.inputs[1])
        nt.links.new(b.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
        glass.surface_render_method = "DITHERED"
    _lathe(f"{name}_Glass", col, [(0.042, 0.05), (0.052, 0.10), (0.032, 0.28), (0.029, 0.29)],
           (0, 0, 0), glass, r, 20)
    lava = emit_mat("EP02_Lava", (1, 0.16, 0.025), 1.8)
    for i, (x, z, rad) in enumerate(((0, 0.09, 0.034), (0.012, 0.17, 0.022), (-0.008, 0.238, 0.019))):
        sphere(f"{name}_Blob{i}", col, rad, (x, 0, z), lava, r, scale=(1, 1, 1.3), segs=12)
    cyl(f"{name}_Cap", col, 0.033, 0.055, (0, 0, 0.3075), _steel(), r, r2=0.014, verts=16)
    return r


def _toaster(col, name, parent, loc):
    r = empty(name, col, loc, parent, 0.025)
    _box(f"{name}_Body", col, (0.27, 0.18, 0.18), (0, 0, 0.10),
         _paint("ToasterCream", (0.86, 0.79, 0.61), 0.3, 0.25), r, 0.027)
    for i, y in enumerate((-0.039, 0.039)):
        _box(f"{name}_SlotRim{i}", col, (0.205, 0.041, 0.005), (0, y, 0.192), _steel(), r, 0.007)
        _box(f"{name}_Slot{i}", col, (0.183, 0.021, 0.002), (0, y, 0.195), _dark(), r, 0.005)
    _box(f"{name}_Lever", col, (0.04, 0.025, 0.02), (0.15, -0.02, 0.12), _dark(), r, 0.006)
    _box(f"{name}_Base", col, (0.25, 0.16, 0.02), (0, 0, 0.01), _dark(), r, 0.006)
    return r


def storage_closet(col, name, loc=(0, 0, 0), rot_z=0, **opts):
    """1.42 W x 1.18 D x 2.22 H walk-in recess; inside=(0,.02,.04), local floor centre.

    DoorHinge rotates on Z; negative angles open out toward -Y. Its slab,
    hazard bands and hasp all follow the hinge. Shelf junk stays in the recess.
    """
    r = _root(col, name, loc, rot_z)
    r["inside"] = (0.0, 0.02, 0.04)
    wall = _paint("ClosetWall", (0.58, 0.62, 0.61), 0.68)
    frame = _paint("ClosetFrame", (0.23, 0.30, 0.31), 0.37, 0.6)
    for i, x in enumerate((-0.68, 0.68)):
        _box(f"{name}_WallSide{i}", col, (0.06, 1.18, 2.22), (x, 0, 1.11), wall, r)
        _box(f"{name}_Jamb{i}", col, (0.10, 0.14, 2.18), (x * 0.91, -0.53, 1.09), frame, r)
    _box(f"{name}_RearWall", col, (1.36, 0.055, 2.22), (0, 0.563, 1.11), wall, r)
    _box(f"{name}_Floor", col, (1.30, 1.12, 0.04), (0, 0.02, 0.02), wall, r, 0.005)
    _box(f"{name}_Lintel", col, (1.42, 0.14, 0.12), (0, -0.53, 2.16), frame, r)
    hinge = empty(f"{name}_DoorHinge", col, (-0.57, -0.566, 0), r, 0.08)
    _box(f"{name}_DoorSlab", col, (1.14, 0.07, 2.10), (0.57, 0, 1.06), frame, hinge, 0.014)
    for i, z in enumerate((0.53, 1.54)):
        _hazards(col, f"{name}_Hazard{i}", hinge, (0.57, -0.037, z), 1.00, 0.17)
    _tube(f"{name}_DoorPull", col, [(1.035, -0.042, 0.94), (1.035, -0.09, 0.94),
                                   (1.035, -0.09, 1.15), (1.035, -0.042, 1.15)], 0.013, _steel(), hinge)
    _box(f"{name}_Hasp", col, (0.15, 0.013, 0.045), (1.075, -0.045, 1.29), _steel(), hinge, 0.006)
    _box(f"{name}_Keeper", col, (0.044, 0.04, 0.07), (0.62, -0.62, 1.29), _steel(), r, 0.005)
    _padlock(col, f"{name}_Padlock", hinge, (1.09, -0.07, 1.23), 0.8)
    for i, x in enumerate((-0.57, 0.57)):
        for j, y in enumerate((0.10, 0.48)):
            _box(f"{name}_ShelfUpright{i}_{j}", col, (0.035, 0.035, 1.98), (x, y, 1.03), _steel(), r, 0.004)
    for i, top in enumerate((0.40, 0.88, 1.36, 1.84)):
        _box(f"{name}_Shelf{i}", col, (1.18, 0.43, 0.027), (0, 0.29, top - 0.0135), _steel(), r, 0.004)
    cardboard = _paint("BlankCardboard", (0.67, 0.48, 0.27), 0.8)
    for i, (x, z, w, h) in enumerate(((-0.38, 0.40, 0.27, 0.23), (-0.065, 0.40, 0.25, 0.18),
                                     (-0.28, 1.84, 0.34, 0.19), (0.24, 1.84, 0.29, 0.15))):
        _box(f"{name}_Box{i}", col, (w, 0.27, h), (x, 0.28, z + h / 2), cardboard, r, 0.008)
        _box(f"{name}_BoxTape{i}", col, (0.035, 0.273, 0.002), (x, 0.28, z + h + 0.001),
             _paint("BoxTape", (0.81, 0.66, 0.40), 0.55), r, 0)
    _box(f"{name}_HotPlate", col, (0.28, 0.26, 0.045), (0.36, 0.28, 0.4225), _dark(), r)
    for j, rad in enumerate((0.035, 0.055, 0.075, 0.093)):
        _torus(f"{name}_HotCoil{j}", col, rad, rad, 0.004, (0.36, 0.28, 0.449), _steel(), r)
    _toaster(col, f"{name}_Toaster", r, (-0.33, 0.28, 0.88))
    wire = _paint("ExtensionOrange", (0.91, 0.30, 0.045), 0.48)
    _tube(f"{name}_ExtensionCoil", col,
          [(0.21 + (0.027 + 0.052 * j / 179) * math.cos(TAU * 4 * j / 179),
            0.28 + (0.027 + 0.052 * j / 179) * math.sin(TAU * 4 * j / 179),
            0.887) for j in range(180)], 0.005, wire, r)
    _tube(f"{name}_ExtensionTail", col, [(0.29, 0.28, 0.887), (0.39, 0.23, 0.887), (0.43, 0.16, 0.887)], 0.005, wire, r)
    _box(f"{name}_ExtensionPlug", col, (0.035, 0.045, 0.025), (0.43, 0.15, 0.894), _dark(), r, 0.005)
    for i, x in enumerate((0.421, 0.439)):
        _box(f"{name}_PlugPin{i}", col, (0.004, 0.018, 0.006), (x, 0.12, 0.894), _steel(), r, 0)
    _lava_lamp(col, f"{name}_LavaLamp", r, (-0.35, 0.27, 1.36))
    foam = _paint("ToyFoam", (0.14, 0.47, 0.57), 0.75)
    for i, x in enumerate((0.13, 0.34)):
        cyl(f"{name}_FoamToy{i}", col, 0.024, 0.26, (x, 0.28, 1.49), foam, r, verts=12, bevel=0.008)
        for j, z in enumerate((1.39, 1.58)):
            _torus(f"{name}_FoamBand{i}_{j}", col, 0.024, 0.024, 0.003, (x, 0.28, z), _dark(), r)
    _tube(f"{name}_ToyConnector", col, [(0.13, 0.28, 1.62), (0.15, 0.28, 1.68),
                                       (0.23, 0.28, 1.70), (0.32, 0.28, 1.68), (0.34, 0.28, 1.62)], 0.005, _dark(), r)
    r["door_hinge"] = hinge.name
    return r


def coffee_mug(col, name, parent=None, loc=(0, 0, 0), rot_z=0,
               color=(0.08, 0.43, 0.49), **opts):
    """Empty .09 diameter x .105 H mug, .14 W including handle. Root is handle grip centre."""
    r = _root(col, name, loc, rot_z, parent)
    ceramic = _paint(f"Mug{color}", color, 0.23)
    _lathe(f"{name}_Cup", col,
           [(0, -0.0525), (0.039, -0.0525), (0.045, -0.04), (0.045, 0.05),
            (0.041, 0.0525), (0.037, 0.049), (0.037, -0.04), (0, -0.04)],
           (-0.061, 0, 0), ceramic, r, 28)
    # A C-shaped handle joins the outside wall without crossing the empty cup.
    _tube(f"{name}_Handle", col,
          [(0.002 + 0.025 * math.cos(a), 0, 0.032 * math.sin(a))
           for a in (math.radians(-130 + 260 * j / 24) for j in range(25))],
          0.007, ceramic, r)
    return r


def _screen_material():
    """Shared exact-name shader. Animate Glitch 0..1; internal frame drivers animate noise."""
    m = bpy.data.materials.get("MicroScreen")
    if m:
        return m
    m = bpy.data.materials.new("MicroScreen")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs[0])

    def mathnode(operation, a=None, b=None, label=None):
        node = nt.nodes.new("ShaderNodeMath")
        node.operation = operation
        if label:
            node.label = label
        for i, val in enumerate((a, b)):
            if val is None:
                continue
            if isinstance(val, (int, float)):
                node.inputs[i].default_value = val
            else:
                nt.links.new(val, node.inputs[i])
        return node.outputs[0]

    glitch = nt.nodes.new("ShaderNodeValue")
    glitch.name = "Glitch"
    glitch.label = "0 calm / 1 noisy strobe"
    glitch.outputs[0].default_value = 0
    time = nt.nodes.new("ShaderNodeValue")
    time.name = "Time"
    time.outputs[0].driver_add("default_value").driver.expression = "frame / 6.0"
    rows = mathnode("MULTIPLY", sep.outputs["Y"], 5)
    rowmask = mathnode("LESS_THAN", mathnode("FRACT", rows), 0.32)
    length = mathnode("ADD", mathnode("MULTIPLY", mathnode("FLOOR", rows), 0.063), 0.47)
    calm = mathnode("MULTIPLY", rowmask, mathnode("LESS_THAN", sep.outputs["X"], length))
    calm = mathnode("MULTIPLY", calm, mathnode("GREATER_THAN", sep.outputs["X"], 0.10))
    calm = mathnode("MULTIPLY", calm, mathnode("GREATER_THAN", sep.outputs["Y"], 0.07))
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = 23
    noise.inputs["Detail"].default_value = 2
    nt.links.new(tc.outputs["UV"], noise.inputs["Vector"])
    nt.links.new(time.outputs[0], noise.inputs["W"])
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.bands_direction = "Y"
    wave.inputs["Scale"].default_value = 16
    wave.inputs["Distortion"].default_value = 7
    nt.links.new(tc.outputs["UV"], wave.inputs["Vector"])
    nt.links.new(time.outputs[0], wave.inputs["Phase Offset"])
    noisy = mathnode("GREATER_THAN", mathnode("MULTIPLY", noise.outputs["Fac"], wave.outputs["Fac"]), 0.29)
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.name = "CalmGlitchMix"
    nt.links.new(glitch.outputs[0], mix.inputs[0])
    nt.links.new(calm, mix.inputs[1])
    nt.links.new(noisy, mix.inputs[2])
    colors = nt.nodes.new("ShaderNodeMixRGB")
    colors.inputs[1].default_value = (0.001, 0.018, 0.004, 1)
    colors.inputs[2].default_value = (0.10, 1.0, 0.15, 1)
    nt.links.new(mix.outputs[0], colors.inputs[0])
    emission = nt.nodes.new("ShaderNodeEmission")
    emission.name = "Emission"
    emission.inputs["Strength"].default_value = 2.6
    nt.links.new(colors.outputs[0], emission.inputs[0])
    nt.links.new(emission.outputs[0], out.inputs[0])
    return m


def _rounded_loop(a, b, radius, steps=10):
    points = []
    for cx, cy, start in ((a - radius, b - radius, 0), (-a + radius, b - radius, math.pi / 2),
                          (-a + radius, -b + radius, math.pi), (a - radius, -b + radius, 3 * math.pi / 2)):
        for j in range(steps + 1):
            angle = start + j / steps * math.pi / 2
            points.append(Vector((cx + radius * math.cos(angle), cy + radius * math.sin(angle))))
    return points


def _chain_loop(col, name, parent, a, b, radius, centre, plane_axes):
    # Equal arc-length sampling, including the straight spans between rounded corners.
    points = _rounded_loop(a, b, radius, 12)
    edges = [(points[(i + 1) % len(points)] - p).length for i, p in enumerate(points)]
    perimeter = sum(edges)
    count = round(perimeter / 0.040)
    if count % 2:
        count += 1
    u, v = (Vector(axis) for axis in plane_axes)
    normal = u.cross(v).normalized()

    def sample(distance):
        distance %= perimeter
        for i, length in enumerate(edges):
            if distance <= length:
                p = points[i].lerp(points[(i + 1) % len(points)], distance / length)
                tangent = (points[(i + 1) % len(points)] - points[i]).normalized()
                return p, tangent
            distance -= length
        return points[0], (points[1] - points[0]).normalized()

    for i in range(count):
        p, t = sample(i * perimeter / count)
        tangent = (u * t.x + v * t.y).normalized()
        radial = tangent.cross(normal).normalized()
        cross = normal if i % 2 == 0 else radial
        third = tangent.cross(cross).normalized()
        ob = _torus(f"{name}_Link{i:03d}", col, 0.024, 0.016, 0.006,
                    Vector(centre) + u * p.x + v * p.y, _steel(), parent, major=16, minor=8)
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = Matrix((tangent, cross, third)).transposed().to_quaternion()
    return count


def chained_microwave(col, name, loc=(0, 0, 0), rot_z=0, **opts):
    """.60 W x .45 D x .38 H shell; about .69 x .58 x .48 with .06 m chain links.

    DoorHinge: rotate Z. Start: translate +Y. Chains: parent of two complete
    interlocking link loops and a large front padlock (hide its descendants).
    MicroScreen.nodes['Glitch'] is a Value control; the screen contains bars only.
    """
    r = _root(col, name, loc, rot_z)
    shell = _paint("IndustrialSteel", (0.47, 0.55, 0.56), 0.29, 0.75)
    hinge, px, dw = _microwave_shell(col, name, r, 0.60, 0.45, 0.38, shell)
    # UV-mapped screen, using the same image-plane convention as kc.props.img_mat.
    sw, sh = 0.105, 0.058
    screen = _mesh(f"{name}_Screen", col,
                   [(-sw / 2, 0, -sh / 2), (sw / 2, 0, -sh / 2),
                    (sw / 2, 0, sh / 2), (-sw / 2, 0, sh / 2)], [(0, 1, 2, 3)],
                   _screen_material(), r, (px, -0.2365, 0.303))
    uv = screen.data.uv_layers.new(name="UVMap")
    for loop, pair in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop.uv = pair
    for i in range(9):
        x = px - 0.033 + i % 3 * 0.033
        z = 0.158 + i // 3 * 0.033
        _box(f"{name}_Key{i}", col, (0.020, 0.009, 0.019), (x, -0.2395, z), _dark(), r, 0.004)
    _torus(f"{name}_StartRim", col, 0.023, 0.023, 0.003, (px, -0.238, 0.087), _dark(), r,
           rot=(math.pi / 2, 0, 0))
    start = cyl(f"{name}_Start", col, 0.019, 0.012, (px, -0.2415, 0.087),
                _paint("StartOrange", (0.98, 0.31, 0.045), 0.3), r, axis="Y", verts=20, bevel=0.003)
    for i, (x, z) in enumerate(((-0.283, 0.038), (-0.283, 0.353), (0.283, 0.038), (0.283, 0.353))):
        cyl(f"{name}_Rivet{i}", col, 0.006, 0.002, (x, -0.239, z), _steel(), r, axis="Y", verts=8)
    chains = empty(f"{name}_Chains", col, (0, 0, 0), r, 0.08)
    count_a = _chain_loop(col, f"{name}_ChainA", chains, 0.249, 0.205, 0.036,
                          (-0.095, 0, 0.202), ((0, 1, 0), (0, 0, 1)))
    count_b = _chain_loop(col, f"{name}_ChainB", chains, 0.322, 0.215, 0.039,
                          (0, 0.060, 0.202), ((1, 0, 0), (0, 0, 1)))
    # Lift the appliance off the floor by the bottom chain clearance.
    for child in list(r.children):
        child.location.z += 0.035
    _padlock(col, f"{name}_Padlock", chains, (-0.095, -0.283, 0.15), 1.12)
    r["door_hinge"], r["start"], r["chains"] = hinge.name, start.name, chains.name
    r["chain_links"] = count_a + count_b
    r["screen_material"] = "MicroScreen"
    return r


def _fragment(col, name, centre, rr, material, lo, hi):
    sx, sy, sz = (rr.uniform(lo, hi) for _ in range(3))
    vs = [(-sx * 0.5, -sy * 0.4, -sz * 0.2), (sx * 0.6, -sy * 0.3, -sz * 0.4),
          (sx * 0.35, sy * 0.6, -sz * 0.1), (-sx * 0.4, sy * 0.35, sz * 0.1),
          (rr.uniform(-0.2, 0.2) * sx, 0, sz * 0.65)]
    fs = [(0, 3, 2), (0, 2, 1), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]
    ob = _mesh(name, col, vs, fs, material, loc=centre)
    ob.rotation_euler = tuple(rr.uniform(-math.pi, math.pi) for _ in range(3))
    return ob


def microwave_shards(col, name, center, count=40, seed=1):
    """Irregular .015-.065 m steel, black glass and glowing green fragments; all at center.

    Visibility, scattering and animation are owned by the caller.
    """
    rr = random.Random(seed)
    palette = [_steel(), _paint("ShardGlass", (0.008, 0.019, 0.023), 0.18, 0.3),
               emit_mat("EP02_ShardGreen", (0.07, 1, 0.12), 3.0)]
    return [_fragment(col, f"{name}_Shard{i:03d}", center, rr, palette[i % 7 % 3], 0.015, 0.065)
            for i in range(max(0, int(count)))]


def lacrosse_stick(col, name, parent=None, loc=(0, 0, 0), rot_z=0, **opts):
    """1.0 m hex shaft, .25 W head; total 1.37 H. Grip origin .30 above the butt."""
    r = _root(col, name, loc, rot_z, parent)
    metal = _paint("LacrosseShaft", (0.68, 0.75, 0.77), 0.25, 0.8)
    cyl(f"{name}_Shaft", col, 0.012, 1.0, (0, 0, 0.20), metal, r, verts=6)
    tape = _paint("GripTape", (0.065, 0.12, 0.18), 0.8)
    cyl(f"{name}_Butt", col, 0.016, 0.028, (0, 0, -0.286), tape, r, verts=12, bevel=0.003)
    for i in range(10):
        _torus(f"{name}_GripBand{i}", col, 0.012, 0.012, 0.002,
               (0, 0, -0.12 + i * 0.025), tape, r, major=12, minor=6)
    plastic = _paint("LacrosseHead", (0.90, 0.91, 0.78), 0.4)
    outline = [(0, 0, 0.675), (-0.03, 0, 0.72), (-0.085, 0, 0.83), (-0.118, 0, 0.995),
               (-0.092, 0, 1.055), (0, 0, 1.065), (0.092, 0, 1.055), (0.118, 0, 0.995),
               (0.085, 0, 0.83), (0.03, 0, 0.72)]
    _tube(f"{name}_HeadFrame", col, outline, 0.009, plastic, r, cyclic=True)
    _tube(f"{name}_HeadRearRail", col, [(x, y + 0.023, z) for x, y, z in outline], 0.005, plastic, r, cyclic=True)
    for i in (1, 2, 3, 4, 6, 7, 8, 9):
        x, _, z = outline[i]
        _rod(f"{name}_HeadBridge{i}", col, (x, 0, z), (x, 0.023, z), 0.004, plastic, r, 8)
    string = _paint("PocketString", (0.79, 0.65, 0.40), 0.85)
    rows = [(0.735, 0.035), (0.78, 0.058), (0.83, 0.085), (0.88, 0.095),
            (0.93, 0.107), (0.98, 0.115), (1.025, 0.104), (1.05, 0.078)]
    for j, (z, w) in enumerate(rows):
        _tube(f"{name}_PocketCross{j}", col,
              [(w * (2 * k / 8 - 1), 0.023 + 0.026 * math.sin(math.pi * k / 8), z) for k in range(9)],
              0.0015, string, r)
    for k in range(7):
        f = (k - 3) / 3
        _tube(f"{name}_PocketLong{k}", col,
              [(w * f, 0.023 + 0.026 * (1 - f * f) * math.sin(math.pi * j / (len(rows) - 1)), z)
               for j, (z, w) in enumerate(rows)], 0.0015, string, r)
    return r


def law_textbook(col, name, parent=None, loc=(0, 0, 0), rot_z=0, **opts):
    """.36 W x .28 D x .16 H horizontal tome. Grip at front spine centre, not floor."""
    r = _root(col, name, loc, rot_z, parent)
    cover = _paint("LawMaroon", (0.28, 0.025, 0.048), 0.43)
    gold = _paint("BookGold", (0.87, 0.60, 0.16), 0.30, 0.55)
    pages = _paint("PageCream", (0.87, 0.80, 0.60), 0.82)
    _box(f"{name}_Pages", col, (0.335, 0.253, 0.129), (0, 0.149, 0), pages, r, 0.004)
    for i, z in enumerate((-0.0725, 0.0725)):
        _box(f"{name}_Cover{i}", col, (0.36, 0.28, 0.015), (0, 0.14, z), cover, r, 0.006)
    _box(f"{name}_Spine", col, (0.36, 0.022, 0.16), (0, 0.011, 0), cover, r, 0.006)
    for i, x in enumerate((-0.132, 0.132)):
        _box(f"{name}_GoldSpineBand{i}", col, (0.013, 0.0015, 0.138), (x, -0.0012, 0), gold, r, 0)
        _box(f"{name}_GoldCoverBand{i}", col, (0.013, 0.262, 0.0012), (x, 0.14, 0.0807), gold, r, 0)
    for i in range(7):
        _box(f"{name}_PageEdge{i}", col, (0.326, 0.001, 0.001),
             (0, 0.276, -0.049 + i * 0.016), _paint("PageLine", (0.65, 0.57, 0.40), 0.85), r, 0)
    return r


def tool_bag(col, name, loc=(0, 0, 0), rot_z=0, **opts):
    """.50 W x .29 D; .25 bag lip, about .52 H including handles/tools; open canvas interior."""
    r = _root(col, name, loc, rot_z)
    cloth = fabric(f"{name}_Canvas", (0.65, 0.37, 0.12), "canvas", rough=0.85)
    trim = _paint("BagTrim", (0.16, 0.20, 0.19), 0.68)
    _box(f"{name}_Bottom", col, (0.50, 0.29, 0.035), (0, 0, 0.0175), trim, r)
    for i, y in enumerate((-0.13, 0.13)):
        _box(f"{name}_LongWall{i}", col, (0.49, 0.027, 0.23), (0, y, 0.135), cloth, r, 0.01)
        _box(f"{name}_Lip{i}", col, (0.49, 0.031, 0.018), (0, y, 0.248), trim, r, 0.007)
        pts = [(-0.17, y, 0.23), (-0.16, y, 0.36), (-0.11, y, 0.425),
               (0, y, 0.445), (0.11, y, 0.425), (0.16, y, 0.36), (0.17, y, 0.23)]
        _tube(f"{name}_Handle{i}", col, pts, 0.012, trim, r)
    for i, x in enumerate((-0.235, 0.235)):
        _box(f"{name}_EndWall{i}", col, (0.03, 0.25, 0.23), (x, 0, 0.135), cloth, r)
    _box(f"{name}_FrontPocket", col, (0.20, 0.015, 0.125), (0.075, -0.153, 0.125), cloth, r, 0.01)
    _rod(f"{name}_ScrewdriverShaft", col, (-0.15, 0.015, 0.10), (-0.19, 0.015, 0.39), 0.005, _steel(), r, 8)
    _rod(f"{name}_ScrewdriverGrip", col, (-0.19, 0.015, 0.37), (-0.205, 0.015, 0.50),
         0.020, _paint("ToolRed", (0.76, 0.10, 0.045)), r, 10)
    _box(f"{name}_WrenchShaft", col, (0.026, 0.016, 0.29), (0.13, 0.035, 0.30), _steel(), r, 0.007, rot=(0, 0.13, 0))
    _extrude_xz(f"{name}_WrenchJaw", col,
                [(-0.035, -0.03), (-0.042, 0.017), (-0.026, 0.038), (-0.015, 0.008),
                 (0.013, 0.002), (0.025, 0.032), (0.041, 0.012), (0.031, -0.03)],
                0.019, (0.15, 0.035, 0.46), _steel(), r)
    for i, c in enumerate(((0.13, 0.46, 0.24), (0.94, 0.69, 0.08), (0.11, 0.32, 0.64))):
        _tube(f"{name}_Wire{i}", col, [(0.02 + i * 0.035, -0.015, 0.14),
                                      (0.01 + i * 0.035, 0, 0.35), (0.04 + i * 0.035, 0, 0.39),
                                      (0.09 + i * 0.035, -0.04, 0.35)], 0.004, _paint(f"Wire{i}", c), r)
    return r


def _dough_material():
    m = bpy.data.materials.get("EP02_ToastedDough")
    if m:
        return m
    m = bpy.data.materials.new("EP02_ToastedDough")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value = 0.64
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 32
    noise.inputs["Detail"].default_value = 2
    noise.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.25, (0.20, 0.055, 0.009, 1)
    e[1].position, e[1].color = 0.78, (0.93, 0.56, 0.19, 1)
    e.new(0.42).color = (0.48, 0.20, 0.035, 1)
    e.new(0.54).color = (0.76, 0.37, 0.075, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs[0])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    fine = nt.nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = 480
    fine.inputs["Detail"].default_value = 1
    nt.links.new(tc.outputs["Object"], fine.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.16
    bump.inputs["Distance"].default_value = 0.0012
    nt.links.new(fine.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return m


def dough_goblin(col, name, loc=(0, 0, 0), scale=1.0, seed=1, rot_z=0, **opts):
    """Approx .22 W x .15 D x .14 H pizza roll (before scale); seeded dough shape.

    Returns root, body, four hip EMPTYs (rotate X to step), and a jaw EMPTY
    (positive X opens down). Feet rest on local Z=0. All features scale together.
    """
    if scale <= 0:
        raise ValueError("dough_goblin scale must be positive")
    rr = random.Random(seed)
    r = _root(col, name, loc, rot_z)
    r.scale = (scale,) * 3
    w, d = 0.205 * rr.uniform(0.94, 1.09), 0.122 * rr.uniform(0.92, 1.10)
    phase = rr.uniform(0, TAU)
    n, vs, fs = 32, [], []
    levels = [(0.047, 0.70), (0.056, 0.93), (0.074, 1), (0.103, 0.99),
              (0.122, 0.87), (0.132, 0.49)]
    outline = []
    for j in range(n):
        a = TAU * j / n
        x = math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)) * w / 2
        y = math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a)) * d / 2
        lump = 1 + 0.035 * math.sin(5 * a + phase) + 0.018 * math.sin(9 * a - phase)
        outline.append((x * lump, y * lump))
    for k, (z, factor) in enumerate(levels):
        for j, (x, y) in enumerate(outline):
            a = TAU * j / n
            vs.append((x * factor, y * factor, z - 0.09 + 0.002 * math.sin(3 * a + phase + k * 0.4)))
    vs.extend(((0, 0, 0.044 - 0.09), (0, 0, 0.135 - 0.09)))
    for k in range(len(levels) - 1):
        for j in range(n):
            fs.append((k * n + j, k * n + (j + 1) % n,
                       (k + 1) * n + (j + 1) % n, (k + 1) * n + j))
    for j in range(n):
        fs.extend(((len(vs) - 2, (j + 1) % n, j),
                   (len(vs) - 1, (len(levels) - 1) * n + j, (len(levels) - 1) * n + (j + 1) % n)))
    dough = _dough_material()
    body = _mesh(f"{name}_Body", col, vs, fs, dough, r, (0, 0, 0.09), smooth=True)
    crust = _paint("CrimpCrust", (0.65, 0.30, 0.065), 0.7)
    rimpoints = [(x * 0.99, y * 0.99, 0.061 + 0.0015 * math.sin(j * 0.8 + phase))
                 for j, (x, y) in enumerate(outline)]
    _tube(f"{name}_CrimpSeam", col, rimpoints, 0.004, crust, r, cyclic=True)
    for j in range(24):
        a = TAU * j / 24
        x = math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)) * w / 2
        y = math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a)) * d / 2
        _rod(f"{name}_Crimp{j}", col, (x * 0.94, y * 0.94, 0.059),
             (x * 1.015, y * 1.015, 0.067), 0.0025, crust, r, 6)
    legs = []
    for i, (side, front) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        hip = empty(f"{name}_Leg{i}", col, (side * w * 0.34, front * d * 0.31, 0.056), r, 0.012)
        _box(f"{name}_Leg{i}_Stub", col, (0.023, 0.027, 0.043), (side * 0.009, 0, -0.018), dough, hip, 0.008)
        _box(f"{name}_Leg{i}_Foot", col, (0.039, 0.038, 0.019),
             (side * 0.016, -0.008, -0.0465), crust, hip, 0.006)
        legs.append(hip)
    facey = -d / 2 - 0.006
    socketmat = _paint("GoblinSockets", (0.115, 0.035, 0.009), 0.58)
    eye = emit_mat("EP02_GoblinRedEyes", (1, 0.012, 0.004), 4.0)
    for i, side in enumerate((-1, 1)):
        x = side * w * 0.18
        sphere(f"{name}_Socket{i}", col, 0.016, (x, facey + 0.004, 0.106), socketmat, r,
               scale=(1.12, 0.45, 0.75), segs=12)
        sphere(f"{name}_Eye{i}", col, 0.009, (x, facey - 0.004, 0.106), eye, r,
               scale=(1, 0.5, 0.86), segs=12)
        _rod(f"{name}_Brow{i}", col, (x - 0.018, facey - 0.002, 0.121 + side * 0.004),
             (x + 0.018, facey - 0.002, 0.121 - side * 0.004), 0.004, crust, r, 8)
    mouth = _paint("GoblinMouth", (0.027, 0.006, 0.004), 0.7)
    _box(f"{name}_Mouth", col, (0.094, 0.014, 0.032), (0, facey + 0.001, 0.078), mouth, r, 0.010)
    jaw = empty(f"{name}_Jaw", col, (0, facey + 0.004, 0.069), r, 0.018)
    _box(f"{name}_JawDough", col, (0.095, 0.026, 0.014), (0, -0.013, -0.006), dough, jaw, 0.005)
    _box(f"{name}_JawInside", col, (0.076, 0.019, 0.003), (0, -0.013, 0.002), mouth, jaw, 0)
    tooth = _paint("TinyTeeth", (0.99, 0.94, 0.79), 0.38)
    for j in range(5):
        x = (j - 2) * 0.016
        _extrude_xz(f"{name}_UpperTooth{j}", col, [(x - 0.005, 0.091), (x + 0.005, 0.091), (x, 0.080)],
                    0.004, (0, facey - 0.007, 0), tooth, r)
    for j in range(4):
        x = (j - 1.5) * 0.017
        _extrude_xz(f"{name}_LowerTooth{j}", col, [(x - 0.004, 0.003), (x, 0.011), (x + 0.004, 0.003)],
                    0.004, (0, -0.023, 0), tooth, jaw)
    sauce = _paint("PizzaSauce", (0.65, 0.035, 0.008), 0.26)
    _tube(f"{name}_SauceOoze", col,
          [(w * 0.46, -0.013, 0.088), (w * 0.52, -0.022, 0.073),
           (w * 0.51, -0.025, 0.051), (w * 0.53, -0.028, 0.020)], 0.007, sauce, r,
          radii=[1, 1.2, 0.8, 1.0])
    sphere(f"{name}_SauceDrop", col, 0.012, (w * 0.53, -0.028, 0.009), sauce, r,
           scale=(1.25, 0.95, 0.75), segs=12)
    r["seed"] = seed
    return {"root": r, "body": body, "legs": legs, "jaw": jaw}


def _pulse_material():
    m = bpy.data.materials.get("GreenPulse")
    if m:
        return m
    m = bpy.data.materials.new("GreenPulse")
    m.use_nodes = True
    m.surface_render_method = "DITHERED"
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs[0])
    sub = nt.nodes.new("ShaderNodeMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = 0.5
    nt.links.new(sep.outputs["Y"], sub.inputs[0])
    absolute = nt.nodes.new("ShaderNodeMath")
    absolute.operation = "ABSOLUTE"
    nt.links.new(sub.outputs[0], absolute.inputs[0])
    width = nt.nodes.new("ShaderNodeMath")
    width.operation = "MULTIPLY"
    width.inputs[1].default_value = 2
    nt.links.new(absolute.outputs[0], width.inputs[0])
    falloff = nt.nodes.new("ShaderNodeMath")
    falloff.operation = "SUBTRACT"
    falloff.use_clamp = True
    falloff.inputs[0].default_value = 1
    nt.links.new(width.outputs[0], falloff.inputs[1])
    fade = nt.nodes.new("ShaderNodeValue")
    fade.name = "Fade"
    fade.outputs[0].default_value = 1
    alpha = nt.nodes.new("ShaderNodeMath")
    alpha.operation = "MULTIPLY"
    nt.links.new(falloff.outputs[0], alpha.inputs[0])
    nt.links.new(fade.outputs[0], alpha.inputs[1])
    strength = nt.nodes.new("ShaderNodeMath")
    strength.operation = "MULTIPLY"
    strength.inputs[1].default_value = 3.5
    nt.links.new(alpha.outputs[0], strength.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission")
    em.name = "Emission"
    em.inputs[0].default_value = (0.055, 1, 0.18, 1)
    nt.links.new(strength.outputs[0], em.inputs[1])
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(alpha.outputs[0], mix.inputs[0])
    nt.links.new(trans.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return m


def green_pulse(col, name, loc=(0, 0, 0), rot_z=0, **opts):
    """Flat annulus, radius .50 +/- .07; 1.14 W/D; surface .006 above root.

    Animate root.scale for expansion; GreenPulse.nodes['Fade'] 1..0 for fade.
    Both transparency and emission fall to zero at both radial edges.
    """
    r = _root(col, name, loc, rot_z)
    segments, bands = 96, 8
    vs, fs, uvcoords = [], [], []
    for i in range(segments + 1):
        a = TAU * i / segments
        for j in range(bands + 1):
            radius = 0.43 + 0.14 * j / bands
            vs.append((radius * math.cos(a), radius * math.sin(a), 0.006))
            uvcoords.append((i / segments, j / bands))
    for i in range(segments):
        for j in range(bands):
            a = i * (bands + 1) + j
            fs.append((a, a + bands + 1, a + bands + 2, a + 1))
    ob = _mesh(f"{name}_Ring", col, vs, fs, _pulse_material(), r)
    uv = ob.data.uv_layers.new(name="UVMap")
    for loop in ob.data.loops:
        uv.data[loop.index].uv = uvcoords[loop.vertex_index]
    return r


def _smoke_material():
    m = bpy.data.materials.get("EP02_CrumbSmoke")
    if m:
        return m
    m = bpy.data.materials.new("EP02_CrumbSmoke")
    m.use_nodes = True
    m.surface_render_method = "DITHERED"
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    diffuse = nt.nodes.new("ShaderNodeBsdfPrincipled")
    diffuse.inputs["Base Color"].default_value = (0.29, 0.31, 0.28, 1)
    diffuse.inputs["Roughness"].default_value = 1
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = 0.16
    nt.links.new(trans.outputs[0], mix.inputs[1])
    nt.links.new(diffuse.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return m


def crumbs(col, name, center, count=30, seed=1):
    """.004-.018 m toasted breadcrumb meshes, initially at center, with tapered smoke children.

    Caller scatters/hides the returned meshes and their descendants together.
    """
    rr = random.Random(seed)
    result = []
    smoke = _smoke_material()
    for i in range(max(0, int(count))):
        ob = _fragment(col, f"{name}_Crumb{i:03d}", center, rr, _dough_material(), 0.004, 0.018)
        # Smoke rises in local Z even though each crumb mesh has a random orientation.
        ob.rotation_euler = (0, 0, rr.uniform(-math.pi, math.pi))
        h = rr.uniform(0.023, 0.055)
        _tube(f"{name}_Crumb{i:03d}_Smoke", col,
              [(0, 0, 0.005), (0.004, 0, h * 0.35), (-0.003, 0.002, h * 0.65), (0.004, 0, h)],
              0.002, smoke, ob, radii=[0.4, 1, 0.65, 0.05])
        result.append(ob)
    return result
