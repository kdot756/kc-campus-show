"""Report EP22 pink-slip and Carol arm keys so the pop can be traced."""
import json
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parents[1]
SC = bpy.context.scene
note = bpy.data.objects[json.loads(SC["props"])["note"]]
out = ["note fcurves:"]
for fc in note.animation_data.drivers if False else []:
    pass
ad = note.animation_data
for fc in ad.action.fcurves if ad and ad.action else []:
    ks = [round(k.co[0]) for k in fc.keyframe_points if 1300 <= k.co[0] <= 1600]
    if ks:
        out.append(f"  {fc.data_path}[{fc.array_index}] {ks}")
for c in note.constraints:
    out.append(f"constraint {c.name} type={c.type} influence={c.influence}")
    for fc in ad.action.fcurves if ad and ad.action else []:
        if fc.data_path.endswith(c.name + '.influence'):
            out.append("  keys " + str([(round(k.co[0]), round(k.co[1], 2)) for k in fc.keyframe_points]))
carol = bpy.data.objects.get("Carol_ArmL")
out.append("Carol armature objects: " + ", ".join(o.name for o in bpy.data.objects if o.name.startswith("Carol") and o.type == "ARMATURE"))
for ob in bpy.data.objects:
    if ob.type == "ARMATURE":
        for pb in ob.pose.bones:
            if any(act is not None for act in [ob.animation_data]):
                pass
arm = next((o for o in bpy.data.objects if o.type == "ARMATURE" and o.name.startswith("Carol")), None)
if arm and arm.animation_data and arm.animation_data.action:
    frames = set()
    for fc in arm.animation_data.action.fcurves:
        if "ArmL" in fc.data_path or "ArmR" in fc.data_path:
            frames.update(round(k.co[0]) for k in fc.keyframe_points if 1300 <= k.co[0] <= 1600)
    out.append("Carol arm key frames 1300-1600: " + str(sorted(frames)))
(HERE / "renders" / "EP22" / "probe2.log").write_text("\n".join(out), encoding="utf-8")
print("done")
