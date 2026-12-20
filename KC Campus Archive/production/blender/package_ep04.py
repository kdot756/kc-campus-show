"""Save the editable episode with the dialogue mix embedded for preview."""
import json
import traceback
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
AUD = HERE.parents[1] / "Audio" / "EP04"
LOG = HERE / "renders" / "ep04_pack.log"

try:
    scene = bpy.context.scene
    editor = scene.sequence_editor_create()
    strips = editor.strips if hasattr(editor, "strips") else editor.sequences
    sound = strips.new_sound(name="EP04 • dialogue, music and effects",
                             filepath=str(AUD / "EP04-mix.wav"), channel=1, frame_start=1)
    sound.sound.pack()
    timeline = json.loads((AUD / "timeline.json").read_text(encoding="utf-8"))
    mark_names = {"hall_rewind": "Back in the hall", "paper_down": "Contract on table",
                  "fusion": "Fusion", "tear": "Contract tears",
                  "separate": "Separation", "unplug": "Fridge unplugged"}
    for key, label in mark_names.items():
        scene.timeline_markers.new(label, frame=round(timeline["beats"][key] * 30) + 1)
    scene.render.use_sequencer = False
    scene.sync_mode = "AUDIO_SYNC"
    scene.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
    path = HERE / "The Roommate Agreement.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(path))
    LOG.write_text(f"Packed mix: {bool(sound.sound.packed_file)}\nSaved {path.name}\n", encoding="utf-8")
except Exception:
    LOG.write_text(traceback.format_exc(), encoding="utf-8")
    raise
