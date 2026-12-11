"""Build the editable, packed Episode 18 picture and soundtrack."""
import hashlib
import json
import sys
import traceback
from pathlib import Path

import bpy

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
AUDIO=ROOT/"Audio"/"EP18"
REPORTS=HERE/"renders"/"EP18"
SCRIPT=ROOT/"Scripts"/"ep18_no_yelling_on_game_night_KC.md"
sys.path.insert(0,str(HERE))

from ep12 import scene_audio
from kc import acting_ep18, camera_ep18, effects_ep18, game_ep18, props_ep18, sets, sets_ep18
from kc.acting_ep12 import add_armatures
from kc.rig import srgb


def main():
    plan=json.loads((AUDIO/"timeline.json").read_text(encoding="utf-8"))
    assert plan["fps"]==30 and len(plan["lines"])==15 and (plan["end"]+7)<=30*140
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj,do_unlink=True)
    scene=bpy.context.scene
    scene.name="EP18 - No Yelling on Game Night"
    scene["episode_id"]="EP18"
    scene["script_sha256"]=hashlib.sha256(SCRIPT.read_bytes()).hexdigest()
    scene["timeline_sha256"]=hashlib.sha256((AUDIO/"timeline.json").read_bytes()).hexdigest()
    scene["visible_cast_limit"]=5
    scene.frame_start,scene.frame_end=1,plan["end"]-1
    sets.world_and_render(scene,30)
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    scene.view_settings.exposure=.37
    tree=scene.world.node_tree
    bg=tree.nodes["Background"]
    bg.inputs[0].default_value=(*srgb("647791"),1)
    bg.inputs[1].default_value=.57
    sky=tree.nodes.new("ShaderNodeBackground")
    sky.inputs[0].default_value=(*srgb("25355C"),1)
    sky.inputs[1].default_value=.42
    switch=tree.nodes.new("ShaderNodeMixShader")
    tree.links.new(tree.nodes.new("ShaderNodeLightPath").outputs["Is Camera Ray"],switch.inputs[0])
    tree.links.new(bg.outputs[0],switch.inputs[1])
    tree.links.new(sky.outputs[0],switch.inputs[2])
    tree.links.new(switch.outputs[0],tree.nodes["World Output"].inputs[0])
    scene.eevee.use_raytracing=False
    scene.eevee.use_fast_gi=False
    scene.eevee.taa_render_samples=8
    scene.render.use_persistent_data=True
    scene.render.threads_mode,scene.render.threads="FIXED",6
    scene.render.dither_intensity=0

    room=sets_ep18.build()
    actors,braids=acting_ep18.build_cast()
    props=props_ep18.build(scene)
    visibility=acting_ep18.play(scene,actors,room,props,plan,braids)
    effects_ep18.build(scene,room,actors,props,plan)
    contacts=acting_ep18.contacts(scene,actors,room,props,plan)
    game_ep18.build(plan)
    add_armatures(actors,scene)
    acting_ep18.expressions(actors,plan,AUDIO)
    shots=camera_ep18.build(scene,actors,room,plan)
    scene_audio(scene,plan,AUDIO,"EP18")
    beat_frames=plan["beats"]
    for key,frame in beat_frames.items():
        scene.timeline_markers.new(key.replace("_"," ").capitalize(),frame=frame)
    for key,value in (("shots",shots),("beats",beat_frames),("visibility",visibility),("contacts",contacts)):
        scene[key]=json.dumps(value)
    scene["prop_roots"]=json.dumps({key:p.root.name for key,p in props.items() if hasattr(p,"root")} | {
        f"drink_{n+1}":item[0].root.name for n,item in enumerate(props["cans"])
    })
    scene["cover_frame"]=47
    scene["cover_alt_frame"]=plan["lines"][4]["f0"]+33
    scene["review_frames"]=json.dumps(sorted(
        {(shot["f0"]+shot["f1"]-1)//2 for shot in shots} | set(beat_frames.values())
    ))
    scene.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.region_3d.view_perspective="CAMERA"
                area.spaces.active.overlay.show_overlays=False
    scene.render.image_settings.file_format="PNG"
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"ep18.blend"))
    print(f"EP18 scene built: {scene.frame_end} pictures, {len(shots)} shots, {len(contacts)} tracked props.")
    (REPORTS/"build-result.json").write_text(json.dumps({
        "program_frames":scene.frame_end, "shots":len(shots), "tracked_props":len(contacts),
        "source_script_sha256":scene["script_sha256"], "timeline_sha256":scene["timeline_sha256"]
    },indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    REPORTS.mkdir(parents=True,exist_ok=True)
    try:
        main()
    except Exception:
        (REPORTS/"build-error.log").write_text(traceback.format_exc(),encoding="utf-8")
        raise
