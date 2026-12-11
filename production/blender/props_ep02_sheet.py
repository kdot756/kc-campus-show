"""Headless EP02 prop library review. Run with run-blender.ps1 -Script this_file.

Only the requested PNGs, log and .blend are written. The saved file opens on
the complete sheet; HeroCamera and its preview staging can be recreated by
running this script. No text objects or texture files are used.
"""

import os
import sys
import math
import random
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)  # parent directory of kc, independent of current directory
sys.dont_write_bytecode = True
OUT = os.path.join(HERE, "renders")


def main():
    import bpy
    from mathutils import Vector
    from kc import props_ep02 as p
    from kc.util import box, mat, coll

    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False
    scene.render.use_file_extension = True
    scene.render.fps = 24
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = -0.25
    scene.view_settings.gamma = 1
    scene.render.image_settings.color_depth = "8"
    bpy.context.preferences.filepaths.save_version = 0
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 64

    world = bpy.data.worlds.new("EP02Sheet_World")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.63, 0.69, 0.76, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.5
    scene.world = world
    env = coll("EP02Sheet_Environment")
    normal = coll("EP02Sheet_Props")
    heroes = coll("EP02Sheet_HeroAssets")
    hero_stage = coll("EP02Sheet_HeroStage")
    floor = mat("EP02Sheet_Floor", (0.73, 0.75, 0.76), rough=0.8)
    plinth = mat("EP02Sheet_Plinth", (0.86, 0.87, 0.85), rough=0.6)
    box("EP02Sheet_Floor", env, (200, 200, 0.08), (0, 0, -0.04), floor, bevel=0)

    def stand(label, x, y, w=1.1, d=0.82):
        ob = box("EP02Sheet_" + label, normal, (w, d, 0.14), (x, y, 0.07), plinth, bevel=0.025)
        for poly in ob.data.polygons:
            poly.use_smooth = False
        return 0.14

    # A true-scale five-column grid. Taller pieces sit behind the low furniture.
    closet = p.storage_closet(normal, "Sheet_Closet", (-5.0, 3.5, 0))
    bpy.data.objects["Sheet_Closet_DoorHinge"].rotation_euler.z = math.radians(-108)
    kitchen = p.kitchenette(normal, "Sheet_Kitchenette", (-2.5, 3.5, 0))
    lamp = p.floor_lamp(normal, "Sheet_Lamp", (0, 3.5, 0))
    files = p.filing_cabinet(normal, "Sheet_Filing", (2.5, 3.5, 0))
    bpy.data.objects["Sheet_Filing_Drawer2"].location.y -= 0.16
    desk = p.metal_desk(normal, "Sheet_Desk", (5.0, 3.5, 0))
    sofa = p.couch(normal, "Sheet_Couch", (-5.0, 1.15, 0))
    chair = p.armchair(normal, "Sheet_Armchair", (-2.5, 1.15, 0), rot_z=-0.10)
    pong = p.ping_pong_table(normal, "Sheet_PingPong", (0, 1.15, 0))
    office = p.office_chair(normal, "Sheet_OfficeChair", (2.5, 1.15, 0), rot_z=-0.15)
    bagseat = p.beanbag(normal, "Sheet_Beanbag", (5.0, 1.15, 0))
    table = p.coffee_table(normal, "Sheet_CoffeeTable", (-5.0, -1.2, 0))
    z = stand("BrokenStand", -2.5, -1.2)
    broken = p.broken_microwave(normal, "Sheet_BrokenMicro", (-2.5, -1.2, z))
    bpy.data.objects["Sheet_BrokenMicro_DoorHinge"].rotation_euler.z = math.radians(-16)
    z = stand("ChainStand", 0, -1.2)
    micro = p.chained_microwave(heroes, "Sheet_ChainedMicro", (0, -1.2, z))
    z = stand("ToolStand", 2.5, -1.2)
    tools = p.tool_bag(normal, "Sheet_ToolBag", (2.5, -1.2, z))
    stick = p.lacrosse_stick(normal, "Sheet_Lacrosse", loc=(5.0, -1.2, 0.30))
    z = stand("MugStand", -5.0, -3.55)
    mug = p.coffee_mug(normal, "Sheet_Mug", loc=(-4.97, -3.55, z + 0.0525))
    z = stand("BookStand", -2.5, -3.55)
    book = p.law_textbook(normal, "Sheet_LawBook", loc=(-2.5, -3.69, z + 0.08), rot_z=-0.15)
    z = stand("ShardsStand", 0, -3.55)
    shards = p.microwave_shards(normal, "Sheet_Debris", (0, -3.55, z + 0.05))
    rr = random.Random(8)
    # Library fragments really start together; only this review script scatters them.
    assert all(tuple(ob.location) == tuple(shards[0].location) for ob in shards)
    for i, ob in enumerate(shards):
        ob.location.x += rr.uniform(-0.42, 0.42)
        ob.location.y += rr.uniform(-0.30, 0.30)
    pulse = p.green_pulse(normal, "Sheet_Pulse", (2.5, -3.55, 0))
    goblins = []
    for i in range(6):
        goblins.append(p.dough_goblin(heroes, f"Sheet_Goblin{i}",
                       (4.54 + (i % 3) * 0.32, -3.96 + (i // 3) * 0.27, 0), seed=i + 1))
    goblins.append(p.dough_goblin(heroes, "Sheet_GoblinBig", (5.0, -3.05, 0), scale=3.5, seed=29))
    for i, g in enumerate(goblins):
        g["jaw"].rotation_euler.x = 0.12 * (i % 3)
    bread = p.crumbs(normal, "Sheet_Crumbs", (5.0, -3.55, 0.014))
    for ob in bread:
        ob.location.x += rr.uniform(-0.56, 0.56)
        ob.location.y += rr.uniform(-0.42, 0.42)

    # Debris rests on the display surface after its random rotations.
    for objects, surface in ((shards, z), (bread, 0.0)):
        for ob in objects:
            rotation = ob.rotation_euler.to_matrix()
            low = min((rotation @ v.co).z for v in ob.data.vertices)
            ob.location.z = surface - low

    # Check the integration contract before spending time on rendering.
    roots = [closet, kitchen, lamp, files, desk, sofa, chair, pong, office,
             bagseat, table, broken, micro, tools, stick, mug, book, pulse]
    roots.extend(g["root"] for g in goblins)
    for root in roots:
        assert root.type == "EMPTY", root.name
        assert all(ob.name.startswith(root.name) for ob in root.children_recursive), root.name
    assert len(shards) == 40 and len(bread) == 30
    assert abs(pong["top_z"] - 0.76) < 1e-6
    assert tuple(closet["inside"]) == (0.0, 0.02, 0.04)
    assert bpy.data.objects["Sheet_ChainedMicro_DoorHinge"].parent == micro
    assert bpy.data.objects["Sheet_ChainedMicro_Start"].parent == micro
    chainroot = bpy.data.objects["Sheet_ChainedMicro_Chains"]
    assert chainroot.parent == micro and micro["chain_links"] >= 80
    assert sum("_Link" in o.name for o in chainroot.children) == micro["chain_links"]
    assert bpy.data.materials["MicroScreen"].node_tree.nodes["Glitch"].bl_idname == "ShaderNodeValue"
    assert bpy.data.materials["GreenPulse"].node_tree.nodes["Fade"]
    for i in range(4):
        assert bpy.data.objects[f"Sheet_Filing_Drawer{i}"].parent == files
    for g in goblins:
        assert len(g["legs"]) == 4 and g["body"].parent == g["root"]
        assert g["jaw"].parent == g["root"]
        assert all(leg.parent == g["root"] for leg in g["legs"])
    assert not any(ob.type == "FONT" for ob in bpy.data.objects)

    def light(label, kind, location, energy, color, size=5):
        data = bpy.data.lights.new("EP02Sheet_" + label, kind)
        data.energy = energy
        data.color = color
        if kind == "AREA":
            data.shape = "DISK"
            data.size = size
        ob = bpy.data.objects.new("EP02Sheet_" + label, data)
        env.objects.link(ob)
        ob.location = location
        ob.rotation_euler = (Vector((0, 0, 0.5)) - ob.location).to_track_quat("-Z", "Y").to_euler()
        return ob

    sun = light("Sun", "SUN", (-6, -8, 12), 2.1, (1.0, 0.90, 0.75))
    sun.data.angle = math.radians(12)
    light("Key", "AREA", (-3, -6, 10), 1600, (1.0, 0.94, 0.85), 8)
    light("Fill", "AREA", (6, 1, 7), 1100, (0.69, 0.83, 1.0), 7)

    def camera(label, location, target, ortho):
        data = bpy.data.cameras.new("EP02Sheet_" + label)
        data.type = "ORTHO"
        data.ortho_scale = ortho
        data.clip_end = 300
        ob = bpy.data.objects.new("EP02Sheet_" + label, data)
        env.objects.link(ob)
        ob.location = location
        ob.rotation_euler = (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()
        return ob

    sheetcam = camera("SheetCamera", (4.8, -17.5, 14.2), (0, 0, 0.35), 15.7)
    herocam = camera("HeroCamera", (1.6, -3.8, 1.95), (0, -0.02, 0.23), 2.72)
    box("EP02Sheet_HeroPlinth", hero_stage, (0.85, 0.66, 0.10), (-0.57, 0.15, 0.05), plinth, bevel=0.025)
    hero_stage.hide_render = True
    scene.frame_set(1)
    scene.camera = sheetcam
    bpy.context.view_layer.update()
    scene.render.filepath = os.path.join(OUT, "props_ep02_sheet.png")
    bpy.ops.render.render(write_still=True)

    # Reuse the same seven creatures and appliance at their actual scales.
    positions = [(ob, ob.location.copy(), ob.rotation_euler.copy()) for ob in [micro] + [g["root"] for g in goblins]]
    normal.hide_render = True
    hero_stage.hide_render = False
    micro.location = (-0.57, 0.15, 0.10)
    for i, g in enumerate(goblins[:6]):
        g["root"].location = (-0.94 + i * 0.355, -0.65 + 0.065 * (i % 2), 0)
        g["root"].rotation_euler.z = math.radians((i - 2.5) * 4)
    goblins[-1]["root"].location = (0.56, 0.22, 0)
    goblins[-1]["root"].rotation_euler.z = math.radians(-8)
    scene.camera = herocam
    bpy.context.view_layer.update()
    scene.render.filepath = os.path.join(OUT, "props_ep02_hero.png")
    bpy.ops.render.render(write_still=True)

    for ob, pos, rot in positions:
        ob.location = pos
        ob.rotation_euler = rot
    normal.hide_render = False
    hero_stage.hide_render = True
    hero_stage.hide_viewport = True
    herocam.hide_set(True)
    scene.camera = sheetcam
    scene.render.filepath = os.path.join(OUT, "props_ep02_sheet.png")
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "props_ep02_sheet.blend"))


if __name__ == "__main__":
    try:
        os.makedirs(OUT, exist_ok=True)
        main()
    except Exception:
        details = traceback.format_exc()
        with open(os.path.join(OUT, "props_ep02.log"), "w", encoding="utf-8") as log:
            log.write(details)
        print(details, flush=True)
        raise
    else:
        with open(os.path.join(OUT, "props_ep02.log"), "w", encoding="utf-8") as log:
            log.write("ok\n")
        print("EP02 prop sheet: ok", flush=True)
