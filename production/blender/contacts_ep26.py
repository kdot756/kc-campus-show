"""Frame-by-frame oriented bounding-box contact review for EP26."""
import json,hashlib
import sys
from pathlib import Path
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
SCENE=bpy.context.scene
OUT=HERE/'renders/EP26'

def bounds(ob):
    pts=[ob.matrix_world@Vector(p) for p in ob.bound_box]
    center=sum(pts,Vector())/8
    axes=[(ob.matrix_world.to_3x3()@Vector(v)).normalized() for v in ((1,0,0),(0,1,0),(0,0,1))]
    half=[max(abs((p-center).dot(a)) for p in pts) for a in axes]
    lo=Vector(tuple(min(p[i] for p in pts) for i in range(3)))
    hi=Vector(tuple(max(p[i] for p in pts) for i in range(3)))
    return center,axes,half,lo,hi

def penetration(a,b):
    ca,aa,ha,la,ua=a;cb,ab,hb,lb,ub=b
    if any(min(ua[i],ub[i])-max(la[i],lb[i])<.008 for i in range(3)):
        return 0
    delta=cb-ca
    depth=100.
    axes=aa+ab+[x.cross(y) for x in aa for y in ab]
    for axis in axes:
        if axis.length<1e-6: continue
        axis=axis.normalized()
        overlap=sum(h*abs(axis.dot(v)) for h,v in zip(ha,aa))+sum(h*abs(axis.dot(v)) for h,v in zip(hb,ab))-abs(delta.dot(axis))
        if overlap<.008:return 0
        depth=min(depth,overlap)
    return depth

def scan(step=1):
    actors=json.loads(SCENE['actors'])
    bodies=[o for o in SCENE.objects if o.type=='MESH' and o.get('actor') in actors and
            any(o.name.endswith(p+'Mesh') for p in ('Torso','ArmR','ArmL','LegR','LegL','Head'))]
    obstacles=[o for o in SCENE.objects if o.type=='MESH' and
               (o.get('solid') or any(t in o.name for t in ('Oak study chair','Library double door','Library floor')))]
    prop_roots={k:bpy.data.objects[v] for k,v in json.loads(SCENE['props']).items()}
    prop_meshes=[(key,o) for key,root in prop_roots.items() if key not in ('monster','core','guide','fine')
                 for o in root.children_recursive if o.type=='MESH']
    monster=[o for o in prop_roots['monster'].children_recursive if o.type=='MESH' and
             any(t in o.name for t in ('Golem packet torso','Golem exam head','Layered packet arm','Paper golem fist'))]
    groups={}
    floor_issues={}
    props={};cast_contacts={};prop_body={};book_monster={}
    def record(dst,key,f,dep):
        v=dst.setdefault(key,dict(first=f,last=f,max_depth=0,count=0,peak_frame=f))
        if dep>v['max_depth']:v.update(max_depth=round(dep,4),peak_frame=f)
        v.update(last=f,count=v['count']+1)
    cached={}
    for f in range(1,SCENE.frame_end+1,step):
        SCENE.frame_set(f)
        obs=[]
        for ob in obstacles:
            if ob.hide_render:continue
            key=(ob.name,tuple(v for row in ob.matrix_world for v in row))
            if key not in cached:cached[key]=bounds(ob)
            obs.append((ob,cached[key]))
        for body in bodies:
            if body.hide_render:continue
            bb=bounds(body)
            if bb[3].z<-.008:
                key=body.name
                v=floor_issues.setdefault(key,dict(first=f,last=f,minimum_z=0,count=0))
                v.update(last=f,minimum_z=min(v['minimum_z'],round(bb[3].z,4)),count=v['count']+1)
            for ob,obounds in obs:
                if ob.name=='Library floor':continue
                dep=penetration(bb,obounds)
                if dep:
                    key=body.name+' / '+ob.name
                    record(groups,key,f,dep)
        live=[(o,bounds(o)) for o in (*bodies,*monster) if not o.hide_render]
        for i,(ob,bb) in enumerate(live):
            for other,other_bb in live[i+1:]:
                if ob.get('actor')==other.get('actor'):continue
                dep=penetration(bb,other_bb)
                if dep:record(cast_contacts,ob.name+' / '+other.name,f,dep)
        for key,ob in prop_meshes:
            if ob.hide_render:continue
            bb=bounds(ob)
            for other,other_bb in obs:
                dep=penetration(bb,other_bb)
                if dep:record(props,key+': '+ob.name+' / '+other.name,f,dep)
            for other,other_bb in live:
                if key in ('code','textbook') and other in monster:
                    dep=penetration(bb,other_bb)
                    if dep>.015:record(book_monster,key+': '+ob.name+' / '+other.name,f,dep)
                if not any(other.name.endswith(p+'Mesh') for p in ('Head','Torso','LegR','LegL')):continue
                # The wing's tip deliberately reaches Wayne's mouth for the bite.
                if key=='wing' and other.name=='Wayne_HeadMesh':continue
                dep=penetration(bb,other_bb)
                if dep:record(prop_body,key+': '+ob.name+' / '+other.name,f,dep)
    result=dict(scene_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
                frame_count=SCENE.frame_end,sampling_step=step,body_furniture=groups,floor=floor_issues,
                prop_furniture=props,cast_and_monster=cast_contacts,prop_body=prop_body,book_monster=book_monster,
                passed=not(groups or floor_issues or props or cast_contacts or prop_body or book_monster))
    (OUT/'body-contacts.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))

if __name__=='__main__':scan(int(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else 1)
