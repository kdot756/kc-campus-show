"""Make an editable Blender copy with the mixed audio packed for playback."""
import traceback
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
LOG = HERE / "renders" / "ep05_package.log"

try:
    sc = bpy.context.scene
    sequence = sc.sequence_editor_create()
    parts = sequence.strips if hasattr(sequence, "strips") else sequence.sequences
    wav = HERE.parents[1] / "Audio" / "EP05" / "EP05-mix.wav"
    track = parts.new_sound(name="EP05 dialogue, music and effects", filepath=str(wav), channel=1, frame_start=1)
    track.sound.pack()
    sc.render.use_sequencer = False
    sc.sync_mode = "AUDIO_SYNC"
    sc.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
    out = HERE / "The 3 AM Vending Machine Boss.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    LOG.write_text(f"Packed audio: {bool(track.sound.packed_file)}\n{out.name}\n", encoding="utf-8")
except Exception:
    LOG.write_text(traceback.format_exc(), encoding="utf-8")
    raise
