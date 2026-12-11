"""Render repair proofs or resumable final native frames in fresh Blender sessions."""
import bpy,sys,json,hashlib,traceback,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
OUT=HERE/'renders/EP22/smooth-review'
S=bpy.context.scene
digest=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['review']
mode=args[0]
try:
    S.render.use_sequencer=False;S.render.use_compositing=False
    S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=95
    if mode=='review':
        S.render.resolution_percentage=32;S.eevee.taa_render_samples=8
        folder=OUT/('proof_'+digest[:12]);frames=list(map(int,args[1:])) or sorted({(r['f0']+r['f1'])//2 for r in json.loads(S['shots'])}|{152,179,1565})
    elif mode=='motion':
        S.render.resolution_percentage=32;S.eevee.taa_render_samples=8
        folder=OUT/('motion_'+digest[:12]);frames=range(int(args[1]),int(args[2]))
    elif mode=='frames':
        S.render.resolution_percentage=100;S.eevee.taa_render_samples=16
        folder=HERE/('frames_ep22_smooth_'+digest[:12]);frames=range(int(args[1]),int(args[2]))
    else:raise ValueError(mode)
    folder.mkdir(exist_ok=True)
    sys.path.insert(0,str(HERE))
    from kc.anim import fcurves
    animated=[(o,[c for c in fcurves(o) if not c.mute]) for o in S.objects if o.animation_data]
    data=[c for ob in [*bpy.data.cameras,*bpy.data.lights,*[m.node_tree for m in bpy.data.materials if m.node_tree]] for c in fcurves(ob) if not c.mute]
    meshes=[o for o in S.objects if o.type=='MESH']
    if mode=='frames' and not (OUT/'world-pose-cache-start.json').exists():
        (OUT/'world-pose-cache-start.json').write_text(json.dumps(dict(scene_sha256=digest,first_frame=int(args[1]),version='evaluated world pose v2')))
    cache={}
    for f in frames:
        if (OUT/'pause.request').exists():raise SystemExit('Paused at user request')
        path=folder/f'f{f:04d}.jpg'
        S.frame_set(f)
        key=(S.camera.name,tuple(None if (o.type=='MESH' and o.hide_render) or (o.type=='CAMERA' and o!=S.camera) else tuple(c.evaluate(f) for c in cs) for o,cs in animated),tuple(c.evaluate(f) for c in data),tuple(x for row in S.camera.matrix_world for x in row),tuple(None if o.hide_render else tuple(x for row in o.matrix_world for x in row) for o in meshes))
        valid=path.exists() and path.stat().st_size>3000 and path.read_bytes()[-2:]==b'\xff\xd9'
        if valid:cache[key]=path;continue
        if key in cache:shutil.copyfile(cache[key],path)
        else:
            S.render.filepath=str(path);bpy.ops.render.render(write_still=True)
        cache[key]=path
    (OUT/(mode+'-error.log')).unlink(missing_ok=True)
except Exception:
    (OUT/(mode+'-error.log')).write_text(traceback.format_exc(),encoding='utf8');raise



