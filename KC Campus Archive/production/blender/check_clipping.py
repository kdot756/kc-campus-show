"""Clipping audit (Kendal's hard rule: nobody clips into anybody or anything). Every STEP frames, builds world-space BVH
trees for each actor part and for solid set pieces / props (anything with the custom prop "solid"), and reports real
mesh intersections: actor vs actor, actor vs solid. Held props parented to an actor count as part of that actor.
Objects with "noclip" set are skipped (floor glow, dust, etc.). Writes renders/clipping_report.txt.
   run-blender.ps1 -Blend epNN.blend -Script check_clipping.py [-Args "STEP"]"""
import sys, os, traceback, collections
HERE = os.path.dirname(os.path.abspath(__file__))
out = open(os.path.join(HERE, "renders", "clipping_report.txt"), "w")
try:
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    STEP = int(args[0]) if args else 4
    sc = bpy.context.scene

    def owner(o):
        p = o
        while p:
            if p.get("actor"):
                return p["actor"]
            p = p.parent
        return None
    meshes = [o for o in sc.objects if o.type == 'MESH' and not o.get("noclip")]
    actor_parts = [o for o in meshes if owner(o)]
    solids = [o for o in meshes if not owner(o) and o.get("solid")]
    hits = collections.defaultdict(list)

    def tree(o, dg):
        if o.hide_render:
            return None, None
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        if not me or not len(me.polygons):
            e.to_mesh_clear(); return None, None
        mw = o.matrix_world
        verts = [mw @ v.co for v in me.vertices]
        polys = [tuple(p.vertices) for p in me.polygons]
        e.to_mesh_clear()
        lo = Vector((min(v.x for v in verts), min(v.y for v in verts), min(v.z for v in verts)))
        hi = Vector((max(v.x for v in verts), max(v.y for v in verts), max(v.z for v in verts)))
        return BVHTree.FromPolygons(verts, polys), (lo, hi)
    def boxes_touch(a, b, pad=0.0):
        return all(a[0][i] - pad <= b[1][i] and b[0][i] - pad <= a[1][i] for i in range(3))
    for f in range(sc.frame_start, sc.frame_end + 1, STEP):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        A = [(o, owner(o)) + tree(o, dg) for o in actor_parts]
        A = [a for a in A if a[2]]
        S = [(o,) + tree(o, dg) for o in solids]
        S = [s for s in S if s[1]]
        for i in range(len(A)):
            o1, w1, t1, b1 = A[i]
            for j in range(i + 1, len(A)):
                o2, w2, t2, b2 = A[j]
                if w1 == w2 or not boxes_touch(b1, b2):
                    continue
                if t1.overlap(t2):
                    hits[f"{w1} x {w2}"].append((f, o1.name, o2.name))
            for o2, t2, b2 in S:
                if boxes_touch(b1, b2) and t1.overlap(t2):
                    hits[f"{w1} x {o2.name}"].append((f, o1.name, o2.name))
    if not hits:
        out.write("CLEAN: no intersections\n")
    for k, v in sorted(hits.items(), key=lambda kv: kv[1][0][0]):
        frames = sorted({x[0] for x in v})
        runs, start, prev = [], frames[0], frames[0]
        for fr in frames[1:] + [None]:
            if fr is None or fr - prev > STEP:
                runs.append(f"{start}-{prev}" if start != prev else f"{start}"); start = fr
            prev = fr if fr is not None else prev
        out.write(f"{k}: frames {', '.join(runs)}  e.g. {v[0][1]} / {v[0][2]}\n")
except Exception:
    out.write(traceback.format_exc())
out.close()
