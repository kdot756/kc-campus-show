"""KC Campus Show EP03 "The Fire Drill": lobby + stairwell + hallway stub, cast, Codex's props_ep03, animated on
Audio/EP03/timeline.json -> ep03.blend.
Kendal's rules baked in: held things stay in hands until put down (one copy visible at a time, swaps on the contact
frame), doors open before anyone walks through, no windows/flashing surfaces, every character looks the same in every shot."""
import sys, os, json, math, random, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
EP = os.path.normpath(os.path.join(HERE, "..", ".."))
AUD = os.path.join(EP, "Audio", "EP03")
log = open(os.path.join(HERE, "renders", "ep03_build.log"), "w")
try:
    import bpy
    from mathutils import Vector
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    from kc import rig, sets, sets_ep03 as S3, props_ep03 as Q3, anim as A
    from kc.util import box, sphere, mat, emit_mat, coll
    from kc.anim import t2f as T, pose, pose_to, place, walk, glide, hide, key, turn, door, face_toward as yaw_to

    tl = json.load(open(os.path.join(AUD, "timeline.json")))
    LINE = {l["id"]: l for l in tl["lines"]}
    BEAT = tl["beats"]
    END = T(tl["duration"])
    sc = bpy.context.scene
    sets.world_and_render(sc)
    sc.frame_start, sc.frame_end = 1, END
    lobby = S3.build_lobby()
    stair = S3.build_stairwell()
    names = ("KC", "Mir", "Michael", "Wayne", "Dean")
    C = {n: rig.build(n) for n in names}
    KC, MIR, MIK, WAY, DEAN = (C[n] for n in names)
    fx = coll("FX")
    St = lambda lid: T(LINE[lid]["start"])
    En = lambda lid: T(LINE[lid]["end"])
    faces = A.Faces(C, END)
    for l in tl["lines"]:
        who = l["file"].split("_")[1].replace(".wav", "")
        who = "Dean" if who == "DeanVance" else who
        if "_VO" not in l["file"]:
            faces.lipsync(who, os.path.join(AUD, l["file"]), l["start"])
    rr = random.Random(33)
    SX = S3.SX
    SPARK, GRAB, THROW, HIT, DEANIN = (T(BEAT[k]) for k in ("sparks", "grab", "throw", "hit", "dean"))
    CO = T(4.6)
    STAIR0 = St("L08")                      # we move to the stairwell
    TOPZ = lobby["top_z"]
    TOP = stair["top_z"]
    FR = S3.FIRST_RISER_Y

    # ---------------------------------------------------------------- blocking (meters; front of a character = -Y at yaw 0)
    # lobby: counter strip runs y 1.05-1.41 (top 1.05), x -1.0..1.8; the crew stands on the customer side (south)
    KC_L, MIR_L, MIK_L = (-0.2, 0.38), (1.2, 0.35), (-1.9, -0.6)
    LAP = (1.2, 1.2)
    # stairwell: room x 27.5-33.5, y -2..5; flight x 31.2-33.2 from y FR (0.4) up to a 1.8 m landing at the north wall
    BX, BY = SX - 0.1, 2.6                  # boss
    KC_S, MIR_S, MIK_S, WAY_S = (SX - 0.5, -0.9), (SX + 0.85, -1.15), (SX - 2.0, -0.65), (SX + 2.35, -0.3)
    WP = (S3.S_X0 + 0.8, S3.LOBBY_DOOR_Y)   # everyone walks straight through the door to here first
    DOOR_IN = (S3.S_X0 - 0.5, S3.LOBBY_DOOR_Y)
    MIK_HIDE = (S3.S_X0 + 0.45, -0.42)       # south of the open lobby-door slab (slab lies along y=0.4), the boss is north
    EXT_P = (S3.EXT_X, -0.85)               # KC's spot to rip the extinguisher off the south wall
    KC_END, DEAN_END, MIR_END = (SX - 0.6, -0.9), (SX + 0.4, -0.9), (SX + 0.2, 0.65)
    DEAN_STOP = (SX + 1.2, -1.15)
    LANDING = (WAY_S[0], S3.S_Y1 - 0.7)

    # ---------------------------------------------------------------- props + held items
    lap = Q3.laptop(fx, "Laptop", None, (LAP[0], LAP[1], TOPZ))
    melted = Q3.melted_laptop(fx, "MeltedLaptop", (LAP[0], LAP[1], TOPZ))
    bpy.context.view_layer.update()
    port = bpy.data.objects.get("Panel_Port")
    pp = port.matrix_world.translation.copy() if port else Vector((2.6, 2.9, 1.2))
    cab = Q3.cable(fx, "Cable", (LAP[0] + 0.1, LAP[1] + 0.14, TOPZ + 0.02), tuple(pp), sag=0.25)
    book = Q3.code_book(fx, "CodeBook", MIK.hand("R"), (0.12, -0.08, 0.02))       # Michael holds it ALL episode
    hand_can = Q3.hand_extinguisher(fx, "HandExt", KC.hand("R"), (0, -0.03, 0))
    hand_can.rotation_euler.x = math.radians(80)        # hangs upright while his arm is out front (-80)
    fly_can = Q3.hand_extinguisher(fx, "FlyExt", None, (0, 0, 0))
    wall_can = bpy.data.objects.get("WallExt_Can")
    boss = Q3.fire_elemental(fx, "Boss", (BX, BY, -3.4), scale=1.0)
    embers = Q3.fire_particles(fx, "Embers", (BX, BY, 0.2), count=40, radius=1.4, seed=5)
    molten = Q3.molten_block(fx, "Molten")
    foam = Q3.foam_burst(fx, "Foam", (BX, BY - 0.15, 2.6), count=60, seed=7)
    smoke = Q3.smoke_puffs(fx, "Smoke", (BX, BY - 0.4, 1.2), count=12, seed=3)
    for o in [lap, melted, cab, fly_can, molten, boss["root"]] + embers + foam + smoke:
        for x in [o] + list(o.children_recursive):
            x["noclip"] = True
    hide(lap, 1, False); hide(boss["root"], 1, False)                 # visible from frame 1 (first key decides the start)
    for e in embers:
        hide(e, 1, False)
    hide(melted, 1, True); hide(hand_can, 1, True); hide(fly_can, 1, True); hide(molten, 1, True)
    for f_ in foam + smoke:
        hide(f_, 1, True)
    if wall_can:
        hide(wall_can, 1, False)
    strobe = bpy.data.materials.get("StrobeLens")
    blinks = [m for m in (bpy.data.materials.get("Panel_LEDGreen"), bpy.data.materials.get("Panel_LEDRed")) if m]
    scr = bpy.data.materials.get("Laptop_Screen")
    has = lambda m, n: m is not None and m.node_tree is not None and n in m.node_tree.nodes
    if has(scr, "Melt"):
        A.value_key(scr, "Melt", 1, 0.0)                                 # clean code screen until the sparks

    def strobes(f0, f1):
        """Red strobes + red room lights pulsing at ~2 Hz between f0 and f1 (both sets)."""
        lights = [lobby["red"]] + stair["reds"]
        for f in range(f0, f1, 8):
            v = 1.0 if ((f - f0) // 8) % 2 == 0 else 0.0
            if has(strobe, "Flash"):
                A.value_key(strobe, "Flash", f, v)
            for L in lights:
                A.light_key(L, f, 160 * v, 'CONSTANT')
        if has(strobe, "Flash"):
            A.value_key(strobe, "Flash", f1, 0.0)
        for L in lights:
            A.light_key(L, f1, 0, 'CONSTANT')

    # ---------------------------------------------------------------- boss motion helpers
    def boss_state(f, z, scale=1.0, interp='BEZIER'):
        key(boss["root"], "location", f, (BX, BY, z), interp)
        key(boss["root"], "scale", f, (scale,) * 3, interp)
    def boss_idle(f0, f1):
        for f in range(f0, f1, 6):
            t = f / 30
            key(boss["torso"], "rotation_euler", f, (math.radians(4 * math.sin(t * 2.1)), 0, math.radians(8 * math.sin(t * 1.3))), 'BEZIER')
            key(boss["armR"], "rotation_euler", f, (math.radians(-30 + 25 * math.sin(t * 2.4)), math.radians(15), 0), 'BEZIER')
            key(boss["armL"], "rotation_euler", f, (math.radians(-30 + 25 * math.sin(t * 2.4 + 1.5)), math.radians(-15), 0), 'BEZIER')
        for k, fl in enumerate(boss["flames"]):
            base = Vector(fl.location)
            for f in range(f0, f1, 5):
                key(fl, "location", f, (base.x, base.y, base.z + 0.08 * math.sin(f * 0.4 + k)), 'BEZIER')
                key(fl, "scale", f, (1 + 0.25 * math.sin(f * 0.7 + k),) * 3, 'BEZIER')
    def roar(f, dur=24):
        key(boss["jaw"], "rotation_euler", f, (0, 0, 0), 'BEZIER'); key(boss["jaw"], "rotation_euler", f + 6, (math.radians(30), 0, 0), 'BEZIER')
        key(boss["jaw"], "rotation_euler", f + dur, (math.radians(30), 0, 0), 'BEZIER'); key(boss["jaw"], "rotation_euler", f + dur + 6, (0, 0, 0), 'BEZIER')
    def embers_up(f0, f1):
        for e in embers:
            x0, y0 = e.location.x, e.location.y
            ph = rr.randint(0, 40)
            for f in range(f0, f1, 10):
                h = ((f + ph) % 40) / 40
                key(e, "location", f, (x0 + 0.1 * math.sin(f * 0.3), y0, 0.2 + 3.0 * h), 'LINEAR')
    def zf(y):
        """Feet height on the flight: the line through the step nosings, shifted so toes never dip into a tread."""
        return max(0.0, min(TOP, TOP * (y - FR + 0.6) / 3.0))
    def stair_walk(a, f0, f1, y0, y1, x=WAY_S[0]):
        yaw = 0 if y1 < y0 else 180
        key(a["Root"], "location", f0 - 1, (x, y0, zf(y0)), 'CONSTANT'); key(a["Root"], "rotation_euler", f0 - 1, (0, 0, math.radians(yaw)), 'CONSTANT')
        for f in range(f0, f1 + 1, 2):
            t = (f - f0) / max(1, f1 - f0)
            y = y0 + (y1 - y0) * t
            key(a["Root"], "location", f, (x, y, zf(y) + 0.035), 'LINEAR')
            key(a["Root"], "rotation_euler", f, (0, 0, math.radians(yaw)), 'LINEAR')
            s_ = math.sin((f - f0) / 20 * 2 * math.pi)
            key(a["LegR"], "rotation_euler", f, (math.radians(10 * s_), 0, 0)); key(a["LegL"], "rotation_euler", f, (math.radians(-10 * s_), 0, 0))
            key(a["ArmR"], "rotation_euler", f, (math.radians(-18 * s_), 0, 0)); key(a["ArmL"], "rotation_euler", f, (math.radians(18 * s_), 0, 0))
        key(a["Root"], "location", f1 + 1, (x, y1, zf(y1)), 'CONSTANT'); key(a["Root"], "rotation_euler", f1 + 1, (0, 0, math.radians(yaw)), 'CONSTANT')
        pose(a, f1 + 3, "neutral")

    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.clip_start = 0.05
    Cam = A.Camera(cam)
    ld_h, hd_h = stair["lobby_hinge"], stair["hall_hinge"]
    yb = lambda p: yaw_to(p[0], p[1], BX, BY)          # face the boss
    WIDE = (SX + 2.6, -1.85)                            # stairwell wide-shot corner

    # =============================================================== COLD OPEN (flash-forward: stairwell chaos)
    boss_state(1, 0.0, 1.0, 'CONSTANT'); boss_idle(1, CO); roar(10, 40); embers_up(1, CO)
    if ld_h:
        key(ld_h, "rotation_euler", 1, (0, 0, math.radians(90)), 'CONSTANT')
    place(KC, 1, *KC_S, yb(KC_S)); pose(KC, 1, "neutral", Torso=(30, 0, 0), ArmR=(-150, 20, 0), ArmL=(-150, -20, 0))
    place(MIR, 1, *MIR_S, yb(MIR_S)); pose(MIR, 1, "lean_back")
    place(MIK, 1, *MIK_S, yb(MIK_S)); pose(MIK, 1, "notepad")
    place(WAY, 1, *WAY_S, yb(WAY_S)); pose(WAY, 1, "arms_up")
    place(DEAN, 1, S3.HALL_DOOR_X, S3.S_Y0 - 1.4, 180); hide(DEAN["Root"], 1, True)
    strobes(1, CO)
    for who, e, m in (("KC", 5, 5), ("Mir", 5, 5), ("Michael", 5, 6), ("Wayne", 2, 0)):
        faces.expr(who, 1, CO, e, m)
    Cam.shot(1, CO, (S3.S_X0 + 0.5, -1.8, 2.7), (SX + 0.4, 1.2, 1.4), 16, (S3.S_X0 + 0.65, -1.72, 2.75), (SX + 0.4, 1.2, 1.5), 17, subject="KC", ots=True)

    # =============================================================== LOBBY (2 a.m.)
    boss_state(CO, -3.4, 1.0, 'CONSTANT'); hide(boss["root"], CO, True)
    if ld_h:
        key(ld_h, "rotation_euler", CO, (0, 0, 0), 'CONSTANT')
    for e in embers:
        hide(e, CO, True)
    place(KC, CO, *KC_L, 180); pose(KC, CO, "neutral", Torso=(40, 0, 0), ArmR=(-8, 6, 0), ArmL=(-8, -6, 0))   # slumped, forehead at the counter
    place(MIR, CO, *MIR_L, 180); pose(MIR, CO, "neutral", ArmR=(-75, -14, 0), ArmL=(-75, 14, 0))            # typing
    place(MIK, CO, *MIK_L, yaw_to(*MIK_L, *MIR_L)); pose(MIK, CO, "notepad")
    place(WAY, CO, LANDING[0], LANDING[1], 0, z=TOP); pose(WAY, CO, "neutral")
    faces.expr("KC", CO, SPARK, 1, 7); faces.expr("Mir", CO, St("L07"), 2, 8); faces.expr("Michael", CO, SPARK, 6, 7)
    for m_ in blinks:
        if has(m_, "Blink"):
            for f in range(CO, SPARK, 15):
                A.value_key(m_, "Blink", f, 1.0 if (f // 15) % 2 else 0.2)
    Cam.shot(CO, St("L03"), (-2.45, 0.9, 1.4), (-0.2, 0.9, 1.15), 30, (-2.3, 0.9, 1.38), (-0.2, 0.9, 1.15), 32)
    faces.expr("KC", St("L03"), SPARK, 6, 7)
    Cam.shot(St("L03"), St("L04"), (-1.95, 0.8, 1.32), (-0.2, 0.95, 1.25), 42)
    for f in range(St("L04"), St("L05") + 30, 6):    # typing
        pose(MIR, f, "neutral", ArmR=(-75 + (6 if (f // 6) % 2 else 0), -14, 0), ArmL=(-75 + (0 if (f // 6) % 2 else 6), 14, 0))
    Cam.shot(St("L04"), St("L05"), (1.55, 2.45, 1.75), (MIR_L[0], MIR_L[1], 1.5), 26, subject="Mir")
    pose_to(MIR, En("L05") - 10, "neutral", 4, ArmR=(-110, -10, 0))     # winds up
    pose_to(MIR, En("L05") - 4, "neutral", 2, ArmR=(-78, -10, 0))       # slams enter
    Cam.shot(St("L05"), St("L06"), (2.1, 0.9, 1.55), (LAP[0], LAP[1] + 0.02, 1.12), 26)
    Cam.shot(St("L06"), St("L07"), (-0.2, -1.4, 1.5), (MIK_L[0], MIK_L[1], 1.35), 24, subject="Michael")
    pose_to(MIK, St("L06") + 12, "notepad", 4, ArmL=(-150, -38, 0))     # pushes glasses (book stays in his right hand)
    pose_to(MIK, St("L06") + 26, "notepad", 6)
    turn(MIR, St("L07") - 4, St("L07") + 2, 180, yaw_to(*MIR_L, *MIK_L))
    pose_to(MIR, St("L07") + 2, "neutral", 4)
    faces.expr("Mir", St("L07"), SPARK, 6, 8)
    Cam.shot(St("L07"), SPARK, (0.0, -0.5, 1.45), (MIR_L[0], MIR_L[1], 1.45), 26, subject="Mir")
    # SPARKS: buzz, klaxon, strobes, laptop glitch, everybody jumps
    for k in range(14):
        sp = box(f"Spark{k}", fx, (0.02, 0.02, 0.02), tuple(pp), emit_mat("Spark", (1, 0.85, 0.3), 20), None, bevel=0)
        sp["noclip"] = True
        hide(sp, 1, True); hide(sp, SPARK, False); hide(sp, SPARK + 14, True)
        v = Vector((rr.uniform(-1, 1), rr.uniform(-1.4, -0.2), rr.uniform(-0.2, 1.2))) * 0.07
        for i in range(0, 15, 2):
            key(sp, "location", SPARK + i, (pp.x + v.x * i, pp.y + v.y * i, pp.z + v.z * i - 0.004 * i * i), 'LINEAR')
    strobes(SPARK, HIT + 12)
    if has(scr, "Melt"):
        A.value_key(scr, "Melt", SPARK, 0.25)
    for who in ("KC", "Mir", "Michael"):
        faces.expr(who, SPARK, STAIR0, 5, 5)
    pose_to(KC, SPARK + 4, "lean_back", 4)
    pose_to(MIR, SPARK + 4, "lean_back", 4)
    Cam.shot(SPARK, STAIR0, (-2.9, -2.6, 2.0), (0.8, 1.5, 1.2), 18)

    # =============================================================== STAIRWELL
    hide(boss["root"], STAIR0 + 10, False)
    for e in embers:
        hide(e, STAIR0 + 10, False)
    if ld_h:
        door(ld_h, STAIR0 + 6, None, angle=90)          # the lobby door swings into the stairwell and stays open
    # Mir goes deepest first so nobody walks through anybody
    for a, f0, wp, spot, ep in ((MIR, STAIR0 + 8, WP, MIR_S, "neutral"), (KC, STAIR0 + 24, WP, KC_S, "neutral"),
                                (MIK, STAIR0 + 42, (S3.S_X0 + 0.3, S3.LOBBY_DOOR_Y), MIK_S, "notepad")):
        walk(a, f0, f0 + 12, DOOR_IN, wp, end_pose=ep)
        walk(a, f0 + 13, f0 + 30, wp, spot, end_pose=ep)
        turn(a, f0 + 31, f0 + 36, yaw_to(*wp, *spot), yb(spot))
    boss_state(STAIR0 + 10, -3.4, 1.0); boss_state(STAIR0 + 55, 0.0, 1.0, 'CONSTANT')
    boss_idle(STAIR0 + 10, HIT + 8); roar(STAIR0 + 40, 30); embers_up(STAIR0 + 10, HIT + 20)
    for who in ("KC", "Mir", "Michael"):
        faces.expr(who, STAIR0, St("L10"), 5, 5)
    Cam.shot(STAIR0, St("L09"), (WIDE[0], WIDE[1], 2.5), (SX + 0.2, 0.6, 1.3), 17, (WIDE[0] - 0.2, WIDE[1] + 0.1, 2.55), (SX + 0.2, 0.8, 1.6), 17)
    Cam.shake(STAIR0 + 40, STAIR0 + 70, 0.04, 4)
    # L09 KC points up at it
    faces.expr("KC", St("L09"), En("L09") + 4, 5, 2)
    pose_to(KC, St("L09") + 8, "point_R", 5, ArmR=(-140, -10, 0))
    pose_to(KC, En("L09") + 6, "neutral", 6)
    Cam.shot(St("L09"), St("L10"), (SX + 0.6, 0.5, 1.5), (KC_S[0], KC_S[1], 1.35), 22, subject="KC")
    # L10 Mir, deadpan; insert of the laptop melting on the front desk
    faces.expr("Mir", St("L10"), En("L10"), 6, 7)
    turn(MIR, St("L10") - 4, St("L10") + 2, yb(MIR_S), yaw_to(*MIR_S, *KC_S))
    pose_to(MIR, St("L10") + 30, "neutral", 5, ArmL=(-70, 30, 0))
    MELT0 = T(LINE["L10"]["start"] + 3.3)
    Cam.shot(St("L10"), MELT0, (SX + 0.0, -0.2, 1.45), (MIR_S[0], MIR_S[1], 1.4), 24, subject="Mir")
    Cam.shot(MELT0, St("L11"), (1.85, 0.6, 1.45), (LAP[0], LAP[1], 1.1), 30, (1.8, 0.68, 1.42), (LAP[0], LAP[1], 1.08), 34)
    if has(scr, "Melt"):
        A.value_key(scr, "Melt", MELT0 + 10, 0.25, 'LINEAR'); A.value_key(scr, "Melt", MELT0 + 40, 1.0, 'CONSTANT')
    hide(lap, MELT0 + 50, True); hide(melted, MELT0 + 50, False)       # the laptop slumps into the puddle (same spot)
    # L11 VO: Wayne comes down the stairs past it
    stair_walk(WAY, St("L11") + 4, En("L11") - 8, LANDING[1], WAY_S[1])
    faces.expr("Wayne", St("L11"), En("L15"), 2, 0)
    Cam.shot(St("L11"), St("L12"), (SX - 0.1, -0.2, 1.7), (WAY_S[0], 3.0, 1.9), 20, (SX - 0.05, -0.2, 1.7), (WAY_S[0], 0.0, 1.3), 20, subject="Wayne")
    # L12/L13 Wayne lectures (facing the crew)
    turn(WAY, En("L11") - 5, En("L11"), 0, yaw_to(*WAY_S, *KC_S))
    pose_to(WAY, St("L12") + 10, "arms_wide", 8); roar(St("L12") + 6, 24)
    pose_to(WAY, St("L12") + 70, "arms_up", 10)
    pose_to(WAY, St("L13") + 4, "neutral", 6, ArmR=(-120, -40, 0))      # strokes chin
    Cam.shot(St("L12"), St("L13"), (SX + 0.6, -0.3, 1.5), (WAY_S[0], WAY_S[1], 1.4), 22, subject="Wayne")
    Cam.shot(St("L13"), St("L14"), (SX + 1.3, -0.15, 1.55), (WAY_S[0], WAY_S[1], 1.45), 32, subject="Wayne")
    # L14 KC ducks a molten block
    faces.expr("KC", St("L14"), En("L14") + 4, 4, 2)
    pose_to(KC, St("L14") + 10, "neutral", 5, Torso=(30, 0, 0), ArmR=(-150, 20, 0), ArmL=(-150, -20, 0))
    hide(molten, St("L14") + 8, False); hide(molten, St("L14") + 30, True)
    for i in range(0, 23, 2):
        t = i / 22
        key(molten, "location", St("L14") + 8 + i, (BX + (KC_S[0] - 0.6 - BX) * t, BY - 0.4 + (KC_S[1] - 1.0 - BY + 0.4) * t, 2.6 - 0.5 * t), 'LINEAR')
        key(molten, "rotation_euler", St("L14") + 8 + i, (i * 0.3, i * 0.2, 0), 'LINEAR')
    pose_to(KC, En("L14") + 4, "neutral", 6)
    Cam.shot(St("L14"), St("L15"), (SX + 0.45, 0.35, 1.25), (KC_S[0], KC_S[1], 1.2), 24, subject="KC")
    # L15 Wayne: respect the journey
    pose_to(WAY, St("L15") + 4, "arms_wide", 5)
    Cam.shot(St("L15"), St("L16"), (SX + 0.9, -0.1, 1.5), (WAY_S[0], WAY_S[1], 1.4), 28, subject="Wayne")
    # L16 Michael ducks behind the open lobby-door slab (book still in hand), peeking east
    faces.expr("Michael", St("L16"), En("L16") + 4, 5, 2)
    turn(MIK, St("L16") - 26, St("L16") - 20, yb(MIK_S), 90)                     # face east first (arms clear of the slab)
    glide(MIK, St("L16") - 19, St("L16") - 6, MIK_HIDE, yaw1=90)
    pose_to(MIK, St("L16") - 2, "notepad", 4, Torso=(-10, 0, 0))
    Cam.shot(St("L16"), St("L17"), (SX - 0.7, 0.15, 1.45), (MIK_HIDE[0], MIK_HIDE[1], 1.35), 26, subject="Michael")
    # Wayne heads back up the stairs (out of everyone's way)
    stair_walk(WAY, En("L16"), En("L16") + 60, WAY_S[1], LANDING[1])
    # L17 KC: "forget the lore!" -> rips the extinguisher off the wall, throws it
    faces.expr("KC", St("L17"), DEANIN, 4, 2)
    walk(KC, St("L17") - 2, GRAB - 4, KC_S, EXT_P, cycle=10, swing=36)
    turn(KC, GRAB - 4, GRAB - 1, yaw_to(*KC_S, *EXT_P), 0)
    pose_to(KC, GRAB, "neutral", 3, ArmR=(-80, -6, 0))
    if wall_can:
        hide(wall_can, GRAB, True)
    hide(hand_can, GRAB, False)                                  # it's in his hand from the grab frame on, never two cans
    turn(KC, GRAB + 2, THROW - 4, 0, yb(EXT_P))
    pose_to(KC, THROW - 3, "neutral", 4, ArmR=(-170, -20, 0))   # wind up
    pose_to(KC, THROW + 1, "neutral", 2, ArmR=(-60, -10, 0))    # release
    hide(hand_can, THROW, True); hide(fly_can, THROW, False)
    bpy.context.scene.frame_set(THROW)
    rel = KC.hand("R").matrix_world.translation.copy()
    tgt = Vector((BX, BY - 0.45, 2.65))
    for i in range(0, HIT - THROW + 1):
        t = i / max(1, HIT - THROW)
        p = rel.lerp(tgt, t); p.z += 0.4 * math.sin(math.pi * t)
        key(fly_can, "location", THROW + i, tuple(p), 'LINEAR'); key(fly_can, "rotation_euler", THROW + i, (i * 0.5, i * 0.3, 0), 'LINEAR')
    hide(fly_can, HIT, True)
    Cam.shot(St("L17"), THROW - 4, (SX + 0.3, 0.1, 1.5), (EXT_P[0], EXT_P[1] - 0.3, 1.2), 22, subject="KC", ots=True)
    Cam.shot(THROW - 4, St("L18"), (WIDE[0], WIDE[1], 2.3), (SX - 0.5, 0.6, 1.5), 17)
    # HIT: foam explosion, the boss shrinks back into the floor, strobes stop
    roar(HIT, 20)
    p0 = Vector((BX, BY - 0.45, 2.6))
    for k, fo in enumerate(foam):
        hide(fo, HIT, False)
        d = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-0.3, 1))).normalized() * rr.uniform(0.3, 1.6)
        key(fo, "location", HIT, tuple(p0), 'BEZIER'); key(fo, "scale", HIT, (0.2,) * 3, 'BEZIER')
        key(fo, "location", HIT + 8, tuple(p0 + d), 'BEZIER'); key(fo, "scale", HIT + 8, (rr.uniform(1.2, 2.2),) * 3, 'BEZIER')
        land = (min(S3.S_X1 - 0.3, max(S3.S_X0 + 0.3, p0.x + d.x * 1.3)), min(S3.S_Y1 - 0.3, max(S3.S_Y0 + 0.3, p0.y + d.y * 1.3)), 0.08)
        key(fo, "location", HIT + 40, land, 'CONSTANT'); key(fo, "scale", HIT + 40, (rr.uniform(0.9, 1.6),) * 3, 'CONSTANT')
    for k, sm in enumerate(smoke):
        hide(sm, HIT + 4, False); hide(sm, HIT + 90, True)
        key(sm, "scale", HIT + 4, (0.3,) * 3, 'BEZIER'); key(sm, "scale", HIT + 80, (3.0,) * 3, 'LINEAR')
    L18E = En("L18")
    boss_state(HIT + 6, 0.0, 1.0); boss_state(L18E, -3.4, 0.4, 'CONSTANT')
    hide(boss["root"], L18E, True)
    for e in embers:
        hide(e, L18E, True)
    Cam.shot(St("L18"), DEANIN - 3, (WIDE[0], WIDE[1], 2.3), (SX - 0.4, 0.6, 1.4), 17, (WIDE[0] - 0.1, WIDE[1] + 0.05, 2.3), (SX - 0.4, 0.3, 1.2), 17)
    Cam.shake(HIT, HIT + 24, 0.07, 9)
    # foam on everybody (little blobs on heads), noclip
    fm = bpy.data.materials.get("FoamWhite") or mat("FoamWhite", (0.97, 0.97, 0.98), rough=0.9)
    for who, a in (("KC", KC), ("Mir", MIR), ("Michael", MIK)):
        for k in range(3):
            b_ = sphere(f"{who}_FoamBlob{k}", fx, 0.07, (rr.uniform(-0.12, 0.12), rr.uniform(-0.05, 0.08), 0.36 + rr.uniform(0, 0.05)), fm, a["Head"])
            b_["noclip"] = True; hide(b_, 1, True); hide(b_, HIT + 10, False)
    # KC steps back to the middle, Mir moves out of the Dean's way (both done before the hallway door opens)
    walk(KC, HIT + 30, DEANIN - 10, EXT_P, KC_END)
    turn(KC, DEANIN - 9, DEANIN - 4, yaw_to(*EXT_P, *KC_END), 90)
    walk(MIR, HIT + 20, DEANIN - 14, MIR_S, MIR_END)
    turn(MIR, DEANIN - 13, DEANIN - 8, yaw_to(*MIR_S, *MIR_END), yaw_to(*MIR_END, *DEAN_STOP))
    # L19 the Dean storms in through the hallway door, points at the taped poster
    hide(DEAN["Root"], DEANIN - 6, False)
    if hd_h:
        door(hd_h, DEANIN, St("L20") + 6, angle=-90)      # bursts open, swings shut once he has stormed past its arc
    HD_IN = (S3.HALL_DOOR_X, S3.S_Y0 + 0.5)
    walk(DEAN, DEANIN, DEANIN + 20, (S3.HALL_DOOR_X, S3.S_Y0 - 1.4), HD_IN, cycle=14, swing=34)
    walk(DEAN, DEANIN + 21, DEANIN + 36, HD_IN, DEAN_STOP, cycle=14, swing=34)
    faces.expr("Dean", DEANIN, END, 4, 4)
    POSTER = (SX + 0.1, S3.S_Y0)
    turn(DEAN, DEANIN + 38, DEANIN + 44, yaw_to(*HD_IN, *DEAN_STOP), yaw_to(*DEAN_STOP, *KC_END))   # at the crew first
    TAPE = T(62.1)                                                                            # "...unapproved tape"
    turn(DEAN, TAPE - 6, TAPE, yaw_to(*DEAN_STOP, *KC_END), yaw_to(*DEAN_STOP, *POSTER))
    pose_to(DEAN, TAPE + 4, "point_R", 5, ArmR=(-85, 10, 0))
    for who in ("KC", "Mir", "Michael"):
        faces.expr(who, DEANIN, END, 5, 6)
    Cam.shot(DEANIN - 3, DEANIN + 30, (SX + 2.2, 0.0, 1.6), (SX + 1.3, -1.5, 1.5), 22)
    Cam.shot(DEANIN + 30, St("L20"), (SX - 0.7, 0.4, 1.6), (SX + 1.0, -1.2, 1.5), 24, subject="Dean", ots=True)
    # L20 the Dean leans into KC's face (profile two-shot)
    pose_to(DEAN, St("L20") - 24, "neutral", 4)                                  # arm down before he turns
    turn(DEAN, St("L20") - 22, St("L20") - 18, yaw_to(*DEAN_STOP, *POSTER), yaw_to(*DEAN_STOP, *DEAN_END))
    walk(DEAN, St("L20") - 17, St("L20") - 2, DEAN_STOP, DEAN_END, cycle=12, swing=30)
    turn(DEAN, St("L20") - 1, St("L20") + 3, yaw_to(*DEAN_STOP, *DEAN_END), -90)
    pose_to(DEAN, St("L20") + 6, "lean_in", 5, ArmR=(-70, 10, 0))
    Cam.shot(St("L20"), St("L21"), (S3.S_X0 + 1.4, 0.1, 1.6), (SX - 0.1, -0.9, 1.5), 24, subject="Dean", ots=True)
    # L21 VO wide: foam-covered crew, Mir's thumbs up
    L21CAM = (SX + 0.6, 2.2)
    turn(MIR, St("L21") + 2, St("L21") + 8, yaw_to(*MIR_END, *DEAN_STOP), yaw_to(*MIR_END, *L21CAM))   # turns to us
    pose_to(MIR, St("L21") + 14, "neutral", 5, ArmR=(-155, -15, 0))   # thumbs up, raised high (clear of the Dean)
    faces.expr("Mir", St("L21"), END, 2, 3)
    Cam.shot(St("L21"), END, (L21CAM[0], L21CAM[1], 2.4), (SX - 0.1, -0.7, 1.0), 18)

    # ---------------------------------------------------------------- render cost: hide the set we're not in
    def under_can(o):
        while o:
            if o.name == "WallExt_Can":
                return True
            o = o.parent
        return False
    lobby_objs = [o for n in ("Set_Lobby", "Light_Lobby") for o in bpy.data.collections[n].all_objects]
    stair_objs = [o for n in ("Set_Stair", "Light_Stair") for o in bpy.data.collections[n].all_objects if not under_can(o)]
    def vis(objs, ranges):
        for o in objs:
            o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
            for a_, b_ in ranges:
                o.hide_render = False; o.keyframe_insert("hide_render", frame=a_)
                o.hide_render = True; o.keyframe_insert("hide_render", frame=b_)
    vis(lobby_objs, [(CO, STAIR0), (MELT0, St("L11"))])
    vis(stair_objs, [(1, CO), (STAIR0, MELT0), (St("L11"), END + 1)])
    for o in sc.objects:
        if o.type == "LIGHT" and o.data.type == "AREA" and o.name not in ("LobbyFill", "StairFill"):
            o.data.use_shadow = False
    ee = sc.eevee
    ee.use_raytracing = False
    if hasattr(ee, "use_fast_gi"): ee.use_fast_gi = False
    for attr, v in (("shadow_ray_count", 1), ("shadow_step_count", 4), ("shadow_resolution_scale", 0.5)):
        if hasattr(ee, attr): setattr(ee, attr, v)
    sc["fast_samples"] = 6
    faces.finalize()
    sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "ep03.blend"))
    log.write(f"ok frames 1..{END}\n")
except Exception:
    log.write(traceback.format_exc())
log.close()
