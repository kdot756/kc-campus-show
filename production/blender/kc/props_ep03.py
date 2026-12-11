"""EP03 / The Fire Drill: reusable, headless-safe Blender 5.x props.

Metres, Z up, fronts face local -Y. Furniture roots are at floor centre;
wall fixtures use bottom centre (raise ``loc.z`` to mount them). The binder
and extinguisher have grip origins. Child transforms are parent-local.
``top_z`` is a root-local surface height, even for translated copies.

All physical meshes have ``solid=True``; display glows and FX instead have
``noclip=True``. No images, fonts, simulation caches or external assets.
The EP02 construction helpers are imported, never modified or duplicated.
"""

import math
import random

import bpy
from mathutils import Vector

from .util import cyl, sphere, mat, emit_mat, fabric
from .props import wood
from .props_ep02 import (
    _root, _box as _ep_box, _mesh as _ep_mesh, _tube as _ep_tube,
    _rod as _ep_rod, _torus as _ep_torus, _lathe as _ep_lathe,
    _extrude_xz as _ep_prism, coffee_mug as _ep_mug,
)

__all__ = [
    "front_desk", "fire_panel", "laptop", "cable", "melted_laptop",
    "code_book", "brick_wall_material", "lobby_chair", "potted_plant",
    "mailboxes", "stair_flight", "fire_door", "concrete_material",
    "strobe_light", "wall_extinguisher", "hand_extinguisher",
    "poster_with_tape", "fire_elemental", "fire_particles", "molten_block",
    "foam_burst", "smoke_puffs",
]


def _tag(ob, noclip=False):
    ob["noclip" if noclip else "solid"] = True
    other = "solid" if noclip else "noclip"
    if other in ob:
        del ob[other]
    return ob


def _box(*args, noclip=False, **kwargs):
    return _tag(_ep_box(*args, **kwargs), noclip)


def _cyl(*args, noclip=False, **kwargs):
    return _tag(cyl(*args, **kwargs), noclip)


def _sphere(*args, noclip=False, **kwargs):
    return _tag(sphere(*args, **kwargs), noclip)


def _mesh(*args, noclip=False, **kwargs):
    return _tag(_ep_mesh(*args, **kwargs), noclip)


def _rod(*args, noclip=False, **kwargs):
    return _tag(_ep_rod(*args, **kwargs), noclip)


def _torus(*args, noclip=False, **kwargs):
    return _tag(_ep_torus(*args, **kwargs), noclip)


def _lathe(*args, noclip=False, **kwargs):
    return _tag(_ep_lathe(*args, **kwargs), noclip)


def _prism(*args, noclip=False, **kwargs):
    return _tag(_ep_prism(*args, **kwargs), noclip)


def _tube(name, col, points, radius, material, parent=None, cyclic=False,
          radii=None, noclip=False):
    """Reuse EP02's capped poly tube, then bake its bevel with the data API.

    Mesh conversion makes hoses and cables visible to the mesh clipping audit.
    No selection changes, mode changes or object-convert operators are needed.
    """
    source = _ep_tube(name + "_Build", col, points, radius, material,
                      cyclic=cyclic, radii=radii)
    bpy.context.view_layer.update()
    evaluated = source.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = bpy.data.meshes.new_from_object(evaluated)
    mesh.name = name + "_Mesh"
    curve = source.data
    bpy.data.objects.remove(source, do_unlink=True)
    bpy.data.curves.remove(curve)
    ob = bpy.data.objects.new(name, mesh)
    col.objects.link(ob)
    ob.parent = parent
    for face in mesh.polygons:
        face.use_smooth = True
    return _tag(ob, noclip)


def _paint(label, rgb, rough=0.42, metal=0.0):
    return mat("EP03_" + label, rgb, rough=rough, metal=metal)


def _steel():
    return _paint("Steel", (0.39, 0.46, 0.50), 0.30, 0.72)


def _dark():
    return _paint("Graphite", (0.025, 0.034, 0.043), 0.42, 0.15)


def _math(nt, operation, a, b=None):
    node = nt.nodes.new("ShaderNodeMath")
    node.operation = operation
    for index, value in enumerate((a, b)):
        if value is None:
            continue
        if isinstance(value, (int, float)):
            node.inputs[index].default_value = value
        else:
            nt.links.new(value, node.inputs[index])
    return node.outputs[0]


def _control(nt, name, default):
    value = nt.nodes.new("ShaderNodeValue")
    value.name = value.label = name
    value.outputs[0].default_value = default
    bounded = nt.nodes.new("ShaderNodeMath")
    bounded.name = name + "_Clamp"
    bounded.operation = "MULTIPLY"
    bounded.inputs[1].default_value = 1
    bounded.use_clamp = True
    nt.links.new(value.outputs[0], bounded.inputs[0])
    return bounded.outputs[0]


def _switch_material(name, rgb, control="Blink", strength=5, default=1,
                     off=(0.012, 0.016, 0.014)):
    """One named material/control per requested channel; copies never reset it."""
    existing = bpy.data.materials.get(name)
    if existing:
        return existing
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    material.diffuse_color = (*rgb, 1)
    nt = material.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.27
    factor = _control(nt, control, default)
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.inputs[1].default_value = (*off, 1)
    mix.inputs[2].default_value = (*rgb, 1)
    nt.links.new(factor, mix.inputs[0])
    nt.links.new(mix.outputs[0], bsdf.inputs["Base Color"])
    bsdf.inputs["Emission Color"].default_value = (*rgb, 1)
    nt.links.new(_math(nt, "MULTIPLY", factor, strength),
                 bsdf.inputs["Emission Strength"])
    return material


def _face(col, name, w, h, loc, material, parent):
    """UV-mapped vertical rectangle, outward normal -Y; an optical overlay."""
    ob = _mesh(name, col,
               [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2),
                (w / 2, 0, h / 2), (-w / 2, 0, h / 2)],
               [(0, 1, 2, 3)], material, parent, loc, noclip=True)
    layer = ob.data.uv_layers.new(name="UVMap")
    uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for loop in ob.data.loops:
        layer.data[loop.index].uv = uvs[loop.vertex_index]
    return ob


def brick_wall_material():
    """BrickWall: .26 x .10 m red-brown bricks, light 8 mm mortar, X/Z wall."""
    existing = bpy.data.materials.get("BrickWall")
    if existing:
        return existing
    material = bpy.data.materials.new("BrickWall")
    material.use_nodes = True
    material.diffuse_color = (0.43, 0.15, 0.075, 1)
    nt = material.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.86
    coords = nt.nodes.new("ShaderNodeTexCoord")
    separate = nt.nodes.new("ShaderNodeSeparateXYZ")
    combine = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(coords.outputs["Object"], separate.inputs[0])
    for dest, source in (("X", "X"), ("Y", "Z"), ("Z", "Y")):
        nt.links.new(separate.outputs[source], combine.inputs[dest])
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.offset_frequency = 2
    brick.inputs["Scale"].default_value = 1
    brick.inputs["Brick Width"].default_value = 0.26
    brick.inputs["Row Height"].default_value = 0.10
    brick.inputs["Mortar Size"].default_value = 0.008
    brick.inputs["Mortar Smooth"].default_value = 0.003
    brick.inputs["Color1"].default_value = (0.50, 0.18, 0.085, 1)
    brick.inputs["Color2"].default_value = (0.31, 0.085, 0.038, 1)
    brick.inputs["Mortar"].default_value = (0.72, 0.68, 0.55, 1)
    nt.links.new(combine.outputs[0], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.invert = True
    bump.inputs["Strength"].default_value = 0.28
    bump.inputs["Distance"].default_value = 0.008
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], bsdf.inputs["Normal"])
    return material


