import sys, os, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
log = open(os.path.join(HERE, "renders", "light_test.log"), "w")
try:
    import bpy
    sc = bpy.context.scene
    ee = sc.eevee
    sc.render.resolution_percentage = 34
    sc.frame_set(1003)
    for label, rt, gi, samples, extra in (("A_rtoff", False, True, 10, None), ("B_rton", True, True, 10, None),
                                           ("C_rtoff_nogi", False, False, 10, None), ("D_rtoff_s24", False, True, 24, None),
                                           ("E_rtoff_noshadowjitter", False, True, 10, "soft")):
        ee.taa_render_samples = samples
        if hasattr(ee, "use_raytracing"): ee.use_raytracing = rt
        if hasattr(ee, "use_fast_gi"): ee.use_fast_gi = gi
        if extra == "soft":
            for l in bpy.data.lights:
                if hasattr(l, "use_shadow_jitter"): l.use_shadow_jitter = True
                if hasattr(l, "shadow_jitter_overblur"): l.shadow_jitter_overblur = 10
        sc.render.filepath = os.path.join(HERE, "renders", f"light_{label}.png")
        t = time.time(); bpy.ops.render.render(write_still=True)
        log.write(f"{label} {time.time() - t:.1f}s\n"); log.flush()
    log.write("ok\n")
except Exception:
    log.write(traceback.format_exc())
log.close()
