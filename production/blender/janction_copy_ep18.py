"""Save a render-only copy of the verified EP18 scene for JANCTION Render.

The copy opens on the story scene (not the edit), renders 1080x1920 at 100 %
with the episode's own engine, and keeps every camera marker, so the cloud
render returns the same source frames the local batches made.
usage: blender -b <polished.blend> -P janction_copy_ep18.py -- <eevee samples>
Writes renders/EP18/Janction/EP18-story-render.blend (+ .json summary).
"""
import json
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from edit_ep18 import SOURCE_NAME
from kc.render_ep18 import batch_scenery

samples = sys.argv[sys.argv.index("--") + 1]
folder = HERE / "renders" / "EP18" / "Janction"
folder.mkdir(parents=True, exist_ok=True)
out = str(folder / "EP18-story-render.blend")
src = bpy.data.scenes[SOURCE_NAME]
bpy.context.window.scene = src
batch_scenery(src)
r = src.render
r.use_sequencer = False
r.use_compositing = False
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 30
if r.engine.startswith("BLENDER_EEVEE"):
    src.eevee.taa_render_samples = int(samples)
src.frame_start = 1
bpy.ops.file.pack_all()
info = dict(scene=src.name, engine=r.engine, frames=[src.frame_start, src.frame_end],
            samples=src.eevee.taa_render_samples, markers=sum(1 for m in src.timeline_markers if m.camera),
            camera=src.camera.name if src.camera else None)
Path(out).with_suffix(".json").write_text(json.dumps(info, indent=1))
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True, compress=True)
