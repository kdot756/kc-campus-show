"""Build and save The Confidence Chip against its final voice and cue track."""

import json
import sys
import traceback
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
LOG = HERE / "renders" / "EP10"
sys.path.insert(0, str(HERE))

from kc import anim as A, blocking_ep10 as T, effects_ep10 as V, motion_ep09 as M
from kc import props_ep09, props_ep10, rig, sets, sets_ep08, sets_ep10
from kc.rig import srgb
from kc.util import coll

B, END, J, H = T.B, T.END, T.J, T.H
line = T.line


def cameras(scene, cast):
    cam = bpy.data.objects.new("Episode Camera", bpy.data.cameras.new("Portrait lenses"))
    scene.collection.objects.link(cam)
    scene.camera, cam.data.clip_end = cam, 128
    director = M.Camera(cam)

    def shot(first, last, position, target, lens, subject=None, to=None, aim=None):
        director.shot(first, last, position, target, lens, subject=subject, pos1=to, tgt1=aim)

    def inside(first, last, position, target, lens, subject=None, to=None, aim=None):
        def local(v):
            return (v[0] + J, *v[1:]) if v is not None else None
        shot(first, last, local(position), local(target), lens, subject, local(to), local(aim))

    def street_follow(first, last, who, offset, aim_offset, lens, face=None):
        def tracking(f):
            point = T.sample(scene, cast[who]["Root"], f).translation
            return point + Vector(offset), point + Vector(aim_offset)
        director.shot(first, last, (0, 0, 0), (0, 1, 0), lens, subject=face, tracking=tracking)

    shot(1, 30, (11.17, -5.11, 1.94), (7.80, -1.68, 1.60), 26.1,
         to=(11.33, -5.04, 1.97), aim=(8.25, -1.65, 1.57))
    shot(30, B["freeze"], (17.02, -5.29, 2.87), (10.98, -.21, 1.61), 17.9,
         to=(16.87, -4.82, 2.66), aim=(11.98, .10, 1.61))
    shot(B["freeze"], B["rewind"], (16.87, -4.82, 2.66), (11.98, .10, 1.61), 17.9)
    shot(B["rewind"], B["cafe"], (16.87, -4.82, 2.66), (11.98, .10, 1.61), 17.9,
         to=(16.97, -5.68, 2.86), aim=(10.45, -.28, 1.61))
    inside(B["cafe"], line(2, .67), (4.41, 3.73, 2.48), (-.12, 6.13, 1.17), 21.2,
           to=(4.24, 3.82, 2.39), aim=(-.32, 6.07, 1.16))
    inside(line(2, .67), line(3), (-2.47, 6.38, 1.75), (-3.07, 5.03, 1.04), 22.8, "Mir",
           to=(-2.57, 6.33, 1.68))
    inside(line(3), line(4), (-.67, 4.96, 1.81), (-1.65, 6.10, 1.21), 21.4, "Michael",
           to=(-.64, 4.99, 1.77))
    tray_close = B["tray"] - 19
    inside(line(4), tray_close, (1.55, 4.15, 1.95), (2.08, 6.29, 1.24), 21.6,
           to=(1.98, 4.38, 2.09), aim=(2.05, 7.58, 1.38))
    inside(tray_close, line(5), (2.80, 6.39, 1.89), (.76, 8.11, 1.28), 23.0,
           to=(2.73, 6.42, 1.86), aim=(.67, 8.05, 1.27))
    inside(line(5), line(6), (1.75, 4.48, 1.94), (-.27, 5.90, 1.24), 25.4, "KC",
           to=(1.62, 4.43, 1.91))
    inside(line(6), B["java_open"] - 4, (1.84, 3.86, 1.99), (-.49, 5.71, 1.10), 23.1,
           to=(1.43, 3.78, 1.95), aim=(-.67, 5.66, 1.11))
    def terry_exit(frame):
        point = T.sample(scene, cast["Terry"]["Root"], frame).translation
        return (J + 1.53, 5.68, 1.91), point + Vector((-.12, -.21, 1.18))

    director.shot(B["java_open"] - 4, line(7), (0, 0, 0), (0, 1, 0), 22.4, tracking=terry_exit)
    inside(line(7), line(7, .62), (.96, 4.79, 1.94), (-1.95, 5.27, 1.03), 23.5,
           to=(.75, 4.57, 1.87), aim=(-2.62, 5.05, 1.04))
    inside(line(7, .62), line(8), (-1.65, 6.73, 1.78), (-2.81, 4.67, 1.02), 22.8)
    inside(line(8), line(9), (-1.62, 6.35, 1.66), (-3.04, 4.85, 1.17), 28.5, "Mir",
           to=(-1.70, 6.20, 1.59), aim=(-2.99, 4.85, 1.14))
    inside(line(9), line(10), (-3.81, 4.03, 1.78), (-1.58, 4.30, 1.27), 23.6, "Michael",
           to=(-3.73, 4.05, 1.73))
    inside(line(10), line(11), (-1.89, 6.30, 1.62), (-3.01, 4.88, 1.12), 24.6, "Mir",
           to=(-1.97, 6.27, 1.62))
    inside(line(11), line(12), (-3.49, 6.79, 1.71), (-1.80, 5.85, 1.23), 25.2, "KC",
           to=(-3.37, 6.82, 1.69))
    inside(line(12), B["take_stand"] + 28, (-2.12, 6.44, 1.86), (-3.03, 4.83, .90), 21.5,
           to=(-2.02, 6.51, 1.83), aim=(-2.65, 4.83, 1.00))
    inside(B["take_stand"] + 28, line(13), (2.55, 6.67, 2.03), (-1.74, 4.91, 1.02), 21.8,
           to=(3.45, 6.92, 1.89), aim=(.97, 6.00, 1.17))
    inside(line(13), line(14), (2.57, 7.51, 1.82), (.93, 6.31, 1.34), 26.4, "Mir",
           to=(2.49, 7.47, 1.76))
    inside(line(14), line(15), (2.71, 6.10, 1.91), (.84, 8.37, 1.36), 26.0, "Maya",
           to=(2.63, 6.15, 1.86))
    inside(line(15), B["shockwave"] - 5, (2.57, 7.45, 1.70), (.95, 6.31, 1.35), 28.8, "Mir",
           to=(2.45, 7.35, 1.67))
    side_exit = B["shockwave"] + 20
    inside(B["shockwave"] - 5, side_exit, (3.36, 4.17, 2.26), (.47, 6.07, 1.19), 20.0,
           to=(3.77, 3.95, 2.34), aim=(-.22, 5.52, 1.19))
    inside(side_exit, B["street"], (2.65, 6.54, 1.99), (3.78, 8.16, 1.12), 21.1,
           to=(2.95, 6.64, 1.97), aim=(5.31, 7.93, 1.15))
    shot(B["street"], B["dash"], (J - 6.28, -5.93, 3.11), (J - 1.43, 2.10, 1.75), 22.2,
         to=(J - 6.19, -5.67, 2.87), aim=(J - 1.11, 1.74, 1.60))
    street_follow(B["dash"], line(16, .60), "KC", (5.12, -4.50, 2.60), (-.43, .56, 1.38), 22.0)
    street_follow(line(16, .60), line(17), "Michael", (1.34, -5.90, 2.52), (-1.64, -.70, 1.38), 21.2)
    street_follow(line(17), B["wayne"], "Mir", (2.92, -1.94, 1.72), (-.50, -.18, 1.18), 23.6, "Mir")
    shot(B["wayne"], line(19), (4.03, .77, 1.81), (6.17, 2.48, 1.25), 23.4,
         to=(3.86, .80, 1.75), aim=(5.99, 2.45, 1.20))
    shot(line(19), line(19, .61), (3.83, 1.05, 1.78), (1.56, .59, 1.18), 24.4, "KC",
         to=(3.63, .94, 1.72))
    shot(line(19, .61), line(20), (1.25, 3.06, 2.37), (2.60, -.56, 1.68), 21.6,
         to=(.99, 3.01, 2.28), aim=(2.52, -.54, 1.53))
    shot(line(20), line(20, .68), (4.39, .38, 1.83), (5.98, 2.48, 1.26), 25.7, "Wayne",
         to=(4.56, .30, 1.79))
    street_follow(line(20, .68), B["mrm"], "KC", (3.25, -5.14, 2.50), (1.06, .75, 1.67), 20.0)
    shot(B["mrm"], line(21, .57), (17.81, .46, 2.08), (15.13, 4.66, 1.49), 25.3, "MrM",
         to=(17.23, .74, 2.02), aim=(15.13, 3.63, 1.47))
    shot(line(21, .57), line(22, .53), (16.70, 1.17, 2.07), (15.12, 3.65, 1.44), 26.0, "MrM",
         to=(16.61, 1.02, 2.04))
    shot(line(22, .53), line(23), (18.33, .26, 2.28), (15.98, 3.19, 1.37), 21.7,
         to=(18.59, .36, 2.16), aim=(17.16, 3.60, 1.40))
    shot(line(23), line(23, .57), (11.97, .52, 2.12), (10.19, 2.36, 1.04), 22.1,
         to=(12.14, .56, 2.03), aim=(10.59, 2.99, 1.17))
    shot(line(23, .57), line(24), (13.51, .67, 1.98), (11.15, 3.31, 1.12), 24.4,
         to=(13.37, .60, 1.90))
    shot(line(24), B["stream"] - 5, (15.15, -.57, 1.74), (13.78, 1.55, 1.16), 27.0,
         to=(15.03, -.30, 1.78), aim=(14.27, 2.01, 1.26))
    shot(B["stream"] - 5, B["collapse"], (14.38, -.62, 1.66), (14.63, 2.04, 1.38), 29.2,
         to=(14.27, -.46, 1.61), aim=(14.72, 2.02, 1.36))
    shot(B["collapse"], B["quiet"], (15.69, 1.19, 1.75), (12.61, -2.28, 1.43), 25.2,
         to=(15.32, 1.07, 1.49), aim=(12.84, -1.72, .48))
    shot(B["quiet"], B["dean"], (13.39, -.89, 1.83), (14.77, 2.04, 1.26), 24.7,
         to=(13.63, -.96, 1.80))
    shot(B["dean"], line(26, .68), (16.29, -.41, 2.29), (14.52, 3.76, 1.54), 22.1, "Dean",
         to=(16.13, -.64, 2.24))
    shot(line(26, .68), B["dean_out"], (17.42, -.52, 2.37), (15.70, 3.43, 1.48), 21.6,
         to=(18.19, -.45, 2.27), aim=(17.04, 3.49, 1.43))
    shot(B["dean_out"], line(28), (13.57, -.91, 1.81), (16.11, 1.12, 1.22), 25.0, "Maya",
         to=(13.49, -.81, 1.76), aim=(16.21, 1.12, 1.21))
    shot(line(28), line(29), (16.34, .10, 1.74), (14.13, 2.06, 1.22), 26.4, "KC",
         to=(16.22, .12, 1.71))
    shot(line(29), B["recoil"] + 1, (16.45, -.24, 1.75), (15.33, 2.04, 1.29), 26.8, "Mir",
         to=(16.31, -.18, 1.74))
    shot(B["recoil"] + 1, B["button"] + 10, (15.97, -.99, 2.03), (15.25, 2.80, 1.34), 24.0,
         to=(16.06, -.59, 2.08), aim=(15.09, 4.24, 1.57))
    shot(B["button"] + 10, END + 1, (14.26, -4.01, 2.36), (14.29, 1.75, 1.32), 22.3,
         to=(14.33, -3.82, 2.38), aim=(14.31, 1.70, 1.33))


