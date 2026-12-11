import bpy,sys,json
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from kc.anim import fcurves
S=bpy.context.scene;O=H/'renders/EP22/smooth-review';animated=[(o,[c for c in fcurves(o) if not c.mute]) for o in S.objects if o.animation_data];data=[c for ob in [*bpy.data.cameras,*bpy.data.lights,*[m.node_tree for m in bpy.data.materials if m.node_tree]] for c in fcurves(ob) if not c.mute];meshes=[o for o in S.objects if o.type=='MESH'];seen={};bad=[]
for f in range(1,S.frame_end+1):
 if (f-1)%40==0:seen={}
 S.frame_set(f);key=(S.camera.name,tuple(None if o.hide_render or (o.type=='CAMERA' and o!=S.camera) else tuple(c.evaluate(f) for c in cs) for o,cs in animated),tuple(c.evaluate(f) for c in data));actual=tuple((o.name,tuple(x for row in o.matrix_world for x in row)) for o in meshes if not o.hide_render)
 if key in seen and actual!=seen[key][1]:bad.append(dict(frame=f,cached_from=seen[key][0]))
 else:seen[key]=(f,actual)
(O/'render-cache-audit.json').write_text(json.dumps(dict(rigs=[dict(name=o.name,hide_render=o.hide_render) for o in S.objects if o.type=='ARMATURE'],false_cache_hits=bad),indent=2))
