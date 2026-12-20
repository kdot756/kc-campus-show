import sys, os, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
log = open(os.path.join(HERE, "renders", "speed.log"), "w")
try:
    import bpy
    sc = bpy.context.scene
    ee = sc.eevee
    for label, pct, samples, rt in (("full_rt16", 100, 16, True), ("full_nort16", 100, 16, False), ("p67_rt12", 67, 12, True)):
        sc.render.resolution_percentage = pct
        ee.taa_render_samples = samples
        if hasattr(ee, "use_raytracing"):
            ee.use_raytracing = rt
        sc.frame_set(1210)
        sc.render.filepath = os.path.join(HERE, "renders", f"speed_{label}.png")
        t = time.time(); bpy.ops.render.render(write_still=True); d1 = time.time() - t
        sc.frame_set(1460)
        t = time.time(); bpy.ops.render.render(write_still=False); d2 = time.time() - t
        log.write(f"{label}: {d1:.1f}s then {d2:.1f}s\n"); log.flush()
    log.write("ok\n")
except Exception:
    log.write(traceback.format_exc())
log.close()
