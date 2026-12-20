import json
from pathlib import Path
import bpy
from mathutils import Vector
C=bpy.context.scene
b=json.loads(C["beats"])
out=[]
for key,n,side in (("cup_grab","Mir","L"),("gulp","Mir","L"),("bottle_grab","Mir","R"),("bottle_chug","Mir","R"),
                   ("milk_pick","Michael","R"),("swap_phone","Mir","R"),("swap_phone","Zoe","L"),
                   ("pour","Michael","R"),("pour","Mir","L"),("milk_drink","Mir","L")):
    C.frame_set(b[key])
    d={}
    for part in ("Root","Head","Arm"+side,"Hand"+side):
        o=bpy.data.objects[n+"_"+part]
        d[part]=[round(x,3) for x in o.matrix_world.translation]
    out.append({key+" "+n:d})
Path("renders/EP21/CrunkMir/pose_probe.json").write_text(json.dumps(out,indent=2))
