"""Blender measurements for future episodes; no scene is saved by these checks.
Calibration thresholds: v21_thresholds.json. Uncalibrated defaults from 3.6:
contrast .15, saturation .22, white <=45%, hook 60f, dialogue 75f,
hook rotation 10deg/3 poses, stakes caps 86px at 1920. See calibration report
for measured EP12/EP32 values and any evidence that cannot be separated.
Meaningful camera change: >=.25m / 5deg / 3mm lens. Calibration found
EP12 hook moves 6.556m, EP32 repeats a .100m drift three times. Merge
identical framing ranges so camera renaming cannot reset the hold timer.
"""
import json,math,re,sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as project
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'qa'))
from v21_core import ROOT,thresholds,image_metrics,color_issues,bad_runs,report
from kc.anim import fcurves

def episode(scene):return str(scene.get('episode',scene.get('episode_id','UNKNOWN')))
def output(scene):return HERE/'renders'/episode(scene)
def plan(scene):return json.loads((ROOT/'Audio'/episode(scene)/'timeline.json').read_text(encoding='utf-8'))
def meta(scene):return json.loads(scene.get('qa_v21','{}'))
def ranges(scene):
    markers=sorted([m for m in scene.timeline_markers if m.camera],key=lambda m:m.frame)
    return [dict(f0=m.frame,f1=markers[i+1].frame if i+1<len(markers) else scene.frame_end+1,camera=m.camera.name)
            for i,m in enumerate(markers)]
def camera(scene,f):return bpy.data.objects[max((m for m in scene.timeline_markers if m.camera and m.frame<=f),key=lambda m:m.frame).camera.name]
def visible(scene,obj,cam):
    if obj.hide_render:return False
    q=project(scene,cam,obj.matrix_world.translation)
    return q.z>0 and 0<=q.x<=1 and 0<=q.y<=1
def active_meshes(root):
    return [o for o in [root,*root.children_recursive] if o.type=='MESH' and not o.hide_render]
def components(mesh):
    parents=list(range(len(mesh.vertices)))
    def find(a):
        while parents[a]!=a:parents[a]=parents[parents[a]];a=parents[a]
        return a
    for edge in mesh.edges:
        a,b=map(find,edge.vertices);parents[a]=b
    return len({find(i) for i in range(len(parents))})
def actor_parts():
    result={}
    for root in bpy.context.scene.objects:
        if root.name.endswith('_Root') and root.get('actor'):
            result[str(root.get('actor'))]={o.name.rsplit('_',1)[-1]:o for o in [root,*root.children_recursive]
                if o.name.rsplit('_',1)[-1] in ('Root','Head','Torso','ArmR','ArmL')}
    return result
def render_rgb(scene,f,path):
    scene.frame_set(f);scene.camera=camera(scene,f)
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    image=bpy.data.images.load(str(path),check_existing=False);image.colorspace_settings.name='Non-Color'
    w,h=image.size;rgb=np.array(image.pixels[:],dtype=np.float32).reshape(h,w,4)[...,:3]
    bpy.data.images.remove(image);return rgb
def material_color(obj):
    if not obj.active_material:return None
    m=obj.active_material
    if m.use_nodes:
        for n in m.node_tree.nodes:
            for name in ('Base Color','Color'):
                if name in n.inputs and hasattr(n.inputs[name].default_value,'__len__'):
                    if n.inputs[name].is_linked:return list(m.diffuse_color)
                    return list(n.inputs[name].default_value)[:4]
    return list(m.diffuse_color)
def bounds_pixels(scene,obj,cam):
    pts=[project(scene,cam,obj.matrix_world@Vector(p)) for p in obj.bound_box]
    w,h=scene.render.resolution_x,scene.render.resolution_y
    return dict(x0=min(p.x for p in pts)*w,x1=max(p.x for p in pts)*w,
                y0=min(p.y for p in pts)*h,y1=max(p.y for p in pts)*h,
                in_frame=all(p.z>0 and 0<=p.x<=1 and 0<=p.y<=1 for p in pts))

