"""Repair Caldie's hair and effects, and synchronize the revised EP18 voices."""
import hashlib
import json
import math
import sys
import traceback
import wave
from array import array
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WORK = HERE / "renders" / "EP18" / "Polish"
PACING = WORK.parent / "Pacing"
AUDIO = ROOT / "Audio" / "Revisions" / "EP18"
OUT = ROOT / "Videos" / "EP18" / "Hair Voice Effects Revision"
INPUT = ROOT / "Videos" / "EP18" / "Pacing Revision" / "No Yelling on Game Night - Pacing Revision.blend"
BLEND = OUT / "No Yelling on Game Night - Hair Voice Effects Revision.blend"
sys.path.insert(0, str(HERE))
from kc import anim as A, rig
from kc.effects_ep12 import show
from kc.props_ep18 import line_curve
from kc.render_ep18 import batch_scenery, cover
from kc.sets_ep18 import TV
from kc.util import cyl, emit_mat, empty, mat
from edit_ep18 import EDIT_NAME, SOURCE_NAME, valid_frame


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def remove_tree(root):
    for child in reversed(list(root.children_recursive)):
        bpy.data.objects.remove(child, do_unlink=True)
    bpy.data.objects.remove(root, do_unlink=True)


def mesh_object(name, collection, parent, vertices, faces, materials):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    for tint in materials:
        data.materials.append(tint)
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    obj.parent = parent
    return obj


def fitted_crown(collection, parent, hair, edge):
    sides = 56
    profile = ((.176,.296),(.199,.302),(.207,.321),(.208,.352),(.197,.375),
               (.172,.395),(.124,.409),(.060,.416))
    vertices, faces = [], []
    for radius, height in profile:
        for side in range(sides):
            angle = math.tau * side / sides
            hairline = -.014 * math.sin(angle) * max(0., (.371-height)/.075)
            vertices.append((radius*math.cos(angle), radius*math.sin(angle)+.004,
                             height+hairline))
    for row in range(len(profile)-1):
        for side in range(sides):
            nxt = (side+1) % sides
            near, far = row*sides, (row+1)*sides
            faces.append((near+side, near+nxt, far+nxt, far+side))
    faces.append(tuple(range((len(profile)-1)*sides,len(profile)*sides)))
    cap = mesh_object("Caldie fitted braid crown", collection, parent, vertices, faces, (hair,))
    for face in cap.data.polygons:
        face.use_smooth = True
    # Raised cornrows run from the crown to the braid roots. The crown
    # underneath remains continuous, including the center part.
    for i in range(11):
        angle = math.radians(-23 + 22.6*i)
        points = []
        for radius, height in ((.041,.420),(.091,.419),(.132,.413),(.172,.399),
                               (.198,.379),(.208,.355),(.204,.335)):
            a = angle + .14*(.20-radius)/.16 * (1 if i<5 else -1)
            points.append((radius*math.cos(a), radius*math.sin(a)+.004,
                           height-.006*math.sin(a)*max(0.,(.395-height)/.060)))
        line_curve(f"Caldie cornrow {i+1}", collection, points, edge, .0064, parent)
    line_curve("Caldie center part", collection,
               [(0,-.173,.397),(0,-.126,.414),(0,-.052,.420),(0,.025,.421),
                (0,.103,.418),(0,.164,.406)], edge, .0033, parent)


def braid_length(index):
    return .237 + .132 * math.sin(math.pi*index/10)**1.05 + .018 * (index%3==0)


