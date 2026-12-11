"""Build Carol's Ninja Ambush as a packed Episode 22 scene."""
import hashlib
import json
import sys
import traceback
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
AUDIO = ROOT / "Audio" / "EP22"
REPORT = HERE / "renders" / "EP22"
SCRIPT = ROOT / "Scripts" / "ep22_carols_ninja_ambush_KC.md"
sys.path.insert(0, str(HERE))

from ep12 import scene_audio
from kc import acting_ep22_carol as acting
from kc import assets_ep22_carol as asset
from kc import camera_ep22_carol as camera
from kc import effects_ep22_carol as effects
from kc import sets
from kc.acting_ep12 import add_armatures


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    plan_file = AUDIO / "timeline.json"
    plan = json.loads(plan_file.read_text(encoding="utf-8"))
    rows, b, end = plan["lines"], plan["beats"], plan["end"]
    assert plan["fps"] == 30 and len(rows) == 15 and end - 1 + 8 <= 5100
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    scene = bpy.context.scene
    scene.name = "EP22 - Carol's Ninja Ambush"
    scene["episode_id"] = "EP22"
    scene["edition"] = "CarolNinja"
    scene["visible_cast_limit"] = 5
    scene["script_sha256"] = sha(SCRIPT)
    scene["timeline_sha256"] = sha(plan_file)
    scene.frame_start, scene.frame_end = 1, end - 1
    sets.world_and_render(scene, 30)
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.26
    bg = scene.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.36, 0.52, 0.70, 1.0)
    bg.inputs["Strength"].default_value = 0.50
    scene.eevee.use_raytracing = False
    scene.eevee.use_fast_gi = False
    scene.eevee.taa_render_samples = 16
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 1080, 1920, 100
    scene.render.dither_intensity = 0
    scene.render.threads_mode, scene.render.threads = "FIXED", 6
    scene.render.use_sequencer = False

    asset.location()
    cast, braids = asset.wardrobe()
    props = asset.story_props()
    scene["braids"] = json.dumps([ob.name for ob in braids])
    visibility = acting.block(scene, cast, plan)
    acting.props(scene, cast, props, plan)
    add_armatures(cast, scene)
    acting.faces(cast, plan, AUDIO)
    effects.build(scene, plan)
    shots = camera.build(scene, cast, plan)
    scene_audio(scene, plan, AUDIO, "EP22")
    for key, frame in b.items():
        scene.timeline_markers.new("Beat - " + key.replace("_", " "), frame=frame)
    scene["shots"] = json.dumps(shots)
    scene["beats"] = json.dumps(b)
    scene["visibility"] = json.dumps({k: [list(pair) for pair in v] for k, v in visibility.items()})
    scene["props"] = json.dumps({key: (prop.root if hasattr(prop, "root") else prop).name for key, prop in props.items()})
    scene["contacts"] = json.dumps({key: obj.history for key, obj in props.items() if hasattr(obj, "history")})
    scene["review_frames"] = json.dumps(sorted({
        1, b["airborne"], b["land"], b["note_drop"], b["note_pick"], b["note_bench"],
        b["phone"], b["smoke"], b["ambush"], b["grab"], b["kick"], b["block1"],
        b["swing"], b["bench_hit"], b["throw"], b["fizz"], b["tackle"],
        b["slip_pick"], b["slip_take"], b["receipt"], b["embarrassment"],
        b["bow"], b["vanish"], b["terry_out"], b["wayne_out"], b["laugh"],
    }))
    scene.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.overlay.show_overlays = False
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "ep22_carol.blend"))
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "build.log").write_text(
        f"OK {end - 1} frames, {len(shots)} shots, 15 lines, {len(scene.objects)} objects\n", encoding="utf-8")


REPORT.mkdir(parents=True, exist_ok=True)
try:
    main()
except Exception:
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "build.log").write_text(traceback.format_exc(), encoding="utf-8")
    raise