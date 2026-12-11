"""Build an editable EP17 revision from the delivered animation and newly locked speech."""
import hashlib
import json
import math
import sys
import traceback
import wave
from array import array
from pathlib import Path

import bpy
from mathutils import Euler, Vector
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REPORTS = HERE/"renders"/"EP17"/"Revised"
AUDIO = ROOT/"Audio"/"Revisions"/"EP17"
sys.path[:0] = [str(HERE),str(HERE.parent)]

from ep12 import scene_audio
from ep17_revision_timing import FrameMap
from kc import anim as A, motion_ep09 as M


def animated_values():
    """Return the animated controls that can affect the rendered pixels."""
    entries = []
    groups = (("object",bpy.data.objects),("camera",bpy.data.cameras),
              ("light",bpy.data.lights),("shape",bpy.data.shape_keys),
              ("material",bpy.data.materials),("world",bpy.data.worlds))
    for kind,group in groups:
        for owner in group:
            values = getattr(owner,"node_tree",None) if kind in ("material","world") else owner
            if not values or not values.animation_data:
                continue
            data = values.animation_data
            if any(not track.mute for track in data.nla_tracks) or any(not d.mute for d in data.drivers):
                raise ValueError(f"Unexpected animation dependency on {owner.name}.")
            camera_only = kind=="camera" or kind=="object" and owner.type=="CAMERA"
            controls = sorted(A.fcurves(values),key=lambda fc:(fc.data_path,fc.array_index))
            entries.append((kind,owner.name,camera_only,controls))
    return sorted(entries,key=lambda item:item[:2])


def fingerprints(controls,shots,frames,blocked):
    """Compare the effective curve state, with just the shot's active camera controls."""
    common = [c for _,_,is_camera,curves in controls if not is_camera for c in curves if not c.mute]
    by_camera = {name:[fc for fc in curves if not fc.mute] for _,name,cam,curves in controls if cam}
    result = {}
    shot_index = 0
    for f in frames:
        while f>=shots[shot_index]["f1"]:
            shot_index+=1
        name = shots[shot_index]["camera"]
        if name in blocked:
            continue
        camera = bpy.data.objects[name]
        curves = (*common,*by_camera.get(name,()),*by_camera.get(camera.data.name,()))
        values = array("d",(round(c.evaluate(f),6)+0. for c in curves))
        result[f] = (name,hashlib.sha256(values.tobytes()).digest())
    return result


def retime_curve(curve,frame):
    points = [(p,p.co.x,p.handle_left.x,p.handle_right.x) for p in curve.keyframe_points]
    for point,x,left,right in points:
        new = frame(x)
        point.co.x = new
        if point.handle_left_type in {"FREE","ALIGNED"}:
            point.handle_left.x = new + frame.mapped(left)-frame.mapped(x)
        if point.handle_right_type in {"FREE","ALIGNED"}:
            point.handle_right.x = new + frame.mapped(right)-frame.mapped(x)
    for modifier in curve.modifiers:
        if modifier.use_restricted_range:
            a,b = modifier.frame_start,modifier.frame_end
            new_start,new_end = frame(a),frame(b)
            delta = new_start-a
            modifier.frame_start,modifier.frame_end = new_start,new_end
            if modifier.type=="NOISE":
                modifier.offset += delta
    curve.update()


def shot_camera(camera, bounds, beats, *, kind):
    start,stop = bounds
    camera.animation_data_clear()
    camera.data.animation_data_clear()
    if kind=="wall":
        first,last = Vector((-1.78,-.64,1.87)),Vector((-1.98,-.39,1.77))
        target,focus = Vector((-2.52,2.48,1.36)),Vector((-2.54,2.50,1.39))
        lens0,lens1 = 32.,32.
    elif kind=="socket":
        first,last = Vector((2.18,1.845,.515)),Vector((2.145,1.894,.547))
        target=focus=Vector((1.39,2.09,.77))
        lens0,lens1 = 28.,30.
    else:
        first,last = Vector((2.39,1.665,1.35)),Vector((2.35,1.684,1.319))
        target,focus = Vector((1.55,1.94,.96)),Vector((1.50,1.966,.950))
        lens0,lens1 = 31.,32.
    last_rot = Euler((math.pi/2,0,0))
    for f in sorted(set(range(start,stop,2))|{stop-1}):
        t = M.ease((f-start)/max(1,stop-start-1))
        position = first.lerp(last,t)
        if kind=="wall":
            elapsed = f-beats["wall_hit"]
            if 0<=elapsed<7:
                volume=.048*(1-elapsed/7)
                position+=Vector((math.sin(2.06*elapsed),.35*math.cos(elapsed),math.cos(2.46*elapsed)))*volume
        q = target.lerp(focus,t)
        last_rot = (q-position).to_track_quat("-Z","Y").to_euler("XYZ",last_rot)
        A.key(camera,"location",f,position,"LINEAR")
        A.key(camera,"rotation_euler",f,last_rot,"LINEAR")
        A.key(camera.data,"lens",f,lens0+t*(lens1-lens0),"LINEAR")


