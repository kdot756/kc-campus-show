"""Render and measure creative look, loop and progressive stakes gates."""
import json
import math
from pathlib import Path
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view

scene=bpy.context.scene
episode=scene.get('episode',scene.get('episode_id','UNKNOWN'))
out=Path(__file__).resolve().parent/'renders'/episode
out.mkdir(parents=True,exist_ok=True)
shots=json.loads(scene['shots']);issues=[];log=[]
def camera_at(f):
    return max((m for m in scene.timeline_markers if m.camera and m.frame<=f),key=lambda m:m.frame).camera
def render(f,path,percent):
    scene.frame_set(f);scene.camera=camera_at(f)
    scene.render.resolution_percentage=percent
    scene.render.image_settings.file_format='PNG';scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    image=bpy.data.images.load(str(path),check_existing=False)
    data=np.array(image.pixels[:],dtype=np.float32).reshape(-1,4)
    # Saved PNG values are display-referred when loaded as Non-Color.
    image.colorspace_settings.name='Non-Color'
    data=np.array(image.pixels[:],dtype=np.float32).reshape(-1,4)
    luma=float((data[:,:3]@np.array([.2126,.7152,.0722])).mean())
    bpy.data.images.remove(image)
    return luma
render(1,out/'frame0.png',100)
first=camera_at(1);scene.frame_set(1);pos=first.matrix_world.translation.copy();rot=first.matrix_world.to_quaternion();lens=first.data.lens
render(scene.frame_end,out/'lastframe.png',100)
last=camera_at(scene.frame_end)
if (last.matrix_world.translation-pos).length>=.25 or math.degrees(rot.rotation_difference(last.matrix_world.to_quaternion()).angle)>=5 or abs(lens-last.data.lens)>=3:issues.append('Rule 17 loop camera mismatch')
for i,s in enumerate(shots):
    luma=render((s['f0']+s['f1'])//2,out/f'look-{i:02d}.png',25)
    log.append(f"{s['camera']} mean display luma {luma:.3f}")
    if luma<.30:issues.append('Rule 19 dark shot '+s['camera'])
ecus=sum('ECU' in s['camera'] and s['f1']-s['f0']>=18 for s in shots)
if ecus<4:issues.append('Rule 20 fewer than four face shots')
labels=[o for o in scene.objects if o.name.startswith('STAKES_LABEL')]
states=set()
for f in range(scene.frame_start,scene.frame_end+1,6):
    scene.frame_set(f);camera=camera_at(f)
    for obj in labels:
        q=world_to_camera_view(scene,camera,obj.matrix_world.translation)
        if not obj.hide_render and obj.parent==camera and 0<=q.x<=1 and 0<=q.y<=1:states.add(obj.data.body)
if len(states)<3:issues.append('Rule 21 fewer than two stakes changes')
log.extend([f'ECU face shots {ecus}',f'Stakes states {len(states)}','Frame 1 spectacle requires visual review.',*issues])
log.append('FAIL: '+str(len(issues))+' issue(s)' if issues else 'PASS')
(out/'look_report.txt').write_text('\n'.join(log)+'\n',encoding='utf-8');print(log[-1])
