"""Inspect supplied EP22 geometry and actual per-frame movement, without executing embedded notes."""
import bpy,json,sys,hashlib,math
from pathlib import Path
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from contacts_ep26 import bounds,penetration
OUT=HERE/'renders/EP22/smooth-review'
s=bpy.context.scene
actors={o.get('actor'):o for o in s.objects if o.name.endswith('_Root') and o.get('actor')}
bodies=[o for o in s.objects if o.type=='MESH' and o.get('actor') in actors and
        any(o.name.endswith(part+'Mesh') for part in ('Torso','Head','ArmR','ArmL','LegR','LegL'))]
solids=[o for o in s.objects if o.type=='MESH' and o.get('solid')]
props={k:bpy.data.objects[v] for k,v in json.loads(s['props']).items()}
prop_meshes=[(k,o) for k,root in props.items() if k!='flap' for o in (root,*root.children_recursive) if o.type=='MESH']
issues={};floor={};cast={};prop_static={};prop_heads={};motion=[];cache={};previous={}
step=int(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else 1
def add(dst,key,f,depth):
    row=dst.setdefault(key,dict(first=f,last=f,count=0,depth=0,peak_frame=f))
    if depth>row['depth']:row.update(depth=round(depth,4),peak_frame=f)
    row.update(last=f,count=row['count']+1)
for f in range(1,s.frame_end+1,step):
    s.frame_set(f)
    obs=[]
    for ob in solids:
        if ob.hide_render:continue
        key=(ob.name,tuple(v for row in ob.matrix_world for v in row))
        if key not in cache:cache[key]=bounds(ob)
        obs.append((ob,cache[key]))
    live=[(o,bounds(o)) for o in bodies if not o.hide_render]
    distances=[]
    for ob,bb in live:
        if bb[3].z<-.008:add(floor,ob.name,f,-bb[3].z)
        for other,other_bb in obs:
            dep=penetration(bb,other_bb)
            if dep:add(issues,ob.name+' / '+other.name,f,dep)
        current=tuple(tuple(ob.matrix_world@Vector(p)) for p in ob.bound_box)
        if ob.name in previous:
            distances.append(max((Vector(a)-Vector(b)).length for a,b in zip(current,previous[ob.name])))
        previous[ob.name]=current
    for i,(ob,bb) in enumerate(live):
        for other,other_bb in live[i+1:]:
            if ob.get('actor')==other.get('actor'):continue
            dep=penetration(bb,other_bb)
            if dep:add(cast,ob.name+' / '+other.name,f,dep)
    for key,ob in prop_meshes:
        if ob.hide_render:continue
        bb=bounds(ob)
        for other,other_bb in obs:
            dep=penetration(bb,other_bb)
            if dep:add(prop_static,key+': '+ob.name+' / '+other.name,f,dep)
        for other,other_bb in live:
            if not other.name.endswith(('HeadMesh','TorsoMesh')):continue
            dep=penetration(bb,other_bb)
            if dep:add(prop_heads,key+': '+ob.name+' / '+other.name,f,dep)
    motion.append(dict(frame=f,max_vertex_motion=round(max(distances,default=0),5),
        visible=[name for name,o in actors.items() if not o.hide_render]))
report=dict(scene_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
    frames=s.frame_end,step=step,body_static=issues,floor=floor,body_body=cast,
    prop_static=prop_static,prop_body=prop_heads,motion=motion,
    audio=[dict(name=st.name,start=st.frame_final_start,end=st.frame_final_end,mute=st.mute,volume=st.volume)
           for st in s.sequence_editor.strips_all if st.type=='SOUND'])
(OUT/'geometry-audit.json').write_text(json.dumps(report,indent=2),encoding='utf8')

