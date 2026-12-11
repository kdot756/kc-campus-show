"""Print the hand sockets the pink slip has to meet."""
import json
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parents[1]
P = json.loads((ROOT / "Audio" / "EP22" / "timeline.json").read_text(encoding="utf-8"))
SC = bpy.context.scene
cast = {}


def world(o):
    return o.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation


out = []
for f in (193, 222, 223, 224, 240, 246, 248, 250, 252, 1354, 1356, 1384, 1412):
    SC.frame_set(f)
    row = [f"f={f}"]
    for name, side in (("KC", "R"), ("Brianna", "L"), ("Carol", "L")):
        root = bpy.data.objects[f"{name}_Root"]
        hands = [o for o in root.children_recursive if o.type == "EMPTY" and "hand" in o.name.lower() and side in o.name]
        pos = [round(v, 3) for v in world(hands[0])] if hands else "none"
        row.append(f"{name}.{side}={pos} root={[round(v,3) for v in world(root)]}")
    out.append(" | ".join(row))
(HERE / "renders" / "EP22" / "hands.log").write_text("\n".join(out), encoding="utf-8")
print("done")
