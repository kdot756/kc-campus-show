import sys, os, traceback, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "renders")
log = open(os.path.join(OUT, "set_preview.log"), "w")
try:
    import bpy
    from mathutils import Vector
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    from kc import rig, sets
    sc = bpy.context.scene
    sets.world_and_render(sc)
    sc.render.resolution_percentage = 50
    room = sets.build_room()
    hall = sets.build_hall()
    cast = {n: rig.build(n) for n in ("KC", "Mir", "Michael", "Wayne", "Toby")}

    def place(a, x, y, face_deg, z=0):
        a["Root"].location = (x, y, z); a["Root"].rotation_euler.z = math.radians(face_deg)
    # room: KC sitting in the chair facing the TV (+Y), Mir standing by his loft
    kc = cast["KC"]; place(kc, 0, 0.42, 180, z=-0.13)
    kc["LegR"].rotation_euler.x = kc["LegL"].rotation_euler.x = math.radians(-88)
    kc["ArmR"].rotation_euler.x = kc["ArmL"].rotation_euler.x = math.radians(-55)
    mir = cast["Mir"]; place(mir, 1.0, -0.6, 135)
    mir["ArmL"].rotation_euler.x = math.radians(-70)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam

    def look(pos, tgt, lens):
        cam.location = pos; cam.data.lens = lens
        d = Vector(tgt) - Vector(pos); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    shots = [("prev_room_wide", (0.3, -2.3, 1.7), (0.0, 1.0, 1.0), 20),
             ("prev_room_kc", (0.15, 1.9, 1.15), (0.0, 0.4, 1.05), 28)]
    # hall: Michael + Toby at door 214, KC + Mir arriving, Wayne far back
    place(cast["Michael"], 39.1, 0.5, 20); place(cast["Toby"], 40.35, 0.75, -10)
    place(kc, 41.4, -0.35, 30); kc["LegR"].rotation_euler.x = kc["LegL"].rotation_euler.x = 0
    kc["ArmR"].rotation_euler.x = kc["ArmL"].rotation_euler.x = 0
    place(mir, 40.6, -0.5, 10); place(cast["Wayne"], 46.0, -0.2, -90)
    shots += [("prev_hall_wide", (40.2, -1.25, 1.6), (40.0, 1.2, 1.2), 18),
              ("prev_hall_long", (33.2, 0.0, 1.55), (44.0, 0.0, 1.1), 26)]
    for name, pos, tgt, lens in shots:
        look(pos, tgt, lens)
        sc.render.filepath = os.path.join(OUT, name + ".png")
        bpy.ops.render.render(write_still=True)
    log.write("ok\n")
except Exception:
    log.write(traceback.format_exc())
log.close()