def concrete_material():
    """RawConcrete: light grey, subtle fine grain and broad darker patches."""
    existing = bpy.data.materials.get("RawConcrete")
    if existing:
        return existing
    material = bpy.data.materials.new("RawConcrete")
    material.use_nodes = True
    material.diffuse_color = (0.61, 0.63, 0.62, 1)
    nt = material.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.90
    coords = nt.nodes.new("ShaderNodeTexCoord")
    patches = nt.nodes.new("ShaderNodeTexNoise")
    patches.inputs["Scale"].default_value = 3.4
    patches.inputs["Detail"].default_value = 2
    nt.links.new(coords.outputs["Object"], patches.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.23
    ramp.color_ramp.elements[0].color = (0.43, 0.46, 0.45, 1)
    ramp.color_ramp.elements[1].position = 0.58
    ramp.color_ramp.elements[1].color = (0.65, 0.67, 0.65, 1)
    nt.links.new(patches.outputs["Fac"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bsdf.inputs["Base Color"])
    grain = nt.nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 85
    grain.inputs["Detail"].default_value = 2
    nt.links.new(coords.outputs["Object"], grain.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.13
    bump.inputs["Distance"].default_value = 0.009
    nt.links.new(grain.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], bsdf.inputs["Normal"])
    return material


def front_desk(col, name, loc=(0, 0, 0), rot_z=0, **opts):
    """L desk, 2.80 W x 1.80 D; counter 1.05, worktop .76, CRT top 1.24."""
    root = _root(col, name, loc, rot_z)
    oak = wood("EP03_ReceptionOak", (0.57, 0.32, 0.13), 5)
    edge = wood("EP03_ReceptionEdge", (0.28, 0.14, 0.065), 5)
    top = _paint("CounterCream", (0.84, 0.78, 0.61), 0.34)
    _box(name + "_Front", col, (2.80, 0.13, 0.995), (0, -0.72, 0.4975), oak, root)
    _box(name + "_Return", col, (0.16, 1.44, 0.995), (-1.20, 0.18, 0.4975), oak, root)
    _box(name + "_Counter", col, (2.80, 0.36, 0.055), (0, -0.72, 1.0225), top, root)
    _box(name + "_ReturnCounter", col, (0.44, 1.44, 0.055), (-1.18, 0.18, 1.0225), top, root)
    _box(name + "_Desktop", col, (2.30, 0.76, 0.045), (0.06, -0.11, 0.7375), oak, root)
    _box(name + "_ToeKick", col, (2.69, 0.08, 0.10), (0, -0.80, 0.09), edge, root, 0.008)
    for index, x in enumerate((-0.85, -0.27, 0.31, 0.89)):
        _box(f"{name}_FrontInset{index}", col, (0.53, 0.012, 0.66),
             (x, -0.791, 0.57), edge, root, 0.008)
        _box(f"{name}_FrontPanel{index}", col, (0.49, 0.014, 0.62),
             (x, -0.802, 0.57), oak, root, 0.008)
    for index, x in enumerate((-0.95, 1.04)):
        _box(f"{name}_DeskSupport{index}", col, (0.065, 0.67, 0.715),
             (x, -0.08, 0.3575), oak, root)

    beige = _paint("VintageBeige", (0.76, 0.71, 0.56), 0.43)
    _box(name + "_CRTBase", col, (0.36, 0.29, 0.05), (-0.20, -0.03, 0.785), beige, root)
    _box(name + "_CRTStand", col, (0.13, 0.13, 0.065), (-0.20, 0, 0.8425), beige, root)
    _box(name + "_CRTShell", col, (0.48, 0.35, 0.365), (-0.20, -0.005, 1.0575), beige, root, 0.025)
    _box(name + "_CRTBezel", col, (0.42, 0.022, 0.30), (-0.20, -0.19, 1.075), _dark(), root)
    _box(name + "_CRTGlass", col, (0.373, 0.007, 0.248), (-0.20, -0.205, 1.084),
         _paint("CRTGlass", (0.004, 0.025, 0.010), 0.18), root, 0.009)
    green = emit_mat("EP03_CRTBars", (0.08, 0.78, 0.18), 1.4)
    for index, length in enumerate((0.24, 0.17, 0.27, 0.13, 0.20)):
        _box(f"{name}_CRTBar{index}", col, (length, 0.002, 0.009),
             (-0.35 + length / 2, -0.210, 1.17 - index * 0.038), green, root, 0,
             noclip=True)
    for index in range(5):
        _box(f"{name}_CRTVent{index}", col, (0.003, 0.14, 0.011),
             (0.041, 0.005, 1.02 + index * 0.028), _dark(), root, 0)
    _box(name + "_Keyboard", col, (0.48, 0.14, 0.028), (-0.20, -0.39, 0.774), beige, root, 0.008)
    for row in range(4):
        for key in range(11):
            _box(f"{name}_Key{row}_{key}", col, (0.032, 0.023, 0.006),
                 (-0.405 + key * 0.041, -0.44 + row * 0.031, 0.791), top, root, 0.002)
    brass = _paint("BellBrass", (0.73, 0.48, 0.12), 0.24, 0.75)
    _cyl(name + "_BellBase", col, 0.075, 0.018, (0.99, -0.73, 1.059), _dark(), root, verts=20)
    _lathe(name + "_Bell", col,
           [(0, 0), (0.069, 0), (0.063, 0.036), (0.043, 0.060), (0, 0.068)],
           (0.99, -0.73, 1.068), brass, root)
    button = _root(col, name + "_BellButton", (0.99, -0.73, 1.143), parent=root)
    _cyl(name + "_BellButtonCap", col, 0.017, 0.012, (0, 0, 0), brass, button, verts=16)
    _cyl(name + "_BellButtonStem", col, 0.005, 0.018, (0, 0, -0.009), brass, button, verts=12)
    _box(name + "_CardBox", col, (0.30, 0.17, 0.105), (0.48, -0.72, 1.1025), oak, root, 0.008)
    for index in range(4):
        x = 0.38 + index * 0.067
        _box(f"{name}_CardSlot{index}", col, (0.051, 0.10, 0.003),
             (x, -0.72, 1.157), _dark(), root, 0)
        _box(f"{name}_BlankCard{index}", col, (0.047, 0.005, 0.065),
             (x, -0.72, 1.173), top, root, 0.003, rot=(0, 0.10 * (index - 1), 0))
    cup = _ep_mug(col, name + "_PenMug", parent=root,
                  loc=(-0.65, 0.12, 0.8125), color=(0.12, 0.36, 0.41))
    for child in cup.children_recursive:
        if child.type == "MESH":
            _tag(child)
        elif child.type == "CURVE":
            _tag(child)  # EP02 mug handle is a physical bevelled curve.
    for index, rgb in enumerate(((0.12, 0.25, 0.64), (0.70, 0.10, 0.06),
                                  (0.10, 0.36, 0.20), (0.10, 0.11, 0.12))):
        x = -0.732 + index * 0.014
        _rod(f"{name}_Pen{index}", col, (x, 0.12, 0.775),
             (x + (index - 1.5) * 0.009, 0.13, 0.96 + index * 0.009),
             0.004, _paint(f"Pen{index}", rgb), root, 8)
    root["top_z"] = 1.05
    root["desk_z"] = 0.76
    return root


def fire_panel(col, name, loc=(0, 0, 0), rot_z=0, **opts):
    """.60 W x .15 D x .80 H red box; left-edge door, right cable Port.

    Animate DoorHinge.rotation_euler.z (negative opens toward -Y). Each copy
    owns exactly one LEDGreen and LEDRed material; animate their Blink values.
    """
    root = _root(col, name, loc, rot_z)
    red = _paint("AlarmRed", (0.67, 0.035, 0.018), 0.37, 0.20)
    inner = _paint("PanelInterior", (0.22, 0.025, 0.015), 0.50, 0.25)
    _box(name + "_Back", col, (0.60, 0.024, 0.80), (0, 0.063, 0.40), red, root, 0.006)
    for index, side in enumerate((-1, 1)):
        _box(f"{name}_Side{index}", col, (0.026, 0.126, 0.80),
             (side * 0.287, -0.012, 0.40), red, root, 0.005)
        _box(f"{name}_Cap{index}", col, (0.548, 0.126, 0.026),
             (0, -0.012, 0.013 if side < 0 else 0.787), red, root, 0.005)
    _box(name + "_CircuitTray", col, (0.44, 0.022, 0.59), (0, 0.035, 0.40), inner, root)
    for index in range(3):
        _box(f"{name}_Relay{index}", col, (0.10, 0.045, 0.15),
             (-0.14 + index * 0.14, -0.004, 0.45), _dark(), root, 0.004)
    hinge = _root(col, name + "_DoorHinge", (-0.294, -0.084, 0.40), parent=root)
    _box(name + "_Door", col, (0.588, 0.024, 0.788), (0.294, 0, 0), red, hinge)
    _box(name + "_LEDInset", col, (0.43, 0.009, 0.235),
         (0.294, -0.0165, 0.145), _dark(), hinge, 0.005)
    green = _switch_material(name + "_LEDGreen", (0.055, 0.90, 0.16), default=1)
    red_led = _switch_material(name + "_LEDRed", (1.0, 0.018, 0.006), default=0)
    for row in range(3):
        for column in range(5):
            material = red_led if column == 4 else green
            _cyl(f"{name}_LED{row}_{column}", col, 0.013, 0.006,
                 (0.14 + column * 0.077, -0.024, 0.218 - row * 0.071), material,
                 hinge, axis="Y", verts=12, noclip=True)
    for index in range(3):
        x = 0.17 + index * 0.12
        _box(f"{name}_SwitchMount{index}", col, (0.065, 0.012, 0.10),
             (x, -0.019, -0.14), _dark(), hinge, 0.004)
        lever = _root(col, f"{name}_Switch{index}", (x, -0.031, -0.14), parent=hinge)
        lever.rotation_euler.x = 0.25 if index != 1 else -0.25
        _box(f"{name}_SwitchLever{index}", col, (0.027, 0.027, 0.053),
             (0, -0.008, 0.018), _steel(), lever, 0.004)
    _cyl(name + "_DoorLock", col, 0.018, 0.008, (0.535, -0.018, -0.30),
         _steel(), hinge, axis="Y", verts=12)
    _cyl(name + "_PortCollar", col, 0.033, 0.028, (0.313, 0.013, 0.21),
         _dark(), root, axis="X", verts=16)
    _cyl(name + "_PortSocket", col, 0.021, 0.003, (0.329, 0.013, 0.21),
         _steel(), root, axis="X", verts=12)
    port = _root(col, name + "_Port", (0.332, 0.013, 0.21), parent=root)
    root["port"] = port.name
    root["door_hinge"] = hinge.name
    return root


def _laptop_screen(name):
    existing = bpy.data.materials.get(name + "_Screen")
    if existing:
        return existing
    material = bpy.data.materials.new(name + "_Screen")
    material.use_nodes = True
    material.diffuse_color = (0.025, 0.50, 0.075, 1)
    nt = material.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    coords = nt.nodes.new("ShaderNodeTexCoord")
    separate = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coords.outputs["UV"], separate.inputs[0])
    x, y = separate.outputs["X"], separate.outputs["Y"]
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.bands_direction = "Y"
    wave.inputs["Scale"].default_value = 5.5
    nt.links.new(coords.outputs["UV"], wave.inputs["Vector"])
    rows = _math(nt, "FLOOR", _math(nt, "MULTIPLY", y, 14))
    row_coords = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(rows, row_coords.inputs["Y"])
    row_noise = nt.nodes.new("ShaderNodeTexNoise")
    row_noise.inputs["Scale"].default_value = 3
    row_noise.inputs["Detail"].default_value = 0
    nt.links.new(row_coords.outputs[0], row_noise.inputs["Vector"])
    length = _math(nt, "ADD", _math(nt, "MULTIPLY", row_noise.outputs["Fac"], 0.58), 0.26)
    calm = _math(nt, "GREATER_THAN", wave.outputs["Fac"], 0.86)
    for mask in (_math(nt, "LESS_THAN", x, length), _math(nt, "GREATER_THAN", x, 0.075),
                 _math(nt, "GREATER_THAN", y, 0.07), _math(nt, "LESS_THAN", y, 0.93)):
        calm = _math(nt, "MULTIPLY", calm, mask)
    pixels = nt.nodes.new("ShaderNodeCombineXYZ")
    for axis, source, cells in (("X", x, 24), ("Y", y, 16)):
        nt.links.new(_math(nt, "DIVIDE", _math(nt, "FLOOR",
                     _math(nt, "MULTIPLY", source, cells)), cells), pixels.inputs[axis])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = 33
    noise.inputs["Detail"].default_value = 0
    nt.links.new(pixels.outputs[0], noise.inputs["Vector"])
    time = nt.nodes.new("ShaderNodeValue")
    time.name = "Time"
    time.outputs[0].driver_add("default_value").driver.expression = "frame / 8.0"
    nt.links.new(time.outputs[0], noise.inputs["W"])
    puddle_height = _math(nt, "ADD", 0.19, _math(nt, "MULTIPLY", noise.outputs["Fac"], 0.40))
    puddle = _math(nt, "MULTIPLY", _math(nt, "LESS_THAN", y, puddle_height),
                    _math(nt, "GREATER_THAN", noise.outputs["Fac"], 0.38))
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.name = "CodeToPixelPuddle"
    nt.links.new(_control(nt, "Melt", 0), mix.inputs[0])
    nt.links.new(calm, mix.inputs[1])
    nt.links.new(puddle, mix.inputs[2])
    colors = nt.nodes.new("ShaderNodeMixRGB")
    colors.inputs[1].default_value = (0.001, 0.008, 0.002, 1)
    colors.inputs[2].default_value = (0.035, 0.80, 0.11, 1)
    nt.links.new(mix.outputs[0], colors.inputs[0])
    emission = nt.nodes.new("ShaderNodeEmission")
    emission.inputs["Strength"].default_value = 2.2
    nt.links.new(colors.outputs[0], emission.inputs["Color"])
    nt.links.new(emission.outputs[0], out.inputs["Surface"])
    return material


def laptop(col, name, parent=None, loc=(0, 0, 0), rot_z=0, **opts):
    """.36 W x ~.31 D x .27 H open laptop; origin at base bottom centre.

    Lid pivots at the rear edge. Its X angle is -12 degrees when open;
    +pi/2 closes it onto the base. Screen.nodes['Melt'] pools the green code
    into coarse glitch pixels; swap to melted_laptop for the slumped geometry.
    """
    root = _root(col, name, loc, rot_z, parent)
    shell = _paint("LaptopShell", (0.14, 0.19, 0.22), 0.31, 0.55)
    _box(name + "_Base", col, (0.36, 0.26, 0.025), (0, 0, 0.0125), shell, root, 0.006)
    _box(name + "_KeyboardWell", col, (0.312, 0.122, 0.003),
         (0, 0.026, 0.0265), _dark(), root, 0.003)
    keymat = _paint("LaptopKeys", (0.27, 0.32, 0.34), 0.52)
    for row in range(4):
        for key in range(10):
            _box(f"{name}_Key{row}_{key}", col, (0.024, 0.019, 0.004),
                 (-0.135 + key * 0.030, -0.016 + row * 0.027, 0.029), keymat, root, 0.002)
    _box(name + "_Trackpad", col, (0.095, 0.052, 0.002),
         (0, -0.084, 0.0265), keymat, root, 0.004)
    _rod(name + "_HingeBar", col, (-0.15, 0.12, 0.033), (0.15, 0.12, 0.033),
         0.008, _steel(), root)
    lid = _root(col, name + "_Lid", (0, 0.12, 0.040), parent=root)
    lid.rotation_euler.x = math.radians(-12)
    _box(name + "_LidShell", col, (0.36, 0.012, 0.23), (0, 0, 0.115), shell, lid, 0.005)
    _box(name + "_ScreenBacking", col, (0.328, 0.003, 0.198),
         (0, -0.0075, 0.116), _dark(), lid, 0.003)
    _face(col, name + "_ScreenFace", 0.312, 0.181, (0, -0.0095, 0.118),
          _laptop_screen(name), lid)
    _box(name + "_Socket", col, (0.003, 0.027, 0.009),
         (-0.1815, 0.065, 0.013), _dark(), root, 0)
    _root(col, name + "_Port", (-0.184, 0.065, 0.013), parent=root)
    root["screen_material"] = name + "_Screen"
    root["lid"] = lid.name
    return root


def cable(col, name, a, b, sag=0.15):
    """24 mm black mesh cable; endpoints are world-space, sag is metres in -Z.

    Returns a bottom-centred empty. Endpoints remain exact at any sag.
    """
    a, b = Vector(a), Vector(b)
    sag = max(0.0, float(sag))
    if (b - a).length < 1e-6:
        raise ValueError("A cable needs two distinct endpoints")
    points = [a.lerp(b, i / 32) - Vector((0, 0, 4 * sag * (i / 32) * (1 - i / 32)))
              for i in range(33)]
    origin = Vector(((a.x + b.x) / 2, (a.y + b.y) / 2, min(p.z for p in points) - 0.012))
    root = _root(col, name, origin)
    _tube(name + "_Cable", col, [p - origin for p in points], 0.012,
          _paint("CableRubber", (0.009, 0.012, 0.015), 0.68), root)
    root["a"] = tuple(a)
    root["b"] = tuple(b)
    root["sag"] = sag
    return root


def melted_laptop(col, name, loc=(0, 0, 0), rot_z=0, **opts):
    """~.70 W x .46 D x .13 H slumped casing in a green pixel-cube puddle."""
    root = _root(col, name, loc, rot_z)
    shell = _paint("LaptopShell", (0.14, 0.19, 0.22), 0.31, 0.55)
    _box(name + "_SlumpedBase", col, (0.35, 0.24, 0.018),
         (0.012, -0.018, 0.026), shell, root, 0.006, rot=(0, 0.035, -0.07))
    _prism(name + "_FoldedLid", col,
           [(-0.17, 0.027), (-0.13, 0.105), (0.06, 0.125), (0.17, 0.055),
            (0.16, 0.035), (0.055, 0.093), (-0.115, 0.076), (-0.15, 0.022)],
           0.035, (0, 0.07, 0), shell, root)
    rr = random.Random(13)
    glows = [emit_mat(f"EP03_PixelGreen{index}", color, strength)
             for index, (color, strength) in enumerate((
                 ((0.015, 0.35, 0.035), 1.2), ((0.035, 0.75, 0.09), 1.7),
                 ((0.15, 0.95, 0.16), 2.2)))]
    for row in range(7):
        for column in range(11):
            if ((column - 5) / 5.5) ** 2 + ((row - 3) / 3.7) ** 2 > 1:
                continue
            h = rr.choice((0.012, 0.025, 0.038, 0.055))
            _box(f"{name}_Pixel{row}_{column}", col, (0.058, 0.058, h),
                 ((column - 5) * 0.061, (row - 3) * 0.061, h / 2),
                 rr.choice(glows), root, 0.001, noclip=True)
    return root


def code_book(col, name, parent=None, loc=(0, 0, 0), rot_z=0, **opts):
    """Open blank binder, ~.54 W x .34 D x .08 H; grip at spine centre.

    Lowest cover is z=-.031 relative to the grip. Coloured tabs, no glyphs.
    """
    root = _root(col, name, loc, rot_z, parent)
    cover = _paint("CodeBinder", (0.11, 0.20, 0.32), 0.48)
    paper = _paint("BinderPaper", (0.94, 0.91, 0.80), 0.88)
    _box(name + "_Spine", col, (0.042, 0.34, 0.055), (0, 0, -0.0035), cover, root, 0.004)
    for index, side in enumerate((-1, 1)):
        _box(f"{name}_Cover{index}", col, (0.23, 0.34, 0.012),
             (side * 0.135, 0, -0.025), cover, root, 0.004)
        _box(f"{name}_Pages{index}", col, (0.212, 0.314, 0.043),
             (side * 0.13, 0, 0.003), paper, root, 0.003)
        for line in range(3):
            _box(f"{name}_PageEdge{index}_{line}", col, (0.211, 0.001, 0.001),
                 (side * 0.13, -0.1577, -0.010 + line * 0.011),
                 _paint("PaperEdges", (0.69, 0.67, 0.58), 0.90), root, 0)
    for index, y in enumerate((-0.12, 0, 0.12)):
        _torus(f"{name}_Ring{index}", col, 0.025, 0.020, 0.003,
               (0, y, 0.024), _steel(), root, rot=(math.pi / 2, 0, 0), major=16, minor=6)
    for index, rgb in enumerate(((0.80, 0.17, 0.09), (0.94, 0.64, 0.10),
                                 (0.15, 0.48, 0.65), (0.27, 0.58, 0.24))):
        _box(f"{name}_Tab{index}", col, (0.032, 0.052, 0.006),
             (0.253, -0.115 + index * 0.075, 0.005 + index * 0.005),
             _paint(f"BinderTab{index}", rgb), root, 0.002)
    root["grip"] = (0.0, 0.0, 0.0)
    root["bottom_z"] = -0.031
    return root


def lobby_chair(col, name, loc=(0, 0, 0), rot_z=0,
                color=(0.11, 0.38, 0.40), **opts):
    """Chunky waiting chair, .78 W x .69 D x .95 H; seat surface .45."""
    root = _root(col, name, loc, rot_z)
    padding = fabric(name + "_Upholstery", color, "canvas", rough=0.75)
    frame = _paint("ChairFrame", (0.16, 0.21, 0.23), 0.39, 0.55)
    for index, (x, y) in enumerate(((-0.31, -0.27), (0.31, -0.27),
                                   (-0.31, 0.27), (0.31, 0.27))):
        _box(f"{name}_Leg{index}", col, (0.055, 0.055, 0.39),
             (x, y, 0.195), frame, root, 0.008)
        _box(f"{name}_Foot{index}", col, (0.064, 0.064, 0.022),
             (x, y, 0.011), _dark(), root, 0.005)
    _box(name + "_SeatFrame", col, (0.69, 0.66, 0.065), (0, 0, 0.3625), frame, root)
    _box(name + "_Seat", col, (0.66, 0.64, 0.10), (0, -0.025, 0.40), padding, root, 0.025)
    _box(name + "_BackFrame", col, (0.70, 0.085, 0.55), (0, 0.295, 0.675), frame, root)
    _box(name + "_BackPad", col, (0.64, 0.105, 0.43), (0, 0.235, 0.72), padding, root, 0.025)
    for index, side in enumerate((-1, 1)):
        _box(f"{name}_ArmPost{index}", col, (0.045, 0.055, 0.24),
             (side * 0.36, -0.15, 0.49), frame, root, 0.008)
        _box(f"{name}_Arm{index}", col, (0.06, 0.59, 0.065),
             (side * 0.36, -0.015, 0.6225), frame, root, 0.012)
    root["seat_z"] = 0.45
    return root


def potted_plant(col, name, loc=(0, 0, 0), rot_z=0, **opts):
    """~.85 W/D x 1.35 H angular leafy plant; .40 diameter terracotta pot."""
    root = _root(col, name, loc, rot_z)
    pot = _paint("Terracotta", (0.64, 0.28, 0.13), 0.65)
    _lathe(name + "_Pot", col,
           [(0, 0), (0.145, 0), (0.19, 0.32), (0.20, 0.32), (0.20, 0.36),
            (0.174, 0.36), (0.168, 0.325), (0.13, 0.035), (0, 0.035)],
           (0, 0, 0), pot, root, segments=16)
    _cyl(name + "_Soil", col, 0.17, 0.016, (0, 0, 0.326),
         _paint("PotSoil", (0.10, 0.066, 0.028), 1), root, verts=16)
    stem = _paint("PlantStem", (0.12, 0.24, 0.065), 0.72)
    greens = [_paint("PlantLeaf" + str(index), rgb, 0.61)
              for index, rgb in enumerate(((0.12, 0.34, 0.09), (0.20, 0.48, 0.13),
                                            (0.30, 0.55, 0.15)))]
    for index in range(9):
        angle = math.tau * index / 9
        tip = Vector((0.20 * math.cos(angle), 0.20 * math.sin(angle),
                      0.84 + 0.11 * (index % 4)))
        _rod(f"{name}_Stem{index}", col, (0, 0, 0.33), tip, 0.011, stem, root, 8)
        for level in range(2):
            start = Vector((0, 0, 0.33)).lerp(tip, 0.90 if level == 0 else 0.60)
            direction = Vector((math.cos(angle), math.sin(angle), 0.65 if level else 1.1)).normalized()
            leaf = _mesh(f"{name}_Leaf{index}_{level}", col,
                         [(0, 0, 0), (-0.092, 0, 0.15), (0, -0.018, 0.18),
                          (0.092, 0, 0.15), (0, 0, 0.35), (0, 0.014, 0.18)],
                         [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3),
                          (0, 5, 1), (0, 3, 5), (1, 5, 4), (3, 4, 5)],
                         greens[(index + level) % 3], root, start)
            leaf.rotation_mode = "QUATERNION"
            leaf.rotation_quaternion = direction.to_track_quat("Z", "Y")
    return root