def look(scene,folder=None,render=True,calibration=False):
    folder=Path(folder or output(scene));folder.mkdir(parents=True,exist_ok=True)
    cfg=meta(scene);p=plan(scene);t=thresholds();issues=[];shots=ranges(scene);samples=[]
    for i,s in enumerate(shots):
        f=(s['f0']+s['f1']-1)//2;path=folder/f'mid-{i:03d}-f{f:04d}.png'
        if render:rgb=render_rgb(scene,f,path)
        else:
            im=bpy.data.images.load(str(path),check_existing=False);im.colorspace_settings.name='Non-Color'
            rgb=np.array(im.pixels[:],dtype=np.float32).reshape(im.size[1],im.size[0],4)[...,:3];bpy.data.images.remove(im)
        values=image_metrics(rgb);samples.append({**s,'frame':f,'metrics':values})
        issues.extend(f"{s['camera']}: {x}" for x in color_issues(values,t))
        if any(max(s['f0'],r['f0'])<min(s['f1'],r['f1']) for r in p['lines']) and s['f1']-s['f0']>t['dialogue_hold_max']:issues.append('Dialogue camera hold '+s['camera'])
    # Merge consecutive ranges that reset to substantially the same framing.
    effective=[];prior_start=None
    for shot in shots:
        c=bpy.data.objects[shot['camera']];scene.frame_set(shot['f0']);m=c.matrix_world.copy();ln=c.data.lens
        scene.frame_set(shot['f1']-1);endmat=c.matrix_world.copy()
        moving=(endmat.translation-m.translation).length>=.25 or math.degrees(m.to_quaternion().rotation_difference(endmat.to_quaternion()).angle)>=5 or abs(c.data.lens-ln)>=3
        same=prior_start is not None and (m.translation-prior_start[0].translation).length<.25 and math.degrees(m.to_quaternion().rotation_difference(prior_start[0].to_quaternion()).angle)<5 and abs(ln-prior_start[1])<3
        if effective and same and not moving and not effective[-1]['moving']:effective[-1]['f1']=shot['f1']
        else:effective.append(dict(f0=shot['f0'],f1=shot['f1'],moving=moving))
        prior_start=(m,ln)
    if effective[0]['f1']-effective[0]['f0']>t['hook_hold_max'] and not effective[0]['moving']:issues.append('Effective hook hold exceeds limit across repeated framings')
    # A moving hook can exceed the static hold limit, but a frozen camera cannot.
    hook=shots[0];cam=bpy.data.objects[hook['camera']];scene.frame_set(hook['f0']);a=cam.matrix_world.copy();lens=cam.data.lens
    scene.frame_set(min(hook['f1']-1,hook['f0']+int(t['hook_hold_max'])))
    hook_move=(cam.matrix_world.translation-a.translation).length
    hook_angle=math.degrees(a.to_quaternion().rotation_difference(cam.matrix_world.to_quaternion()).angle)
    hook_lens=abs(cam.data.lens-lens)
    if hook['f1']-hook['f0']>t['hook_hold_max'] and hook_move<.05 and hook_angle<2 and hook_lens<1:issues.append('Hook camera hold exceeds limit without movement')
    signatures=[]
    for i,s in enumerate(shots):
        cam=bpy.data.objects[s['camera']];scene.frame_set(s['f0']);a=cam.matrix_world.copy();la=cam.data.lens
        scene.frame_set(s['f1']-1);b=cam.matrix_world.copy()
        sig=tuple(round(v,3) for m in (a,b) for row in m for v in row)+(round(la,2),round(cam.data.lens,2))
        # Last loop shot can match the opening's start rather than its entire move.
        if sig in signatures and not (i==len(shots)-1 and sig==signatures[0]):issues.append('Repeated camera/framing '+s['camera'])
        signatures.append(sig)
    scene.frame_set(1);first=camera(scene,1);firstmat=first.matrix_world.copy();firstlens=first.data.lens
    scene.frame_set(scene.frame_end);last=camera(scene,scene.frame_end)
    loop=dict(distance=(last.matrix_world.translation-firstmat.translation).length,
              rotation_degrees=math.degrees(firstmat.to_quaternion().rotation_difference(last.matrix_world.to_quaternion()).angle),lens_delta=abs(last.data.lens-firstlens))
    if loop['distance']>=.25 or loop['rotation_degrees']>=5 or loop['lens_delta']>=3:issues.append('Loop camera mismatch')
    spectacle_names=cfg.get('spectacle_objects',[])
    inferred=not bool(spectacle_names)
    if inferred:
        spectacle_names=[o.name for o in scene.objects if re.search(r'dome|blizzard|snow drift',o.name,re.I) and o.type in ('EMPTY','ARMATURE')]
        if not spectacle_names:
            firstshot=json.loads(scene.get('shots','[]'))[0]
            name=str(firstshot.get('subject',''))+'_Root'
            if name in bpy.data.objects:spectacle_names=[name]
    objects=list({o for n in spectacle_names if n in bpy.data.objects for o in [bpy.data.objects[n],*bpy.data.objects[n].children_recursive] if o.type in ('EMPTY','ARMATURE')})
    if not objects:issues.append('Missing spectacle_objects evidence')
    poses=set();previous={};rotation=0.;keyframes=set()
    for o in objects:
        for fc in fcurves(o):
            if any(k in fc.data_path for k in ('rotation','location','scale')):keyframes.update(round(k.co.x) for k in fc.keyframe_points if 1<=k.co.x<=90)
    for f in range(1,91):
        scene.frame_set(f);signature=[]
        for o in objects:
            parts=[(o.name,o.matrix_local)]
            if o.type=='ARMATURE':parts.extend((o.name+'/'+b.name,b.matrix) for b in o.pose.bones)
            for name,m in parts:
                q=m.to_quaternion();signature.extend(round(v,2) for v in (*q,*m.translation,*m.to_scale()))
                if f<=60 and name in previous:rotation+=math.degrees(previous[name].rotation_difference(q).angle)
                previous[name]=q.copy()
        if f in keyframes:poses.add(tuple(signature))
    if rotation<t['hook_rotation_min']:issues.append('Hook spectacle rotation below threshold')
    if len(poses)<t['hook_poses_min']:issues.append('Fewer than three distinct hook spectacle poses')
    if inferred and not calibration:issues.append('qa_v21.spectacle_objects must explicitly identify spectacle')
    dense=cfg.get('spectacle_effect',{})
    if dense.get('kind')=='blizzard':
        scene.frame_set(1)
        counts=[]
        for name in dense.get('objects',[]):
            o=bpy.data.objects.get(name)
            if o and o.type=='MESH' and not o.hide_render:counts.append(components(o.data))
        winds=[bpy.data.objects.get(n) for n in dense.get('wind_streak_objects',[])]
        if sum(counts)<200 or not any(o and o.type in ('MESH','CURVE') and not o.hide_render for o in winds):issues.append('Blizzard requires >=200 visible flakes and wind streak geometry')
    labels=[o for o in scene.objects if o.name.startswith('STAKES_LABEL') and o.type=='FONT'];states=[];label_rows=[]
    b1=p['beats'].get('B1_STAKES');b2=p['beats'].get('B2_SHORTCUT',b1 or 0);b1_visible=False
    for f in range(scene.frame_start,scene.frame_end+1):
        scene.frame_set(f);cam=camera(scene,f)
        current=[]
        for obj in labels:
            if not visible(scene,obj,cam):continue
            box=bounds_pixels(scene,obj,cam)
            if not box['in_frame']:continue
            if b1 and b1<=f<b2:b1_visible=True
            body=obj.data.body;current.append(body)
            if not label_rows or (label_rows[-1]['text'],label_rows[-1]['camera'],label_rows[-1]['object'])!=(body,cam.name,obj.name):
                # Evaluate actual glyph geometry; cap-only local copy avoids descenders/line gaps.
                copy=obj.copy();copy.data=obj.data.copy();scene.collection.objects.link(copy)
                copy.data.body='H';bpy.context.view_layer.update();cap=bounds_pixels(scene,copy,cam);cap_height=cap['y1']-cap['y0']
                bpy.data.objects.remove(copy,do_unlink=True)
                color=material_color(obj);plate=bpy.data.objects.get(obj.get('qa_plate',''))
                platecolor=material_color(plate) if plate else None
                platebox=bounds_pixels(scene,plate,cam) if plate else None
                dark_plate=bool(platecolor and not plate.hide_render and max(platecolor[:3])<=.15 and platecolor[3]>=.8 and platebox['x0']<=box['x0'] and platebox['x1']>=box['x1'] and platebox['y0']<=box['y0'] and platebox['y1']>=box['y1'])
                outline_obj=bpy.data.objects.get(obj.get('qa_outline',''))
                outline_color=material_color(outline_obj) if outline_obj else None
                outline_box=bounds_pixels(scene,outline_obj,cam) if outline_obj else None
                outline=bool(outline_color and not outline_obj.hide_render and max(outline_color[:3])<.1 and outline_color[3]>=.8 and
                    outline_box['x0']<=box['x0']-3 and outline_box['x1']>=box['x1']+3 and
                    outline_box['y0']<=box['y0']-3 and outline_box['y1']>=box['y1']+3)
                pale=bool(color and min(color[:2])>=.7)
                event=obj.get('qa_event_beat');beat=p['beats'].get(event) if event else None
                label_rows.append(dict(frame=f,text=body,camera=cam.name,object=obj.name,cap_height_px=cap_height,color=color,dark_plate=dark_plate,outline=outline,event=event,event_frame=beat))
                if cap_height<t['stakes_cap_height_min']*scene.render.resolution_y/1920:issues.append('Stakes cap height below threshold at '+str(f))
                if not pale or not (dark_plate or outline):issues.append('Stakes needs white/yellow text and verified dark plate/outline at '+str(f))
                if not re.search(r'\d',body):issues.append('Stakes has no number at '+str(f))
                if beat is None:issues.append('Stakes missing qa_event_beat at '+str(f))
                elif f<beat:issues.append('Premature stakes state at '+str(f))
        if current:
            state=tuple(sorted(current))
            if not states or states[-1]!=state:states.append(state)
    nums=[tuple(re.findall(r'\d+(?:\.\d+)?',' '.join(s))) for s in states]
    if not b1_visible:issues.append('Stakes not visible during B1')
    if len(set(nums))<3:issues.append('Stakes needs two numeric changes')
    shotspec=json.loads(scene.get('shots','[]'))
    ecus=sum(('ECU' in s.get('camera','') or 'ECU' in s.get('style','')) and s['f1']-s['f0']>=18 for s in shotspec)
    if ecus<4:issues.append('Fewer than four ECU face shots')
    data=dict(samples=samples,effective_camera_ranges=effective,hook=dict(frames=hook['f1']-hook['f0'],effective_hold_frames=effective[0]['f1']-effective[0]['f0'],camera_move_m=hook_move,camera_rotation_deg=hook_angle,
             spectacle_objects=spectacle_names,inferred=inferred,rotation_degrees=rotation,distinct_poses=len(poses)),
             stakes=label_rows,stakes_states=states,loop=loop,ecu_count=ecus,thresholds=t)
    if not calibration:
        render_rgb(scene,1,folder/'frame0.png');render_rgb(scene,scene.frame_end,folder/'lastframe.png')
        # Blender-native image join, preserving display values without Pillow dependency.
        imgs=[bpy.data.images.load(str(folder/n),check_existing=False) for n in ('frame0.png','lastframe.png')]
        for im in imgs:im.colorspace_settings.name='Non-Color'
        w,h=imgs[0].size;arr=[np.array(im.pixels[:]).reshape(h,w,4) for im in imgs]
        join=bpy.data.images.new('QA loop comparison',width=w*2,height=h);join.colorspace_settings.name='Non-Color'
        join.pixels[:]=np.concatenate(arr,axis=1).ravel();join.filepath_raw=str(folder/'loop_compare.png');join.file_format='PNG';join.save()
        for im in [*imgs,join]:bpy.data.images.remove(im)
    return data,issues

