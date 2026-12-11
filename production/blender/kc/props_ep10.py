"""The chip, iced latte and articulated Awkwardness Golem."""

import math

import bpy

from . import rig
from .props_ep02 import _lathe
from .props_ep09 import ribbon
from .rig import srgb
from .sets_ep04 import color
from .util import box, coll, cyl, emit_mat, empty, mat, sphere


GRIP = (-.218, -.018, -.546)
CHIP_POSITION = (-.159, -.137, .032)


def chip(actor, col):
    root = empty("Mir confidence chip mount", col, CHIP_POSITION, actor["Head"])
    root.rotation_euler.z = math.radians(-46)
    board = color("Microchip blue ceramic", "274754", rough=.32, metal=.42)
    pins = color("Microchip golden terminals", "BF9773", metal=.62)
    led = emit_mat("Confidence chip LED", srgb("46F4FF"), 2.4)
    box("Confidence chip circuit board", col, (.111, .025, .092), (0, -.005, 0), board, root, bevel=.008)
    box("Confidence chip square LED", col, (.059, .014, .049), (0, -.022, .003), led, root, bevel=.006)
    for side in (-1, 1):
        for i in range(3):
            box("Confidence chip terminal", col, (.019, .012, .007),
                (side * .044, -.018, -.024 + .023 * i), pins, root, bevel=.001)
    outlet = empty("Confidence chip splash contact", col, (0, -.036, .014), root, .03)
    return root, outlet, led


def latte(col, actor):
    root = empty("KC held clear iced latte", col, GRIP, actor["ArmR"])
    plastic = mat("Clear coffee cup PET", srgb("D8EAEB"), rough=.22, alpha=.20)
    rim = mat("Clear coffee rim highlight", srgb("E9D7C5"), rough=.29, alpha=.57)
    milk = color("Iced latte tan", "C38862", rough=.29)
    ice = color("Latte light ice", "F1DCC6", rough=.24)
    _lathe("Latte cup continuous clear wall", col,
           [(0, -.126), (.056, -.126), (.061, -.119), (.083, .126),
            (.078, .126), (.055, -.117), (0, -.117)], (0, 0, 0), plastic, root, 32)
    for name, z, radius in (("Rim", .124, .084), ("Base", -.119, .061)):
        rig.torus("Latte " + name, col, radius, .0035, (0, 0, z), rim, root, seg=32, rseg=5)
    fill = empty("Latte liquid level", col, (0, 0, -.115), root)
    cyl("Latte creamy coffee", col, .056, .200, (0, 0, .101), milk, fill, verts=32, r2=.077, bevel=.002)
    cubes = []
    for i, (x, y, z) in enumerate(((-.030, .015, .203), (.025, .029, .197), (.021, -.023, .194), (-.022, -.022, .192))):
        piece = box(f"Ice cube in cup {i+1}", col, (.039, .037, .036), (x, y, z), ice, fill,
                    bevel=.006, rot=(.12 * i, -.20 + .15 * i, .65 * i))
        cubes.append(piece)
    return root, fill, cubes, milk, ice


def rock_material(name, primary, secondary):
    material = color(name, primary, rough=.95)
    nodes, links = material.node_tree.nodes, material.node_tree.links
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 5.2
    noise.inputs["Detail"].default_value = 1.2
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = .18
    ramp.color_ramp.elements[0].color = (*srgb(primary), 1)
    ramp.color_ramp.elements[1].position = .83
    ramp.color_ramp.elements[1].color = (*srgb(secondary), 1)
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs[0], nodes["Principled BSDF"].inputs["Base Color"])
    return material


