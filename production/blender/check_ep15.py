"""Audit EP15 timing, all active actors, and world-space practical contacts."""
import hashlib
import json
import math
import sys
import traceback
from collections import defaultdict
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import check_ep12 as qc
from kc.acting_ep15 import STUDENTS
from kc.sets_ep15 import CHIP_TABLE, LX, LOUNGE_DOOR, LOUNGE_OPENING, PORCH_DOOR, PORCH_X

SC = bpy.context.scene
OUT = HERE/"renders"/"EP15"
PLAN = json.loads((HERE.parents[1]/"Audio"/"EP15"/"timeline.json").read_text(encoding="utf-8"))
SHOTS = json.loads(SC["shots"])
B = json.loads(SC["beats"])
LINES = PLAN["lines"]
CAST = ("KC","Mir","Michael","Wayne","MrM","Dean",*STUDENTS)
O = bpy.data.objects
CHIP = "900Hz chip · one working prop"
LAW = "KC's 800-page Business Law textbook"
PRAC = (
    CHIP, LAW, "Wayne's Diet Dr. Kelp can", "Mr. M's visibly empty white mug",
    "Half-eaten spicy chicken sandwich", "Wayne's phone", "Michael's blue RA Code book",
)


def through_door(points, wall_y, opening):
    camera = SC.camera.matrix_world.translation
    exits = []
    for p in points:
        factor = (wall_y-camera.y)/(p.y-camera.y) if abs(p.y-camera.y)>1e-6 else -1
        if not 0 < factor < 1:
            return False
        exits.append(camera.lerp(p,factor).x)
    return max(exits) < opening[0] or min(exits) > opening[1]


def clearance(parts, plane_y):
    return min(point.y for part in parts for point in qc.coordinates(part))-plane_y


def pose(ob, frame):
    SC.frame_set(frame)
    return ob.matrix_world.copy()


def state(frame, obj):
    SC.frame_set(frame)
    active=[c for c in obj.constraints if c.type=="CHILD_OF" and c.influence>.5]
    return {
        "frame":frame, "location":qc.vector(obj.matrix_world.translation),
        "visible":not obj.hide_render, "grip":active[0].name if active else None,
    }


def contact_measurements():
    chip=O[CHIP]
    smash=pose(chip,B["smash"])
    book=pose(O[LAW],B["smash"])
    plate=pose(chip,B["chip_set"]+4)
    spill=pose(chip,B["spill"]+5) @ Vector((0,-.055,.015))
    soda_touch=O["Soda contacts the lanyard board"].matrix_world.translation
    target=book.inverted() @ (smash @ Vector((0,-.052,0)))
    gap=Vector([max(0,abs(v)-r) for v,r in zip(target,(.232,.2015,.078))]).length
    moves={}
    for name in ("chip_set","snatch","clip"):
        frame=B[name]
        prior=pose(chip,frame-1)
        current=pose(chip,frame)
        moves[name]={"distance":round((prior.translation-current.translation).length,5),
                     "angle":round(math.degrees(prior.to_quaternion().rotation_difference(current.to_quaternion()).angle),3)}
        moves[name]["angle"]=min(moves[name]["angle"], 360-moves[name]["angle"])
    left=pose(O["Mir_Head"],B["nickname"]+2)
    right=pose(O["Michael_Head"],B["nickname"]+2)
    facing=left.to_quaternion()@Vector((0,-1,0))
    gaze=math.degrees(facing.angle(right.translation-left.translation))
    hit=pose(O["KC_HandL"],B["smash"]).translation
    local_palm=book.inverted()@hit
    palm_gap=Vector([max(0,abs(v)-r) for v,r in zip(local_palm,(.232,.2015,.078))]).length
    hand=pose(O["Wayne_HandR"],B["snatch"]).translation
    grab=pose(chip,B["snatch"]).inverted() @ hand
    grab_gap=Vector([max(0,abs(point)-radius) for point,radius in zip(grab,(.148,.068,.105))]).length
    measurements=dict(
        table_center_to_mark=round((plate.translation-Vector(CHIP_TABLE)).length,5),
        soda_contact=round((spill-soda_touch).length,5),
        textbook_cover_to_chip=round(gap,5), book_palm_to_cover=round(palm_gap,5),
        snatch_hand_to_board=round(grab_gap,5), mir_eyeline_degrees=round(gaze,2),
    )
    return measurements,moves


