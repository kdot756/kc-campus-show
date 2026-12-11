"""Audit the saved EP17 coverage, cast, tracked objects, and selected set geometry."""
import hashlib
import json
import math
import sys
import traceback
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE),str(HERE.parent)]

import check_ep12 as qc
from ep17_revision_timing import FrameMap
from kc.props_ep17 import BALL_RADIUS, BAT_POINT
from kc.sets_ep17 import DOOR_LEFT, DOOR_RIGHT, DOOR_Y, JACK, PORTAL, ROOF, SECOND, WALL_HIT

SC = bpy.context.scene
OUT = HERE/"renders"/"EP17"
AUDIO = HERE.parents[1]/"Audio"
if SC.get("episode_revision",1)==2:
    OUT = OUT/"Revised"
    AUDIO = AUDIO/"Revisions"
PLAN = json.loads((AUDIO/"EP17"/"timeline.json").read_text(encoding="utf-8"))
BASE = json.loads((HERE.parents[1]/"Audio"/"EP17"/"timeline.json").read_text(encoding="utf-8"))
revised_frame = FrameMap(PLAN.get("original_frame_map",((1,1),(BASE["end"],BASE["end"]))))
B = json.loads(SC["beats"])
VIS = json.loads(SC["visibility"])
SHOTS = qc.SHOTS = json.loads(SC["shots"])
O = bpy.data.objects
PROP = {key:O[name] for key,name in json.loads(SC["prop_roots"]).items()}


def line(n):
    return PLAN["lines"][n-1]["f0"]


def distance(a,b):
    return round((Vector(a)-Vector(b)).length,5)


def owners(ob):
    return [item.name for item in ob.constraints if item.type=="CHILD_OF" and item.influence>.5]


def world(name,frame):
    return qc.world(O[name],frame).translation


def project(point):
    q = world_to_camera_view(SC,SC.camera,Vector(point))
    return dict(x=round(q.x,3),y=round(q.y,3),inside=q.z>0 and .025<q.x<.975 and .04<q.y<.98)


def measurements():
    value,screen = {},{}
    dark,ball,bat = (PROP[name] for name in ("shadow_pad","ball","bat"))
    handoff = B["snatch"]
    a = qc.world(dark,handoff-1)
    prior_palm = O["Shadow Figure_HandL"].matrix_world.translation
    z = qc.world(dark,handoff)
    value["snatch"] = dict(delta=distance(a.translation,z.translation),
                           rotation=round(math.degrees(a.to_quaternion().rotation_difference(z.to_quaternion()).angle),3),
                           giver_gap=distance(a.translation,prior_palm),
                           receiver_gap=distance(z.translation,O["KC_HandR"].matrix_world.translation),
                           owner=owners(dark))
    screen["handoff"] = project(z.translation)

    for label,frame,prop in (("white_controller",B["throw"],PROP["kc_pad"]),
            ("black_controller",revised_frame(1107),dark),("brushback",B["pitch_fire"],ball),("final_pitch",B["final_pitch"],ball)):
        a,z = (qc.world(prop,f).translation for f in (frame-1,frame))
        value[label+"_release"] = distance(a,z)

    minimum = (float("inf"),0)
    mire = O["Mir_HeadMesh"]
    for f in range(B["throw"],B["wall_hit"]+1):
        matrix = qc.world(PROP["kc_pad"],f)
        gap = qc.bvh(mire).find_nearest(matrix.translation)[3]-.14
        minimum = min(minimum,(gap,f))
    value["near_mirs_head"] = dict(clearance=round(minimum[0],4),frame=minimum[1])
    wall = qc.world(PROP["kc_pad"],B["wall_hit"]).translation
    value["drywall_contact"] = distance(wall,WALL_HIT)
    screen["wall"] = project(wall)

    helmet = O["Mir's batter helmet"]
    minimum = (float("inf"),0)
    for f in range(B["pitch_fire"],B["pitch_gone"]):
        pitch = qc.world(ball,f).translation
        for shell in helmet.children:
            if shell.type=="MESH":
                nearest = qc.bvh(shell).find_nearest(pitch)[3]-BALL_RADIUS
                minimum = min(minimum,(nearest,f))
    value["helmet_clearance"] = dict(gap=round(minimum[0],4),frame=minimum[1])
    screen["brushback"] = project(qc.world(ball,B["pitch_miss"]).translation)

    palm = world("KC_HandL",B["plug"])
    value["plug_to_console"] = distance(palm,JACK)
    screen["plug"] = project(JACK)
    button = next(obj for obj in dark.children if obj.name.startswith("Center start button"))
    original = (qc.world(dark,B["start_button"]-2).inverted() @ button.matrix_world).translation
    actual = qc.world(button,B["start_button"]).translation
    pressed = dark.matrix_world.inverted() @ actual
    value["start_button"] = distance(actual,O["KC_HandR"].matrix_world.translation)
    value["button_travel"] = distance(pressed,original)
    screen["start_button"] = project(actual)

    value["portal"] = {}
    for who,finish in (("KC",revised_frame(1115)),("Michael",revised_frame(1122)),("Mir",revised_frame(1126))):
        root = qc.world(O[who+"_Root"],finish)
        value["portal"][who] = dict(distance=distance(root.translation,PORTAL),
                scale=round(root.to_scale().x,3),shown=not O[who+"_HeadMesh"].hide_render)
        screen["portal_"+who] = project(root.translation)

    impact = qc.world(ball,B["grand_slam"]).translation
    barrel = bat.matrix_world@Vector(BAT_POINT)
    value["bat_to_ball"] = distance(impact,barrel)
    screen["swing"] = project(impact)
    apex = qc.world(ball,B["roof_hit"]).translation
    value["roof"] = distance(apex,ROOF)
    screen["roof"] = project(apex)
    value["second_base_palm"] = distance(world("Michael_HandR",revised_frame(BASE["beats"]["safe"]-5)),(SECOND[0]+.015,SECOND[1]+.161,.151))
    screen["second_base"] = project((SECOND[0]+.015,SECOND[1]+.161,.151))

    snack = world("Wayne's Cheetos-dusted fingers",B["snack_bite"])
    mouth = O["Wayne_Head"].matrix_world@Vector((.027,-.235,.11))
    value["snack_to_mouth"] = distance(snack,mouth)
    screen["snack"] = project(snack)
    f = B["bonk_kc"]
    qc.world(PROP["michael_pad"],f)
    impacts = json.loads(SC["impacts"])
    value["single_bonk_palm"] = distance(O["Michael_HandR"].matrix_world.translation,impacts["bonk"])
    screen["single_bonk"] = project(impacts["bonk"])
    SC.frame_set(B["double_bonk"])
    value["double_bonk_palms"] = [distance(O[name].matrix_world.translation,point) for name,point in
                                zip(("KC_HandL","Michael_HandR"),impacts["double_bonk"])]
    screen["double_bonk"] = project(Vector(impacts["double_bonk"][0]).lerp(Vector(impacts["double_bonk"][1]),.5))
    return value,screen


