"""Smoke, glitter, and a rewind streak. Nothing here is a real explosive."""
import math
from mathutils import Vector

from . import anim as A
from .effects_ep12 import show
from .rig import srgb
from .util import coll, emit_mat, sphere


def puff(name, origin, frame, color, count, life, scale):
    c = coll("22 Ambush effects")
    mat = emit_mat(name, srgb(color), 1.4)
    for i in range(count):
        ang = i * 2.399
        ball = sphere(f"{name} {i}", c, scale, origin, mat, segs=8)
        show(ball, (frame, frame + life))
        A.key(ball, "location", frame, Vector(origin), "BEZIER")
        A.key(ball, "location", frame + life,
              Vector(origin) + Vector((0.35 * math.cos(ang), 0.35 * math.sin(ang), 0.8 + (i % 3) * 0.15)), "BEZIER")


def build(scene, plan):
    b = plan["beats"]
    for i, spot in enumerate(((-0.4, 0.8, 0.4), (0.8, 0.3, 0.35), (0.2, 1.2, 0.45))):
        puff("Smoke", spot, b["smoke"] + i, "C9C4BC", 5, 22, 0.16)
    puff("Lemon glitter", (0.85, 0.95, 1.1), b["fizz"], "F2E27A", 8, 26, 0.07)
    puff("Stand-down smoke", (-1.35, 2.05, 0.65), b["vanish"], "D9D4CC", 6, 20, 0.18)
    streak = sphere("Rewind whoosh", coll("22 Ambush effects"), 0.08, (0.2, -1.2, 1.4),
                    emit_mat("Rewind cyan", srgb("9FD7FF"), 2.2), segs=8)
    show(streak, (b["rewind"], b["rewind"] + 16))
    A.key(streak, "location", b["rewind"], Vector((2.4, -1.6, 1.5)), "BEZIER")
    A.key(streak, "location", b["rewind"] + 16, Vector((-0.6, 0.8, 1.3)), "BEZIER")