"""Smooth native EP22 kinematics without changing cuts, voices, expressions or runtime."""
import bpy,sys,json,math,traceback,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Euler
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from kc import anim as A
from repair_ep22_fix import key_vectors
S=bpy.context.scene;O=H/'renders/EP22/smooth-review';C=np.load(O/'delivered-motion.npz');M=json.loads((O/'motion-meta.json').read_text());N=M['frames'];CUTS={r['f0']-1 for r in M['shots']}
ACTORS={n:bpy.data.objects[n+'_Root'] for n in M['actors']}
RIGS={n:next(c.target for c in bpy.data.objects[n+'_Torso'].constraints if c.type=='COPY_ROTATION' and c.target) for n in ACTORS}
FIGHT=np.zeros(N,bool);FIGHT[:135]=True;FIGHT[538:1427]=True

def segments(who):
 vis=C['visible|'+who];loc=C['root|'+who+'|location'];breaks={0,N}
 for i in range(1,N):
  if vis[i]!=vis[i-1] or (i in CUTS and np.linalg.norm(loc[i]-loc[i-1])>1.8):breaks.add(i)
 b=sorted(breaks);return list(zip(b,b[1:]))

def gauss(v,sigma,half):
 if len(v)<3:return v.copy()
 x=np.arange(-half,half+1);k=np.exp(-.5*(x/sigma)**2);k/=k.sum()
 out=np.empty_like(v,dtype=float)
 for i in range(v.shape[1]):out[:,i]=np.convolve(np.pad(v[:,i],half,mode='edge'),k,mode='valid')
 return out

def filtered(v,who,kind,angular=False):
 out=v.copy();splits=segments(who)
 for a,z in splits:
  if not C['visible|'+who][a]:continue
  src=np.unwrap(v[a:z],axis=0) if angular else v[a:z]
  if kind=='yaw':calm=gauss(src,2.5,7);fight=gauss(src,1.6,5)
  elif kind=='leg':calm=gauss(src,.9,3);fight=gauss(src,.8,2)
  elif kind=='root':calm=gauss(src,1.5,5);fight=gauss(src,1.2,4)
  else:calm=gauss(src,1.9,6);fight=gauss(src,1.05,3)
  # Cross-fade the smoothing strength, preserving the actual combat timing.
  energy=gauss(FIGHT[a:z,None].astype(float),2,6)
  out[a:z]=calm*(1-energy)+fight*energy
 return out

def set_bone(rig,bone_name,values):
 bone=rig.pose.bones[bone_name];path=bone.path_from_id('rotation_euler');curves=[c for c in A.fcurves(rig) if c.data_path==path]
 for fc in curves:
  fc.keyframe_points.clear();fc.keyframe_points.add(N);fc.keyframe_points.foreach_set('co',[q for f in range(N) for q in (f+1,float(values[f,fc.array_index]))])
  for k in fc.keyframe_points:k.interpolation='LINEAR'
  fc.update()

try:
 arrays={};metrics=[]
 for who,root in ACTORS.items():
  for path,kind,angular in [('location','root',False),('rotation_euler','yaw',True)]:
   old=C['root|'+who+'|'+path];new=filtered(old,who,kind,angular);key_vectors(root,path,new);arrays['root|'+who+'|'+path]=new
  rig=RIGS[who]
  for bone in ('Torso','Head','RightArm','LeftArm','RightLeg','LeftLeg'):
   old=C['bone|'+who+'|'+bone];new=filtered(old,who,'leg' if 'Leg' in bone else 'pose',True);set_bone(rig,bone,new);arrays['bone|'+who+'|'+bone]=new
   live=np.flatnonzero(C['visible|'+who]);steps=[i for i in live if i>0 and C['visible|'+who][i-1] and i not in CUTS]
   before=np.linalg.norm(np.diff(np.unwrap(old,axis=0),axis=0),axis=1);after=np.linalg.norm(np.diff(new,axis=0),axis=1)
   metrics.append(dict(actor=who,bone=bone,old_hard_steps=sum(before[i-1]>.4363 for i in steps),new_hard_steps=sum(after[i-1]>.4363 for i in steps)))
  # FK foot-lift locations are separate from the armature rotations.
  for part in ('Torso','Head','ArmL','ArmR','LegL','LegR'):
   ob=bpy.data.objects[who+'_'+part];cs={c.array_index:c for c in A.fcurves(ob) if c.data_path=='location' and not c.mute}
   if not cs:continue
   old=np.array([[cs[i].evaluate(f) if i in cs else ob.location[i] for i in range(3)] for f in range(1,N+1)])
   new=filtered(old,who,'leg' if 'Leg' in part else 'pose');key_vectors(ob,'location',new)
 # Smooth camera movement within shots; editorial cuts stay hard cuts.
 for shot in M['shots']:
  a,z=shot['f0']-1,shot['f1']-1;cam=bpy.data.objects[shot['camera']]
  if cam.data.type=='ORTHO':continue
  loc=C['camera'][a:z,:3,3];rot=np.array([list(Matrix(m).to_euler()) for m in C['camera'][a:z]])
  loc=gauss(loc,2.2,6);rot=gauss(np.unwrap(rot,axis=0),2.2,6)
  for i,f in enumerate(range(a+1,z+1)):
   cam.location=loc[i];cam.rotation_euler=rot[i];cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
 np.savez_compressed(O/'smoothed-kinematics.npz',**arrays)
 (O/'smoothing-metrics.json').write_text(json.dumps(dict(joints=metrics,old_hard_pose_steps=sum(r['old_hard_steps'] for r in metrics),new_hard_pose_steps=sum(r['new_hard_steps'] for r in metrics),runtime_unchanged=True),indent=2,default=int))
 S['motion_revision']='Continuous pose, walking and camera interpolation; contact validation pending'
 S.frame_set(1);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(H/'ep22_smooth_body.blend'));(O/'body-smoothing-error.log').unlink(missing_ok=True)
except Exception:
 (O/'body-smoothing-error.log').write_text(traceback.format_exc());raise

