"""Read the supplied extended cut as data and recover its packed production assets."""
import bpy,json,hashlib
from pathlib import Path

HERE=Path(__file__).resolve().parent
OUT=HERE/'renders/EP22/fix-review'
OUT.mkdir(parents=True,exist_ok=True)
AUDIO=OUT/'audio'
AUDIO.mkdir(exist_ok=True)
s=bpy.context.scene
props={k:s[k] for k in s.keys()}
strips=[]
for strip in s.sequence_editor.strips_all:
    if strip.type!='SOUND':continue
    sound=strip.sound
    name=strip.name
    lid=name.split()[0]
    filename=(lid if lid.startswith('L') else 'bed')+'.wav'
    if sound.packed_file:
        (AUDIO/filename).write_bytes(sound.packed_file.data)
    strips.append(dict(name=name,f0=strip.frame_final_start,f1=strip.frame_final_end,
        volume=strip.volume,file=filename,packed=bool(sound.packed_file),source_path=sound.filepath))
objects=[]
for ob in s.objects:
    objects.append(dict(name=ob.name,type=ob.type,parent=ob.parent.name if ob.parent else None,
        properties={k:ob[k] for k in ob.keys()},bbox=[list(v) for v in ob.bound_box] if ob.type=='MESH' else None))
payload=dict(scene_path=bpy.data.filepath,scene_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
    start=s.frame_start,end=s.frame_end,fps=s.render.fps,properties=props,strips=strips,
    cameras=[dict(frame=m.frame,camera=m.camera.name) for m in s.timeline_markers if m.camera],objects=objects)
(OUT/'supplied-scene.json').write_text(json.dumps(payload,indent=2,default=str),encoding='utf8')