def plait(collection, root, x, y, index, hair, edge, lilac, gold):
    longitudinal, sides = 42, 10
    length = braid_length(index)
    twist = math.tau*(7.5+length*5.5)
    vertices, faces = [], []

    def center(t):
        return Vector((x*(.075*t+.021*math.sin(t*math.pi))+.010*math.sin(t*math.pi),
                       y*.068*t+.028*t*t, -length*t))

    for row in range(longitudinal+1):
        t = row/longitudinal
        point = center(t)
        tangent = (center(t+.005)-center(t-.005)).normalized()
        right = tangent.cross(Vector((0,1,0))).normalized()
        up = tangent.cross(right)
        for side in range(sides):
            a = side*math.tau/sides
            edge_radius = .024*(1-.27*t)*(1+.20*math.cos(3*a-twist*t))
            if row == longitudinal:
                edge_radius *= .64
            vertices.append(point+edge_radius*(right*math.cos(a)+up*math.sin(a)))
    for row in range(longitudinal):
        for side in range(sides):
            nxt = (side+1)%sides
            a, z = row*sides, (row+1)*sides
            faces.append((a+side,a+nxt,z+nxt,z+side))
    faces.append(tuple(range(longitudinal*sides,(longitudinal+1)*sides)))
    braid = mesh_object(f"Caldie woven plait {index+1}", collection, root, vertices, faces, (hair, edge))
    for face in braid.data.polygons:
        face.use_smooth = True
        ring, side = divmod(face.index, sides)
        if math.cos(3*(side+.5)*math.tau/sides-twist*(ring+.5)/longitudinal)>.82:
            face.material_index = 1
    if index in (0,2,5,8,10):
        tint = gold if index in (2,8) else lilac
        cyl("Caldie braid cuff", collection, .020, .017, center(.9), tint, root, verts=12)


def rebuild_hair(scene, beats):
    head = bpy.data.objects["Caldie_Head"]
    collection = head.users_collection[0]
    visible = json.loads(scene["visibility"])["Caldie"]
    bpy.data.objects.remove(bpy.data.objects["Braided hair cap"], do_unlink=True)
    hair = mat("Caldie espresso braids", rig.srgb("251927"), rough=.47)
    stitch = mat("Caldie braid weave", rig.srgb("3B2937"), rough=.53)
    lilac = mat("Caldie matte lilac cuff", rig.srgb("916DB5"), rough=.43)
    gold = mat("Caldie brass cuff", rig.srgb("A98649"), metal=.45, rough=.42)
    crown = empty("Caldie scalp and cornrows", collection, (0,0,0), head, .02)
    fitted_crown(collection,crown,hair,stitch)
    show(crown,*visible)
    for index in range(11):
        root = bpy.data.objects[f"Caldie braid swing {index:02d}"]
        for child in reversed(list(root.children_recursive)):
            bpy.data.objects.remove(child, do_unlink=True)
        root.animation_data_clear()
        angle = math.radians(-23+22.6*index)
        x,y = math.cos(angle),math.sin(angle)
        root.location = (.201*x,.199*y+.004,.326-.010*y)
        plait(collection,root,x,y,index,hair,stitch,lilac,gold)
        show(root,*visible)

        def sway(frame, power):
            phase = frame*.104+index*.64
            turn = math.sin(phase)
            lift = power*(22+7*turn)
            A.key(root,"rotation_euler",frame,A.rad(
                (y*lift+3*turn,-x*lift+2.5*math.sin(phase+.4),power*7*turn)),"BEZIER")

        for frame in range(1,170,12):
            sway(frame,1.)
        sway(170,1.)
        sway(191,1.)
        A.key(root,"rotation_euler",230,(0,0,0),"CONSTANT")
        for start,stop in ((beats["entry_walk"],beats["room_clear"]),
                           (beats["exit_walk"],beats["exit_clear"])):
            for frame in range(start,stop,12):
                sway(frame,.13)
            A.key(root,"rotation_euler",stop,(0,0,0),"BEZIER")
        A.key(root,"rotation_euler",beats["ignite"]-5,(0,0,0),"BEZIER")
        for frame in range(beats["ignite"]+14,beats["final_game"],12):
            sway(frame,1.)
        sway(beats["final_game"],.70)
        A.key(root,"rotation_euler",beats["calm"]+5,(0,0,0),"BEZIER")
    return head


def flame_mesh(collection, parent, name, tint, width, height, inset):
    # Taller curved shapes replace the wide cutouts covering the face and hands.
    outline = [(-.29,.02),(-.36,.20),(-.35,.40),(-.279,.62),(-.22,.80),(-.23,1.02),
               (-.155,.96),(-.094,.91),(-.028,1.08),(.014,1.27),(-.023,1.49),
               (.11,1.39),(.206,1.24),(.252,1.07),(.256,.90),(.326,.72),
               (.376,.52),(.36,.32),(.26,.12),(.12,.02)]
    vertices = [(x*width,inset,z*height) for x,z in outline]
    return mesh_object(name,collection,parent,vertices,[tuple(range(len(vertices)))],(tint,))


