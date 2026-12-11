"""Build the packed EP17 scene from the original script and locked dialogue."""
import json
import sys
import traceback
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
AUDIO = HERE.parents[1]/"Audio"/"EP17"
REPORTS = HERE/"renders"/"EP17"
sys.path.insert(0,str(HERE))

from ep12 import scene_audio
from kc import acting_ep17, action_ep17, camera_ep17, effects_ep17, props_ep17, sets, sets_ep17
from kc.acting_ep12 import add_armatures
from kc.effects_ep12 import show
from kc.util import coll


def main():
    plan = json.loads((AUDIO/"timeline.json").read_text(encoding="utf-8"))
    rows,b,end = (plan[name] for name in ("lines","beats","end"))
    assert len(rows)==17 and plan["fps"]==30 and (end-1)/30<=145
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob,do_unlink=True)
    scene = bpy.context.scene
    scene.name = "EP17 - The Shadow League Controller"
    scene["episode_id"] = "EP17"
    scene["visible_cast_limit"] = 5
    scene.frame_start,scene.frame_end = 1,end-1
    sets.world_and_render(scene,30)
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = .30
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (.26,.235,.39,1)
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = .49
    nodes = scene.world.node_tree.nodes
    links = scene.world.node_tree.links
    sky = nodes.new("ShaderNodeBackground")
    sky.inputs["Color"].default_value = (.042,.025,.111,1)
    sky.inputs["Strength"].default_value = .45
    mix = nodes.new("ShaderNodeMixShader")
    links.new(nodes.new("ShaderNodeLightPath").outputs["Is Camera Ray"],mix.inputs[0])
    links.new(nodes["Background"].outputs[0],mix.inputs[1])
    links.new(sky.outputs[0],mix.inputs[2])
    links.new(mix.outputs[0],nodes["World Output"].inputs["Surface"])
    scene.render.dither_intensity = 0
    scene.render.threads_mode,scene.render.threads = "FIXED",6
    scene.eevee.use_raytracing = False
    scene.eevee.use_fast_gi = False
    scene.eevee.taa_render_samples = 10

    door,game = sets_ep17.dorm()
    sets_ep17.quad()
    sets_ep17.stadium()
    cast,helmet,jaw = acting_ep17.cast_assets()
    tracked = props_ep17.build(coll("04 Controllers, pitch and bat"))
    start = lambda n:rows[n-1]["f0"]
    set_windows = {"dorm":((start(2),start(8)),(start(10),start(11)),(start(15),b["black"])),
                   "quad":((start(8),start(10)),),"void":((1,start(2)),(start(11),start(15)))}
    for key,location in sets_ep17.NAMES.items():
        for obj in bpy.data.collections[location].objects:
            if obj.parent is None and obj!=game:
                show(obj,*set_windows[key])
    active = acting_ep17.block(scene,cast,door,rows,b,end,helmet)
    hit = action_ep17.build(scene,cast,tracked,rows,b,end,helmet)
    add_armatures(cast,scene)
    acting_ep17.faces(cast,plan,AUDIO,jaw)
    effects_ep17.build(scene,coll("07 Crumbs, television portal and pitch"),tracked,b,hit,game)
    shots = camera_ep17.build(scene,cast,tracked,rows,b,end,hit)
    scene_audio(scene,plan,AUDIO,"EP17")
    for name,frame in b.items():
        scene.timeline_markers.new("Beat - "+name.replace("_"," ").capitalize(),frame=frame)
    for name,data in (("shots",shots),("beats",b),("visibility",active),("impacts",hit),
                      ("set_windows",set_windows)):
        scene[name] = json.dumps(data)
    scene["prop_roots"] = json.dumps({key:prop.root.name for key,prop in tracked.items() if key!="crumb"})
    scene["cover_frame"],scene["cover_alt_frame"] = b["batter_set"]-22,b["offer"]+22
    moments = ("cold_plant","cold_wind","snack_bite","wayne_clear","wall_hit","door_slam",
               "shade_reveal","offer","snatch","plug","start_button","suction","into_screen",
               "void_land","pitch_miss","phone","slide","safe","batter_set","grand_slam",
               "roof_hit","rug_land","crumble","bonk_kc","double_bonk")
    scene["review_frames"] = json.dumps(sorted(
        {(shot["f0"]+shot["f1"]-1)//2 for shot in shots} | {b[key] for key in moments}
    ))
    scene.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.overlay.show_overlays = False
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"ep17.blend"))
    (REPORTS/"build.log").write_text(f"OK: {end-1} frames, {len(shots)} shots, {len(rows)} lines.\n",encoding="utf-8")


REPORTS.mkdir(parents=True,exist_ok=True)
try:
    main()
except Exception:
    (REPORTS/"build.log").write_text(traceback.format_exc(),encoding="utf-8")
    raise
