"""Script-motivated effects for EP19: the floor-thud dust, the hedge crash leaves,
speed lines on the dive and the football, and the hot-sauce ear steam."""
from mathutils import Vector

from . import anim as A
from .effects_ep12 import burst, show, streaks
from .props_ep19 import steam_jets
from .rig import srgb
from .sets_ep04 import color
from .acting_ep19 import FLOORED
from .sets_ep19 import LX, TRIP_X
from .util import coll


def build(scene, cast, props, line, b):
    col = coll("05 EP19 effects")
    dust = (color("Rug dust warm", "D9C7AE"), color("Rug dust light", "EFE4D2"))
    for i, (x, y) in enumerate((FLOORED["Mir"], FLOORED["Michael"], (LX-1.9, -.05))):
        burst(col, "Floor thud dust", b["floor_thud"]-4+i, (x, y, .05), dust, 1901+i, radius=.55, count=14, length=14)
    leaves = (color("Hedge leaf burst green", "4E7A3C"), color("Hedge leaf burst light", "7AA550"),
              color("Hedge twig brown", "6B4A2E"))
    burst(col, "Hedge crash leaves", b["hedge_crash"], (TRIP_X+.1, -2.0, .75), leaves, 1910, radius=1.1, count=30, length=22)
    burst(col, "Hedge crash leaves late", b["hedge_crash"]+6, (TRIP_X-.2, -1.9, .6), leaves, 1911, radius=.7, count=16, length=26)
    streaks(col, "Wayne dive speed lines", cast["Wayne"]["Torso"], ((b["overbalance"]+2, b["hedge_crash"]+2),),
            (0, 1, .1), 1912, length=.7, width=.38)
    streaks(col, "Terry drill speed lines", cast["Terry"]["Torso"], ((b["drill_run"]+6, b["terry_hop"]+16),),
            (0, 1, 0), 1913, length=.55, width=.30, count=5)
    streaks(col, "Football pass speed lines", props["football"].root,
            ((b["football_pass"]-6, b["football_pass"]+10),), (-1, 0, 0), 1914, length=.9, width=.12, count=6)
    jets = steam_jets(col, cast["Wayne"]["Head"])
    for jet in jets:
        for i, f in enumerate(range(b["steam"], b["montage_end"], 5)):
            s = 1.0 + .25*(i % 2)
            A.key(jet, "scale", f, (s, s, s*1.25), "BEZIER")
        A.key(jet, "scale", b["steam"]-1, (.2, .2, .2), "CONSTANT")
        show(jet, (b["steam"], b["montage_end"]))
    return dict(jets=[j.name for j in jets])
