import bpy,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from contacts_ep26 import bounds
s=bpy.context.scene
out={}
for f in (1,160,193,254,538,628,840,1318,1498,1550,1605,1915,2100):
    s.frame_set(f)
    out[f]={o.name:dict(position=list(o.matrix_world.translation),rotation=list(o.matrix_world.to_euler()),
        low=list(bounds(o)[3]) if o.type=='MESH' else None,high=list(bounds(o)[4]) if o.type=='MESH' else None,
        parent=o.parent.name if o.parent else None)
        for o in s.objects if o.name.endswith('_Root') or
        any(t in o.name for t in ('Wrought iron campus bench','Oakridge ground','Campus fountain stone or water',
             'Pink receipt folded leaf','Single pink receipt','rope','Rope','boxwood clipped core','Oak 2 trunk'))}
(HERE/'renders/EP22/fix-review/layout-probe.json').write_text(json.dumps(out,indent=2),encoding='utf8')
