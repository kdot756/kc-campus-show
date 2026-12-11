import bpy,json,sys,hashlib
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from contacts_ep26 import bounds
S=bpy.context.scene;heads=[o for o in S.objects if o.type=='MESH' and o.name.endswith('HeadMesh') and o.get('actor')];bodies=[o for o in S.objects if o.type=='MESH' and o.name.endswith(('HeadMesh','TorsoMesh','ArmRMesh','ArmLMesh')) and o.get('actor')];empty=[];inside=[]
for f in range(1,S.frame_end+1):
 S.frame_set(f);c=S.camera;eye=c.matrix_world.translation
 if c.data.type!='ORTHO':
  projected=[]
  for ob in heads:
   if ob.hide_render:continue
   q=world_to_camera_view(S,c,ob.matrix_world.translation)
   if -.05<q.x<1.05 and -.05<q.y<1.05 and q.z>0:projected.append(ob.name)
  if not projected:empty.append(dict(frame=f,camera=c.name))
 for ob in bodies:
  if ob.hide_render:continue
  center,axes,half,_,_=bounds(ob)
  if all(abs((eye-center).dot(a))<h-.01 for a,h in zip(axes,half)):inside.append(dict(frame=f,camera=c.name,mesh=ob.name))
(H/'renders/EP22/smooth-review/camera-framing-audit.json').write_text(json.dumps(dict(scene_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),empty=empty,inside=inside),indent=2))

