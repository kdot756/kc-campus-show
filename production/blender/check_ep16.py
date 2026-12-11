"""Audit timing and the continuous prop, cast and set clearances for EP16."""
import hashlib
import json
import math
import sys
import traceback
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))

import check_ep12 as qc
from kc.props_ep16 import BALL_NAME, BAT_NAME, SPLIT, SWEET_SPOT
from kc.sets_ep16 import DOOR_EDGES, DOOR_Y, DORM_X, DUGOUT_EDGE, SCORE_Y

SC=bpy.context.scene
OUT=HERE/"renders"/"EP16"
PLAN=json.loads((HERE.parents[1]/"Audio"/"EP16"/"timeline.json").read_text(encoding="utf-8"))
B=json.loads(SC["beats"])
DRIVES=json.loads(SC["drives"])
SHOTS=json.loads(SC["shots"])
VIS=json.loads(SC["visibility"])
O=bpy.data.objects
qc.SHOTS=SHOTS


def dist(a,b):
    return round((a-b).length,5)


def active(ob):
    return [c.name for c in ob.constraints if c.type=="CHILD_OF" and c.influence>.5]


def screen(frame,point):
    SC.frame_set(frame)
    p=world_to_camera_view(SC,SC.camera,point)
    return dict(x=round(p.x,3),y=round(p.y,3),inside=p.z>0 and 0<p.x<1 and 0<p.y<1)


def eye_angle(sender,receiver,f):
    SC.frame_set(f)
    eyes=O[f"{sender}_Head"].matrix_world
    subject=O[f"{receiver}_Head"].matrix_world @ Vector((0,-.12,.23))
    toward=subject-(eyes@Vector((0,-.18,.23)))
    return round(math.degrees((eyes.to_quaternion() @ Vector((0,-1,0))).angle(toward)),3)


def measures():
    result={}
    framing={}
    ball,bat=O[BALL_NAME],O[BAT_NAME]
    for i,(start,pitch,outside,turn,hit,homer) in enumerate(DRIVES):
        SC.frame_set(hit)
        impact=ball.matrix_world.translation
        center=bat.matrix_world @ Vector(SWEET_SPOT)
        gap=dist(impact,center)
        before=qc.world(ball,turn).translation-qc.world(ball,turn-2).translation
        after=qc.world(ball,turn+2).translation-qc.world(ball,turn).translation
        crossing=next((f for f in range(hit+1,homer+1) if qc.world(ball,f).translation.y>=SCORE_Y),None)
        release=dist(qc.world(ball,pitch).translation,qc.world(ball,pitch-1).translation)
        result[f"drive_{i}"]=dict(contact_center_gap=gap, turn_degrees=round(math.degrees(before.angle(after)),2),
                                  release_delta=release, height_above_board=round(qc.world(ball,crossing).translation.z-3.90,4),
                                  outside_plate=round(qc.world(ball,outside).translation.x-.22,4))
        framing[f"drive_{i}_impact"]=screen(hit,impact)
        framing[f"drive_{i}_turn"]=screen(turn,qc.world(ball,turn).translation)

    for label,frame,receiver in (("mir_to_michael",B["mir_handoff"],"Michael_HandR"),
                                 ("michael_to_coach",B["coach_handoff"],"Coach_HandR")):
        first,second=(qc.world(bat,f) for f in (frame-1,frame))
        palm=O[receiver].matrix_world.translation
        result[label]=dict(translation=dist(first.translation,second.translation),
                           angle=round(math.degrees(first.to_quaternion().rotation_difference(second.to_quaternion()).angle),3),
                           palm_gap=dist(second.translation,palm),sole_owner=active(bat))
        framing[label]=screen(frame,second.translation)

    SC.frame_set(B["dap"])
    hands=[O[f"{who}_HandR"].matrix_world.translation for who in ("Michael","Terry")]
    result["dap_palm_gap"]=dist(*hands)
    framing["dap"]=screen(B["dap"],(hands[0]+hands[1])*.5)
    SC.frame_set(B["whistle"])
    lips=O["Coach_Head"].matrix_world @ Vector((0,-.200,.148))
    mouthpiece=O["Coach's silver whistle"].matrix_world @ Vector((0,-.076,.009))
    result["whistle_to_lips"]=dist(lips,mouthpiece)
    framing["whistle"]=screen(B["whistle"],mouthpiece)
    SC.frame_set(B["bite"])
    mouth=O["Wayne_Head"].matrix_world @ Vector((0,-.205,.123))
    bite=O["Wayne's stolen pepperoni slice"].matrix_world @ Vector((0,.165,.043))
    result["pizza_to_mouth"]=dist(mouth,bite)
    framing["bite"]=screen(B["bite"],bite)
    SC.frame_set(B["clipboard"])
    page=O["Coach's Oakridge lineup clipboard"].matrix_world @ Vector((-.123,-.035,.032))
    result["clipboard_tap"]=dist(O["Coach_HandR"].matrix_world.translation,page)

    prior=qc.world(bat,B["snap"]-1)
    upper=qc.world(O["Broken barrel half"],B["snap"])
    lower=qc.world(O["Broken handle half"],B["snap"])
    result["break_upper_delta"]=dist(upper.translation,prior@Vector((0,0,SPLIT)))
    result["break_lower_delta"]=dist(lower.translation,prior.translation)
    result["break_thigh_gap"]=dist(prior@Vector((0,0,SPLIT)),Vector(json.loads(SC["knee_contact_target"])))
    framing["snap"]=screen(B["snap"],upper.translation)
    result["nickname_eyelines"]={f"L{i:02d}":eye_angle(who,"Michael",B[f"nick{i}"])
                                for i,who in ((4,"Wayne"),(6,"Mir"),(12,"Mir"))}
    return result,framing