def mailboxes(col, name, loc=(0, 0, 0), rot_z=0, **opts):
    """Blank 4 x 4 metal cubbies, 1.60 W x .22 D x 1.20 H.

    Each door is under its own left-edge DoorHinge<row>_<column> empty.
    Negative Z angles open out; all labels and number plates are omitted.
    """
    root = _root(col, name, loc, rot_z)
    paint = _paint("MailboxPaint", (0.39, 0.48, 0.50), 0.38, 0.55)
    w, d, h, thick = 1.60, 0.22, 1.20, 0.025
    cw, ch = (w - thick) / 4, (h - thick) / 4
    _box(name + "_Back", col, (w, 0.022, h), (0, 0.099, h / 2), _dark(), root, 0.004)
    for index in range(5):
        _box(f"{name}_DividerV{index}", col, (thick, d, h),
             (-w / 2 + thick / 2 + index * cw, 0, h / 2), paint, root, 0.003)
        _box(f"{name}_DividerH{index}", col, (w, d, thick),
             (0, 0, thick / 2 + index * ch), paint, root, 0.003)
    for row in range(4):
        for column in range(4):
            x = -w / 2 + thick + column * cw + 0.003
            z = thick + row * ch + 0.003
            dw, dh = cw - thick - 0.006, ch - thick - 0.006
            hinge = _root(col, f"{name}_DoorHinge{row}_{column}",
                          (x, -0.114, z), parent=root)
            _box(f"{name}_Door{row}_{column}", col, (dw, 0.018, dh),
                 (dw / 2, 0, dh / 2), paint, hinge, 0.005)
            _box(f"{name}_Slot{row}_{column}", col, (dw * 0.61, 0.003, 0.013),
                 (dw / 2, -0.0105, dh * 0.74), _dark(), hinge, 0.001)
            _cyl(f"{name}_Lock{row}_{column}", col, 0.013, 0.006,
                 (dw * 0.79, -0.014, dh * 0.34), _steel(), hinge, axis="Y", verts=12)
    return root


