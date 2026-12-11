"""Apply the existing shot checker to each marker-bound camera unchanged."""
import json
import re
import runpy
from pathlib import Path
import bpy

HERE=Path(__file__).resolve().parent
scene=bpy.context.scene
results=[];bad=0
for shot in json.loads(scene['shots']):
    shot=dict(shot,ots=shot['style']=='OTS_DIALOGUE' or shot.get('stunt',False))
    scene.camera=bpy.data.objects[shot['camera']]
    scene.camera['shots']=json.dumps([shot])
    runpy.run_path(str(HERE/'check_shots.py'))
    result=(HERE/'renders/shots_report.txt').read_text(encoding='utf-8')
    results.append(result)
    counts=re.findall(r'(\d+) shot\(s\) need fixing',result)
    bad+=int(counts[-1]) if counts else 1
out=HERE/'renders/EP35/shots_report.txt'
out.write_text('\n'.join(results)+f'\n{bad} shot(s) need fixing\n',encoding='utf-8')
print(bad,'shot(s) need fixing')
