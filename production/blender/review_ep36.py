"""Render shot samples and resumable frame batches from EP36."""
import json
import hashlib
import sys
from pathlib import Path
import bpy

HERE=Path(__file__).resolve().parent
OUT=HERE/'renders/EP36'
scene=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['review']
shots=json.loads(scene['shots'])
mode=args[0]
if mode=='review':
    frames=sorted({1,scene.frame_end,*[(s['f0']+s['f1'])//2 for s in shots]})
    scene.render.resolution_percentage=40
    folder=OUT/'review'
elif mode=='frames':
    frames=range(int(args[1]),min(scene.frame_end+1,int(args[2])))
    scene.render.resolution_percentage=100
    digest=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
    folder=HERE/('frames_ep36_'+digest[:12])
else:
    frames=[int(v) for v in args[1:]]
    folder=OUT/'stills'
    scene.render.resolution_percentage=100
folder.mkdir(parents=True,exist_ok=True)
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=95
for f in frames:
    dest=folder/f'f{f:04d}.jpg'
    if mode=='frames' and dest.exists():continue
    scene.frame_set(f)
    markers=[m for m in scene.timeline_markers if m.camera and m.frame<=f]
    scene.camera=max(markers,key=lambda m:m.frame).camera
    scene.render.filepath=str(dest)
    bpy.ops.render.render(write_still=True)
    (OUT/'render-progress.json').write_text(json.dumps(dict(mode=mode,frame=f,end=scene.frame_end)))
