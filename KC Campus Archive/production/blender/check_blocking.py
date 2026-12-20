"""Prints, per frame: each actor's root position/yaw/visibility and the camera position + what it looks at."""
import sys, os, math, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
log = open(os.path.join(HERE, "renders", "blocking.log"), "w")
try:
    import bpy
    from mathutils import Vector
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    frames = [int(x) for x in args[0].split(",")]
    sc = bpy.context.scene
    cam = sc.camera
    for f in frames:
        sc.frame_set(f)
        fwd = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        p = cam.matrix_world.translation
        log.write(f"--- {f}  cam ({p.x:.2f},{p.y:.2f},{p.z:.2f}) dir ({fwd.x:.2f},{fwd.y:.2f},{fwd.z:.2f}) lens {cam.data.lens:.0f}\n")
        for n in ("KC", "Mir", "Michael", "Wayne", "Toby"):
            r = bpy.data.objects[f"{n}_Root"]
            w = r.matrix_world.translation
            yaw = math.degrees(r.matrix_world.to_euler().z)
            rel = w + Vector((0, 0, 1.2)) - p
            dist = rel.length
            ang = math.degrees(rel.angle(fwd)) if dist > 0 else 0
            log.write(f"  {n:8s} ({w.x:6.2f},{w.y:5.2f},{w.z:5.2f}) yaw {yaw:6.0f} hidden {r.hide_render}  dist {dist:4.1f} off-axis {ang:4.0f}\n")
    log.write("ok\n")
except Exception:
    log.write(traceback.format_exc())
log.close()