def add_coverage(scene,shots):
    """Insert tighter coverage when a slowed line leaves an overlong hold."""
    with_inserts = []
    variants = {"ECU_FACE_REACTION","OTS_DIALOGUE","DYNAMIC_TRACKING","LOW_ANGLE_WIDE"}
    for index,shot in enumerate(shots):
        n = shot["f1"]-shot["f0"]
        if n<=75:
            with_inserts.append(shot)
            continue
        if n>150:
            raise ValueError(f"Split long coverage for {shot['context']} explicitly.")
        middle=shot["f0"]+max(45,n//2)
        base=bpy.data.objects[shot["camera"]]
        scene.frame_set(middle)
        insert=base.copy()
        insert.data=base.data.copy()
        insert.data.animation_data_clear()
        insert.data.lens=base.data.lens*1.11
        insert.name=base.name+" tighter coverage"
        base.users_collection[0].objects.link(insert)
        following=shots[index+1]["style"] if index+1<len(shots) else ""
        preset=sorted(variants-{shot["style"],following})[0]
        with_inserts.append(dict(shot,f1=middle))
        with_inserts.append(dict(shot,f0=middle,style=preset,camera=insert.name,
                                 context=shot["context"]+" (closer coverage)"))
    return with_inserts


def line_energy(row):
    with wave.open(str(AUDIO/row["file"]),"rb") as wav:
        assert wav.getframerate()==48000 and wav.getnchannels()==1 and wav.getsampwidth()==2
        x = np.frombuffer(wav.readframes(wav.getnframes()),dtype="<i2").astype(np.float32)/32768.
    return np.sqrt(np.mean(x.reshape(-1,1600)**2,axis=1))


def resync_faces(scene,rows):
    by_speaker={}
    for row in rows:
        if not row["vo"]:
            by_speaker.setdefault(row["speaker"],[]).append(row)
    changed = 0
    for speaker in ("KC","Michael","Mir","Wayne"):
        material = bpy.data.objects[f"{speaker}_FaceMouth"].data.materials[0]
        tree=material.node_tree
        idx=tree.nodes["Idx"].outputs[0]
        curves = A.fcurves(tree)
        if len(curves)!=1:
            raise ValueError(f"Expected one mouth animation curve for {speaker}.")
        old = curves[0]
        values = [round(old.evaluate(f)) for f in range(1,scene.frame_end+1)]
        old.keyframe_points.clear()
        for row in by_speaker[speaker]:
            env=line_energy(row)
            loud=env[env>.026]
            if len(loud)<2:
                raise ValueError(f"{row['id']} lacks voiced mouth cues.")
            upper=max(.05,float(np.quantile(loud,.57)))
            prev=0
            for offset,energy in enumerate(env):
                state=2 if energy>=upper else 1 if energy>=.022 else 0
                if state==prev==2 and offset%3==0:
                    state=1
                index=row["f0"]-1+offset
                values[index]=state
                prev=state
            changed+=1
        previous=None
        for f,state in enumerate(values,1):
            if state!=previous:
                idx.default_value=state
                idx.keyframe_insert("default_value",frame=f)
                previous=state
        for curve in A.fcurves(tree):
            for key in curve.keyframe_points:
                key.interpolation="CONSTANT"
            curve.update()
    jaw=bpy.data.objects["Articulated jaw on shadow pitcher"]
    for curve in A.fcurves(jaw):
        if curve.data_path=="rotation_euler":
            curve.keyframe_points.clear()
    row,=by_speaker["Shadow Pitcher"]
    envelope=line_energy(row)
    peak = max(.025,float(np.quantile(envelope,.90)))
    A.key(jaw,"rotation_euler",1,(0.,0.,0.),"CONSTANT")
    for offset,level in enumerate(envelope):
        rotation=-.34*min(1.,float(level)/peak)
        A.key(jaw,"rotation_euler",row["f0"]+offset,(rotation,0.,0.),"LINEAR")
    A.key(jaw,"rotation_euler",row["f1"],(0.,0.,0.),"CONSTANT")
    return changed+1


def main():
    scene=bpy.context.scene
    if scene.get("episode_id")!="EP17" or scene.get("episode_revision",1)!=1:
        raise ValueError("Open the delivered EP17 source before revising it.")
    source=Path(bpy.data.filepath)
    original_hash=hashlib.sha256(source.read_bytes()).hexdigest()
    original_audit=json.loads((REPORTS.parent/"continuity.json").read_text(encoding="utf-8"))
    if original_hash!=original_audit["source_sha256"]:
        raise ValueError("The original animation must match its delivered audit.")
    plan=json.loads((AUDIO/"timeline.json").read_text(encoding="utf-8"))
    frame=FrameMap(plan["original_frame_map"])
    before=json.loads(scene["shots"])
    original_end=scene.frame_end+1
    assert frame(original_end)==plan["end"]
    affected=[shot for shot in before if shot["context"].startswith(
              ("L06b - Mir ducks","KC plugs in the controller"))]
    if len(affected)!=2:
        raise ValueError("The two blocked camera shots must be found in EP17.")
    blocked={shot["camera"] for shot in affected}
    controls=animated_values()
    baseline=fingerprints(controls,before,range(1,original_end),blocked)
    visited=set()
    for _,_,_,curves in controls:
        for curve in curves:
            ref=curve.as_pointer()
            if ref not in visited:
                retime_curve(curve,frame)
                visited.add(ref)
    for marker in scene.timeline_markers:
        marker.frame=frame(marker.frame)
    for key in ("visibility","set_windows"):
        windows=json.loads(scene[key])
        scene[key]=json.dumps({name:[[frame(a),frame(b)] for a,b in spans] for name,spans in windows.items()})
    scene["review_frames"]=json.dumps([frame(f) for f in json.loads(scene["review_frames"])])
    for key in ("cover_frame","cover_alt_frame"):
        scene[key]=frame(scene[key])
    scene["beats"]=json.dumps(plan["beats"])
    scene["original_frame_map"]=json.dumps(plan["original_frame_map"])
    scene.frame_end=plan["end"]-1
    after=[dict(shot,f0=frame(shot["f0"]),f1=frame(shot["f1"])) for shot in before]
    revised=[]
    for shot in after:
        if shot["camera"] not in blocked:
            revised.append(shot)
            continue
        camera=bpy.data.objects[shot["camera"]]
        if shot["context"].startswith("L06b"):
            shot["context"]="L06b - Side angle shows the duck and drywall hit"
            shot_camera(camera,(shot["f0"],shot["f1"]),plan["beats"],kind="wall")
            revised.append(shot)
            continue
        press=plan["beats"]["start_button"]-2
        controller=camera.copy()
        controller.data=camera.data.copy()
        controller.name="EP17 - Clear Start button insert"
        camera.users_collection[0].objects.link(controller)
        shot_camera(camera,(shot["f0"],press),plan["beats"],kind="socket")
        shot_camera(controller,(press,shot["f1"]),plan["beats"],kind="button")
        revised.extend((
            dict(shot,f1=press,context="Insert - KC plugs in the shadow controller"),
            dict(shot,f0=press,style="OTS_DIALOGUE",camera=controller.name,
                 context="Insert - KC presses Start"),
        ))
    after=add_coverage(scene,revised)
    for marker in [marker for marker in scene.timeline_markers if marker.camera]:
        scene.timeline_markers.remove(marker)
    for shot in after:
        marker=scene.timeline_markers.new(shot["context"],frame=shot["f0"])
        marker.camera=bpy.data.objects[shot["camera"]]
    scene["shots"]=json.dumps(after)
    mouth_count=resync_faces(scene,plan["lines"])
    # One hooded figure has no mouth rig. The other pictured speakers receive fresh cues.
    assert mouth_count==13
    for strip in list(scene.sequence_editor.strips):
        scene.sequence_editor.strips.remove(strip)
    for sound in list(bpy.data.sounds):
        if sound.users==0:
            bpy.data.sounds.remove(sound)
    scene_audio(scene,plan,AUDIO,"EP17")
    scene["episode_revision"]=2
    scene["original_scene_hash"]=original_hash
    scene.name="EP17 - The Shadow League Controller (Revised)"
    mapped={frame(f):f for f in baseline}
    now=fingerprints(animated_values(),after,sorted(mapped),blocked)
    reuse={f:old for f,old in mapped.items() if now.get(f)==baseline[old]}
    scene.frame_set(1)
    scene.render.image_settings.file_format="PNG"
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0
    path=HERE/"ep17_revised.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(path))
    fingerprint=dict(source_sha256=original_hash,revision_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                     reuse=reuse,mouth_synced_lines=mouth_count)
    (REPORTS/"frame-reuse.json").write_text(json.dumps(fingerprint,indent=2)+"\n",encoding="utf-8")
    (REPORTS/"build.log").write_text(f"OK: {scene.frame_end} frames, {len(after)} shots, "
             f"{len(reuse)} identical source frames eligible for reuse.\n",encoding="utf-8")


REPORTS.mkdir(parents=True,exist_ok=True)
try:
    main()
except Exception:
    (REPORTS/"build.log").write_text(traceback.format_exc(),encoding="utf-8")
    raise
