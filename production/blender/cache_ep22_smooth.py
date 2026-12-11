"""Read-only cache of the delivered motion and grips for smoothing review."""
import bpy,json,sys,numpy as np
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from kc import anim as A
S=bpy.context.scene;O=H/'renders/EP22/smooth-review';O.mkdir(exist_ok=True)
actors={o.get('actor'):o for o in S.objects if o.name.endswith('_Root') and o.get('actor')}
props={k:bpy.data.objects[v] for k,v in json.loads(S['props']).items() if k!='flap'}
rigs={name:next(c.target for c in bpy.data.objects[name+'_Torso'].constraints if c.type=='COPY_ROTATION' and c.target) for name in actors}
n=S.frame_end;data={};ids={**{f'root|{k}':v for k,v in actors.items()},**{f'prop|{k}':v for k,v in props.items()}}
for name,ob in ids.items():
 for path in ('location','rotation_euler','scale'):
  cs={c.array_index:c for c in A.fcurves(ob) if c.data_path==path};val=getattr(ob,path)
  data[name+'|'+path]=np.array([[cs[i].evaluate(f) if i in cs else val[i] for i in range(3)] for f in range(1,n+1)])
for who,rig in rigs.items():
 for bone in rig.pose.bones:
  if bone.name not in ('Torso','Head','RightArm','LeftArm','RightLeg','LeftLeg'):continue
  path=bone.path_from_id('rotation_euler');cs={c.array_index:c for c in A.fcurves(rig) if c.data_path==path}
  data['bone|'+who+'|'+bone.name]=np.array([[cs[i].evaluate(f) if i in cs else bone.rotation_euler[i] for i in range(3)] for f in range(1,n+1)])
for who in actors:
 data['visible|'+who]=np.zeros(n,dtype=bool)
 for hand in ('L','R'):data['hand|'+who+'|'+hand]=np.zeros((n,4,4))
for key in props:data['worldprop|'+key]=np.zeros((n,4,4))
data['camera']=np.zeros((n,4,4));cams=[]
for f in range(1,n+1):
 S.frame_set(f);data['camera'][f-1]=np.array(S.camera.matrix_world);cams.append(S.camera.name)
 for who,root in actors.items():
  data['visible|'+who][f-1]=not root.hide_render
  for hand in ('L','R'):data['hand|'+who+'|'+hand][f-1]=np.array(bpy.data.objects[who+'_Hand'+hand].matrix_world)
 for key,ob in props.items():data['worldprop|'+key][f-1]=np.array(ob.matrix_world)
np.savez_compressed(O/'delivered-motion.npz',**data)
(O/'motion-meta.json').write_text(json.dumps(dict(cameras=cams,shots=json.loads(S['shots']),actors=list(actors),props={k:v.name for k,v in props.items()},frames=n),indent=2))