def continuity(bodies):
    errors = []
    held = 0
    limit = B["black"]
    held_spans = {
        "kc_pad":((line(2),B["throw"]),),
        "michael_pad":((line(2),limit),),
        "bag":((line(2),B["wayne_clear"]),),
        "shadow_pad":((B["shade_reveal"],revised_frame(1107)),),
        "phone":((B["phone"],revised_frame(1538)),),
        "bat":((1,line(2)),(B["bat_grip"],line(15))),
        "ball":((1,line(2)),(line(12),B["pitch_fire"]),(B["batter_set"]+1,B["final_pitch"])),
    }
    visible_spans = dict(held_spans, kc_pad=((line(2),line(8)),(line(10),line(11)),(line(15),limit)),
        michael_pad=((line(2),line(8)),(line(10),revised_frame(1123)),(line(15),limit)),
        shadow_pad=((B["shade_reveal"],line(11)),(line(15),B["crumble"])),
        ball=((1,line(2)),(line(12),B["pitch_gone"]),(B["batter_set"]+1,B["roof_hit"]+1)))
    for f in range(1,SC.frame_end+1,qc.STEP):
        SC.frame_set(f)
        for key,prop in PROP.items():
            active = owners(prop)
            held += len(active)
            expected_owners = int(any(a<=f<z for a,z in held_spans[key]))
            should_show = any(a<=f<z for a,z in visible_spans[key])
            if len(active)!=expected_owners or bool(not prop.hide_render)!=should_show:
                errors.append(dict(frame=f,prop=key,owners=active,owner_count=expected_owners,show=should_show))
            if len(active)==1 and key=="shadow_pad":
                correct = "Shadow Figure L grip" if f<B["snatch"] else "KC takes the same obsidian controller"
                if active[0]!=correct:
                    errors.append(dict(frame=f,prop=key,owner=active,expected=correct))
    exits = {}
    for who,key in (("Wayne","wayne_clear"),("KC","kc_clear")):
        f = B[key]
        SC.frame_set(f-1)
        clearance = min(v.y-DOOR_Y-.18 for ob in bodies[who] for v in qc.coordinates(ob))
        SC.frame_set(f)
        exits[who] = dict(frame=f,clearance=round(clearance,3),fully_hidden=all(o.hide_render for o in bodies[who]))
    jambs={}
    for who,first,last in (("Wayne",B["wayne_walk"],B["wayne_clear"]),("KC exit",B["kc_walk"],B["kc_clear"]),
                           ("KC entry",B["dorm_return"],B["plug"])):
        margins = []
        for f in range(first,last):
            SC.frame_set(f)
            vertices = [v for ob in bodies[who.split()[0]] for v in qc.coordinates(ob) if abs(v.y-DOOR_Y)<.21]
            if vertices:
                margins.append(min(min(v.x-DOOR_LEFT,DOOR_RIGHT-v.x) for v in vertices))
        jambs[who] = round(min(margins),4) if margins else None
    return dict(errors=errors,held_frame_checks=held,exits=exits,door_jamb_margins=jambs)