def records(bodies):
    bat,ball=O[BAT_NAME],O[BALL_NAME]
    start=PLAN["lines"][2]["f0"]
    clips=PLAN["lines"][8:10]
    errors=[]
    held_checks=0
    for f in range(1,SC.frame_end+1,qc.STEP):
        SC.frame_set(f)
        bat_owners,ball_owners=active(bat),active(ball)
        held_checks+=len(bat_owners)+len(ball_owners)
        inputs=((bat,bat_owners,int(f<PLAN["lines"][1]["f0"] or B["mir_pickup"]<=f<B["snap"])),
                (ball,ball_owners,int(any(a<=f<pitch for a,pitch,*_ in DRIVES))))
        for ob,owners,expected in inputs:
            if len(owners)!=expected:
                errors.append(dict(frame=f,prop=ob.name,active=owners,expected=expected))
        split=f>=B["snap"] and f<B["black"]
        if (not O["Broken barrel half"].hide_render)!=split or (not O["Broken handle half"].hide_render)!=split:
            errors.append(dict(frame=f,prop="broken bat visibility",expected=split))
        intact=f<PLAN["lines"][1]["f0"] or start<=f<B["snap"]
        if (not bat.hide_render)!=intact:
            errors.append(dict(frame=f,prop="intact bat visibility",expected=intact))
        if (not ball.hide_render)!=(f<PLAN["lines"][1]["f0"] or clips[0]["f0"]<=f<clips[1]["f0"]):
            errors.append(dict(frame=f,prop="ball visibility"))

    exits={}
    for who,beat,axis,threshold in (("Wayne","wayne_exit",1,DOOR_Y+.18),
                                   ("Coach","coach_exit",0,DUGOUT_EDGE),
                                   ("Terry","terry_exit",0,-2.4),
                                   ("Michael","sprint_clear",0,4.60)):
        f=B[beat]
        SC.frame_set(f-1)
        vertices=[p for obj in bodies[who] for p in qc.coordinates(obj)]
        margin=min(p[axis]-threshold for p in vertices)
        SC.frame_set(f)
        exits[who]=dict(frame=f,clearance=round(margin,3),
                        fully_hidden=all(obj.hide_render for obj in bodies[who]))
    jamb_min=50.0
    was_there=False
    for f in range(B["wayne_walk"],B["wayne_exit"]):
        SC.frame_set(f)
        vertices=[p for obj in bodies["Wayne"] for p in qc.coordinates(obj)]
        pt=[p.x for p in vertices if DOOR_Y-.19<p.y<DOOR_Y+.19]
        if pt:
            was_there=True
            edge_left,edge_right=DOOR_EDGES
            jamb_min=min(jamb_min,min(pt)-DORM_X-edge_left,DORM_X+edge_right-max(pt))
    return dict(errors=errors,held_frame_checks=held_checks,exits=exits,
                dorm_door_crossing=was_there,dorm_door_minimum_clearance=round(jamb_min,3))


