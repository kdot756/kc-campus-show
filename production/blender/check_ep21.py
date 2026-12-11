"""Frame-by-frame checks against EP21's actual audio, props, characters and saved scene."""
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
from kc.acting_ep21 import SOCKET_PLUG
from kc.props_ep21 import BOOK_REST, CODE_REST
from kc.sets_ep21 import DOOR

ROOT=HERE.parents[1]
AUDIO=ROOT/"Audio"/"EP21"
REPORT=HERE/"renders"/"EP21"
timeline_path=AUDIO/"timeline.json"
plan=json.loads(timeline_path.read_text(encoding="utf-8"))
scene=bpy.context.scene
b=plan["beats"]
rows=plan["lines"]
shots=json.loads(scene["shots"])
error=[]
spans={}


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def need(ok,label):
    if not ok:
        error.append(label)


def fault(label,f,amount=0):
    spans.setdefault(label,[]).append((f,amount))


def compact(hits):
    out=[]
    for f,amount in hits:
        if not out or f>out[-1]["f1"]+1:
            out.append(dict(f0=f,f1=f,worst=amount))
        else:
            out[-1]["f1"]=f
            out[-1]["worst"]=max(out[-1]["worst"],amount)
    return out


need(scene["episode_id"]=="EP21","wrong episode")
need(scene["script_sha256"]==sha(ROOT/"Scripts"/"ep21_the_midterm_all_nighter_KC.md"),"script changed")
need(scene["timeline_sha256"]==sha(timeline_path),"timeline changed")
need(scene.frame_start==1 and scene.frame_end+1==plan["end"],"saved scene range diverges")
need((scene.render.fps,scene.render.fps_base)==(30,1.),"fps is not 30")
need((scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage)==(1080,1920,100),
     "saved frame resolution is not native 1080 by 1920")
marks={m.frame:m.camera.name for m in scene.timeline_markers if m.camera}
need(marks=={s["f0"]:s["camera"] for s in shots},"marker bindings changed")
need(shots[0]["f0"]==1 and shots[-1]["f1"]==plan["end"],"cameras do not cover the program")
need(all(x["style"]!=y["style"] and x["f1"]==y["f0"] for x,y in itertools.pairwise(shots)),
     "adjacent cameras repeat a preset or leave a gap")
need(len(rows)==19 and [r["id"] for r in rows]==[f"L{i:02}" for i in range(1,20)],"dialogue line IDs changed")
for row in rows:
    a,z=row["f0"],row["f1"]
    need(a in marks and z in marks,f"{row['id']} does not start and end at picture cuts")
    lens_beats=[s["f1"]-s["f0"] for s in shots if a<=s["f0"]<z]
    need(len(lens_beats)==1 or all(45<=n<=75 for n in lens_beats),f"cadence outside 45-75 frames for {row['id']}")

sounds={s.name.split()[0]:s for s in scene.sequence_editor.strips_all if s.type=="SOUND"}
need(len(sounds)==20,"expected nineteen dialogue strips and a music/foley strip")
for row in rows:
    s=sounds.get(row["id"])
    need(s and s.frame_final_start==row["f0"] and s.frame_final_end==row["f1"] and s.sound.packed_file,
         f"{row['id']} strip is missing, out of sync, or unpacked")
need(all(s.sound.packed_file for s in sounds.values()),"at least one WAV is unpacked")
need(not [i.name for i in bpy.data.images if i.source=="FILE" and i.users and not i.packed_file],
     "at least one active texture is unpacked")

objects=bpy.data.objects
cast=("KC","Mir","Michael","Wayne","Terry","MrM","Dean")
body={n:{k:objects[f"{n}_{k}"] for k in ("Root","Torso","Head")} for n in cast}
hands={n:[obj for obj in body[n]["Root"].children_recursive if "hand " in obj.name.lower() or
          ("hand" in obj.name.lower() and obj.type=="EMPTY")] for n in cast}
props={name:objects[id] for name,id in json.loads(scene["props"]).items()}
sentinel=objects[scene["sentinel_root"]]
door=objects["Lounge door right hinge"]
solids=[o for o in scene.objects if o.type=="MESH" and o.get("solid") and o.name.startswith((
    "Common lounge side partition","TV wall","North lounge wall pier","Hall entry header","Lounge oak swing door",
    "Corridor far wall","Snack table top","Booster station top"))]
all_boxes={o.name:([min(v[i] for v in o.bound_box) for i in range(3)],
                   [max(v[i] for v in o.bound_box) for i in range(3)]) for o in solids}
contact={}
minimum=float("inf")
highest_cast=0
active_checks=0
last_world={}
xpos=lambda o:o.matrix_world.translation


def contains(o,point,pad=0):
    lo,hi=all_boxes[o.name]
    p=o.matrix_world.inverted() @ point
    return all(lo[i]-pad<=p[i]<=hi[i]+pad for i in range(3))


def contact_distance(frame,name,p,goal):
    if frame not in contact:
        contact[frame]={}
    contact[frame][name]=round((Vector(p)-Vector(goal)).length,4)


