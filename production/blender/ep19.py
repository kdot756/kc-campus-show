"""Build and pack the editable EP19 scene: She's Going, Gang (Part 1)."""
import hashlib
import json
import sys
import traceback
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
AUDIO = ROOT/"Audio"/"EP19"
REPORTS = HERE/"renders"/"EP19"
SCRIPT = ROOT/"Scripts"/"ep19_shes_going_gang_part_1_KC.md"
sys.path.insert(0, str(HERE))

from ep12 import scene_audio
from kc import acting_ep19, camera_ep19, effects_ep19, props_ep19, sets, sets_ep19
from kc.acting_ep12 import add_armatures
from kc.effects_ep12 import show
from kc.util import coll


def main():
    plan = json.loads((AUDIO/"timeline.json").read_text(encoding="utf-8"))
    rows, beats, end = (plan[key] for key in ("lines", "beats", "end"))
    assert plan["fps"] == 30 and len(rows) == 15 and (end-1+8) <= 30*170

    def line(number, phase=0.):
        row = rows[number-1]
        return row["f0"]+round((row["f1"]-row["f0"])*phase)

    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    scene = bpy.context.scene
    scene.name = "EP19 - She's Going, Gang (Part 1)"
    scene["episode_id"] = "EP19"
    scene["script_sha256"] = hashlib.sha256(SCRIPT.read_bytes()).hexdigest()
    scene["timeline_sha256"] = hashlib.sha256((AUDIO/"timeline.json").read_bytes()).hexdigest()
    scene["visible_cast_limit"] = 5
    scene.frame_start, scene.frame_end = 1, end-1
    sets.world_and_render(scene, 30)
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = .30
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (.36, .52, .70, 1)
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = .50
    scene.render.dither_intensity = 0
    scene.render.threads_mode, scene.render.threads = "FIXED", 6
    scene.eevee.use_raytracing = False
    scene.eevee.use_fast_gi = False
    scene.eevee.taa_render_samples = 16

    built = sets_ep19.build()
    cast = acting_ep19.cast_assets()
    props = props_ep19.build(coll("04 EP19 hero props"))
    visibility, info = acting_ep19.blocking(scene, cast, built, line, beats)
    acting_ep19.props(scene, cast, props, line, beats, info)
    add_armatures(cast, scene)
    acting_ep19.faces(cast, plan, AUDIO)
    fx = effects_ep19.build(scene, cast, props, line, beats)

    set_windows = {"lounge": ((1, beats["montage"]),), "quad": ((beats["montage"], line(13)),),
                   "patio": ((line(13), end),)}
    for key, name in (("lounge", sets_ep19.LOUNGE_NAME), ("quad", sets_ep19.QUAD_NAME), ("patio", sets_ep19.PATIO_NAME)):
        for obj in bpy.data.collections[name].objects:
            if obj.parent is None:
                show(obj, *set_windows[key])
    shots = camera_ep19.build(scene, cast, props, rows, beats, end, info)
    scene_audio(scene, plan, AUDIO, "EP19")
    for label, frame in beats.items():
        scene.timeline_markers.new("Beat · "+label.replace("_", " ").capitalize(), frame=frame)
    scene["shots"] = json.dumps(shots)
    scene["beats"] = json.dumps(beats)
    scene["visibility"] = json.dumps(visibility)
    scene["set_windows"] = json.dumps(set_windows)
    scene["blocking"] = json.dumps({k: v for k, v in info.items() if isinstance(v, (int, float))})
    scene["prop_roots"] = json.dumps({key: (p.root.name if hasattr(p, "root") else p.name) for key, p in props.items()})
    scene["effects"] = json.dumps(fx)
    scene["cover_frame"] = beats["freeze"]
    scene["cover_alt_frame"] = beats["howl"]+6
    important = ("basket_reveal", "fry_shove", "phone_show", "terry_mark", "terry_phone", "wayne_rage", "mir_point",
                 "knee_slap", "collapse", "howl", "arms_cross", "twitch", "chest_point", "shrug", "book_open",
                 "terry_hop", "hedge_crash", "squirt2", "football_pass", "chug", "steam", "march", "lean_in",
                 "nia_shock", "whip", "reveal", "freeze", "text_slam")
    scene["review_frames"] = json.dumps(sorted(
        {(shot["f0"]+shot["f1"]-1)//2 for shot in shots} | {max(1, beats[key]+o) for key in important for o in (0, 3)}))
    scene.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.overlay.show_overlays = False
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"ep19.blend"))
    (REPORTS/"build.log").write_text(f"OK: {end-1} frames, {len(shots)} shots, {len(rows)} lines.\n", encoding="utf-8")


REPORTS.mkdir(parents=True, exist_ok=True)
try:
    main()
except Exception:
    (REPORTS/"build.log").write_text(traceback.format_exc(), encoding="utf-8")
    raise
