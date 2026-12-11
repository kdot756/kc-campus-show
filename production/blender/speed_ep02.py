import sys, os, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
log = open(os.path.join(HERE, "renders", "speed_ep02.log"), "w")
try:
    import bpy
    sc = bpy.context.scene
    ee = sc.eevee
    ee.taa_render_samples = 10
    ee.use_raytracing = False
    if hasattr(ee, "use_fast_gi"): ee.use_fast_gi = False
    sc.render.resolution_percentage = 67
    def timeit(label, frames=(1200, 1201, 1202)):
        ts = []
        for f in frames:
            sc.frame_set(f); t = time.time(); bpy.ops.render.render(write_still=False); ts.append(time.time() - t)
        log.write(f"{label}: {', '.join(f'{x:.1f}' for x in ts)}\n"); log.flush()
    timeit("base")
    lc = bpy.context.view_layer.layer_collection
    def find(l, name):
        if l.name == name: return l
        for c in l.children:
            r = find(c, name)
            if r: return r
    for n in ("Set_Office", "Light_Office"):
        lco = find(lc, n)
        if lco: lco.exclude = True
    timeit("office excluded")
    n_lights = len([o for o in sc.objects if o.type == 'LIGHT'])
    for o in sc.objects:
        if o.type == 'LIGHT' and o.data.type == 'AREA':
            o.data.use_shadow = False
    timeit(f"area shadows off ({n_lights} lights)")
    for attr, v in (("shadow_ray_count", 1), ("shadow_step_count", 4), ("shadow_resolution_scale", 0.5)):
        if hasattr(ee, attr): setattr(ee, attr, v)
    timeit("cheaper shadows")
    ee.taa_render_samples = 6
    timeit("6 samples")
    sc.render.filepath = os.path.join(HERE, "renders", "speed_fast.png"); bpy.ops.render.render(write_still=True)
    log.write("ok\n")
except Exception:
    log.write(traceback.format_exc())
log.close()
