"""Repair the supplied extended-cut blocking; keep its assets, poses and performances."""
import bpy,json,sys,math,traceback,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Euler
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from contacts_ep26 import bounds,penetration
from kc import anim as A
OUT=HERE/'renders/EP22/fix-review'
S=bpy.context.scene
CACHE=np.load(OUT/'original-transforms.npz')
META=json.loads((OUT/'original-ownership.json').read_text())
ACTORS={o.get('actor'):o for o in S.objects if o.name.endswith('_Root') and o.get('actor')}
BODY={name:[o for o in root.children_recursive if o.type=='MESH' and
    any(o.name.endswith(p+'Mesh') for p in ('Torso','Head','ArmR','ArmL','LegR','LegL'))] for name,root in ACTORS.items()}
N=S.frame_end

def key_vectors(ob,path,values):
    for fc in list(A.fcurves(ob)):
        if fc.data_path==path:
            bag=ob.animation_data.action.layers[0].strips[0].channelbag(ob.animation_data.action_slot)
            bag.fcurves.remove(fc)
    ob.keyframe_insert(path,frame=1)
    curves=[c for c in A.fcurves(ob) if c.data_path==path]
    for fc in curves:
        fc.keyframe_points.clear()
        v=np.asarray(values)[:,fc.array_index]
        keep=[0]+[i for i in range(1,len(v)-1) if abs(v[i]-v[i-1])>1e-7 or abs(v[i+1]-v[i])>1e-7]+[len(v)-1]
        fc.keyframe_points.add(len(keep))
        fc.keyframe_points.foreach_set('co',[q for i in keep for q in (i+1,float(v[i]))])
        for p in fc.keyframe_points:p.interpolation='LINEAR'
        fc.update()

def rig_for(who):
    pivot=bpy.data.objects[who+'_Torso']
    return next(c.target for c in pivot.constraints if c.type=='COPY_ROTATION' and c.target)

def pose_patch(who,f,parts,restore=8):
    rig=rig_for(who)
    names=dict(Torso='Torso',Head='Head',ArmR='RightArm',ArmL='LeftArm',LegR='RightLeg',LegL='LeftLeg')
    for part,degrees in parts.items():
        bone=rig.pose.bones[names[part]];path=bone.path_from_id('rotation_euler')
        curves=[c for c in A.fcurves(rig) if c.data_path==path]
        start=max(1,f-5)
        before=[next(c for c in curves if c.array_index==i).evaluate(start) for i in range(3)]
        after=[next(c for c in curves if c.array_index==i).evaluate(f+restore) for i in range(3)]
        for frame,value,interp in ((start,before,'BEZIER'),(f,A.rad(degrees),'CONSTANT'),
                                   (f+3,A.rad(degrees),'BEZIER'),(f+restore,after,'CONSTANT')):
            bone.rotation_euler=value;bone.keyframe_insert('rotation_euler',frame=frame)
            A.set_interp(rig,path,frame,interp)

def pose_interval(who,part,a,z,degrees):
    rig=rig_for(who);bone=rig.pose.bones[dict(ArmL='LeftArm',ArmR='RightArm')[part]]
    path=bone.path_from_id('rotation_euler')
    curves=[c for c in A.fcurves(rig) if c.data_path==path]
    before=[next(c for c in curves if c.array_index==i).evaluate(a-5) for i in range(3)]
    after=[next(c for c in curves if c.array_index==i).evaluate(z+5) for i in range(3)]
    for fc in curves:
        for i in reversed(range(len(fc.keyframe_points))):
            if a-5<=fc.keyframe_points[i].co.x<=z+5:
                fc.keyframe_points.remove(fc.keyframe_points[i],fast=True)
    for f,value,interp in ((a-5,before,'BEZIER'),(a,A.rad(degrees),'CONSTANT'),(z,A.rad(degrees),'BEZIER'),(z+5,after,'CONSTANT')):
        bone.rotation_euler=value;bone.keyframe_insert('rotation_euler',frame=f);A.set_interp(rig,path,f,interp)

def moved(bb,d):
    c,a,h,lo,hi=bb
    return c+d,a,h,lo+d,hi+d

def mtv(a,b,margin=.014):
    if penetration(a,b)<.008:return None
    candidates=[]
    for axis in (0,1):
        candidates.extend((Vector(tuple((b[4][axis]-a[3][axis]+margin) if j==axis else 0 for j in range(3))),
                           Vector(tuple((b[3][axis]-a[4][axis]-margin) if j==axis else 0 for j in range(3)))))
    return min(candidates,key=lambda v:v.length)