for f in range(1,scene.frame_end+1):
    scene.frame_set(f)
    visible=[n for n in cast if not body[n]["Root"].hide_render]
    count=len(visible)+int(not sentinel.hide_render)
    highest_cast=max(count,highest_cast)
    if count>5:
        fault("Cast count including Sentinel",f,count)
    if scene.camera.name.startswith("CAM_BLACK"):
        continue
    eye=xpos(scene.camera)
    for o in solids:
        if contains(o,eye,.022):
            fault("Camera intersects "+o.name,f)
    for n in visible:
        actor=body[n]
        root=xpos(actor["Root"])
        head=actor["Head"].matrix_world@Vector((0,0,.14))
        torso=actor["Torso"].matrix_world@Vector((0,0,.24))
        if (eye-head).length<.36 or (eye-torso).length<.40:
            fault("Camera inside "+n,f)
        for o in solids:
            # Expanded horizontal clearance for standing roots and actual head/torso.
            floor=(root.x,root.y, .53 if o.name.startswith("Snack table") else 1.04)
            probes=(head,torso) if "header" in o.name else (head,torso,Vector(floor))
            if any(contains(o,p,.05) for p in probes):
                fault(n+" intersects "+o.name,f)
        if n=="Mir" and b["mir_entry"]<=f<=b["mir_clear"] and abs(root.y-DOOR[1])<.43:
            active_checks+=1
            if abs(math.degrees(door.rotation_euler.z))<87 or abs(root.x-DOOR[0])>.20:
                fault("Mir crossed the door before or outside clearance",f)
    for n1,n2 in itertools.combinations(visible,2):
        a,c=(body[n]["Root"].matrix_world.translation for n in (n1,n2))
        d=(a.xy-c.xy).length
        minimum=min(minimum,d)
        if d<.73:
            fault("Body spacing "+n1+"/"+n2,f,round(.73-d,3))
        for left,right in ((n1,n2),(n2,n1)):
            target=body[right]["Torso"].matrix_world@Vector((0,0,.23))
            for h in hands[left]:
                if (xpos(h)-target).length<.18:
                    fault(left+" hand in "+right,f,round(.18-(xpos(h)-target).length,3))
    if f==b["plug_in"]:
        contact_distance(f,"plug inserted into outlet",xpos(props["plug"]),SOCKET_PLUG)
    if f==b["unplug"]:
        contact_distance(f,"plug starts in outlet on KC's grab",xpos(props["plug"]),SOCKET_PLUG)
    if f==b["unplug"]+11:
        contact_distance(f,"plug pulled away from outlet",xpos(props["plug"]),SOCKET_PLUG)
    if f==b["book_slam"]:
        contact_distance(f,"Business Law hits desk",xpos(props["law"]),BOOK_REST)
    if f==b["handbook_grab"]:
        contact_distance(f,"handbook rests at pickup mark",xpos(props["code"]),CODE_REST)
    if f==b["handbook_grab"]+15:
        contact_distance(f,"handbook moves up after pickup",xpos(props["code"]),CODE_REST)
    if f==b["mir_clear"]:
        need(xpos(body["Mir"]["Root"]).y<DOOR[1]-.55,"Mir never fully cleared the lounge door")
    if f==rows[13]["f0"]+65:
        need(xpos(body["Dean"]["Root"]).y>DOOR[1]+.50,"Vance crosses the closed lounge door")
    for name in ("law","code","astro","booster","plug","slice_b"):
        ob=props[name]
        world=xpos(ob).copy()
        prev=last_world.get(name)
        if prev and not ob.hide_render and prev[1]:
            diff=(world-prev[0]).length
            # Record release/transfer jumps, not movement on a camera cut.
            if diff>.47 and f not in marks:
                fault(name+" visible transform jump",f,round(diff,3))
        last_world[name]=(world,not ob.hide_render)

for name,p in contact.items():
    for label,d in p.items():
        if "moves up" in label or "pulled away" in label:
            need(d>.12,label+" insufficient movement")
        else:
            need(d<.08,label+" missed the target")
need(active_checks>4,"no evaluated frames crossed the door")

for label in spans:
    error.append(label)
constraints={name:[{"name":c.name,"target":c.target.name if c.target else None}
    for c in ob.constraints if c.type=="CHILD_OF"] for name,ob in props.items()}
for name in ("law","code","astro","booster","plug","slice_b","phone","mug"):
    need(bool(constraints[name]),name+" lacks a timed Child Of hand socket")
    need(all(k.interpolation=="CONSTANT" for fc in A.fcurves(props[name]) if fc.data_path.endswith(".influence")
             for k in fc.keyframe_points),name+" has interpolated Child Of influences")
report=dict(passed=not error,errors=error,events={name:compact(v) for name,v in spans.items()},
            blend_sha256=sha(bpy.data.filepath),timeline_sha256=sha(timeline_path),
            frames=scene.frame_end,shots=len(shots),sound_strips=len(sounds),audiocuts=19,
            peak_cast_with_sentinel=highest_cast,minimum_visible_body_gap_m=round(minimum,4),
            mir_doorway_frames=active_checks,contacts=contact,
            packed_textures=sum(1 for i in bpy.data.images if i.packed_file),constraints=constraints,
            tested_hand_sockets=sum(map(len,hands.values())),
            collision_scope="Body and hand spacing, camera near plane, critical wall/threshhold/door/outlet/table probes and named hero transitions.")
(REPORT/"continuity.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
if error:
    raise RuntimeError("\n".join(error))
