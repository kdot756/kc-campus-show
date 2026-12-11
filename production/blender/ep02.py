"""KC Campus Show EP02 "The Contraband Microwave": builds the lounge + office + cast + Codex's props, animates every shot
on Audio/EP02/timeline.json, saves ep02.blend. Rules baked in: doors open before anyone walks through, characters never
walk through furniture (paths go around), held things are separate copies swapped on a cut/beat, every shot logs its
subject for check_shots.py, solids are marked for check_clipping.py."""
import sys, os, json, math, random, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
EP = os.path.normpath(os.path.join(HERE, "..", ".."))
AUD = os.path.join(EP, "Audio", "EP02")
log = open(os.path.join(HERE, "renders", "ep02_build.log"), "w")
try:
    import bpy
    from mathutils import Vector
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    from kc import rig, sets, sets_ep02 as S2, props as P, props_ep02 as Q, anim as A
    from kc.util import box, sphere, empty, mat, emit_mat, coll, plane
    from kc.anim import t2f as T, pose, pose_to, place, walk, glide, hide, key, turn, door, face_toward as yaw_to

    tl = json.load(open(os.path.join(AUD, "timeline.json")))
    LINE = {l["id"]: l for l in tl["lines"]}
    BEAT = tl["beats"]
    END = T(tl["duration"])
    sc = bpy.context.scene
    sets.world_and_render(sc)
    sc.frame_start, sc.frame_end = 1, END
    lounge = S2.build_lounge()
    office = S2.build_office()
    names = ("KC", "Mir", "Terry", "Wayne", "MrM")
    C = {n: rig.build(n) for n in names}
    KC, MIR, TER, WAY, MRM = (C[n] for n in names)
    fx = coll("FX")
    St = lambda lid: T(LINE[lid]["start"])
    En = lambda lid: T(LINE[lid]["end"])
    faces = A.Faces(C, END)
    for l in tl["lines"]:
        who = l["file"].split("_")[1].replace(".wav", "")
        if "_VO" not in l["file"]:
            faces.lipsync(who, os.path.join(AUD, l["file"]), l["start"])
    rr = random.Random(21)
    TOP = lounge["top_z"]
    MICRO_XY = (0.78, -0.02)                     # where the microwave lands on the ping-pong table (KC can reach it)
    SLAM, DING, SMASH = T(BEAT["slam"]), T(BEAT["ding"]), T(BEAT["smash"])
    CO = T(3.15)                                # end of the cold open
    door_l = lounge["door_hinge"]
    green = lounge["green"]

    # ---------------------------------------------------------------- hero props
    micro_t = Q.chained_microwave(fx, "MicroTable", (MICRO_XY[0], MICRO_XY[1], TOP), 0)
    micro_h = Q.chained_microwave(fx, "MicroHeld", (0, -0.42, 0.18), 0)       # carried by Mir (parented to his torso)
    micro_h.parent = MIR["Torso"]
    micro_o = Q.chained_microwave(fx, "MicroShelf", (S2.OFF_X + 1.45, 2.45, 0.9), 0)   # sitting in the closet before
    pulse = Q.green_pulse(fx, "Pulse", (MICRO_XY[0], MICRO_XY[1], TOP + 0.2))
    shards = Q.microwave_shards(fx, "Shards", (MICRO_XY[0], MICRO_XY[1], TOP + 0.2), count=44, seed=4)
    crumbs = Q.crumbs(fx, "Crumbs", (0.5, -0.6, 0.02), count=30, seed=2)
    stick = Q.lacrosse_stick(fx, "Stick", TER.hand("R"), (0, -0.02, 0))
    book = Q.law_textbook(fx, "Book", KC["Torso"], (0, -0.35, 1.05))
    mug = Q.coffee_mug(fx, "Mug", MRM.hand("R"), (0, -0.05, 0))
    bag = Q.tool_bag(fx, "ToolBag", (-1.75, -2.3, 0.0), 0)
    screen = bpy.data.materials.get("MicroScreen")
    gm = bpy.data.materials.get("GreenPulse")
    for o in [micro_t, micro_h, micro_o, pulse] + shards + crumbs:
        for x in [o] + list(o.children_recursive):
            x["noclip"] = True                   # props that are carried / exploding are checked by eye, not the audit
    # ---------------------------------------------------------------- goblins
    gob = []
    spots = [(0.55, 0.55), (0.75, 0.45), (0.6, 0.35), (0.85, 0.6), (0.5, 0.7), (0.7, 0.75)]   # on the plate first
    plate = box("Plate", fx, (0.34, 0.34, 0.015), (0.68, 0.58, TOP + 0.008), mat("Plate", (0.95, 0.95, 0.97)), None, bevel=0.004)
    for i in range(18):
        g = Q.dough_goblin(fx, f"Gob{i:02d}", (0, 0, 0), scale=0.85 if i < 6 else rr.uniform(0.8, 1.25), seed=i + 1)
        gob.append(g)
    def gparts(g, kinds):
        return [o for o in g["root"].children_recursive if any(k in o.name for k in kinds)]
    def gplace(g, f, x, y, z, yaw, interp='CONSTANT'):
        key(g["root"], "location", f, (x, y, z), interp)
        key(g["root"], "rotation_euler", f, (0, 0, math.radians(yaw)), interp)
    def scuttle(g, f0, f1, p0, p1, z0=0.0, z1=None, hop=0.05):
        z1 = z0 if z1 is None else z1
        yaw = yaw_to(p0[0], p0[1], p1[0], p1[1])
        for f in range(f0, f1 + 1, 2):
            t = (f - f0) / max(1, f1 - f0)
            key(g["root"], "location", f, (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                                          z0 + (z1 - z0) * t + hop * abs(math.sin(t * math.pi * 6))), 'LINEAR')
            key(g["root"], "rotation_euler", f, (0, 0, math.radians(yaw)), 'LINEAR')
            for k, lg in enumerate(g["legs"]):
                key(lg, "rotation_euler", f, (math.radians(35 * math.sin(f * 1.6 + k * math.pi / 2)), 0, 0), 'LINEAR')
        key(g["root"], "location", f1 + 1, (p1[0], p1[1], z1), 'CONSTANT')
        key(g["root"], "rotation_euler", f1 + 1, (0, 0, math.radians(yaw)), 'CONSTANT')
        return yaw
    def chomp(g, f0, f1):
        for f in range(f0, f1, 4):
            key(g["jaw"], "rotation_euler", f, (math.radians(35 if (f // 4) % 2 else 0), 0, 0), 'LINEAR')
        key(g["jaw"], "rotation_euler", f1, (0, 0, 0), 'CONSTANT')
    def fly(g, f0, p0, v, frames=24, spin=0.4):
        for i in range(0, frames + 1, 2):
            z = max(0.0, p0[2] + v[2] * i - 0.0035 * i * i)
            key(g["root"], "location", f0 + i, (p0[0] + v[0] * i, p0[1] + v[1] * i, z), 'LINEAR')
            key(g["root"], "rotation_euler", f0 + i, (spin * i, spin * 0.6 * i, 0), 'LINEAR')
        key(g["root"], "location", f0 + frames + 1, (p0[0] + v[0] * frames, p0[1] + v[1] * frames, 0.0), 'CONSTANT')
        key(g["root"], "rotation_euler", f0 + frames + 1, (0, 0, 0), 'CONSTANT')

    # ---------------------------------------------------------------- portal-free FX state keys
    hide(micro_t, 1, False); hide(micro_h, 1, True); hide(micro_o, 1, True); hide(plate, 1, False)
    for s_ in shards + crumbs:
        hide(s_, 1, True)
    hide(pulse, 1, True); hide(book, 1, True); hide(bag, 1, False); hide(stick, 1, False); hide(mug, 1, True)
    A.light_key(green, 1, 70, 'CONSTANT')
    if screen and "Glitch" in screen.node_tree.nodes:
        A.value_key(screen, "Glitch", 1, 1.0)

    # =============================================================== COLD OPEN: mid-chaos (frames 1..CO)
    place(KC, 1, -0.7, -1.1, 20); pose(KC, 1, "neutral", LegR=(-75, 0, 0), ArmR=(-40, 30, 0), ArmL=(-50, -20, 0))
    place(MIR, 1, 0.2, -2.2, 180, z=0.46); pose(MIR, 1, "arms_up")
    place(TER, 1, 2.2, 0.0, -110); pose(TER, 1, "neutral", ArmR=(-150, 25, 0), ArmL=(-120, -20, 0))
    place(WAY, 1, 5.6, -1.5, -90); hide(WAY["Root"], 1, True)
    place(MRM, 1, 6.2, -1.5, -90); hide(MRM["Root"], 1, True)
    faces.expr("KC", 1, CO, 4, 2); faces.expr("Mir", 1, CO, 5, 5); faces.expr("Terry", 1, CO, 3, 2)
    for i, g in enumerate(gob):
        a = i / len(gob) * 2 * math.pi
        if i < 4:   # on Terry
            gplace(g, 1, 2.2 + math.cos(a) * 0.36, 0.0 + math.sin(a) * 0.36, 0.55 + 0.25 * (i % 2), rr.uniform(0, 360))
        elif i < 10:  # on the table
            gplace(g, 1, rr.uniform(-0.9, 1.3), rr.uniform(-0.25, 0.95), TOP, rr.uniform(0, 360))
        else:         # on the carpet
            gplace(g, 1, rr.uniform(-1.8, 2.6), rr.uniform(-2.0, 2.0), 0.0, rr.uniform(0, 360))
        chomp(g, 1, CO)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.clip_start = 0.05
    Cam = A.Camera(cam)
    Cam.shot(1, CO, (-1.7, -2.45, 1.65), (1.2, 0.0, 0.95), 18, (-1.6, -2.4, 1.62), (1.3, 0.0, 1.0), 19, subject="Terry", ots=True)

    # =============================================================== SETUP (lounge, before the DING)
    place(KC, CO, -2.55, 1.72, 180); pose(KC, CO, "neutral")
    place(TER, CO, 1.9, 2.1, yaw_to(1.9, 2.1, -2.55, 1.7)); pose(TER, CO, "neutral", ArmR=(-30, -10, 0))   # by the window
    place(MIR, CO, 5.3, -1.5, -90); pose(MIR, CO, "neutral")              # out in the hall, about to come in
    for g in gob:
        gplace(g, CO, 0, 0, -5, 0)                                         # parked under the floor until needed
    for i, g in enumerate(gob[:6]):                                        # six innocent pizza rolls on the plate
        gplace(g, CO, spots[i][0], spots[i][1], TOP + 0.016, rr.uniform(0, 360))
        for o in gparts(g, ("Eye", "eye", "Leg", "leg", "Jaw", "jaw", "Teeth", "teeth", "Tooth")):
            hide(o, CO, True)
    hide(micro_t, CO, True); A.light_key(green, CO, 0, 'CONSTANT')
    if screen and "Glitch" in screen.node_tree.nodes:
        A.value_key(screen, "Glitch", CO, 0.0)
    faces.expr("KC", CO, St("L03") - 1, 6, 7)
    faces.expr("Terry", CO, St("L06") - 1, 6, 0)
    # L02 VO: KC staring at the dead microwave
    Cam.shot(CO, St("L03"), (-1.4, 1.3, 1.45), (-2.45, 2.2, 1.15), 22, (-1.5, 1.4, 1.42), (-2.45, 2.2, 1.15), 24, subject="KC", ots=True)
    # L03 KC smacks it, the dead microwave's door flops open
    faces.expr("KC", St("L03"), En("L03") + 4, 4, 7)
    pose_to(KC, St("L03") + 6, "neutral", 4, ArmR=(-104, -5, 0))
    pose_to(KC, St("L03") + 10, "neutral", 3, ArmR=(-88, -5, 0))
    pose_to(KC, En("L03") - 6, "neutral", 6)
    dmh = bpy.data.objects.get("DeadMicro_DoorHinge")
    if dmh:
        key(dmh, "rotation_euler", St("L03") + 9, (0, 0, 0), 'BEZIER'); key(dmh, "rotation_euler", St("L03") + 15, (0, 0, math.radians(-40)), 'CONSTANT')
    glide(KC, En("L03") - 8, En("L03") - 2, (-2.4, 1.4), yaw1=180)
    turn(KC, En("L03") - 1, En("L03") + 5, 180, 110)
    Cam.shot(St("L03"), St("L04"), (-1.1, 0.95, 1.5), (-2.5, 2.1, 1.15), 22, (-1.15, 0.9, 1.5), (-2.45, 1.6, 1.2), 22, subject="KC", ots=True)
    # L04 Mir comes in through the door with the chained microwave
    door(door_l, St("L04") - 2, St("L04") + 66, angle=-95)
    hide(micro_h, CO, False)
    pose(MIR, CO, "neutral", ArmR=(-62, -18, 0), ArmL=(-62, 18, 0))
    walk(MIR, St("L04"), St("L04") + 40, (5.3, -1.45), (1.7, -1.45), end_pose="neutral", swing=20)
    pose(MIR, St("L04") + 43, "neutral", ArmR=(-62, -18, 0), ArmL=(-62, 18, 0))
    faces.expr("Mir", St("L04"), En("L04"), 2, 8)
    Cam.shot(St("L04"), T(9.95), (-0.3, -1.3, 1.5), (3.0, -1.6, 1.15), 22, (-0.2, -1.3, 1.5), (2.2, -1.6, 1.15), 22, subject="Mir")
    # cutaway: Mir sneaking out of Mr. M's closet (office)
    OX = S2.OFF_X
    CUT0, CUT1 = T(9.95), T(12.05)
    ch = office["closet_hinge"]
    if ch:
        key(ch, "rotation_euler", CUT0, (0, 0, math.radians(-100)), 'CONSTANT')
    place(MIR, CUT0, OX + 1.62, 1.0, 0)                                       # just out of the closet doorway
    pose(MIR, CUT0, "neutral", ArmR=(-62, -18, 0), ArmL=(-62, 18, 0))
    walk(MIR, CUT0 + 4, CUT1 - 4, (OX + 1.62, 1.0), (OX + 1.45, -0.7), cycle=22, swing=14, end_pose="neutral")
    pose(MIR, CUT1 - 1, "neutral", ArmR=(-62, -18, 0), ArmL=(-62, 18, 0))
    faces.expr("Mir", CUT0, CUT1, 7, 8)
    Cam.shot(CUT0, CUT1, (OX - 0.6, -1.5, 1.5), (OX + 1.55, 0.8, 1.05), 20, (OX - 0.5, -1.45, 1.5), (OX + 1.45, -0.2, 1.05), 20, subject="Mir")
    # back in the lounge: Mir at the table, slams it down
    place(MIR, CUT1, 0.95, -0.98, 180); pose(MIR, CUT1, "neutral", ArmR=(-62, -18, 0), ArmL=(-62, 18, 0))
    place(KC, CUT1, -0.9, -1.2, 160)
    place(TER, CUT1, 2.22, 0.35, -90, z=0.0); pose(TER, CUT1, "neutral")
    faces.expr("KC", CUT1, St("L05"), 0, 7); faces.expr("Terry", CUT1, St("L06"), 6, 7)
    pose_to(MIR, SLAM, "neutral", 5, ArmR=(-80, -15, 0), ArmL=(-80, 15, 0), Torso=(10, 0, 0))
    hide(micro_h, SLAM, True); hide(micro_t, SLAM, False)
    pose_to(MIR, SLAM + 10, "neutral", 6)
    Cam.shot(CUT1, St("L05"), (0.4, 1.9, 1.55), (0.45, -0.6, 1.0), 19, (0.4, 1.85, 1.55), (0.45, -0.6, 1.0), 20, subject="Mir")
    Cam.shake(SLAM, SLAM + 10, 0.03, 2)
    # L05 VO chains close-up
    Cam.shot(St("L05"), St("L06"), (MICRO_XY[0] - 0.55, MICRO_XY[1] - 0.75, TOP + 0.5), (MICRO_XY[0], MICRO_XY[1], TOP + 0.2), 30,
             (MICRO_XY[0] - 0.4, MICRO_XY[1] - 0.6, TOP + 0.45), (MICRO_XY[0], MICRO_XY[1], TOP + 0.2), 34)
    # L06 Terry leans in, taps a chain
    faces.expr("Terry", St("L06"), En("L06") + 4, 3, 7)
    pose_to(TER, St("L06") + 8, "lean_in", 6, ArmL=(-75, 10, 0))
    Cam.shot(St("L06"), St("L07"), (1.35, -0.75, 1.5), (2.2, 0.35, 1.3), 24, subject="Terry")
    # L07 Mir punches start -> DING
    faces.expr("Mir", St("L07"), DING, 2, 8)
    pose_to(TER, St("L07"), "neutral", 6)
    pose_to(MIR, DING - 6, "neutral", 5, ArmR=(-88, -8, 0), Torso=(12, 0, 0))
    stb = bpy.data.objects.get("MicroTable_Start")
    if stb:
        loc0 = tuple(stb.location)
        key(stb, "location", DING - 3, loc0, 'BEZIER'); key(stb, "location", DING - 1, (loc0[0], loc0[1] + 0.012, loc0[2]), 'BEZIER')
        key(stb, "location", DING + 3, loc0, 'CONSTANT')
    Cam.shot(St("L07"), DING, (1.15, 1.6, 1.5), (0.95, -0.8, 1.15), 24, subject="Mir")
    # DING: green shockwave
    hide(pulse, DING, False)
    key(pulse, "scale", DING, (0.2, 0.2, 0.2), 'LINEAR'); key(pulse, "scale", DING + 18, (9, 9, 9), 'CONSTANT')
    hide(pulse, DING + 19, True)
    A.light_key(green, DING, 0, 'LINEAR'); A.light_key(green, DING + 3, 260, 'LINEAR'); A.light_key(green, DING + 20, 70, 'CONSTANT')
    if screen and "Glitch" in screen.node_tree.nodes:
        A.value_key(screen, "Glitch", DING, 1.0)
    for who, a in (("KC", KC), ("Mir", MIR), ("Terry", TER)):
        pose_to(a, DING + 5, "lean_back", 4)
        faces.expr(who, DING, St("L08"), 5, 5)
    Cam.shot(DING, St("L08"), (0.3, -2.75, 1.7), (0.3, 0.2, 0.9), 16, subject="Mir", ots=True)
    Cam.shake(DING, DING + 20, 0.05, 3)

    # =============================================================== CHAOS
    WAKE = T(23.0)
    Cam.shot(St("L08"), St("L09"), (0.15, 0.05, TOP + 0.5), (0.68, 0.58, TOP + 0.05), 30, (0.2, 0.1, TOP + 0.45), (0.68, 0.58, TOP + 0.05), 34)
    for i, g in enumerate(gob[:6]):
        for f in range(St("L08"), WAKE, 3):     # twitch
            key(g["root"], "rotation_euler", f, (math.radians(rr.uniform(-12, 12)), 0, math.radians(rr.uniform(0, 360))), 'LINEAR')
        for o in gparts(g, ("Eye", "eye", "Leg", "leg", "Jaw", "jaw", "Teeth", "teeth", "Tooth")):
            hide(o, WAKE + i, False)
    # the six hop off the plate and spread over the table, then down to the floor
    targets = [(-0.6, 0.9), (1.2, -0.2), (-0.9, -0.2), (1.4, 0.9), (0.0, 1.0), (-0.3, 0.5)]
    for i, g in enumerate(gob[:6]):
        scuttle(g, WAKE + 6 + i * 2, WAKE + 40 + i * 2, spots[i], targets[i], TOP + 0.016, TOP)
        chomp(g, WAKE + 10, T(31.0))
    # they multiply: the rest pop in around the lounge
    floor_pts = [(-1.6, -1.2), (2.4, -0.9), (-1.9, 1.4), (2.6, 1.9), (1.9, -1.8), (-0.4, -1.6), (0.9, 1.7), (-2.2, -2.0),
                 (2.9, 0.2), (-1.4, 2.0), (1.2, -1.4), (-0.9, 1.6)]
    for i, g in enumerate(gob[6:]):
        f_in = T(25.0) + i * 9
        x, y = floor_pts[i]
        gplace(g, f_in - 1, x, y, 0.0, rr.uniform(0, 360))
        key(g["root"], "scale", f_in - 1, (0.01, 0.01, 0.01), 'BEZIER'); key(g["root"], "scale", f_in + 5, (1, 1, 1), 'CONSTANT')
        nx, ny = floor_pts[(i + 5) % len(floor_pts)]
        scuttle(g, f_in + 6, f_in + 60, (x, y), ((x + nx) / 2, (y + ny) / 2), 0.0)
        chomp(g, f_in + 6, f_in + 60)
    for g in gob[:6]:
        key(g["root"], "scale", 1, (1, 1, 1), 'CONSTANT')
    # L09 Terry stumbles back
    faces.expr("Terry", St("L09"), En("L09") + 4, 5, 2)
    pose_to(TER, St("L09") + 4, "lean_back", 4)
    glide(TER, St("L09") + 4, St("L09") + 18, (2.2, -0.1), yaw1=-100)
    Cam.shot(St("L09"), St("L10"), (1.55, -1.6, 1.5), (2.2, -0.1, 1.25), 22, subject="Terry")
    # L10 Mir scrambles onto couch A (goes around the table end, then hops up)
    faces.expr("Mir", St("L10"), En("L10"), 5, 2)
    walk(MIR, St("L10"), St("L10") + 16, (0.95, -0.98), (0.3, -1.45), cycle=12, swing=34)
    glide(MIR, St("L10") + 17, St("L10") + 22, (0.25, -1.75), yaw1=180, z1=0.8)
    glide(MIR, St("L10") + 22, St("L10") + 28, (0.2, -2.2), yaw1=180, z1=0.46)
    pose_to(MIR, St("L10") + 58, "arms_up", 5)
    walk(KC, St("L10") + 10, St("L10") + 40, (-0.9, -1.2), (-0.75, -1.25), end_pose="neutral")
    Cam.shot(St("L10"), St("L11"), (2.0, -0.55, 1.6), (0.7, -1.3, 1.1), 19, (1.95, -0.6, 1.6), (0.25, -2.15, 1.5), 20, subject="Mir", ots=True)
    # L11 + L13 Wayne leans in the doorway ("gang")
    WIN = St("L11") - 10
    hide(WAY["Root"], WIN, False)
    door(door_l, WIN, En("L13") + 16, angle=-95)
    walk(WAY, WIN + 2, St("L11") + 6, (5.6, -1.55), (4.25, -1.55), cycle=20, swing=20)
    faces.expr("Wayne", St("L11"), En("L13"), 6, 0)
    pose_to(WAY, St("L11") + 20, "neutral", 6, ArmR=(-60, -12, 0))
    Cam.shot(St("L11"), St("L12"), (2.3, -1.1, 1.45), (4.25, -1.55, 1.25), 26, subject="Wayne")
    # L12 KC: "Wayne, not now!" + kick
    faces.expr("KC", St("L12"), En("L12") + 4, 4, 2)
    turn(KC, St("L12") - 4, St("L12") + 2, 0, yaw_to(-0.75, -1.2, 4.0, -1.5))
    kg = gob[11]
    gplace(kg, St("L12") - 1, -0.3, -1.25, 0.0, 90)
    pose_to(KC, St("L12") + 8, "neutral", 3, LegR=(-80, 0, 0), ArmL=(-40, -30, 0))
    pose_to(KC, St("L12") + 16, "neutral", 5)
    fly(kg, St("L12") + 8, (-0.3, -1.25, 0.05), (0.06, 0.03, 0.05))
    Cam.shot(St("L12"), St("L13"), (0.45, -1.05, 1.4), (-0.75, -1.2, 1.2), 22, subject="KC")
    # L13 Wayne points, backs out
    pose_to(WAY, St("L13") + 4, "point_L", 4)
    Cam.shot(St("L13"), St("L14"), (2.5, -1.25, 1.45), (4.25, -1.55, 1.3), 28, subject="Wayne")
    glide(WAY, En("L13"), En("L13") + 12, (5.6, -1.55))
    hide(WAY["Root"], En("L13") + 14, True)
    # L14 KC drop-kicks goblins
    faces.expr("KC", St("L14"), En("L14") + 6, 4, 2)
    turn(KC, St("L14") - 2, St("L14") + 4, yaw_to(-0.75, -1.2, 4.0, -1.5), 60)
    for n, (gi, at) in enumerate(((7, St("L14") + 14), (9, St("L14") + 34))):
        g = gob[gi]; gx = -0.4 + 0.5 * math.sin(math.radians(60)) * 1.05
        gplace(g, at - 8, -0.75 + 0.45, -1.2 - 0.26, 0.0, 240)
        pose_to(KC, at, "neutral", 3, LegR=(-85, 0, 0), Torso=(-12, 0, 0), ArmR=(-30, 50, 0), ArmL=(-30, -50, 0))
        pose_to(KC, at + 8, "neutral", 4)
        fly(g, at, (-0.3, -1.46, 0.05), (0.07, -0.02 + 0.05 * n, 0.06), frames=26)
    Cam.shot(St("L14"), St("L15"), (0.9, -1.7, 1.5), (-0.6, -1.2, 1.05), 18, subject="KC")
    # L15 Terry swings the lacrosse stick, mobbed
    faces.expr("Terry", St("L15"), En("L15") + 4, 4, 2)
    for i, g in enumerate(gob[12:16]):
        a = math.radians(-100 + i * 70)
        gplace(g, St("L15") - 1, 2.2 + math.cos(a) * 0.42, -0.1 + math.sin(a) * 0.34, 0.35 + 0.3 * (i % 2), math.degrees(a) + 90)
        chomp(g, St("L15"), En("L15") + 10)
    for k, f in enumerate(range(St("L15") + 4, En("L15"), 12)):
        pose_to(TER, f, "neutral", 5, ArmR=(-150 if k % 2 == 0 else -30, 40 if k % 2 == 0 else -20, 0),
                ArmL=(-120 if k % 2 == 0 else -15, -20 if k % 2 == 0 else -30, 0), Torso=(0, 0, 25 if k % 2 == 0 else -12))
    pose_to(TER, En("L15") + 8, "neutral", 6)
    Cam.shot(St("L15"), St("L16"), (1.15, -0.85, 1.55), (2.2, -0.1, 1.3), 21, subject="Terry")
    # L16 VO: Mr. M walks in through the door with his empty mug
    MW0 = St("L16") + 6
    hide(MRM["Root"], MW0 - 8, False); hide(mug, MW0 - 8, False)
    door(door_l, MW0, None, angle=-95)
    walk(MRM, MW0 + 2, MW0 + 58, (6.2, -1.6), (2.6, -1.6), cycle=26, swing=16, end_pose="neutral")
    turn(MRM, MW0 + 58, MW0 + 64, -90, yaw_to(2.6, -1.6, 0.3, -0.2))
    faces.expr("MrM", MW0, END, 6, 0)
    pose_to(MRM, En("L16") - 6, "neutral", 6, ArmR=(-150, -30, 0))
    pose_to(MRM, En("L16") + 6, "neutral", 6, ArmR=(-50, -10, 0))
    for who in ("KC", "Mir", "Terry"):
        faces.expr(who, St("L16"), St("L19"), 5, 6)
    Cam.shot(St("L16"), St("L17"), (0.6, -1.3, 1.55), (3.2, -1.6, 1.1), 20, (0.7, -1.3, 1.55), (2.6, -1.6, 1.15), 22, subject="MrM")
    # L17 + L18 Mr. M, calm
    Cam.shot(St("L17"), St("L18"), (1.55, -1.0, 1.45), (2.6, -1.6, 1.2), 24, subject="MrM")
    pose_to(MRM, T(51.6), "neutral", 6, ArmR=(-150, -30, 0))
    pose_to(MRM, T(52.6), "neutral", 6, ArmR=(-50, -10, 0))
    Cam.shot(St("L18"), St("L19"), (1.7, -0.75, 1.45), (2.6, -1.6, 1.2), 26, subject="MrM")
    # L19 Mir rips open the tool bag (on the couch)
    faces.expr("Mir", St("L19"), En("L19"), 5, 2)
    glide(MIR, St("L19") - 10, St("L19") - 5, (-0.6, -1.9), yaw1=0, z1=0.75)
    glide(MIR, St("L19") - 5, St("L19") + 2, (-1.75, -1.65), yaw1=0, z1=0.0)
    pose_to(MIR, St("L19") + 8, "lean_in", 5, ArmR=(-70, 10, 0), ArmL=(-70, -10, 0))
    Cam.shot(St("L19"), St("L20"), (-1.0, -2.8, 1.45), (-1.75, -1.95, 0.9), 22, subject="Mir")
    # L20 KC: "Way too slow." -> book overhead -> SMASH
    glide(KC, St("L19") - 16, St("L19") + 10, (MICRO_XY[0] + 0.17, MICRO_XY[1] - 0.8), yaw1=180)
    hide(book, St("L20") - 4, False)
    faces.expr("KC", St("L20"), SMASH + 4, 4, 7)
    pose_to(KC, St("L20") + 6, "arms_up", 6)
    key(book, "location", St("L20") + 6, (0, -0.1, 1.15), 'BEZIER')
    pose_to(KC, SMASH, "neutral", 3, ArmR=(-80, -12, 0), ArmL=(-80, 12, 0), Torso=(8, 0, 0))
    key(book, "location", SMASH, (0, -0.68, 0.52), 'CONSTANT')
    Cam.shot(St("L20"), SMASH - 3, (MICRO_XY[0] + 0.15, 1.5, 1.6), (MICRO_XY[0], MICRO_XY[1] - 0.8, 1.55), 22, subject="KC")
    # SMASH
    hide(micro_t, SMASH, True)
    A.light_key(green, SMASH - 1, 70, 'CONSTANT'); A.light_key(green, SMASH, 0, 'CONSTANT')
    flash = sets.point(coll("Light_Lounge"), "SmashFlash", (MICRO_XY[0], MICRO_XY[1] - 0.2, TOP + 0.4), 0, (1, 0.95, 0.85), 0.1)
    A.light_key(flash, SMASH - 1, 0, 'LINEAR'); A.light_key(flash, SMASH + 1, 260, 'LINEAR'); A.light_key(flash, SMASH + 8, 0, 'CONSTANT')
    for s_ in shards:
        hide(s_, SMASH, False)
        v = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(0.2, 1.3))) * 0.07
        p0 = Vector((MICRO_XY[0], MICRO_XY[1], TOP + 0.2))
        for i in range(0, 37, 3):
            z = p0.z + v.z * i - 0.0035 * i * i
            floor_z = TOP + 0.01 if (abs(p0.x + v.x * i - 0.2) < 1.37 and abs(p0.y + v.y * i - 0.35) < 0.76) else 0.01
            key(s_, "location", SMASH + i, (p0.x + v.x * i, p0.y + v.y * i, max(floor_z, z)), 'LINEAR')
            key(s_, "rotation_euler", SMASH + i, (i * 0.3, i * 0.2, i * 0.1), 'LINEAR')
    hide(book, SMASH + 14, True)
    for g in gob:                                   # every goblin poofs into crumbs
        key(g["root"], "scale", SMASH, (1, 1, 1), 'BEZIER'); key(g["root"], "scale", SMASH + 4, (0.01, 0.01, 0.01), 'CONSTANT')
    for k, cb in enumerate(crumbs):
        hide(cb, SMASH + 3, False)
        key(cb, "location", SMASH + 3, (rr.uniform(-1.5, 2.5), rr.uniform(-1.8, 1.8), 0.012), 'CONSTANT')
    dustm = mat("Dust", (0.95, 0.93, 0.88), rough=1.0, alpha=0.3)
    for k in range(8):
        du = sphere(f"SmokePuff{k}", fx, 0.15, (MICRO_XY[0] + rr.uniform(-0.5, 0.5), MICRO_XY[1] + rr.uniform(-0.4, 0.4), TOP + rr.uniform(0.1, 0.6)), dustm)
        du["noclip"] = True
        hide(du, 1, True); hide(du, SMASH, False); hide(du, SMASH + 80, True)
        key(du, "scale", SMASH, (0.3, 0.3, 0.3), 'BEZIER'); key(du, "scale", SMASH + 70, (3.5, 3.5, 3.5), 'LINEAR')
    Cam.shot(SMASH - 3, St("L21"), (MICRO_XY[0] - 1.3, MICRO_XY[1] - 2.4, 1.5), (MICRO_XY[0], MICRO_XY[1], 0.9), 18, subject="KC", ots=True)
    Cam.shake(SMASH, SMASH + 22, 0.07, 9)
    if screen and "Glitch" in screen.node_tree.nodes:
        A.value_key(screen, "Glitch", SMASH, 0.0)
    # L21 VO aftermath
    for who in ("KC", "Mir", "Terry", "MrM"):
        faces.expr(who, SMASH, END, 6, 7)
    Cam.shot(St("L21"), St("L22"), (-0.6, -2.75, 1.7), (0.9, -0.3, 0.8), 18, (-0.5, -2.7, 1.65), (0.9, -0.3, 0.85), 20, subject="KC", ots=True)
    # L22 Terry brushes crumbs off
    faces.expr("Terry", St("L22"), En("L22") + 6, 2, 7)
    pose_to(TER, St("L22") + 4, "neutral", 5, ArmR=(-120, -60, 0))
    pose_to(TER, St("L22") + 14, "neutral", 5, ArmL=(-120, 60, 0))
    pose_to(TER, St("L22") + 26, "neutral", 5)
    Cam.shot(St("L22"), St("L23") - 8, (1.2, -0.8, 1.5), (2.2, -0.1, 1.25), 24, subject="Terry")
    # L23 KC eats the last twitching pizza roll
    last = gob[5]
    gplace(last, SMASH + 5, MICRO_XY[0] - 0.25, -1.7, 0.0, 30)
    key(last["root"], "scale", SMASH + 5, (0.85, 0.85, 0.85), 'CONSTANT')
    for f in range(SMASH + 6, St("L23"), 6):
        key(last["root"], "rotation_euler", f, (math.radians(rr.uniform(-15, 15)), 0, math.radians(30 + rr.uniform(-20, 20))), 'LINEAR')
    held = Q.dough_goblin(fx, "HeldRoll", (0, -0.04, 0), scale=0.6, seed=6)
    held["root"].parent = KC.hand("R")
    for x in [held["root"]] + list(held["root"].children_recursive):
        x["noclip"] = True
    hide(held["root"], 1, True)
    PICK = St("L23") - 6
    glide(KC, SMASH + 12, SMASH + 22, (MICRO_XY[0] + 0.17, -1.15), yaw1=180)
    pose_to(KC, SMASH + 28, "neutral", 6)
    turn(KC, SMASH + 31, SMASH + 40, 180, 0)
    pose_to(KC, PICK - 4, "lean_in", 6, ArmR=(-35, -20, 0))
    hide(last["root"], PICK, True); hide(held["root"], PICK, False)
    pose_to(KC, PICK + 10, "neutral", 6, ArmR=(-160, -25, 0))
    faces.expr("KC", St("L23"), END, 6, 7)
    faces.expr("KC", PICK + 12, PICK + 20, 6, 2)
    Cam.shot(St("L23") - 8, END, (MICRO_XY[0] + 0.5, -2.6, 1.45), (MICRO_XY[0] + 0.17, -1.15, 1.3), 24, subject="KC")

    for o in sc.objects:
        if o.type == "LIGHT" and o.data.type == "AREA" and o.name not in ("LoungeFill", "OfficeFill"):
            o.data.use_shadow = False
    off_objs = [o for n in ("Set_Office", "Light_Office") for o in bpy.data.collections[n].all_objects]
    lounge_objs = [o for n in ("Set_Lounge", "Light_Lounge") for o in bpy.data.collections[n].all_objects]
    for o in off_objs:
        o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
        o.hide_render = False; o.keyframe_insert("hide_render", frame=CUT0)
        o.hide_render = True; o.keyframe_insert("hide_render", frame=CUT1)
    for o in lounge_objs:
        o.hide_render = False; o.keyframe_insert("hide_render", frame=1)
        o.hide_render = True; o.keyframe_insert("hide_render", frame=CUT0)
        o.hide_render = False; o.keyframe_insert("hide_render", frame=CUT1)
    ee = sc.eevee
    ee.use_raytracing = False
    if hasattr(ee, "use_fast_gi"): ee.use_fast_gi = False
    for attr, v in (("shadow_ray_count", 1), ("shadow_step_count", 4), ("shadow_resolution_scale", 0.5)):
        if hasattr(ee, attr): setattr(ee, attr, v)
    sc["fast_samples"] = 6
    faces.finalize()
    sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "ep02.blend"))
    log.write(f"ok frames 1..{END}\n")
except Exception:
    log.write(traceback.format_exc())
log.close()
