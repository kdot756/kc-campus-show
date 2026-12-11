"""Render-time-only batching and cover angles for EP15."""
import json
from pathlib import Path

import bpy
from mathutils import Vector

from .render_ep09 import batch_sets
from .sets_ep15 import LOUNGE_NAME, QUAD_NAME
from .util import coll


def batch_scenery(scene):
    batch_sets(scene,(
        ("lounge",LOUNGE_NAME,lambda obj: obj.parent is None),
        ("quad",QUAD_NAME,lambda obj: obj.parent is None),
    ))


def cover(scene,folder,still):
    # Render-only scene. Bound program cameras must not take over the cover pose.
    scene.timeline_markers.clear()
    data=bpy.data.cameras.new("EP15 cover lens")
    data.sensor_fit="VERTICAL"
    data.sensor_height=36
    camera=bpy.data.objects.new("EP15 cover camera",data)
    coll("EP15 cover framing").objects.link(camera)
    camera.rotation_mode="QUATERNION"
    wayne=bpy.data.objects["Wayne_Root"]
    # Leave lower space for the headline while the chase and soda can stay visible.
    for letter,frame,offset,focus,lens in (
        ("A",scene["cover_frame"],(3.52,-2.78,1.26),(-.80,.38,1.02),25),
        ("B",scene["cover_alt_frame"],(.44,-2.28,1.66),(.0,-.10,1.07),45),
    ):
        scene.frame_set(frame)
        org=wayne.matrix_world.translation.copy()
        camera.location=org+Vector(offset)
        camera.rotation_quaternion=(org+Vector(focus)-camera.location).to_track_quat("-Z","Y")
        camera.data.lens=lens
        scene.camera=camera
        still(folder/f"raw-{letter}.png")


def motion(scene,folder,log,intact):
    beats=json.loads(scene["beats"])
    spans=(
        ("Cold open: run-up to side profile",1,91),
        ("Mir to Michael",beats["nickname"]-32,beats["chip_reveal"]+12),
        ("Grab and lounge exit",beats["snatch"]-18,beats["lounge_clear"]+8),
        ("Clip, spill and pulse",beats["clip"]-4,beats["hearts"]+10),
        ("Chase launch",beats["charge"]-38,beats["charge"]+34),
        ("Chase clears right",beats["chase_clear"]-76,beats["chase_clear"]+1),
        ("Mr. M clears the porch door",beats["mr_walk"]-9,beats["porch_dip"]+14),
        ("Textbook contact and resolution",beats["smash"]-20,beats["walk_away"]+14),
    )
    folder.mkdir(parents=True,exist_ok=True)
    batch_scenery(scene)
    scene.render.resolution_percentage=24
    scene.eevee.taa_render_samples=2
    scene.render.image_settings.file_format="JPEG"
    scene.render.image_settings.quality=88
    scene.render.use_file_extension=True
    scene.render.use_overwrite=False
    source_time=Path(bpy.data.filepath).stat().st_mtime_ns
    metadata=[]
    for i,(title,first,until) in enumerate(spans,1):
        out=folder/f"{i:02d}"
        out.mkdir(exist_ok=True)
        pending=[]
        for frame in range(first,until):
            path=out/f"f{frame:04d}.jpg"
            if not intact(path) or path.stat().st_mtime_ns<source_time:
                path.unlink(missing_ok=True)
                pending.append(frame)
        if pending:
            scene.frame_start,scene.frame_end,scene.frame_step=pending[0],until-1,1
            scene.render.filepath=str(out/"f")
            log.write(f"{title}: render {pending[0]} through {until-1}\n")
            bpy.ops.render.render(animation=True)
        if any(not intact(out/f"f{frame:04d}.jpg") for frame in pending):
            raise ValueError(f"Motion review incomplete for {title}.")
        metadata.append(dict(label=title,first=first,until=until,sample_fps=30))
    (folder/"clips.json").write_text(json.dumps(metadata,indent=2)+"\n",encoding="utf-8")
