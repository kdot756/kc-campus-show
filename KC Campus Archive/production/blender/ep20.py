"""Build and pack the editable EP20 scene: She's Going, Gang (Part 2)."""
import hashlib
import json
import sys
import traceback
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
AUDIO = ROOT/"Audio"/"EP20"
REPORTS = HERE/"renders"/"EP20"
SCRIPT = ROOT/"Scripts"/"ep20_shes_going_gang_part_2_KC.md"
sys.path.insert(0, str(HERE))

from ep12 import scene_audio
from kc import acting_ep20, camera_ep20, effects_ep20, props_ep20, sets, sets_ep20
from kc.acting_ep12 import add_armatures
from kc.effects_ep12 import show
from kc.util import coll


def main():
    plan = json.loads((AUDIO/"timeline.json").read_text(encoding="utf-8"))
    rows, beats, end = (plan[key] for key in ("lines", "beats", "end"))
    assert plan["fps"] == 30 and len(rows) == 23 and (end-1+8) <= 30*170

    def line(number, phase=0.):
        row = rows[number-1]
        return row["f0"]+round((row["f1"]-row["f0"])*phase)

    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    scene = bpy.context.scene
    scene.name = "EP20 - She's Going, Gang (Part 2)"
    scene["episode_id"] = "EP20"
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

    built = sets_ep20.build()
    cast = acting_ep20.cast_assets()
    props = props_ep20.build(coll("04 EP20 hero props"))
    visibility, info = acting_ep20.blocking(scene, cast, built, line, beats)
    acting_ep20.props(scene, cast, props, line, beats)
    add_armatures(cast, scene)
    acting_ep20.faces(cast, plan, AUDIO)
    fx, golem = effects_ep20.build(scene, cast, props, built, line, beats)

    set_windows = {"patio": ((1, beats["lounge"]),), "lounge": ((beats["lounge"], end),)}
    for key, name in (("patio", sets_ep20.PATIO_NAME), ("lounge", sets_ep20.LOUNGE_NAME)):
        for obj in bpy.data.collections[name].objects:
            if obj.parent is None:
                show(obj, *set_windows[key])
    shots = camera_ep20.build(scene, cast, props, golem, rows, beats, end, fx["landings"])
    scene_audio(scene, plan, AUDIO, "EP20")
    for label, frame in beats.items():
        scene.timeline_markers.new("Beat · "+label.replace("_", " ").capitalize(), frame=frame)
    scene["shots"] = json.dumps(shots)
    scene["beats"] = json.dumps(beats)
    scene["visibility"] = json.dumps(visibility)
    scene["set_windows"] = json.dumps(set_windows)
    scene["blocking"] = json.dumps({k: v for k, v in info.items() if isinstance(v, (int, float))})
    scene["prop_roots"] = json.dumps({key: (p.root.name if hasattr(p, "root") else p.name) for key, p in props.items()})
    scene["effects"] = json.dumps(fx)
    scene["cover_frame"] = beats["cold_freeze"]-17
    scene["cover_alt_frame"] = beats["book_slam"]+2
    important = ("cold_charge", "cold_freeze", "rewind", "sip", "nia_point", "hide_cup", "wayne_point", "terry_fade",
                 "head_shake", "show_meme", "nia_laugh", "arm_hook", "wayne_rage", "cafe_door", "trio_out", "mir_wipe",
                 "cup_down", "snatch", "kc_grab", "at_vent", "mash", "blast", "golem_rise", "golem_formed",
                 "golem_roar", "shove", "fist_raise", "stalemate", "stomp", "duck", "couple_out", "spot", "bolt",
                 "intercept", "book_slam", "wayne_down", "poof", "nia_sits", "pull_up", "dap", "dust_off",
                 "couple_exit", "mrm_walk", "mrm_sip", "mrm_exit", "dean_storm", "dean_point", "lounge", "chew",
                 "phone_up", "groan", "button")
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
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"ep20.blend"))
    (REPORTS/"build.log").write_text(f"OK: {end-1} frames, {len(shots)} shots, {len(rows)} lines.\n", encoding="utf-8")


REPORTS.mkdir(parents=True, exist_ok=True)
try:
    main()
except Exception:
    (REPORTS/"build.log").write_text(traceback.format_exc(), encoding="utf-8")
    raise
