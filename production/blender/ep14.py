
"""Build and pack EP14's editable dining hall animation."""

import json
import sys
import traceback
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
AUDIO = HERE.parents[1] / "Audio" / "EP14"
LOG = HERE / "renders" / "EP14"
sys.path.insert(0,str(HERE))

from ep12 import scene_audio
from kc import acting_ep14 as acting, camera_ep14, effects_ep14, props_ep14, sets, sets_ep14
from kc.acting_ep12 import add_armatures
from kc.effects_ep12 import show
from kc.util import coll


def main():
    timeline = json.loads((AUDIO / "timeline.json").read_text(encoding="utf-8"))
    rows, beats, end = (timeline[key] for key in ("lines","beats","end"))

    def line(number, phase=0):
        row = rows[number-1]
        return row["f0"] + round((row["f1"]-row["f0"])*phase)

    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob,do_unlink=True)
    scene = bpy.context.scene
    scene.name = "EP14 — The 3 AM Dining Hall Cook-Off"
    scene["episode_id"] = "EP14"
    scene["visible_cast_limit"] = 5
    scene.frame_start,scene.frame_end = 1,end-1
    sets.world_and_render(scene,30)
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = .38
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = .42
    scene.render.dither_intensity = 0
    scene.render.threads_mode,scene.render.threads = "FIXED",6
    scene.eevee.use_raytracing = False
    scene.eevee.use_fast_gi = False
    scene.eevee.taa_render_samples = 12

    sets_ = sets_ep14.build()
    actors = acting.cast_assets()
    props = props_ep14.build(coll("03 Single hero props and commercial cooker"))
    acting.blocking(scene,actors,sets_,line,beats)
    acting.hero_props(scene,actors,props,line,beats)
    add_armatures(actors,scene)
    acting.faces(actors,timeline,AUDIO)
    effects_ep14.build(coll("04 Green fire and practical animation"),scene,beats,line,props)

    windows = {"lounge": ((line(2),line(8)),), "kitchen": ((1,line(2)),(line(8),beats["black"]))}
    for key,name in (("lounge",sets_ep14.LOUNGE_NAME),("kitchen",sets_ep14.KITCHEN_NAME)):
        for ob in bpy.data.collections[name].objects:
            if ob.parent is None:
                show(ob,*windows[key])
    for key in ("cooker","plate"):
        show(props[key].root,*windows["kitchen"])
    shots = camera_ep14.build(scene,actors,props,rows,beats,end)
    scene_audio(scene,timeline,AUDIO,"EP14")
    for label,frame in beats.items():
        scene.timeline_markers.new("Beat · "+label.replace("_"," ").capitalize(),frame=frame)

    scene["shots"] = json.dumps(shots)
    scene["set_windows"] = json.dumps(windows)
    scene["cover_frame"] = 34
    scene["cover_alt_frame"] = beats["plate_land"]+3
    review_keys = ("bite","iron_show","keys","lounge_exit","iron_set","plug_in","surge","ghost_rise",
                   "spatula_hit","mir_stomp","stare","lore_menu","pour","dust","ding","waffle_out",
                   "plate_land","chef_pick","chef_bite","ghost_poof","mug_sip","mr_clear","dean_point")
    scene["review_frames"] = json.dumps(sorted(
        {(s["f0"]+s["f1"]-1)//2 for s in shots} |
        {beats[key]+offset for key in review_keys for offset in (-1,2)}
    ))
    scene.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.overlay.show_overlays = False
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"ep14.blend"))
    LOG.joinpath("build.log").write_text(
        f"OK, {end-1} frames, {len(shots)} cuts, {len(rows)} dialogue strips\n",encoding="utf-8")


LOG.mkdir(parents=True,exist_ok=True)
try:
    main()
except Exception:
    LOG.joinpath("build.log").write_text(traceback.format_exc(),encoding="utf-8")
    raise
