"""Verify Snow Day's line cuts, camera coverage, and in-scene contacts."""

import collections
import json
import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from kc.sets_ep12 import ENTRY, LANDING

SC=bpy.context.scene
PLAN=json.loads((HERE.parents[1]/"Audio/EP12/timeline.json").read_text(encoding="utf-8"))
OUT=HERE/"renders"/"EP12"/"continuity.json"
BEATS,LINES=PLAN["beats"],PLAN["lines"]
CAST=("KC","Mir","Michael","Chloe","Wayne","Dean")
SHOTS=json.loads(SC["shots"])
ARGS=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
STEP=int(ARGS[0]) if ARGS else 1


def coordinates(ob):
    return [ob.matrix_world @ Vector(corner) for corner in ob.bound_box]


def aabb(ob):
    v=coordinates(ob)
    return [(min(p[i] for p in v),max(p[i] for p in v)) for i in range(3)]


def overlap(a,b):
    return all(x[0]<y[1] and y[0]<x[1] for x,y in zip(a,b))


def bvh(ob):
    mesh=ob.data
    return BVHTree.FromPolygons([ob.matrix_world @ v.co for v in mesh.vertices],
                                [tuple(poly.vertices) for poly in mesh.polygons])


def vector(v):
    return list(map(lambda n:round(n,4),v))


def world(ob,f):
    SC.frame_set(f)
    return ob.matrix_world.copy()


