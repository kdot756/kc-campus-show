"""Classic Roblox R6 characters for the KC Campus Show, built to the KC character bible:
cylinder heads with drawn face decals (eyes + mouth images, switched by keyframed index), clothing painted onto the
body parts like Roblox Shirt/Pants textures (no overlapping shells), real hair accessories.

Hierarchy: Root (feet) -> Torso pivot (hip, z=0.6) -> Head pivot (neck) / ArmR, ArmL (shoulders); Root -> LegR, LegL.
Faces -Y. "R" = character's right = -X. Limb pivots: negative X rotation raises the limb forward; ArmR outward = +Y rot,
ArmL outward = -Y rot. Head +Z rotation turns the face toward +X. Hands: Actor.hand(side) (z=-0.58 under the arm).
Face: Actor.set_eyes(frame, i) / set_mouth(frame, i) (indexes in make_faces.py).
"""
import math, os, random
import bpy, bmesh
from mathutils import Vector
from .util import box, cyl, sphere, empty, mat, coll, fabric, part, face_material

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FACES = os.path.join(HERE, "tex", "faces")
LEG_H, TORSO_H = 0.6, 0.6
HEAD_R, HEAD_H = 0.19, 0.37


def srgb(hexs):
    h = hexs.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


SKIN = {"KC": srgb("4e2d1d"), "Michael": srgb("4a2a1b"), "Mir": srgb("9a6643"), "Wayne": srgb("8f5c3c"), "Toby": srgb("e2b48f"),
        "Terry": srgb("94603f"), "MrM": srgb("3f2417"), "Dean": srgb("e3b48e")}

CAST = {
    # bible: black short-sleeve tee, detailed khaki cargo shorts, cream sneakers, simple gold chain, short waves
    "KC": dict(face="kc", hair="waves", hair_col=srgb("16100c"), shirt=srgb("141416"), sleeves="short",
               pants=srgb("b49c72"), pants_kind="canvas", pants_len="shorts", cargo=True,
               shoes=srgb("efe6cf"), sole=srgb("fbfaf6"), chain=True),
    # bible: gold and cream varsity jacket, teal tee, dark blue jeans, cream sneakers, tousled hair
    "Mir": dict(face="mir", hair="tousled", hair_col=srgb("1d140f"), shirt=srgb("1f9c96"), jacket=srgb("d39a1c"),
                jacket_trim=srgb("f1e6cc"), sleeves="long", pants=srgb("23365e"), pants_kind="denim", pants_len="long",
                shoes=srgb("efe6cf"), sole=srgb("fbfaf6")),
    "Michael": dict(face="michael", hair="afro", hair_col=srgb("17110d"), glasses=True, shirt=srgb("2f6b45"),
                    rib=srgb("244f34"), sleeves="long", pants=srgb("8b8a84"), pants_kind="canvas", pants_len="long",
                    shoes=srgb("6a3f22"), sole=srgb("3a2416")),
    "Wayne": dict(face="wayne", hair="locs", hair_col=srgb("21160e"), heavy=True, shirt=srgb("e8742a"),
                  sleeves="short", pants=srgb("1b1b1f"), pants_kind="knit", pants_len="long", cuffs=srgb("e9e9e9"),
                  shoes=srgb("c8262b"), sole=srgb("f6f6f6"), lanyard=True),
    "Toby": dict(face="toby", hair="bedhead", hair_col=srgb("8a5a2b"), shirt=srgb("8fb7ef"), stripes=srgb("3a64c4"),
                 sleeves="long", pants=srgb("ef8fb1"), pants_kind="knit", checks=srgb("fbd3e1"), pants_len="long",
                 shoes=srgb("c9c9cf"), sole=srgb("c9c9cf"), slippers=True),
    # Terry (EP02): athlete — red lacrosse pinny over a white long-sleeve, black shorts, white high-tops, locs tied up + red headband
    # EP03+: Terry's sleeves are BLACK (white sleeves + Mir's cream sleeves made them read as the same guy)
    "Terry": dict(face="terry", hair="locs_up", hair_col=srgb("1c130d"), headband=srgb("d8262d"), shirt=srgb("141416"),
                  pinny=srgb("cf2a2f"), pinny_side=srgb("f4f4f2"), sleeves="long", pants=srgb("3b3f47"), pants_kind="knit",
                  pants_len="shorts", shoes=srgb("f7f7f7"), sole=srgb("2a2a2e"), shoe_h=0.17),
    # Mr. M (EP02): Hall Director — light-blue button-up under a navy cardigan, khakis, brown loafers, low cut with grey temples
    # Dean Vance (EP03, Director of Housing, recurring boss): tall, sharp grey suit, white shirt + dark tie, slicked-back
    # black hair with a silver streak, thin wire glasses, permanent scowl
    "Dean": dict(face="dean", hair="slick", hair_col=srgb("16120f"), streak=srgb("c9c9cc"), shirt=srgb("f2f2f0"),
                 jacket=srgb("5d6168"), jacket_trim=srgb("50545a"), tie=srgb("1d2233"), sleeves="long", pants=srgb("575b62"),
                 pants_kind="canvas", pants_len="long", shoes=srgb("141414"), sole=srgb("0a0a0a"), shoe_h=0.08,
                 glasses=True, wire=True, tall=1.12),
    "MrM": dict(face="mrm", hair="lowcut", hair_col=srgb("141010"), temples=srgb("8d8a86"), shirt=srgb("a9c8ea"),
                jacket=srgb("1f2c4f"), jacket_trim=srgb("17213d"), sleeves="long", pants=srgb("5b4632"), pants_kind="canvas",
                pants_len="long", shoes=srgb("5a3218"), sole=srgb("2e1a0e"), shoe_h=0.08),
}


