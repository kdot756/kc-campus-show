"""Measure locked rig clearance from alcove walls, trim and other head-height fixtures."""
import math
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SC = bpy.context.scene
OUT = Path(__file__).resolve().parent / "renders" / "ep05_clearance.txt"
NAMES = ("KC", "Mir", "Michael", "Wayne", "Dean")
WALL_PREFIXES = ("North","South","West","PassageWall","PassageHeader","PassageJamb",
                 "MainNorth","MainSouth","MainEnd","MainHallRoom","UtilityDoor1","AlcoveNoticeboard")
MIN_WALL = 0.47


def bounds(ob):
    corners = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    return tuple(min(p[d] for p in corners) for d in range(3)), tuple(max(p[d] for p in corners) for d in range(3))


def gap(first, second):
    a, b = first
    c, d = second
    return math.sqrt(sum(max(c[k]-b[k],a[k]-d[k],0)**2 for k in range(3)))


def union(objects):
    boxes=[bounds(obj) for obj in objects]
    return (tuple(min(p[0][i] for p in boxes) for i in range(3)),
            tuple(max(p[1][i] for p in boxes) for i in range(3)))


def world_tree(ob, graph):
    evaluated = ob.evaluated_get(graph)
    mesh = evaluated.to_mesh()
    try:
        vertices = [ob.matrix_world @ v.co for v in mesh.vertices]
        return BVHTree.FromPolygons(vertices,[tuple(poly.vertices) for poly in mesh.polygons])
    finally:
        evaluated.to_mesh_clear()


SC.frame_set(1)
walls = {ob.name: bounds(ob) for ob in SC.objects if ob.type == "MESH" and ob.name.startswith(WALL_PREFIXES)}
sets = {}
for name in NAMES:
    head=bpy.data.objects[f"{name}_Head"]
    # Ignore the two transparent projection meshes in physical bounds.
    head_parts=[ob for ob in head.children_recursive if ob.type=="MESH" and "Face" not in ob.name]
    arms=[bpy.data.objects[f"{name}_Arm{side}Mesh"] for side in ("L","R")]
    sets[name] = head_parts,arms
nearest={who:(math.inf,0,"") for who in sets}
hits=[]
for f in range(SC.frame_start,SC.frame_end+1):
    SC.frame_set(f)
    graph = bpy.context.evaluated_depsgraph_get()
    for name,(head,arms) in sets.items():
        if head[0].hide_render:
            continue
        box=union(head)
        for wall, footprint in walls.items():
            d=gap(footprint,box)
            if d < nearest[name][0]:
                nearest[name]=d,f,wall
        for arm in arms:
            box_arm=bounds(arm)
            if gap(box_arm,box)>0:
                continue
            for part in head:
                if gap(box_arm,bounds(part))==0 and world_tree(arm,graph).overlap(world_tree(part,graph)):
                    hits.append(f"{name} arm/head at frame {f} ({arm.name} against {part.name})")
                               
notes=[f"{name}: {d:.3f} m at frame {f} near {wall}" for name,(d,f,wall) in nearest.items()]
notes.extend(hits[:30])
fails=[name for name,(d,_,_) in nearest.items() if d < MIN_WALL]
notes.append(f"{len(fails)} head clearance failures. {len(hits)} self-intersection frames.")
OUT.write_text("\n".join(notes)+"\n",encoding="utf-8")
