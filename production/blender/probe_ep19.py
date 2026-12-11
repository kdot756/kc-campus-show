import json
import bpy
s = bpy.context.scene
out = {}
for f in (1540, 1560, 1600, 1620):
    s.frame_set(f)
    row = {}
    for name in ("Wayne_HandL", "Wayne_HandR", "Wayne_Head", "Wayne_Root", "Terry's water bottle", "Wayne's hot sauce"):
        o = bpy.data.objects[name]
        row[name] = [round(v, 3) for v in o.matrix_world.translation] + [o.hide_render]
    out[f] = row
open(bpy.path.abspath("//renders/EP19/probe.json"), "w").write(json.dumps(out, indent=1))