def repair_effects(head, beats):
    collection = bpy.data.collections["08 B u r n a - fire, steam and flying lounge"]
    for obj in list(collection.objects):
        if obj.name.startswith("Rising illustrated steam puff"):
            bpy.data.objects.remove(obj, do_unlink=True)
    warm = emit_mat("Burna steam warm gray", rig.srgb("D6C8BD"), .62)
    for side in (-1,1):
        for i in range(3):
            stem = empty("Caldie steam drift", collection, (side*.197,-.033,.279), head, .018)
            points = [(0,0,0),(side*.023,.002,.035),(side*.048,.004,.110),
                      (side*.039,.006,.163),(side*.073,.009,.219)]
            line_curve("Caldie steam wisp", collection, points, warm, .0064+.0013*(i==0), stem)
            a = beats["steam"] + i*9
            z = min(a+27, beats["ignite"]-1)
            show(stem,(a,z))
            for f,t,s in ((a,0.,.16),(a+8,.31,.78),(z-6,.71,.69),(z-1,1.,.18)):
                A.key(stem,"location",f,(side*(.197+t*.067),-.033+t*.019,.279+t*.179),"BEZIER")
                A.key(stem,"scale",f,(s,s,s),"BEZIER")

    reds = emit_mat("Burna ember-red silhouette", rig.srgb("C04236"), 1.01)
    inner = emit_mat("Burna orange core", rig.srgb("F5A153"), 1.19)
    for blade in sorted((o for o in collection.objects if o.name.startswith("Burna flame blade")),
                        key=lambda obj: obj.name):
        for child in list(blade.children):
            remove_tree(child)
        x,y,z = blade.location
        blade.location = (x*.96,max(.19,y),z+.007)
        for mesh in (flame_mesh(collection,blade,"Soft Burna flame edge",reds,.96,1.08,0.),
                     flame_mesh(collection,blade,"Soft Burna warm center",inner,.62,.74,-.016)):
            show(mesh,(1,192),(beats["ignite"],beats["calm"]))

    for obj in [item for item in bpy.data.objects if item.name.startswith("Arcade KO starburst")]:
        remove_tree(obj)
    guest = bpy.data.objects["Guest fighter"]
    for curve in A.fcurves(guest):
        if curve.data_path == "location":
            for i in reversed(range(len(curve.keyframe_points))):
                point = curve.keyframe_points[i]
                if point.co.x >= beats["walkoff"]:
                    curve.keyframe_points.remove(point, fast=True)
            curve.update()
    f, win = beats["walkoff"], beats["final_game"]
    for frame,x,z in ((f,.25,-.13),(f+17,.60,-.142),(f+35,1.03,-.148),
                      (f+48,1.32,-.39),(win-3,1.54,-.94)):
        A.key(guest,"location",frame,(x,-.095,z),"LINEAR")
    A.hide(guest,1,False)
    A.hide(guest,win-2,True)


def voice_levels(wav_path):
    with wave.open(str(wav_path), "rb") as stream:
        if (stream.getnchannels(),stream.getsampwidth(),stream.getframerate())!=(1,2,48000):
            raise ValueError("The lip animation requires a mono 48 kHz WAV.")
        values = array("h",stream.readframes(stream.getnframes()))
    if len(values)%1600:
        raise ValueError("The voice take does not fill an exact number of picture frames.")
    return [math.sqrt(sum(v*v for v in values[a:a+1600])/1600)/32768
            for a in range(0,len(values),1600)]


