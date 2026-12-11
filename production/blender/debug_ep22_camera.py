import bpy,json,sys
from pathlib import Path
from mathutils import Vector
H=Path(__file__).resolve().parent;S=bpy.context.scene;W=H/'renders/EP22/fix-review';p=json.loads((W/'fixed-timeline.json').read_text());shots=json.loads(S['shots']);out=[]
for f in [152,179,1517,1550,1570,1600,1700,1785]:
 S.frame_set(f);c=S.camera;n=bpy.data.objects['Single pink receipt']
 out.append(dict(f=f,camera=c.name,clip=c.data.clip_start,lens=c.data.lens,eye=list(c.matrix_world.translation),note=list(n.matrix_world.translation),constraints=[x.type for x in c.constraints]))
(W/'camera-debug.json').write_text(json.dumps(out,indent=2))
