import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from contacts_ep26 import bounds,penetration
S=bpy.context.scene;M=json.loads((H/'renders/EP22/fix-review/original-ownership.json').read_text())
def moved(bb,d):return bb[0]+d,bb[1],bb[2],bb[3]+d,bb[4]+d
root=bpy.data.objects['Ninja 1_Root'];sword=bpy.data.objects[json.loads(S['props'])['sword1']]
parts=[o for o in root.children_recursive if o.type=='MESH' and o.name.endswith(('HeadMesh','TorsoMesh','ArmRMesh','ArmLMesh','LegRMesh','LegLMesh'))]
others=[o for o in S.objects if o.type=='MESH' and (o.get('solid') or (o.get('actor') and o.get('actor')!='Ninja 1' and o.name.endswith(('HeadMesh','TorsoMesh','ArmRMesh','ArmLMesh','LegRMesh','LegLMesh'))))]
rows=[]
for f in range(812,837):
 S.frame_set(f);a=[bounds(o) for o in parts if not o.hide_render];bs=[bounds(o) for o in others if not o.hide_render]
 def clear(d):return all(not penetration(moved(x,d),y) for x in a for y in bs)
 d=Vector()
 if not clear(d):
  found=False
  for r in range(1,31):
   for j in range(32):
    q=Vector((math.cos(j*math.tau/32)*r*.02,math.sin(j*math.tau/32)*r*.02,0))
    if clear(q):d=q;found=True;break
   if found:break
  assert found,f
 rows.append((f,root.location.copy()+d,sword.location.copy()+d))
for f,r,p in rows:
 root.location=r;root.keyframe_insert('location',frame=f);sword.location=p;sword.keyframe_insert('location',frame=f)
for f in range(136,189):
 S.frame_set(f);cam=bpy.data.objects[M['cameras'][f-1]];r=bpy.data.objects['Brianna_Root'];aim=bpy.data.objects['Brianna_Head'].matrix_world.translation
 cam.location=aim+r.matrix_world.to_quaternion()@Vector((-1.2,-2.5,.35));cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
S.frame_set(1);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(H/'ep22_fix_finished_native.blend'))
