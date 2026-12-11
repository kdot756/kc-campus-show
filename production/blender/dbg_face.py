import sys, os, traceback, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
log = open(os.path.join(HERE, "renders", "dbg_face.log"), "w")
try:
    import bpy
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    from kc import rig
    a = rig.build("KC")
    bpy.context.scene.frame_set(1)
    dg = bpy.context.evaluated_depsgraph_get()
    out = {}
    for n in ("KC_FaceEyes", "KC_FaceMouth", "KC_HeadMesh"):
        ob = bpy.data.objects[n].evaluated_get(dg)
        me = ob.to_mesh()
        ws = [ob.matrix_world @ v.co for v in me.vertices]
        out[n] = dict(n=len(ws), minY=min(v.y for v in ws), maxY=max(v.y for v in ws), minZ=min(v.z for v in ws), maxZ=max(v.z for v in ws), minX=min(v.x for v in ws), maxX=max(v.x for v in ws))
    m = a["EyesMat"]
    out["idx"] = m.node_tree.nodes["Idx"].outputs[0].default_value
    out["imgs"] = [(i.name, i.size[:], i.has_data) for i in bpy.data.images][:3]
    out["render_method"] = m.surface_render_method
    log.write(json.dumps(out, indent=1))
except Exception:
    log.write(traceback.format_exc())
log.close()
