"""Episode 22 campus dressing, new characters, and editable screen props."""
import math
import random

import bpy

from . import rig
from .acting_ep13 import cast_assets as returning_cast
from .props_ep09 import textbook
from .props_ep18 import Hero, line_curve
from .sets_ep04 import color
from .sets_ep06 import label
from .sets_ep09 import bench, quad
from .sets_ep19 import hedge
from .util import box, coll, cyl, empty, sphere

NOTE_BENCH = (1.63, 2.04)
HIT_BENCH = (-2.05, 2.65)
NOTE_REST = (1.55, 1.95, .534)
HEDGE = 3.45
POSTS = ((-2.63, 1.84), (.05, 3.03), (2.75, 2.65))
NINJAS = ("Ninja 1", "Ninja 2", "Ninja 3")


def location():
    quad()
    c = coll("EP22 Quad - Site of the dropped receipt")
    dark = color("Quad lamp oil-rubbed iron", "263837", rough=.53, metal=.35)
    stone = color("Lamp cream enamel", "F4E5BE", rough=.46)
    glass = color("Late-morning lamp glass", "FFE5A8", rough=.28)
    for i, (x, y) in enumerate(POSTS, 1):
        cyl(f"Ambush lamp {i} footing", c, .14, .26, (x, y, .13), dark, verts=12)["solid"] = True
        cyl(f"Ambush lamp {i} post", c, .051, 2.45, (x, y, 1.37), dark, verts=12)["solid"] = True
        box(f"Ambush lamp {i} cage", c, (.27, .27, .32), (x, y, 2.72), dark, bevel=.022)["solid"] = True
        for side in (-1, 1):
            box(f"Lamp panel {i}.{side}", c, (.20, .008, .20), (x, y + side * .138, 2.72), glass, bevel=.008)
        box(f"Ambush lamp {i} cap", c, (.32, .32, .055), (x, y, 2.90), stone, bevel=.017)["solid"] = True
    hedge(c, "West quad boxwood", -6.0, -.65, HEDGE, depth=.79, height=1.24, seed=220)["solid"] = True
    hedge(c, "East quad boxwood", .48, 5.7, HEDGE, depth=.84, height=1.29, seed=221)["solid"] = True
    bench(c, *NOTE_BENCH)
    bench(c, *HIT_BENCH, -12)
    lilac = color("Salvia lavender flowers", "9D72B6", rough=.85)
    rose = color("Salvia pink flowers", "E186A2", rough=.85)
    rng = random.Random(22)
    for i in range(32):
        x = rng.uniform(-5, 5)
        if abs(x) < .60:
            continue
        sphere("Campus border flower", c, .046, (x, 2.92 + rng.uniform(-.11, .09), .13 + rng.random() * .14),
               lilac if i % 3 else rose, scale=(.54, .70, 1.61), segs=8)
    for light in bpy.data.lights:
        if light.type == "SUN" and light.name.startswith("Morning sun"):
            light.energy, light.color = 2.38, (1.0, .927, .84)


