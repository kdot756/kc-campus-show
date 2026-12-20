"""Preview stills for intro_s<n>.blend: one per shot (mid frame) or the frames given.
blender -b intro_s1.blend -P intro_stills.py -- [frames...]   ->  renders/INTRO_S<n>/stills/fNNNN.jpg  (540x960, 6 samples)"""
import bpy, json, sys
from pathlib import Path
sc = bpy.context.scene; ep = sc.get('episode', 'INTRO'); out = Path(bpy.data.filepath).parent / 'renders' / ep / 'stills'; out.mkdir(parents=True, exist_ok=True)
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
frames = [int(a) for a in args] or [(s['f0'] + s['f1']) // 2 for s in json.loads(sc['shots'])]
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 50
sc.eevee.taa_render_samples = 6; sc.render.image_settings.file_format = 'JPEG'
for f in frames:
    sc.frame_set(f); sc.render.filepath = str(out / f'f{f:04d}.jpg'); bpy.ops.render.render(write_still=True)
print('STILLS', frames)