def stair_flight(col, name, loc=(0, 0, 0), rot_z=0, steps=10,
                 rise=0.18, run=0.3, width=1.8, **opts):
    """Concrete stairs ascend +Y. Default 1.94 W x 4.60 D x 2.78 H.

    Clear tread width 1.80, top landing 1.80 high and 1.60 deep. Root is at
    footprint centre, with the first riser at y=-(steps*run+landing_depth)/2.
    Reserve 4 m set height; no ceiling or crossbar obstructs the stair path.
    """
    steps = int(steps)
    rise, run, width = float(rise), float(run), float(width)
    landing_depth = float(opts.get("landing_depth", 1.6))
    if steps < 1 or rise <= 0 or run <= 0 or width < 1.6 or landing_depth < 1.6:
        raise ValueError("Stairs need positive steps/rise/run and >=1.6 m clear width/landing")
    root = _root(col, name, loc, rot_z)
    concrete = concrete_material()
    depth = steps * run + landing_depth
    front = -depth / 2
    height = steps * rise
    for index in range(steps):
        z = (index + 1) * rise
        y = front + (index + 0.5) * run
        _box(f"{name}_Step{index:02d}", col, (width, run, z),
             (0, y, z / 2), concrete, root, 0.005)
        # A narrow contrasting concrete nosing sits flush, never above a tread.
        _box(f"{name}_Nosing{index:02d}", col, (width - 0.025, 0.035, 0.012),
             (0, front + index * run + 0.018, z - 0.006),
             _paint("StepNosing", (0.40, 0.43, 0.42), 0.82), root, 0.002)
    _box(name + "_Landing", col, (width, landing_depth, height),
         (0, front + steps * run + landing_depth / 2, height / 2), concrete, root, 0.005)
    rail_x = width / 2 + 0.058
    rail_h = 0.94
    post_steps = sorted(set([0, steps - 1] + list(range(3, steps, 3))))
    for index in post_steps:
        y, z = front + (index + 0.5) * run, (index + 1) * rise
        _box(f"{name}_PostFoot{index}", col, (0.14, 0.095, 0.035),
             (width / 2 + 0.02, y, z - 0.0175), _steel(), root, 0.004)
        _rod(f"{name}_Post{index}", col, (rail_x, y, z - 0.015),
             (rail_x, y, z + rail_h), 0.022, _steel(), root)
    a = (rail_x, front + run / 2, rise + rail_h)
    b = (rail_x, front + (steps - 0.5) * run, height + rail_h)
    if steps > 1:
        _rod(name + "_SlopingRail", col, a, b, 0.032, _steel(), root)
        _rod(name + "_LowerRail", col, (a[0], a[1], a[2] - 0.36),
             (b[0], b[1], b[2] - 0.36), 0.015, _steel(), root)
    end_y = depth / 2 - 0.05
    _rod(name + "_LandingRail", col, b, (rail_x, end_y, height + rail_h), 0.032, _steel(), root)
    for index, y in enumerate((front + steps * run + 0.30, end_y)):
        _box(f"{name}_LandingFoot{index}", col, (0.14, 0.095, 0.035),
             (width / 2 + 0.02, y, height - 0.0175), _steel(), root, 0.004)
        _rod(f"{name}_LandingPost{index}", col, (rail_x, y, height - 0.015),
             (rail_x, y, height + rail_h), 0.022, _steel(), root)
    root["top_z"] = height
    root["clear_width"] = width
    root["landing_depth"] = landing_depth
    root["set_clearance"] = 4.0
    return root


