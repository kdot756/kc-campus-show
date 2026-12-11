"""Render the two episode cover poses and short, continuous motion checks."""
import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Vector

from .render_ep09 import batch_sets
from .sets_ep16 import DORM_NAME, FIELD_NAME
from .util import coll


def batch_scenery(scene):
    batch_sets(scene,(
        ("dorm",DORM_NAME,lambda obj: obj.parent is None),
        ("field",FIELD_NAME,lambda obj: obj.parent is None),
    ))


def cover(scene,folder,still):
    scene.timeline_markers.clear()
    data=bpy.data.cameras.new("EP16 portrait cover lens")
    data.sensor_fit="VERTICAL"
    data.sensor_height=36
    camera=bpy.data.objects.new("EP16 portrait cover camera",data)
    coll("EP16 cover framing").objects.link(camera)
    camera.rotation_mode="QUATERNION"
    for label,frame,position,target,lens in (
        ("A",scene["cover_frame"],(1.82,1.45,1.67),(-.07,.18,1.02),34.0),
        ("B",scene["cover_alt_frame"],(-4.66,-.52,1.61),(-3.12,.76,.88),38.0),
    ):
        scene.frame_set(frame)
        camera.location=position
        camera.rotation_quaternion=(Vector(target)-camera.location).to_track_quat("-Z","Y")
        camera.data.lens=lens
        scene.camera=camera
        still(folder/f"raw-{label}.png")


def motion(scene,folder,log,intact):
    b=json.loads(scene["beats"])
    spans=(
        ("The cold-open curve, swing and home run",1,164),
        ("Coach clears the dugout and Michael sits",b["coach_walk"]-3,b["coach_exit"]+4),
        ("Wayne takes a bite, then exits the dorm",b["bite"]-14,b["wayne_exit"]+4),
        ("Mir calls Michael Urkle and goes to work",b["nick6"]-9,b["cap_off"]+16),
        ("Mir hands the finished bat to Michael",b["mir_handoff"]-20,b["mir_handoff"]+26),
        ("Three games, three home runs",b["drive_start1"],b["home_run3"]+2),
        ("Terry and Michael dap",b["dap"]-16,b["dap"]+24),
        ("Mir and Michael at the rail",b["nick12"]-14,b["lean"]+12),
        ("Michael hands the bat to Coach",b["confession_walk"]-2,b["coach_handoff"]+27),
        ("Whistle and sprint",b["whistle"]-8,b["sprint_clear"]+3),
        ("Coach breaks the bat",b["snap"]-4,b["scraps"]+22),
    )
    folder.mkdir(parents=True,exist_ok=True)
    batch_scenery(scene)
    scene.render.resolution_percentage=24
    scene.eevee.taa_render_samples=2
    scene.render.image_settings.file_format="JPEG"
    scene.render.image_settings.quality=88
    scene.render.use_file_extension=True
    scene.render.use_overwrite=False
    source=Path(bpy.data.filepath)
    source_time=source.stat().st_mtime_ns
    source_hash=hashlib.sha256(source.read_bytes()).hexdigest()
    metadata=[]
    for index,(title,first,until) in enumerate(spans,1):
        out=folder/f"{index:02d}"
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
    (folder/"scene.sha256").write_text(source_hash+"\n",encoding="utf-8")