def idle(scene):
    p=plan(scene);actors=actor_parts();traces={n:[] for n in actors};arms={n:[] for n in actors};previous={};rows=[]
    for f in range(scene.frame_start,scene.frame_end+1):
        scene.frame_set(f);cam=camera(scene,f);dg=bpy.context.evaluated_depsgraph_get()
        line=next((r for r in p['lines'] if r['f0']<=f<r['f1']),{})
        exceptions=[m.name for m in scene.timeline_markers if m.frame<=f and m.name.startswith(('ARMS_UP_','MIR_FREEZE'))]
        # Explicit windows prevent an exception marker from exempting the rest of the episode.
        windows=meta(scene).get('exception_windows',[])
        for name,parts in actors.items():
            head=parts.get('Head',parts['Root']);shown=visible(scene,head,cam) and bool(active_meshes(parts['Root']))
            if shown:
                d=head.matrix_world.translation-cam.matrix_world.translation
                hit,_,_,_,obj,_=scene.ray_cast(dg,cam.matrix_world.translation,d.normalized(),distance=max(0,d.length-.02))
                if hit and obj.get('actor')!=name:shown=False
            mats={k:o.evaluated_get(dg).matrix_world.copy() for k,o in parts.items()}
            old=previous.get(name);still=shown and old is not None and all((m.translation-old[k].translation).length<.002 and m.to_quaternion().rotation_difference(old[k].to_quaternion()).angle<math.radians(.5) for k,m in mats.items())
            exempt=lambda prefix:any(w['name'].startswith(prefix) and w['name'] in exceptions and w['f0']<=f<w['f1'] for w in windows)
            traces[name].append((f,still and not (name=='Mir' and exempt('MIR_FREEZE'))))
            bad=False
            if shown and line.get('speaker')==name and not line.get('vo') and all(k in mats for k in ('Torso','ArmR','ArmL')):
                torso=mats['Torso'];down=(torso.to_3x3()@Vector((0,0,-1))).normalized()
                angles=[math.degrees(down.angle((mats[k].to_3x3()@Vector((0,0,-1))).normalized())) for k in ('ArmR','ArmL')]
                front=(torso.to_3x3()@Vector((0,-1,0))).normalized();toward=(cam.matrix_world.translation-torso.translation).normalized()
                facing=math.degrees(front.angle(toward));bad=min(angles)>45 and abs(angles[0]-angles[1])<15 and facing<=20 and not exempt('ARMS_UP_')
            arms[name].append((f,bad));previous[name]=mats
    issues=[]
    for name in actors:
        for category,trace,limit in [('idle',traces[name],30),('arms_out',arms[name],12)]:
            for a,b in bad_runs(trace,limit):
                line=next((r for r in p['lines'] if r['f0']<=a<r['f1']),{})
                rows.append(dict(actor=name,kind=category,f0=a,f1=b,length=b-a+1,line_id=line.get('id'),camera=camera(scene,a).name))
                issues.append(f'{category}: {name} {a}-{b}')
    return dict(runs=rows,thresholds=dict(still_frames=30,arms_frames=12,arm_raise_deg=45,symmetry_deg=15,facing_deg=20)),issues