def focus_check(objects):
    log=[]
    for shot in SHOTS:
        start,end=shot["f0"],shot["f1"]
        spans=[]
        for f in (start,(start+end-1)//2,end-1):
            SC.frame_set(f)
            offset=SC.camera.matrix_world.translation
            inside=[]
            for who,body in objects.items():
                for part in body:
                    if part.hide_render:
                        continue
                    bounds=coordinates(part)
                    points=[world_to_camera_view(SC,SC.camera,p) for p in bounds]
                    if any(p.z>0 for p in points) and max(p.x for p in points)>0 and min(p.x for p in points)<1:
                        if max(p.y for p in points)>0 and min(p.y for p in points)<1:
                            inside.append(who)
                            break
            spans.append(dict(frame=f,position=vector(offset),cast=inside))
        log.append(dict(name=shot["context"],samples=spans))
    return log


def pairs_check(bodies,barriers=None):
    counts=collections.Counter()
    hits=collections.defaultdict(list)
    wanted=("plaster","door","check-in desk solid","entrance wing","Miller lobby terrazzo")
    if barriers is None:
        barriers=[obj for obj in SC.objects if obj.type=="MESH" and
                  (obj.get("solid") or any(x in obj.name.lower() for x in wanted)) and
                  "frosting" not in obj.name and not obj.get("actor") and "stair" not in obj.name.lower()]
    static={}
    for f in range(1,SC.frame_end+1,STEP):
        SC.frame_set(f)
        visible={who:parts for who,parts in bodies.items() if not parts[0].hide_render}
        counts[len(visible)]+=1
        active=[(ob,aabb(ob)) for parts in visible.values() for ob in parts]
        fixed=[]
        for blocker in barriers:
            if blocker.hide_render:
                continue
            if blocker.parent:
                fixed.append((blocker,aabb(blocker),False))
            else:
                if blocker.name not in static:
                    static[blocker.name]=[aabb(blocker),None]
                fixed.append((blocker,static[blocker.name][0],True))
        trees={}
        for i,(actor,box1) in enumerate(active):
            for target,box2,cache in [*((x,y,False) for x,y in active[i+1:]),*fixed]:
                if not overlap(box1,box2):
                    continue
                if target.get("actor")==actor.get("actor") and not (
                    ("Arm" in actor.name and "Head" in target.name) or ("Head" in actor.name and "Arm" in target.name)
                ):
                    continue
                if actor.name not in trees:
                    trees[actor.name]=bvh(actor)
                if cache:
                    if static[target.name][1] is None:
                        static[target.name][1]=bvh(target)
                    tv=static[target.name][1]
                else:
                    if target.name not in trees:
                        trees[target.name]=bvh(target)
                    tv=trees[target.name]
                if trees[actor.name].overlap(tv):
                    hits[actor.name+" × "+target.name].append(f)
    records=[]
    for pair,frames in hits.items():
        spans=[]
        for f in frames:
            if not spans or f>spans[-1][-1]+STEP:
                spans.append([f,f])
            else:
                spans[-1][-1]=f
        records.append(dict(pair=pair,first=frames[0],last=frames[-1],frames=len(frames),spans=spans))
    return dict(sorted(counts.items())),records


def prop_check():
    motions=[]
    film=((bpy.data.objects["KC's blue snow shovel"],(LINES[1]["f0"],LINES[3]["f0"]+57,
                                                      LINES[18]["f0"]+8,LINES[18]["f0"]+9,BEATS["shovel_slap"]-1)),
          (bpy.data.objects["Spare orange snow shovel"],(LINES[1]["f0"],BEATS["shovel_release"]-1,
                                                       BEATS["shovel_release"],BEATS["shovel_land"])),
          (bpy.data.objects["Meteorology club heat drone"],(LINES[1]["f0"],BEATS["launch"]-1,BEATS["launch"],
                                                            BEATS["receiver_hit"])),
          (bpy.data.objects["Business Law · maroon textbook"],(LINES[15]["f0"]+9,LINES[15]["f0"]+10,
                   BEATS["book_release"]-1,BEATS["book_release"],BEATS["climax"],BEATS["receiver_hit"],
                   BEATS["book_catch"]-1,BEATS["book_catch"],BEATS["book_catch"]+6,BEATS["shovel_slap"]-1)))
    for obj,frames in film:
        events=[]
        for f in frames:
            SC.frame_set(f)
            active=[c for c in obj.constraints if c.influence>.5]
            target=active[0].target if len(active)==1 else None
            events.append(dict(frame=f,loc=vector(obj.matrix_world.translation),visible=not obj.hide_render,
                          grip=target.name if target else None,
                          error=round((obj.matrix_world.translation-target.matrix_world.translation).length,4) if target else None,
                          hand_gap=round((obj.matrix_world.translation-target.parent.matrix_world.translation).length,4) if target else None))
        motions.append(dict(prop=obj.name,events=events))
    book=film[-1][0]
    door_frames=[]
    for f in range(BEATS["book_release"],BEATS["climax"]+1):
        p=world(book,f).translation
        if abs(p.y-ENTRY)<.3:
            opening=min(abs(math.degrees(bpy.data.objects[f"Miller Hall entrance door {side}"].rotation_euler.z))
                        for side in ("left","right"))
            door_frames.append(dict(frame=f,book=vector(p),opening=round(opening,2)))
    chloe=bpy.data.objects["Chloe_Root"]
    out=[]
    for f in range(LINES[8]["f0"]-12,LINES[8]["f0"]):
        SC.frame_set(f)
        pts=[world_to_camera_view(SC,SC.camera,p) for obj in chloe.children_recursive
             if obj.type=="MESH" and obj.get("actor") for p in coordinates(obj)]
        out.append((f,round(min(p.x for p in pts),3),round(max(p.x for p in pts),3),not chloe.hide_render))
    f=BEATS["shovel_slap"]-1
    chest=world(bpy.data.objects["Mir_Torso"],f)@Vector((-.02,-.167,.305))
    handle=world(film[0][0],f)@Vector((0,0,.122))
    book_matrix=world(book,LINES[15]["f0"]+10)
    palm=book_matrix.inverted()@book.constraints[0].target.parent.matrix_world.translation
    book_grip_gap=Vector([max(0,abs(p)-radius) for p,radius in zip(palm,(.232,.202,.078))]).length
    return dict(props=motions,door_crossing=door_frames,chloe_exit=out,shovel_contact=round((handle-chest).length,4),
                textbook_grip_gap=round(book_grip_gap,4))


def run():
    assert (SC.render.resolution_x,SC.render.resolution_y,SC.render.fps)==(1080,1920,30)
    assert [a["f1"] for a in SHOTS[:-1]]==[b["f0"] for b in SHOTS[1:]]
    assert all(a["style"]!=b["style"] for a,b in zip(SHOTS,SHOTS[1:]))
    cuts={m.frame:m.camera.name for m in SC.timeline_markers if m.camera}
    assert all(row["f0"] in cuts and row["f1"] in cuts for row in LINES)
    assert all(45<=shot["f1"]-shot["f0"]<=75 for shot in SHOTS if shot["context"].startswith("L"))
    strips={t.name.split(" · ")[0]:t for t in SC.sequence_editor.strips}
    assert all(strips[row["id"]].frame_final_start==row["f0"] and
               strips[row["id"]].frame_final_end==row["f1"] and
               strips[row["id"]].sound.packed_file for row in LINES)
    bodies={who:[bpy.data.objects[who+"_HeadMesh"],*[bpy.data.objects[who+"_"+part+"Mesh"]
         for part in ("Torso","ArmR","ArmL","LegR","LegL")]] for who in CAST}
    data=prop_check()
    data["shot_checks"]=focus_check(bodies)
    data["visible_rigs"],data["intersections"]=pairs_check(bodies)
    data["sample_step"]=STEP
    data["line_cuts"]=len(LINES)
    data["camera_segments"]=len(SHOTS)
    data["program_frames"]=SC.frame_end
    OUT.write_text(json.dumps(data,indent=2),encoding="utf-8")


if __name__=="__main__":
    run()
