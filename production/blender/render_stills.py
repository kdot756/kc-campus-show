"""Renders chosen frames of the open .blend at low res and builds a numbered contact sheet.
   run-blender.ps1 -Blend ep01.blend -Script render_stills.py -Args "60,180,255"   (frames optional)"""
import sys, os, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "renders", "stills")
os.makedirs(OUT, exist_ok=True)
log = open(os.path.join(HERE, "renders", "stills.log"), "w")
try:
    import bpy
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    frames = [int(x) for x in args[0].split(",")] if args else \
        [60, 180, 255, 300, 380, 520, 640, 720, 780, 820, 860, 920, 985, 1030, 1090, 1210, 1330, 1460, 1575, 1650,
         1693, 1750, 1810, 1835, 1880, 1940, 1980, 2050, 2190]
    sc = bpy.context.scene
    sc.render.resolution_percentage = 30
    if hasattr(sc.eevee, "taa_render_samples"):
        sc.eevee.taa_render_samples = 8
    if hasattr(sc.eevee, "use_raytracing"):
        sc.eevee.use_raytracing = False      # same look as the fast final preset
    ep = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
    OUT = os.path.join(HERE, "renders", "stills" if ep == "ep01" else f"stills_{ep}")
    os.makedirs(OUT, exist_ok=True)
    for f in frames:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(OUT, f"f{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        log.write(f"{f}\n"); log.flush()
    log.write("ok\n")
except Exception:
    log.write(traceback.format_exc())
log.close()
