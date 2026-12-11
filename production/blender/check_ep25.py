"""Verify native edits and render review stills, covers, or a resumable frame range."""
import hashlib
import json
import math
import shutil
import sys
import traceback
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from kc.anim import fcurves
from kc.sets import point

AUD = HERE.parents[1] / "Audio/EP25/production"
OUT = HERE / "renders/EP25"
SCENE = bpy.context.scene
PLAN = json.loads((AUD/"timeline.json").read_text(encoding="utf8"))
SHOTS = json.loads(SCENE["shots"])
BEATS = PLAN["beats"]
CAST = {k:bpy.data.objects[v] for k,v in json.loads(SCENE["actors"]).items()}
PROPS = {k:bpy.data.objects[v] for k,v in json.loads(SCENE["props"]).items()}
REVISION = hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
FRAMES = HERE / ("frames_ep25_"+REVISION[:12])


def visible(obj):
    return not obj.hide_render


def audit():
    assert SCENE["episode_id"] == "EP25"
    assert SCENE.frame_start == 1 and SCENE.frame_end == PLAN["end"]-1 and SCENE.render.fps == 30
    assert SCENE["timeline_sha256"] == hashlib.sha256((AUD/"timeline.json").read_bytes()).hexdigest()
    markers = [m for m in SCENE.timeline_markers if m.camera]
    assert sorted((m.frame,m.camera.name) for m in markers) == [(s["f0"],s["camera"]) for s in SHOTS]
    assert SHOTS[0]["f0"] == 1 and SHOTS[-1]["f1"] == PLAN["end"]
    assert all(a["f1"] == b["f0"] for a,b in zip(SHOTS,SHOTS[1:]))
    strips = SCENE.sequence_editor.strips
    assert len(strips) == len(PLAN["lines"])+1 and all(s.sound.packed_file for s in strips)
    for row in PLAN["lines"]:
        strip = next(s for s in strips if s.name.startswith(row["id"]+" ·"))
        assert (strip.frame_final_start,strip.frame_final_end) == (row["f0"],row["f1"]),row["id"]
        assert not row["vo"] or not row["mouth"]
    mouth_curves = {name: fcurves(bpy.data.materials[name+"_Mouth"].node_tree)[0] for name in CAST}
    active_mouth = {f:row["speaker"] for row in PLAN["lines"] for f in row["mouth"]}

    min_sep, closest, max_cast = 100., None, 0
    marker_pts, issues = [], []
    index = 0
    for frame in range(1,PLAN["end"]):
        SCENE.frame_set(frame)
        if frame == SHOTS[index]["f1"]:
            index += 1
        shot = SHOTS[index]
        assert SCENE.camera.name == shot["camera"],frame
        if frame < BEATS["laugh"]:
            speaking = [name for name,curve in mouth_curves.items() if round(curve.evaluate(frame)) in (1,2)]
            expected = [active_mouth[frame]] if frame in active_mouth else []
            assert speaking == expected, (frame, speaking, expected)
        live = [(name,actor.matrix_world.translation.copy()) for name,actor in CAST.items() if visible(actor)]
        laundry = int(visible(PROPS["monster"]))
        max_cast = max(max_cast,len(live)+laundry)
        assert len(live)+laundry <= 5,frame
        for i,(name,loc) in enumerate(live):
            for other,dest in live[i+1:]:
                separation = (loc-dest).xy.length
                if separation<min_sep:
                    min_sep,closest = separation,(frame,name,other)
                if separation<.48 and len(issues)<25:
                    issues.append((frame,name,other,"center overlap"))
        if frame == (shot["f0"]+shot["f1"])//2:
            projected = []
            for name,point in live:
                point.z += 1.5
                ndc = world_to_camera_view(SCENE,SCENE.camera,point)
                if 0<ndc.x<1 and 0<ndc.y<1 and ndc.z>0:
                    projected.append(name)
            if not projected:
                issues.append((frame,shot["context"],"no visible head"))
            marker_pts.append(dict(frame=frame,shot=shot["context"],face_centers_in_picture=projected))

    SCENE.frame_set(BEATS["impact"])
    striking = PROPS["textbook"].matrix_world @ Vector((0,0,.07))
    core = PROPS["core"].matrix_world @ Vector((0,-.11,0))
    impact = (striking-core).length
    SCENE.frame_set(BEATS["bat"])
    binder = PROPS["binder"].matrix_world @ Vector((0,-.045,.10))
    hoodie = PROPS["hoodie"].matrix_world.translation
    deflect = (binder-hoodie).length
    SCENE.frame_set(BEATS["pretzels"]+3)
    bag = PROPS["snack"].matrix_world.translation
    if impact > .34:
        issues.append((BEATS["impact"],"textbook to illuminated core",round(impact,4)))
    if deflect > .15:
        issues.append((BEATS["bat"],"hoodie to binder",round(deflect,4)))
    if abs(bag.z-.671)>.012:
        issues.append((BEATS["pretzels"]+3,"pretzel tabletop contact",round(bag.z,4)))
    SCENE.frame_set(BEATS["exit"]-1)
    if CAST["Wayne"].matrix_world.translation.y < 3.93:
        issues.append((BEATS["exit"],"Wayne doorway clearance"))
    payload = dict(passed=not issues,scene_sha256=REVISION,picture_frames=SCENE.frame_end,
                   checked_timeline_frames=SCENE.frame_end,shot_count=len(SHOTS),sound_strips=len(strips),max_cast=max_cast,
                   minimum_cast_center_separation=round(min_sep,4),closest_cast_centers=closest,
                   book_core_contact_m=round(impact,4),hoodie_binder_contact_m=round(deflect,4),
                   picture_samples=marker_pts,findings=issues)
    (OUT/"continuity.json").write_text(json.dumps(payload,indent=2)+"\n",encoding="utf8")
    assert not issues,issues


