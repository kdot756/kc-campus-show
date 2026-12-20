"""Audit the current Crunk Mir scene at every frame and report actual prop and door evidence."""
import hashlib
import itertools
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from kc import anim as A
from kc.assets_ep21_crunk import DOOR

ROOT=HERE.parents[1]
AUDIO=ROOT/"Audio"/"EP21"/"CrunkMir"
REPORT=HERE/"renders"/"EP21"/"CrunkMir"
SC=bpy.context.scene
P=json.loads((AUDIO/"timeline.json").read_text(encoding="utf-8"))
b,rows,end=(P[k] for k in ("beats","lines","end"))
shots=json.loads(SC["shots"])
objects=bpy.data.objects
people=("KC","Mir","Michael","Wayne","Zoe")
actor={name:{part:objects[f"{name}_{part}"] for part in ("Root","Head","Torso","ArmR","ArmL")} for name in people}
prop={key:objects[name] for key,name in json.loads(SC["props"]).items()}
door=objects["Lounge door right hinge"]
swing=objects["Game-night fridge hinge"]
solids=[o for o in SC.objects if o.type=="MESH" and o.get("solid") and o.name.startswith((
    "Common lounge side partition","TV wall","North lounge wall pier","Hall entry header","Lounge oak swing door",
    "Corridor far wall","Snack table top","Mini-fridge","Kitchenette cupboard"))]
bounds={o.name:tuple(tuple(g(v[i] for v in o.bound_box) for i in range(3)) for g in (min,max)) for o in solids}
hands={name:[o for o in actor[name]["Root"].children_recursive if o.type=="EMPTY" and "hand" in o.name.lower()]
       for name in people}
positions=lambda o:o.matrix_world.translation
events={}
checks=[]
mark={m.frame:m.camera.name for m in SC.timeline_markers if m.camera}
props_track={"cup","wings","bottle","zoe_phone","milk"}
prior={}
doorway=0
min_spacing=float("inf")
peak_cast=0


def require(ok,msg):
    if not ok:
        checks.append(msg)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def event(tag,f,amount=0):
    spans=events.setdefault(tag,[])
    if spans and spans[-1]["last"]==f-1:
        spans[-1]["last"]=f
        spans[-1]["worst"]=max(spans[-1]["worst"],amount)
    else:
        spans.append(dict(first=f,last=f,worst=amount))


def contains(o,p,pad):
    lo,hi=bounds[o.name]
    v=o.matrix_world.inverted()@p
    return all(lo[i]-pad<=v[i]<=hi[i]+pad for i in range(3))


require(SC.get("edition")=="CrunkMir" and SC["episode_id"]=="EP21","Incorrect episode")
require(SC["script_sha256"]==sha(ROOT/"Scripts"/"ep21_crunk_mir_KC.md"),"Script changed")
require(SC["timeline_sha256"]==sha(AUDIO/"timeline.json"),"Timeline changed")
require((SC.render.fps,SC.render.fps_base,SC.frame_start,SC.frame_end)==(30,1.,1,end-1),"Frame settings differ")
require((SC.render.resolution_x,SC.render.resolution_y,SC.render.resolution_percentage)==(1080,1920,100),
        "Saved file is not full-size")
require(mark=={s["f0"]:s["camera"] for s in shots},"Saved camera markers differ")
require(shots[0]["f0"]==1 and shots[-1]["f1"]==end,"Coverage is incomplete")
require(all(p["f1"]==q["f0"] and p["style"]!=q["style"] for p,q in itertools.pairwise(shots)),
        "Adjacent lenses repeat or leave unpictured frames")
streams={s.name.split()[0]:s for s in SC.sequence_editor.strips_all if s.type=="SOUND"}
require(len(streams)==17,"Expected 16 dialogue strips and one music and sound-effects strip")
require([i["id"] for i in rows]==[f"L{k:02}" for k in range(1,17)],"Unexpected dialogue IDs")
for row in rows:
    a,z=row["f0"],row["f1"]
    strip=streams.get(row["id"])
    require(a in mark and z in mark,f"{row['id']} dialogue does not start and end on cuts")
    require(strip and (strip.frame_final_start,strip.frame_final_end)==(a,z) and strip.sound.packed_file,
            f"{row['id']} has missing, unaligned or unpacked audio")
    lengths=[s["f1"]-s["f0"] for s in shots if a<=s["f0"]<z]
    require(len(lengths)==1 or all(45<=n<=75 for n in lengths),f"Uneven camera cadence during {row['id']}")
