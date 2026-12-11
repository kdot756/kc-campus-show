
"""EP14 scene batching, native-size covers, and continuous motion review."""

import json
from pathlib import Path

import bpy
from mathutils import Vector

from .render_ep09 import batch_sets
from .sets_ep04 import light
from .sets_ep14 import KITCHEN_NAME, LOUNGE_NAME
from .util import coll


def batch_scenery(scene):
    batch_sets(scene,(
        ("lounge",LOUNGE_NAME,lambda ob: ob.parent is None),
        ("kitchen",KITCHEN_NAME,lambda ob: ob.parent is None),
    ))


def cover(scene,folder,still):
    key=coll("Cover face fill")
    light(key,"Barnaby cover gentle softbox",(.73,-.96,3.28),(.16,2.16,1.85),193,3.95,(.98,.90,.71))
    light(key,"Cover lime practical", (1.98,2.21,2.34),(.29,2.20,2.11),123,2.75,(.35,1.,.60))
    camera_data=bpy.data.cameras.new("Cover portrait lens")
    camera_data.sensor_fit="VERTICAL"
    camera_data.sensor_height=36
    camera=bpy.data.objects.new("EP14 Cover framing", camera_data)
    key.objects.link(camera)
    camera.rotation_mode="QUATERNION"
    for letter,frame,position,target,lens in (
        ("A",scene["cover_frame"],(1.17,-1.91,1.42),(.19,2.10,1.75),36),
        ("B",scene["cover_alt_frame"],(-.20,-1.41,1.75),(.01,1.98,1.48),34),
    ):
        scene.frame_set(frame)
        scene.camera=camera
        camera.location=position
        camera.rotation_quaternion=(Vector(target)-camera.location).to_track_quat("-Z","Y")
        camera.data.lens=lens
        still(folder/f"raw-{letter}.png")


def motion(scene,folder,log,intact):
    markers = {m.name: m.frame for m in scene.timeline_markers if m.name.startswith("Beat · ")}
    plan = json.loads((Path(__file__).resolve().parents[3]/"Audio"/"EP14"/"timeline.json").read_text(encoding="utf-8"))
    rows,b = plan["lines"],plan["beats"]
    segments=(
        ("Lounge exit",rows[6]["f0"],rows[6]["f1"]),
        ("Iron seat through the surge",b["iron_set"]-12,rows[8]["f0"]),
        ("Pour and cinnamon",b["pour"]-10,b["dust"]+13),
        ("Cook-off handoff",b["lid_open"]-6,rows[13]["f0"]),
        ("Mr. M mug and exit",b["mug_sip"]-15,b["mr_clear"]+6),
    )
    folder.mkdir(parents=True,exist_ok=True)
    batch_scenery(scene)
    scene.render.resolution_percentage=24
    scene.eevee.taa_render_samples=2
    scene.render.image_settings.file_format="JPEG"
    scene.render.image_settings.quality=88
    scene.render.use_file_extension=True
    clip_info=[]
    for i,(label,first,until) in enumerate(segments,1):
        out=folder/f"{i:02d}"
        out.mkdir(exist_ok=True)
        scene.frame_start,scene.frame_end,scene.frame_step=first,until-1,2
        scene.render.filepath=str(out/"f")
        log.write(f"{label} {first}–{until-1}\n")
        bpy.ops.render.render(animation=True)
        files=[out/f"f{f:04d}.jpg" for f in range(first,until,2)]
        if any(not intact(path) for path in files):
            raise RuntimeError(f"{label} motion renders are incomplete")
        clip_info.append({"label":label,"first":first,"until":until,"sample_fps":15})
    (folder/"clips.json").write_text(json.dumps(clip_info,indent=2)+"\n",encoding="utf-8")
