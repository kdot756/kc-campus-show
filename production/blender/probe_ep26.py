import json,math,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
from contacts_ep26 import bounds

s=bpy.context.scene
actors=json.loads(s['actors']);props=json.loads(s['props'])
plan=json.loads((Path(__file__).resolve().parents[2]/'Audio/EP26/timeline.json').read_text())
out=[]
for f in [443,486,652,703,711,746,plan['beats']['block'],plan['beats']['counter'],plan['beats']['volley'],plan['beats']['stomp']]:
    s.frame_set(f);row=dict(frame=f,camera=s.camera.name,actors={})
    for name in actors:
        root=bpy.data.objects[actors[name]];head=bpy.data.objects[name+'_Head']
        front=head.matrix_world.to_quaternion()@Vector((0,-1,0))
        toward=(s.camera.matrix_world.translation-head.matrix_world.translation).normalized()
        row['actors'][name]=dict(root=list(root.location),yaw=math.degrees(root.rotation_euler.z),face_camera_dot=round(front.dot(toward),3))
    out.append(row)
(Path(__file__).resolve().parent/'renders/EP26/pose-probe.json').write_text(json.dumps(out,indent=2))
