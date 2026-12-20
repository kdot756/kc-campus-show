"""Build the packed EP21 scene with the locked production WAVs and rotating shot cameras."""
import hashlib
import json
import sys
import traceback
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
AUDIO = ROOT/"Audio"/"EP21"
REPORT = HERE/"renders"/"EP21"
SCRIPT = ROOT/"Scripts"/"ep21_the_midterm_all_nighter_KC.md"
sys.path.insert(0,str(HERE))

from ep12 import scene_audio
from kc import acting_ep21, camera_ep21, effects_ep21, props_ep21, sets, sets_ep21
from kc.acting_ep12 import add_armatures
from kc.util import coll


def build():
    timeline_path=AUDIO/"timeline.json"
    plan=json.loads(timeline_path.read_text(encoding="utf-8"))
    rows,beats,end=(plan[key] for key in ("lines","beats","end"))
    assert plan["fps"]==30 and len(rows)==19 and end-1+8<=170*30

    def line(number, phase=0):
        row=rows[number-1]
        return row["f0"]+round((row["f1"]-row["f0"])*phase)

    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob,do_unlink=True)
    scene=bpy.context.scene
    scene.name="EP21 - The Midterm All-Nighter"
    scene["episode_id"]="EP21"
    scene["episode_revision"]=5
    scene["script_sha256"]=hashlib.sha256(SCRIPT.read_bytes()).hexdigest()
    scene["timeline_sha256"]=hashlib.sha256(timeline_path.read_bytes()).hexdigest()
    scene["visible_cast_limit"]=5
    scene.frame_start,scene.frame_end=1,end-1
    sets.world_and_render(scene,30)
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    scene.view_settings.exposure=.21
    background=scene.world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value=(.28,.38,.59,1)
    background.inputs["Strength"].default_value=.43
    scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage=1080,1920,100
    scene.render.dither_intensity=0
    scene.render.threads_mode,scene.render.threads="FIXED",6
    scene.eevee.use_raytracing=False
    scene.eevee.use_fast_gi=False
    scene.eevee.taa_render_samples=16
    bpy.context.view_layer.update()

    room=sets_ep21.build()
    cast=acting_ep21.cast_assets()
    props=props_ep21.build(coll("21 Hero props"),cast)
    visibility=acting_ep21.blocking(scene,cast,room,line,beats,end)
    acting_ep21.props(scene,cast,props,line,beats,end)
    add_armatures(cast,scene)
    acting_ep21.faces(cast,plan,AUDIO)
    sentinel=effects_ep21.build(scene,props,beats,end,sets_ep21.SOCKET)
    shots=camera_ep21.build(scene,cast,rows,beats,end)
    scene_audio(scene,plan,AUDIO,"EP21")
    for name,frame in beats.items():
        scene.timeline_markers.new("Beat - "+name.replace("_"," "),frame=frame)
    scene["shots"]=json.dumps(shots)
    scene["beats"]=json.dumps(beats)
    scene["visibility"]=json.dumps(visibility)
    scene["props"]=json.dumps({key:(value.root if hasattr(value,"root") else value).name
                                for key,value in props.items()})
    scene["sentinel_root"]=sentinel[0].name
    scene["cover_frame"]=21
    scene["cover_alt_frame"]=beats["stamp_hit"]-18
    scene["review_frames"]=json.dumps(sorted({(s["f0"]+s["f1"]-1)//2 for s in shots} |
        {1,beats["plug_in"],beats["stamp_hit"],beats["book_slam"],beats["unplug"],beats["handbook_grab"],
         beats["pizza_reveal"],beats["phone_up"]}))
    scene.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.region_3d.view_perspective="CAMERA"
                area.spaces.active.overlay.show_overlays=False
    scene.render.image_settings.file_format="PNG"
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"ep21.blend"))
    print(f"Built EP21: {end-1} frames, {len(shots)} cuts, {len(cast)} returning rigs, {len(scene.objects)} objects.")
    (REPORT/"build.log").write_text(f"OK: {end-1} frames, {len(shots)} cuts, {len(rows)} lines.\n",encoding="utf-8")


REPORT.mkdir(parents=True,exist_ok=True)
try:
    build()
except Exception:
    (REPORT/"build.log").write_text(traceback.format_exc(),encoding="utf-8")
    raise
