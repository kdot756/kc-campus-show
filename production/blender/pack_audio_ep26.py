"""Refresh packed sound after picture rendering, without editing picture data."""
import hashlib,json,traceback,sys
from pathlib import Path
import bpy

HERE=Path(__file__).resolve().parent
REPORT=HERE/'renders/EP26'
BLEND=Path(bpy.data.filepath)
if '--' in sys.argv and sys.argv[sys.argv.index('--')+1:]==['probe']:
    assert BLEND.name=='audio-pack-probe.blend'
    REPORT=REPORT/'audio-pack-probe'
    REPORT.mkdir(exist_ok=True)
BED=HERE.parents[1]/'Audio/EP26/EP26-bed.wav'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
try:
    scene=bpy.context.scene
    assert not scene.render.use_sequencer
    strip=next(s for s in scene.sequence_editor.strips if s.type=='SOUND' and Path(s.sound.filepath).name=='EP26-bed.wav')
    if hashlib.sha256(strip.sound.packed_file.data).hexdigest()!=sha(BED):
        before=sha(BLEND)
        source=before
        provenance=REPORT/'picture-provenance.json'
        if provenance.exists():
            old=json.loads(provenance.read_text())
            if old['scene_sha256']==before:source=old['picture_source_sha256']
        old_sound=strip.sound
        new_sound=bpy.data.sounds.load(str(BED),check_existing=False)
        new_sound.pack()
        strip.sound=new_sound
        if old_sound.users==0:bpy.data.sounds.remove(old_sound)
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))
        provenance.write_text(json.dumps(dict(scene_sha256=sha(BLEND),picture_source_sha256=source,
            reason='Packed sound bed updated after picture rendering; sequencer disabled for every picture frame',
            bed_sha256=sha(BED)),indent=2)+'\n')
    (REPORT/'pack-audio-error.log').unlink(missing_ok=True)
except Exception:
    (REPORT/'pack-audio-error.log').write_text(traceback.format_exc())
    raise
