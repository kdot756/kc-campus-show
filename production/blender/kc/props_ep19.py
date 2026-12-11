"""EP19 hero props: Mir's plate and curly fries, two phones, Terry's astrophysics book,
football, water bottle, hot sauce, the bouquet and Nia's latte."""
import math
from pathlib import Path

import bpy

from .props_ep12 import Carried
from .props_ep14 import plate as porcelain_plate
from .rig import srgb, torus
from .sets_ep04 import color
from .sets_ep06 import label
from .util import box, cyl, emit_mat, empty, plane, sphere

TEX = Path(__file__).resolve().parents[1] / "tex" / "ep19"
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
    # A plane keeps the full 0-1 UV square, so the whole drawn screen shows upright, facing -Y.
    screen = plane(name+" screen", col, .128, .262, (0, -.0178, 0), screen_material(name+" screen image", image_name), root)
    screen["screen"] = True
    return Carried(root)


def fries_basket(col):
    root = empty("Mir's basket of curly fries", col, size=.07)
    red = color("Fry basket paper red check", "C6302C", rough=.7)
    white = color("Fry basket paper white check", "F4EFE6", rough=.7)
    paper = color("Fry basket grease paper", "EAD9B5", rough=.8)
    gold = color("Seasoned curly fry gold", "D88E33", rough=.6)
    crisp = color("Curly fry crisp edge", "B4672A", rough=.6)
    box("Fry basket floor", col, (.30, .20, .02), (0, 0, .01), red, root, bevel=.008)
    for i, (dx, dy, sx, sy, rx, ry) in enumerate(((0, -.105, .30, .018, -.25, 0), (0, .105, .30, .018, .25, 0),
                                                 (-.155, 0, .018, .20, 0, .25), (.155, 0, .018, .20, 0, -.25))):
        side = box("Fry basket wall", col, (sx, sy, .095), (dx, dy, .055), red if i % 2 == 0 else white, root, bevel=.005,
                   rot=(rx, ry, 0))
        for k in range(4):
            if sx > .1:
                box("Basket check square", col, (.035, .004, .03), (dx-.11+k*.075, dy*1.02, .07 if k % 2 else .04),
                    white if i % 2 == 0 else red, root, bevel=0, rot=(rx, ry, 0))
    box("Grease paper liner", col, (.27, .17, .01), (0, 0, .03), paper, root, bevel=.004, rot=(0, 0, .12))
    for k in range(16):
        a = k*2.399
        r = .03+.085*((k*37) % 11)/11
        torus("Curly fry spiral", col, .028, .0085, (r*math.cos(a)*.9, r*math.sin(a)*.6, .055+.018*(k % 3)),
              gold if k % 4 else crisp, root, rot=(k*.7, k*.4, k*.9), seg=12, rseg=5)
    return Carried(root)


def plate(col):
    p = porcelain_plate(col)
    p.root.name = "Mir's empty fries plate"
    crumbs = color("Fry crumbs and salt", "C98B3A")
    for i, (x, y) in enumerate(((.05, .03), (-.06, .07), (.09, -.05), (-.02, -.08), (.0, .1))):
        sphere("Leftover fry crumb", col, .009+.003*(i % 2), (x, y, .055), crumbs, p.root, segs=6)
    return p


def astro_book(col):
    """Closed for carrying under the arm, open for reading on the way out."""
    navy = color("Astrophysics hardcover midnight", "1B2350", rough=.55)
    gold = color("Astrophysics foil gold", "E7C35F", rough=.3, metal=.45)
    pages = color("Astrophysics paper", "F1E7CF", rough=.8)
    ring = color("Saturn ring pale gold", "F2D58E", rough=.4)
    closed = empty("Terry's astrophysics textbook (closed)", col, size=.06)
    box("Hardcover block", col, (.30, .055, .38), (0, 0, 0), navy, closed, bevel=.008)
    box("Page block", col, (.285, .047, .368), (.008, 0, 0), pages, closed, bevel=.004)
    for y in (-.029, .029):
        label(col, "Cover title", "ADVANCED", (0, y*1.02, .13), .036, gold, closed, rotation=FRONT if y < 0 else (math.pi/2, 0, math.pi))
        label(col, "Cover title 2", "ASTROPHYSICS", (0, y*1.02, .085), .032, gold, closed, rotation=FRONT if y < 0 else (math.pi/2, 0, math.pi))
    sphere("Cover planet", col, .045, (0, -.03, -.05), gold, closed, scale=(1, .1, 1), segs=12)
    torus("Cover planet ring", col, .07, .006, (0, -.031, -.05), ring, closed, rot=(math.pi/2, .35, 0), seg=20, rseg=4)
    opened = empty("Terry's astrophysics textbook (open)", col, size=.06)
    for side in (-1, 1):
        box("Open cover half", col, (.30, .012, .38), (side*.15, 0, 0), navy, opened, bevel=.006, rot=(0, 0, side*.18))
        box("Open page half", col, (.285, .02, .365), (side*.145, -.014, 0), pages, opened, bevel=.004, rot=(0, 0, side*.18))
        for k in range(6):
            box("Printed equation line", col, (.2, .002, .008), (side*.15, -.026, .13-k*.05), navy, opened, bevel=0, rot=(0, 0, side*.18))
    torus("Diagram orbit", col, .05, .003, (.15, -.027, -.12), navy, opened, rot=(math.pi/2, 0, .18), seg=20, rseg=3)
    return Carried(closed), Carried(opened)


