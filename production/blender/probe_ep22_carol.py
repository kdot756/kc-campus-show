"""Diagnose EP22 spacing and pink-slip handoff pops."""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parents[1]
P = json.loads((ROOT / "Audio" / "EP22" / "timeline.json").read_text(encoding="utf-8"))
b, end = P["beats"], P["end"]
SC = bpy.context.scene
people = ("KC", "Michael", "Mir", "Brianna", "Carol", "Terry", "Wayne", "Ninja 1", "Ninja 2", "Ninja 3")
A = {n: bpy.data.objects[f"{n}_Root"] for n in people}
note = bpy.data.objects[json.loads(SC["props"])["note"]]
out = []


def vis(n):
    return not A[n].hide_render


def pos(n):
    return A[n].matrix_world.translation


worst = []
for f in range(1, end):
    SC.frame_set(f)
    on = [n for n in people if vis(n)]
    for i, p in enumerate(on):
        for q in on[i + 1:]:
            d = (pos(p).xy - pos(q).xy).length
            worst.append((round(d, 3), f, p, q))
worst.sort()
out.append("closest pairs: " + json.dumps(worst[:12]))

for f in (150, 193, 220, 221, 222, 223, 224, 225, 226, 240, 250, 254, 1410, 1411, 1412, 1413, 1535, 1536, 1537, 1538, 1541):
    SC.frame_set(f)
    out.append(json.dumps(dict(f=f, note=[round(v, 3) for v in note.matrix_world.translation],
                               brianna=[round(v, 3) for v in pos("Brianna")],
                               kc=[round(v, 3) for v in pos("KC")],
                               carol=[round(v, 3) for v in pos("Carol")],
                               note_hidden=note.hide_render,
                               infl=[round(c.influence, 2) for c in note.constraints])))
(HERE / "renders" / "EP22" / "probe.log").write_text("\n".join(out), encoding="utf-8")
print("probe done")
