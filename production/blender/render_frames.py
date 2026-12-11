"""Renders the animation to frames/f0001.png ... at 720x1280 (upscaled to 1080x1920 at encode time).
Resumable: frames already on disk are skipped. Optional args: "start,end".
   run-blender.ps1 -Blend ep01.blend -Script render_frames.py [-Args "1,2216"]"""
import sys, os, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
log = open(os.path.join(HERE, "renders", "render_frames.log"), "a")
try:
    import bpy
    sc = bpy.context.scene
    ep = os.path.splitext(os.path.basename(bpy.data.filepath))[0]           # ep01 / ep02 ...
    OUT = os.path.join(HERE, "frames_v2" if ep == "ep01" else f"frames_{ep}")
    os.makedirs(OUT, exist_ok=True)
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    rng_args = [a_ for a_ in args if "," in a_]
    f0, f1 = (int(x) for x in rng_args[0].split(",")) if rng_args else (sc.frame_start, sc.frame_end)
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 67
    # FAST preset (EP02+): no raytracing (also stops emissive windows flickering), 10 samples. "draft" = 33% for review.
    draft = "draft" in args
    if draft:
        sc.render.resolution_percentage = 34
        OUT = OUT + "_draft"; os.makedirs(OUT, exist_ok=True)
    sc.eevee.taa_render_samples = 4 if draft else int(sc.get("fast_samples", 10))
    if hasattr(sc.eevee, "use_raytracing"):
        sc.eevee.use_raytracing = False
    sc.render.image_settings.file_format = 'PNG'
    t0 = time.time(); n = 0
    for f in range(f0, f1 + 1):
        path = os.path.join(OUT, f"f{f:04d}.png")
        if os.path.exists(path) and os.path.getsize(path) > 1000:
            continue
        sc.frame_set(f)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        n += 1
        if n % 25 == 0:
            el = time.time() - t0
            log.write(f"frame {f}  {n} done  {el / n:.1f}s/frame  ~{(f1 - f) * el / n / 60:.0f} min left\n"); log.flush()
    log.write(f"DONE {f0}-{f1} in {(time.time() - t0) / 60:.1f} min\n")
except Exception:
    log.write(traceback.format_exc())
log.close()
