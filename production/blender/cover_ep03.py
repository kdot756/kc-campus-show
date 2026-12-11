"""EP03 cover pose (full res, not saved): the Fire Elemental towering over KC in the red-strobed stairwell, jaw open,
glaring down into a low lens; KC cowering in the foreground, Wayne unbothered on the stairs behind."""
import sys, os, math, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
log = open(os.path.join(HERE, "renders", "cover_ep03.log"), "w")
try:
    import bpy
    from mathutils import Vector
    from kc import anim as A
    sc = bpy.context.scene
    F = 830                     # KC's shock face (L09), strobes on
    O = bpy.data.objects
    def k(ob, path, v):
        A.key(ob, path, F, v, 'CONSTANT')
    boss = O["Boss"]
    k(boss, "location", (29.9, 2.3, 0.0)); k(boss, "scale", (1.5, 1.5, 1.5))
    for o in [boss] + list(boss.children_recursive):
        o.hide_render = False; o.keyframe_insert("hide_render", frame=F)
    jaw = next(o for o in boss.children_recursive if o.name.lower().endswith("jaw"))
    k(jaw, "rotation_euler", (math.radians(34), 0, 0))
    for nm in ("StairRed0", "StairRed1"):
        A.light_key(O[nm], F, 260, 'CONSTANT')
    # KC faces the lens in shock, arms up, the boss towering behind him; Mir + Michael out of the shot
    for who in ("Mir", "Michael"):
        for o in [O[f"{who}_Root"]] + list(O[f"{who}_Root"].children_recursive):
            o.hide_render = True; o.keyframe_insert("hide_render", frame=F)
    k(O["KC_Root"], "location", (31.15, 0.1, 0)); k(O["KC_Root"], "rotation_euler", (0, 0, math.radians(10)))
    k(O["KC_Torso"], "rotation_euler", (math.radians(-10), 0, 0)); k(O["KC_Head"], "rotation_euler", (math.radians(-8), 0, 0))
    k(O["KC_ArmR"], "rotation_euler", (math.radians(-150), math.radians(25), 0)); k(O["KC_ArmL"], "rotation_euler", (math.radians(-150), math.radians(-25), 0))
    cam = sc.camera
    for nm, pos, tgt, lens in (("A", (30.6, -1.9, 0.5), (30.0, 2.3, 2.6), 15), ("B", (30.4, -1.9, 0.7), (30.0, 2.3, 2.4), 17)):
        d = Vector(tgt) - Vector(pos)
        k(cam, "location", pos); k(cam, "rotation_euler", d.to_track_quat('-Z', 'Y').to_euler())
        cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=F)
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
        sc.eevee.taa_render_samples = 24
        sc.frame_set(F)
        sc.render.filepath = os.path.join(HERE, "renders", f"cover_ep03_raw_{nm}.png")
        bpy.ops.render.render(write_still=True)
    log.write("ok\n")
except Exception:
    log.write(traceback.format_exc())
log.close()