def football(col):
    root = empty("Terry's football", col, size=.06)
    leather = color("Football pebbled brown leather", "7A3F22", rough=.6)
    lace = color("Football white laces", "F5F2EA", rough=.5)
    sphere("Football body", col, 1, (0, 0, 0), leather, root, scale=(.085, .085, .145), segs=16)
    box("Football lace spine", col, (.012, .006, .09), (0, -.084, .0), lace, root, bevel=0)
    for k in range(6):
        box("Football lace stitch", col, (.04, .006, .008), (0, -.084, -.04+k*.016), lace, root, bevel=0)
    for z in (-.1, .1):
        torus("Football end stripe", col, .052, .006, (0, 0, z), lace, root, seg=16, rseg=4)
    return Carried(root)


def bottle(col, name, body_hex, cap_hex, label_hex, words, *, glass=True):
    root = empty(name, col, size=.05)
    body = color(name+" body", body_hex, rough=.15 if glass else .45, alpha=.75 if glass else 1.)
    cap = color(name+" cap", cap_hex, rough=.4)
    tag = color(name+" label", label_hex, rough=.6)
    cyl(name+" bottle body", col, .042, .21, (0, 0, .105), body, root, verts=18, bevel=.01)
    cyl(name+" shoulder", col, .042, .04, (0, 0, .23), body, root, verts=18, r2=.018)
    cyl(name+" cap", col, .022, .04, (0, 0, .27), cap, root, verts=12, bevel=.004)
    cyl(name+" label wrap", col, .0435, .07, (0, 0, .11), tag, root, verts=18)
    label(col, name+" label words", words, (0, -.046, .11), .022, color(name+" ink", "FFFFFF"), root, rotation=FRONT)
    return Carried(root)


def hot_sauce(col):
    root = empty("Wayne's hot sauce", col, size=.04)
    red = color("Hot sauce glass red", "B3170F", rough=.2)
    green = color("Hot sauce cap green", "2F7D32", rough=.4)
    cream = color("Hot sauce label cream", "F2E3C1", rough=.6)
    cyl("Hot sauce body", col, .03, .13, (0, 0, .065), red, root, verts=14, bevel=.006)
    cyl("Hot sauce neck", col, .012, .06, (0, 0, .16), red, root, verts=10)
    cyl("Hot sauce cap", col, .015, .03, (0, 0, .2), green, root, verts=10)
    cyl("Hot sauce label", col, .031, .06, (0, 0, .065), cream, root, verts=14)
    label(col, "Hot sauce brand", "FIRE", (0, -.033, .07), .022, red, root, rotation=FRONT)
    drip = sphere("Hot sauce squirt drop", col, .012, (0, 0, .23), red, root, segs=8)
    drip.hide_render = True
    return Carried(root)


def bouquet(col):
    root = empty("Terry's red and white bouquet", col, size=.06)
    kraft = color("Bouquet kraft paper", "C89B6A", rough=.8)
    stem = color("Bouquet stem green", "3F7A35", rough=.6)
    red = color("Bouquet red rose", "C2182E", rough=.55)
    white = color("Bouquet white rose", "F7F3EE", rough=.55)
    cyl("Bouquet paper cone", col, .12, .34, (0, 0, .05), kraft, root, verts=12, r2=.035)
    for k in range(5):
        cyl("Bouquet stem", col, .008, .26, (.02*math.cos(k), .02*math.sin(k), -.05), stem, root, verts=6)
    for k in range(9):
        a = k*math.tau/9
        r = .06 if k else 0
        sphere("Bouquet rose", col, .045, (r*math.cos(a), r*math.sin(a), .25+.02*(k % 2)), red if k % 2 == 0 else white,
               root, segs=10)
    sphere("Bouquet center rose", col, .048, (0, 0, .28), red, root, segs=10)
    box("Bouquet ribbon", col, (.12, .02, .03), (0, -.07, .0), white, root, bevel=.008)
    return Carried(root)


def latte(col):
    root = empty("Nia's honey latte", col, size=.04)
    paper = color("Latte cup paper", "F3EBDD", rough=.6)
    sleeve = color("Latte sleeve teal", "2F6E6C", rough=.7)
    lid = color("Latte lid white", "FAFAF6", rough=.35)
    cyl("Latte cup", col, .042, .14, (0, 0, .07), paper, root, verts=16, r2=.034)
    cyl("Latte sleeve", col, .042, .05, (0, 0, .08), sleeve, root, verts=16, r2=.039)
    cyl("Latte lid", col, .045, .018, (0, 0, .148), lid, root, verts=16)
    return root


def steam_jets(col, head):
    """Two cartoon steam jets that blow out of Wayne's ears after the hot sauce."""
    white = emit_mat("Cartoon ear steam", srgb("F4F7FA"), 1.4)
    jets = []
    for side in (-1, 1):
        root = empty(f"Wayne ear steam {'L' if side > 0 else 'R'}", col, (side*.21, 0, .2), head, .04)
        root.rotation_euler = (0, side*math.radians(70), 0)
        for k in range(5):
            sphere("Steam puff", col, .045+.018*k, (0, 0, .06+.09*k), white, root, segs=10)
        jets.append(root)
    return jets


def build(col):
    plate_prop = plate(col)
    fries = fries_basket(col)
    wayne_phone = phone(col, "Wayne's phone (Nia's story)", "wayne_story.png", "2E3E5C")
    terry_phone = phone(col, "Terry's phone (Nia's contact)", "terry_contact.png", "8E1F25")
    book_closed, book_open = astro_book(col)
    ball = football(col)
    water = bottle(col, "Terry's water bottle", "6FB3E6", "FFFFFF", "1F5E99", "H2O")
    sauce = hot_sauce(col)
    flowers = bouquet(col)
    cup = latte(col)
    return dict(plate=plate_prop, fries=fries, wayne_phone=wayne_phone, terry_phone=terry_phone,
                book=book_closed, book_open=book_open, football=ball, water=water, sauce=sauce,
                flowers=flowers, latte=cup)
