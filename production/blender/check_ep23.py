import traceback
try:
    """Audit the saved scene and render reviewed or complete frames from that revision."""
    import hashlib
    import json
    import sys
    from pathlib import Path
    
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    
    engine=Path(__file__).resolve().parent
    out=engine/"renders/EP23"
    out.mkdir(parents=True,exist_ok=True)
    scene=bpy.context.scene
    data=Path(bpy.data.filepath)
    sha=hashlib.sha256(data.read_bytes()).hexdigest()
    shots=json.loads(scene["shots"])
    beats=json.loads(scene["beats"])
    actors=json.loads(scene["actors"])
    visibility=json.loads(scene["visibility"])
    props=json.loads(scene["prop_roots"])
    contacts=json.loads(scene["contacts"])
    p=json.loads((engine.parents[1]/"Audio/EP23/timeline.json").read_text(encoding="utf8"))
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ["audit"]
    mode=args[0]
    
    if mode=="audit":
        assert scene["episode_id"]=="EP23"
        assert scene.frame_start==1 and scene.frame_end==p["end"]-1 and scene.render.fps==30
        assert len(p["lines"])==16 and scene.frame_end+8<=5100
        assert scene["timeline_sha256"]==hashlib.sha256((engine.parents[1]/"Audio/EP23/timeline.json").read_bytes()).hexdigest()
        assert scene["script_sha256"]==hashlib.sha256((engine.parents[1]/"Scripts/ep23_all_day_every_day_KC.md").read_bytes()).hexdigest()
        strips=scene.sequence_editor.strips
        for r in p["lines"]:
            s=next(item for item in strips if item.name.startswith(r["id"]+" "))
            assert (s.frame_final_start,s.frame_final_end)==(r["f0"],r["f1"])
        assert len(strips)==17 and all(s.sound.packed_file for s in strips)
        assert set(r["f1"] for r in p["lines"]) <= set(s["f0"] for s in shots)
        assert all(a["f1"]==b["f0"] for a,b in zip(shots,shots[1:]))
        for name,events in contacts.items():
            for e in events:
                if "grip_error" in e:
                    assert e["grip_error"]<.25,(name,e)
        idx=0
        maximum=0
        issues=[]
        prev={}
        coverage=[]
        clearance={"minimum_actor_center_separation": 100., "closest_frame": None}
        for f in range(1,scene.frame_end+1):
            scene.frame_set(f)
            if shots[idx]["f1"]==f:
                idx+=1
            assert scene.camera.name==shots[idx]["camera"],f
            live=[k for k,root in actors.items() if not bpy.data.objects[root].hide_render]
            expected=[k for k,spans in visibility.items() if any(a<=f<z for a,z in spans)]
            assert set(live)==set(expected) and 1<=len(live)<=4,(f,live,expected)
            maximum=max(maximum,len(live))
            on_island=f<p["lines"][1]["f0"] or beats["beach"]<=f<beats["return_dorm"]
            assert (scene.camera.location.x>20)==on_island,(f,scene.camera.name)
            centers={k:bpy.data.objects[actors[k]].matrix_world.translation.copy() for k in live}
            for k,pt in centers.items():
                if k in prev and (pt-prev[k]).length>5 and f not in (p["lines"][1]["f0"],beats["beach"],beats["return_dorm"],beats["return_dorm"]+2,beats["return_dorm"]+4):
                    issues.append((f,k,"unstaged position change"))
                prev[k]=pt
            for j,k in enumerate(live):
                for other in live[j+1:]:
                    a,b=centers[k],centers[other]
                    sa=bpy.data.objects[actors[k]].scale.x
                    sb=bpy.data.objects[actors[other]].scale.x
                    if abs(a.z-b.z)>.65 or min(sa,sb)<.72:
                        continue
                    sep=(a-b).xy.length
                    if k!="Captain Redbeard" and other!="Captain Redbeard" and sep<clearance["minimum_actor_center_separation"]:
                        clearance={"minimum_actor_center_separation":round(sep,4),"closest_frame":f,"actors":[k,other]}
                    if sep<.48:
                        issues.append((f,k,other,"character center overlap"))
            if f==(shots[idx]["f0"]+shots[idx]["f1"])//2:
                shown=[]
                for k,pt in centers.items():
                    pt.z+=.9*bpy.data.objects[actors[k]].scale.x
                    xy=world_to_camera_view(scene,scene.camera,pt)
                    if 0<xy.x<1 and 0<xy.y<1 and xy.z>0:
                        shown.append(k)
                coverage.append({"frame":f,"camera":scene.camera.name,"projected_cast":shown})
        # Report the scripted bench, TV, ramp and cage contacts separately from this structural check.
        scene.frame_set(beats["shatter"])
        error=(bpy.data.objects[props["book"]].matrix_world.translation-bpy.data.objects["Floating cursed Pirate Token"].matrix_world.translation).length
        assert error<.26,("textbook contact",error)
        payload=dict(passed=not issues,scene_sha256=sha,frames=scene.frame_end,shots=len(shots),sound_strips=len(strips),
                     max_active_cast=maximum,cast_center_clearance=clearance,book_token_contact_distance=round(error,4),
                     structural_errors=issues,camera_midpoints=coverage,prop_contacts=contacts)
        (out/"continuity.json").write_text(json.dumps(payload,indent=2)+"\n",encoding="utf8")
        print(f"Audit of {scene.frame_end} frames, {len(shots)} shots, {len(issues)} structural findings")
    elif mode in ("review","frames","probe","motion"):
        native=mode=="frames"
        dest=engine/("frames_ep23_"+sha[:12]) if native else out/(mode+"_"+sha[:12])
        dest.mkdir(parents=True,exist_ok=True)
        a,z=map(int,args[1:]) if len(args)>2 else (1,scene.frame_end+1)
        frames=range(a,z) if native else sorted({*( (s["f0"]+s["f1"])//2 for s in shots),
            *json.loads(scene["review_frames"]),*(f for h in ("suck","dodge","shatter","landing")
            for f in range(beats[h]-9,beats[h]+15,6)),scene.frame_end})
        if mode=="probe": frames=[37,804,1099,1635,1783,2161]
        if mode=="motion":
            scene.render.engine="BLENDER_WORKBENCH"
            scene.display.shading.light="STUDIO"
            scene.display.shading.color_type="MATERIAL"
            frames=sorted({f for k,pad in (("exit",15),("gulp",26),("dive",23),("dodge",22),("shatter",26),("landing",23),("controller",16))
                for f in range(beats[k]-pad,beats[k]+pad,4)})
        scene.render.use_compositing=False
        scene.render.resolution_percentage=100 if native else 14 if mode=="motion" else 26
        scene.eevee.taa_render_samples=16 if native else 8
        scene.render.image_settings.file_format="JPEG"
        scene.render.image_settings.quality=94 if native else 88
        scene.render.use_sequencer=False
        for f in frames:
            path=dest/f"f{f:04}.jpg"
            if native and path.exists() and path.stat().st_size>1300:
                with path.open("rb") as file:
                    file.seek(-2,2)
                    if file.read()==b"\xff\xd9":
                        continue
            scene.frame_set(f)
            scene.render.filepath=str(path)
            bpy.ops.render.render(write_still=True)
    else:
        raise ValueError(mode)
except Exception:
    (Path(__file__).resolve().parent / 'renders/EP23/check-error.txt').write_text(traceback.format_exc(), encoding='utf8')
    raise