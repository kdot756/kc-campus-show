"""Per-shot framing audit for EP22: speaker facing the lens, face line of sight, near-lens blockers."""
import json
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REPORT = HERE / "renders" / "EP22"
SC = bpy.context.scene
P = json.loads((ROOT / "Audio" / "EP22" / "timeline.json").read_text(encoding="utf-8"))
rows, end = P["lines"], P["end"]
shots = json.loads(SC["shots"])
objs = bpy.data.objects
people = ("KC", "Michael", "Mir", "Brianna", "Carol", "Terry", "Wayne", "Ninja 1", "Ninja 2", "Ninja 3")
out = []
for s in shots:
    cam = objs[s["camera"]]
    rec = dict(f0=s["f0"], f1=s["f1"], cam=s["camera"], facing_min=9, facing_back=0, hidden=0, offframe=0, blockers={}, n=0)
    for f in range(s["f0"], s["f1"]):
        SC.frame_set(f)
        SC.camera = cam
        deps = bpy.context.evaluated_depsgraph_get()
        row = next((r for r in rows if r["f0"] <= f < r["f1"]), None)
        live = [n for n in people if not objs[n + "_Root"].hide_render]
        who = row["speaker"] if row and row["speaker"] in live else None
        eye = cam.matrix_world.translation
        look = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        rec["n"] += 1
        for n in live:
            h = objs[n + "_Head"].matrix_world.translation
            d = (h - eye).dot(look)
            v = world_to_camera_view(SC, cam, h)
            if 0 < d < 1.05 and -.15 < v.x < 1.15 and -.15 < v.y < 1.15 and n != who:
                rec["blockers"][n] = rec["blockers"].get(n, 0) + 1
        if not who:
            continue
        centre = lambda o: o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8)
        e, c = centre(objs[who + "_FaceEyes"]), centre(objs[who + "_HeadMesh"])
        fwd = e - c
        fwd.z = 0
        fwd.normalize()
        face = e + fwd * .03
        to_cam = (eye - face).normalized()
        dot = fwd.dot(to_cam)
        rec["facing_min"] = min(rec["facing_min"], round(dot, 2))
        if dot < .1:
            rec["facing_back"] += 1
        v = world_to_camera_view(SC, cam, face)
        if not (.05 < v.x < .95 and .05 < v.y < .95 and v.z > 0):
            rec["offframe"] += 1
        ray = face - eye
        hit, _, _, _, ob, _ = SC.ray_cast(deps, eye, ray.normalized(), distance=ray.length - .02)
        if hit and not ob.name.startswith((who + "_Face", who + "_Gl")):
            rec["hidden"] += 1
        rec["who"] = who
    bad = rec["facing_back"] > rec["n"] * .25 or rec["hidden"] > rec["n"] * .25 or rec["offframe"] > rec["n"] * .25 \
        or any(c > rec["n"] * .25 for c in rec["blockers"].values())
    rec["bad"] = bad
    out.append(rec)
(REPORT / "framing.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