def wardrobe():
    cast = returning_cast()
    for name in ("Maya", "Dean"):
        unused = cast.pop(name)["Root"]
        for obj in (*unused.children_recursive, unused):
            bpy.data.objects.remove(obj, do_unlink=True)
    cast["Terry"] = rig.build("Terry", seed=22)
    common = dict(face="mir", hair="lowcut", hair_col=rig.srgb("161117"), sleeves="long",
                  pants_kind="denim", pants_len="long", shoes=rig.srgb("F5F0E4"),
                  sole=rig.srgb("D4C8BE"))
    rig.SKIN["Carol"] = rig.srgb("4F3027")
    rig.CAST["Carol"] = dict(common, shirt=rig.srgb("6A263E"), jacket=rig.srgb("EFE2CC"),
                            jacket_trim=rig.srgb("E1D0B5"), pants=rig.srgb("293240"), cargo=True)
    cast["Carol"] = rig.build("Carol", seed=23)
    rig.SKIN["Brianna"] = rig.srgb("BC855F")
    rig.CAST["Brianna"] = dict(common, face="toby", shirt=rig.srgb("F2D78B"), rib=rig.srgb("E3B768"),
                              pants=rig.srgb("88ACCC"))
    cast["Brianna"] = rig.build("Brianna", seed=24)
    head = cast["Carol"]["Head"]
    col = head.users_collection[0]
    hair = color("Carol braid ink", "201721", rough=.51)
    accent = color("Carol braid warm strand", "392730", rough=.57)
    bead = color("Carol braid cuff brass", "D5A65C", rough=.39, metal=.43)
    braids = []
    for i in range(12):
        a = .14 + math.pi * 1.84 * i / 11
        if math.sin(a) < -.28 and abs(math.cos(a)) < .86:
            continue
        dx, dy = math.cos(a), math.sin(a)
        root = empty(f"Carol braid swing {i}", col, (dx * .154, dy * .160, .32), head)
        braids.append(root)
        length = .86 + .026 * (i % 3)
        for thread in range(3):
            points = []
            for j in range(19):
                t = j / 18
                phase = t * math.tau * 4.5 + thread * math.tau / 3
                points.append((dx * (.065 * math.sin(math.pi * t) + .117 * t) + .012 * math.cos(phase),
                               dy * (.040 * math.sin(math.pi * t) + .116 * t) + .012 * math.sin(phase),
                               -length * t))
            line_curve(f"Carol tapered braid {i}.{thread}", col, points, accent if thread == 0 else hair, .0155, root)
        if i in (0, 2, 4, 10):
            cyl("Carol small braid cuff", col, .024, .032, (dx * .11, dy * .11, -length + .052), bead, root, verts=10)
    hb = cast["Brianna"]["Head"]
    cb = hb.users_collection[0]
    brown = color("Brianna dark brown messy bun", "33201B", rough=.67)
    for i, (pos, dims) in enumerate((((0, .062, .351), (.17, .15, .095)), ((-.02, .119, .439), (.105, .104, .096)),
                                      ((.053, .122, .471), (.066, .080, .066)), ((-.067, -.086, .329), (.091, .078, .035)))):
        sphere(f"Brianna hairstyle {i}", cb, 1, pos, brown, hb, scale=dims, segs=14)
    ribbon = color("Brianna white scrunchie", "F5EAD5", rough=.72)
    cyl("Scrunchie", cb, .080, .019, (-.016, .113, .39), ribbon, hb, verts=14, rot=(.30, 0, -.13))

    hood = color("Ninja charcoal cloth", "252933", rough=.85)
    knots = color("Ninja red headband", "A62739", rough=.70)
    for i, name in enumerate(NINJAS, 1):
        rig.SKIN[name] = rig.srgb("A16F58")
        rig.CAST[name] = dict(common, face="dean", hair="lowcut", shirt=rig.srgb("202633"),
                              pants=rig.srgb("262C3B"), shoes=rig.srgb("262733"), sole=rig.srgb("171926"),
                              rib=rig.srgb("363A49"))
        cast[name] = rig.build(name, seed=24 + i)
        actor = cast[name]
        h = actor["Head"]
        c = h.users_collection[0]
        cyl(name + " fitted hood", c, .194, .108, (0, 0, .328), hood, h, verts=20, bevel=.02)
        cyl(name + " cloth headband", c, .199, .041, (0, 0, .291), knots, h, verts=20, bevel=.007)
        box(name + " face cover", c, (.315, .07, .122), (0, -.164, .102), hood, h, bevel=.031)
        for x in (-.165, .165):
            box(name + " hood side", c, (.073, .133, .194), (x, -.074, .196), hood, h, bevel=.030)
        box(name + " band tail", c, (.069, .034, .26), (.044, .215, .24), knots, h, bevel=.012,
            rot=(.56, -.28, 0))
        box(name + " waist sash", c, (.61, .316, .107), (0, 0, .15), hood, actor["Torso"], bevel=.016)
        box(name + " training-team band", c, (.14, .032, .036), (.12, -.16, .397),
            color(f"Ninja {i} patch", ("A93C4B", "658CA1", "B79354")[i - 1]), actor["Torso"], bevel=.006)
        for side in ("R", "L"):
            box(name + " cloth glove " + side, c, (.305, .306, .10), (0, 0, -.55), hood, actor["Arm" + side], bevel=.016)
    for obj in list(cast["Michael"]["Head"].children):
        if obj.name.startswith("Michael_GlLens"):
            bpy.data.objects.remove(obj, do_unlink=True)
    return cast, braids


