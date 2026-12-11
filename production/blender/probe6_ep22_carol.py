"""Dump the speaker, the visible cast and the camera for every shot."""
import json
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parents[1]
P = json.loads((ROOT / "Audio" / "EP22" / "timeline.json").read_text(encoding="utf-8"))
SC = bpy.context.scene
rows = P["lines"]
marks = sorted(SC.timeline_markers, key=lambda m: m.frame)
out = []
for m in marks:
    if not m.camera or "CAM_" not in m.camera.name:
        continue
    nxt = next((n for n in marks if n.frame > m.frame and n.camera and "CAM_" in n.camera.name),
               None)
    if nxt is None:
        continue
    mid = (m.frame + nxt.frame) // 2
    SC.frame_set(mid)
    who = "?"
    for r in rows:
        if r["f0"] <= mid < r["f1"]:
            who = r["speaker"]
    live = []
    for ob in SC.objects:
        if ob.name.endswith("_Root") and not ob.hide_render:
            live.append(f"{ob.name[:-5]}@{tuple(round(v, 2) for v in ob.matrix_world.translation)}")
    cam = m.camera
    out.append(f"{m.frame:4d}-{nxt.frame:4d} {m.camera.name.split(' ')[0]:10s} speaker={who:8s} "
               f"cam={tuple(round(v, 2) for v in cam.matrix_world.translation)} "
               f"lens={cam.data.lens:.0f} live={', '.join(live)}")
(HERE / "renders" / "EP22" / "shots.log").write_text("\n".join(out), encoding="utf-8")
print("done")
