"""Check planted feet, visible exits, door crossings and prop exchanges."""

import json
import math
import sys
import traceback
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from kc import sets_ep11 as S

SC=bpy.context.scene
MARK={m.name:m.frame for m in SC.timeline_markers}
REPORT=HERE/"renders"/"EP11"/"motion-check.txt"
OBJECTS=bpy.data.objects


def framing(who):
    root=OBJECTS[who+"_Root"]
    points=[world_to_camera_view(SC,SC.camera,part.matrix_world@Vector(p))
            for part in root.children_recursive if part.type=="MESH" and not part.hide_render
            for p in part.bound_box]
    front=[v for v in points if v.z>0]
    return bool(front and min(v.x for v in front)<1 and max(v.x for v in front)>0 and
                min(v.y for v in front)<1 and max(v.y for v in front)>0)


def check():
    notes, problems=[],[]

    def expect(condition,error):
        if not condition:
            problems.append(error)

    cuts=json.loads(SC.camera["shots"])
    expect(cuts[0]["f0"]==1 and cuts[-1]["f1"]==SC.frame_end+1 and
           all(a["f1"]==b["f0"] for a,b in zip(cuts,cuts[1:])),"Camera shots must cover the entire edit.")
    moves=0.
    spin=0.
    for cut in cuts:
        prior=None
        for f in range(cut["f0"],cut["f1"]):
            SC.frame_set(f)
            current=SC.camera.matrix_world.copy()
            if prior:
                a,b=prior.to_quaternion(),current.to_quaternion()
                spin=max(spin,math.degrees(2*math.acos(min(1,abs(a.dot(b))))))
                moves=max(moves,(current.translation-prior.translation).length)
            prior=current
    expect(moves<.24 and spin<6,"Camera makes an abrupt jump inside a shot.")
    notes.append(f"Peak camera movement within a shot {moves:.3f} m, {spin:.2f} degrees per frame.")

    for who,(first,off) in json.loads(SC["exit_shots"]).items():
        frames=[]
        for f in range(first,off):
            SC.frame_set(f)
            if framing(who):
                frames.append(f)
        expect(bool(frames) and frames[0]<first+14 and frames[-1]<off-2,
               f"{who} must walk from inside the shot to fully outside it before leaving.")
        notes.append(f"{who} last projects into the exit shot at {frames[-1] if frames else 'unknown'}, exit cue {off}.")

    hinge=OBJECTS["Campus glass entrance left"]
    for who,first,last in (("Maya",MARK["Maya In"],MARK["Maya Out"]),
                           ("KC",MARK["Class Out"],MARK["Grip"]),
                           ("Michael",MARK["Class Out"],MARK["Grip"])):
        actor=OBJECTS[who+"_Root"]
        previous=None
        passage=[]
        for f in range(first,last):
            SC.frame_set(f)
            y=actor.location.y
            if previous is not None and y<S.DOOR_Y<=previous:
                passage.append(f)
                expect(not actor.hide_render and abs(hinge.rotation_euler.z)>math.radians(92),
                       f"{who} crosses the threshold before the doors are fully open.")
            previous=y
        expect(len(passage)==1,f"Expected one continuous doorway crossing for {who}.")
        notes.append(f"{who} crosses the hall door at {passage}.")

    worst_move=(0.,"",0)
    worst_floor=(0.,"",0)
    for who in ("Chloe","KC","Michael","Mir","Maya","Terry"):
        root=OBJECTS[who+"_Root"]
        samples=json.loads(root.get("foot_plants","[]"))
        legs=[OBJECTS[f"{who}_Leg{side}"] for side in ("R","L")]
        meshes=[next(item for item in leg.children if item.name.endswith("Mesh")) for leg in legs]
        last={}
        for f,side_ids in samples:
            SC.frame_set(f)
            if root.hide_render:
                continue
            for side in side_ids:
                sole=legs[side].matrix_world@Vector((0,0,-.60))
                old=last.get(side)
                if old and old[0]==f-1:
                    drift=(sole.xy-old[1].xy).length
                    worst_move=max(worst_move,(drift,who,f))
                last[side]=(f,sole)
                mesh=meshes[side]
                corners=[mesh.matrix_world@Vector(v) for v in mesh.bound_box]
                depth=max(S.floor(x,y)-z for x,y,z in corners)
                worst_floor=max(worst_floor,(depth,who,f))
    notes.append(f"Peak planted-sole drift {worst_move[0]:.3f} m at {worst_move[1]} frame {worst_move[2]}.")
    notes.append(f"Maximum planted-shoe penetration {worst_floor[0]:.3f} m at {worst_floor[1]} frame {worst_floor[2]}.")
    expect(worst_move[0]<.09,"A planted shoe slips during a walk.")
    expect(worst_floor[0]<.022,"A planted shoe penetrates the plaza or a tread.")

    def anchor(ob):
        local=Matrix.Translation(ob.location)@ob.rotation_quaternion.to_matrix().to_4x4()
        return (ob.parent.matrix_world@local).translation if ob.parent else local.translation

    for key,old_name,next_name in (
        ("Board Down","Mir clipboard in hand","Mir clipboard on bench"),
        ("Board Up","Mir clipboard on bench","Mir retrieves same clipboard"),
        ("Bag","Chloe backpack on bench","Chloe carries her backpack"),
        ("Ear Hand","Terry offers the blue earpiece","Mir takes the blue earpiece"),
        ("Ear On","Mir takes the blue earpiece","Wireless earbud worn by Mir"),
    ):
        frame=MARK[key]
        old,new=OBJECTS[old_name],OBJECTS[next_name]
        SC.frame_set(frame)
        bpy.context.view_layer.update()
        error=(anchor(old)-anchor(new)).length
        expect(old.hide_render and not new.hide_render and error<.055,f"{key} has a visible prop jump.")
        notes.append(f"{key} transfer difference {error:.3f} m.")
    return notes+problems+[f"{len(problems)} motion continuity issues."]


try:
    REPORT.write_text("\n".join(check())+"\n",encoding="utf-8")
except Exception:
    REPORT.write_text(traceback.format_exc(),encoding="utf-8")
    raise
