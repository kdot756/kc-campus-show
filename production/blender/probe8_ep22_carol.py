import bpy
names=sorted(o.name for o in bpy.data.objects if o.name.startswith(("Michael_","Carol_","Terry_")) and o.type=="MESH")
open(r"/opt/kc/Youtube/Shorts Rebrand/KC Campus Show/production/blender/renders/EP22/names.log","w").write("\n".join(names))
