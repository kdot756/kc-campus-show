import bpy, math
from mathutils import Vector
o=bpy.data.objects; sc=bpy.context.scene; lines=[]
for who,(a,z) in (("Brianna",(136,189)),("Terry",(445,518))):
    for f in range(a,z,6):
        sc.frame_set(f); m=o[who+"_Head"].matrix_world; fw=m.to_quaternion()@Vector((0,-1,0)); cam=sc.camera
        r=o[who+"_Root"].matrix_world.translation
        lines.append(f"{who} f{f} root=({r.x:.2f},{r.y:.2f}) bearing={math.degrees(math.atan2(fw.y,fw.x)):.0f} cam={cam.name} eye=({cam.matrix_world.translation.x:.2f},{cam.matrix_world.translation.y:.2f},{cam.matrix_world.translation.z:.2f})")
open(r"C:\Users\kenda\Desktop\Side Hussle\Youtube\Shorts Rebrand\KC Campus Show\production\blender\renders\EP22\turn.log","w").write("\n".join(lines))
