import bpy,json,math
from pathlib import Path
S=bpy.context.scene;H=Path(__file__).resolve().parent;rows=[];prior=None
for f in range(1,S.frame_end+1):
 S.frame_set(f);c=S.camera;m=c.matrix_world.copy();q=m.to_quaternion()
 if prior and c.name==prior[0]:
  d=(m.translation-prior[1]).length;angle=math.degrees(q.rotation_difference(prior[2]).angle)
  if d>.55 or angle>40:rows.append(dict(frame=f,camera=c.name,distance=round(d,3),degrees=round(angle,2)))
 prior=(c.name,m.translation.copy(),q)
(H/'renders/EP22/fix-review/camera-motion-audit.json').write_text(json.dumps(rows,indent=2))
