"""Cache evaluated source transforms and ownership before any repair."""
import bpy,json,sys,numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from kc.anim import fcurves
s=bpy.context.scene;out=HERE/'renders/EP22/fix-review'
roots={o.get('actor'):o for o in s.objects if o.name.endswith('_Root') and o.get('actor')}
props={k:bpy.data.objects[v] for k,v in json.loads(s['props']).items() if k!='flap'}
arrays={};holders={k:[] for k in props};cameras=[]
for f in range(1,s.frame_end+1):
    s.frame_set(f)
    for name,ob in roots.items():arrays.setdefault('root|'+name,[]).append(list(ob.location))
    for key,ob in props.items():
        arrays.setdefault('prop|'+key,[]).append(np.array(ob.matrix_world))
        active=[c.target.name for c in ob.constraints if c.type=='CHILD_OF' and c.influence>.5 and c.target]
        holders[key].append(active[-1] if active else None)
    arrays.setdefault('camera_matrix',[]).append(np.array(s.camera.matrix_world))
    arrays.setdefault('camera_lens',[]).append(s.camera.data.lens)
    cameras.append(s.camera.name)
np.savez_compressed(out/'original-transforms.npz',**{k:np.array(v) for k,v in arrays.items()})
(out/'original-ownership.json').write_text(json.dumps(dict(holders=holders,cameras=cameras)),encoding='utf8')
