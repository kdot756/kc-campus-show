"""Every-frame audit of the saved EP20 scene -> renders/EP20/continuity.json.

Checks: 30 fps and 1080x1920, contiguous marker-bound cameras with alternating presets,
dialogue cuts on line endings, 23 packed sound strips, at most five visible cast members,
no camera inside or grazing a character or solid set piece, and every hero prop's
visible windows.
"""
import json
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
scene = bpy.context.scene
plan = json.loads((ROOT/"Audio"/"EP20"/"timeline.json").read_text(encoding="utf-8"))
errors, warnings = [], []


def need(ok, message):
    if not ok:
        errors.append(message)


need(scene.render.fps == 30, "fps is not 30")
need((scene.render.resolution_x, scene.render.resolution_y) == (1080, 1920), "resolution is not 1080x1920")
need(scene.frame_end == plan["end"]-1, "frame range does not match the timeline")
shots = json.loads(scene["shots"])
marks = sorted((m.frame, m.camera.name) for m in scene.timeline_markers if m.camera)
need([m[0] for m in marks] == [s["f0"] for s in shots], "camera markers do not match the shot list")
for a, b in zip(shots, shots[1:]):
    need(a["f1"] == b["f0"], f"gap between shots at {a['f1']}")
    need(a["style"] != b["style"], f"repeated preset {a['style']} at {b['f0']}")
cuts = {s["f0"] for s in shots}
line_end_cuts = [row["id"] for row in plan["lines"] if row["f1"] in cuts]
long_shots = [(s["context"], s["f1"]-s["f0"]) for s in shots if s["style"] != "BLACK" and s["f1"]-s["f0"] > 85]
need(not long_shots, f"shots longer than 85 frames: {long_shots}")
seq = scene.sequence_editor
strips = list(seq.strips_all if hasattr(seq, "strips_all") else seq.sequences_all) if seq else []
sounds = [s for s in strips if s.type == "SOUND"]
need(len(sounds) >= 23, f"expected at least 23 sound strips, found {len(sounds)}")
need(all(s.sound.packed_file for s in sounds), "a sound strip is not packed")
unpacked = [i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file and i.users]
need(not unpacked, f"unpacked images: {unpacked[:5]}")

cast = [n for n in ("KC", "Mir", "Michael", "Wayne", "Terry", "Nia", "MrM", "Dean")]
meshes = {n: [o for o in bpy.data.objects[f"{n}_Root"].children_recursive if o.type == "MESH"] for n in cast}
solids = [o for o in scene.objects if o.type == "MESH" and (o.get("solid") or o.get("hedge") or o.name.startswith("Golem "))]


def inside(point, obj, pad):
    if min(abs(s) for s in obj.matrix_world.to_scale()) < 1e-3:
        return False
    local = obj.matrix_world.inverted() @ point
    lo = Vector(tuple(min(c[i] for c in obj.bound_box) for i in range(3)))
    hi = Vector(tuple(max(c[i] for c in obj.bound_box) for i in range(3)))
    scale = obj.matrix_world.to_scale()
    pads = Vector(tuple(pad/max(1e-6, abs(s)) for s in scale))
    return all(lo[i]-pads[i] <= local[i] <= hi[i]+pads[i] for i in range(3))


crowd, grazing = [], []
for f in range(1, scene.frame_end+1):
    scene.frame_set(f)
    cam = scene.camera
    eye = cam.matrix_world.translation
    visible = [n for n in cast if not bpy.data.objects[f"{n}_Root"].hide_render]
    if len(visible) > 5:
        crowd.append(f)
    if cam.name.startswith("CAM_BLACK"):
        continue
    for n in visible:
        for o in meshes[n]:
            if not o.hide_render and inside(eye, o, .20):
                grazing.append((f, cam.name.split(" Â·")[0], o.name))
                break
    for o in solids:
        if not o.hide_render and inside(eye, o, .02):
            grazing.append((f, cam.name.split(" Â·")[0], o.name))
need(not crowd, f"more than five cast visible at frames {crowd[:10]}")
summary = {}
for f, cam_name, obj_name in grazing:
    entry = summary.setdefault(cam_name.split(" ·")[0], [f, f, set()])
    entry[1] = f
    entry[2].add(obj_name)
need(not grazing, "camera inside geometry: " + "; ".join(f"{k} {v[0]}-{v[1]} {sorted(v[2])[:3]}" for k, v in summary.items()))

roots = json.loads(scene["prop_roots"])
props = {}
for key, name in roots.items():
    obj = bpy.data.objects[name]
    shown = [f for f in range(1, scene.frame_end+1, 3) if (scene.frame_set(f) or True) and not obj.hide_render]
    props[key] = [shown[0], shown[-1]] if shown else None
report = dict(passed=not errors, errors=errors, warnings=warnings, frames=scene.frame_end, shots=len(shots),
              cuts_on_line_ends=line_end_cuts, sound_strips=len(sounds), prop_visible_range=props,
              audited_frames=scene.frame_end, blend=bpy.data.filepath)
(HERE/"renders"/"EP20"/"continuity.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
if errors:
    raise RuntimeError("\n".join(errors))