def tracking(parts):
    active_checks=0
    switch_errors=[]
    root_vis_errors=[]
    check_exits=defaultdict(list)
    doors={
        "lounge":[o for o in SC.objects if o.name.startswith("Swing-door hinge") and abs(o.location.y-LOUNGE_DOOR)<.01],
        "porch":[o for o in SC.objects if o.name.startswith("Porch door pivot")],
    }
    door_planes={"lounge":LOUNGE_DOOR,"porch":PORCH_DOOR}
    moves={"lounge":("Wayne",B["lounge_run"],B["lounge_clear"]),
           "porch":("MrM",B["mr_step"],B["mr_clear"])}
    real_windows=json.loads(SC["visibility"])
    by_frame = {name:{frame+offset for event in events for offset in (-1,0,1) for frame in [B[event]]}
                for name,events in {
                    CHIP:("chip_reveal","chip_set","snatch","clip","spill","smash"),
                    LAW:("runup","smash"),
                    "Wayne's Diet Dr. Kelp can":("curb","spill","pulse"),
                    "Mr. M's visibly empty white mug":("mr_sip","mr_clear"),
                    "Half-eaten spicy chicken sandwich":("bite","chip_set"),
                    "Wayne's phone":("phone","panic"),
                }.items()}
    track=defaultdict(list)
    for frame in range(1,SC.frame_end+1,qc.STEP):
        SC.frame_set(frame)
        for who,spans in real_windows.items():
            if (not O[who+"_Root"].hide_render)!=any(a<=frame<z for a,z in spans):
                root_vis_errors.append((who,frame))
        for name in PRAC:
            prop=O[name]
            active=[c for c in prop.constraints if c.type=="CHILD_OF" and c.influence>.5]
            if len(active)>1:
                switch_errors.append(dict(prop=name,frame=frame,error="multiple holders"))
            if not prop.hide_render and active:
                active_checks += 1
                attach_error=(prop.matrix_world.translation-active[0].target.matrix_world.translation).length
                if attach_error>.005:
                    switch_errors.append(dict(prop=name,frame=frame,gap=round(attach_error,5)))
            if frame in by_frame.get(name,()):
                track[name].append(dict(
                    frame=frame,location=qc.vector(prop.matrix_world.translation),visible=not prop.hide_render,
                    grip=active[0].name if active else None,
                ))
        for key,(who,first,last) in moves.items():
            if first<=frame<=last:
                coords=[p for ob in parts[who] for p in qc.coordinates(ob)]
                y=door_planes[key]
                if min(p.y for p in coords)<y+.055 and max(p.y for p in coords)>y-.055:
                    angle=min(abs(math.degrees(obj.rotation_euler.z)) for obj in doors[key])
                    check_exits[key].append((frame,round(angle,2)))
    exits={}
    for key,(who,first,last) in moves.items():
        SC.frame_set(last)
        plane=door_planes[key]
        opening=([LX+x for x in LOUNGE_OPENING] if key=="lounge" else [PORCH_X-1.10,PORCH_X+1.10])
        corners=[p for ob in parts[who] for p in qc.coordinates(ob)]
        samples=check_exits[key]
        exits[key]=dict(
            frame=last,clearance=round(clearance(parts[who],plane),4),
            hidden_by_jamb=through_door(corners,plane,opening),
            opening_angle=min((a for _,a in samples),default=0),
            crossing_samples=len(samples),
        )
    SC.frame_set(B["chase_clear"])
    chase={}
    for who in ("Wayne",*STUDENTS):
        projected=[world_to_camera_view(SC,SC.camera,p) for ob in parts[who] for p in qc.coordinates(ob)]
        chase[who]=round(min(p.x for p in projected if p.z>0),4)
    return dict(tracks=track,held_frame_checks=active_checks,holder_errors=switch_errors,
                exits=exits,chase_right_edge=chase,root_visibility_errors=root_vis_errors)


