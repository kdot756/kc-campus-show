"""EP02 cover pose (full res, not saved): a huge mutated pizza-roll goblin on the ping-pong table glaring into the lens,
jaw open, green radioactive glow, the chained microwave behind it, Mir + KC recoiling at the edges."""
import sys, os, math, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
log = open(os.path.join(HERE, "renders", "cover_ep02.log"), "w")
try:
    import bpy
    from mathutils import Vector
    from kc import anim as A, props_ep02 as Q
    from kc.util import coll
    sc = bpy.context.scene
    F = 960
    sc.frame_set(F)
    O = bpy.data.objects
    big = Q.dough_goblin(coll("FX"), "BigGob", (0.75, 0.62, 0.77), scale=3.8, seed=9)
    big["root"].rotation_euler.z = math.radians(170)
    big["jaw"].rotation_euler.x = math.radians(38)
    for k, lg in enumerate(big["legs"]):
        lg.rotation_euler.x = math.radians(25 if k % 2 else -25)
    A.light_key(O["GreenGlow"], F, 380, 'CONSTANT')
    cam = sc.camera
    for nm, pos, tgt, lens in (("A", (0.95, 1.95, 1.08), (0.72, 0.4, 1.02), 24), ("B", (1.15, 1.85, 0.9), (0.7, 0.3, 1.08), 19)):
        d = Vector(tgt) - Vector(pos)
        A.key(cam, "location", F, pos, 'CONSTANT'); A.key(cam, "rotation_euler", F, d.to_track_quat('-Z', 'Y').to_euler(), 'CONSTANT')
        cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=F)
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
        sc.eevee.taa_render_samples = 24
        sc.frame_set(F)
        sc.render.filepath = os.path.join(HERE, "renders", f"cover_ep02_raw_{nm}.png")
        bpy.ops.render.render(write_still=True)
    log.write("ok\n")
except Exception:
    log.write(traceback.format_exc())
log.close()
