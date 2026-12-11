"""Render contiguous 15 fps windows for the EP21 motion review."""
import json
import sys
from pathlib import Path

import bpy

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from kc.render_ep21 import batch_scenery

scene=bpy.context.scene
folder=HERE/"renders"/"EP21"/"motion-preview"
b=json.loads(scene["beats"])
spans=(
    ("Mir clears the doorway",b["mir_entry"]+15,b["mir_clear"]-8),
    ("Mir plugs in the booster",b["plug_in"]-12,b["surge"]+11),
    ("The Sentinel drops the F stamp",b["stamp_hit"]-20,b["stamp_hit"]+15),
    ("The textbook desk strike",b["book_slam"]-14,b["book_slam"]+16),
    ("KC runs and pulls the Lab 4 plug",b["kc_run"],b["burst"]+15),
    ("Michael gathers his handbook",b["handbook_grab"]-12,b["handbook_grab"]+17),
)
folder.mkdir(parents=True,exist_ok=True)
batch_scenery(scene)
scene.render.resolution_percentage=29
scene.eevee.taa_render_samples=3
scene.render.image_settings.file_format="JPEG"
scene.render.image_settings.quality=88
scene.render.use_file_extension=True
scene.render.use_overwrite=True
for i,(name,start,stop) in enumerate(spans,1):
    root=folder/f"{i:02}"
    root.mkdir(exist_ok=True)
    scene.frame_start,scene.frame_end,scene.frame_step=start,stop,2
    scene.render.filepath=str(root/"f")
    bpy.ops.render.render(animation=True)
    for f in range(start,stop+1,2):
        if (root/f"f{f:04}.jpg").stat().st_size<1000:
            raise ValueError(f"Missing or incomplete {name} at {f}")
(folder/"motion.json").write_text(json.dumps(spans,indent=2),encoding="utf-8")
