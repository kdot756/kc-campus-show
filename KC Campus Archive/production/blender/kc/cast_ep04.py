"""The two new students and a four-arm rig that uses the same heads, hats and sleeves."""
import bpy
from . import rig
from .util import box, coll, cyl, empty, fabric, part, sphere


def register():
    rig.SKIN.update(Brad=rig.srgb("bb8161"), Chad=rig.srgb("ebbc90"))
    rig.CAST.update(
        Brad=dict(face="brad", hair="cap", hair_col=rig.srgb("2148ae"), shirt=rig.srgb("aae331"),
                  sleeves="short", pants=rig.srgb("242939"), pants_len="shorts",
                  shoes=rig.srgb("2a56ce"), sole=rig.srgb("d1e1f2")),
        Chad=dict(face="chad", hair="beanie", hair_col=rig.srgb("711e3c"), shirt=rig.srgb("8c334f"),
                  sleeves="long", pants=rig.srgb("303c57"), pants_kind="denim", pants_len="long",
                  shoes=rig.srgb("a77544"), sole=rig.srgb("4e3c31")),
    )


def plaid():
    existing = bpy.data.materials.get("ChadFlannel")
    if existing:
        return existing
    cloth = fabric("ChadFlannel", rig.srgb("833652"), "knit")
    nodes, links = cloth.node_tree.nodes, cloth.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    coord = nodes.new("ShaderNodeTexCoord")
    bands = []
    for direction in ("X", "Y", "Z"):
        wave = nodes.new("ShaderNodeTexWave")
        wave.wave_type = "BANDS"
        wave.bands_direction = direction
        wave.wave_profile = "SAW"
        wave.inputs["Scale"].default_value = 2.7
        links.new(coord.outputs["Object"], wave.inputs["Vector"])
        band = nodes.new("ShaderNodeMath")
        band.operation = "GREATER_THAN"
        band.inputs[1].default_value = 0.65
        links.new(wave.outputs["Fac"], band.inputs[0])
        bands.append(band.outputs[0])
    # Repeating stripes in height plus stripes that wrap around the block.
    around = nodes.new("ShaderNodeMath")
    around.operation = "MULTIPLY"
    links.new(bands[0], around.inputs[0])
    links.new(bands[1], around.inputs[1])
    combined = nodes.new("ShaderNodeMath")
    combined.operation = "ADD"
    links.new(around.outputs[0], combined.inputs[0])
    links.new(bands[2], combined.inputs[1])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*rig.srgb("863351"), 1)
    ramp.color_ramp.elements[1].color = (*rig.srgb("41213e"), 1)
    ramp.color_ramp.elements.new(0.36).color = (*rig.srgb("a65362"), 1)
    links.new(combined.outputs[0], ramp.inputs[0])
    links.new(ramp.outputs[0], bsdf.inputs["Base Color"])
    return cloth


def make(name):
    actor = rig.build(name)
    head = actor["Head"]
    collection = head.users_collection[0]
    spec = rig.CAST[name]
    cap = fabric(f"{name}_Hat", spec["hair_col"], "canvas" if name == "Brad" else "knit")
    top = rig.HEAD_H
    if name == "Brad":
        # His tank top uses the shared torso rig with bare R6 arms.
        for side in ("R", "L"):
            shoulder = actor["Arm" + side]
            arm = next(ob for ob in shoulder.children if ob.type == "MESH")
            tag = arm.name
            skin = arm.data.materials[1]
            bpy.data.objects.remove(arm, do_unlink=True)
            part(tag, collection, (0.3, 0.3, 0.6), (0, 0, -0.3), [skin],
                 lambda center, normal: 0, shoulder, bevel=0.02)
        cyl("BradCapBand", collection, 0.198, 0.067, (0, 0.006, top - 0.018), cap, head, verts=28, bevel=0.017)
        sphere("BradCapCrown", collection, 1, (0, 0.006, top + 0.002), cap, head,
               scale=(0.196, 0.196, 0.078), segs=24)
        box("BradCapBill", collection, (0.29, 0.183, 0.033), (0, 0.211, top - 0.035),
            cap, head, bevel=0.014, rot=(0.075, 0, 0))
        box("BradCapStrap", collection, (0.104, 0.010, 0.024), (0, -0.191, top - 0.022),
            fabric("BradCapStrapFabric", rig.srgb("86b8ed"), "canvas"), head, bevel=0)
    else:
        sphere("ChadBeanieCrown", collection, 1, (0, 0.008, top + 0.016), cap, head,
               scale=(0.204, 0.203, 0.124), segs=24)
        brim = fabric("ChadBeanieCuff", rig.srgb("8e3150"), "knit")
        cyl("ChadBeanieBand", collection, 0.205, 0.064, (0, 0.007, top - 0.006),
            brim, head, verts=28, bevel=0.016)
        cloth = plaid()
        for pivot in ("Torso", "ArmR", "ArmL"):
            mesh = next(ob for ob in actor[pivot].children if ob.type == "MESH")
            mesh.data.materials[0] = cloth
    for ob in collection.objects:
        ob["actor"] = name
    return actor


def fused():
    # Build with the original materials so both halves match the unfused students.
    # Head decal materials have independent animation data for both speakers.
    collection = coll("Fused_Roommates")
    root = empty("Shared_Root", collection)
    torso = empty("Shared_Chest", collection, (0, 0, 0.60), root)
    b, c = make("Brad"), make("Chad")
    leg_source = b
    for side in ("L", "R"):
        leg = leg_source["Leg" + side]
        leg.parent = root
        leg.location.x *= 1.25
        leg.location.z = 0.60
        leg.scale.x = 1.19
    left_shirt = next(ob for ob in b["Torso"].children if ob.type == "MESH").data.materials[0]
    right_shirt = next(ob for ob in c["Torso"].children if ob.type == "MESH").data.materials[0]
    part("Shared_OneTorso", collection, (1.02, 0.36, 0.72), (0, 0.0, 0.36),
         [left_shirt, right_shirt], lambda p, n: int(p.x > 0),
         torso, cuts_x=(0,), bevel=0.025)
    accessories = {}
    for who, actor, sign in (("Brad", b, -1), ("Chad", c, 1)):
        head = actor["Head"]
        head.parent = torso
        head.location = (sign * 0.254, -0.005, 0.718)
        outer = actor["ArmR" if sign < 0 else "ArmL"]
        inner = actor["ArmL" if sign < 0 else "ArmR"]
        outer.parent = torso
        inner.parent = torso
        outer.location = (sign * 0.671, -0.012, 0.706)
        inner.location = (sign * 0.649, 0.048, 0.368)
        outer.scale = (0.86, 0.91, 1.01)
        inner.scale = (0.81, 0.86, 0.94)
        accessories[who] = dict(head=head, upper=outer, lower=inner,
                                EyesMat=actor["EyesMat"], MouthMat=actor["MouthMat"])
    discard = [*b["Root"].children_recursive, b["Root"], *c["Root"].children_recursive, c["Root"]]
    for ob in reversed(discard):
        bpy.data.objects.remove(ob, do_unlink=True)
    for ob in root.children_recursive:
        ob["actor"] = "Shared"
        if collection not in ob.users_collection:
            collection.objects.link(ob)
        for old_collection in tuple(ob.users_collection):
            if old_collection != collection:
                old_collection.objects.unlink(ob)
    return root, torso, accessories
