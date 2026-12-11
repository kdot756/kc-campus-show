"""Render cover angles, shot-review stills, or a resumable production frame range."""

import json
import sys
import time
import traceback
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parents[1]
SC = bpy.context.scene
EP = SC.get("episode_id", "EP06")
REVISION = SC.get("episode_revision", 1)
LOGS = HERE / "renders" / EP
if EP == "EP17" and REVISION == 2:
    LOGS = LOGS / "Revised"
TITLES = {"EP06": "The Mandatory Hall Meeting", "EP07": "The 60-Second Room Check",
          "EP08": "The Cursed Dorm Group Chat", "EP09": "The Off-Campus Energy Drink",
          "EP10": "The Confidence Chip", "EP11": "Rizz Bootcamp", "EP12": "The Snow Day",
          "EP13": "The Sub-Level Laundry Portal", "EP14": "The 3 AM Dining Hall Cook-Off", "EP15": "The 900Hz Rizz Chip",
          "EP16": "The Ultrasonic Home Run Bat", "EP17": "The Shadow League Controller", "EP18": "No Yelling on Game Night",
          "EP19": "She's Going, Gang (Part 1)", "EP20": "She's Going, Gang (Part 2)", "EP21": "The Midterm All-Nighter"}
CAST = ("KC","Mir","Michael","Wayne","Dean","GhostDave","GhostAndre","GhostTina")