def run():
    assert SC["episode_id"]=="EP17"
    assert (SC.frame_start,SC.frame_end)==(1,PLAN["end"]-1)
    assert (SC.render.resolution_x,SC.render.resolution_y,SC.render.fps)==(1080,1920,30)
    assert (SC.frame_end+8)/30<=PLAN["runtime_ceiling"]
    assert [s["id"] for s in PLAN["lines"]]==[f"L{i:02d}" for i in range(1,18)]
    assert [s["f1"] for s in SHOTS[:-1]]==[s["f0"] for s in SHOTS[1:]]
    cuts = {m.frame for m in SC.timeline_markers if m.camera}
    timing = all(row["f0"] in cuts and row["f1"] in cuts for row in PLAN["lines"])
    timing = timing and all(s["f1"]-s["f0"]<=75 for s in SHOTS)
    strips = {s.name.split(" \u00b7 ")[0]:s for s in SC.sequence_editor.strips}
    assert len(strips)==18 and all(s.sound.packed_file for s in strips.values())
    for row in PLAN["lines"]:
        s = strips[row["id"]]
        assert (s.frame_final_start,s.frame_final_end)==(row["f0"],row["f1"])
    images = [image for image in bpy.data.images if image.source=="FILE" and image.users]
    assert images and all(image.packed_file or image.packed_files for image in images)
    bodies = {who:[O[f"{who}_{part}Mesh"] for part in ("Head","Torso","ArmR","ArmL","LegR","LegL")] for who in VIS}
    solids = [o for o in SC.objects if o.type=="MESH" and o.get("solid")]
    numbers,framing = measurements()
    records = continuity(bodies)
    count,hits = qc.pairs_check(bodies,solids)
    intentional, unintended = [], []
    original = BASE["beats"]
    for item in hits:
        pair,f,z = item["pair"],item["first"],item["last"]
        planned = (
            ("KC_ArmRMesh","Shadow Figure_ArmLMesh",revised_frame(original["snatch"]-4),revised_frame(original["snatch"]+1)),
            ("Wayne_HeadMesh","Wayne_ArmRMesh",revised_frame(original["snack_bite"]-6),revised_frame(original["snack_bite"]+12)),
            ("Mir_HeadMesh","Mir_ArmRMesh",revised_frame(original["dive"]+7),revised_frame(original["dive"]+28)),
            ("KC_HeadMesh","Michael_ArmRMesh",revised_frame(original["bonk_kc"]-3),revised_frame(original["bonk_kc"]+3)),
            ("Mir_HeadMesh","Michael_ArmRMesh",revised_frame(original["double_bonk"]-2),revised_frame(original["double_bonk"]+3)),
            ("Mir_HeadMesh","KC_ArmLMesh",revised_frame(original["double_bonk"]-2),revised_frame(original["double_bonk"]+3)),
        )
        target = intentional if any(a in pair and b in pair and start<=f<=z<=end for a,b,start,end in planned) else unintended
        target.append(item)
    snatch = numbers["snatch"]
    touch = (timing and not records["errors"] and max(count)<=5 and snatch["delta"]<.008 and
             snatch["rotation"]<2 and max(snatch["giver_gap"],snatch["receiver_gap"])<.14 and
             len(snatch["owner"])==1 and numbers["drywall_contact"]<.012 and
             .012<numbers["near_mirs_head"]["clearance"]<.32 and
             .012<numbers["helmet_clearance"]["gap"]<.40 and
             .145<numbers["bat_to_ball"]<.205 and numbers["roof"]<.013 and
             all(numbers[f"{key}_release"]<.013 for key in ("white_controller","black_controller","brushback","final_pitch")) and
             numbers["plug_to_console"]<.155 and numbers["start_button"]<.145 and .011<numbers["button_travel"]<.013 and
             numbers["second_base_palm"]<.15 and numbers["snack_to_mouth"]<.20 and
             numbers["single_bonk_palm"]<.18 and max(numbers["double_bonk_palms"])<.19 and
             all(v["distance"]<.19 and v["scale"]<.10 and v["shown"] for v in numbers["portal"].values()) and
             all(item["inside"] for item in framing.values()))
    exit_pass = (all(item["fully_hidden"] and item["clearance"]>.12 for item in records["exits"].values()) and
                 all(m is not None and m>.04 for m in records["door_jamb_margins"].values()))
    report = dict(source_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
                  sample_step=qc.STEP,line_cuts=17,camera_segments=len(SHOTS),timing_pass=timing,
                  program_frames=SC.frame_end,visible_rigs=count,intersections=unintended,
                  intentional_contacts=intentional,contact_pass=touch,exit_pass=exit_pass,
                  contact_distances=numbers,framing=framing,contacts=records,
                  packed_sounds=len(strips),packed_textures=len(images),
                  selected_solid_meshes=len(solids),shot_checks=qc.focus_check(bodies))
    (OUT/"continuity.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (OUT/"audit.log").write_text(f"{SC.frame_end} frames at stride {qc.STEP}. "
        f"Timing {timing}. Contacts {touch}. Exits {exit_pass}. {len(unintended)} unintended mesh pairs.\n",encoding="utf-8")


try:
    run()
except Exception:
    (OUT/"audit-error.log").write_text(traceback.format_exc(),encoding="utf-8")
    raise
