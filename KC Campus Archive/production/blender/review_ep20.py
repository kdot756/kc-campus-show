"""Render small review stills of EP20: each shot's start, middle and end, or a frame list.

  blender -b ep20.blend -P run_logged.py -- review_ep20.py <log> [shots|frames F1,F2,...] [folder]
"""
import json
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
mode = args[0] if args else "shots"
folder = HERE/"renders"/"EP20"/(args[2] if len(args) > 2 else "review")
folder.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
r = scene.render
r.resolution_percentage = 30
scene.eevee.taa_render_samples = 4
r.image_settings.file_format = "JPEG"
r.image_settings.quality = 86
shots = json.loads(scene["shots"])
rows = []
if mode == "mid":
    for i, s in enumerate(shots, 1):
        rows.append(dict(i=i, tag="m", f=(s["f0"]+s["f1"]-1)//2, style=s["style"], context=s["context"]))
elif mode == "shots":
    for i, s in enumerate(shots, 1):
        a, z = s["f0"], s["f1"]-1
        for tag, f in (("a", a), ("m", (a+z)//2), ("z", z)):
            rows.append(dict(i=i, tag=tag, f=f, style=s["style"], context=s["context"]))
else:
    for f in (int(x) for x in args[1].split(",")):
        s = next(s for s in shots if s["f0"] <= f < s["f1"])
        rows.append(dict(i=shots.index(s)+1, tag="f", f=f, style=s["style"], context=s["context"]))
for row in rows:
    scene.frame_set(row["f"])
    r.filepath = str(folder/f"{row['i']:02d}{row['tag']}_{row['f']:04d}.jpg")
    bpy.ops.render.render(write_still=True)
(folder/"index.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")

