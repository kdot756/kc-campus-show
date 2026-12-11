import bpy,sys,json
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from repair_ep22_fix import mtv
from contacts_ep26 import bounds
S=bpy.context.scene;S.frame_set(795)
a=bpy.data.objects['Ninja 1_ArmRMesh'];b=bpy.data.objects['Michael_ArmLMesh'];d=mtv(bounds(a),bounds(b),.025)
root=bpy.data.objects['Ninja 1_Root'];sword=bpy.data.objects[json.loads(S['props'])['sword1']]
rows=[]
for f in range(789,802):
 S.frame_set(f);t=max(0,1-abs(f-795)/6)
 rows.append((f,root.location.copy()+d*t,sword.location.copy()+d*t))
for f,r,p in rows:
 root.location=r;root.keyframe_insert('location',frame=f);sword.location=p;sword.keyframe_insert('location',frame=f)
S.frame_set(1);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(H/'ep22_fixed.blend'))
