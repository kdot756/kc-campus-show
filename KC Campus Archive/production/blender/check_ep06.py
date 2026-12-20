"""Check vertical framing, cast limits and solid mesh intersections."""

import collections
import json
import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
SC = bpy.context.scene
LOGS = HERE / "renders" / SC.get("episode_id", "EP06")
ARGS = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
STEP = int(ARGS[0]) if ARGS else 1


def head_frames():
    shots = json.loads(SC.camera["shots"])
    lines, count = [], 0
    for i, shot in enumerate(shots, 1):
        who = shot["subject"]
        if not who:
            continue
        issues = []
        first, last = shot["f0"], shot["f1"]-1
        for fr in (first+1,(first+last)//2,last):
            SC.frame_set(fr)
            head = bpy.data.objects[who+"_Head"]
            face = head.matrix_world @ Vector((0,-.19,.20))
            point = world_to_camera_view(SC,SC.camera,face)
            if not (.07 < point.x < .93 and .11 < point.y < .94 and point.z > 0):
                issues.append(f"{fr} face out of frame at ({point.x:.2f}, {point.y:.2f})")
            delta = SC.camera.matrix_world.translation - face
            forward = head.matrix_world.to_quaternion() @ Vector((0,-1,0))
            angle = math.degrees(forward.angle(delta))
            if angle > 82:
                issues.append(f"{fr} faces away at {angle:.0f}°")
            if delta.length < .48:
                issues.append(f"{fr} face is too close at {delta.length:.2f} m")
            cam = SC.camera.matrix_world.translation
            graph = bpy.context.evaluated_depsgraph_get()
            hit,_,_,_,ob,_ = SC.ray_cast(graph,cam,-delta.normalized(),distance=max(.001,delta.length-.025))
            if hit and ob and not ob.hide_render and ob.get("actor") != who and not ob.get("noclip"):
                issues.append(f"{fr} blocked by {ob.name}")
        count += bool(issues)
        lines.append(f"{i:02d} {who}: " + (", ".join(issues) if issues else "clean"))
    return lines+[f"{count} shots with framing issues."]


def bounds(obj):
    coords = [obj.matrix_world @ Vector(point) for point in obj.bound_box]
    return [(min(c[i] for c in coords),max(c[i] for c in coords)) for i in range(3)]


def touch(first, second):
    return all(a < d and c < b for (a,b),(c,d) in zip(first,second))


def tree(obj, graph):
    ev = obj.evaluated_get(graph)
    mesh = ev.to_mesh()
    try:
        points = [obj.matrix_world @ v.co for v in mesh.vertices]
        faces = [tuple(p.vertices) for p in mesh.polygons]
        return BVHTree.FromPolygons(points,faces)
    finally:
        ev.to_mesh_clear()


def fixed(obj):
    while obj:
        if obj.animation_data and any(f.data_path in ("location","rotation_euler","scale")
                                      for layer in obj.animation_data.action.layers for strip in layer.strips
                                      for group in strip.channelbags for f in group.fcurves):
            return False
        obj = obj.parent
    return True


def collision_frames():
    SC.frame_set(SC.frame_start)
    meshes = [ob for ob in SC.objects if ob.type == "MESH" and not ob.get("noclip")]
    characters = [ob for ob in meshes if ob.get("actor") and
                  (ob.get("audit_body") or ob.name.endswith("Mesh") or "Afro" in ob.name or "HairCap" in ob.name)]
    props = [ob for ob in meshes if ob.get("solid") and not ob.get("actor")]
    static = {ob.name:bounds(ob) for ob in props if fixed(ob)}
    static_trees, hits, count_hits = {}, collections.defaultdict(list), []
    cast_limit = SC.get("visible_cast_limit", 5)
    for fr in range(SC.frame_start,SC.frame_end+1,STEP):
        SC.frame_set(fr)
        graph = bpy.context.evaluated_depsgraph_get()
        living = [ob for ob in characters if not ob.hide_render]
        who = {ob.get("actor") for ob in living}
        if len(who) > cast_limit:
            count_hits.append(fr)
        checks = [(ob,bounds(ob)) for ob in living]
        barriers = [(ob,static[ob.name] if ob.name in static else bounds(ob)) for ob in props if not ob.hide_render]
        cached = {}
        for i,(actor,actor_box) in enumerate(checks):
            member = actor["actor"]
            for target,other_box in [*checks[i+1:],*barriers]:
                other = target.get("actor")
                if other == member and not (
                    ("Arm" in actor.name and ("Head" in target.name or "Afro" in target.name)) or
                    ("Arm" in target.name and ("Head" in actor.name or "Afro" in actor.name))
                ):
                    continue
                if member == "GhostDave" and target.name.startswith("PingPong") and (
                    SC["phase_from"] <= fr <= SC["phase_to"] or fr < SC["rewind_frame"]
                ):
                    continue
                if not touch(actor_box,other_box):
                    continue
                if actor.name not in cached:
                    cached[actor.name] = tree(actor,graph)
                cylinders = static_trees if target.name in static else cached
                if target.name not in cylinders:
                    cylinders[target.name] = tree(target,graph)
                if cached[actor.name].overlap(cylinders[target.name]):
                    hits[(actor.name,target.name)].append(fr)
    number = {4: "four", 5: "five"}.get(cast_limit, str(cast_limit))
    result = [f"{len(count_hits)} frames exceeded {number} visible characters."]
    result.append(f"{len(hits)} intersecting mesh pairs. Sample step {STEP}.")
    for pair, frames in hits.items():
        spans = []
        for f in frames:
            if not spans or f-spans[-1][1] > STEP:
                spans.append([f,f])
            else:
                spans[-1][1] = f
        intervals = ", ".join(str(a) if a == b else f"{a}-{b}" for a,b in spans)
        result.append(f"{pair[0]} × {pair[1]} at {intervals}")
    return result


LOGS.mkdir(parents=True,exist_ok=True)
(LOGS/"shots.txt").write_text("\n".join(head_frames())+"\n",encoding="utf-8")
(LOGS/"clearance.txt").write_text("\n".join(collision_frames())+"\n",encoding="utf-8")