def main():
    # Keep the courtyard architecture. Clear the performance lanes around its furniture.
    group=bpy.data.objects.new('Repair | fountain clearance',None);S.collection.objects.link(group)
    for ob in list(S.objects):
        if ob!=group and ob.parent is None and 'fountain' in ob.name.lower() and ob.type not in ('CAMERA','LIGHT'):
            ob.parent=group
    group.location.x=3.0
    for ob in S.objects:
        if ob.parent is None and ob.name.startswith(('West quad boxwood','East quad boxwood')):
            ob.location.y+=1.4
    hit=bpy.data.objects.get('Wrought iron campus bench.003')
    hit.location.x-=.9;hit.location.y+=.7
    # Continue the hook's defensive action instead of freezing through the narration.
    pose_patch('KC',57,dict(ArmL=(-105,-18,0),Torso=(8,0,-8)))
    pose_patch('Ninja 2',55,dict(ArmR=(-112,0,0),Torso=(13,0,8)))
    pose_patch('Michael',82,dict(ArmR=(-108,-18,0),Torso=(12,0,9)))
    pose_patch('Ninja 1',84,dict(Torso=(-17,0,-6),ArmR=(-78,18,0)))
    pose_patch('KC',111,dict(ArmL=(-114,-15,0),Head=(-5,0,8)))
    pose_patch('Ninja 3',109,dict(ArmR=(-118,0,0),Torso=(16,0,-8)))
    pose_patch('Brianna',226,dict(ArmL=(-112,8,0),Head=(2,0,0)),restore=24)
    # Correct the two receipt pickups with a real reach above the bench's front edge.
    pose_patch('KC',193,dict(Torso=(27,0,0),ArmR=(-62,15,0)),restore=13)
    pose_patch('KC',1536,dict(Torso=(27,0,0),ArmR=(-62,15,0)),restore=16)
    pose_interval('KC','ArmL',175,291,(-145,20,0))
    pose_interval('KC','ArmL',1498,2217,(-145,20,0))
    pose_interval('Michael','ArmR',1920,2217,(-65,10,0))
    solids=[o for o in S.objects if o.type=='MESH' and o.get('solid')]
    S.frame_set(1)
    obstacles=[(o,bounds(o)) for o in solids]
    camera_rows={};locations={name:[] for name in ACTORS};rotations={name:[] for name in ACTORS}
    prev_offsets={name:Vector() for name in ACTORS};prior_wanted={};corrections=[]
    cuts={m.frame for m in S.timeline_markers if m.camera}
    lines=sorted([st for st in S.sequence_editor.strips_all if st.type=='SOUND' and st.name.startswith('L')],key=lambda st:st.frame_final_start)
    prop_ids=json.loads(S['props'])
    for f in range(1,N+1):
        S.frame_set(f)
        old_heads={name:bpy.data.objects[name+'_Head'].matrix_world.translation.copy() for name in ACTORS}
        desired={}
        for name,root in ACTORS.items():
            p=Vector(CACHE['root|'+name][f-1])
            if name=='Michael':p.x-=.45
            if name=='Mir':p.x+=.55
            if name=='Brianna':p.y+=.65
            if name=='Carol' and f>=1498:p+=Vector((1.2,-.3,0))
            if name=='KC' and (175<=f<252 or f>=1530):p+=Vector((.30,.28,0))
            if name=='Terry' and f>=1949:p.y-=.6
            if name=='Terry' and f>=2100:p.y-=2.8*min(1,(f-2100)/15)
            if name=='Wayne' and 609<=f<660:p.y-=.7*min(1,(f-609)/10)
            if name=='Ninja 1' and 628<=f<793:
                p.x=-1.95+.2*(p.x+1.2);p.y=1.50+.3*(p.y-1.2)
            elif name=='Ninja 1' and 793<=f<1318:p+=Vector((-.4,-.2,0))
            if name=='Ninja 2' and 628<=f<1318:
                p.x=.30+.25*(p.x-.7);p.y=1.70+.15*(p.y-1.5)
            if name=='Ninja 3' and 511<=f<550:
                terry=Vector(CACHE['root|Terry'][f-1]);p.x=terry.x-.1;p.y=terry.y+1.25
            root.location=p
            if name.startswith('Ninja') and 628<=f<1318:
                target=Vector((-1.95,-.15)) if name=='Ninja 1' else Vector((0,.15))
                root.rotation_euler.z=math.atan2(target.x-p.x,-(target.y-p.y))
            desired[name]=p.copy()
        bpy.context.view_layer.update()
        for name,root in ACTORS.items():
            air=(name.startswith('Ninja') and f<=27) or (name=='Ninja 3' and 381<=f<=405) or \
                (name=='Ninja 2' and (596<=f<=615 or 1288<=f<=1317 or 1318<=f<1498)) or \
                (name=='Ninja 1' and 802<=f<=868) or (name=='Wayne' and 601<=f<=627)
            feet=[o for o in BODY[name] if 'Leg' in o.name]
            low=min(bounds(o)[3].z for o in feet)
            if not air:root.location.z+=.027-low
        bpy.context.view_layer.update()
        live=[name for name,r in ACTORS.items() if not r.hide_render]
        boxes={name:[bounds(o) for o in BODY[name]] for name in live}
        pos={name:ACTORS[name].location.copy() for name in ACTORS}
        def shift(name,d):
            pos[name]+=d;boxes[name]=[moved(bb,d) for bb in boxes[name]]
        for name in live:
            if f not in cuts and name in prior_wanted and (desired[name]-prior_wanted[name]).xy.length<.5:
                shift(name,prev_offsets[name]*.86)
        for iteration in range(12):
            count=0
            for name in live:
                for bi in range(len(boxes[name])):
                    bb=boxes[name][bi]
                    for ob,other in obstacles:
                        d=mtv(bb,other)
                        if d is not None:
                            shift(name,d);bb=boxes[name][bi];count+=1
            for i,name in enumerate(live):
                for other in live[i+1:]:
                    pair=None
                    for a in boxes[name]:
                        for b in boxes[other]:
                            d=mtv(a,b,.018)
                            if d is not None and (pair is None or d.length<pair.length):pair=d
                    if pair is not None:
                        shift(name,pair*.5);shift(other,-pair*.5);count+=1
            if not count:break
        for name,root in ACTORS.items():
            root.location=pos[name]
            locations[name].append(list(pos[name]));rotations[name].append(list(root.rotation_euler))
            prev_offsets[name]=pos[name]-desired[name];prev_offsets[name].z=0
            prior_wanted[name]=desired[name]
        bpy.context.view_layer.update()
        active=next((st for st in lines if st.frame_final_start<=f<st.frame_final_end),None)
        speaker=active.name.split(' · ')[1] if active and ' · ' in active.name else None
        if speaker not in live:speaker=None
        old_cam=Matrix(CACHE['camera_matrix'][f-1]);old_eye=old_cam.translation
        # Follow the shot's original subject after clearing that subject's blocking.
        principal=speaker or min(live,key=lambda n:(old_heads[n]-old_eye).length)
        delta=bpy.data.objects[principal+'_Head'].matrix_world.translation-old_heads[principal]
        matrix=old_cam.copy();matrix.translation+=delta
        camera_rows.setdefault(META['cameras'][f-1],[]).append((f,matrix))
        if f%150==0:
            (OUT/'repair-progress.json').write_text(json.dumps(dict(frame=f,total=N)),encoding='utf8')
    for name,root in ACTORS.items():
        key_vectors(root,'location',locations[name]);key_vectors(root,'rotation_euler',rotations[name])
    # Camera matrices are sampled per shot so new positions never drift between cuts.
    for name,rows in camera_rows.items():
        cam=bpy.data.objects[name]
        cam.animation_data_clear()
        for f,matrix in rows:
            cam.matrix_world=matrix;cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
        for fc in A.fcurves(cam):
            for p in fc.keyframe_points:p.interpolation='LINEAR'
    S['repair_source_sha256']='133497b617b7a72acf3cd3d69e5f355fb3a9f0591e11c9f67ac6fd9f30fdefac'
    S['repair_stage']='Blocking clearance, prior to prop choreography and timing edits'
    S.frame_set(1);bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'ep22_fix_blocking.blend'))

if __name__=='__main__':
    try:main();(OUT/'repair-error.log').unlink(missing_ok=True)
    except Exception:
        (OUT/'repair-error.log').write_text(traceback.format_exc(),encoding='utf8');raise
