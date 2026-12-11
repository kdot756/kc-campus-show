"""Keep smoothed poses clear, then rebuild their actual rigid hand grips."""
import bpy,json,sys,math,traceback,numpy as np
from pathlib import Path
from mathutils import Matrix,Vector,Euler
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from repair_ep22_fix import key_vectors,mtv,moved
from contacts_ep26 import bounds
from kc import anim as A
S=bpy.context.scene;O=H/'renders/EP22/smooth-review';C=np.load(O/'delivered-motion.npz');M=json.loads((O/'motion-meta.json').read_text());P=json.loads((H/'renders/EP22/fix-review/fixed-timeline.json').read_text());OLD=json.loads((H/'renders/EP22/fix-review/original-ownership.json').read_text());N=S.frame_end
actors={n:bpy.data.objects[n+'_Root'] for n in M['actors']};body={n:[o for o in r.children_recursive if o.type=='MESH' and o.name.endswith(('TorsoMesh','HeadMesh','ArmRMesh','ArmLMesh','LegRMesh','LegLMesh'))] for n,r in actors.items()};props={k:bpy.data.objects[v] for k,v in M['props'].items()}
def curves_values(ob,path):
 cs={c.array_index:c for c in A.fcurves(ob) if c.data_path==path};return np.array([[cs[i].evaluate(f) if i in cs else getattr(ob,path)[i] for i in range(3)] for f in range(1,N+1)])
def gauss(v):
 k=np.array([1,4,6,4,1])/16;return np.column_stack([np.convolve(np.pad(v[:,i],2,mode='edge'),k,'valid') for i in range(3)])
def spread(v,visible):
 outpos=np.zeros_like(v);outneg=np.zeros_like(v)
 for d,w in [(-5,.08),(-4,.2),(-3,.42),(-2,.7),(-1,.92),(0,1),(1,.92),(2,.7),(3,.42),(4,.2),(5,.08)]:
  a=max(0,-d);z=min(N,N-d);src=v[a:z]*w;valid=visible[a:z]&visible[a+d:z+d];src=src*valid[:,None]
  outpos[a+d:z+d]=np.maximum(outpos[a+d:z+d],src);outneg[a+d:z+d]=np.minimum(outneg[a+d:z+d],src)
 return outpos+outneg
try:
 report=json.loads((O/'geometry-audit.json').read_text());check=set()
 for kind in ('body_static','body_body'):
  for row in report[kind].values():check.update(range(max(1,row['first']-12),min(N,row['last']+12)+1))
 positions={n:curves_values(r,'location') for n,r in actors.items()};solids=[(o,bounds(o)) for o in S.objects if o.type=='MESH' and o.get('solid')];passes=[]
 for iteration in range(7):
  corrections={n:np.zeros((N,3)) for n in actors};hits=0
  for f in sorted(check):
   S.frame_set(f)
   for n,r in actors.items():r.location=positions[n][f-1]
   bpy.context.view_layer.update();live=[n for n,r in actors.items() if not r.hide_render];boxes={n:[bounds(o) for o in body[n]] for n in live};delta={n:Vector() for n in live}
   def shift(n,d):
    delta[n]+=d;boxes[n]=[moved(bb,d) for bb in boxes[n]]
   count=0
   for _ in range(14):
    changed=0
    for n in live:
     for bi in range(len(boxes[n])):
      for ob,other in solids:
       if ob.hide_render:continue
       d=mtv(boxes[n][bi],other,.026)
       if d is not None:shift(n,d);changed+=1
    for i,n in enumerate(live):
     for other in live[i+1:]:
      choices=[d for x in boxes[n] for y in boxes[other] if (d:=mtv(x,y,.024)) is not None]
      if choices:
       d=min(choices,key=lambda x:x.length);shift(n,d*.5);shift(other,-d*.5);changed+=1
    count+=changed
    if not changed:break
   if count:hits+=1
   for n in live:corrections[n][f-1]=delta[n]
  passes.append(dict(pass_index=iteration,contact_frames=hits,max_correction=max(float(np.max(np.linalg.norm(v,axis=1))) for v in corrections.values())))
  (O/'contact-progress.json').write_text(json.dumps(passes,indent=2))
  if not hits:break
  for n,r in actors.items():positions[n]+=spread(corrections[n],C['visible|'+n])*1.025
 for n,r in actors.items():key_vectors(r,'location',positions[n])
 # Use the delivered grips as local transforms, so the smoothed limbs carry their props.
 holders={k:[OLD['holders'][k][f-1] for f in P['keep_frames']] for k in props}
 for i,old in enumerate(P['keep_frames']):
  if 237<=old<255:holders['note'][i]=None
 local={};desired={k:[None]*N for k in props}
 for k in props:
  local[k]=[None]*N;h=holders[k];i=0
  while i<N:
   a=i;holder=h[i]
   while i<N and h[i]==holder:i+=1
   z=i
   if holder:
    who,side=holder.rsplit('_Hand',1);mats=[Matrix(C['hand|'+who+'|'+side][j]).inverted()@Matrix(C['worldprop|'+k][j]) for j in range(a,z)]
   else:mats=[Matrix(m) for m in C['worldprop|'+k][a:z]]
   loc=gauss(np.array([list(m.translation) for m in mats]));rot=gauss(np.unwrap(np.array([list(m.to_euler()) for m in mats]),axis=0))
   for j in range(a,z):local[k][j]=Matrix.Translation(Vector(loc[j-a]))@Euler(rot[j-a]).to_matrix().to_4x4()
 for f in range(1,N+1):
  S.frame_set(f)
  for k in props:
   holder=holders[k][f-1];desired[k][f-1]=(bpy.data.objects[holder].matrix_world@local[k][f-1]) if holder else local[k][f-1]
 for k,matrices in desired.items():
  h=holders[k];i=0
  while i<N:
   if h[i]:i+=1;continue
   a=i
   while i<N and not h[i]:i+=1
   z=i
   if a>0:
    delta=matrices[a-1].translation-matrices[a].translation
    for j in range(a,min(z,a+12)):
     t=(j-a)/max(1,min(12,z-a)-1);matrices[j].translation+=delta*(1-t)**2
   if z<N:
    delta=matrices[z].translation-matrices[z-1].translation
    for j in range(max(a,z-10),z):
     t=(j-max(a,z-10)+1)/(z-max(a,z-10));matrices[j].translation+=delta*t*t
  ob=props[k];key_vectors(ob,'location',[list(m.translation) for m in matrices]);prior=Euler((0,0,0));angles=[]
  for mat in matrices:prior=mat.to_quaternion().to_euler('XYZ',prior);angles.append(list(prior))
  key_vectors(ob,'rotation_euler',angles)
 # The prop insert follows the newly smoothed hand motion.
 for shot in json.loads(S['shots']):
  cam=bpy.data.objects[shot['camera']]
  if cam.data.type!='ORTHO':continue
  for f in range(shot['f0'],shot['f1']):
   S.frame_set(f);m=props['note'].matrix_world;aim=m.translation;normal=m.to_quaternion()@Vector((0,0,1));cam.location=aim+normal*.04;cam.rotation_euler=(-normal).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
 S['motion_revision']='Smoothed native poses, gait, paths, hand grips and camera tracking; collision audit pending'
 S.frame_set(1);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(H/'ep22_smooth_grips.blend'));(O/'contact-smoothing-error.log').unlink(missing_ok=True)
except Exception:
 (O/'contact-smoothing-error.log').write_text(traceback.format_exc());raise
