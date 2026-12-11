"""Consistent scenery batching, motion checks and cover cameras for EP18."""
import json
from pathlib import Path

import bpy
from mathutils import Vector

from .render_ep09 import batch_sets


def batch_scenery(scene):
    scene["set_windows"]=json.dumps({"lounge":[(1,scene.frame_end+1)],"outside":[(1,scene.frame_end+1)]})
    batch_sets(scene,(
        ("lounge","01 Miller Hall common lounge",lambda ob: ob.parent is None and ob.animation_data is None),
        ("outside","02 Oakridge State through the windows",lambda ob: ob.parent is None and ob.animation_data is None),
    ))


def cover(scene,folder,still):
    batch_scenery(scene)
    cam_data=bpy.data.cameras.new("EP18 cover lens")
    cam=bpy.data.objects.new("EP18 cover camera",cam_data)
    scene.collection.objects.link(cam)
    for letter, frame, position, target, lens in (
        ("A",scene["cover_frame"],(.12,-2.50,1.23),(.57,.95,1.85),36),
        ("B",scene["cover_alt_frame"],(3.43,1.45,1.61),(3.83,3.97,1.32),47),
    ):
        scene.frame_set(frame)
        scene.camera=cam
        cam.location=position
        cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
        cam.data.lens=lens
        still(folder/f"raw-{letter}.png")


def motion(scene,folder,log,intact):
    folder.mkdir(exist_ok=True)
    b=json.loads(scene["beats"])
    ranges=[
        ("Caldie's Burna Mode cold open",1,97,2),
        ("The door opens and Caldie steps in",b["entry_open"]-5,b["room_clear"]+14,2),
        ("Handheld set-down and charger contact",b["switch_set"]-20,b["phone_plug"]+16,2),
        ("First can pickup, sip and Mir's scoot",b["can_one"]-10,b["mir_clear"]+17,2),
        ("Second drink and the handheld pickup",b["can_two"]-10,b["sit"]+11,2),
        ("Caldie's first loss",b["first_hit"]-26,b["first_game"]+25,2),
        ("Steam, ignition and furniture lift",b["steam"]-8,b["quake"]+64,2),
        ("Michael dives under the cushion",b["duck"]-12,b["shelter"]+16,2),
        ("KC smacks Mir",b["smack"]-13,b["smack"]+18,1),
        ("KC walks off the platform",b["walkoff"]+10,b["furniture_home"]+12,2),
        ("Caldie unplugs and clears the doorway",b["phone_unplug"]-12,b["exit_clear"]+10,2),
    ]
    draw_motion(scene,folder,log,intact,ranges)


def final_motion(scene,folder,log,intact):
    folder.mkdir(exist_ok=True)
    b=json.loads(scene["beats"])
    scenes=json.loads(scene["shots"])
    kc_line=next(row["f0"] for row in scenes if row["line"]=="L13")
    ranges=[
        ("Knock first, then open the door",b["knock"]-4,b["knock"]+37,2),
        ("Caldie settles with the handheld in frame",b["sit"]-21,b["sit"]+25,2),
        ("The table and Burna Mode lift",b["lift"]-6,b["quake"]+23,2),
        ("Michael dodges the flying cushion",b["duck"]-5,b["cushion_pass"]+13,2),
        ("KC's strained reaction and controller",kc_line+14,kc_line+89,3),
        ("The winner reads and the furniture lands",b["final_game"]-11,b["furniture_home"]+8,2),
    ]
    draw_motion(scene,folder,log,intact,ranges)


def draw_motion(scene,folder,log,intact,ranges):
    (folder/"spans.json").write_text(json.dumps(ranges,indent=2)+"\n",encoding="utf-8")
    batch_scenery(scene)
    scene.render.resolution_percentage=32
    scene.render.image_settings.file_format="JPEG"
    scene.render.image_settings.quality=90
    scene.eevee.taa_render_samples=3
    scene.render.filepath=str(folder/"f")
    scene.render.use_overwrite=False
    scene.render.use_file_extension=True
    for name,first,last,step in ranges:
        required=tuple(range(first,last+1,step))
        missing=[f for f in required if not intact(folder/f"f{f:04d}.jpg")]
        if missing:
            scene.frame_start,scene.frame_end,scene.frame_step=missing[0],required[-1],step
            bpy.ops.render.render(animation=True)
        if any(not intact(folder/f"f{f:04d}.jpg") for f in required):
            raise ValueError(f"Incomplete motion span: {name}")
        log.write(f"OK {name}: {first} to {last}, step {step}\n")


def finish_camera_recheck(scene,folder,log,intact):
    report=folder.parent/"preview-camera-change.json"
    change=json.loads(report.read_text(encoding="utf-8-sig"))
    import hashlib
    with Path(bpy.data.filepath).open("rb") as asset:
        if hashlib.file_digest(asset,"sha256").hexdigest()!=change["currentScene"]:
            raise ValueError("The motion recheck must use the saved insert revision.")
    spans=json.loads((folder/"spans.json").read_text(encoding="utf-8"))
    revised=[s for s in json.loads(scene["shots"]) if s["preset"].startswith(change["changedShotPreset"])]
    batch_scenery(scene)
    scene.render.resolution_percentage=32
    scene.render.image_settings.file_format="JPEG"
    scene.render.image_settings.quality=90
    scene.eevee.taa_render_samples=3
    scene.render.filepath=str(folder/"f")
    scene.render.use_overwrite=True
    for name,first,last,step in spans:
        for shot in revised:
            render=[f for f in range(first,last+1,step) if shot["f0"]<=f<shot["f1"]]
            if not render:
                continue
            scene.frame_start,scene.frame_end,scene.frame_step=render[0],render[-1],step
            bpy.ops.render.render(animation=True)
            if any(not intact(folder/f"f{f:04d}.jpg") for f in render):
                raise RuntimeError(f"Missing revised motion pictures for {name}.")
            log.write(f"Confirmed {len(render)} updated insert pictures: {render[0]}–{render[-1]}\n")