def fire_door(col, name, loc=(0, 0, 0), rot_z=0, width=1.6, **opts):
    """1.60 x 2.20 clear opening; default frame 1.76 W x .18 D x 2.28 H.

    DoorHinge is at the slab's left edge. Rotate negative Z to swing toward
    -Y. The wired-glass window is a real opening in the slab, not a decal.
    """
    width = float(width)
    if width < 1.6:
        raise ValueError("Fire-door clear width must be >= 1.6 m for this cast")
    root = _root(col, name, loc, rot_z)
    frame = _paint("DoorFrame", (0.25, 0.29, 0.30), 0.37, 0.65)
    paint = _paint("FireDoorPaint", (0.39, 0.20, 0.18), 0.46, 0.35)
    height = 2.20
    for index, side in enumerate((-1, 1)):
        _box(f"{name}_Jamb{index}", col, (0.08, 0.18, height),
             (side * (width / 2 + 0.04), 0, height / 2), frame, root, 0.006)
    _box(name + "_Header", col, (width + 0.16, 0.18, 0.08),
         (0, 0, height + 0.04), frame, root, 0.006)
    hinge = _root(col, name + "_DoorHinge", (-width / 2 + 0.006, -0.020, 0), parent=root)
    sw, bottom, top = width - 0.012, 0.014, height - 0.010
    wx, ww, wz0, wz1 = sw / 2, 0.42, 1.35, 1.85
    _box(name + "_SlabLower", col, (sw, 0.062, wz0 - bottom),
         (sw / 2, 0, (wz0 + bottom) / 2), paint, hinge, 0.006)
    _box(name + "_SlabUpper", col, (sw, 0.062, top - wz1),
         (sw / 2, 0, (wz1 + top) / 2), paint, hinge, 0.006)
    stile = (sw - ww) / 2
    for index, x in enumerate((stile / 2, sw - stile / 2)):
        _box(f"{name}_WindowStile{index}", col, (stile, 0.062, wz1 - wz0),
             (x, 0, (wz0 + wz1) / 2), paint, hinge, 0.004)
    glass = _paint("WiredGlass", (0.39, 0.65, 0.72), 0.23, 0.08)
    _box(name + "_Glass", col, (ww - 0.01, 0.022, wz1 - wz0 - 0.01),
         (wx, 0, (wz0 + wz1) / 2), glass, hinge, 0.002)
    grid = _paint("GlassWire", (0.085, 0.14, 0.16), 0.68, 0.35)
    for index in range(6):
        _box(f"{name}_GlassWireV{index}", col, (0.004, 0.002, 0.478),
             (wx - 0.17 + index * 0.068, -0.0125, 1.60), grid, hinge, 0)
    for index in range(7):
        _box(f"{name}_GlassWireH{index}", col, (0.398, 0.002, 0.004),
             (wx, -0.0125, 1.39 + index * 0.070), grid, hinge, 0)
    for index, side in enumerate((-1, 1)):
        _box(f"{name}_WindowTrimV{index}", col, (0.026, 0.018, 0.55),
             (wx + side * (ww / 2 + 0.007), -0.037, 1.60), frame, hinge, 0.003)
        _box(f"{name}_WindowTrimH{index}", col, (ww + 0.04, 0.018, 0.026),
             (wx, -0.037, 1.60 + side * 0.257), frame, hinge, 0.003)
    for index, x in enumerate((0.17, sw - 0.17)):
        _box(f"{name}_PushMount{index}", col, (0.11, 0.07, 0.15),
             (x, -0.065, 1.04), frame, hinge, 0.008)
    bar = _root(col, name + "_PushBar", (sw / 2, -0.125, 1.04), parent=hinge)
    _box(name + "_PushBarSlab", col, (sw - 0.23, 0.058, 0.073),
         (0, 0, 0), _steel(), bar, 0.012)
    _box(name + "_KickPlate", col, (sw - 0.13, 0.006, 0.25),
         (sw / 2, -0.035, 0.20), _steel(), hinge, 0.004)
    for index, z in enumerate((0.23, 1.08, 1.96)):
        _cyl(f"{name}_HingeKnuckle{index}", col, 0.019, 0.105,
             (-width / 2 + 0.006, -0.020, z), _steel(), root, verts=12)
    root["door_hinge"] = hinge.name
    root["clear_width"] = width
    root["clear_height"] = height
    return root


