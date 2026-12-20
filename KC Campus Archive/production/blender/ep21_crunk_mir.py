"""Build Crunk Mir as a packed, separately versioned Episode 21 Blender scene."""
import hashlib
import json
import sys
import traceback
from pathlib import Path

import bpy

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
AUDIO=ROOT/"Audio"/"EP21"/"CrunkMir"
REPORT=HERE/"renders"/"EP21"/"CrunkMir"
SCRIPT=ROOT/"Scripts"/"ep21_crunk_mir_KC.md"
sys.path.insert(0,str(HERE))

from ep12 import scene_audio
from kc.acting_ep12 import add_armatures
from kc import acting_ep21_crunk as acting, assets_ep21_crunk as asset, camera_ep21_crunk as camera
from kc import effects_ep21_crunk as effects, sets
from kc.util import coll


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    plan_file=AUDIO/"timeline.json"
    plan=json.loads(plan_file.read_text(encoding="utf-8"))
    rows,b,end=(plan[k] for k in ("lines","beats","end"))
    assert plan["fps"]==30 and len(rows)==16 and end-1+8<=5100
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj,do_unlink=True)
    scene=bpy.context.scene
    scene.name="EP21 - Crunk Mir"
    scene["episode_id"]="EP21"
    scene["edition"]="CrunkMir"
    scene["episode_revision"]=7
    scene["script_sha256"]=sha(SCRIPT)
    scene["timeline_sha256"]=sha(plan_file)
    scene.frame_start,scene.frame_end=1,end-1
    sets.world_and_render(scene,30)
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    scene.view_settings.exposure=.20
    bg=scene.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value=(.29,.35,.64,1)
    bg.inputs["Strength"].default_value=.37
    scene.render.use_sequencer=False
    scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage=1080,1920,100
    scene.render.dither_intensity=0
    scene.render.threads_mode,scene.render.threads="FIXED",6
    scene.eevee.use_raytracing=False
    scene.eevee.use_fast_gi=False
    scene.eevee.taa_render_samples=16

    room=asset.room()
    cast=asset.wardrobe()
    props=asset.props_for(coll("21 Visible story props"),cast)
    visibility=acting.block(scene,cast,room,props,plan)
    acting.props(scene,cast,props,plan)
    add_armatures(cast,scene)
    acting.faces(cast,plan,AUDIO)
    effects.build(scene,cast,room,props,plan)
    shots=camera.build(scene,cast,plan)
    scene_audio(scene,plan,AUDIO,"EP21")
    for key,f in b.items():
        scene.timeline_markers.new("Beat - "+key.replace("_"," "),frame=f)
    scene["shots"]=json.dumps(shots)
    scene["beats"]=json.dumps(b)
    scene["visibility"]=json.dumps(visibility)
    scene["props"]=json.dumps({key:(prop.root if hasattr(prop,"root") else prop).name for key,prop in props.items()})
    scene["contacts"]=json.dumps({key:obj.history for key,obj in props.items() if hasattr(obj,"history")})
    scene["review_frames"]=json.dumps(sorted({(x["f0"]+x["f1"]-1)//2 for x in shots}|
        {1,b["phone_up"],b["gulp"],b["crunk"],b["swap_phone"],b["bottle_chug"],b["table_dj"],
         b["milk_pick"],b["pin"],b["pour"],b["panic"]}))
    scene.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.region_3d.view_perspective="CAMERA"
                area.spaces.active.overlay.show_overlays=False
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"ep21_crunk_mir.blend"))
    (REPORT/"build.log").write_text(f"OK {end-1} frames, {len(shots)} shots, 16 lines, {len(scene.objects)} objects\n",
                                    encoding="utf-8")


REPORT.mkdir(parents=True,exist_ok=True)
try:
    main()
except Exception:
    (REPORT/"build.log").write_text(traceback.format_exc(),encoding="utf-8")
    raise
