"""Build the packed EP16 edit from Kendal's script and locked dialogue timeline."""
import json
import sys
import traceback
from pathlib import Path

import bpy

HERE=Path(__file__).resolve().parent
AUDIO=HERE.parents[1]/"Audio"/"EP16"
REPORTS=HERE/"renders"/"EP16"
sys.path.insert(0,str(HERE))

from ep12 import scene_audio
from kc import acting_ep16, action_ep16, camera_ep16, props_ep16, sets, sets_ep16
from kc.acting_ep12 import add_armatures
from kc.effects_ep12 import show
from kc.util import coll


def main():
    plan=json.loads((AUDIO/"timeline.json").read_text(encoding="utf-8"))
    rows,b,end=(plan[name] for name in ("lines","beats","end"))
    words=json.loads((AUDIO/"word-times.json").read_text(encoding="utf-8"))
    for n in (4,6,12):
        word=next(w for w in words if w.get("line")==f"L{n:02d}" and w["text"].lower().startswith("erkle"))
        b[f"nick{n}"]=1+round(word["start"]*30)
    b["wayne_walk"]=1+round(next(w["end"] for w in words if w.get("line")=="L04" and w["text"].lower().startswith("erkle"))*30)+1
    b["mir_pickup"]=b["mir_handoff"]-48
    drives=[tuple(b[f"{label}{i}"] for label in ("drive_start","pitch","outside","turn","hit","home_run"))
            for i in range(4)]

    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob,do_unlink=True)
    scene=bpy.context.scene
    scene.name="EP16 - The Ultrasonic Home Run Bat"
    scene["episode_id"]="EP16"
    scene["visible_cast_limit"]=5
    scene.frame_start,scene.frame_end=1,end-1
    sets.world_and_render(scene,30)
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    scene.view_settings.exposure=.28
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value=(.38,.51,.67,1)
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value=.48
    scene.render.dither_intensity=0
    scene.render.threads_mode,scene.render.threads="FIXED",6
    scene.eevee.use_raytracing=False
    scene.eevee.use_fast_gi=False
    scene.eevee.taa_render_samples=10

    door=sets_ep16.dorm()
    props_ep16.bench_tools(bpy.data.collections[sets_ep16.DORM_NAME])
    sets_ep16.field()
    cast=acting_ep16.cast_assets()
    prop=props_ep16.build(coll("03 Tracked baseball and practical props"))
    active=acting_ep16.blocking(scene,cast,door,rows,b,end,drives)
    impacts,knee=action_ep16.build(scene,cast,prop,rows,b,drives,coll("04 Cyan pitch and break effects"))
    add_armatures(cast,scene)
    acting_ep16.faces(cast,plan,AUDIO)

    dorm,field=rows[2]["f0"],rows[8]["f0"]
    set_windows={"dorm":((dorm,field),),"field":((1,dorm),(field,b["black"]))}
    for key,location in (("dorm",sets_ep16.DORM_NAME),("field",sets_ep16.FIELD_NAME)):
        for obj in bpy.data.collections[location].objects:
            if obj.parent is None:
                show(obj,*set_windows[key])
    shots=camera_ep16.build(scene,cast,prop,rows,b,drives,end)
    scene_audio(scene,plan,AUDIO,"EP16")
    for label,frame in b.items():
        scene.timeline_markers.new("Beat - "+label.replace("_"," ").capitalize(),frame=frame)
    for label,values in (("shots",shots),("beats",b),("drives",drives),("impacts",impacts),
                         ("knee_contact_target",knee),("visibility",active),("set_windows",set_windows)):
        scene[label]=json.dumps(values)
    scene["cover_frame"]=b["hit0"]
    scene["cover_alt_frame"]=b["snap"]+7
    important=("outside0","turn0","hit0","home_run0","clipboard","sit","empty_plate","bite","nick4",
               "wayne_exit","glasses","nick6","cap_off","ring_on","mir_handoff","hit1","hit2","hit3","dap",
               "doubt","nick12","stalemate","coach_handoff","inspect","nod","whistle","sprint",
               "sprint_clear","snap","scraps","last_laugh")
    scene["review_frames"]=json.dumps(sorted(
        {(shot["f0"]+shot["f1"]-1)//2 for shot in shots} |
        {b[key]+offset for key in important for offset in (-1,0,2)}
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
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"ep16.blend"))
    (REPORTS/"build.log").write_text(f"OK: {end-1} frames, {len(shots)} shots, {len(rows)} lines.\n",encoding="utf-8")


REPORTS.mkdir(parents=True,exist_ok=True)
try:
    main()
except Exception:
    (REPORTS/"build.log").write_text(traceback.format_exc(),encoding="utf-8")
    raise