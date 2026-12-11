"""Shot checker: for every logged camera shot (Cam["shots"]), at its start / middle / end, checks that the subject's face
is (1) inside the 9:16 frame with headroom, (2) not blocked (ray from the camera to the face hits the subject first),
(3) facing the camera (unless the shot is marked ots), (4) not too close. Writes renders/shots_report.txt.
   run-blender.ps1 -Blend epNN.blend -Script check_shots.py"""
import sys, os, json, math, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
out = open(os.path.join(HERE, "renders", "shots_report.txt"), "w")
try:
    import bpy
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    cam = sc.camera
    shots = json.loads(cam.get("shots", "[]"))
    bad = 0
    for i, s in enumerate(shots):
        who = s.get("subject")
        if not who:
            continue
        probs = []
        for f in (s["f0"] + 1, (s["f0"] + s["f1"]) // 2, max(s["f0"] + 1, s["f1"] - 2)):
            sc.frame_set(f)
            dg = bpy.context.evaluated_depsgraph_get()
            head = bpy.data.objects[f"{who}_Head"]
            hm = head.matrix_world
            face = hm @ Vector((0, -0.19, 0.2))           # front of the face, ~eye height
            fwd = (hm.to_quaternion() @ Vector((0, -1, 0))).normalized()
            cpos = cam.matrix_world.translation
            v = world_to_camera_view(sc, cam, face)
            if not (0.08 < v.x < 0.92 and 0.12 < v.y < 0.93 and v.z > 0):
                probs.append(f"f{f} face off-frame ({v.x:.2f},{v.y:.2f})")
            d = face - cpos
            if d.length < 0.55:
                probs.append(f"f{f} camera too close ({d.length:.2f} m)")
            hit, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, cpos, d.normalized(), distance=d.length - 0.02)
            if hit:
                owner = ob.get("actor") if ob else None
                if owner != who:
                    probs.append(f"f{f} blocked by {ob.name if ob else '?'}")
            facing = math.degrees(fwd.angle(-d.normalized()))
            if not s.get("ots") and facing > 75:
                probs.append(f"f{f} subject faces away ({facing:.0f} deg)")
        status = "OK " if not probs else "BAD"
        bad += bool(probs)
        out.write(f"{status} shot {i:02d} f{s['f0']}-{s['f1']} {who}: {'; '.join(probs)}\n")
    out.write(f"\n{bad} shot(s) need fixing\n")
except Exception:
    out.write(traceback.format_exc())
out.close()
