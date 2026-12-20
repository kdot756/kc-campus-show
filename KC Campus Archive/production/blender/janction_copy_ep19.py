"""Save a packed, render-only copy of ep19.blend for JANCTION Render (1080x1920, EEVEE 16 samples)."""
import json
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
folder = HERE/"renders"/"EP19"/"Janction"
folder.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
r = scene.render
r.use_sequencer = False
r.use_compositing = False
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 30
scene.eevee.taa_render_samples = 16
r.image_settings.file_format = "PNG"
bpy.ops.file.pack_all()
out = folder/"EP19-render.blend"
(folder/"EP19-render.json").write_text(json.dumps(dict(
    scene=scene.name, engine=r.engine, frames=[scene.frame_start, scene.frame_end],
    samples=scene.eevee.taa_render_samples, markers=sum(1 for m in scene.timeline_markers if m.camera)), indent=1))
bpy.ops.wm.save_as_mainfile(filepath=str(out), copy=True, compress=True)
