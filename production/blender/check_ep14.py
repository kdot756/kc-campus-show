
"""Check EP14's exact dialogue cuts, R6 clearance, and tracked practicals."""

import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))

import check_ep12 as qc
from kc.sets_ep14 import KITCHEN_DOOR, LOUNGE_DOOR, OUTLET, PLATE

SC = bpy.context.scene
PLAN = json.loads((HERE.parents[1]/"Audio"/"EP14"/"timeline.json").read_text(encoding="utf-8"))
B, LINES = PLAN["beats"], PLAN["lines"]
SHOTS = json.loads(SC["shots"])
CAST = ("KC","Mir","Michael","Wayne","Barnaby","MrM","Dean")
OBJECTS = bpy.data.objects
PRACTICALS = (
    ("Mir's dorm waffle iron", ("iron_show","iron_set","surge","dean_point")),
    ("Mir's single connector", ("plug_pick","plug_in","surge")),
    ("Wayne's half-eaten honey bun", ("bite",)),
    ("KC's residence hall keys", ("keys","lounge_exit")),
    ("Barnaby's green spatula", ("ghost_rise","spatula_hit","ghost_poof")),
    ("Mr. M's visibly empty white mug", ("mr_enter","mug_sip","mr_clear")),
    ("KC's waffle batter pitcher", ("batter_pick","pour","batter_return")),
    ("Cinnamon-sugar shaker from the top rack", ("jar_pick","dust")),
    ("Cinnamon waffle's white plate", ("plate_land","chef_pick")),
    ("The single finished cinnamon-sugar waffle", ("waffle_out","plate_land","chef_pick","chef_bite")),
    ("Michael's blue RA Code handbook", ("stare",)),
    ("KC's flat commercial waffle turner", ("waffle_out","plate_land")),
)


def clearance(parts, door_y):
    verts = [point for part in parts for point in qc.coordinates(part)]
    return min(point.y for point in verts)-door_y, max(point.y for point in verts)-door_y


def door_open_at(parts, door_y, doors):
    lower, upper = clearance(parts,door_y)
    if lower < .11 and upper > -.11:
        return min(abs(math.degrees(door.rotation_euler.z)) for door in doors)
    return None


def on_camera(parts):
    projected = [world_to_camera_view(SC,SC.camera,corner) for ob in parts for corner in qc.coordinates(ob)]
    return any(p.z > 0 for p in projected) and max(p.x for p in projected) > 0 and min(p.x for p in projected) < 1


def behind_right_jamb(parts):
    # Sample the camera ray at the exit wall. The service corridor is visible only through its opening.
    camera = SC.camera.matrix_world.translation
    gaps = []
    for part in parts:
        for pos in qc.coordinates(part):
            coeff=(KITCHEN_DOOR-camera.y)/(pos.y-camera.y)
            if not 0 <= coeff <= 1:
                return False
            point=camera.lerp(pos,coeff)
            gaps.append(point.x-4.22)
    return min(gaps) > .005


def measure_contacts():
    def xyz(name, frame, local):
        SC.frame_set(frame)
        return OBJECTS[name].matrix_world@Vector(local)

    iron = xyz(PRACTICALS[0][0],B["iron_set"],(0,0,.009))
    plug = xyz(PRACTICALS[1][0],B["plug_in"],(0,.115,0))
    strike = xyz(PRACTICALS[4][0],B["spatula_hit"],(0,0,-.620))
    waffle = xyz(PRACTICALS[9][0],B["plate_land"],(0,0,.004))
    return dict(
        waffle_iron_foot_to_counter=round(abs(iron.z-.9755),4),
        plug_tip_to_socket=round((plug-Vector(OUTLET)).length,4),
        spatula_blade_to_counter=round(abs(strike.z-.9755),4),
        waffle_to_plate_bed=round((waffle-(Vector(PLATE)+Vector((0,0,.049)))).length,4),
    )


