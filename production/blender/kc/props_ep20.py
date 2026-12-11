"""EP20 hero props: Nia's iced caramel macchiato, Mir's Polygraph Truth-Wave Emitter, KC's Business Law
textbook, Mr. M's empty mug, Terry's bouquet, the two phones and Mir's loaded nachos."""
import math
from pathlib import Path

import bpy

from .props_ep09 import ribbon, textbook
from .props_ep12 import Carried
from .props_ep14 import mug
from .props_ep19 import bouquet
from .rig import srgb, torus
from .sets_ep04 import color
from .sets_ep06 import label
from .util import box, cyl, emit_mat, empty, plane, sphere

TEX = Path(__file__).resolve().parents[1] / "tex" / "ep20"
FRONT = (math.pi/2, 0, 0)


def screen_material(name, image_name, strength=1.15):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    bsdf = nodes["Principled BSDF"]
    image = nodes.new("ShaderNodeTexImage")
    image.image = bpy.data.images.load(str(TEX/image_name), check_existing=True)
    image.interpolation = "Cubic"
    links.new(image.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(image.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = strength
    bsdf.inputs["Roughness"].default_value = .25
    return material


def phone(col, name, image_name, case_hex):
    """A phone whose screen faces local -Y; the root sits at the grip center."""
    root = empty(name, col, size=.06)
    case = color(name+" case", case_hex, rough=.4)
    bezel = color(name+" black bezel", "111317", rough=.3)
    box(name+" body", col, (.150, .028, .300), (0, 0, 0), case, root, bevel=.02)
    box(name+" bezel", col, (.140, .006, .290), (0, -.014, 0), bezel, root, bevel=.016)
    screen = plane(name+" screen", col, .128, .262, (0, -.0178, 0), screen_material(name+" screen image", image_name), root)
    screen["screen"] = True
    return Carried(root)


def macchiato(col):
    """Clear plastic cup: caramel-streaked iced coffee, milk layer, ice, a dome lid and a green straw."""
    root = empty("Nia's iced caramel macchiato", col, size=.04)
    clear = color("Iced cup clear plastic", "E8F2F6", rough=.08, alpha=.35)
    coffee = color("Iced macchiato espresso", "8A5530", rough=.35)
    milk = color("Iced macchiato milk layer", "EAD9C0", rough=.4)
    caramel = color("Caramel drizzle", "C9852E", rough=.25)
    ice = color("Ice cube", "E9F7FF", rough=.05, alpha=.6)
    straw = color("Café straw green", "2E8A55", rough=.4)
    sleeve = color("Java Junction cup sleeve", "2F6E6C", rough=.7)
    cyl("Macchiato milk", col, .036, .07, (0, 0, .045), milk, root, verts=18, r2=.039)
    cyl("Macchiato espresso", col, .039, .06, (0, 0, .11), coffee, root, verts=18, r2=.042)
    for k in range(5):
        a = k*1.3
        box("Ice cube", col, (.026, .026, .026), (.018*math.cos(a), .018*math.sin(a), .13+.012*(k % 2)), ice, root,
            bevel=.005, rot=(k, k*.7, k*.4))
    for k in range(3):
        torus("Caramel drizzle ring", col, .041, .003, (0, 0, .15-.015*k), caramel, root, seg=18, rseg=4)
    cyl("Clear iced cup", col, .036, .17, (0, 0, .085), clear, root, verts=20, r2=.046)
    cyl("Iced cup sleeve", col, .041, .05, (0, 0, .08), sleeve, root, verts=20, r2=.043)
    sphere("Dome lid", col, 1, (0, 0, .172), clear, root, scale=(.047, .047, .03), segs=14)
    cyl("Green straw", col, .0045, .16, (.008, 0, .21), straw, root, verts=8, rot=(0, .12, 0))
    return Carried(root)


def emitter(col):
    """Mir's Polygraph Truth-Wave Emitter: smoke detector, old D.S. battery, copper wire, foil, red button."""
    root = empty("Mir's Polygraph Truth-Wave Emitter", col, size=.05)
    plastic = color("Smoke detector white plastic", "EEEDE6", rough=.45)
    vent = color("Smoke detector grille grey", "B9B8B0", rough=.5)
    foil = color("Reynolds Wrap crinkled foil", "C9CDD2", rough=.22, metal=.85)
    copper = color("Copper wire", "C26B32", rough=.3, metal=.8)
    battery = color("Old D.S. battery grey", "4A4C52", rough=.45)
    sticker = color("Battery sticker", "D7D3C9", rough=.6)
    red = color("Big red button", "D0201A", rough=.3)
    cyl("Smoke detector body", col, .085, .035, (0, 0, 0), plastic, root, verts=28, bevel=.008)
    cyl("Smoke detector grille", col, .045, .006, (0, 0, .02), vent, root, verts=22)
    for k in range(6):
        box("Grille slot", col, (.07, .004, .002), (0, -.03+k*.012, .024), vent, root, bevel=0)
    for k, (x, y, s) in enumerate(((-.07, -.04, .05), (.065, .05, .045), (-.02, .075, .04), (.06, -.06, .04))):
        box("Reynolds Wrap foil wad", col, (s, s*.8, .02), (x, y, -.008), foil, root, bevel=.008, rot=(k*.4, k*.3, k))
    box("Old D.S. battery", col, (.06, .035, .012), (0, -.055, -.026), battery, root, bevel=.004)
    box("Battery sticker", col, (.04, .022, .002), (0, -.055, -.033), sticker, root, bevel=0)
    for k in range(4):
        torus("Copper wire coil", col, .062+.008*k, .0025, (0, 0, .004+.004*k), copper, root, seg=24, rseg=4,
              rot=(.08*k, -.06*k, 0))
    ribbon(col, "Copper lead to battery", root, [(.05, -.03, .01), (.04, -.06, -.01), (.02, -.06, -.02)], .003, copper)
    cyl("Red button housing", col, .022, .016, (.035, .028, .025), plastic, root, verts=16)
    button = cyl("Big red button cap", col, .017, .014, (.035, .028, .036), red, root, verts=16, bevel=.004)
    return Carried(root), button


def sparks(col, parent):
    """Tiny white-blue crackles that flicker over the emitter while it is live."""
    blue = emit_mat("Emitter crackle blue", srgb("9FE6FF"), 3.0)
    root = empty("Emitter crackles", col, (0, 0, .03), parent, .03)
    for k, pts in enumerate((((-.06, .0, .0), (-.08, .02, .03), (-.07, .0, .06), (-.1, .02, .08)),
                             ((.05, .04, 0), (.07, .07, .03), (.09, .05, .05)),
                             ((.0, -.07, .0), (.02, -.1, .03), (-.01, -.12, .05)))):
        ribbon(col, f"Emitter crackle {k}", root, pts, .0035, blue)
    return root


def smoke(col, parent_loc):
    """A slow column of grey smoke puffs that rises off the burnt emitter."""
    grey = color("Burnt emitter smoke", "5E5E62", rough=1., alpha=.7)
    root = empty("Smoking smoke detector plume", col, parent_loc, size=.05)
    puffs = []
    for k in range(6):
        puffs.append(sphere("Smoke puff", col, 1, (.02*math.sin(k), 0, .06+.16*k), grey, root,
                            scale=(.05+.025*k,)*3, segs=10))
    return root, puffs


def nachos(col):
    root = empty("Mir's plate of loaded nachos", col, size=.05)
    paper = color("Nacho paper plate", "F1EEE6", rough=.8)
    chip = color("Tortilla chip gold", "E0A63C", rough=.6)
    cheese = color("Nacho cheese", "F2B21B", rough=.3)
    jal = color("Jalapeño slice", "3E8E2E", rough=.5)
    salsa = color("Pico de gallo red", "C8351D", rough=.5)
    cream = color("Sour cream", "FAF7EE", rough=.35)
    cyl("Paper plate", col, .15, .012, (0, 0, .006), paper, root, verts=32, bevel=.004)
    torus("Paper plate rim", col, .145, .008, (0, 0, .014), paper, root, seg=32, rseg=5)
    for k in range(22):
        a = k*2.399
        r = .02+.10*((k*37) % 13)/13
        box("Tortilla chip", col, (.055, .045, .004), (r*math.cos(a), r*math.sin(a), .022+.012*(k % 4)), chip, root,
            bevel=.002, rot=(.3*math.sin(k), .3*math.cos(k), a))
    sphere("Cheese pool", col, 1, (0, 0, .05), cheese, root, scale=(.09, .085, .025), segs=14)
    for k in range(7):
        a = k*.9
        cyl("Jalapeño slice", col, .012, .004, (.06*math.cos(a), .06*math.sin(a), .07), jal, root, verts=10)
        sphere("Pico bit", col, .008, (.045*math.cos(a+.4), .045*math.sin(a+.4), .072), salsa, root, segs=6)
    sphere("Sour cream dollop", col, .025, (0, 0, .075), cream, root, segs=10)
    return Carried(root)


def build(col):
    cup = macchiato(col)
    gadget, button = emitter(col)
    law = Carried(textbook(col, "KC's 800-page maroon Business Law textbook"))
    mrm_mug = mug(col)
    flowers = bouquet(col)
    meme_phone = phone(col, "Terry's phone (space meme)", "terry_meme.png", "8E1F25")
    chem_phone = phone(col, "Wayne's phone (chem class photo)", "wayne_chem.png", "2E3E5C")
    plate = nachos(col)
    crackle = sparks(col, gadget.root)
    return dict(cup=cup, emitter=gadget, button=button, law=law, mug=mrm_mug, flowers=flowers,
                terry_phone=meme_phone, wayne_phone=chem_phone, nachos=plate, crackle=crackle)