def strobe_light(col, name, loc=(0, 0, 0), rot_z=0, **opts):
    """.24 W x .16 D x .28 H wall strobe. Shared StrobeLens/Flash 0..1.

    Flash=0 is a shaded unlit white lens; Flash=1 is white-red emission 45.
    All copies intentionally share the exact-name material, synchronizing FX.
    """
    root = _root(col, name, loc, rot_z)
    _box(name + "_Housing", col, (0.24, 0.10, 0.28), (0, 0, 0.14),
         _paint("AlarmRed", (0.67, 0.035, 0.018), 0.37, 0.20), root)
    _box(name + "_Gasket", col, (0.193, 0.019, 0.20),
         (0, -0.0595, 0.155), _dark(), root, 0.008)
    material = _switch_material("StrobeLens", (1.0, 0.76, 0.67), "Flash", 45, 0,
                                off=(0.64, 0.66, 0.65))
    _box(name + "_Lens", col, (0.172, 0.055, 0.174), (0, -0.078, 0.155),
         material, root, 0.012, noclip=True)
    for index in range(4):
        _box(f"{name}_LensRib{index}", col, (0.157, 0.004, 0.004),
             (0, -0.107, 0.102 + index * 0.036), material, root, 0.001, noclip=True)
    root["lens_material"] = "StrobeLens"
    return root


def hand_extinguisher(col, name, parent=None, loc=(0, 0, 0), rot_z=0, **opts):
    """~.31 W x .22 D x .62 H can; grip origin (0,0,0), bottom z=-.55.

    Same assembly used by wall_extinguisher. LeverHinge rotates on Y. Lift
    the wall version by reparenting Can with its matrix_world preserved.
    """
    root = _root(col, name, loc, rot_z, parent)
    red = _paint("ExtinguisherRed", (0.76, 0.035, 0.018), 0.32, 0.24)
    _lathe(name + "_Tank", col,
           [(0, -0.55), (0.066, -0.55), (0.085, -0.53), (0.089, -0.49),
            (0.089, -0.18), (0.075, -0.135), (0.035, -0.11), (0, -0.11)],
           (-0.025, 0, 0), red, root, segments=20)
    _cyl(name + "_BaseBoot", col, 0.09, 0.028, (-0.025, 0, -0.534),
         _dark(), root, verts=20)
    _cyl(name + "_BlankBand", col, 0.0905, 0.065, (-0.025, 0, -0.33),
         _paint("ExtinguisherBand", (0.91, 0.86, 0.67), 0.55), root, verts=20)
    _box(name + "_Valve", col, (0.068, 0.055, 0.068),
         (-0.025, 0, -0.089), _steel(), root, 0.007)
    _box(name + "_HandleNeck", col, (0.032, 0.048, 0.050),
         (-0.070, 0, -0.035), _dark(), root, 0.005)
    _box(name + "_Grip", col, (0.16, 0.045, 0.026),
         (0, 0, 0), _dark(), root, 0.006)
    lever = _root(col, name + "_LeverHinge", (-0.085, 0, 0.025), parent=root)
    lever.rotation_euler.y = -0.09
    _cyl(name + "_LeverPin", col, 0.014, 0.058, (0, 0, 0),
         _steel(), lever, axis="Y", verts=12)
    _box(name + "_Lever", col, (0.18, 0.042, 0.015),
         (0.080, 0, 0), red, lever, 0.004)
    _cyl(name + "_GaugeRim", col, 0.027, 0.020, (-0.035, -0.043, -0.084),
         _steel(), root, axis="Y", verts=16)
    _cyl(name + "_GaugeFace", col, 0.022, 0.002, (-0.035, -0.054, -0.084),
         _paint("GaugeIvory", (0.87, 0.87, 0.71), 0.47), root, axis="Y", verts=16)
    _box(name + "_GaugeNeedle", col, (0.003, 0.002, 0.027),
         (-0.035, -0.056, -0.081), _dark(), root, 0, rot=(0, -0.55, 0))
    _tube(name + "_Hose", col,
          [(0.013, 0.01, -0.082), (0.105, 0.012, -0.090),
           (0.15, 0.015, -0.16), (0.15, 0, -0.28),
           (0.12, -0.025, -0.40), (0.115, -0.065, -0.46)],
          0.012, _paint("CableRubber", (0.009, 0.012, 0.015), 0.68), root)
    _rod(name + "_Nozzle", col, (0.115, -0.055, -0.438), (0.115, -0.10, -0.49),
         0.022, _dark(), root, 12)
    _torus(name + "_SafetyRing", col, 0.018, 0.018, 0.003,
           (-0.075, -0.045, -0.038), _steel(), root, rot=(math.pi / 2, 0, 0),
           major=16, minor=6)
    root["grip"] = (0.0, 0.0, 0.0)
    root["bottom_z"] = -0.55
    return root