def resync_mouths(source, lines):
    changed = {}
    resting = {"L02": 0, "L03": 4, "L04": 7, "L05": 8, "L06": 0, "L08": 8,
               "L09": 4, "L10": 4, "L11": 6, "L12": 8, "L13": 4, "L14": 8, "L15": 7}
    by_actor = {}
    for row in lines:
        if not row["vo"]:
            by_actor.setdefault(row["speaker"], []).append(row)
    for speaker, takes in by_actor.items():
        tree = bpy.data.materials[f"{speaker}_Mouth"].node_tree
        node = tree.nodes["Idx"].outputs[0]
        curve, = A.fcurves(tree)
        states = [round(curve.evaluate(f)) for f in range(source.frame_end+1)]
        changed[speaker] = set()
        for row in takes:
            levels = voice_levels(AUDIO/row["file"])
            loud = sorted(v for v in levels if v>.027)
            if len(levels)!=row["source_end"]-row["source_start"] or len(loud)<4:
                raise ValueError(f"Invalid mouth cue track for {row['id']}.")
            threshold = max(.058,loud[int(.60*(len(loud)-1))])
            prev = 0
            for i,level in enumerate(levels):
                frame = row["source_start"]+i
                result = 2 if level>=threshold else (1 if level>=.021 else resting[row["id"]])
                if result==prev==2 and i%4==0:
                    result = 1
                if states[frame]!=result:
                    changed[speaker].add(frame)
                states[frame]=prev=result
        curve.keyframe_points.clear()
        last = None
        for frame,result in enumerate(states[1:],1):
            if result!=last:
                node.default_value = result
                node.keyframe_insert("default_value",frame=frame)
                last = result
        for key in curve.keyframe_points:
            key.interpolation = "CONSTANT"
        curve.update()
    return changed


def replace_sound_and_captions(edit, source, plan):
    from edit_ep18 import add_captions

    for scene in (edit,source):
        editor=scene.sequence_editor
        for strip in list(editor.strips):
            if strip.type in ("TEXT","SOUND"):
                editor.strips.remove(strip)
    previous = edit.sequence_editor.strips
    bed = previous.new_sound("Game night soundtrack and effects", str(WORK/"EP18-bed.wav"),
                             channel=2, frame_start=1)
    bed.frame_final_end = plan["end"]
    bed.sound.pack()
    for scene in (edit,source):
        editor = scene.sequence_editor
        for row in plan["lines"]:
            f0 = row["f0"] if scene==edit else row["source_start"]
            f1 = f0+row["f1"]-row["f0"]
            wav = editor.strips.new_sound(f"{row['id']} {row['speaker']}",str(AUDIO/row["file"]),
                                          channel=3,frame_start=f0)
            wav.frame_final_end = f1
            wav.volume = plan["dialogue_gain"]
            wav.sound.pack()
            if (wav.frame_final_start,wav.frame_final_end)!=(f0,f1) or not wav.sound.packed_file:
                raise ValueError(f"The revised dialogue is out of sync for {row['id']}.")
    add_captions(edit.sequence_editor,plan)
    for item, cue in zip((s for s in previous if s.type=="TEXT"),plan["captions"]):
        item.location = (.50,1.-cue.get("y",1190)/1920)
    for sound in list(bpy.data.sounds):
        if sound.users==0:
            bpy.data.sounds.remove(sound)


def in_picture(scene, camera, points):
    visible = [p for v in points if (p:=world_to_camera_view(scene,camera,v)).z>.03]
    if not visible:
        return False
    return (max(p.x for p in visible)>-.018 and min(p.x for p in visible)<1.018
            and max(p.y for p in visible)>-.018 and min(p.y for p in visible)<1.018)


def head_bounds(head, extent, low, high):
    return [head.matrix_world@Vector((x,y,z)) for x in (-extent,extent)
            for y in (-extent,extent) for z in (low,high)]


def retake_plan(scene, plan, picture, mouths, head, beats):
    flagged, source_frames = [], []
    camera_map = {s["camera"]:bpy.data.objects[s["camera"]] for s in picture}
    head_views = {k:bpy.data.objects[f"{k}_Head"] for k in mouths}
    visibility = json.loads(scene["visibility"])["Caldie"]
    game_frames = set()
    for name in ("wayne_ko","mir_ko","michael_ko","first_hit","second_hit"):
        game_frames.update(range(beats[name],beats[name]+8))
    for take in picture:
        for f in range(take["source_start"],take["source_end"]):
            scene.frame_set(f)
            cam=camera_map[take["camera"]]
            hair = any(first<=f<last for first,last in visibility)
            hair = hair and in_picture(scene,cam,head_bounds(head,.355,-.17,.45))
            voice = any(f in frames and in_picture(scene,cam,head_bounds(head_views[who],.206,.06,.28))
                        for who,frames in mouths.items())
            fire = f<192 or beats["ignite"]-1<=f<=beats["calm"]
            steam = beats["steam"]<=f<beats["ignite"]
            # The camera is in front of the screen. Rear surfaces of the
            # television hide any graphic even if its position projects.
            board = ((f in game_frames or f>=beats["walkoff"]) and cam.matrix_world.translation.y>TV[1]
                     and in_picture(scene,cam,[Vector((TV[0]+x,TV[1],TV[2]+z))
                        for x in (-1.58,1.58) for z in (-.81,.81)]))
            if hair or voice or fire or steam or board:
                flagged.append(f)
            source_frames.append(f)
    if len(source_frames)!=plan["end"]-1 or len(set(source_frames))!=len(source_frames):
        raise ValueError("The pacing scene strips do not map one-to-one to the picture.")
    return flagged, source_frames


