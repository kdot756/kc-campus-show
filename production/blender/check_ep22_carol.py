"""Audit Carol's Ninja Ambush at every frame: cast limit, spacing, ninja posts, swords, props, camera, audio."""
import hashlib
import itertools
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kc import anim as A
from kc.assets_ep22_carol import NOTE_BENCH, POSTS

ROOT = HERE.parents[1]
AUDIO = ROOT / "Audio" / "EP22"
REPORT = HERE / "renders" / "EP22"
SC = bpy.context.scene
P = json.loads((AUDIO / "timeline.json").read_text(encoding="utf-8"))
b, rows, end = (P[k] for k in ("beats", "lines", "end"))
shots = json.loads(SC["shots"])
objects = bpy.data.objects
people = ("KC", "Michael", "Mir", "Brianna", "Carol", "Terry", "Wayne", "Ninja 1", "Ninja 2", "Ninja 3")
actor = {name: {part: objects[f"{name}_{part}"] for part in ("Root", "Head", "Torso", "ArmR", "ArmL")} for name in people}
prop = {key: objects[name] for key, name in json.loads(SC["props"]).items()}
sword = {i: prop[f"sword{i}"] for i in (1, 2, 3)}
solids = [o for o in SC.objects if o.type == "MESH" and o.get("solid") and o.name.startswith(
    ("Ambush lamp", "West quad boxwood", "East quad boxwood"))]
bounds = {o.name: tuple(tuple(g(v[i] for v in o.bound_box) for i in range(3)) for g in (min, max)) for o in solids}
hands = {name: [o for o in actor[name]["Root"].children_recursive if o.type == "EMPTY" and "hand" in o.name.lower()]
         for name in people}
positions = lambda o: o.matrix_world.translation
events = {}
checks = []
mark = {m.frame: m.camera.name for m in SC.timeline_markers if m.camera}
prior = {}
min_spacing = float("inf")
peak_cast = 0
mir_freeze_worst = 0.0
note_rest_z = []
ninja_start = {}
sword_leaks = 0
camera_head_hits = 0


def require(ok, msg):
    if not ok:
        checks.append(msg)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def event(tag, f, amount=0):
    spans = events.setdefault(tag, [])
    if spans and spans[-1]["last"] == f - 1:
        spans[-1]["last"] = f
        spans[-1]["worst"] = max(spans[-1]["worst"], amount)
    else:
        spans.append(dict(first=f, last=f, worst=amount))


def contains(o, p, pad):
    lo, hi = bounds[o.name]
    v = o.matrix_world.inverted() @ p
    return all(lo[i] - pad <= v[i] <= hi[i] + pad for i in range(3))


require(SC.get("edition") == "CarolNinja" and SC.get("episode_id") == "EP22", "Incorrect episode")
require(SC["script_sha256"] == sha(ROOT / "Scripts" / "ep22_carols_ninja_ambush_KC.md"), "Script changed")
require(SC["timeline_sha256"] == sha(AUDIO / "timeline.json"), "Timeline changed")
require((SC.render.fps, SC.render.fps_base, SC.frame_start, SC.frame_end) == (30, 1., 1, end - 1), "Frame settings differ")
require((SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage) == (1080, 1920, 100),
        "Saved file is not full-size")
require(mark == {s["f0"]: s["camera"] for s in shots}, "Saved camera markers differ")
require(shots[0]["f0"] == 1 and shots[-1]["f1"] == end, "Coverage is incomplete")
require(all(p["f1"] == q["f0"] and p["style"] != q["style"] for p, q in itertools.pairwise(shots)),
        "Adjacent lenses repeat or leave unpictured frames")
require(all(30 <= s["f1"] - s["f0"] <= 75 for s in shots), "A shot left the 30-75 frame cadence")
streams = {s.name.split()[0]: s for s in SC.sequence_editor.strips_all if s.type == "SOUND"}
require(len(streams) == 16, "Expected 15 dialogue strips and one music and sound-effects strip")
require([i["id"] for i in rows] == [f"L{k:02}" for k in range(1, 16)], "Unexpected dialogue IDs")
for row in rows:
    a, z = row["f0"], row["f1"]
    strip = streams.get(row["id"])
    require(z in mark, f"{row['id']} dialogue does not end on a cut")
    require(strip and (strip.frame_final_start, strip.frame_final_end) == (a, z) and strip.sound.packed_file,
            f"{row['id']} has missing, unaligned or unpacked audio")
    lengths = [s["f1"] - s["f0"] for s in shots if a <= s["f0"] < z]
    require(len(lengths) == 1 or all(45 <= n <= 75 for n in lengths), f"Uneven camera cadence during {row['id']}")
require(all(i.sound.packed_file for i in streams.values()), "An audio strip is unpacked")
require(not [i.name for i in bpy.data.images if i.source == "FILE" and i.users and not i.packed_file],
        "An active texture is unpacked")

