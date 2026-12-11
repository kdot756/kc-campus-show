"""Ray-cast the blue blocks in the frame 250 review shot."""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
SC = bpy.context.scene
SC.frame_set(250)
dg = bpy.context.evaluated_depsgraph_get()
cam = SC.camera
mw = cam.matrix_world
sensor, lens = 36.0, cam.data.lens
aspect = SC.render.resolution_x / SC.render.resolution_y
out = []
for px, py in ((0.3, 0.15), (0.55, 0.2), (0.75, 0.35), (0.45, 0.55), (0.2, 0.75), (0.9, 0.6)):
    nx, ny = (px - .5), (py - .5)
    h = (sensor / 2) / lens
    w = h * aspect
    d = (mw.to_quaternion() @ Vector((nx * 2 * w, (ny) * 2 * h, -1))).normalized()
    hit, loc, nor, idx, ob, mat = SC.ray_cast(dg, mw.translation, d)
    out.append(f"{px},{py} -> {ob.name if hit else 'sky'} at {[round(v,2) for v in loc]}")
(HERE / "renders" / "EP22" / "ray.log").write_text("\n".join(out), encoding="utf-8")
print("done")