def build():
    if digest(INPUT)!=read(PACING/"editable.json")["sha256"]:
        raise ValueError("The earlier pacing project differs from its verified revision.")
    source, edit = bpy.data.scenes[SOURCE_NAME], bpy.data.scenes[EDIT_NAME]
    bpy.context.window.scene = source
    plan = read(WORK/"edit-plan.json")
    beats = json.loads(source["beats"])
    head = rebuild_hair(source,beats)
    repair_effects(head,beats)
    mouths = resync_mouths(source,plan["lines"])
    replace_sound_and_captions(edit,source,plan)
    picture = read(PACING/"editable.json")["picture_strips"]
    flags, all_frames = retake_plan(source,plan,picture,mouths,head,beats)
    source.frame_set(1)
    bpy.context.window.scene=edit
    edit.frame_set(1)
    edit["edit_plan_sha256"]=digest(WORK/"edit-plan.json")
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0
    OUT.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))
    write(WORK/"picture-plan.json",{
        "source_project":digest(INPUT),"blend":digest(BLEND),"pacing_picture_map":all_frames,
        "retakes":flags,"voice_plan_sha256":edit["edit_plan_sha256"],
        "mouths":{actor:len(changed) for actor,changed in mouths.items()},
        "cuts":len(picture),"captions":len(plan["captions"]),
    })


def render_frames(frames):
    source = bpy.data.scenes[SOURCE_NAME]
    bpy.context.window.scene = source
    batch_scenery(source)
    source.render.use_sequencer = False
    source.render.resolution_percentage = 78
    source.render.image_settings.file_format = "JPEG"
    source.render.image_settings.quality = 97
    source.eevee.taa_render_samples = 4
    source.render.use_file_extension = True
    source.render.use_overwrite = False
    cache = WORK/"retakes"
    cache.mkdir(exist_ok=True)
    source.render.filepath = str(cache/"f")
    missing = [f for f in frames if not valid_frame(cache/f"f{f:04d}.jpg")]
    spans = []
    for f in missing:
        if not spans or f-spans[-1][-1]>3:
            spans.append([f])
        else:
            spans[-1].append(f)
    for span in spans:
        for f in span:
            (cache/f"f{f:04d}.jpg").unlink(missing_ok=True)
        source.frame_start, source.frame_end, source.frame_step=span[0],span[-1],1
        bpy.ops.render.render(animation=True)
    if any(not valid_frame(cache/f"f{f:04d}.jpg") for f in frames):
        raise RuntimeError("One or more hair, voice, or effects frames did not render.")


def render_covers():
    source = bpy.data.scenes[SOURCE_NAME]
    bpy.context.window.scene = source
    source.render.use_sequencer=False
    source.render.resolution_percentage=100
    source.render.image_settings.file_format="PNG"
    source.eevee.taa_render_samples=10
    destination=OUT/"cover"
    destination.mkdir(exist_ok=True)

    def still(path):
        source.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
    cover(source,destination,still)


