import sys, os, traceback, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "renders")
os.makedirs(OUT, exist_ok=True)
log = open(os.path.join(OUT, "lineup_ep03.log"), "w")
try:
    import bpy
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    from kc import rig
    from kc.util import box, mat, coll
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.view_settings.view_transform = 'Standard'
    w = sc.world or bpy.data.worlds.new("W"); sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.45, 0.65, 0.95, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    env = coll("Env")
    box("Floor", env, (12, 8, 0.1), (0, 0, -0.05), mat("Floor", (0.6, 0.6, 0.62)), bevel=0)
    names = ["KC", "Mir", "Michael", "Wayne", "Dean", "Terry"]
    exprs = [(0, 0), (2, 3), (6, 7), (0, 2), (4, 4), (0, 0)]
    for i, n in enumerate(names):
        a = rig.build(n)
        a["Root"].location = ((i - 2.5) * 1.2, 0, 0)
        a["Head"].rotation_euler.z = math.radians(-10 + i * 5)
        a.set_eyes(1, exprs[i][0]); a.set_mouth(1, exprs[i][1])
        if n == "Mir":
            a["ArmL"].rotation_euler = (math.radians(-40), math.radians(-20), 0)
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN'))
    sun.data.energy = 4.0; sun.data.angle = math.radians(8); sun.rotation_euler = (math.radians(45), math.radians(-15), math.radians(-25))
    env.objects.link(sun)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.lens = 40
    cam.location = (0, -8.2, 1.5); cam.rotation_euler = (math.radians(87), 0, 0)
    env.objects.link(cam); sc.camera = cam
    sc.frame_set(1)
    sc.render.filepath = os.path.join(OUT, "lineup_ep03.png")
    bpy.ops.render.render(write_still=True)
    cam.location = (0.0, -1.8, 1.3); cam.rotation_euler = (math.radians(84), 0, 0); cam.data.lens = 55
    sc.render.filepath = os.path.join(OUT, "lineup_ep03_close.png")
    bpy.ops.render.render(write_still=True)
    cam.rotation_euler = (math.radians(87), 0, 0)
    cam.location = (-1.15, -2.6, 1.35); cam.data.lens = 50
    sc.render.filepath = os.path.join(OUT, "lineup_ep03_faces.png")
    bpy.ops.render.render(write_still=True)
    log.write("ok\n")
except Exception:
    log.write(traceback.format_exc())
log.close()