def wall_extinguisher(col, name, loc=(0, 0, 0), rot_z=0, **opts):
    """Wall assembly ~.33 W x .25 D x .72 H; detachable Can grip at .64.

    Bracket remains a root child; all portable parts are below <name>_Can.
    Bottom-centred mount origin: raise root.loc.z to choose the wall height.
    """
    root = _root(col, name, loc, rot_z)
    bracket = _paint("ExtinguisherBracket", (0.16, 0.19, 0.20), 0.42, 0.70)
    _box(name + "_BracketBack", col, (0.12, 0.028, 0.64),
         (-0.025, 0.10, 0.32), bracket, root, 0.006)
    _box(name + "_BracketFoot", col, (0.20, 0.21, 0.035),
         (-0.025, 0.006, 0.0725), bracket, root, 0.006)
    for index, z in enumerate((0.21, 0.44)):
        _tube(f"{name}_BracketCradle{index}", col,
              [(-0.125, -0.040, z), (-0.128, 0.045, z), (-0.10, 0.079, z),
               (0.05, 0.079, z), (0.078, 0.045, z), (0.075, -0.040, z)],
              0.009, bracket, root)
    can = hand_extinguisher(col, name + "_Can", parent=root, loc=(0, -0.025, 0.64))
    root["can"] = can.name
    root["grip_z"] = 0.64
    return root


def _translucent(name, rgb, alpha, rough=0.85):
    existing = bpy.data.materials.get(name)
    if existing:
        return existing
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    material.surface_render_method = "DITHERED"
    material.diffuse_color = (*rgb, alpha)
    bsdf = material.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Alpha"].default_value = alpha
    return material


def poster_with_tape(col, name, loc=(0, 0, 0), rot_z=0, **opts):
    """.60 W x .84 H blank abstract-art poster; corner tape ~.68 W overall."""
    root = _root(col, name, loc, rot_z)
    _box(name + "_Paper", col, (0.60, 0.004, 0.84), (0, 0, 0.42),
         _paint("PosterPaper", (0.92, 0.88, 0.72), 0.93), root, 0)
    _box(name + "_ArtBlock", col, (0.29, 0.001, 0.43), (-0.075, -0.003, 0.39),
         _paint("PosterTeal", (0.10, 0.39, 0.43), 0.85), root, 0)
    _cyl(name + "_ArtDisc", col, 0.115, 0.0015, (0.10, -0.0045, 0.59),
         _paint("PosterOchre", (0.93, 0.49, 0.10), 0.83), root, axis="Y", verts=16)
    _box(name + "_ArtStripe", col, (0.39, 0.001, 0.055), (0.015, -0.0058, 0.23),
         _paint("PosterCoral", (0.68, 0.17, 0.10), 0.83), root, 0, rot=(0, 0.13, 0))
    tape = _translucent("EP03_ScotchTape", (0.91, 0.85, 0.62), 0.48, 0.35)
    for index, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        _box(f"{name}_Tape{index}", col, (0.14, 0.002, 0.044),
             (sx * 0.27, -0.007, 0.42 + sz * 0.36), tape, root, 0,
             rot=(0, sx * sz * 0.62, 0))
    return root


def _fire_materials():
    # Principled + emission retains lit bevels and dark-red brick faces under
    # Standard view; only the eyes are deliberately bright enough to go white.
    return [mat("EP03_Fire" + label, rgb, rough=0.42, emission=rgb, strength=heat)
            for label, rgb, heat in (
                ("DeepRed", (0.45, 0.008, 0.003), 0.48),
                ("Red", (0.82, 0.035, 0.003), 0.75),
                ("Orange", (1.0, 0.16, 0.008), 1.15),
                ("Yellow", (1.0, 0.53, 0.035), 1.85))]


def fire_elemental(col, name, loc=(0, 0, 0), scale=1.0, rot_z=0, **opts):
    """~2.20 W x 1.35 D x 3.00 H at scale 1; tapered flame pillar, no legs.

    Return root, torso, head, jaw, armR, armL and a list of loose flames.
    All are pivot objects except the loose flame meshes. ArmR is anatomical
    right (-X). Jaw opens on X; shoulders rotate on X/Y/Z. Three point lights
    follow the boss; root['light_energy'] drives their wattage together.
    """
    scale = float(scale)
    if scale <= 0:
        raise ValueError("Fire Elemental scale must be positive")
    root = _root(col, name, loc, rot_z)
    root.scale = (scale, scale, scale)
    heat = _fire_materials()
    dark = _paint("FireMouth", (0.040, 0.006, 0.004), 0.82)
    eye = emit_mat("EP03_WhiteHotEyes", (1.0, 0.84, 0.48), 7)
    rr = random.Random(opts.get("seed", 17))

    # Each tier is a connected, increasingly wide column, with visible seams.
    for tier, width in enumerate((0.32, 0.44, 0.59, 0.76, 0.94, 1.02)):
        z = tier * 0.19 + 0.10
        h = 0.28 if tier == 5 else 0.20
        columns = 2 if tier < 3 else 3
        for column in range(columns):
            bw = width / columns - 0.012
            x = (column - (columns - 1) / 2) * (width / columns)
            _box(f"{name}_Pillar{tier}_{column}", col, (bw, 0.42 + tier * 0.035, h),
                 (x, 0.015 * (tier % 2), z), heat[(tier + column) % 4], root, 0.009,
                 noclip=True)
    torso = _root(col, name + "_Torso", (0, 0, 1.60), parent=root)
    _box(name + "_TorsoCore", col, (1.04, 0.57, 0.99), (0, 0, 0.075), heat[0], torso,
         0.018, noclip=True)
    for row in range(4):
        width = (1.02, 1.10, 1.14, 1.08)[row]
        for column in range(3):
            bw = width / 3 - 0.016
            x = (column - 1) * width / 3
            material = heat[(row + column + 1) % 4]
            _box(f"{name}_ChestBrick{row}_{column}", col, (bw, 0.125, 0.224),
                 (x, -0.315, -0.30 + row * 0.24), material, torso, 0.012, noclip=True)
            _box(f"{name}_BackBrick{row}_{column}", col, (bw, 0.10, 0.224),
                 (x, 0.305, -0.30 + row * 0.24), heat[(row + column) % 3], torso,
                 0.012, noclip=True)
    _box(name + "_HotHeart", col, (0.21, 0.035, 0.30),
         (0, -0.395, 0.16), heat[3], torso, 0.008, noclip=True)
    arms = {}
    for side, label in ((-1, "R"), (1, "L")):
        arm = _root(col, name + "_Arm" + label, (side * 0.76, 0, 0.45), parent=torso)
        arms[label] = arm
        _box(name + "_Shoulder" + label, col, (0.57, 0.64, 0.29),
             (side * 0.03, 0, -0.05), heat[1], arm, 0.018, noclip=True)
        for row in range(3):
            _box(f"{name}_ArmBrick{label}{row}", col, (0.40, 0.53, 0.25),
                 (side * 0.035, 0, -0.28 - row * 0.245), heat[(row + 2) % 4], arm,
                 0.012, noclip=True)
            _box(f"{name}_ArmHotStrip{label}{row}", col, (0.105, 0.026, 0.18),
                 (side * 0.07, -0.281, -0.28 - row * 0.245), heat[3], arm,
                 0.005, noclip=True)
        _box(name + "_Fist" + label, col, (0.49, 0.59, 0.32),
             (side * 0.045, -0.018, -0.85), heat[1], arm, 0.018, noclip=True)
        for index in range(3):
            _box(f"{name}_Knuckle{label}{index}", col, (0.125, 0.065, 0.19),
                 (-0.14 + index * 0.14, -0.335, -0.82), heat[2 + index % 2], arm,
                 0.009, noclip=True)
    head = _root(col, name + "_Head", (0, 0, 0.75), parent=torso)
    _box(name + "_Neck", col, (0.37, 0.41, 0.22), (0, 0, -0.13), heat[1], head,
         0.012, noclip=True)
    _box(name + "_HeadCore", col, (0.82, 0.58, 0.48), (0, 0, 0.19), heat[2], head,
         0.016, noclip=True)
    for side in (-1, 1):
        _box(f"{name}_Temple{side}", col, (0.14, 0.65, 0.31),
             (side * 0.38, 0.015, 0.20), heat[0], head, 0.009, noclip=True)
        _box(f"{name}_EyeSocket{side}", col, (0.29, 0.045, 0.175),
             (side * 0.205, -0.307, 0.265), dark, head, 0.008)
        _box(f"{name}_Eye{side}", col, (0.205, 0.024, 0.098),
             (side * 0.205, -0.344, 0.263), eye, head, 0.005, noclip=True)
        _box(f"{name}_Brow{side}", col, (0.30, 0.06, 0.068),
             (side * 0.205, -0.342, 0.369), heat[0], head, 0.005,
             rot=(0, -side * 0.16, 0), noclip=True)
    for index, (x, h) in enumerate(((-0.29, 0.16), (0, 0.23), (0.28, 0.18))):
        _box(f"{name}_Crown{index}", col, (0.145, 0.25, h),
             (x, 0.055, 0.42 + h / 2), heat[2 + index % 2], head, 0.008, noclip=True)
    _prism(name + "_JaggedMouth", col,
           [(-0.30, 0.13), (-0.20, 0.10), (-0.12, 0.14), (-0.04, 0.095),
            (0.045, 0.13), (0.13, 0.085), (0.22, 0.13), (0.30, 0.10),
            (0.27, -0.015), (0.17, 0.01), (0.08, -0.02), (-0.02, 0.015),
            (-0.13, -0.02), (-0.25, 0.01)],
           0.024, (0, -0.311, 0), dark, head)
    jaw = _root(col, name + "_Jaw", (0, -0.19, -0.018), parent=head)
    _box(name + "_JawBrick", col, (0.68, 0.29, 0.105),
         (0, -0.055, -0.025), heat[0], jaw, 0.012, noclip=True)
    for index in range(4):
        x = (index - 1.5) * 0.13
        _prism(f"{name}_UpperFang{index}", col,
               [(x - 0.033, 0.118), (x + 0.033, 0.118), (x + 0.009, 0.055)],
               0.016, (0, -0.334, 0), heat[3], head, noclip=True)
    for index in range(3):
        x = (index - 1) * 0.14
        _prism(f"{name}_JawFang{index}", col,
               [(x - 0.032, 0.013), (x, 0.060), (x + 0.032, 0.013)],
               0.018, (0, -0.148, 0), heat[2], jaw, noclip=True)

    flames = []
    for index in range(18):
        angle = math.tau * index / 18 + 0.19
        radius = rr.uniform(0.58, 0.92)
        size = rr.uniform(0.075, 0.14)
        z = rr.uniform(0.18, 2.70)
        ob = _box(f"{name}_LooseFlame{index:02d}", col, (size, size, size * 1.8),
                  (radius * math.cos(angle), radius * 0.72 * math.sin(angle), z),
                  heat[1 + index % 3], root, 0.005,
                  rot=(0, 0, rr.uniform(-0.35, 0.35)), noclip=True)
        ob["phase"] = rr.uniform(0, math.tau)
        flames.append(ob)
    root["light_energy"] = 85.0 * scale * scale
    for index, position in enumerate(((0, -0.10, 1.75), (-0.45, 0.05, 2.35), (0.35, 0, 0.60))):
        data = bpy.data.lights.new(f"{name}_Point{index}", "POINT")
        data.color = (1, 0.22, 0.035)
        data.energy = root["light_energy"]
        data.shadow_soft_size = 0.40 * scale
        driver = data.driver_add("energy").driver
        variable = driver.variables.new()
        variable.name = "energy"
        variable.type = "SINGLE_PROP"
        variable.targets[0].id = root
        variable.targets[0].data_path = '["light_energy"]'
        driver.expression = "energy"
        light = bpy.data.objects.new(f"{name}_Point{index}", data)
        col.objects.link(light)
        light.parent = root
        light.location = position
    root["height"] = 3.0 * scale
    return {"root": root, "torso": torso, "head": head, "jaw": jaw,
            "armR": arms["R"], "armL": arms["L"], "flames": flames}


