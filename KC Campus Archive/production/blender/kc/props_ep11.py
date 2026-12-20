"""Chloe's rig and the plaza props used in the action."""

import math
import random

from . import rig, sets_ep09 as Q
from .props_ep09 import ribbon
from .rig import srgb
from .sets_ep04 import color
from .util import box, coll, cyl, emit_mat, empty, sphere


def chloe(winter=False):
    rig.SKIN["Chloe"] = srgb("986046")
    rig.CAST["Chloe"] = dict(face="mir", hair="lowcut", hair_col=srgb("211612"), shirt=srgb("EAE1C9"),
                            jacket=srgb("E2BB49"), jacket_trim=srgb("F1CF68"), sleeves="long",
                            pants=srgb("496B99"), pants_kind="denim", pants_len="long",
                            shoes=srgb("F1F0E8"), sole=srgb("D6D6CA"))
    if winter:
        rig.CAST["Chloe"].update(shirt=srgb("F4DDDF"), jacket=srgb("E4A7BD"),
                                  jacket_trim=srgb("F3C6D6"), shoes=srgb("574957"),
                                  sole=srgb("DCCED7"), shoe_h=.15, puffer=True)
    actor = rig.build("Chloe", seed=11)
    head = actor["Head"]
    col = head.users_collection[0]
    hair = color("Chloe warm brown braids", "2B1B19")
    highlight = color("Chloe braid weave sheen", "442A21", rough=.57)
    tie = color("Chloe braided ponytail yellow tie", "E6BA58")
    ivory = color("White studio headphones", "FAF7ED", rough=.36)
    pad = color("White earmuff fleece", "F2EBDD", rough=.79) if winter else color("Headphone silver-gray pads", "C0C7CC", rough=.64)
    rng = random.Random(835)
    for j in range(6):
        x = (j - 2.5)*.047
        chain = [(x * (1 - .048*i), .020 + i*.039, .364 + (.014*i if i < 4 else .002)) for i in range(6)]
        ribbon(col, "Chloe raised crown braid", head, chain, .023, hair)
        for i, (xx, yy, zz) in enumerate(chain[1:]):
            strut = sphere("Chloe crown braid bead", col, .029, (xx, yy, zz + .012),
                           highlight if (j+i)%3 == 0 else hair, head, (1.1, .70, .77), 10)
            strut.rotation_euler.z = rng.uniform(-.65, .60)
    for j in range(4):
        start = (j - 1.5) * .040
        for i in range(8):
            swing = .032 * math.sin(.49 * i + .24 * j)
            ob = sphere("Chloe hanging half-up braid", col, .036 - .0015*i,
                        (start + swing, .19 + .018*i, .367-.033*i), hair if i % 3 else highlight,
                        head, (1., .74, 1.22), 10)
            ob["actor"] = "Chloe"
    box("Chloe ponytail tie", col, (.176, .044, .049), (0., .23, .351), tie, head, bevel=.013)
    phones = empty("Chloe white earmuff band" if winter else "Chloe white studio headphone band", col, (0, 0, 0), head)
    ribbon(col, "White headphone arch", phones,
           [(.221*math.cos(math.pi*i/20), .006, .182+.244*math.sin(math.pi*i/20)) for i in range(21)],
           .024, ivory)
    cups = []
    for side in (-1, 1):
        pivot = empty("Chloe right earcup hinge" if side < 0 else "Chloe left earcup hinge", col,
                      (side*.202, -.006, .19), phones)
        cups.append(pivot)
        cyl("Headphone soft ear cushion", col, .087, .041, (side*.008, 0., 0.), pad, pivot, axis="X", verts=24, bevel=.015)
        cyl("Headphone white shell", col, .087, .034, (side*.036, 0., 0.), ivory, pivot, axis="X", verts=24, bevel=.013)
        if winter:
            sphere("Soft white winter earmuff",col,.088,(side*.043,0,0),pad,pivot,(.52,1,1),16)
        else:
            cyl("Headphone silver disc", col, .054, .008, (side*.055, 0., 0.), pad, pivot, axis="X", verts=20, bevel=.004)
    for obj in head.children_recursive:
        if obj.type == "MESH":
            obj["actor"] = "Chloe"
    return actor, cups[0]


