"""Bake actual hand grips and continuous receipt transfers in the repaired blocking."""
import bpy,json,sys,math,numpy as np,traceback
from pathlib import Path
from mathutils import Matrix,Vector,Euler,Quaternion
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from repair_ep22_fix import key_vectors
from contacts_ep26 import bounds,penetration
from kc import anim as A
S=bpy.context.scene;OUT=HERE/'renders/EP22/fix-review'
CACHE=np.load(OUT/'original-transforms.npz');META=json.loads((OUT/'original-ownership.json').read_text())
PROPS={k:bpy.data.objects[v] for k,v in json.loads(S['props']).items() if k!='flap'}
ACTORS={o.get('actor'):o for o in S.objects if o.name.endswith('_Root') and o.get('actor')}
N=S.frame_end

def interpolate(a,b,t,lift=0):
    loc=a.translation.lerp(b.translation,t);loc.z+=4*lift*t*(1-t)
    q=a.to_quaternion().slerp(b.to_quaternion(),t)
    return Matrix.Translation(loc)@q.to_matrix().to_4x4()

def main():
    local={}
    for key,ob in PROPS.items():
        first=next((i for i,h in enumerate(META['holders'][key]) if h),None)
        if first is None:continue
        S.frame_set(first+1);hand=bpy.data.objects[META['holders'][key][first]]
        local[key]=hand.matrix_world.inverted()@ob.matrix_world
    desired={k:[] for k in PROPS};ownership={k:list(v) for k,v in META['holders'].items()}
    for i in range(236,254):ownership['note'][i]=None
    for f in range(1,N+1):
        S.frame_set(f)
        for key,ob in PROPS.items():
            target=ownership[key][f-1]
            if target:
                hand=bpy.data.objects[target]
                if key=='note':
                    who=target.rsplit('_Hand',1)[0];yaw=ACTORS[who].rotation_euler.z
                    forward=Euler((0,0,yaw)).to_matrix()@Vector((0,-1,0))
                    loc=hand.matrix_world.translation+forward*.10+Vector((0,0,.18))
                    rot=Euler((math.pi/2,0,yaw)).to_matrix().to_4x4()
                    matrix=Matrix.Translation(loc)@rot
                elif key=='bat' and f>=1920:
                    who=target.rsplit('_Hand',1)[0]
                    matrix=Matrix.Translation(hand.matrix_world.translation)@Euler((0,0,ACTORS[who].rotation_euler.z)).to_matrix().to_4x4()
                else:matrix=hand.matrix_world@local[key]
            else:matrix=Matrix(CACHE['prop|'+key][f-1])
            desired[key].append(matrix)
    # Resolve free-flight endpoints to the same prop's actual hands and landing.
    for key,matrices in desired.items():
        holders=ownership[key];i=0
        while i<N:
            if holders[i]:i+=1;continue
            a=i
            while i<N and not holders[i]:i+=1
            z=i
            if key=='note' and a==236:
                start=matrices[a-1];end=Matrix(CACHE['prop|note'][253])
                for j in range(a,z):matrices[j]=interpolate(start,end,(j-a+1)/(z-a),.18)
                continue
            if a>0:
                delta=matrices[a-1].translation-matrices[a].translation
                for j in range(a,min(z,a+12)):
                    t=(j-a)/max(1,min(z-a,12)-1)
                    matrices[j]=matrices[j].copy();matrices[j].translation+=delta*(1-t)**2
            if z<N:
                delta=matrices[z].translation-matrices[z-1].translation
                for j in range(max(a,z-8),z):
                    t=(j-max(a,z-8)+1)/(z-max(a,z-8))
                    matrices[j]=matrices[j].copy();matrices[j].translation+=delta*t*t
                    if key=='note':
                        q=matrices[j].to_quaternion().slerp(matrices[z].to_quaternion(),t)
                        matrices[j]=Matrix.Translation(matrices[j].translation)@q.to_matrix().to_4x4()
    for key,ob in PROPS.items():
        ob.constraints.clear()
        key_vectors(ob,'location',[list(m.translation) for m in desired[key]])
        prior=Euler((0,0,0));angles=[]
        for m in desired[key]:
            prior=m.to_quaternion().to_euler('XYZ',prior);angles.append(list(prior))
        key_vectors(ob,'rotation_euler',angles)
        key_vectors(ob,'scale',[[1,1,1]]*N)
    # The receipt's close-up follows the printed front, rather than looking into a torso.
    camera=bpy.data.objects[META['cameras'][1587]]
    for f in range(1588,1642):
        m=desired['note'][f-1];target=m.translation
        normal=m.to_quaternion()@Vector((0,0,1))
        eye=target+normal*1.05
        camera.location=eye;camera.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler()
        camera.keyframe_insert('location',frame=f);camera.keyframe_insert('rotation_euler',frame=f)
        camera.data.lens=72;camera.data.keyframe_insert('lens',frame=f)
    S['repair_stage']='Blocking clearance and baked rigid grips; pending timing edit'
    S['repair_grip_method']='One prop instance; sampled hand matrices; receipt held by its lower edge'
    S.frame_set(1);bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'ep22_fix_props.blend'))

try:main();(OUT/'props-error.log').unlink(missing_ok=True)
except Exception:
    (OUT/'props-error.log').write_text(traceback.format_exc(),encoding='utf8');raise
