"""Read back EP18's saved scene, every picture frame, and the exact packed voice tracks."""
import collections
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
AUDIO=ROOT/"Audio"/"EP18"
REPORTS=HERE/"renders"/"EP18"
sys.path.insert(0,str(HERE))

from kc.anim import fcurves
from kc.sets_ep18 import DOOR_LEFT, DOOR_RIGHT, DOOR_Y


def digest(path):
    with Path(path).open("rb") as source:
        return hashlib.file_digest(source,"sha256").hexdigest()


def inside(point, inverse, lower, upper, clearance):
    at=inverse@point
    return all(a+clearance < x < b-clearance for x,a,b in zip(at,lower,upper))


def main():
    scene=bpy.context.scene
    b=json.loads(scene["beats"])
    shots=json.loads(scene["shots"])
    plan=json.loads((AUDIO/"timeline.json").read_text(encoding="utf-8"))
    voices=json.loads((AUDIO/"voices.json").read_text(encoding="utf-8"))
    visibility=json.loads(scene["visibility"])
    props=json.loads(scene["prop_roots"])
    contacts=json.loads(scene["contacts"])
    report=dict(episode=scene["episode_id"],frames=scene.frame_end,dialogue=len(plan["lines"]),
                blend_sha256=digest(bpy.data.filepath), shots=len(shots),
                script_sha256=scene["script_sha256"], timeline_sha256=scene["timeline_sha256"],
                voices=len(voices), problems=[])
    errors=report["problems"]

    def require(condition, text):
        if not condition:
            errors.append(text)

    require(scene["episode_id"]=="EP18","Wrong episode scene.")
    require(scene["timeline_sha256"]==digest(AUDIO/"timeline.json"),"Current audio timeline differs from the scene.")
    require(scene["script_sha256"]==digest(ROOT/"Scripts"/"ep18_no_yelling_on_game_night_KC.md"),
            "Current script differs from the scene.")
    require((scene.render.fps,scene.render.resolution_x,scene.render.resolution_y)==(30,1080,1920),
            "Output dimensions or frame rate are wrong.")
    require(scene.frame_end==plan["end"]-1 and scene.frame_end+8<=140*30,"Program or cover frame count is wrong.")
    require([row["id"] for row in plan["lines"]]==[f"L{i:02d}" for i in range(1,16)],"Wrong original dialogue IDs.")
    require(len(voices)==5 and all(row["sha256"]==digest(AUDIO/row["file"]) for row in voices),
            "The recorded voice take digests differ or the five takes are incomplete.")
    strips=list(scene.sequence_editor.strips)
    require(len(strips)==16,"Expected 15 dialogue strips and one music-and-effects strip.")
    require(all(strip.type=="SOUND" and strip.sound.packed_file for strip in strips),
            "A sound strip is not packed.")
    require(all(image.packed_file for image in bpy.data.images if image.source=="FILE"),"A face or image is not packed.")
    require(sum(obj.type=="ARMATURE" for obj in bpy.data.objects)==5,"Expected five editable R6 armatures.")
    camera_markers={m.frame:m.camera.name for m in scene.timeline_markers if m.camera}
    require([(s["f0"],s["camera"]) for s in shots]==sorted(camera_markers.items()),
            "Native markers differ from the cut list.")
    require(shots[0]["f0"]==1 and shots[-1]["f1"]==plan["end"] and
            all(a["f1"]==c["f0"] and a["preset"]!=c["preset"] for a,c in zip(shots,shots[1:])),
            "The picture has a gap, overlap or identical successive shot preset.")
    for row in plan["lines"]:
        match=[s for s in strips if s.name.startswith(row["id"]+" ")]
        coverage=[s for s in shots if s["line"]==row["id"]]
        a,z=row["f0"],row["f1"]
        require(len(match)==1 and match[0].frame_final_start==a and match[0].frame_final_end==z,
                f"{row['id']} audio strip does not cut on actual WAV boundaries.")
        require(coverage and coverage[0]["f0"]==a and coverage[-1]["f1"]==z,
                f"{row['id']} speech coverage doesn't end on the final audio frame.")
        require((z-a<45 and len(coverage)==1) or all(45<=s["f1"]-s["f0"]<=75 for s in coverage),
                f"{row['id']} does not retain the 45–75-frame speech camera cadence.")

    report.update(check_motion(scene, shots, visibility, props, contacts, require))
    report["passed"] = not errors
    (REPORTS/"continuity.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    if errors:
        raise RuntimeError("\n".join(errors[:35]))
    print(f"EP18 audited: {scene.frame_end} frames, {len(shots)} shots, {len(report['contacts'])} prop events.")


def check_motion(scene, shots, visibility, props, contacts, require):
    b = json.loads(scene["beats"])
    names=tuple(visibility)
    actors={name:tuple(bpy.data.objects[name+s] for s in ("_Root","_Head","_Torso","_LegR","_LegL")) for name in names}
    casts={name:[p for p in objects[0].children_recursive if p.type=="MESH"] for name,objects in actors.items()}
    door=bpy.data.objects["Lounge oak swing door"]
    hinge=bpy.data.objects["Lounge door right hinge"]
    solids=[obj for obj in bpy.data.objects if obj.get("solid") and obj.type=="MESH" and
            obj.name.startswith(("North lounge wall pier","Window wall fill","Hall entry header","Common lounge side",
                                 "TV wall","Lounge oak swing door","Teal common-room sectional armrest",
                                 "Left section loveseat back","Narrow charging table","Snack table top"))]
    local_bounds={obj.name:(tuple(min(pt[k] for pt in obj.bound_box) for k in range(3)),
                            tuple(max(pt[k] for pt in obj.bound_box) for k in range(3))) for obj in solids}
    events=collections.defaultdict(list)
    for prop, history in contacts.items():
        for item in history:
            events[item["f"]].append((prop,item))
    errors_by_actor=collections.defaultdict(list)
    contact_samples=[]
    door_crossings=[]
    previous={}
    max_cast=0
    visibility_errors=collections.defaultdict(list)
    framing=[]
    shot_i=0
    count=0
    for f in range(1,scene.frame_end+1):
        scene.frame_set(f)
        graph=bpy.context.evaluated_depsgraph_get()
        transforms={o.name:o.evaluated_get(graph).matrix_world for o in solids}
        while f>=shots[shot_i]["f1"]:
            shot_i+=1
        shot=shots[shot_i]
        if scene.camera is None or scene.camera.name!=shot["camera"]:
            count+=1
        active=[]
        for name,(root,head,torso,lr,ll) in actors.items():
            visible=any(not ob.hide_render for ob in casts[name])
            expected=any(a<=f<z for a,z in visibility[name])
            if visible!=expected:
                visibility_errors[name].append(f)
            if not visible:
                continue
            active.append(name)
            r=root.evaluated_get(graph).matrix_world.translation
            h=head.evaluated_get(graph).matrix_world@Vector((0,0,.185))
            t=torso.evaluated_get(graph).matrix_world@Vector((0,0,.29))
            body_points=[("head",h),("torso",t)]
            if name=="Caldie" and abs(r.y-DOOR_Y)<.38 and b["entry_walk"]<=f<b["exit_clear"]:
                yaw=abs(hinge.evaluated_get(graph).rotation_euler.z)
                margin=min(r.x-DOOR_LEFT,DOOR_RIGHT-r.x)
                door_crossings.append((f,round(math.degrees(yaw),2),round(margin,3)))
                if yaw<math.radians(74) or margin<.49:
                    errors_by_actor[(name,"door clearance")].append(f)
            for obj in solids:
                inv=transforms[obj.name].inverted()
                bounds=local_bounds[obj.name]
                for part,point in body_points:
                    if inside(point,inv,*bounds,.018):
                        errors_by_actor[(name,obj.name+" / "+part)].append(f)
            if (f==(shot["f0"]+shot["f1"]-1)//2 and shot["subject"]==name):
                px=world_to_camera_view(scene,scene.camera,h)
                framing.append({"f":f,"preset":shot["preset"],"subject":name,
                                "head_in_view":bool(px.z>0 and -.04<px.x<1.04 and -.04<px.y<1.04),
                                "xy":[round(px.x,3),round(px.y,3)]})
        max_cast=max(max_cast,len(active))
        for name,root_name in props.items():
            obj=bpy.data.objects[root_name]
            point=obj.evaluated_get(graph).matrix_world.translation.copy()
            for prop,item in events[f]:
                if prop!=name:
                    continue
                link=obj.constraints[item["constraint"]]
                want=0. if item["action"]=="release" else 1.
                require(abs(link.influence-want)<1e-5,f"{name} link influence is wrong at {f}.")
                grip=None
                if want:
                    grip=(point-link.target.evaluated_get(graph).matrix_world.translation).length
                if name in previous:
                    travel=(point-previous[name]).length
                else:
                    travel=0.
                contact_samples.append(dict(prop=name,**item,world_step=round(travel,4),
                                            grip_distance=None if grip is None else round(grip,4)))
                if "pickup" in item["action"]:
                    require(grip is not None and grip<.185,f"{name} reach is {grip:.3f} at {f}.")
                    require(travel<.19,f"{name} pickup jumps {travel:.3f} at {f}.")
                elif item["action"]=="release":
                    require(travel<.21,f"{name} release jumps {travel:.3f} at {f}.")
            previous[name]=point
    require(count==0,f"Active camera differed on {count} picture frames.")
    require(max_cast==5,"The maximum live cast count differed from five.")
    for name,frames in visibility_errors.items():
        require(False,f"{name} render visibility differs at {frames[0]}–{frames[-1]} on {len(frames)} frames.")
    collision_rows=[]
    for (name,obj),frames in errors_by_actor.items():
        collision_rows.append(dict(cast=name,obstacle=obj,first=frames[0],last=frames[-1],frames=len(frames)))
        require(False,f"{name} intersects {obj}: {frames[0]}–{frames[-1]} ({len(frames)} frames).")
    require(door_crossings and door_crossings[-1][0]>b["exit_open"],"The door crossing is missing or exit is incomplete.")
    scene.frame_set(b["exit_clear"]-1)
    require(actors["Caldie"][0].matrix_world.translation.y>DOOR_Y+.65,"Caldie was hidden before clearing the door.")
    scene.frame_set(b["exit_clear"])
    require(all(v.hide_render for v in casts["Caldie"]),"Caldie remains visible after exit.")
    for name,root_name in props.items():
        obj=bpy.data.objects[root_name]
        animated=[c for c in fcurves(obj) if c.data_path.endswith(".influence")]
        require(all(p.interpolation=="CONSTANT" for c in animated for p in c.keyframe_points),
                f"{name} has a blended Child Of switch.")
        require(not any(c.type=="CHILD_OF" and c.target is None for c in obj.constraints),
                f"{name} has a missing grip socket.")
    return dict(max_cast=max_cast,contacts=contact_samples,collisions=collision_rows,
                clearance=door_crossings,shot_framing=framing,
                scope="Camera and cast visibility on every frame, head and torso clearance, door crossing, and prop grips. Framing sampled at cut centers.")


if __name__=="__main__":
    main()
