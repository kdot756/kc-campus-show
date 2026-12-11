"""Apply the same frame edits to every native track, camera, expression and audio strip."""
import bpy,json,sys,numpy as np,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from kc import anim as A
OUT=HERE/'renders/EP22/fix-review';S=bpy.context.scene
P=json.loads((OUT/'fixed-timeline.json').read_text(encoding='utf8'))
META=json.loads((OUT/'original-ownership.json').read_text())
def boundary(f):return f-sum(max(0,min(f,z)-a) for a,z in P['removed_ranges'])
try:
    ids=[*bpy.data.objects,*bpy.data.cameras,*bpy.data.lights,*bpy.data.curves,*bpy.data.meshes,S]
    ids.extend(m.node_tree for m in bpy.data.materials if m.node_tree)
    curves={fc.as_pointer():fc for id in ids for fc in A.fcurves(id)}
    for fc in curves.values():
        values=np.array([fc.evaluate(f) for f in P['keep_frames']])
        for mod in list(fc.modifiers):fc.modifiers.remove(mod)
        keep=[0]+[i for i in range(1,len(values)-1) if abs(values[i]-values[i-1])>1e-7 or abs(values[i+1]-values[i])>1e-7]+[len(values)-1]
        fc.keyframe_points.clear();fc.keyframe_points.add(len(keep))
        fc.keyframe_points.foreach_set('co',[x for i in keep for x in (i+1,float(values[i]))])
        interp='CONSTANT' if any(x in fc.data_path for x in ('hide_render','hide_viewport','default_value','influence')) else 'LINEAR'
        for k in fc.keyframe_points:k.interpolation=interp
        fc.update()
    S.timeline_markers.clear();shots=[]
    for f,old in enumerate(P['keep_frames'],1):
        name=META['cameras'][old-1]
        if not shots or shots[-1]['camera']!=name:
            if shots:shots[-1]['f1']=f
            shots.append(dict(f0=f,f1=P['end'],camera=name,context=name,style='REPAIRED'))
            marker=S.timeline_markers.new(name,frame=f);marker.camera=bpy.data.objects[name]
    for st in S.sequence_editor.strips_all:
        if st.type!='SOUND':continue
        if st.name.startswith('L'):
            row=next(r for r in P['lines'] if r['id']==st.name.split()[0])
            st.frame_start=row['f0'];st.frame_final_duration=row['f1']-row['f0'];st.mute=True
        else:
            old=st.sound;new=bpy.data.sounds.load(str(OUT/'audio/EP22-fixed-mix.wav'),check_existing=False);new.pack()
            st.sound=new;st.frame_start=1;st.frame_final_duration=P['frames'];st.mute=False;st.volume=1
            if old.users==0:bpy.data.sounds.remove(old)
    S.frame_start=1;S.frame_end=P['frames'];S['shots']=json.dumps(shots)
    S['repair_stage']='Pacing and blocking repair; full validation pending'
    (OUT/'retimed-shots.json').write_text(json.dumps([r['f0'] for r in shots]))
    S['repair_timeline']=json.dumps({k:v for k,v in P.items() if k!='keep_frames'})
    S['repair_removed_seconds']=P['removed_seconds']
    S.frame_set(1);bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'ep22_fixed.blend'))
    (OUT/'retime-error.log').unlink(missing_ok=True)
except Exception:
    (OUT/'retime-error.log').write_text(traceback.format_exc(),encoding='utf8');raise

