"""Audit visible R6 transform stillness on every program frame."""
import json
import math
from pathlib import Path
import bpy
from bpy_extras.object_utils import world_to_camera_view

scene=bpy.context.scene
episode=scene.get('episode',scene.get('episode_id','UNKNOWN'))
out=Path(__file__).resolve().parent/'renders'/episode/'idle_report.txt'
roots=[o for o in scene.objects if o.name.endswith('_Root') and o.get('actor')]
parts={r.name:[r,*[o for o in r.children_recursive if any(o.name.endswith('_'+p) for p in ('Head','Torso','ArmR','ArmL'))]] for r in roots}
previous={};runs={};issues=[]
for f in range(scene.frame_start,scene.frame_end+1):
    scene.frame_set(f)
    markers=[m for m in scene.timeline_markers if m.camera and m.frame<=f]
    camera=max(markers,key=lambda m:m.frame).camera
    dg=bpy.context.evaluated_depsgraph_get()
    for root in roots:
        obs=parts[root.name]
        head=next((o for o in obs if o.name.endswith('_Head')),root)
        q=world_to_camera_view(scene,camera,head.matrix_world.translation)
        visible=not root.hide_render and 0<=q.x<=1 and 0<=q.y<=1 and q.z>0
        matrices=[o.evaluated_get(dg).matrix_world.copy() for o in obs]
        old=previous.get(root.name)
        still=visible and old is not None and all((a.translation-b.translation).length<.002 and a.to_quaternion().rotation_difference(b.to_quaternion()).angle<math.radians(.5) for a,b in zip(matrices,old))
        if still:runs[root.name]=runs.get(root.name,0)+1
        else:
            length=runs.pop(root.name,0)
            if length>30:issues.append(f'{root.name} | {f-length}–{f-1} | {length} frames | {camera.name}')
        previous[root.name]=matrices
for name,length in runs.items():
    if length>30:issues.append(f'{name} | ends {scene.frame_end} | {length} frames')
lines=['Every-frame evaluated world-transform audit. Rotation threshold 0.5 degrees, translation 2 mm.',*issues]
lines.append('FAIL: '+str(len(issues))+' issue(s)' if issues else 'PASS')
out.parent.mkdir(parents=True,exist_ok=True);out.write_text('\n'.join(lines)+'\n',encoding='utf-8');print(lines[-1])