def golem():
    col = coll("Char_Golem")
    main = rock_material("Golem granite silver", "514962", "95909B")
    light = rock_material("Golem limestone gray", "665E6D", "ACA39D")
    accent = rock_material("Golem rose granite", "895A74", "CF8B9F")
    deep = color("Golem carved face dark", "302439", rough=.92)
    cream = color("Golem eyes warm opal", "FFDAD1", rough=.65)
    blush = emit_mat("Golem blushing cheeks", srgb("FF78A2"), .98)
    sweat = color("Golem cold sweat", "8EE9F7", rough=.34)
    pink = emit_mat("Golem pink resonance", srgb("FF85C2"), 2.8)
    parts, cores = {}, []
    root = parts["Root"] = empty("Golem_Root", col)
    root.scale = (1.72,) * 3
    torso = parts["Torso"] = empty("Golem_Torso", col, (0, 0, .60), root)
    head = parts["Head"] = empty("Golem_Head", col, (0, -.039, .61), torso)

    def block(part, dimensions, location, material, bevel=.035, angle=(0, 0, 0), body=True):
        suffix = "Mesh" if body else " detail"
        ob = box("Golem_" + part + suffix, col, dimensions, location, material, parts[part], bevel, rot=angle)
        if body:
            ob["audit_body"] = True
            cores.append((ob, dimensions))
        return ob

    block("Torso", (.655, .460, .612), (0, 0, .306), main, .046)
    block("Torso", (.558, .091, .136), (0, -.210, .407), light, .019, (0, -.055, 0), False)
    block("Torso", (.160, .076, .165), (0, -.251, .303), accent, .026, (0, .785, 0), False)
    block("Torso", (.078, .038, .071), (0, -.295, .299), pink, .010, (0, .785, 0), False)
    block("Head", (.567, .405, .482), (0, 0, .245), light, .052)
    block("Head", (.454, .351, .145), (-.038, .048, .449), main, .023, (0, .045, .105), False)
    block("Head", (.114, .270, .184), (.256, .020, .191), accent, .025, (-.10, .0, .08), False)
    for side, x in (("R", -1), ("L", 1)):
        leg, arm = "Leg" + side, "Arm" + side
        parts[leg] = empty(f"Golem_{leg}", col, (x * .172, 0, .60), root)
        parts[arm] = empty(f"Golem_{arm}", col, (x * .484, 0, .582), torso)
        block(leg, (.313, .371, .597), (0, -.008, -.300), main)
        block(leg, (.246, .059, .117), (x * .005, -.186, -.278), accent, .013, (0, -.08 * x, 0), False)
        block(arm, (.333, .359, .610), (x * .004, 0, -.273), light, .048)
        block(arm, (.362, .352, .174), (x * .012, .014, -.029), main, .026, (0, x * .132, 0), False)
        block(arm, (.283, .078, .172), (0, -.168, -.437), accent, .027, (0, x * .138, 0), False)
        sphere("Golem pale eye", col, .069, (x * .101, -.206, .301), cream, head, (1.06, .22, .91), 14)
        sphere("Golem worried pupil", col, .034, (x * .084, -.225, .296), deep, head, (.8, .35, 1.07), 10)
        block("Head", (.100, .025, .025), (x * .117, -.210, .397), deep, .008, (0, x * .34, 0), False)
        sphere("Golem 2D pink cheek", col, .070, (x * .183, -.204, .201), blush, head, (1, .16, .54), 14)
        for offset in (-.023, .016):
            block("Head", (.010, .013, .035), (x * .185 + offset, -.220, .201),
                  accent, .003, (0, .52, 0), False)
    sphere("Golem awkward open mouth", col, .070, (0, -.207, .133), deep, head, (1.13, .19, .65), 14)
    block("Head", (.069, .014, .018), (0, -.223, .154), cream, .005, body=False)
    for number, (x, z, tilt) in enumerate(((-.236, .371, -.37), (.215, .425, .28), (.245, .349, .21))):
        drop = sphere(f"Golem forehead sweat {number}", col, .033, (x, -.218, z), sweat,
                      head, (.65, .27, 1.50), 12)
        drop.rotation_euler.y = tilt
    ribbon(col, "Golem cracked forehead line", head,
           [(-.131, -.206, .449), (-.079, -.218, .420), (-.047, -.216, .432), (-.013, -.211, .398)], .008, deep)
    for ob in root.children_recursive:
        if ob.type == "MESH":
            ob["actor"] = "Golem"
    return rig.Actor("Golem", parts), cores, (main, light, accent, pink)
