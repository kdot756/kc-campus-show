"""Audit every Laundry Portal cut, R6 clearance, and practical prop contact."""

import json
import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import check_ep12 as QC
from kc.sets_ep13 import TABLE, VALVE

SC=bpy.context.scene
PLAN=json.loads((HERE.parents[1]/"Audio"/"EP13"/"timeline.json").read_text(encoding="utf-8"))
OUT=HERE/"renders"/"EP13"/"continuity.json"
B,LINES=PLAN["beats"],PLAN["lines"]
SHOTS=json.loads(SC["shots"])
CAST=("KC","Mir","Michael","Maya","Wayne","Dean")


def local_distance(root,point,frame,hand):
    SC.frame_set(frame)
    return round((root.matrix_world@Vector(point)-hand.matrix_world.translation).length,4)


def event_report():
    objects=bpy.data.objects
    names=("KC's perforated laundry basket","Maya's detergent bottle","Mir's copper jumper clip",
           "Wall mounted silver pipe wrench","Neatly folded warm laundry stack","Mir's warm dry shirt")
    spans=((LINES[1]["f0"], B["basket_drop"]-5,B["basket_drop"]-4,B["basket_drop"], B["reload"],B["bundle"]),
           (LINES[6]["f0"],B["bottle_set"]-5,B["bottle_set"]-4,B["bottle_set"],B["reload"],B["bundle"]),
           (LINES[1]["f0"],B["clamp"]-1,B["clamp"],B["pull"]),
           (B["tool_grab"]-1,B["tool_grab"],B["tool_release"]-1,B["tool_release"],B["valve_hit"]),
           (LINES[16]["f0"],B["warm_lift"],B["stack_down"]-4,B["stack_down"],LINES[18]["f0"]),
           (LINES[16]["f0"],LINES[18]["f0"],B["bundle"]-5,B["bundle"]))
    props=[]
    for name,frames in zip(names,spans):
        ob=objects[name]
        events=[]
        for f in frames:
            SC.frame_set(f)
            links=[c for c in ob.constraints if c.influence>.5]
            d=(ob.matrix_world.translation-links[0].target.matrix_world.translation).length if len(links)==1 else None
            events.append(dict(frame=f, xyz=QC.vector(ob.matrix_world.translation),active=[c.name for c in links],
                               socket_error=round(d,4) if d is not None else None,shown=not ob.hide_render))
        props.append(dict(prop=name,events=events))
    tool=objects[names[3]]
    grab=local_distance(tool,(0,0,-.17),B["tool_grab"],tool.constraints[0].target.parent)
    hit=QC.world(tool,B["valve_hit"])@Vector((.098,-.023,.241))
    center=Vector(VALVE)+Vector((.008,-.071,.019))
    SC.frame_set(B["warm_lift"])
    opening=abs(math.degrees(objects["Washer Four door hinge"].rotation_euler.z))
    maya=objects["Maya_Root"]
    exit_ranges=[]
    for f in range(LINES[7]["f1"]-12,LINES[7]["f1"]):
        SC.frame_set(f)
        pts=[world_to_camera_view(SC,SC.camera,p) for ob in maya.children_recursive
             if ob.type=="MESH" and ob.get("actor") for p in QC.coordinates(ob)]
        exit_ranges.append((f,round(min(p.x for p in pts),3),round(max(p.x for p in pts),3),not maya.hide_render))
    return dict(props=props,wrench_hand_gap=grab,wrench_valve_gap=round((hit-center).length,4),
                washer_door_open_at_lift=round(opening,3),maya_exit=exit_ranges)


def run():
    assert (SC.render.resolution_x,SC.render.resolution_y,SC.render.fps)==(1080,1920,30)
    assert [x["f1"] for x in SHOTS[:-1]]==[y["f0"] for y in SHOTS[1:]]
    assert all(x["style"]!=y["style"] for x,y in zip(SHOTS,SHOTS[1:]))
    cuts={m.frame for m in SC.timeline_markers if m.camera}
    assert all(row["f0"] in cuts and row["f1"] in cuts for row in LINES)
    assert all(45<=x["f1"]-x["f0"]<=75 for x in SHOTS if x["context"].startswith("L"))
    assert (LINES[6]["f0"]-LINES[5]["f1"],LINES[16]["f0"]-LINES[15]["f1"])==(12,18)
    strips={x.name.split(" · ")[0]:x for x in SC.sequence_editor.strips}
    assert all(strips[row["id"]].frame_final_start==row["f0"] and
               strips[row["id"]].frame_final_end==row["f1"] and
               strips[row["id"]].sound.packed_file for row in LINES)
    bodies={who:[bpy.data.objects[who+"_HeadMesh"],*[bpy.data.objects[who+"_"+p+"Mesh"]
            for p in ("Torso","ArmR","ArmL","LegR","LegL")]] for who in CAST}
    barriers=[o for o in SC.objects if o.type=="MESH" and (o.get("solid") or
              o.name.startswith(("Washer Four raised swing-door ring","Washer Four breakaway glass","Washer Four door latch")))]
    data=event_report()
    data["shot_checks"]=QC.focus_check(bodies)
    data["visible_rigs"],data["intersections"]=QC.pairs_check(bodies,barriers)
    data["sample_step"]=QC.STEP
    data["line_cuts"]=len(LINES)
    data["camera_segments"]=len(SHOTS)
    data["program_frames"]=SC.frame_end
    OUT.write_text(json.dumps(data,indent=2),encoding="utf-8")


if __name__=="__main__":
    run()
