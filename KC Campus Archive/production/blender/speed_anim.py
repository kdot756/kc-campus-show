import sys, os, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
log = open(os.path.join(HERE, "renders", "speed_anim.log"), "w")
try:
    import bpy
    sc = bpy.context.scene
    ee = sc.eevee
    ee.taa_render_samples = 10
    ee.use_raytracing = False
    if hasattr(ee, "use_fast_gi"): ee.use_fast_gi = False
    for o in sc.objects:
        if o.type == 'LIGHT' and o.data.type == 'AREA':
            o.data.use_shadow = False
    sc.render.resolution_percentage = 67
    sc.frame_start, sc.frame_end = 1200, 1211
    sc.render.filepath = os.path.join(HERE, "renders", "anim_test", "f####")
    sc.render.image_settings.file_format = 'PNG'
    t = time.time()
    bpy.ops.render.render(animation=True)
    log.write(f"12 frames in {time.time() - t:.1f}s -> {(time.time() - t) / 12:.2f}s/frame (10 samples, area shadows off)\n")
    log.write("ok\n")
except Exception:
    log.write(traceback.format_exc())
log.close()
