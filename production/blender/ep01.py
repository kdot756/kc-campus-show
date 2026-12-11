"""KC Campus Show EP01 "The Master Key": builds sets + cast, animates every shot on the voice timeline
(Audio/EP01/timeline.json) and saves production/blender/ep01.blend. Render with render_frames.py."""
import sys, os, json, math, random, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
EP = os.path.normpath(os.path.join(HERE, "..", ".."))
AUD = os.path.join(EP, "Audio", "EP01")
log = open(os.path.join(HERE, "renders", "ep01_build.log"), "w")

try:
    import bpy
    from mathutils import Vector
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    from kc import rig, sets, props as P, anim as A
    from kc.util import box, sphere, empty, mat, emit_mat, coll, fabric, plane
    from kc.anim import t2f as T, pose, pose_to, place, walk, glide, hide, key, turn, face_toward as yaw_to

    tl = json.load(open(os.path.join(AUD, "timeline.json")))
    LINE = {l["id"]: l for l in tl["lines"]}
    END = T(tl["duration"])
    sc = bpy.context.scene
    sets.world_and_render(sc)
    sc.frame_start, sc.frame_end = 1, END
    room = sets.build_room()
    hall = sets.build_hall()
    names = ("KC", "Mir", "Michael", "Wayne", "Toby")
    C = {n: rig.build(n) for n in names}
    KC, MIR, MIK, WAY, TOB = (C[n] for n in names)
    fx = coll("FX")
    S = lambda lid: T(LINE[lid]["start"])
    E = lambda lid: T(LINE[lid]["end"])
    faces = A.Faces(C, END)
    # lip flap on every on-screen (non-VO) line
    for l in tl["lines"]:
        who = l["file"].split("_")[1].replace(".wav", "")
        if "_VO" not in l["file"]:
            faces.lipsync(who, os.path.join(AUD, l["file"]), l["start"])

    # ---------------------------------------------------------------- props on characters
    phone = P.smartphone(fx, "MirPhone", MIR.hand("L"), (0, -0.07, 0.02), (math.radians(-90), 0, 0))
    pad = P.controller(fx, "KCPad", KC["Torso"], (0, -0.47, 0.29))
    pad_table = P.controller(fx, "KCPadSeat", None, (0.05, 0.42, 0.49))
    note = P.notepad(fx, "MikNote", MIK.hand("R"), (0, -0.07, 0.03))
    note.rotation_euler = (math.radians(-90), 0, 0)
    fz = bpy.data.materials["Toby_Fuzz"]
    floor_slip = box("FloorSlipper", fx, (0.22, 0.42, 0.08), (39.95, 1.08, 0.04), fz, None, bevel=0.035, rot=(0, 0, 0.5))
    hand_slip = box("HandSlipper", fx, (0.22, 0.42, 0.08), (0, -0.05, -0.02), fz, MIR.hand("R"), bevel=0.035, rot=(math.radians(-90), 0, 0))
    paused = plane("TVPaused", fx, 1.06, 0.6, (0, 2.3 - 0.0115, 0.97), P.img_mat("TVPausedMat", "tv_paused.png", emission=2.2))
    portal2 = plane("Portal2", fx, 0.86, 2.0, (36.8, 1.32, 1.05), P.portal_material())
    duty = bpy.data.objects["DutyPhone"]
    slab214 = bpy.data.objects["Door214_Hinge"]
    portal = hall["portal"]
    void_light = bpy.data.objects["VoidGlow"]
    stair_hinge = bpy.data.objects["StairDoor_Hinge"]

    # ---------------------------------------------------------------- portal phase + visibility
    mp = bpy.data.materials["PortalSwirl"]
    A.value_key(mp, "Phase", 1, 0.0, 'LINEAR'); A.value_key(mp, "Phase", END, -END / 9.0, 'LINEAR')
    ZAP = T(28.25)
    OPEN0, OPEN1 = T(28.4), T(28.8)
    # cold open: portal already open, door slab gone, slipper on floor
    for ob, h in ((portal, False), (slab214, True), (floor_slip, False), (hand_slip, True), (paused, True), (portal2, True),
                  (note, True), (pad_table, True), (pad, False)):
        hide(ob, 1, h)
    A.light_key(void_light, 1, 160, 'CONSTANT')
    for ob, h in ((portal, True), (slab214, False), (floor_slip, True)):
        hide(ob, T(4.42), h)
    A.light_key(void_light, T(4.42), 0, 'CONSTANT')
    for b in hall["bash_broken"]:
        hide(b, 1, True)

    # =============================================================== COLD OPEN (frames 1 .. 4.42 s)
    CO = T(4.42)
    place(KC, 1, 41.3, -0.5, 180); pose(KC, 1, "lean_back")
    place(MIR, 1, 40.7, 0.3, yaw_to(40.7, 0.3, 39.95, 1.08)); pose(MIR, 1, "lean_back", keep=())
    place(MIK, 1, 38.45, 0.1, 150); pose(MIK, 1, "lean_back")
    place(TOB, 1, 41.35, 2.6, 0); hide(TOB["Root"], 1, True)
    place(WAY, 1, 47.4, 0.0, 90); hide(WAY["Root"], 1, True)
    for who, e, m in (("KC", 5, 5), ("Mir", 5, 5), ("Michael", 5, 6)):
        faces.expr(who, 1, CO, e, m)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.clip_start = 0.05
    Cam = A.Camera(cam)
    Cam.shot(1, CO, (39.5, -0.35, 0.45), (40.0, 1.42, 1.0), 20, (39.65, 0.0, 0.55), (40.0, 1.42, 1.08), 24)

    # =============================================================== ROOM (4.42 .. 22.45 s)
    R0 = CO
    place(KC, R0, 0.0, 0.42, 180, z=-0.1); pose(KC, R0, "sit", ArmR=(-58, -10, 0), ArmL=(-58, 10, 0), Torso=(8, 0, 0))
    place(MIR, R0, 1.05, -0.35, yaw_to(1.05, -0.35, 0, 0.42)); pose(MIR, R0, "phone_L")
    faces.expr("KC", R0, S("L03") - 1, 6, 7)        # locked in on the boss fight
    faces.expr("Mir", R0, S("L04") - 1, 0, 8 if False else 0)
    # S2a wide room
    Cam.shot(R0, T(7.85), (1.55, -2.2, 1.75), (0.0, 1.2, 0.95), 18, (1.2, -1.6, 1.6), (0.0, 1.2, 0.95), 19)
    # duty phone buzz (insert)
    BZ = T(7.9)
    Cam.shot(BZ, T(9.45), (-0.95, 0.45, 0.95), (-0.75, 0.74, 0.52), 32, (-0.92, 0.5, 0.9), (-0.75, 0.74, 0.52), 36)
    dm = bpy.data.materials["DutyScreen"]
    emit = dm.node_tree.nodes["Emission"]
    emit.inputs["Strength"].default_value = 0.2; emit.inputs["Strength"].keyframe_insert("default_value", frame=BZ - 1)
    emit.inputs["Strength"].default_value = 2.5; emit.inputs["Strength"].keyframe_insert("default_value", frame=BZ)
    for f in range(BZ, T(9.5), 2):
        key(duty, "rotation_euler", f, (0, 0, math.radians(7 if (f // 2) % 2 else -7)), 'LINEAR')
        key(duty, "location", f, (-0.75 + (0.006 if (f // 2) % 2 else -0.006), 0.72, 0.5), 'LINEAR')
    key(duty, "rotation_euler", T(9.55), (0, 0, 0), 'CONSTANT'); key(duty, "location", T(9.55), (-0.75, 0.72, 0.5), 'CONSTANT')
    # S2c KC annoyed face (from the TV side), then L03
    faces.expr("KC", T(9.45), S("L03") - 1, 6, 7)
    Cam.shot(T(9.45), S("L03"), (0.12, 1.95, 1.18), (0.0, 0.42, 1.12), 30, (0.12, 1.85, 1.16), (0.0, 0.42, 1.12), 33)
    faces.expr("KC", S("L03"), E("L03") + 6, 4, 7)
    Cam.shot(S("L03"), S("L04"), (0.45, 1.95, 1.5), (0.0, 0.4, 1.08), 24, (0.35, 1.8, 1.45), (0.0, 0.4, 1.1), 27)
    pose_to(KC, S("L03") + 40, "sit", 6, ArmR=(-62, -10, 0), ArmL=(-50, 10, 0), Torso=(12, 0, 0))
    pose_to(KC, S("L03") + 70, "sit", 6, ArmR=(-55, -10, 0), ArmL=(-60, 10, 0), Torso=(10, 0, 0))
    # L04 Mir: phone spin, then heads for the door
    faces.expr("Mir", S("L04"), E("L04"), 2, 8)
    Cam.shot(S("L04"), S("L05"), (1.0, 0.95, 1.45), (1.05, -0.35, 1.15), 22, (1.0, 0.9, 1.45), (1.2, -1.6, 1.05), 22)
    pose_to(MIR, S("L04") + 8, "phone_L_up", 6)
    sp0 = S("L04") + 18
    key(phone, "rotation_euler", sp0, (math.radians(-90), 0, 0), 'LINEAR')
    key(phone, "rotation_euler", sp0 + 14, (math.radians(-90), math.radians(360), 0), 'CONSTANT')
    pose_to(MIR, S("L04") + 70, "gesture_R", 6, ArmL=(-88, 18, 0))
    walk(MIR, T(18.2), T(20.6), (1.05, -0.35), (1.3, -2.95), end_pose="phone_L")
    # L05 KC VO: pause, get up, follow
    hide(paused, T(20.3), False)
    faces.expr("KC", S("L05"), T(22.45), 0, 7)
    Cam.shot(S("L05"), T(22.45), (-1.25, 2.1, 1.85), (0.5, -1.0, 0.95), 18, (-1.15, 1.95, 1.8), (0.9, -1.6, 0.95), 18)
    hide(pad, T(20.5), True); hide(pad_table, T(20.5), False)
    pose_to(KC, T(20.5), "sit", 5, ArmR=(-40, -10, 0), ArmL=(-75, 10, 0))
    glide(KC, T(20.6), T(20.95), (0.62, 0.35), yaw1=180, z1=0.0)
    pose_to(KC, T(20.95), "neutral", 8)
    walk(KC, T(21.0), T(22.4), (0.62, 0.35), (1.3, -2.95))

    # =============================================================== HALL (22.45 s ..)
    H0 = T(22.45)
    place(MIK, H0, 38.7, 0.2, yaw_to(38.7, 0.2, 40.35, -0.15)); pose(MIK, H0, "neutral")
    hide(TOB["Root"], H0, False)
    place(TOB, H0, 39.55, 0.8, 180); pose(TOB, H0, "neutral")
    faces.expr("Toby", H0, S("L09") - 2, 3, 6)          # locked out, sad
    place(KC, H0, 45.4, -0.6, 90); place(MIR, H0, 44.8, -0.25, 90)
    walk(MIR, H0 + 1, T(24.6), (44.8, -0.25), (40.35, -0.15), end_pose="neutral")
    walk(KC, H0 + 6, T(25.0), (45.4, -0.6), (41.3, -0.5))
    turn(KC, T(25.0), T(25.3), yaw_to(45.4, -0.6, 41.3, -0.5), yaw_to(41.3, -0.5, 38.7, 0.2))
    turn(MIR, T(24.6), T(24.9), yaw_to(44.8, -0.25, 40.35, -0.15), yaw_to(40.35, -0.15, 38.7, 0.2))
    turn(TOB, T(23.5), T(23.9), 180, yaw_to(39.55, 0.8, 40.35, -0.15))
    # L06 Michael
    faces.expr("Michael", S("L06"), E("L06"), 6, 7)
    Cam.shot(S("L06"), S("L07"), (39.6, -0.95, 1.42), (38.7, 0.2, 1.15), 21, (39.55, -0.88, 1.4), (38.7, 0.2, 1.17), 23)
    pose_to(MIK, S("L06") + 10, "glasses", 8)
    pose_to(MIK, S("L06") + 30, "neutral", 8)
    pose_to(MIK, S("L06") + 50, "gesture_L", 8)
    pose_to(MIK, E("L06"), "neutral", 8)
    # L07 Mir smirk, then "Back up, Urkel!" -> to the lock
    faces.expr("Mir", S("L07"), T(28.2), 0, 8)
    URK = T(26.6)
    Cam.shot(S("L07"), URK, (39.35, -1.05, 1.42), (40.35, -0.15, 1.15), 21, (39.4, -0.98, 1.42), (40.35, -0.15, 1.17), 23)
    walk(MIR, URK, T(27.25), (40.35, -0.15), (40.62, 0.9), end_pose="phone_L_up")
    turn(MIR, T(27.25), T(27.4), yaw_to(40.35, -0.15, 40.62, 0.9), 180)
    pose_to(MIR, T(27.5), "phone_L_up", 4, ArmL=(-95, 30, 0))
    glide(MIK, URK + 4, T(27.0), (38.45, 0.1), yaw1=yaw_to(38.45, 0.1, 40.45, 0.9))
    pose_to(MIK, T(27.0), "lean_back", 5)
    faces.expr("Michael", URK, T(28.2), 4, 4)
    Cam.shot(URK, T(28.1), (40.3, 0.3, 2.15), (40.38, 1.3, 1.22), 24, (40.3, 0.38, 2.1), (40.38, 1.3, 1.22), 28)
    # ZAP + portal
    Cam.shot(T(28.1), S("L08"), (40.15, -1.28, 1.25), (40.0, 1.2, 1.15), 18)
    Cam.shot(S("L08"), S("L09"), (40.15, -1.28, 1.25), (40.0, 1.2, 1.15), 18, (40.1, -1.0, 1.3), (40.0, 1.2, 1.2), 20)
    Cam.shake(ZAP, T(29.2), 0.05, 3)
    hide(slab214, T(28.45), True); hide(portal, OPEN0, False)
    key(portal, "scale", 1, (1, 1, 1), 'CONSTANT')  # full size in the cold open
    key(portal, "scale", OPEN0, (0.02, 0.02, 0.02), 'BEZIER'); key(portal, "scale", OPEN1, (1, 1, 1), 'CONSTANT')
    A.light_key(void_light, OPEN0, 0, 'BEZIER'); A.light_key(void_light, OPEN1, 220, 'CONSTANT')
    rr = random.Random(9)
    for k in range(16):  # sparks from the lock
        sp = box(f"Spark{k}", fx, (0.025, 0.025, 0.025), (40.375, 1.32, 1.22), emit_mat("Spark", (1, 0.85, 0.3), 20), None, bevel=0)
        hide(sp, 1, True); hide(sp, ZAP, False); hide(sp, ZAP + 12, True)
        v = Vector((rr.uniform(-1, 1), rr.uniform(-1.4, -0.2), rr.uniform(-0.3, 1.2))) * 0.08
        for i in range(0, 13, 2):
            key(sp, "location", ZAP + i, (40.375 + v.x * i, 1.32 + v.y * i, 1.22 + v.z * i - 0.004 * i * i), 'LINEAR')
    flash = sets.point(coll("Light_Hall"), "ZapFlash", (40.375, 1.0, 1.3), 0, (1, 0.8, 0.5), 0.05)
    A.light_key(flash, ZAP - 1, 0, 'LINEAR'); A.light_key(flash, ZAP + 1, 900, 'LINEAR'); A.light_key(flash, ZAP + 10, 0, 'CONSTANT')
    glide(MIR, T(28.3), T(28.65), (40.7, 0.3), yaw1=yaw_to(40.7, 0.3, 40.0, 1.4))
    turn(KC, T(28.4), T(28.8), yaw_to(41.3, -0.5, 38.7, 0.2), 180)
    turn(MIK, T(28.4), T(28.8), yaw_to(38.45, 0.1, 40.45, 0.9), yaw_to(38.45, 0.1, 40.0, 1.4))
    for who, a in (("KC", KC), ("Mir", MIR), ("Michael", MIK), ("Toby", TOB)):
        pose_to(a, T(28.6), "lean_back", 6)
        faces.expr(who, T(28.3), S("L09") - 1, 5, 5)
    # L09 Toby: happy, walks right into the portal
    faces.expr("Toby", S("L09"), T(33.7), 2, 3)
    turn(TOB, S("L09") - 4, S("L09") + 2, yaw_to(39.55, 0.8, 40.35, -0.15), yaw_to(39.55, 0.8, 40.7, 0.3))
    pose_to(TOB, S("L09") + 2, "neutral", 4)
    Cam.shot(S("L09"), T(33.7), (40.0, -0.9, 1.35), (39.7, 0.95, 1.15), 22, (40.0, -0.85, 1.35), (39.95, 1.2, 1.15), 22)
    walk(TOB, T(32.85), T(33.55), (39.55, 0.8), (40.0, 1.95))
    hide(TOB["SlipperL"], T(33.2), True); hide(floor_slip, T(33.2), False)
    hide(TOB["Root"], T(33.6), True)
    place(TOB, T(33.65), 41.35, 2.05, 0)
    # L10 Mir deadpan at the slipper (low angle from beside the portal, slipper in the foreground)
    faces.expr("Mir", T(33.7), E("L10") + 4, 6, 7)
    Cam.shot(T(33.7), S("L11"), (39.72, 1.18, 0.3), (40.7, 0.3, 1.05), 20, (39.75, 1.15, 0.34), (40.7, 0.3, 1.15), 22)
    pose_to(MIR, T(33.8), "neutral", 6, Head=(18, 0, 0))
    # L11 Michael + notepad
    hide(note, S("L11") + 6, False)
    faces.expr("Michael", S("L11"), E("L11") + 6, 6, 7)
    pose_to(MIK, S("L11") + 8, "notepad", 6)
    turn(MIK, S("L11"), S("L11") + 6, yaw_to(38.45, 0.1, 40.45, 0.9), yaw_to(38.45, 0.1, 40.3, -0.7))
    Cam.shot(S("L11"), S("L12"), (39.45, -0.9, 1.4), (38.45, 0.1, 1.15), 22, (39.4, -0.84, 1.4), (38.45, 0.1, 1.17), 24)
    # L12 KC dread close-up (portal light on his face)
    for who in ("Mir", "Michael"):
        faces.expr(who, S("L12"), E("L13"), 3, 6)
    faces.expr("KC", S("L12"), E("L13"), 3, 6)
    pose_to(KC, S("L12"), "neutral", 8)
    Cam.shot(S("L12"), S("L13"), (41.28, 0.65, 1.32), (41.3, -0.5, 1.27), 38, (41.29, 0.5, 1.3), (41.3, -0.5, 1.28), 50)
    # L13 Wayne pulls up from the stairwell
    WIN = T(43.1)
    A.key(stair_hinge, "rotation_euler", WIN - 2, (0, 0, 0), 'BEZIER'); A.key(stair_hinge, "rotation_euler", WIN + 8, (0, 0, math.radians(-100)), 'CONSTANT')
    hide(WAY["Root"], WIN, False)
    faces.expr("Wayne", WIN, S("L14") - 1, 2, 0)
    walk(WAY, WIN + 2, T(45.95), (47.4, 0.0), (42.4, 0.35), cycle=20, swing=26)
    Cam.shot(S("L13"), S("L14"), (38.9, -0.85, 1.5), (46.0, 0.0, 1.2), 24, (39.1, -0.8, 1.5), (44.5, 0.1, 1.2), 26)
    turn(KC, T(44.0), T(44.4), 180, yaw_to(41.3, -0.5, 42.4, 0.35))
    # L14 Wayne grand lore
    WY = yaw_to(42.4, 0.35, 40.0, 1.4)
    turn(WAY, S("L14") - 6, S("L14") + 4, yaw_to(47.4, 0, 42.4, 0.35), WY)
    faces.expr("Wayne", S("L14"), E("L15"), 2, 0)
    pose_to(WAY, S("L14") + 12, "arms_wide", 8)
    pose_to(WAY, S("L14") + 60, "arms_up", 10)
    pose_to(WAY, S("L14") + 110, "arms_wide", 10)
    for who in ("KC", "Mir", "Michael"):
        faces.expr(who, S("L14"), E("L17a"), 6, 7)
    Cam.shot(S("L14"), S("L15"), (40.85, 0.95, 1.45), (42.4, 0.3, 1.3), 22, (40.95, 0.95, 1.45), (42.4, 0.3, 1.35), 24)
    # L15 lean in, hand to ear
    pose_to(WAY, S("L15") + 10, "lean_in", 10, ArmL=(-155, -48, 0))
    faces.expr("Wayne", S("L15"), E("L15"), 3, 6)
    Cam.shot(S("L15"), S("L16"), (41.15, 1.05, 1.45), (42.3, 0.4, 1.3), 26, (41.2, 1.02, 1.45), (42.3, 0.4, 1.32), 30)
    pose_to(WAY, E("L15") + 6, "neutral", 8)
    # L16 KC: hands up
    faces.expr("KC", S("L16"), E("L16") + 4, 4, 2)
    pose_to(KC, S("L16") + 6, "arms_up", 6)
    pose_to(KC, E("L16") + 8, "neutral", 8)
    Cam.shot(S("L16"), S("L17"), (42.05, 0.42, 1.4), (41.3, -0.5, 1.4), 18, (42.02, 0.38, 1.4), (41.3, -0.5, 1.42), 19)
    # L17 Wayne: "But the history, bro!" pointing at the portal
    faces.expr("Wayne", S("L17"), E("L17"), 3, 2)
    pose_to(WAY, S("L17") + 4, "point_L", 4)
    Cam.shot(S("L17"), S("L17a"), (41.2, 0.95, 1.45), (42.4, 0.35, 1.2), 24)
    # L17a Mir: museum tour
    turn(MIR, S("L17a") - 4, S("L17a") + 2, yaw_to(40.7, 0.3, 40.0, 1.4), yaw_to(40.7, 0.3, 42.4, 0.35))
    faces.expr("Mir", S("L17a"), E("L17a"), 4, 2)
    pose_to(MIR, S("L17a") + 6, "arms_wide", 6)
    pose_to(MIR, E("L17a"), "neutral", 8)
    Cam.shot(S("L17a"), S("L18") - 6, (41.65, -0.2, 1.42), (40.7, 0.3, 1.2), 20, (41.6, -0.15, 1.42), (40.7, 0.3, 1.22), 22)
    pose_to(WAY, S("L17a") + 20, "neutral", 8)
    # L18 KC: "Nah, move!" -> shoulder-bash through the wall
    NAH = S("L18") - 6
    turn(KC, NAH - 4, NAH + 2, yaw_to(41.3, -0.5, 42.4, 0.35), 180)
    faces.expr("KC", NAH, T(61.9), 4, 2)
    Cam.shot(NAH, T(60.85), (41.32, 0.7, 1.32), (41.3, -0.5, 1.28), 36, (41.32, 0.62, 1.32), (41.3, -0.5, 1.28), 40)
    CH0, HIT = T(60.8), T(61.05)
    pose_to(KC, CH0, "charge", 4)
    A.key(KC["Root"], "location", CH0, (41.3, -0.5, 0), 'LINEAR')
    A.key(KC["Root"], "location", HIT, (41.35, 1.15, 0), 'LINEAR')
    A.key(KC["Root"], "location", HIT + 6, (41.35, 1.5, 0), 'BEZIER')
    pose_to(KC, HIT + 6, "reach_in", 4)
    Cam.shot(T(60.85), T(61.9), (40.15, -1.28, 1.2), (41.35, 1.3, 1.1), 19, (40.25, -1.2, 1.2), (41.35, 1.3, 1.1), 20)
    Cam.shake(HIT, HIT + 22, 0.06, 7)
    for o in hall["bash_intact"]:
        hide(o, 1, False); hide(o, HIT, True)
    for o in hall["bash_broken"]:
        hide(o, HIT, False)
    drywall = mat("Drywall", (0.9, 0.88, 0.82), rough=0.95)
    for k in range(22):  # debris
        s_ = rr.uniform(0.04, 0.12)
        db = box(f"Debris{k}", fx, (s_, s_ * 0.6, s_), (41.35, 1.42, 1.0), drywall, None, bevel=0.005)
        hide(db, 1, True); hide(db, HIT, False)
        v = Vector((rr.uniform(-0.8, 0.8), rr.uniform(-1.6, -0.4), rr.uniform(0.0, 1.0))) * 0.06
        p0 = Vector((41.35 + rr.uniform(-0.3, 0.3), 1.42, rr.uniform(0.3, 1.9)))
        for i in range(0, 31, 3):
            z = max(s_ / 2, p0.z + v.z * i - 0.003 * i * i)
            key(db, "location", HIT + i, (p0.x + v.x * i, p0.y + v.y * i, z), 'LINEAR')
            key(db, "rotation_euler", HIT + i, (i * 0.2, i * 0.13, 0), 'LINEAR')
    dustm = mat("Dust", (0.95, 0.93, 0.88), rough=1.0, alpha=0.35)
    for k in range(9):
        du = sphere(f"Dust{k}", fx, 0.12, (41.35 + rr.uniform(-0.5, 0.5), 1.2, rr.uniform(0.3, 1.8)), dustm)
        hide(du, 1, True); hide(du, HIT, False); hide(du, HIT + 70, True)
        key(du, "scale", HIT, (0.3, 0.3, 0.3), 'BEZIER'); key(du, "scale", HIT + 60, (3.2, 3.2, 3.2), 'LINEAR')
    # pull Toby out
    hide(TOB["Root"], HIT + 6, False)
    place(TOB, HIT + 6, 41.35, 2.0, 180)
    pose(TOB, HIT + 6, "floor_sit")
    glide(KC, HIT + 12, T(61.95), (41.95, 0.4), yaw1=180)
    pose_to(KC, T(61.95), "neutral", 6)
    A.key(TOB["Root"], "location", HIT + 13, (41.35, 2.0, 0), 'BEZIER')
    A.key(TOB["Root"], "location", T(61.95), (41.05, 0.75, -0.45), 'CONSTANT')
    A.key(TOB["Root"], "rotation_euler", T(61.95), (0, 0, 0), 'CONSTANT')
    faces.expr("Toby", HIT + 6, END, 6, 6)
    purple = emit_mat("PurpleDust", (0.75, 0.25, 1.0), 6)
    for k in range(18):
        part_ = TOB["Head"] if k % 3 == 0 else TOB["Torso"]
        sd = sphere(f"TobyDust{k}", fx, 0.012, (rr.uniform(-0.3, 0.3), rr.uniform(-0.22, 0.2), rr.uniform(0.05, 0.6)), purple, part_, segs=6)
        hide(sd, 1, True); hide(sd, T(61.95), False)
    # L19 VO: the KC-shaped hole, dust settling; KC dusts off
    faces.expr("KC", T(61.9), S("L21") - 1, 6, 8)
    Cam.shot(T(61.9), S("L20"), (41.3, -1.25, 1.3), (41.3, 1.4, 1.12), 20, (41.3, -1.05, 1.28), (41.3, 1.4, 1.12), 22)
    for i, f in enumerate(range(T(62.4), T(63.6), 8)):
        pose_to(KC, f, "dust_a" if i % 2 == 0 else "dust_b", 3)
    pose_to(KC, T(63.8), "neutral", 6)
    # Mir picks up the slipper during L19
    walk(MIR, T(62.0), T(62.7), (40.7, 0.3), (40.2, 0.78))
    pose_to(MIR, T(63.0), "lean_in", 6, ArmR=(-75, 0, 0))
    hide(floor_slip, T(63.1), True); hide(hand_slip, T(63.1), False)
    pose_to(MIR, T(63.4), "neutral", 6, ArmR=(-35, -10, 0))
    glide(MIR, T(63.4), T(63.9), (40.1, 0.4), yaw1=yaw_to(40.1, 0.4, 41.05, 0.75))
    # L20 Toby dazed on the floor
    faces.expr("Toby", S("L20"), E("L20"), 7, 6)
    Cam.shot(S("L20"), S("L20a"), (41.05, -0.35, 0.8), (41.05, 0.75, 0.62), 24, (41.05, -0.28, 0.79), (41.05, 0.75, 0.62), 27)
    # L20a Mir deadpan with the slipper
    faces.expr("Mir", S("L20a"), E("L20a") + 4, 6, 7)
    pose_to(MIR, S("L20a") + 4, "neutral", 6, ArmR=(-45, -10, 0))
    Cam.shot(S("L20a"), S("L21"), (40.95, 0.05, 1.4), (40.1, 0.4, 1.15), 22, (40.92, 0.07, 1.4), (40.1, 0.4, 1.17), 24)
    # L21 KC: lockout fee, hand out (Toby POV, low)
    turn(KC, S("L21") - 4, S("L21") + 2, 180, yaw_to(41.95, 0.4, 41.05, 0.75))
    walk(MIK, S("L21") + 10, S("L21") + 45, (38.45, 0.1), (38.7, -0.95))
    faces.expr("KC", S("L21"), E("L21") + 10, 6, 8)
    pose_to(KC, S("L21") + 40, "hand_out_R", 6)
    Cam.shot(S("L21"), T(70.4), (40.55, 1.15, 1.5), (41.95, 0.4, 1.3), 24, (40.58, 1.13, 1.5), (41.95, 0.4, 1.32), 27)
    # L22 VO: Mir quietly aims at another door; it hums purple
    walk(MIR, T(70.3), T(71.6), (40.1, 0.4), (37.45, 0.78))
    turn(MIR, T(71.6), T(71.8), yaw_to(40.1, 0.4, 37.45, 0.78), yaw_to(37.45, 0.78, 36.8, 1.4))
    pose_to(MIR, T(72.0), "phone_L_up", 6, ArmR=(-35, -10, 0))
    faces.expr("Mir", T(70.3), END, 0, 8)
    hide(portal2, T(72.4), False)
    key(portal2, "scale", T(72.4), (0.02, 0.02, 0.02), 'BEZIER'); key(portal2, "scale", T(72.9), (1, 1, 1), 'CONSTANT')
    Cam.shot(T(70.4), END, (42.7, -0.95, 1.6), (37.6, 0.9, 1.0), 20, (42.5, -0.9, 1.58), (37.4, 0.95, 1.05), 22)

    faces.finalize()
    sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "ep01.blend"))
    log.write(f"ok frames 1..{END}\n")
except Exception:
    log.write(traceback.format_exc())
log.close()