def expressions(cast):
    actors = {who: actor for who, actor in cast.items() if who != "Golem"}
    track = A.Faces(actors, END)
    speakers = {3: "Michael", 4: "Maya", 5: "KC", 6: "Terry", 7: "Michael",
                8: "Mir", 9: "Michael", 10: "Mir", 11: "KC", 13: "Mir", 14: "Maya",
                15: "Mir", 17: "Mir", 18: "Wayne", 19: "KC", 20: "Wayne", 21: "MrM",
                22: "MrM", 23: "Michael", 24: "KC", 26: "Dean", 27: "Maya", 28: "KC", 29: "Mir"}
    for n, who in speakers.items():
        row = T.LINES[n]
        track.lipsync(who, str(T.AUD / row["file"]), row["start"], 1.1)
    for who, a, b, eyes, mouth in (
        ("KC", 1, B["cafe"], 6, 5), ("Mir", 1, B["cafe"], 5, 8),
        ("Mir", B["cafe"], line(8), 3, 8), ("Mir", line(8), line(11), 7, 7),
        ("KC", B["cafe"], line(5), 7, 7), ("Terry", B["cafe"], line(7), 7, 7),
        ("Maya", B["cafe"], line(5), 7, 7), ("Michael", line(3), line(7), 7, 7),
        ("Michael", line(9), line(10), 2, 4), ("Mir", line(12), line(14), 7, 7),
        ("Maya", line(13, .51), line(15), 6, 7), ("Mir", line(15), line(21), 5, 8),
        ("KC", B["shockwave"], line(20), 6, 5), ("Michael", B["shockwave"], line(25), 5, 5),
        ("Wayne", B["wayne"], B["wayne_out"], 7, 7),
        ("Mir", B["windup"], B["quiet"], 5, 5), ("Dean", B["dean"], B["dean_out"], 2, 4),
        ("Mir", line(29), B["button"] + 10, 5, 8),
    ):
        track.expr(who, a, b, eyes, mouth)
    for who in ("KC", "Michael", "Maya"):
        track.expr(who, B["button"] + 11, END, 7, 7)
        for i in range(B["button"] + 13, END, 15):
            track.expr(who, i, i + 7, 1, 5)
    track.finalize(seed=2710)