def configure(mode):
    SCENE.render.use_compositing = False
    SCENE.render.use_sequencer = False
    SCENE.render.image_settings.file_format = "JPEG" if mode != "cover" else "PNG"
    SCENE.render.image_settings.quality = 94
    if mode == "review":
        SCENE.render.resolution_percentage = 32
        SCENE.eevee.taa_render_samples = 8
    elif mode == "cover":
        SCENE.render.resolution_percentage = 100
        SCENE.eevee.taa_render_samples = 24


def frame_to(frame,path):
    SCENE.frame_set(frame)
    SCENE.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def render_review():
    configure("review")
    folder = OUT/("review_"+REVISION[:12])
    folder.mkdir(exist_ok=True)
    samples = {((s["f0"]+s["f1"])//2) for s in SHOTS}
    samples.update(BEATS[k] for k in ("burst","bat","phase","impact","vortex","clothes","pretzels"))
    samples.update((BEATS["exit"]-6,SCENE.frame_end))
    for frame in sorted(samples):
        frame_to(frame,folder/f"f{frame:04d}.jpg")


def pose_for_cover(name, position, yaw, show=True):
    root = CAST[name] if name in CAST else PROPS[name]
    if root.animation_data:
        root.animation_data_clear()
    root.location = position
    root.rotation_euler = (0,0,math.radians(yaw))
    for thing in (root,*root.children_recursive):
        if not show and thing.animation_data:
            thing.animation_data_clear()
        thing.hide_render = not show
        thing.hide_viewport = not show
    return root


def covers():
    configure("cover")
    folder = HERE.parents[1]/"Videos/EP25/cover"
    folder.mkdir(parents=True,exist_ok=True)
    SCENE.frame_set(BEATS["phase"]-8)
    SCENE.timeline_markers.clear()
    pose_for_cover("KC",(.29,-.05,.014),-9)
    pose_for_cover("Ms. Gable",(-1.82,1.53,.07),-23)
    pose_for_cover("monster",(.24,3.31,.46),-6)
    pose_for_cover("Mir",(0,0,0),0,False)
    pose_for_cover("Michael",(0,0,0),0,False)
    for name in ("binder","scanner","hoodie"):
        for ob in (PROPS[name],*PROPS[name].children_recursive):
            if ob.animation_data:
                ob.animation_data_clear()
            ob.hide_render = True
    for material in bpy.data.materials:
        if material.name.startswith("KC") and material.node_tree and "Idx" in material.node_tree.nodes:
            tree = material.node_tree
            tree.animation_data_clear()
            idx = tree.nodes["Idx"]
            # Both face sheets use index five for the cover's shocked eyes and mouth.
            idx.outputs[0].default_value = 5
    fx_collection = PROPS["monster"].users_collection[0]
    point(fx_collection,"Cover lime silhouette",(.37,3.75,2.90),140,(.34,1.0,.19),.59)
    point(fx_collection,"Cover pale-blue ghost bounce",(-1.15,1.03,2.61),38,(.19,.59,1.0),.44)
    data = bpy.data.cameras.new("Blackwood art lens")
    data.sensor_fit = "VERTICAL"
    data.sensor_height = 36
    cam = bpy.data.objects.new("Blackwood cover camera",data)
    SCENE.collection.objects.link(cam)
    SCENE.camera = cam
    for suffix,eye,target,lens in (
        ("A",(-.58,-4.40,1.65),(-.50,1.18,1.86),29),
        ("B",(-.23,-4.23,1.49),(-.40,1.14,1.86),28),
    ):
        cam.location = eye
        cam.rotation_euler = (Vector(target)-Vector(eye)).to_track_quat("-Z","Y").to_euler()
        data.lens = lens
        SCENE.render.filepath = str(folder/f"raw-{suffix}.png")
        bpy.ops.render.render(write_still=True)


def valid(path):
    if not path.is_file() or path.stat().st_size < 3000:
        return False
    with path.open("rb") as stream:
        stream.seek(-2,2)
        return stream.read() == b"\xff\xd9"


def render_frames(a,z):
    configure("frames")
    FRAMES.mkdir(exist_ok=True)
    objects = [(obj,tuple(c for c in fcurves(obj) if not c.mute)) for obj in SCENE.objects
               if obj.animation_data]
    trees = [material.node_tree for material in bpy.data.materials if material.node_tree]
    data_curves = [curve for item in (*bpy.data.lights,*trees) for curve in fcurves(item) if not curve.mute]
    cache, copies, renders = {}, [], []
    for frame in range(a,z):
        path = FRAMES/f"f{frame:04d}.jpg"
        SCENE.frame_set(frame)
        camera = SCENE.camera
        # The scene uses keyed geometry, visibility, lights and face textures. Keep
        # held pictures identical while using a distinct image for every actual change.
        keyed_state = tuple(
            None if not visible(obj) or (obj.type=="CAMERA" and obj!=camera)
            else tuple(c.evaluate(frame) for c in curves)
            for obj,curves in objects
        )
        key = (camera.name,camera.data.lens,keyed_state,tuple(c.evaluate(frame) for c in data_curves))
        if key in cache and not valid(path):
            copies.append((cache[key],path))
        else:
            if not valid(path):
                renders.append(frame)
            cache[key] = path
    for frame in renders:
        frame_to(frame,FRAMES/f"f{frame:04d}.jpg")
    for source,target in copies:
        shutil.copyfile(source,target)
    assert all(valid(FRAMES/f"f{f:04d}.jpg") for f in range(a,z))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ["audit"]
    try:
        mode = args[0]
        if mode == "audit":
            audit()
        elif mode == "review":
            render_review()
        elif mode == "cover":
            covers()
        elif mode == "frames":
            render_frames(*(map(int,args[1:]) if len(args)==3 else (1,PLAN["end"])))
        else:
            raise ValueError(mode)
        (OUT/f"{mode}-error.log").unlink(missing_ok=True)
    except Exception:
        (OUT/f"{mode}-error.log").write_text(traceback.format_exc(),encoding="utf8")
        raise