def board(col, name, parent=None):
    root = empty(name, col, parent=parent)
    yellow = color("Mir sunny yellow clipboard", "E9B33B", rough=.57)
    paper = color("Clipboard ivory grid sheet", "FAF4E3", rough=.84)
    graphite = color("Clipboard engineering sketches", "37506B", rough=.72)
    steel = color("Clipboard silver spring clip", "ADBABC", rough=.31, metal=.54)
    box("Yellow clipboard hardboard", col, (.302, .388, .022), (0., 0., 0.), yellow, root, bevel=.010)
    box("Engineering page", col, (.264, .340, .004), (-.006, -.006, .015), paper, root, bevel=.002)
    box("Clipboard metal clip", col, (.083,.036,.022), (0.,.156,.026), steel, root, bevel=.008)
    for j in range(6):
        x, y = -.09+.014*(j%2), .103-.048*j
        box("Pen scribble", col, (.104 + .015*(j%4), .004, .003), (x+.051,y,.02), graphite, root,
            bevel=0, rot=(0,0,.035*(-1)**j))
    for i, points in enumerate((((.016,-.058),(.064,-.058),(.063,-.098),(.099,-.098)),
                                 ((.023,.045),(.074,.045),(.073,.091),(.115,.092)),
                                 ((-.074,-.116),(-.042,-.119),(-.031,-.133),(-.001,-.133)))):
        ribbon(col, f"Hand-drawn circuit trace {i}", root, [(x,y,.021) for x,y in points], .0025, graphite)
    return root


def phone(col, who, parent):
    root = empty(who + " phone", col, parent=parent)
    graphite = color("Phone dark case", "303A49", rough=.44)
    glass = color("Phone blue contact screen", "90CFDF", rough=.19, metal=.28)
    white = emit_mat("Phone paired icon", srgb("DDFCF4"), .55)
    box("Smartphone bumper case", col, (.118, .024, .204), (0, 0, 0), graphite, root, bevel=.010)
    box("Smartphone lit face", col, (.101, .006, .176), (0, -.015, .002), glass, root, bevel=.006)
    box("Contact exchange block", col, (.065,.006,.043), (0,-.020,.015), white, root, bevel=.004)
    for j in range(3):
        box("Phone contact text line", col, (.053 - .007*j,.004,.004), (.002,-.021,-.015-j*.013),
            graphite, root, bevel=.001)
    return root


def bag(col, name, parent=None):
    root = empty(name, col, parent=parent)
    denim = color("Chloe sky-blue backpack", "567C9F", rough=.76)
    navy = color("Chloe navy backpack piping", "294B64", rough=.75)
    silver = color("Chloe silver zipper", "A8B2B6", metal=.46)
    box("Blue backpack body", col, (.319,.193,.353), (0.,0.,-.185), denim, root, bevel=.046)
    box("Blue backpack front pocket", col, (.263,.077,.137), (0.,-.111,-.237), navy, root, bevel=.027)
    box("Blue backpack zip", col, (.221,.016,.015), (0.,-.145,-.185), silver, root, bevel=.004)
    ribbon(col, "Backpack fabric handle", root,
           [(-.055,0.,-.03),(-.049,0.,.006),(-.028,0.,.028),(.027,0.,.028),(.049,0.,.006),(.055,0.,-.03)], .012, navy)
    return root


def bud(col, name, parent=None):
    root = empty(name, col, parent=parent)
    navy = color("Earpiece blue housing", "224674", rough=.37)
    led = emit_mat("Earpiece cyan indicator", srgb("4EDDFF"), 2.8)
    box("Wireless earpiece", col, (.075, .068, .104), (0, 0, 0), navy, root, bevel=.017)
    box("Wireless stem", col, (.043, .039, .077), (0.,-.020,-.067), navy, root, bevel=.010)
    box("Earpiece blue led", col, (.031, .009, .023), (0.,-.037,.012), led, root, bevel=.004)
    return root


def notebook(col, actor):
    root = empty("Maya's spiral notebook", col, (.088,-.173,-.49), actor["ArmL"])
    root.rotation_euler = (math.radians(80), -.09, .073)
    cover = color("Maya lavender notebook cover", "776EAC", rough=.64)
    sheets = color("Maya notebook paper", "E6E3EA", rough=.81)
    metal = color("Notebook silver wire", "999DAB", rough=.35, metal=.47)
    box("Notebook paper pages", col, (.224,.298,.030), (0.,0.,0.), sheets, root, bevel=.007)
    for z in (-.019,.019):
        box("Notebook purple cover", col, (.236,.307,.009), (0.,0.,z), cover, root, bevel=.004)
    for j in range(7):
        rig.torus("Notebook spiral loop", col, .018,.003, (-.113,-.126+.042*j, .006), metal,
                  root, rot=(math.pi/2,0.,0.), seg=10, rseg=4)
    return root