def check_tracks(bodies, step):
    props = {name:OBJECTS[name] for name,_ in PRACTICALS}
    takes = {name:[] for name in props}
    slates = {name:{B[event]+n for event in keys for n in (-1,0,1)} for name,keys in PRACTICALS}
    jumps=[]
    held_checks = 0
    kitchen_doors = [o for o in SC.objects if o.name.startswith("Swing-door hinge") and abs(o.location.y-KITCHEN_DOOR)<.01]
    lounge_doors = [o for o in SC.objects if o.name.startswith("Swing-door hinge") and abs(o.location.y-LOUNGE_DOOR)<.01]
    exit_final,door_samples={},[]
    mr_visible,mr_late_clear=False,False
    for f in range(1,SC.frame_end+1,step):
        SC.frame_set(f)
        for name,ob in props.items():
            active=[c for c in ob.constraints if c.type=="CHILD_OF" and c.influence>.5]
            assert len(active)<=1,(name,f)
            distance=None
            if active and not ob.hide_render:
                held_checks += 1
                distance=(ob.matrix_world.translation-active[0].target.matrix_world.translation).length
                if distance>.005:
                    jumps.append({"prop":name,"frame":f,"gap":round(distance,4)})
            if f in slates[name]:
                takes[name].append(dict(frame=f,point=qc.vector(ob.matrix_world.translation),
                                        visible=not ob.hide_render,holder=active[0].target.parent.name if active else None,
                                        socket_error=round(distance,5) if distance is not None else None))
        if LINES[6]["f0"] <= f < LINES[6]["f1"]:
            for name in ("KC","Mir","Michael","Wayne"):
                door=door_open_at(bodies[name],LOUNGE_DOOR,lounge_doors)
                if door is not None:
                    door_samples.append((name,f,round(door,3)))
                exit_final[name] = round(clearance(bodies[name],LOUNGE_DOOR)[0],4)
        if LINES[15]["f0"] <= f < LINES[15]["f0"]+68:
            door=door_open_at(bodies["Dean"],KITCHEN_DOOR,kitchen_doors)
            if door is not None:
                door_samples.append(("Dean",f,round(door,3)))
        if B["mr_enter"] <= f <= B["mr_clear"]:
            mr_visible |= on_camera(bodies["MrM"]) and not behind_right_jamb(bodies["MrM"])
            if f >= B["mr_clear"]-step:
                mr_late_clear |= not on_camera(bodies["MrM"]) or behind_right_jamb(bodies["MrM"])
    return dict(props=takes, held_frame_checks=held_checks, holder_errors=jumps,
                exit_clearance=exit_final, minimum_door_angle=min((angle for _,_,angle in door_samples),default=0),
                door_crossing_samples=len(door_samples), mr_seen=mr_visible, mr_clear=mr_late_clear)


def run():
    assert SC["episode_id"]=="EP14"
    assert (SC.render.resolution_x,SC.render.resolution_y,SC.render.fps)==(1080,1920,30)
    assert SC.frame_start==1 and SC.frame_end==PLAN["end"]-1 and (SC.frame_end+8)/30<=PLAN["runtime_ceiling"]
    assert tuple(row["id"] for row in LINES)==tuple(f"L{n:02d}" for n in range(1,17))
    assert [a["f1"] for a in SHOTS[:-1]]==[s["f0"] for s in SHOTS[1:]]
    assert all(a["style"]!=b["style"] for a,b in zip(SHOTS,SHOTS[1:]))
    cuts={m.frame for m in SC.timeline_markers if m.camera}
    assert all(l["f0"] in cuts and l["f1"] in cuts for l in LINES)
    assert all(45<=s["f1"]-s["f0"]<=75 for s in SHOTS if s["context"].startswith("L") and s["context"][1].isdigit())
    assert {l["id"]:n["f0"]-l["f1"] for l,n in zip(LINES,LINES[1:]) if n["f0"]!=l["f1"]}==PLAN["gaps"]
    strips = {s.name.split(" · ")[0]:s for s in SC.sequence_editor.strips}
    assert len(strips)==17 and all(s.sound.packed_file for s in strips.values())
    assert all(strips[l["id"]].frame_final_start==l["f0"] and strips[l["id"]].frame_final_end==l["f1"] for l in LINES)
    textures=[im for im in bpy.data.images if im.source=="FILE" and im.users]
    assert all(im.packed_file or im.packed_files for im in textures)
    assert len(textures)>0
    bodies={who:[OBJECTS[who+"_HeadMesh"],*[OBJECTS[who+"_"+part+"Mesh"]
            for part in ("Torso","ArmR","ArmL","LegR","LegL")]] for who in CAST}
    barriers=[obj for obj in SC.objects if obj.type=="MESH" and obj.get("solid")]
    measurements=measure_contacts()
    details=check_tracks(bodies,qc.STEP)
    cast, intersections=qc.pairs_check(bodies,barriers)
    contact_pass=(max(measurements.values())<=.042 and not details["holder_errors"])
    exit_pass=(min(details["exit_clearance"].values())>.12 and details["minimum_door_angle"]>=84
               and details["mr_seen"] and details["mr_clear"])
    sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
    payload=dict(sample_step=qc.STEP,line_cuts=len(LINES),camera_segments=len(SHOTS),program_frames=SC.frame_end,
                 visible_rigs=cast,intersections=intersections,contact_distances=measurements,
                 contacts=details,contact_pass=contact_pass,exit_pass=exit_pass,
                 source_sha256=sha,packed_textures=len(textures),packed_sounds=len(strips),
                 shot_checks=qc.focus_check(bodies),selected_solid_meshes=len(barriers))
    (HERE/"renders"/"EP14"/"continuity.json").write_text(json.dumps(payload,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    try:
        run()
    except Exception:
        import traceback
        (HERE/"renders"/"EP14"/"audit-error.log").write_text(traceback.format_exc(),encoding="utf-8")
        raise