def run():
    assert SC["episode_id"]=="EP16"
    assert (SC.frame_start,SC.frame_end)==(1,PLAN["end"]-1)
    assert (SC.render.resolution_x,SC.render.resolution_y,SC.render.fps)==(1080,1920,30)
    assert (SC.frame_end+8)/30<=PLAN["runtime_ceiling"]
    assert [s["id"] for s in PLAN["lines"]]==[f"L{i:02d}" for i in range(1,18)]
    assert [s["f1"] for s in SHOTS[:-1]]==[s["f0"] for s in SHOTS[1:]]
    assert (SHOTS[0]["f0"],SHOTS[-1]["f1"])==(1,PLAN["end"])
    assert all(a["style"]!=b["style"] for a,b in zip(SHOTS,SHOTS[1:]))
    cuts={m.frame for m in SC.timeline_markers if m.camera}
    assert all(row["f0"] in cuts and row["f1"] in cuts for row in PLAN["lines"])
    assert all(s["f1"]-s["f0"]<=75 for s in SHOTS)
    strips={s.name.split(" \u00b7 ")[0]:s for s in SC.sequence_editor.strips}
    assert len(strips)==18 and all(s.sound.packed_file for s in strips.values())
    for row in PLAN["lines"]:
        s=strips[row["id"]]
        assert (s.frame_final_start,s.frame_final_end)==(row["f0"],row["f1"])
    images=[image for image in bpy.data.images if image.source=="FILE" and image.users]
    assert images and all(image.packed_file or image.packed_files for image in images)
    bodies={who:[O[f"{who}_{part}Mesh"] for part in ("Head","Torso","ArmR","ArmL","LegR","LegL")]
            for who in VIS}
    solids=[obj for obj in SC.objects if obj.type=="MESH" and obj.get("solid")]
    distances,framing=measures()
    state=records(bodies)
    counts,hits=qc.pairs_check(bodies,solids)
    intentional=[]
    unintended=[]
    for hit in hits:
        pair=hit["pair"]
        f,z=hit["first"],hit["last"]
        if (all(key in pair for key in ("Wayne_HeadMesh","Wayne_ArmRMesh")) and B["bite"]-8<=f<=z<=B["bite"]+10
                or all(key in pair for key in ("Michael_HeadMesh","Michael_ArmRMesh")) and
                B["glasses"]-6<=f<=z<=B["glasses"]+8
                or all(key in pair for key in ("Coach_HeadMesh","Coach_ArmLMesh")) and
                B["whistle"]-5<=f<=z<=B["whistle"]+11
                or all(key in pair for key in ("Terry_ArmRMesh","Michael_ArmRMesh")) and B["dap"]-4<=f<=z<=B["dap"]+5
                or all(key in pair for key in ("Mir_ArmLMesh","Michael_ArmRMesh")) and
                B["mir_handoff"]-4<=f<=z<=B["mir_handoff"]+4
                or all(key in pair for key in ("Michael_ArmLMesh","Coach_ArmRMesh")) and
                B["coach_handoff"]-6<=f<=z<=B["coach_handoff"]+4):
            intentional.append(hit)
        else:
            unintended.append(hit)
    pass_drives=all(
        .145<=cue["contact_center_gap"]<=.159 and 55<=cue["turn_degrees"]<=120 and
        cue["release_delta"]<.013 and cue["height_above_board"]>.25 and cue["outside_plate"]>.4
        for key,cue in distances.items() if key.startswith("drive_"))
    pass_transfer=all(
        distances[key]["translation"]<.013 and distances[key]["angle"]<2.1 and
        distances[key]["palm_gap"]<.15 and len(distances[key]["sole_owner"])==1
        for key in ("mir_to_michael","michael_to_coach"))
    pass_contact=(pass_drives and pass_transfer and not state["errors"]
                  and distances["dap_palm_gap"]<.12 and distances["pizza_to_mouth"]<.145
                  and distances["clipboard_tap"]<.113 and distances["whistle_to_lips"]<.10
                  and distances["break_upper_delta"]<.011 and distances["break_lower_delta"]<.011
                  and .056<distances["break_thigh_gap"]<.10
                  and max(distances["nickname_eyelines"].values())<25
                  and all(p["inside"] for p in framing.values()))
    pass_exit=(all(e["fully_hidden"] and e["clearance"]>.09 for e in state["exits"].values())
               and state["dorm_door_crossing"] and state["dorm_door_minimum_clearance"]>.05)
    report=dict(
        sample_step=qc.STEP,line_cuts=len(PLAN["lines"]),camera_segments=len(SHOTS),
        program_frames=SC.frame_end,visible_rigs=counts,intersections=unintended,
        intentional_contacts=intentional,contact_distances=distances,contacts=state,
        contact_pass=pass_contact,exit_pass=pass_exit,framing=framing,packed_sounds=len(strips),
        packed_textures=len(images),selected_solid_meshes=len(solids),
        source_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
        shot_checks=qc.focus_check(bodies))
    (OUT/"continuity.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (OUT/"audit.log").write_text(f"Checked {SC.frame_end} frames at stride {qc.STEP}: {len(unintended)} "
                                f"unintended collision pairs, contact pass {pass_contact}, exit pass {pass_exit}.\n",
                                encoding="utf-8")


try:
    run()
except Exception:
    (OUT/"audit-error.log").write_text(traceback.format_exc(),encoding="utf-8")
    raise