require(all(i.sound.packed_file for i in streams.values()),"An audio strip is unpacked")
require(not [i.name for i in bpy.data.images if i.source=="FILE" and i.users and not i.packed_file],
        "An active texture is unpacked")

door_records={}
for f in range(1,end):
    SC.frame_set(f)
    onscreen=[name for name in people if not actor[name]["Root"].hide_render]
    peak_cast=max(peak_cast,len(onscreen))
    if SC.camera.name.startswith("CAM_BLACK"):
        continue
    eye=positions(SC.camera)
    for o in solids:
        if contains(o,eye,.027):
            event("Camera in "+o.name,f)
    for name in onscreen:
        data=actor[name]
        root=positions(data["Root"])
        head=data["Head"].matrix_world@Vector((0,0,.148))
        torso=data["Torso"].matrix_world@Vector((0,0,.315))
        if (eye-head).length<.32 or (eye-torso).length<.35:
            event("Camera enters "+name,f)
        for o in solids:
            if contains(o,head,.045) or contains(o,torso,.045):
                event(name+" intersects "+o.name,f)
        if name=="Zoe" and abs(root.y-DOOR[1])<.36 and f>=b["zoe_entry"]:
            doorway+=1
            angle=abs(math.degrees(door.rotation_euler.z))
            if angle<85 or not 3.42<=root.x<=4.16:
                event("Zoe crosses without doorway clearance",f,round(angle,3))
            if f==b["clear"]:
                door_records["exit_y"]=round(root.y,3)
    for p,q in itertools.combinations(onscreen,2):
        d=(positions(actor[p]["Root"]).xy-positions(actor[q]["Root"]).xy).length
        min_spacing=min(d,min_spacing)
        if d<.75:
            event(p+"/"+q+" body spacing",f,round(.75-d,3))
        for r,t in ((p,q),(q,p)):
            target=actor[t]["Torso"].matrix_world@Vector((0,0,.28))
            if any((positions(hand)-target).length<.15 for hand in hands[r]):
                event(r+" hand enters "+t,f)
    for key in props_track:
        o=prop[key]
        w=positions(o).copy()
        visible=not o.hide_render
        if key in prior and visible and prior[key][1] and f not in mark:
            d=(w-prior[key][0]).length
            if d>.43:
                event(key+" visibly jumps",f,round(d,3))
        prior[key]=(w,visible)
    if f==b["clear"]:
        door_records["exit_y"]=round(positions(actor["Zoe"]["Root"]).y,3)
    if f==b["milk_pick"]:
        door_records["milk_pick_open_degrees"]=round(abs(math.degrees(swing.rotation_euler.z)),3)
    if f in (b["swap_phone"],b["phone_back"]):
        door_records[f"phone_transfer_{f}"]=sum(c.influence>.99 for c in prop["zoe_phone"].constraints)

require(peak_cast<=5,"More than five visible cast members")
require(doorway>=12 and door_records.get("exit_y",0)>4.45,"Zoe did not complete a visible exit")
require(door_records["milk_pick_open_degrees"]>=90,"Milk taken before fridge opens")
require(all(door_records[f"phone_transfer_{f}"]==1 for f in (b["swap_phone"],b["phone_back"])),
        "Zoe's phone has zero or multiple holders")
for key in props_track:
    require(any(c.type=="CHILD_OF" for c in prop[key].constraints),key+" has no timed grip")
    require(all(k.interpolation=="CONSTANT" for fc in A.fcurves(prop[key])
                if fc.data_path.endswith(".influence") for k in fc.keyframe_points),key+" grip is interpolated")
contact=json.loads(SC["contacts"])
report=dict(passed=not events and not checks,errors=checks,events=events,frames=end-1,shots=len(shots),
            sound_strips=len(streams),audited_door_frames=doorway,peak_visible_cast=peak_cast,
            closest_root_clearance=round(min_spacing,4),doors=door_records,contacts=contact,
            scene_sha256=sha(bpy.data.filepath),script_sha256=SC["script_sha256"],timeline_sha256=SC["timeline_sha256"],
            checks="All-frame proximity for heads, torsos, hands, selected solid geometry and camera. Physical handoff switch and door angles.")
(REPORT/"continuity.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
if not report["passed"]:
    raise RuntimeError(str(checks)+", "+", ".join(events))
