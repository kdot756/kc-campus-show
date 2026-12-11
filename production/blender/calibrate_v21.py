"""Read-only packed-reference extraction. Writes only renders/calibration/EPNN.
Run on EP12 packed scene; --source-mp4 optionally replaces midpoint images
with decoded final-master frames for the rejected EP32 reference.
"""
import hashlib,json,sys,traceback,subprocess
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from qa_v21 import look,idle,episode,ROOT,ranges
from v21_core import report

scene=bpy.context.scene;ep=episode(scene);out=HERE/'renders/calibration'/ep;out.mkdir(parents=True,exist_ok=True)
try:
    missing=[];sounds=[]
    for sound in bpy.data.sounds:
        packed=bool(sound.packed_file)
        sounds.append(dict(name=sound.name,packed=packed,path=sound.filepath))
        if not packed and not Path(bpy.path.abspath(sound.filepath)).is_file():missing.append(sound.filepath)
    for image in bpy.data.images:
        if image.source=='FILE' and not image.packed_file and not Path(bpy.path.abspath(image.filepath)).is_file():missing.append(image.filepath)
    if missing:raise RuntimeError('Reference packed media unavailable: '+repr(missing))
    if not sounds:raise RuntimeError('Reference contains no audio')
    source=Path(bpy.data.filepath);before=hashlib.sha256(source.read_bytes()).hexdigest()
    # Unmodified scene mixdown; normalization is measured separately, never hidden.
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    encoded=Path(args[1]) if args and args[0]=='encoded' else None
    cached=bool(args and args[0]=='cached')
    if encoded:
        ffmpeg='ffmpeg'
        for i,s in enumerate(ranges(scene)):
            f=(s['f0']+s['f1']-1)//2;path=out/f'mid-{i:03d}-f{f:04d}.png'
            subprocess.run([ffmpeg,'-v','error','-y','-ss',str((f-1)/scene.render.fps),'-i',str(encoded),'-frames:v','1',str(path)],check=True)
    elif not cached:
        scene.render.ffmpeg.audio_mixrate=48000
        bpy.ops.sound.mixdown(filepath=str(out/(ep+'-packed-mix.wav')),container='WAV',codec='PCM',format='S16',accuracy=1024)
    data,issues=look(scene,out,render=not bool(encoded) and not cached,calibration=True)
    (out/'look-measurements.json').write_text(json.dumps({**data,'issues':issues,'passed':not issues},indent=2),encoding='utf-8')
    report(out,'look_report',data,issues)
    data,issues=idle(scene)
    (out/'idle-measurements.json').write_text(json.dumps({**data,'issues':issues,'passed':not issues},indent=2),encoding='utf-8')
    report(out,'idle_report',data,issues)
    from qa_v21 import dressing
    data,issues=dressing(scene);report(out,'dressing_report',data,issues)
    inventory=[dict(name=o.name,type=o.type,actor=o.get('actor'),text=o.data.body if o.type=='FONT' else None,
                    qa_set=o.get('qa_set'),qa_role=o.get('qa_role')) for o in scene.objects]
    (out/'scene-inventory.json').write_text(json.dumps(inventory,indent=2),encoding='utf-8')
    (out/'extraction.json').write_text(json.dumps(dict(opened=True,source=str(source),source_sha256=before,
        source_unchanged=hashlib.sha256(source.read_bytes()).hexdigest()==before,sounds=sounds,
        audio_sample_rate=scene.render.ffmpeg.audio_mixrate,frames=[x.name for x in out.glob('mid-*.png')]),indent=2),encoding='utf-8')
except Exception:
    (out/'extraction-error.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