def verify(manifest):
    from check_ep18 import check_motion

    edit, source = bpy.data.scenes[EDIT_NAME], bpy.data.scenes[SOURCE_NAME]
    plan = read(WORK/"edit-plan.json")
    active = edit.sequence_editor.strips
    video = sorted((s for s in active if s.type=="SCENE"),key=lambda s:s.frame_final_start)
    talking = sorted((s for s in active if s.type=="SOUND" and s.channel==3),key=lambda s:s.frame_final_start)
    captions = sorted((s for s in active if s.type=="TEXT"),key=lambda s:s.frame_final_start)
    frames = []
    if (bpy.context.scene!=edit or edit.frame_end!=plan["end"]-1
        or len(video)!=manifest["cuts"] or len(talking)!=15 or len(captions)!=len(plan["captions"])):
        raise ValueError("The reopened Blender edit has the wrong timeline.")
    previous = 1
    for strip in video:
        a,z = strip.frame_final_start,strip.frame_final_end
        if a != previous or strip.scene != source or strip.volume != 0:
            raise ValueError("A picture strip overlaps or contains source audio.")
        first = source.frame_start+round(strip.frame_offset_start)
        frames.extend(range(first,first+z-a))
        previous = z
    if frames != manifest["pacing_picture_map"]:
        raise ValueError("The packed cut and render disagree about source frames.")
    for strip, line in zip(talking,plan["lines"]):
        if ((strip.frame_final_start,strip.frame_final_end)!=(line["f0"],line["f1"])
            or not strip.sound.packed_file or strip.sound.packed_file.size!=(AUDIO/line["file"]).stat().st_size):
            raise ValueError(f"Missing or mismatched dialogue in {line['id']}.")
    for strip,cue in zip(captions,plan["captions"]):
        if ((strip.frame_final_start,strip.frame_final_end)!=(cue["f0"],cue["f1"])
            or strip.text!=" ".join(cue["words"]).upper() or not strip.font.packed_file):
            raise ValueError(f"Caption differs from the edit at frame {cue['f0']}.")
    if any(not s.sound.packed_file for s in active if s.type=="SOUND"):
        raise ValueError("The revised sound bed is missing from the project.")
    if bpy.data.objects.get("Braided hair cap") or bpy.data.objects.get("Rewind picture overlay"):
        raise ValueError("An outdated hair or graphics object is still in the cut.")
    if sum(obj.name.startswith("Caldie woven plait ") for obj in bpy.data.objects)!=11:
        raise ValueError("Some of Caldie's new braids are missing.")
    if any(obj.name.startswith(("Rising illustrated steam puff","Arcade KO starburst")) for obj in bpy.data.objects):
        raise ValueError("An outdated steam or game graphic remains.")

    bpy.context.window.scene = source
    beats = json.loads(source["beats"])
    source.frame_set(beats["final_game"])
    if not bpy.data.objects["Guest fighter body"].hide_render:
        raise ValueError("The challenger should have fallen out of the arena before CALDIE WINS.")
    records = {s["camera"]:s for s in json.loads(source["shots"])}
    camera_changes = sorted((mark.frame,mark.camera.name) for mark in source.timeline_markers if mark.camera)
    shots = [dict(records[cam], f0=start, f1=stop) for ((start,cam),(stop,_)) in
             zip(camera_changes, camera_changes[1:]+[(source.frame_end+1,None)])]
    errors = []

    def require(condition, reason):
        if not condition:
            errors.append(reason)

    audit = check_motion(source,shots,json.loads(source["visibility"]), json.loads(source["prop_roots"]),
                         json.loads(source["contacts"]),require)
    audit.update(passed=not errors, errors=errors, blend=manifest["blend"],
                 editFrames=edit.frame_end, sourceFrames=source.frame_end,
                 voiceLines=len(talking), captionGroups=len(captions), CaldieBraids=11)
    write(WORK/"editable-check.json",audit)
    if errors:
        raise RuntimeError("\n".join(errors[:15]))


def main():
    mode, *args = sys.argv[sys.argv.index("--")+1:]
    if mode=="build":
        build()
        return
    plan = read(WORK/"picture-plan.json")
    if digest(Path(bpy.data.filepath))!=plan["blend"]:
        raise ValueError("The render must use the verified polished scene.")
    if mode=="preview":
        render_frames([47,659,903,1191,1518,2363,2688,2735,3364,3558,3586,3632,3793,3834])
        render_covers()
        write(WORK/"preview-status.json",{"blend":plan["blend"],"passed":True})
    elif mode=="render":
        batch=int(args[0])
        frames=plan["retakes"][batch*125:(batch+1)*125]
        render_frames(frames)
    elif mode=="verify":
        verify(plan)
    else:
        raise ValueError(f"Unknown task {mode}")


if __name__=="__main__":
    try:
        main()
    except Exception:
        (WORK/"blender-error.log").write_text(traceback.format_exc(),encoding="utf-8")
        raise
