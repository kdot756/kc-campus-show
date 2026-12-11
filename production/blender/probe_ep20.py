"""Print world positions of named objects at frames: probe_ep20.py <log> F1,F2 name1,name2"""
import sys

import bpy

args = sys.argv[sys.argv.index("--")+1:]
frames = [int(x) for x in args[0].split(",")]
names = [n.replace("~", " ") for n in args[1].split(",")]
scene = bpy.context.scene
out = []
for f in frames:
    scene.frame_set(f)
    for n in names:
        o = bpy.data.objects.get(n)
        if o is None:
            out.append(f"{f} {n}: missing")
            continue
        p = o.matrix_world.translation
        out.append(f"{f} {n}: ({p.x:.2f},{p.y:.2f},{p.z:.2f}) rot={tuple(round(a, 2) for a in o.matrix_world.to_euler())} hidden={o.hide_render} scale={tuple(round(s, 2) for s in o.matrix_world.to_scale())}")
from pathlib import Path
(Path(__file__).resolve().parent/"renders"/"EP20"/"probe.txt").write_text("\n".join(out), encoding="utf-8")
