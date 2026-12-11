"""Build and pack the editable Miller Hall and Oakridge animation for EP15."""
import json
import sys
import traceback
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
AUDIO = HERE.parents[1] / "Audio" / "EP15"
REPORTS = HERE / "renders" / "EP15"
sys.path.insert(0,str(HERE))

from ep12 import scene_audio
from kc import acting_ep15, camera_ep15, effects_ep15, props_ep15, sets, sets_ep15
from kc.acting_ep12 import add_armatures
from kc.effects_ep12 import show
from kc.util import coll


def main():
    timeline = json.loads((AUDIO/"timeline.json").read_text(encoding="utf-8"))
    rows, beats, end = (timeline[name] for name in ("lines","beats","end"))
    words=json.loads((AUDIO/"word-times.json").read_text(encoding="utf-8"))
    nickname=next(w for w in words if w.get("line")=="L06" and w["text"].lower().startswith("erkle"))
    beats["nickname"]=1+round(nickname["start"]*30)
    beats.update(chase_end=beats["chase_clear"]-6, liquid_hit=beats["spill"]+5,
                 chip_glint=beats["spill"]+7, porch_dip=beats["mr_clear"]+1,
                 smash_hold=beats["realize"]-6)

    def line(number, phase=0):
        row=rows[number-1]
        return row["f0"]+round((row["f1"]-row["f0"])*phase)

    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob,do_unlink=True)
    scene=bpy.context.scene
    scene.name="EP15 - The 900Hz Rizz Chip"
    scene["episode_id"]="EP15"
    scene["episode_revision"]=2
    scene["visible_cast_limit"]=5
    scene.frame_start,scene.frame_end=1,end-1
    sets.world_and_render(scene,30)
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    scene.view_settings.exposure=.28
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value=(.34,.49,.64,1)
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value=.48
    scene.render.dither_intensity=0
    scene.render.threads_mode,scene.render.threads="FIXED",6
    scene.eevee.use_raytracing=False
    scene.eevee.use_fast_gi=False
    scene.eevee.taa_render_samples=10

    doors={"lounge":sets_ep15.lounge(),"porch":sets_ep15.quad()}
    cast=acting_ep15.cast_assets()
    prop=props_ep15.build(coll("03 Single practical props"))
    visibility=acting_ep15.blocking(scene,cast,doors,line,beats)
    acting_ep15.props(scene,cast,prop,line,beats)
    add_armatures(cast,scene)
    acting_ep15.faces(cast,timeline,AUDIO)
    effects_ep15.build(coll("04 Chip discharge, spray, and chase trails"),scene,cast,prop,line,beats)
    effects_ep15.porch_transition(scene,beats["porch_dip"])

    set_windows={"lounge":((line(2),line(9)),),"quad":((1,line(2)),(line(9),beats["black"]))}
    for key,location in (("lounge",sets_ep15.LOUNGE_NAME),("quad",sets_ep15.QUAD_NAME)):
        for obj in bpy.data.collections[location].objects:
            if obj.parent is None:
                show(obj,*set_windows[key])
    shots=camera_ep15.build(scene,cast,prop,rows,beats,end)
    scene_audio(scene,timeline,AUDIO,"EP15")
    for label,frame in beats.items():
        scene.timeline_markers.new("Beat · "+label.replace("_"," ").capitalize(),frame=frame)
    scene["shots"]=json.dumps(shots)
    scene["beats"]=json.dumps(beats)
    scene["visibility"]=json.dumps(visibility)
    scene["set_windows"]=json.dumps(set_windows)
    scene["cover_frame"]=34
    scene["cover_alt_frame"]=beats["spill"]+1
    important=("bite","phone","nickname","chip_reveal","chip_set","snatch","lounge_clear","clip","liquid_hit",
               "chip_glint","pulse","hearts","charge","chase_end","mr_sip","mr_clear","porch_dip","stomp",
               "smash","smash_hold","realize","walk_away","peek")
    scene["review_frames"]=json.dumps(sorted(
        {(shot["f0"]+shot["f1"]-1)//2 for shot in shots} |
        {max(1,beats[key]+offset) for key in important for offset in (0,2)}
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
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"ep15.blend"))
    (REPORTS/"build.log").write_text(f"OK: {end-1} frames, {len(shots)} shots and {len(rows)} lines.\n",encoding="utf-8")


REPORTS.mkdir(parents=True,exist_ok=True)
try:
    main()
except Exception:
    (REPORTS/"build.log").write_text(traceback.format_exc(),encoding="utf-8")
    raise
