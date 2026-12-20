"""List visible objects that could fill the frame at 260 and 300."""
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
SC = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
out = []
for f in (250, 260, 300):
    SC.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    hits = []
    for ob in SC.objects:
        if ob.type != "MESH" or ob.hide_render:
            continue
        e = ob.evaluated_get(dg)
        m = e.matrix_world
        p = m.translation
        if -3 < p.x < 5 and -3 < p.y < 4 and 0 < p.z < 3.2:
            d = (m.to_scale())
            if max(d) > 0.15 and ob.name not in ("KC_Torso",):
                hits.append((round(max(d), 2), ob.name, [round(v, 2) for v in p]))
    hits.sort(reverse=True)
    out.append(f"frame {f}: " + ", ".join(f"{n}@{p} s={s}" for s, n, p in hits[:18]))
(HERE / "renders" / "EP22" / "who.log").write_text("\n".join(out), encoding="utf-8")
print("done")