def still(path):
    SC.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def review(args, source=False):
    folder = LOGS/("source-review" if source else "review")
    folder.mkdir(exist_ok=True)
    SC.render.resolution_percentage = 67 if source else 29 if EP in ("EP10","EP11","EP12","EP13","EP14","EP15","EP16","EP17","EP18") else 34
    SC.render.image_settings.file_format = "JPEG"
    SC.render.image_settings.quality = 88
    SC.eevee.taa_render_samples = 6 if source else 3 if EP in ("EP12","EP13","EP14","EP15","EP16","EP17","EP18") else 2 if EP in ("EP10","EP11") else 5
    if EP == "EP15":
        from kc.render_ep15 import batch_scenery
        batch_scenery(SC)
    if EP in ("EP16","EP17"):
        from kc import render_ep16, render_ep17
        (render_ep17 if EP=="EP17" else render_ep16).batch_scenery(SC)
    if EP == "EP18":
        from kc.render_ep18 import batch_scenery
        batch_scenery(SC)
    if EP == "EP21":
        from kc.render_ep21 import batch_scenery
        batch_scenery(SC)
        SC.eevee.taa_render_samples = 3
    if args:
        frames = [int(f) for arg in args for f in arg.split(",")]
    elif EP in ("EP10","EP11"):
        frames = [(cut["f0"] * 2 + cut["f1"]) // 3 for cut in json.loads(SC.camera["shots"])]
    else:
        frames = json.loads(SC["review_frames"])
    for f in frames:
        SC.frame_set(f)
        still(folder/f"f{f:04d}.jpg")


def cover():
    folder = ROOT/"Videos"/EP/"cover"
    folder.mkdir(parents=True,exist_ok=True)
    frame = SC.timeline_markers["Freeze"].frame - 1 if EP == "EP09" else SC["cover_frame"]
    SC.frame_set(frame)
    SC.render.resolution_percentage = 100
    SC.render.image_settings.file_format = "PNG"
    SC.eevee.taa_render_samples = 24
    cam = SC.camera
    cam.animation_data_clear()
    cam.data.animation_data_clear()
    if EP == "EP07":
        cover_ep07(folder,cam)
        return
    if EP == "EP08":
        cover_ep08(folder, cam)
        return
    if EP == "EP09":
        cover_ep09(folder, cam)
        return
    if EP == "EP10":
        from kc.render_ep10 import cover
        cover(SC, folder, still)
        return
    if EP == "EP11":
        from kc.render_ep11 import cover
        cover(SC, folder, still)
        return
    if EP == "EP12":
        from kc.render_ep12 import cover
        cover(SC, folder, still)
        return
    if EP == "EP13":
        from kc.render_ep13 import cover
        cover(SC, folder, still)
        return
    if EP in ("EP16","EP17"):
        from kc import render_ep16, render_ep17
        (render_ep17 if EP=="EP17" else render_ep16).cover(SC,folder,still)
        return
    if EP == "EP15":
        from kc.render_ep15 import cover
        cover(SC, folder, still)
        return
    if EP == "EP18":
        from kc.render_ep18 import cover
        cover(SC,folder,still)
        return
    if EP == "EP14":
        from kc.render_ep14 import cover
        cover(SC, folder, still)
        return
    if EP in ("EP19", "EP20"):
        from kc.render_ep19 import cover
        if EP == "EP20":
            from kc.render_ep20 import cover
        cover(SC, folder, still)
        return
    if EP == "EP21":
        from kc.render_ep21 import cover
        cover(SC,folder,still)
        return
    for name in CAST:
        root = bpy.data.objects[f"{name}_Root"]
        for ob in (root,*root.children_recursive):
            if ob.get("actor") == name:
                transforms = [ob.location.copy(), ob.rotation_euler.copy(), ob.scale.copy()]
                ob.animation_data_clear()
                ob.location,ob.rotation_euler,ob.scale = transforms
                ob.hide_render = ob.hide_viewport = name not in ("KC","GhostDave")
    for ob in SC.objects:
        if ob.name.startswith("Floor Meeting Chair") and not ob.name.startswith("Floor Meeting Chair 3.1"):
            ob.animation_data_clear()
            ob.hide_render = True
    for name in ("Attendance Clipboard","Michael Code Book","Confiscated Megaphone","Sign-In Pen"):
        root = bpy.data.objects[name]
        for ob in (root,*root.children_recursive):
            ob.animation_data_clear()
            ob.hide_render = True
    kc = bpy.data.objects["KC_Root"]
    kc.location, kc.rotation_euler = (1.52,1.98,0),(0,0,-.25)
    bpy.data.objects["KC_Head"].rotation_euler = (-.16,.13,-.15)
    bpy.data.objects["KC_Torso"].rotation_euler = (-.11,.06,.04)
    bpy.data.objects["KC_ArmL"].rotation_euler = (-.37,-.27,0)
    bpy.data.objects["KC_ArmR"].rotation_euler = (-.28,.11,0)
    ghost = bpy.data.objects["GhostDave_Root"]
    ghost.location,ghost.rotation_euler = (.54,2.17,-.016),(0,0,.16)
    bpy.data.objects["GhostDave_Head"].rotation_euler = (-.11,-.14,-.12)
    bpy.data.objects["GhostDave_ArmL"].rotation_euler = (-2.25,.30,0)
    cyan = bpy.data.objects["Ghost Bounce"]
    cyan.animation_data_clear()
    cyan.data.animation_data_clear()
    cyan.location,cyan.data.energy = (.30,1.59,1.39),71
    for lamp in ("Meeting Warm Key","LoungeFill","LoungeLight0","LoungeLight1","LoungeLight2","LoungeLight3"):
        bpy.data.objects[lamp].data.energy *= .57
    bpy.data.objects["Meeting Cool Fill"].data.energy *= 1.32
    for name,mood in (("KC_Eyes",5),("KC_Mouth",5),("GhostDave_Eyes",0),("GhostDave_Mouth",3)):
        nodes = bpy.data.materials[name].node_tree
        nodes.animation_data_clear()
        nodes.nodes["Idx"].outputs[0].default_value = mood
    for letter,pos,look,lens in (
        ("A",(1.06,.27,1.48),(1.04,2.06,.99),20.0),
        ("B",(.56,.28,1.60),(.58,2.17,1.13),25.5),
    ):
        kc.hide_render = letter == "B"
        for ob in kc.children_recursive:
            ob.hide_render = letter == "B"
        cam.location = pos
        cam.rotation_euler = (Vector(look)-cam.location).to_track_quat("-Z","Y").to_euler()
        cam.data.lens = lens
        still(folder/f"raw-{letter}.png")


def cover_ep07(folder, cam):
    dr=bpy.data.objects["Drake_Root"]
    for part in dr.children_recursive:
        if part.get("actor")=="Drake":
            part.animation_data_clear()
            part.hide_render=part.hide_viewport=False
    dr.animation_data_clear()
    dr.location=(-.03,.51,0)
    dr.scale=(1.035,)*3
    bpy.data.objects["Drake_Head"].animation_data_clear()
    bpy.data.objects["Drake_Head"].rotation_euler=(.025,-.10,.03)
    bpy.data.objects["Drake Jaw Pivot"].animation_data_clear()
    bpy.data.objects["Drake Jaw Pivot"].rotation_euler.x=.35
    for side in ("L","R"):
        eye=bpy.data.objects[f"Drake Eye Pivot {side}"]
        eye.animation_data_clear()
        eye.scale=(1,1,1)
    glow=bpy.data.objects["Drake Ember Bounce"]
    glow.data.animation_data_clear()
    glow.location=(-.52,-.31,1.05)
    glow.data.energy=47
    bpy.data.objects["RoomKey"].data.energy *= .76
    for letter,pos,look,lens in (
        ("A",(.11,-2.06,1.65),(-.055,.29,1.12),26),
        ("B",(-1.37,-2.53,1.46),(-.04,.32,1.16),30),
    ):
        dr.rotation_euler.z = -.061 if letter=="A" else -.235
        cam.location = pos
        cam.rotation_euler = (Vector(look)-cam.location).to_track_quat("-Z","Y").to_euler()
        cam.data.lens = lens
        still(folder/f"raw-{letter}.png")


def cover_ep08(folder, cam):
    """Pose KC and Dean for the floating red prediction on the cover."""
    for name in ("KC", "Dean"):
        root = bpy.data.objects[name + "_Root"]
        for obj in (root, *root.children_recursive):
            if obj != root and obj.get("actor") != name:
                continue
            transform = obj.location.copy(), obj.rotation_euler.copy(), obj.scale.copy()
            obj.animation_data_clear()
            obj.location, obj.rotation_euler, obj.scale = transform
            obj.hide_render = obj.hide_viewport = False
    for obj in SC.objects:
        if obj.name.startswith(("KC Tag", "FIRED AT 0")):
            obj.animation_data_clear()
            obj.hide_render = True
    kc = bpy.data.objects["KC_Root"]
    dean = bpy.data.objects["Dean_Root"]
    kc.location, kc.rotation_euler = (-.59, -4.39, 0), (0, 0, .16)
    dean.location, dean.rotation_euler = (.84, -3.74, 0), (0, 0, -.075)
    poses = {
        "KC_Head": (-.35, .10, .08), "KC_Torso": (-.13, .02, .08),
        "KC_ArmL": (-.35, -.03, .06), "KC_ArmR": (-.49, .27, 0),
        "Dean_Head": (.09, -.07, -.03), "Dean_Torso": (.07, .01, -.08),
        "Dean_ArmL": (-.25, -.09, 0), "Dean_ArmR": (-1.48, .02, -.065),
    }
    for name, rotation in poses.items():
        bpy.data.objects[name].rotation_euler = rotation
    for name, mood in (("KC_Eyes", 5), ("KC_Mouth", 5), ("Dean_Eyes", 4), ("Dean_Mouth", 4)):
        nodes = bpy.data.materials[name].node_tree
        nodes.animation_data_clear()
        nodes.nodes["Idx"].outputs[0].default_value = mood
    bpy.data.objects["HallPool"].data.energy *= .91
    bpy.data.objects["HallWest"].data.energy *= .63
    for name, pos, energy, color in (
        ("Cover Red Practical", (-.28, -4.69, 2.22), 49, (1, .11, .13)),
        ("Cover Cool Rim", (.32, -3.44, 2.04), 59, (.23, .43, 1)),
        ("Cover Face Fill", (-.75, -4.86, 1.53), 37, (1, .92, .78)),
    ):
        lamp = bpy.data.lights.new(name, "POINT")
        lamp.energy, lamp.color, lamp.shadow_soft_size = energy, color, .42
        lamp.use_shadow = False
        obj = bpy.data.objects.new(name, lamp)
        SC.collection.objects.link(obj)
        obj.location = pos
    for letter, pos, look, lens in (
        ("A", (-.25, -6.04, 1.57), (.02, -3.96, 1.57), 19.0),
        ("B", (-.63, -5.99, 1.43), (-.13, -4.02, 1.58), 20.5),
    ):
        cam.location = pos
        cam.rotation_euler = (Vector(look) - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        still(folder / f"raw-{letter}.png")


def cover_ep09(folder, cam):
    """Stage Mir at the front of the cold-open tornado for the two cover angles."""
    cast = {
        "Mir": ((.17, -1.74, .069), -17, 3, 8),
        "KC": ((-1.35, -.07, 0), 23, 5, 5),
        "Michael": ((1.74, 1.0, 0), -28, 5, 5),
        "Dean": ((1.35, -.54, 0), -23, 2, 4),
    }
    for who, (position, yaw, eyes, mouth) in cast.items():
        root = bpy.data.objects[who + "_Root"]
        for obj in (root, *root.children_recursive):
            if obj != root and obj.get("actor") != who and not obj.name.startswith(
                ("Mir glowing pupil", "Mir cyan speed", "Cyan streak", "Tie wind", "Dean windblown")
            ):
                continue
            obj.animation_data_clear()
            obj.hide_render = obj.hide_viewport = False
        root.location, root.rotation_euler = position, (0, 0, yaw * 3.14159 / 180)
        for kind, index in (("Eyes", eyes), ("Mouth", mouth)):
            data = bpy.data.materials[f"{who}_{kind}"].node_tree
            data.animation_data_clear()
            data.nodes["Idx"].outputs[0].default_value = index
    positions = {
        "Mir_Torso": (.19, -.07, .04), "Mir_Head": (-.15, .08, .22),
        "Mir_LegR": (-.69, .11, -.07), "Mir_LegL": (.44, -.06, 0),
        "Mir_ArmR": (-.87, .29, -.13), "Mir_ArmL": (.34, -.24, -.12),
        "KC_Torso": (-.11, .05, -.12), "KC_Head": (-.14, -0.13, .03), "KC_ArmR": (-.70, .55, -.19),
        "Michael_ArmL": (-.91, -.48, .12), "Michael_Head": (-.17, .19, -.21),
        "Dean_ArmR": (-1.07, .34, -.19), "Dean_Head": (.03, -.09, -.16),
    }
    for name, rotation in positions.items():
        bpy.data.objects[name].rotation_euler = rotation
    funnel = bpy.data.objects["Study note tornado"]
    funnel.animation_data_clear()
    funnel.location, funnel.rotation_euler = (.36, 1.75, .04), (0, 0, -.8)
    for name, position, energy, color in (
        ("Cover lime rim", (.83, -1.48, 1.76), 70, (.40, 1.0, .10)),
        ("Cover cyan kick", (-.64, -1.20, 1.13), 51, (.12, .79, 1.0)),
        ("Cover warm key", (.11, -3.18, 1.75), 40, (1, .88, .67)),
    ):
        light = bpy.data.lights.new(name, "POINT")
        light.energy, light.color, light.shadow_soft_size = energy, color, .54
        light.use_shadow = False
        obj = bpy.data.objects.new(name, light)
        SC.collection.objects.link(obj)
        obj.location = position
    for letter, pos, look, lens in (
        ("A", (.08, -4.51, 1.76), (.19, -.42, 1.15), 29),
        ("B", (-.58, -4.22, 1.62), (.23, -.76, 1.20), 31),
    ):
        cam.location = pos
        cam.rotation_euler = (Vector(look) - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        still(folder / f"raw-{letter}.png")


def intact(path):
    if not path.is_file() or path.stat().st_size < 1000:
        return False
    with path.open("rb") as file:
        file.seek(-2,2)
        return file.read(2) == b"\xff\xd9"


def frames(args, log):
    first,last = map(int,args[:2])
    if args[2:] not in ([],["retake"]):
        raise ValueError("Frame options must be a first frame, last frame and optional retake.")
    if EP == "EP09" and REVISION == 2:
        output = HERE / "frames_ep09_revised"
    elif EP == "EP17" and REVISION == 2:
        output = HERE/"frames_ep17_revised"
    else:
        output = LOGS/"retake" if args[2:] else HERE/f"frames_{EP.lower()}"
    output.mkdir(parents=True,exist_ok=True)
    while first <= last and intact(output/f"f{first:04d}.jpg"):
        first += 1
    if first > last:
        return
    for f in range(first,last+1):
        path = output/f"f{f:04d}.jpg"
        if path.is_file() and not intact(path):
            path.unlink()
    SC.frame_start, SC.frame_end = first,last
    SC.render.resolution_percentage = 100 if EP in ("EP19", "EP20", "EP21") else 78 if EP in ("EP12","EP13","EP14","EP15","EP16","EP17","EP18") else 67
    SC.render.image_settings.file_format = "JPEG"
    SC.render.image_settings.quality = {"EP07": 94, "EP08": 96, "EP09": 96, "EP10": 96, "EP11": 96,
                                        "EP12": 97, "EP13": 97, "EP14": 97, "EP15": 97, "EP16": 97, "EP17": 97, "EP18": 97, "EP19": 97, "EP20": 97, "EP21": 97}.get(EP, 91)
    SC.eevee.taa_render_samples = 5 if EP in ("EP08", "EP09", "EP10", "EP11") else 6
    if EP == "EP10":
        from kc.render_ep10 import batch_scenery
        batch_scenery(SC)
    if EP == "EP11":
        from kc.render_ep11 import batch_scenery
        batch_scenery(SC)
    if EP == "EP12":
        from kc.render_ep12 import batch_scenery
        SC.eevee.taa_render_samples = 4
        batch_scenery(SC)
    if EP == "EP13":
        from kc.render_ep13 import batch_scenery
        SC.eevee.taa_render_samples = 4
        batch_scenery(SC)
    if EP == "EP14":
        from kc.render_ep14 import batch_scenery
        SC.eevee.taa_render_samples = 4
        batch_scenery(SC)
    if EP == "EP15":
        from kc.render_ep15 import batch_scenery
        SC.eevee.taa_render_samples = 4
        batch_scenery(SC)
    if EP in ("EP16","EP17"):
        from kc import render_ep16, render_ep17
        SC.eevee.taa_render_samples = 4
        (render_ep17 if EP=="EP17" else render_ep16).batch_scenery(SC)
    if EP == "EP09" and REVISION == 2:
        from kc.render_ep09 import batch_scenery
        # Bookmarks and the editable source retain the separate backdrop assets.
        batch_scenery(SC)
    if EP == "EP18":
        from kc.render_ep18 import batch_scenery
        SC.eevee.taa_render_samples = 4
        batch_scenery(SC)
    if EP in ("EP19", "EP20"):
        # Kendal: top-notch quality. Full 1080x1920 source frames, no upscaling.
        SC.eevee.taa_render_samples = 16
    if EP == "EP21":
        from kc.render_ep21 import batch_scenery
        batch_scenery(SC)
        SC.eevee.taa_render_samples = 16
    SC.render.filepath = str(output/"f")
    SC.render.use_file_extension = True
    SC.render.use_overwrite = False
    now = time.monotonic()
    log.write(f"Rendering {first}â€“{last}\n")
    bpy.ops.render.render(animation=True)
    if any(not intact(output/f"f{f:04d}.jpg") for f in range(first,last+1)):
        raise RuntimeError(f"At least one JPEG is incomplete in {first}â€“{last}.")
    log.write(f"Verified {first}â€“{last} in {time.monotonic()-now:.1f}s\n")


def package():
    seq = SC.sequence_editor_create()
    strips = seq.strips if hasattr(seq,"strips") else seq.sequences
    audio = ROOT/"Audio"/EP/f"{EP}-mix.wav"
    sound = strips.new_sound(name=f"{EP} dialogue, music and effects",filepath=str(audio),channel=1,frame_start=1)
    sound.sound.pack()
    if sound.sound.packed_file is None:
        raise RuntimeError(f"{EP} mix could not be packed.")
    SC.render.use_sequencer = False
    SC.sync_mode = "AUDIO_SYNC"
    if EP in ("EP08", "EP09", "EP10", "EP11"):
        SC.render.resolution_percentage = 100
        SC.render.image_settings.file_format = "PNG"
        SC.eevee.taa_render_samples = 24
    SC.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
    bpy.context.preferences.filepaths.save_version=0
    output = LOGS / "revised-output" if EP == "EP09" and REVISION == 2 else ROOT / "Videos" / EP
    output.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output / (TITLES[EP] + ".blend")))


args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ["review"]
mode = args[0]
LOGS.mkdir(parents=True,exist_ok=True)
with (LOGS/f"{mode}.log").open("a",encoding="utf-8",buffering=1) as log:
    try:
        if mode == "review":
            review(args[1:])
        elif mode == "source-review":
            review(args[1:],source=True)
        elif mode == "cover":
            cover()
        elif mode == "frames":
            frames(args[1:],log)
        elif mode == "motion" and EP == "EP09" and REVISION == 2:
            from kc.render_ep09 import preview
            preview(SC, LOGS / "motion-review", log, intact)
        elif mode == "motion" and EP == "EP10":
            from kc.render_ep10 import preview
            preview(SC, LOGS / "motion-review", log, intact)
        elif mode == "motion" and EP == "EP11":
            from kc.render_ep11 import preview
            preview(SC, LOGS / "motion-review", log, intact)
        elif mode == "motion" and EP == "EP15":
            from kc.render_ep15 import motion
            motion(SC,LOGS/"motion-review",log,intact)
        elif mode == "motion" and EP == "EP16":
            from kc.render_ep16 import motion
            motion(SC, LOGS / "motion-review", log, intact)
        elif mode == "motion" and EP == "EP17":
            from kc.render_ep17 import motion
            motion(SC, LOGS / "motion-review", log, intact)
        elif mode == "motion" and EP == "EP14":
            from kc.render_ep14 import motion
            motion(SC, LOGS / "motion-review", log, intact)
        elif mode == "motion" and EP == "EP18":
            from kc.render_ep18 import motion
            motion(SC, LOGS / "motion-review", log, intact)
        elif mode == "final-motion" and EP == "EP18":
            from kc.render_ep18 import final_motion
            final_motion(SC, LOGS / "final-motion", log, intact)
        elif mode == "motion-recheck" and EP == "EP18":
            from kc.render_ep18 import finish_camera_recheck
            finish_camera_recheck(SC, LOGS / "motion-review", log, intact)
        elif mode == "package":
            package()
        else:
            raise ValueError(f"Unknown render operation {mode}")
        log.write(f"OK {mode}\n")
    except Exception:
        log.write(traceback.format_exc())
        raise