def fire_particles(col, name, center, count=40, radius=1.2, seed=1):
    """Seeded .025-.075 m ember cubes across a radius disc and 0..1.8 m up.

    Returns independently animatable mesh objects, with no hidden group root.
    Animate their Z/scale to rise and flicker; every ember is noclip.
    """
    radius = float(radius)
    if radius < 0:
        raise ValueError("Ember radius cannot be negative")
    rr = random.Random(seed)
    center = Vector(center)
    heat = _fire_materials()
    result = []
    for index in range(max(0, int(count))):
        angle, distance = rr.uniform(0, math.tau), radius * math.sqrt(rr.random())
        size = rr.uniform(0.025, 0.075)
        position = center + Vector((distance * math.cos(angle), distance * math.sin(angle),
                                    rr.uniform(0, 1.8)))
        ob = _box(f"{name}_Ember{index:03d}", col, (size, size, size), position,
                  heat[1 + index % 3], bevel=0.003,
                  rot=tuple(rr.uniform(-0.6, 0.6) for _ in range(3)), noclip=True)
        ob["phase"] = rr.uniform(0, math.tau)
        result.append(ob)
    return result


def molten_block(col, name, loc=(0, 0, 0), rot_z=0, **opts):
    """One .30 m glowing projectile brick; bottom-centred empty for throwing."""
    root = _root(col, name, loc, rot_z)
    _box(name + "_Brick", col, (0.30, 0.30, 0.30), (0, 0, 0.15),
         _fire_materials()[2], root, 0.014, noclip=True)
    return root


def _foam_material():
    material = bpy.data.materials.get("EP03_ExtinguisherFoam")
    if material:
        return material
    material = _paint("ExtinguisherFoam", (0.91, 0.94, 0.89), 0.96)
    nt = material.node_tree
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 22
    noise.inputs["Detail"].default_value = 2
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.17
    bump.inputs["Distance"].default_value = 0.012
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], nt.nodes.get("Principled BSDF").inputs["Normal"])
    return material


def foam_burst(col, name, center, count=60, seed=1):
    """Seeded .12-.32 m thick white bumpy blobs, ~1.3 m cloud diameter.

    Non-emissive, opaque and noclip. Each mesh origin is its blob centre so
    callers can expand it with object.scale, without running a simulation.
    """
    rr = random.Random(seed)
    center = Vector(center)
    result = []
    material = _foam_material()
    for index in range(max(0, int(count))):
        direction = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-0.6, 1)))
        if direction.length < 1e-6:
            direction = Vector((0, 0, 1))
        offset = direction.normalized() * rr.uniform(0.02, 0.48)
        radius = rr.uniform(0.06, 0.16)
        ob = _sphere(f"{name}_Foam{index:03d}", col, radius, center + offset,
                     material, scale=(rr.uniform(0.8, 1.25), rr.uniform(0.8, 1.2),
                                      rr.uniform(0.8, 1.25)), segs=12, noclip=True)
        phase = rr.uniform(0, math.tau)
        for vertex in ob.data.vertices:
            point = vertex.co / radius
            vertex.co *= 1 + 0.075 * math.sin(4 * point.x + phase) * math.cos(5 * point.z - point.y)
        ob.data.update()
        result.append(ob)
    return result


def smoke_puffs(col, name, center, count=12, seed=1):
    """Seeded .28-.60 m soft grey translucent spheres; ~1.2 W x 1.5 H plume."""
    rr = random.Random(seed)
    center = Vector(center)
    material = _translucent("EP03_SoftSmoke", (0.32, 0.35, 0.36), 0.16, 1)
    result = []
    for index in range(max(0, int(count))):
        radius = rr.uniform(0.14, 0.30)
        position = center + Vector((rr.uniform(-0.32, 0.32), rr.uniform(-0.24, 0.24),
                                    rr.uniform(0, 0.94)))
        ob = _sphere(f"{name}_Smoke{index:03d}", col, radius, position, material,
                     scale=(1.15, 1.0, rr.uniform(0.9, 1.25)), segs=20, noclip=True)
        result.append(ob)
    return result