for f in range(1, end):
    SC.frame_set(f)
    onscreen = [name for name in people if not actor[name]["Root"].hide_render]
    peak_cast = max(peak_cast, len(onscreen))
    if f == 1:
        for i, name in enumerate(("Ninja 1", "Ninja 2", "Ninja 3")):
            ninja_start[name] = [round(v, 3) for v in positions(actor[name]["Root"])]
        require(all(abs(positions(actor[name]["Root"]).z - 2.94) <= .03 for name in ("Ninja 1", "Ninja 2", "Ninja 3")),
                "A ninja did not start on top of a lamppost")
        require(all((positions(actor[name]["Root"]).xy - Vector(POSTS[i])).length < .06
                    for i, name in enumerate(("Ninja 1", "Ninja 2", "Ninja 3"))), "A ninja missed its lamppost")
    if SC.camera.name.startswith("CAM_BLACK"):
        continue
    eye = positions(SC.camera)
    for o in solids:
        if contains(o, eye, .027):
            event("Camera in " + o.name, f)
    for name in onscreen:
        data = actor[name]
        head = data["Head"].matrix_world @ Vector((0, 0, .148))
        torso = data["Torso"].matrix_world @ Vector((0, 0, .315))
        if (eye - head).length < .32 or (eye - torso).length < .35:
            camera_head_hits += 1
            event("Camera enters " + name, f)
        for o in solids:
            if contains(o, head, .045) or contains(o, torso, .045):
                event(name + " intersects " + o.name, f)
    for p, q in itertools.combinations(onscreen, 2):
        d = (positions(actor[p]["Root"]).xy - positions(actor[q]["Root"]).xy).length
        min_spacing = min(d, min_spacing)
        if d < .50:
            event(p + "/" + q + " body spacing", f, round(.50 - d, 3))
        for r, t in ((p, q), (q, p)):
            target = actor[t]["Torso"].matrix_world @ Vector((0, 0, .28))
            if any((positions(hand) - target).length < .11 for hand in hands[r]):
                event(r + " hand enters " + t, f)
    for i, name in enumerate(("Ninja 1", "Ninja 2", "Ninja 3"), 1):
        if sword[i].hide_render != actor[name]["Root"].hide_render:
            sword_leaks += 1
            event("Sword %d held by a hidden ninja" % i, f)
    note = prop["note"]
    if not note.hide_render:
        w = positions(note)
        if f >= b["rewind"] and prior.get("note") and f not in mark:
            d = (w - prior["note"]).length
            if d > .45:
                event("note visibly jumps", f, round(d, 3))
        if b["note_bench"] <= f < b["slip_pick"] - 6:
            note_rest_z.append(round(w.z, 3))
        prior["note"] = w.copy()
    if any(r["speaker"] == "Carol" and r["f0"] <= f < r["f1"] for r in rows):
        if not actor["Mir"]["Root"].hide_render and f > 1:
            now = positions(actor["Mir"]["Root"]).copy()
            if prior.get("mir_freeze") is not None:
                mir_freeze_worst = max(mir_freeze_worst, (now - prior["mir_freeze"]).length)
            prior["mir_freeze"] = now
    else:
        prior.pop("mir_freeze", None)

require(peak_cast <= 5, "More than five visible cast members")
require(sword_leaks == 0, "A sword stayed visible while its ninja was hidden")
require(camera_head_hits == 0, "The camera entered someone's head or torso")
require(mir_freeze_worst <= .02, "Mir moved while Carol was talking to him")
require(note_rest_z and all(.45 <= z <= .60 for z in note_rest_z), "The pink slip did not rest on the bench")
for key, obj in prop.items():
    if key in ("note", "book", "bat", "gadget", "phone", "football", "chips") or key.startswith("sword"):
        require(any(c.type == "CHILD_OF" for c in obj.constraints), key + " has no timed grip")
        require(all(k.interpolation == "CONSTANT" for fc in A.fcurves(obj)
                    if fc.data_path.endswith(".influence") for k in fc.keyframe_points), key + " grip is interpolated")
contact = json.loads(SC["contacts"])
report = dict(passed=not events and not checks, errors=checks, events=events, frames=end - 1, shots=len(shots),
              sound_strips=len(streams), peak_visible_cast=peak_cast,
              closest_root_clearance=round(min_spacing, 4), mir_freeze_worst=round(mir_freeze_worst, 4),
              ninja_start=ninja_start, note_rest_z_range=[min(note_rest_z), max(note_rest_z)] if note_rest_z else None,
              contacts=contact, scene_sha256=sha(bpy.data.filepath), script_sha256=SC["script_sha256"],
              timeline_sha256=SC["timeline_sha256"],
              checks="All frames: cast limit, root spacing, hand-to-torso, lamppost and hedge clearance, camera, ninja/sword visibility, slip rest and handoffs.")
(REPORT / "continuity.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
if not report["passed"]:
    raise RuntimeError(str(checks) + ", " + ", ".join(events))