def editorial_checks():
    cuts={shot["f0"]:shot for shot in SHOTS}

    def on_screen(frame,name):
        SC.frame_set(frame)
        obj=O[name]
        point=world_to_camera_view(SC,SC.camera,obj.matrix_world.translation)
        return not obj.hide_render and point.z>0 and .02<point.x<.98 and .02<point.y<.98

    nickname=B["nickname"]
    assert cuts[nickname-9]["style"]=="OTS_DIALOGUE" and cuts[nickname]["style"]=="ECU_FACE_REACTION"
    assert "Michael" in cuts[nickname]["context"] and on_screen(nickname+2,"Michael_Head")
    assert cuts[nickname]["f1"]<B["chip_reveal"]
    for frame in (B["snatch"],B["snatch"]+11,B["liquid_hit"],B["chip_glint"]+1):
        assert on_screen(frame,CHIP)
        board=O["Purple microchip epoxy board"]
        floor=min(world_to_camera_view(SC,SC.camera,point).y for point in qc.coordinates(board))
        assert floor>.41, (frame,"board overlaps the caption band",floor)
    assert cuts[31]["style"]=="DYNAMIC_TRACKING" and 31-cuts[1]["f0"]==30
    assert all((pose(O[who+"_Root"],B["chase_end"]).translation
                -pose(O[who+"_Root"],B["chase_clear"]).translation).length<.001
               for who in ("Wayne",*STUDENTS))
    flash=O["Two-frame reflection on the lanyard splash"].data
    glint=O["Three-frame glint on the wet chip"]
    hit=B["liquid_hit"]
    for frame in range(hit-1,hit+7):
        SC.frame_set(frame)
        assert (flash.energy>0)==(hit<=frame<hit+2)
        assert (not glint.hide_render)==(B["chip_glint"]<=frame<B["chip_glint"]+3)
    dip=B["porch_dip"]
    exposure=SC.compositing_node_group.nodes.get("Exposure").inputs["Exposure"]
    for frame,expected in ((dip-1,0),(dip+4,-3.8),(dip+9,0)):
        SC.frame_set(frame)
        assert math.isclose(exposure.default_value,expected,abs_tol=.001)
    smash=B["smash"]
    assert cuts[smash-12]["style"]=="LOW_ANGLE_WIDE"
    assert cuts[smash]["style"]=="ECU_FACE_REACTION" and on_screen(smash,LAW)
    assert cuts[smash]["f1"]==B["smash_hold"]+6
    return dict(nickname_reaction_frame=nickname,over_shoulder_frames=9,opening_wide_frames=30,
                chase_travel_frames_saved=B["chase_clear"]-1-B["chase_end"],
                spill_flash_frames=2,chip_glint_frames=3,porch_dip_frames=9,
                smash_frame=smash,impact_follow_through_frames=6)