def sky(scene):
    nodes, links = scene.world.node_tree.nodes, scene.world.node_tree.links
    coordinates = nodes.new("ShaderNodeTexCoord")
    axis = nodes.new("ShaderNodeSeparateXYZ")
    direction = nodes.new("ShaderNodeMath")
    direction.operation = "MULTIPLY"
    direction.inputs[1].default_value = -2.90
    links.new(coordinates.outputs["Normal"], axis.inputs[0])
    links.new(axis.outputs["Z"], direction.inputs[0])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = .005
    ramp.color_ramp.elements[0].color = (*srgb("FFC088"), 1)
    ramp.color_ramp.elements[1].position = .80
    ramp.color_ramp.elements[1].color = (*srgb("302969"), 1)
    for position, tone in ((.11, "EC9C96"), (.29, "A265A3"), (.53, "585290")):
        ramp.color_ramp.elements.new(position).color = (*srgb(tone), 1)
    links.new(direction.outputs[0], ramp.inputs["Fac"])
    background = nodes["Background"]
    links.new(ramp.outputs["Color"], background.inputs["Color"])
    background.inputs["Strength"].default_value = .84


def main():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    scene = bpy.context.scene
    sets.world_and_render(scene)
    scene["episode_id"] = "EP10"
    scene.frame_start, scene.frame_end = 1, END
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 96
    scene.render.resolution_percentage = 67
    scene.render.dither_intensity = 0
    scene.render.threads_mode, scene.render.threads = "FIXED", 5
    scene.eevee.use_raytracing = False
    scene.eevee.use_fast_gi = False
    scene.eevee.taa_render_samples = 5
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = .33
    sky(scene)
    inside, outside, entrance, dorm, _ = sets_ep10.build()
    rig.CAST["Mir"] = {**rig.CAST["Mir"], "hair": "locs"}
    cast = {who: rig.build(who) for who in (*T.TRIO, "Terry", "Wayne", "MrM", "Dean")}
    cast["Maya"] = props_ep09.maya()
    cast["Golem"], cores, stone_materials = props_ep10.golem()
    for loc in cast["Mir"]["Head"].children:
        if loc.name.startswith("Mir_Loc") and "Bun" not in loc.name:
            loc.scale.z = .72
            loc.location.z += .041
    for actor in cast.values():
        A.pose(actor, 1)
    T.café(scene, cast, entrance)
    T.run_to_campus(cast)
    gone = T.dorm(scene, cast, dorm)
    windows = {
        "KC": ((1, END + 1),), "Mir": ((1, gone),), "Michael": ((B["cafe"], END + 1),),
        "Terry": ((B["cafe"], B["terry_out"]),), "Maya": ((B["cafe"], T.GIRL_OUT), (T.LATE_MAYA, END + 1)),
        "Wayne": ((B["wayne"], B["wayne_out"]),), "MrM": ((B["mrm"], B["mrm_out"]),),
        "Dean": ((B["dean"], B["dean_out"]),), "Golem": ((1, B["cafe"]), (V.SPAWN_FULL, B["collapse"])),
    }
    for who, interval in windows.items():
        T.show(cast[who]["Root"], *interval)
    cafe_vis = (B["cafe"], B["street"] + 100)
    for obj in inside.objects:
        if obj.parent is None:
            T.show(obj, cafe_vis)
    scene["set_windows"] = json.dumps({"cafe": [cafe_vis], "street": [(1, END + 1)]})
    V.stage(scene, cast, coll("Episode 10 story props and effects"), cores, stone_materials, gone)
    expressions(cast)
    cameras(scene, cast)
    sets_ep08.smooth_materials()
    for name, frame in B.items():
        scene.timeline_markers.new(name.replace("_", " ").title(), frame=frame)
    scene["cover_frame"] = B["freeze"] - 1
    scene.frame_set(1)
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "ep10.blend"))


LOG.mkdir(parents=True, exist_ok=True)
try:
    main()
    (LOG / "build.log").write_text(f"OK, {END} frames\n", encoding="utf-8")
except Exception:
    (LOG / "build.log").write_text(traceback.format_exc(), encoding="utf-8")
    raise
