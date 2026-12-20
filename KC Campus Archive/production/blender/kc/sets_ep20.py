"""EP20 sets: the Java Junction patio from EP19 with the quad walkway, the 1974 Sub-Level Lab 4
ground vent and a duck-behind planter added to its south side, then the Miller Hall lounge at evening."""
import math

import bpy

from . import sets_ep09 as campus, sets_ep15 as lounge_set
from .rig import srgb
from .sets_ep04 import color, light, solid
from .sets_ep06 import label
from .sets_ep14 import floor
from .sets_ep19 import NIA_TABLE, PATIO_NAME, PX, PY, HIDE_POST, hedge, patio
from .util import box, coll, cyl, emit_mat, sphere

LX = lounge_set.LX
LOUNGE_NAME = lounge_set.LOUNGE_NAME
QUAD_Y = -4.05                      # centre line of the quad walkway south of the patio hedges
VENT = (PX-.90, -4.05)              # Sub-Level Lab 4 ground vent in the walkway
PLANTER = (PX-3.25, -1.85)          # brick planter Mir and Michael duck behind
CAFE_DOOR = (PX+1.15, 4.10)
HEDGE_GAP = (PX-2.4, PX+.6)         # patio entrance from the quad
COUCH = {"Wayne": (LX+.42, 2.40), "KC": (LX+1.40, 2.40)}


def quad_strip():
    col = coll(PATIO_NAME)
    pavers = campus.brick("Quad walkway brick", "B4775A", "945B45", "D3B39B")
    iron = color("Vent cast iron", "2E3236", rough=.5, metal=.6)
    brass = color("Vent brass plaque", "B8914F", rough=.35, metal=.55)
    red = emit_mat("Vent deep red glow", srgb("FF2A1E"), 0.0)
    stone = color("Quad planter limestone", "D6C8AB", rough=.75)
    brick = campus.brick("Quad planter brick", "A75F48", "8A4C39", "D2B49C", "XZ")
    leaf = color("Planter boxwood", "537F3E", rough=.9)
    floor(col, "Quad walkway", (PX-14, PX+14, QUAD_Y-.75, QUAD_Y+.75), .08, 0., pavers)
    floor(col, "Hedge-gap path to the patio", (HEDGE_GAP[0], HEDGE_GAP[1], QUAD_Y+.7, -2.55), .08, 0., pavers)
    # Ground vent: iron frame, slats, a glow plane under it for the surge, and the 1974 plaque.
    box("Sub-Level vent frame", col, (1.25, .85, .05), (*VENT, .025), iron, bevel=.02)
    for k in range(7):
        box("Sub-Level vent slat", col, (1.12, .05, .03), (VENT[0], VENT[1]-.33+k*.11, .052), iron, bevel=.006)
    glow = box("Sub-Level vent surge glow", col, (1.05, .72, .01), (*VENT, .012), red, bevel=0)
    box("Vent plaque", col, (.62, .02, .12), (VENT[0], VENT[1]-.47, .06), brass, bevel=.01, rot=(-1.2, 0, 0))
    label(col, "Vent plaque text", "SUB-LEVEL LAB 4 · 1974", (VENT[0], VENT[1]-.49, .075), .035,
          color("Plaque ink", "3A2A18"), rotation=(math.pi/2-1.2, 0, 0))
    # Planter on the patio for the duck-and-cover in L15.
    solid("Patio brick planter", col, (1.9, .85, .7), (*PLANTER, .35), brick, bevel=.03)
    solid("Patio planter cap", col, (2.02, .97, .08), (PLANTER[0], PLANTER[1], .74), stone, bevel=.02)
    for i in range(5):
        sphere("Planter shrub", col, 1, (PLANTER[0]-.72+i*.36, PLANTER[1], .86), leaf, scale=(.24, .3, .2), segs=8)
    # Campus south of the quad, seen behind the Golem.
    hall = color("South campus hall limestone", "CDBD9C", rough=.8)
    glass = color("South hall glass", "7FA7B3", rough=.18, metal=.2)
    for x, y, w, h in ((PX-12, -13, 9.0, 9.5), (PX+2, -15, 11.0, 12.0), (PX+15, -12.5, 8.0, 8.0)):
        box("South campus hall", col, (w, 4.0, h), (x, y, h/2), brick if x != PX+2 else hall, bevel=.03)
        for z in range(2, int(h)-1, 2):
            for k in range(-2, 3):
                box("South hall window", col, (.8, .05, 1.05), (x+k*w/5.4, y+2.02, z+.4), glass, bevel=.01)
    for i, (x, y, hgt) in enumerate(((PX-7.5, -7.2, 4.4), (PX+6.5, -7.0, 4.0), (PX-15, -6.0, 4.6), (PX+14, -6.5, 4.2))):
        campus.oak(col, 220+i, x, y, hgt, False)
    for x in (PX-6.5, PX+4.8):
        cyl("Quad lamp post", col, .06, 3.0, (x, QUAD_Y-.95, 1.5), iron, verts=10)
        box("Quad lamp head", col, (.28, .28, .34), (x, QUAD_Y-.95, 3.12), stone, bevel=.03)
    light(col, "Quad south fill", (PX-1.0, -9.0, 5.5), (PX-.5, -2.0, 1.0), 380, 8.0, (1., .9, .8))
    return dict(vent_glow=glow)


def lounge_evening():
    hinges = lounge_set.lounge()
    for obj in list(bpy.data.collections[LOUNGE_NAME].objects):
        if obj.name.startswith(("Low solid oak coffee table", "Coffee table legs", "Campus newspaper",
                                "Oakridge Daily masthead", "Closed engineering notebook")):
            bpy.data.objects.remove(obj, do_unlink=True)
    # Evening: the windows go dusky blue and a warm lamp takes over.
    for obj in bpy.data.collections[LOUNGE_NAME].objects:
        if obj.name.startswith("Daytime sky through lounge window"):
            obj.data.materials[0] = emit_mat("Evening sky through lounge window", srgb("33508A"), .55)
        if obj.type == "LIGHT" and obj.name.startswith("Daytime window key"):
            obj.data.energy *= .35
            obj.data.color = (.55, .65, 1.)
    col = bpy.data.collections[LOUNGE_NAME]
    light(col, "Evening warm floor lamp", (LX-1.6, .4, 2.4), (LX+.6, 2.0, 1.0), 260, 2.2, (1., .78, .55), True)
    return hinges


def cafe_doorway():
    """The glass door slides aside onto a dim café interior so Terry and Nia can walk in and out."""
    col = coll(PATIO_NAME)
    door = next(o for o in col.objects if o.name.startswith("Café glass door"))
    inside = box("Café doorway dim interior", col, (.95, .02, 2.15), (CAFE_DOOR[0], 4.222, 1.10),
                 emit_mat("Café interior warm dim", srgb("3A2418"), .55), bevel=0)
    return dict(door=door, inside=inside)


def build():
    built = patio()
    extra = quad_strip()
    entry = cafe_doorway()
    doors = lounge_evening()
    return dict(patio=built, quad=extra, cafe=entry, lounge_doors=doors)