def dressing(scene):
    cfg=meta(scene);sets=cfg.get('sets',[]);vehicles=cfg.get('vehicles',[]);issues=[];counts=[]
    if not sets:issues.append('Missing set dressing metadata')
    for s in sets:
        props={o.get('qa_prop_id') for o in scene.objects if o.type in ('MESH','CURVE','FONT') and o.get('qa_set')==s['id'] and o.get('qa_role')=='dressing' and o.get('qa_prop_id')}
        walls={o.get('qa_prop_id') for o in scene.objects if o.type in ('MESH','CURVE','FONT') and o.get('qa_set')==s['id'] and o.get('qa_role')=='wall_detail' and o.get('qa_prop_id')}
        row=dict(set=s['id'],dressing_props=len(props),wall_details=len(walls));counts.append(row)
        if s['kind'] in ('interior','common_room') and (len(props)<8 or len(walls)<2):issues.append('Interior dressing minimums '+s['id'])
        if s['kind'] in ('interior','common_room'):
            colors=[material_color(o) for o in scene.objects if o.get('qa_set')==s['id'] and o.get('qa_role')=='wall_surface']
            if not any(c and max(c[:3])-min(c[:3])>=.1 for c in colors):issues.append('Interior lacks verified colored wall surface '+s['id'])
    for item in vehicles+cfg.get('buildings',[]):
        required={'windows','lights','doors','signage'}
        if item in vehicles:required|={'wheels','hubcaps','mirrors'}
        found={o.get('qa_detail') for o in scene.objects if o.type in ('MESH','CURVE','FONT') and o.get('qa_asset')==item['id']}
        if required-found:issues.append(item['id']+' missing details: '+','.join(sorted(required-found)))
    extras=[]
    for shot in json.loads(scene.get('shots','[]')):
        setting=next((s for s in sets if s['id']==shot.get('set_id')),None)
        if setting is None:issues.append('Shot missing valid set_id '+shot['camera']);continue
        if setting['kind'] not in ('exterior','common_room'):continue
        # Check start/mid/end, including camera moves; count only projected visible heads.
        for f in sorted({shot['f0'],(shot['f0']+shot['f1']-1)//2,shot['f1']-1}):
            scene.frame_set(f);cam=camera(scene,f);outfits=set();palettes=set();visible_extras=[]
            for name,parts in actor_parts().items():
                root=parts['Root'];head=parts.get('Head',root)
                if root.get('qa_background_extra') and visible(scene,head,cam) and active_meshes(root):
                    # Occlusion ray to head, accounting for the extra's own geometry.
                    d=head.matrix_world.translation-cam.matrix_world.translation
                    hit,_,_,_,obj,_=scene.ray_cast(bpy.context.evaluated_depsgraph_get(),cam.matrix_world.translation,d.normalized(),distance=max(0,d.length-.02))
                    if hit and obj.get('actor')!=root.get('actor'):continue
                    outfit=root.get('qa_outfit_id')
                    mesh=next((o for o in root.children_recursive if o.name.endswith('_TorsoMesh')),None)
                    if mesh:
                        palettes.add(tuple(sorted(tuple(round(float(c),2) for c in m.diffuse_color[:3]) for m in mesh.data.materials if m)))
                    if outfit:outfits.add(outfit);visible_extras.append(name)
            extras.append(dict(frame=f,camera=shot['camera'],extras=visible_extras,outfits=len(outfits),torso_palettes=len(palettes)))
            if len(outfits)<2 or len(palettes)<2:issues.append('Fewer than two distinct visible extra outfits '+shot['camera']+' f'+str(f))
    return dict(set_counts=counts,extras=extras,assets=vehicles+cfg.get('buildings',[])),issues

def main(kind):
    scene=bpy.context.scene
    try:data,issues={'look':look,'idle':idle,'dressing':dressing}[kind](scene)
    except Exception:
        import traceback
        data,issues={},[traceback.format_exc()]
    result=report(output(scene),kind+'_report',data,issues)
    if result:raise SystemExit(1)
