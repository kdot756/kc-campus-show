# Quick 5 s sample renderer (derived from /workspace/kc-renders/diag/sample35v4/render.py). Preview quality only: 50% resolution, 6 samples.
# Run on a COPY of the blend, 3 processes in parallel on consecutive frame ranges, always niced:
#   nice -n 10 timeout 60m blender -b <copy>.blend --gpu-backend opengl -P sample-render.py -- <f0> <f1>
# Set OUT to a folder you made (e.g. /workspace/kc-renders/diag/sampleNN). Skips frames already rendered, so it can be re-run.
import bpy, sys, os
OUT = os.environ.get('KC_SAMPLE_OUT', os.path.join(os.path.dirname(bpy.data.filepath) or '.', 'renders-local-sample'))
a = sys.argv[sys.argv.index('--') + 1:]; f0, f1 = int(a[0]), int(a[1])
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; sc.render.resolution_percentage = 50; sc.eevee.taa_render_samples = 6
for f in range(f0, f1):
    out = os.path.join(OUT, 'f%04d.png' % f)
    if os.path.exists(out) and os.path.getsize(out) > 1000: continue
    sc.frame_set(f); sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