def run():
    assert SC["episode_id"]=="EP15"
    assert (SC.render.resolution_x,SC.render.resolution_y,SC.render.fps)==(1080,1920,30)
    assert SC.frame_start==1 and SC.frame_end==PLAN["end"]-1
    assert (SC.frame_end+8)/30<=PLAN["runtime_ceiling"]
    assert tuple(row["id"] for row in LINES)==tuple(f"L{n:02d}" for n in range(1,19))
    assert [shot["f1"] for shot in SHOTS[:-1]]==[shot["f0"] for shot in SHOTS[1:]]
    assert SHOTS[0]["f0"]==1 and SHOTS[-1]["f1"]==PLAN["end"]
    assert all(a["style"]!=b["style"] for a,b in zip(SHOTS,SHOTS[1:]))
    cuts={m.frame for m in SC.timeline_markers if m.camera}
    assert all(row["f0"] in cuts and row["f1"] in cuts for row in LINES)
    assert {a["id"]:b["f0"]-a["f1"] for a,b in zip(LINES,LINES[1:]) if b["f0"]!=a["f1"]}==PLAN["gaps"]
    revision=int(SC.get("episode_revision",1))
    editorial_cuts={"L01","L06","L08","L09","L10","L11","L13","L16"} if revision==2 else set()
    for row in LINES:
        shots=[shot for shot in SHOTS if shot["context"].split(" · ")[0].split(".")[0]==row["id"]]
        assert shots and (shots[0]["f0"],shots[-1]["f1"])==(row["f0"],row["f1"])
        minimum=9 if row["id"] in editorial_cuts else 45 if len(shots)>1 else 1
        assert all(minimum<=s["f1"]-s["f0"]<=75 for s in shots)
    strips={s.name.split(" · ")[0]:s for s in SC.sequence_editor.strips}
    assert len(strips)==19 and all(s.sound.packed_file for s in strips.values())
    for row in LINES:
        sound=strips[row["id"]]
        assert (sound.frame_final_start,sound.frame_final_end)==(row["f0"],row["f1"])
    images=[image for image in bpy.data.images if image.source=="FILE" and image.users]
    assert images and all(image.packed_file or image.packed_files for image in images)
    edit=editorial_checks() if revision==2 else {}

    bodies={who:[O[who+"_"+part+"Mesh"] for part in ("Head","Torso","ArmR","ArmL","LegR","LegL")] for who in CAST}
    solids=[ob for ob in SC.objects if ob.type=="MESH" and ob.get("solid")]
    measures,exchange=contact_measurements()
    state_now=tracking(bodies)
    cast, hits=qc.pairs_check(bodies,solids)
    # Scripted hand-to-head contact is recorded separately from unintended intersections.
    intentional = []
    unintended = []
    allowances = (
        ("Wayne_",B["bite"]-7,B["bite"]+10,"bite"),
        ("Michael_",B["glasses"]-6,B["glasses"]+9,"glasses"),
        ("Mir_",B["wipe"]-6,B["wipe"]+10,"wipe"),
        ("MrM_",B["mr_sip"]-6,B["mr_sip"]+12,"sip"),
        ("MrM_",B["salute"]-6,B["salute"]+9,"salute"),
    )
    for hit in hits:
        first,second=hit["pair"].split(" × ")
        match=next((label for who,a,z,label in allowances if first.startswith(who) and second.startswith(who)
                    and a<=hit["first"]<=hit["last"]<=z),None)
        if match:
            intentional.append({**hit,"beat":match})
        else:
            unintended.append(hit)
    contact_pass=(
        not state_now["holder_errors"] and not state_now["root_visibility_errors"]
        and max((d["distance"] for d in exchange.values()))<=.015
        and max((d["angle"] for d in exchange.values()))<=2.1
        and measures["table_center_to_mark"]<=.007 and measures["soda_contact"]<=.015
        and measures["textbook_cover_to_chip"]<=.050 and measures["book_palm_to_cover"]<=.055
        and measures["snatch_hand_to_board"]<=.105 and measures["mir_eyeline_degrees"]<=18.0
    )
    exit_pass=(
        all(item["hidden_by_jamb"] and item["clearance"]>.1 and item["opening_angle"]>=81
            for item in state_now["exits"].values())
        and min(state_now["chase_right_edge"].values())>=1.
    )
    report=dict(
        sample_step=qc.STEP,line_cuts=len(LINES),camera_segments=len(SHOTS),program_frames=SC.frame_end,
        revision=revision,editorial=edit,
        visible_rigs=cast,intersections=unintended,intentional_contacts=intentional,
        contact_distances=measures,chip_transfers=exchange,contacts=state_now,contact_pass=contact_pass,exit_pass=exit_pass,
        packed_sounds=len(strips),packed_textures=len(images),selected_solid_meshes=len(solids),
        source_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),shot_checks=qc.focus_check(bodies),
    )
    (OUT/"continuity.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (OUT/"audit.log").write_text(
        f"Checked {SC.frame_end} frames at stride {qc.STEP}: {len(unintended)} collision pairs, "
        f"contact pass {contact_pass}, exit pass {exit_pass}.\n",encoding="utf-8",
    )


try:
    run()
except Exception:
    (OUT/"audit-error.log").write_text(traceback.format_exc(),encoding="utf-8")
    raise
