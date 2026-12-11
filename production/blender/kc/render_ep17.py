"""Preview the episode at playback speed and render the two cover poses."""
import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Vector

from .render_ep09 import batch_sets
from .sets_ep17 import NAMES
from .util import coll


def batch_scenery(scene):
    batch_sets(scene,tuple((key,label,lambda obj: obj.parent is None) for key,label in NAMES.items()))


def cover(scene,folder,still):
    scene.timeline_markers.clear()
    data = bpy.data.cameras.new("Shadow League portrait cover lens")
    data.sensor_fit = "VERTICAL"
    data.sensor_height = 36
    camera = bpy.data.objects.new("Shadow League portrait cover",data)
    coll("EP17 cover framing").objects.link(camera)
    camera.rotation_mode = "QUATERNION"
    scene.frame_set(scene["cover_frame"])
    root = bpy.data.objects["KC_Root"].matrix_world.translation.copy()
    for letter,frame,position,target,lens in (
        ("A",scene["cover_frame"],root+Vector((.96,-2.45,1.74)),root+Vector((.14,.02,1.27)),37.0),
        ("B",scene["cover_alt_frame"],(25.05,-.39,1.82),(26.02,1.75,1.56),33.0),
    ):
        scene.frame_set(frame)
        camera.location = position
        camera.rotation_quaternion = (Vector(target)-camera.location).to_track_quat("-Z","Y")
        camera.data.lens = lens
        scene.camera = camera
        still(folder/f"raw-{letter}.png")


def motion(scene,folder,log,intact):
    b = json.loads(scene["beats"])
    spans = (
        ("Windup and rewind",94,148),
        ("Wayne's Cheetos and dorm exit",b["snack_bite"]-8,510),
        ("Thrown controller, sidestep and drywall",b["stand"]-6,b["wall_hit"]+25),
        ("KC slams the dorm door",b["door_slam"]-14,796),
        ("The shadow controller changes hands",b["snatch"]-16,b["snatch"]+18),
        ("Plug, Start and the three-person TV vortex",b["plug"]-4,b["void_land"]+7),
        ("Purple fastball misses the helmet",b["pitch_fire"]-5,b["pitch_gone"]+5),
        ("Michael dives safely back to second",b["dive"]-3,b["safe"]+8),
        ("The swing, roof break and return",b["quiet"]+1,b["dust_end"]+3),
        ("Michael taps KC with his controller",b["bonk_kc"]-12,b["bonk_kc"]+10),
        ("KC and Michael stop Mir's rant",b["double_bonk"]-8,b["black"]),
    )
    folder.mkdir(parents=True,exist_ok=True)
    batch_scenery(scene)
    scene.render.resolution_percentage = 24
    scene.eevee.taa_render_samples = 2
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 88
    scene.render.use_file_extension = True
    scene.render.use_overwrite = False
    source = Path(bpy.data.filepath)
    source_time = source.stat().st_mtime_ns
    metadata = []
    for index,(title,first,until) in enumerate(spans,1):
        out = folder/f"{index:02d}"
        out.mkdir(exist_ok=True)
        paths = [out/f"f{f:04d}.jpg" for f in range(first,until)]
        pending = []
        for f,path in zip(range(first,until),paths):
            if not intact(path) or path.stat().st_mtime_ns<source_time:
                path.unlink(missing_ok=True)
                pending.append(f)
        if pending:
            scene.frame_start,scene.frame_end,scene.frame_step = pending[0],until-1,1
            scene.render.filepath = str(out/"f")
            log.write(f"{title}: {pending[0]} through {until-1}\n")
            bpy.ops.render.render(animation=True)
        if not all(intact(path) for path in paths):
            raise RuntimeError(f"Motion review incomplete for {title}.")
        metadata.append(dict(label=title,first=first,until=until,sample_fps=30))
    (folder/"clips.json").write_text(json.dumps(metadata,indent=2)+"\n",encoding="utf-8")
    (folder/"scene.sha256").write_text(hashlib.sha256(source.read_bytes()).hexdigest()+"\n",encoding="utf-8")