def story_props():
    p = coll("EP22 Story props")
    ink = color("Receipt burgundy ink", "633342", rough=.72)
    pink = color("Dropped folded pink receipt", "F698B5", rough=.67)
    metal = color("Light aluminum training bat", "BECAD3", metal=.69, rough=.32)
    wood = color("Wooden stage sword", "B58355", rough=.55)
    grip = color("Cloth grip wrap", "362F3D", rough=.82)
    cream = color("Warm paper highlight", "FFF0F1", rough=.60)

    note = Hero("Single pink receipt", p)
    box("Pink receipt folded leaf", p, (.31, .228, .007), (0, 0, 0), pink, note.root, bevel=.004)
    flap = empty("Receipt fold", p, (0, .112, .007), note.root)
    box("Pink fold surface", p, (.309, .221, .006), (0, -.105, .008), pink, flap, bevel=.005)
    label(p, "Receipt itemized header", "ANNIVERSARY RECEIPT", (0, -.098, .008), .019, ink, note.root)
    label(p, "Receipt line item bonnet", "CAROL'S SILK BONNET", (0, -.021, .008), .018, ink, note.root)
    label(p, "Receipt line item dinner", "ANNIVERSARY DINNER", (0, .045, .008), .017, ink, note.root)
    for y in (-.056, .075):
        box("Receipt ink rule", p, (.241, .003, .001), (0, y, .006), ink, note.root, bevel=0)

    phone = Hero("Carol's phone", p)
    box("Phone charcoal case", p, (.102, .175, .016), (0, 0, 0), grip, phone.root, bevel=.010)
    box("Phone warm dial screen", p, (.092, .156, .002), (0, 0, .009), color("Dial screen", "A1B1C5"), phone.root, bevel=.009)
    label(p, "Phone speed-dial display", "NINJAS", (0, .016, .012), .015, grip, phone.root)

    book = Hero("KC textbook rig", p)
    textbook(p, "800-page Business Law", parent=book.root)
    bat = Hero("Michael aluminum baseball bat", p)
    cyl("Bat aluminum", p, .054, .625, (0, 0, .411), metal, bat.root, verts=16, r2=.077, bevel=.006)
    cyl("Bat cloth grip", p, .036, .245, (0, 0, -.017), grip, bat.root, verts=16)
    cyl("Bat end cap", p, .061, .021, (0, 0, -.145), metal, bat.root, verts=16)

    swords = {}
    for who in NINJAS:
        item = swords[who] = Hero(who + " wooden kata prop", p)
        box("Rounded wooden stage blade", p, (.077, .038, .734), (0, 0, .442), wood, item.root, bevel=.018)
        box("Stage sword cloth grip", p, (.051, .052, .204), (0, 0, -.015), grip, item.root, bevel=.010)
        box("Wide blunt stage hilt", p, (.16, .082, .047), (0, 0, .105), wood, item.root, bevel=.012)

    ball = Hero("Terry's football", p)
    leather = color("Football brown leather", "85452C", rough=.68)
    sphere("Football leather shell", p, .158, (0, 0, 0), leather, ball.root, scale=(1.37, .78, .78), segs=20)
    for x in (-.071, -.025, .025, .071):
        box("Football white lace", p, (.011, .071, .004), (x, -.012, .116), cream, ball.root, bevel=.004)

    chips = Hero("Wayne's chip bag", p)
    bag = color("Quad snack bag orange", "E3852A", rough=.45)
    box("Chips bag", p, (.149, .085, .223), (0, 0, 0), bag, chips.root, bevel=.025)
    label(p, "Chip bag print", "CHIPS", (0, -.044, .015), .028, cream, chips.root, rotation=(math.pi / 2, 0, 0))
    gadget = Hero("Mir's confetti soup-can prop", p)
    red = color("Soup label tomato red", "BD453B", rough=.55)
    cyl("Cartoon soup can body", p, .075, .206, (0, 0, 0), red, gadget.root, verts=18)
    for z in (-.102, .103):
        cyl("Decorative soup can rim", p, .080, .013, (0, 0, z), metal, gadget.root, verts=18, bevel=.004)
    label(p, "Soup can label", "SOUP", (0, -.079, -.006), .025, cream, gadget.root, rotation=(math.pi / 2, 0, 0))
    box("Foil-looking shiny prop scrap", p, (.072, .094, .036), (.014, .012, .124), metal, gadget.root, bevel=.015,
        rot=(.12, .17, .21))
    return dict(note=note, flap=flap, phone=phone, book=book, bat=bat,
                football=ball, chips=chips, gadget=gadget, **{f"sword{i}": swords[who] for i, who in enumerate(NINJAS, 1)})