def torus(name, col, R, r, loc, material, parent, rot=(0, 0, 0), seg=16, rseg=6):
    me = bpy.data.meshes.new(name)
    verts, faces = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for j in range(rseg):
            b = 2 * math.pi * j / rseg
            verts.append(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
    for i in range(seg):
        for j in range(rseg):
            faces.append((i * rseg + j, i * rseg + (j + 1) % rseg, ((i + 1) % seg) * rseg + (j + 1) % rseg, ((i + 1) % seg) * rseg + j))
    me.from_pydata(verts, [], faces)
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    ob.location, ob.rotation_euler, ob.parent = loc, rot, parent
    me.materials.append(material)
    return ob


def face_plane(name, col, head, parent, material, offset):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bm.loops.layers.uv.new("UVMap")
    bmesh.ops.create_grid(bm, x_segments=18, y_segments=18, size=0.17, calc_uvs=True)
    bm.to_mesh(me); bm.free()
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    ob.parent = parent
    ob.location = (0, -0.32, head.location.z)
    ob.rotation_euler = (math.pi / 2, 0, 0)
    sw = ob.modifiers.new("Wrap", 'SHRINKWRAP')
    sw.target = head
    sw.wrap_method = 'PROJECT'
    sw.use_project_z = True          # plane's local Z = world +Y after the 90 deg X rotation... handled by both dirs
    sw.use_negative_direction = True
    sw.use_positive_direction = True
    sw.offset = offset
    return ob


class Actor:
    def __init__(self, name, parts):
        self.name = name
        self.p = parts

    def __getitem__(self, k):
        return self.p[k]

    def hand(self, side="R"):
        return self.p["Hand" + side]

    def _key_idx(self, matkey, frame, i):
        node = self.p[matkey].node_tree.nodes["Idx"]
        node.outputs[0].default_value = i
        node.outputs[0].keyframe_insert("default_value", frame=frame)
        fc = self.p[matkey].node_tree.animation_data.action
        for fcu in _fcurves(fc):
            for kp in fcu.keyframe_points:
                kp.interpolation = 'CONSTANT'

    def set_eyes(self, frame, i):
        self._key_idx("EyesMat", frame, i)

    def set_mouth(self, frame, i):
        self._key_idx("MouthMat", frame, i)


def _fcurves(action):
    if action is None:
        return []
    if hasattr(action, "fcurves") and len(getattr(action, "fcurves", [])):
        return action.fcurves
    out = []  # Blender 5 layered actions
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in strip.channelbags:
                out.extend(bag.fcurves)
    return out


def build(name, col=None, seed=1):
    s = CAST[name]
    rnd = random.Random(seed)
    col = col or coll("Cast")
    c = coll(f"Char_{name}", col)
    skin = mat(f"{name}_Skin", SKIN[name], rough=0.5)
    shirt = fabric(f"{name}_Shirt", s["shirt"], "knit")
    pants = fabric(f"{name}_Pants", s["pants"], s.get("pants_kind", "canvas"))
    shoe = fabric(f"{name}_Shoe", s["shoes"], "fuzz" if s.get("slippers") else "leather", rough=0.55)
    sole = mat(f"{name}_Sole", s["sole"], rough=0.5)
    heavy = s.get("heavy")
    tw, td = (0.78, 0.42) if heavy else (0.6, 0.3)
    lw = tw / 2
    aw = 0.3 if heavy else 0.3
    P = {}
    root = P["Root"] = empty(f"{name}_Root", c, size=0.3)

    # ---------------- legs (pants painted on; shoes painted on the bottom like classic R6)
    for side, sx in (("R", -1), ("L", 1)):
        lp = P["Leg" + side] = empty(f"{name}_Leg{side}", c, (sx * lw / 2, 0, LEG_H), root, 0.1)
        mats = [pants, skin, shoe, sole]
        SH = s.get("shoe_h", 0.11)
        cuts_z = [-0.3 + 0.03, -0.3 + SH]
        ankle = None
        if s["pants_len"] == "shorts":
            cuts_z.append(0.3 - 0.33)
        if s.get("cuffs"):
            mats.append(mat(f"{name}_Cuff", s["cuffs"], rough=0.7)); cuts_z.append(-0.3 + 0.16)
        if s.get("checks"):
            mats.append(fabric(f"{name}_Check", s["checks"], "knit"))
            cuts_z += [0.18, 0.12, -0.0, -0.06]
        cuts_y = []
        if s.get("cargo"):
            mats.append(fabric(f"{name}_Pocket", tuple(v * 0.82 for v in s["pants"]), "canvas"))
            cuts_y = [-0.07, 0.07]
            cuts_z.append(0.3 - 0.11)

        def assign(cn, n, sx=sx):
            z = cn.z
            if z < -0.3 + 0.03:
                return 3
            if z < -0.3 + SH:
                return 2
            if s.get("cuffs") and z < -0.3 + 0.16:
                return 4
            if s["pants_len"] == "shorts" and z < 0.3 - 0.33:
                return 1
            if s.get("checks") and (0.12 < z < 0.18 or -0.06 < z < 0.0):
                return 4
            if s.get("cargo") and abs(n.x) > 0.5 and n.x * sx > 0 and abs(cn.y) < 0.07 and 0.3 - 0.33 < z < 0.3 - 0.11:
                return len(mats) - 1
            return 0
        part(f"{name}_Leg{side}Mesh", c, (lw, td, LEG_H), (0, 0, -0.3), mats, assign, lp,
             cuts_z=cuts_z, cuts_y=cuts_y, bevel=0.018)
        if s.get("slippers"):
            fz = fabric(f"{name}_Fuzz", s["shoes"], "fuzz")
            sl = box(f"{name}_Slipper{side}", c, (lw + 0.04, td + 0.12, 0.08), (0, -0.05, -LEG_H + 0.04), fz, lp, bevel=0.035)
            P["Slipper" + side] = sl
            for ex in (-1, 1):
                sphere(f"{name}_SlipBump{side}{ex}", c, 0.03, (ex * 0.06, -0.13, 0.04), fz, sl)

    # ---------------- torso (shirt painted on)
    to = P["Torso"] = empty(f"{name}_Torso", c, (0, 0, LEG_H), root, 0.15)
    tmats = [shirt]
    cx, cz = [], []
    if s.get("jacket"):
        tmats = [fabric(f"{name}_Jacket", s["jacket"], "canvas", rough=0.65), shirt, fabric(f"{name}_Trim", s["jacket_trim"], "knit")]
        cx, cz = [-0.085, 0.085], [-0.24, 0.255]
        seams = (-.144, -.012, .12)
        if s.get("puffer"):
            tmats.append(mat(f"{name} padded jacket stitch", tuple(.76*v for v in s["jacket"]), rough=.80))
            cz += [z + offset for z in seams for offset in (-.003,.003)]

        def tassign(cn, n):
            if cn.z < -0.24 or cn.z > 0.255:
                return 2
            if n.y < -0.5 and abs(cn.x) < 0.085:
                return 1
            if s.get("puffer") and any(abs(cn.z-z)<.0031 for z in seams):
                return 3
            return 0
    elif s.get("pinny"):
        tmats = [fabric(f"{name}_Pinny", s["pinny"], "knit"), fabric(f"{name}_PinnySide", s["pinny_side"], "knit"), shirt]
        edge = tw / 2 - 0.075
        cx, cz = [-edge, edge], [0.24]

        def tassign(cn, n):
            if cn.z > 0.24 and abs(n.y) > 0.5 and abs(cn.x) < 0.12:
                return 2          # white long-sleeve showing at the neckline
            if abs(n.x) > 0.5 or abs(cn.x) > edge:
                return 1          # white side panels
            return 0
    elif s.get("stripes"):
        tmats = [shirt, fabric(f"{name}_Stripe", s["stripes"], "knit")]
        cz = [-0.3 + 0.06 + k * 0.11 + d for k in range(5) for d in (0, 0.035)]

        def tassign(cn, n):
            for k in range(5):
                z0 = -0.3 + 0.06 + k * 0.11
                if z0 < cn.z < z0 + 0.035:
                    return 1
            return 0
    elif s.get("rib"):
        tmats = [shirt, fabric(f"{name}_Rib", s["rib"], "knit")]
        cz = [-0.25]

        def tassign(cn, n):
            return 1 if cn.z < -0.25 else 0
    elif s.get("crop"):
        tmats, cz = [shirt, skin], [-0.17]

        def tassign(cn, n):
            return 1 if cn.z < -0.17 else 0
    else:
        def tassign(cn, n):
            return 0
    part(f"{name}_TorsoMesh", c, (tw, td, TORSO_H), (0, 0, 0.3), tmats, tassign, to, cuts_x=cx, cuts_z=cz, bevel=0.02)
    if s.get("chain"):
        # Even, symmetric curb chain: links placed at equal arc-length steps along a smooth U on the chest,
        # each link's long axis along the curve, alternating flat / on-edge so they interlock.
        gold = mat("GoldLinks", (1.0, 0.58, 0.08), rough=0.2, metal=1.0)
        RX, RZ, A = 0.14, 0.2, 1.25
        cy = -td / 2 - 0.007
        samples = [(-A + 2 * A * k / 400) for k in range(401)]
        pts = [(RX * math.sin(a), TORSO_H - 0.008 - RZ * (math.cos(a) - math.cos(A))) for a in samples]  # U: hangs lowest at center
        arc = [0.0]
        for k in range(1, len(pts)):
            arc.append(arc[-1] + math.dist(pts[k], pts[k - 1]))
        step = 0.026
        n = int(arc[-1] / step) | 1                     # odd count -> one link dead center
        step = arc[-1] / n
        for i in range(n + 1):
            target = i * step
            k = min(range(len(arc)), key=lambda j: abs(arc[j] - target))
            a = samples[k]
            x, z = pts[k]
            phi = math.atan2(RZ * math.sin(a), RX * math.cos(a))   # tangent angle in the chest (XZ) plane
            flat = i % 2 == 0
            ln = torus(f"{name}_Link{i}", c, 0.0115, 0.0038, (x, cy - (0.0 if flat else 0.004), z), gold, to,
                       rot=(math.pi / 2, -phi, 0) if flat else (0, -phi, 0))
            ln.scale = (1.55, 1, 1) if flat else (1.55, 1, 1)
    if s.get("lanyard"):
        lan = mat(f"{name}_Lanyard", srgb("2650c8"), rough=0.6)
        for sx in (-1, 1):
            box(f"{name}_Lan{sx}", c, (0.025, 0.006, 0.28), (sx * 0.07, -td / 2 - 0.004, 0.44), lan, to, bevel=0, rot=(0, math.radians(sx * 14), 0))
        box(f"{name}_Badge", c, (0.08, 0.008, 0.11), (0, -td / 2 - 0.006, 0.25), mat("BadgeWhite", (0.95, 0.95, 0.95)), to, bevel=0.004)

    # ---------------- arms (sleeves painted on)
    for side, sx in (("R", -1), ("L", 1)):
        ap = P["Arm" + side] = empty(f"{name}_Arm{side}", c, (sx * (tw / 2 + aw / 2), 0, TORSO_H), to, 0.1)
        if s.get("jacket"):
            amats = [fabric(f"{name}_Trim", s["jacket_trim"], "knit"), skin, fabric(f"{name}_Jacket", s["jacket"], "canvas")]
            cz = [-0.3 + 0.1, -0.3 + 0.15]
            if s.get("puffer"):
                amats.append(tmats[-1])
                cz += [z + offset for z in seams[1:] for offset in (-.003,.003)]

            def aassign(cn, n):
                if s.get("puffer") and any(abs(cn.z-z)<.0031 for z in seams[1:]):
                    return 3
                return 1 if cn.z < -0.2 else (2 if cn.z < -0.15 else 0)
        elif s["sleeves"] == "short":
            amats, cz = [shirt, skin], [0.3 - 0.22]

            def aassign(cn, n):
                return 0 if cn.z > 0.08 else 1
        else:
            extra = s.get("stripes") or s.get("rib")
            amats = [shirt, skin] + ([fabric(f"{name}_Stripe" if s.get("stripes") else f"{name}_Rib", extra, "knit")] if extra else [])
            cz = [-0.2] + ([0.15, 0.185, 0.04, 0.075] if s.get("stripes") else []) + ([-0.15] if s.get("rib") else [])

            def aassign(cn, n):
                if cn.z < -0.2:
                    return 1
                if s.get("rib") and cn.z < -0.15:
                    return 2
                if s.get("stripes") and (0.15 < cn.z < 0.185 or 0.04 < cn.z < 0.075):
                    return 2
                return 0
        part(f"{name}_Arm{side}Mesh", c, (aw, td if not heavy else 0.34, 0.6), (0, 0, -0.3), amats, aassign, ap, cuts_z=cz, bevel=0.02)
        P["Hand" + side] = empty(f"{name}_Hand{side}", c, (0, -0.02, -0.55), ap, 0.05)

    # ---------------- head: cylinder + face decals
    hp = P["Head"] = empty(f"{name}_Head", c, (0, 0, TORSO_H), to, 0.15)
    head = cyl(f"{name}_HeadMesh", c, HEAD_R, HEAD_H, (0, 0, HEAD_H / 2 + 0.005), skin, hp, verts=32)
    bv = head.modifiers.new("Bevel", 'BEVEL'); bv.width = 0.06; bv.segments = 5; bv.limit_method = 'ANGLE'
    eyes = face_material(f"{name}_Eyes", [os.path.join(FACES, f"eyes_{s['face']}_{i}.png") for i in range(8)])
    mouth = face_material(f"{name}_Mouth", [os.path.join(FACES, f"mouth_{i}.png") for i in range(9)])
    P["EyesMat"], P["MouthMat"] = eyes, mouth
    face_plane(f"{name}_FaceEyes", c, head, hp, eyes, 0.0025)
    face_plane(f"{name}_FaceMouth", c, head, hp, mouth, 0.0032)

    # ---------------- hair accessories
    hc = fabric(f"{name}_Hair", s["hair_col"], "fuzz", rough=0.85)
    top = HEAD_H + 0.005
    kind = s["hair"]
    if kind in ("waves", "tousled", "locs", "bedhead", "locs_up", "lowcut"):
        cap_h = {"waves": 0.085, "tousled": 0.11, "locs": 0.11, "bedhead": 0.13, "locs_up": 0.1, "lowcut": 0.075}[kind]
        r = HEAD_R + (0.007 if kind in ("waves", "lowcut") else 0.014)
        capm = hc
        if kind == "waves":
            capm = bpy.data.materials.new(f"{name}_Waves"); capm.use_nodes = True
            nt = capm.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.45
            tc = nt.nodes.new("ShaderNodeTexCoord"); wv = nt.nodes.new("ShaderNodeTexWave")
            wv.wave_type = 'RINGS'; wv.rings_direction = 'SPHERICAL'; wv.inputs["Scale"].default_value = 9; wv.inputs["Distortion"].default_value = 2
            nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
            ramp = nt.nodes.new("ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].color = (*s["hair_col"], 1)
            ramp.color_ramp.elements[1].color = (*[v * 4 for v in s["hair_col"]], 1)
            nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
            bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.4
            nt.links.new(wv.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
        cap = cyl(f"{name}_HairCap", c, r, cap_h, (0, 0.004, top - cap_h / 2 + 0.006), capm, hp, verts=32)
        b2 = cap.modifiers.new("Bevel", 'BEVEL'); b2.width = 0.05; b2.segments = 4; b2.limit_method = 'ANGLE'
        back_h = {"waves": 0.17, "tousled": 0.2, "locs": 0.2, "bedhead": 0.2, "locs_up": 0.18, "lowcut": 0.15}[kind]
        bk = cyl(f"{name}_HairBack", c, r - 0.001, back_h, (0, 0.03, top - back_h / 2 - 0.02), capm, hp, verts=32)
        # keep only the back half of the back piece so it never covers the face
        bk.scale = (1, 0.9, 1)
        bk.location.y = 0.045
    if kind == "locs_up":   # Terry: short locs gathered up top + headband
        for i in range(14):
            a = i / 14 * 2 * math.pi
            L = rnd.uniform(0.12, 0.18)
            cyl(f"{name}_LocUp{i}", c, 0.022, L, (math.cos(a) * 0.07, 0.02 + math.sin(a) * 0.07, top + L / 2 - 0.01), hc, hp, verts=8,
                rot=(math.sin(a) * -0.35, math.cos(a) * 0.35, 0))
        band = mat(f"{name}_Headband", s["headband"], rough=0.6)
        cyl(f"{name}_Headband", c, HEAD_R + 0.016, 0.045, (0, 0, top - 0.055), band, hp, verts=32)
    if kind == "slick":     # slicked-back: smooth cap swept back + a silver streak
        sl = cyl(f"{name}_SlickCap", c, HEAD_R + 0.012, 0.11, (0, 0.012, HEAD_H - 0.045), hc, hp, verts=32)
        b3 = sl.modifiers.new("Bevel", 'BEVEL'); b3.width = 0.05; b3.segments = 4; b3.limit_method = 'ANGLE'
        cyl(f"{name}_SlickBack", c, HEAD_R + 0.011, 0.18, (0, 0.05, HEAD_H - 0.13), hc, hp, verts=32)
        box(f"{name}_Streak", c, (0.05, 0.3, 0.012), (0.07, 0.03, HEAD_H + 0.012), mat(f"{name}_Streak", s["streak"], rough=0.35), hp, bevel=0.004)
    if s.get("tie"):
        tie = mat(f"{name}_Tie", s["tie"], rough=0.4)
        box(f"{name}_Tie", c, (0.06, 0.008, 0.36), (0, -td / 2 - 0.006, 0.38), tie, to, bevel=0.003)
        box(f"{name}_TieKnot", c, (0.07, 0.012, 0.05), (0, -td / 2 - 0.008, 0.575), tie, to, bevel=0.004)
    if s.get("temples"):
        grey = fabric(f"{name}_Temples", s["temples"], "fuzz", rough=0.9)
        for sx in (-1, 1):
            box(f"{name}_Temple{sx}", c, (0.022, 0.09, 0.09), (sx * (HEAD_R + 0.004), 0.02, top - 0.1), grey, hp, bevel=0.008)
    if kind == "tousled":
        for i in range(9):
            a = -0.9 + i * 0.22
            bx = box(f"{name}_Tuft{i}", c, (0.09, 0.16, 0.06), (math.sin(a) * 0.11, -0.02 + rnd.uniform(-0.03, 0.06), top + 0.035 + rnd.uniform(-0.01, 0.02)),
                     hc, hp, bevel=0.025, rot=(rnd.uniform(-0.5, -0.2), rnd.uniform(-0.4, 0.4), a))
        box(f"{name}_Fringe", c, (0.26, 0.06, 0.05), (0.02, -0.17, top - 0.02), hc, hp, bevel=0.022, rot=(0.35, 0, -0.15))
    elif kind == "afro":
        sphere(f"{name}_Afro", c, 1, (0, 0.035, top - 0.02), hc, hp, scale=(0.29, 0.27, 0.22), segs=24)
        for k in range(12):
            a = k / 12 * 2 * math.pi
            sphere(f"{name}_AfroPuff{k}", c, 1, (math.cos(a) * 0.23, 0.035 + math.sin(a) * 0.21, top - 0.02 + rnd.uniform(-0.03, 0.08)), hc, hp, scale=(0.095, 0.095, 0.09), segs=12)
    elif kind == "locs":
        for i in range(22):
            a = math.radians(-100 + i * (200 / 21))
            x, y = math.sin(a) * (HEAD_R + 0.02), math.cos(a) * (HEAD_R + 0.02)
            L = rnd.uniform(0.26, 0.38)
            cyl(f"{name}_Loc{i}", c, 0.022, L, (x, y, top - 0.06 - L / 2), hc, hp, verts=8, rot=(math.cos(a) * 0.12, -math.sin(a) * 0.12, 0))
        sphere(f"{name}_LocBun", c, 1, (0, 0.06, top + 0.03), hc, hp, scale=(0.09, 0.08, 0.06))
    elif kind == "bedhead":
        for i in range(10):
            box(f"{name}_Tuft{i}", c, (0.08, 0.08, rnd.uniform(0.08, 0.13)),
                (rnd.uniform(-0.15, 0.15), rnd.uniform(-0.12, 0.14), top + 0.03), hc, hp, bevel=0.025,
                rot=(rnd.uniform(-0.7, 0.7), rnd.uniform(-0.7, 0.7), rnd.uniform(0, 3)))
    if s.get("glasses"):
        fr = mat("WireFrame", (0.75, 0.72, 0.65), rough=0.2, metal=1.0) if s.get("wire") else mat("GlassesFrame", (0.02, 0.02, 0.025), rough=0.3)
        lens = mat("GlassesLens", (0.75, 0.9, 1.0), rough=0.05, alpha=0.15)
        gy, gz = -HEAD_R - 0.03, HEAD_H / 2 + 0.035
        for sx in (-1, 1):
            cxx = sx * 0.075
            for nm, sz_, off in (("T", (0.12, 0.012, 0.014), (0, 0, 0.045)), ("B", (0.12, 0.012, 0.014), (0, 0, -0.045)),
                                 ("O", (0.014, 0.012, 0.1), (sx * 0.06, 0, 0)), ("I", (0.014, 0.012, 0.1), (-sx * 0.06, 0, 0))):
                box(f"{name}_Gl{nm}{sx}", c, sz_, (cxx + off[0], gy, gz + off[2]), fr, hp, bevel=0)
            box(f"{name}_GlLens{sx}", c, (0.11, 0.003, 0.085), (cxx, gy, gz), lens, hp, bevel=0)
            box(f"{name}_GlArm{sx}", c, (0.012, 0.2, 0.012), (sx * (HEAD_R + 0.002), gy + 0.1, gz + 0.04), fr, hp, bevel=0)
        box(f"{name}_GlBridge", c, (0.04, 0.012, 0.012), (0, gy, gz + 0.02), fr, hp, bevel=0)
    for o in c.objects:
        o["actor"] = name
    if s.get("tall"):
        root.scale = (s["tall"],) * 3
    a = Actor(name, P)
    a.set_eyes(1, 0)
    a.set_mouth(1, 0)
    return a
