"""Renders the EP01 cover pose at full 1080x1920 (not saved back to the .blend): Toby yanked backward into the portal,
arms up, shocked; KC + Mir reaching/shocked at the frame edges.  -> renders/cover_raw_A.png, cover_raw_B.png"""
import sys, os, math, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
log = open(os.path.join(HERE, "renders", "cover.log"), "w")
try:
    import bpy
    from mathutils import Vector
    from kc import anim as A
    sc = bpy.context.scene
    F = 990
    sc.frame_set(F)
    O = bpy.data.objects
    def rk(name, path, val):
        ob = O[name]; A.key(ob, path, F, val, 'CONSTANT')
    def face(who, e, m):
        for matk, v in ((f"{who}_Eyes", e), (f"{who}_Mouth", m)):
            n = bpy.data.materials[matk].node_tree.nodes["Idx"]
            n.outputs[0].default_value = v; n.outputs[0].keyframe_insert("default_value", frame=F)
    # Toby: half inside the portal, facing out, flying backward
    rk("Toby_Root", "location", (40.0, 1.18, 0.18)); rk("Toby_Root", "rotation_euler", (0, 0, math.radians(-15)))
    for o in [O["Toby_Root"]] + list(O["Toby_Root"].children_recursive):
        o.hide_render = False; o.keyframe_insert("hide_render", frame=F)
    rk("Toby_Torso", "rotation_euler", (math.radians(-22), 0, 0))
    rk("Toby_ArmR", "rotation_euler", (math.radians(-172), math.radians(28), 0))
    rk("Toby_ArmL", "rotation_euler", (math.radians(-172), math.radians(-28), 0))
    rk("Toby_LegR", "rotation_euler", (math.radians(-35), 0, 0)); rk("Toby_LegL", "rotation_euler", (math.radians(15), 0, 0))
    rk("Toby_Head", "rotation_euler", (math.radians(-10), 0, 0))
    face("Toby", 5, 5)
    rk("Toby_Head", "rotation_euler", (math.radians(-12), 0, math.radians(8)))
    # Mir lunging for him from the right edge, KC shocked on the left
    rk("Mir_Root", "location", (41.2, 0.4, 0)); rk("Mir_Root", "rotation_euler", (0, 0, math.radians(-125)))
    rk("Mir_ArmL", "rotation_euler", (math.radians(-75), math.radians(-10), 0)); rk("Mir_ArmR", "rotation_euler", (math.radians(-60), math.radians(20), 0))
    rk("Mir_Torso", "rotation_euler", (math.radians(18), 0, 0)); face("Mir", 5, 3)
    rk("KC_Root", "location", (39.15, 0.35, 0)); rk("KC_Root", "rotation_euler", (0, 0, math.radians(140)))
    rk("KC_ArmR", "rotation_euler", (math.radians(-150), math.radians(30), 0)); rk("KC_ArmL", "rotation_euler", (math.radians(-150), math.radians(-30), 0))
    face("KC", 5, 5)
    rk("Michael_Root", "location", (38.0, -0.6, 0))
    cam = sc.camera
    for nm, pos, tgt, lens in (("A", (39.95, -0.95, 0.95), (40.05, 1.3, 1.3), 22), ("B", (39.85, -0.7, 0.7), (40.05, 1.3, 1.4), 20)):
        d = Vector(tgt) - Vector(pos)
        A.key(cam, "location", F, pos, 'CONSTANT'); A.key(cam, "rotation_euler", F, d.to_track_quat('-Z', 'Y').to_euler(), 'CONSTANT')
        cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=F)
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
        sc.eevee.taa_render_samples = 32
        sc.frame_set(F)
        sc.render.filepath = os.path.join(HERE, "renders", f"cover_raw_{nm}.png")
        bpy.ops.render.render(write_still=True)
    log.write("ok\n")
except Exception:
    log.write(traceback.format_exc())
log.close()
