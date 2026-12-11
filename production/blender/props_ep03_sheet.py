"""Headless EP03 review: every prop in a grid, then a true-scale boss hero.

Run locally with run-blender.ps1 -Script props_ep03_sheet.py -TimeoutMin 15.
Writes renders/props_ep03_sheet.png, renders/props_ep03_hero.png,
renders/props_ep03.log and props_ep03_sheet.blend. The saved scene opens on
the full sheet; both cameras and the hero reference block remain available.
No textures, text objects or external assets are used.
"""

import math
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
OUT = os.path.join(HERE, "renders")


def main():
    import bpy
    from mathutils import Vector
    from kc import props_ep03 as p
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
    scene.render.image_settings.color_depth = "8"
    scene.render.film_transparent = False
    scene.render.use_file_extension = True
    scene.render.fps = 24
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = -0.40
    scene.view_settings.gamma = 1
    bpy.context.preferences.filepaths.save_version = 0
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 64

    world = bpy.data.worlds.new("EP03Sheet_World")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.60, 0.66, 0.73, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.45
    scene.world = world
    env = coll("EP03Sheet_Environment")
    normal = coll("EP03Sheet_Props")
    heroes = coll("EP03Sheet_HeroAssets")
    hero_stage = coll("EP03Sheet_HeroStage")
    # Reset collection visibility too, so re-running the script is safe.
    for collection in (env, normal, heroes, hero_stage):
        collection.hide_render = False
        collection.hide_viewport = False
    floor = mat("EP03Sheet_Floor", (0.70, 0.73, 0.75), rough=0.88)
    plinth = mat("EP03Sheet_Plinth", (0.83, 0.85, 0.84), rough=0.65)
    wallpaint = mat("EP03Sheet_Wall", (0.68, 0.72, 0.71), rough=0.83)
    box("EP03Sheet_Floor", env, (200, 200, 0.08), (0, 0, -0.04), floor, bevel=0)

    def display(label, size, location, material=plinth, collection=normal, bevel=0.014):
        ob = box("EP03Sheet_" + label, collection, size, location, material, bevel=bevel)
        ob["solid"] = True
        for polygon in ob.data.polygons:
            polygon.use_smooth = False
        return ob

    def stand(label, x, y, w=1.1, d=0.9, h=0.12):
        display(label, (w, d, h), (x, y, h / 2))
        return h

    def wall(label, x, front_y, w, h, material=wallpaint):
        return display(label, (w, 0.06, h), (x, front_y + 0.03, h / 2), material)

    roots = []

    def keep(root):
        roots.append(root)
        return root

    # Four columns, four rows; all assets stay at their real metre scale.
    # Back row: tall assets. The stairs need 4 m of set clearance.
    door = keep(p.fire_door(normal, "EP03Sheet_FireDoor", (-6.6, 6.5, 0)))
    bpy.data.objects[door["door_hinge"]].rotation_euler.z = math.radians(-24)
    stairs = keep(p.stair_flight(heroes, "EP03Sheet_Stairs", (-2.2, 6.5, 0)))
    boss = p.fire_elemental(heroes, "EP03Sheet_Elemental", (2.2, 6.5, 0))
    keep(boss["root"])
    keep(p.potted_plant(normal, "EP03Sheet_Plant", (6.6, 6.5, 0)))

    # Lobby row: an actual panel-to-laptop cable, plus a second open panel
    # showing the door pivot and independently controlled red LEDs.
    desk = keep(p.front_desk(normal, "EP03Sheet_Desk", (-6.6, 1.7, 0)))
    wall("MailboxWall", -2.2, 2.0, 1.88, 1.85)
    keep(p.mailboxes(normal, "EP03Sheet_Mailboxes", (-2.2, 1.89, 0.45)))
    bpy.data.objects["EP03Sheet_Mailboxes_DoorHinge2_2"].rotation_euler.z = math.radians(-38)
    keep(p.lobby_chair(normal, "EP03Sheet_Chair", (2.2, 1.7, 0), rot_z=-0.12))
    wall("PanelWall", 6.6, 2.10, 2.20, 1.85)
    panel = keep(p.fire_panel(normal, "EP03Sheet_Panel", (6.12, 2.025, 0.80)))
    panel2 = keep(p.fire_panel(normal, "EP03Sheet_PanelB", (7.05, 2.025, 0.80)))
    bpy.data.objects[panel2["door_hinge"]].rotation_euler.z = math.radians(-32)
    bpy.data.materials[panel.name + "_LEDGreen"].node_tree.nodes["Blink"].outputs[0].default_value = 1
    bpy.data.materials[panel.name + "_LEDRed"].node_tree.nodes["Blink"].outputs[0].default_value = 0
    bpy.data.materials[panel2.name + "_LEDGreen"].node_tree.nodes["Blink"].outputs[0].default_value = 0
    bpy.data.materials[panel2.name + "_LEDRed"].node_tree.nodes["Blink"].outputs[0].default_value = 1
    z = stand("TerminalStand", 6.65, 1.06, w=0.90, d=0.56, h=0.76)
    connected = keep(p.laptop(normal, "EP03Sheet_ConnectedLaptop", loc=(6.65, 1.06, z)))
    bpy.context.view_layer.update()
    endpoint_a = bpy.data.objects[panel["port"]].matrix_world.translation.copy()
    endpoint_b = bpy.data.objects[connected.name + "_Port"].matrix_world.translation.copy()
    wire = keep(p.cable(normal, "EP03Sheet_Cable", endpoint_a, endpoint_b, sag=0.15))

    # Small props on plinths. Normal code / Melt=1 / completed geometry swap.
    z = stand("LaptopStand", -6.6, -1.95, w=2.30, d=1.20)
    laptop_a = keep(p.laptop(normal, "EP03Sheet_Laptop", loc=(-7.18, -1.67, z)))
    laptop_b = keep(p.laptop(normal, "EP03Sheet_GlitchLaptop", loc=(-6.02, -1.67, z)))
    keep(p.melted_laptop(normal, "EP03Sheet_MeltedLaptop", (-6.6, -2.21, z)))
    for root, melt in ((laptop_a, 0), (laptop_b, 1), (connected, 0)):
        bpy.data.materials[root["screen_material"]].node_tree.nodes["Melt"].outputs[0].default_value = melt
    z = stand("BinderStand", -2.2, -1.95)
    binder = keep(p.code_book(normal, "EP03Sheet_Binder", loc=(-2.2, -1.95, z + 0.031), rot_z=-0.12))
    wall("SafetyWall", 2.2, -1.60, 2.10, 1.75)
    mount = keep(p.wall_extinguisher(normal, "EP03Sheet_WallExtinguisher", (1.65, -1.714, 0.40)))
    strobe = keep(p.strobe_light(normal, "EP03Sheet_Strobe", (2.75, -1.65, 1.25)))
    bpy.data.materials["StrobeLens"].node_tree.nodes["Flash"].outputs[0].default_value = 0.65
    z = stand("HandCanStand", 2.72, -2.16, w=0.50, d=0.48, h=0.10)
    hand = keep(p.hand_extinguisher(normal, "EP03Sheet_HandExtinguisher", loc=(2.72, -2.16, z + 0.55)))
    wall("PosterWall", 6.6, -1.75, 1.03, 1.23, p.brick_wall_material())
    keep(p.poster_with_tape(normal, "EP03Sheet_Poster", (6.6, -1.754, 0.17)))

    # Front row: all three FX factories, projectile, and both wall materials.
    z = stand("FireFXStand", -6.6, -5.1, w=2.20, d=1.70)
    keep(p.molten_block(normal, "EP03Sheet_Molten", (-7.28, -5.25, z)))
    embers = p.fire_particles(normal, "EP03Sheet_Embers", (-6.35, -5.04, z + 0.08),
                              count=40, radius=0.65, seed=4)
    stand("FoamStand", -2.2, -5.1, w=1.65, d=1.65)
    foam = p.foam_burst(normal, "EP03Sheet_Foam", (-2.2, -5.1, 0.72), count=60, seed=7)
    stand("SmokeStand", 2.2, -5.1, w=1.65, d=1.45)
    smoke = p.smoke_puffs(normal, "EP03Sheet_Smoke", (2.2, -5.1, 0.44), count=12, seed=8)
    display("BrickSample", (0.92, 0.14, 1.12), (6.05, -5.1, 0.56), p.brick_wall_material())
    display("ConcreteSample", (0.92, 0.14, 1.12), (7.15, -5.1, 0.56), p.concrete_material())

    # Hero-only 1.6 m reference block has the cast's ~1.2 m arm-span width.
    reference = display("ReferenceBlock", (1.20, 0.60, 1.60), (1.95, -0.15, 0.80),
                        mat("EP03Sheet_Reference", (0.15, 0.28, 0.34), rough=0.55),
                        hero_stage, bevel=0.018)
    reference["height_m"] = 1.6
    hero_stage.hide_render = True

    def points(objects):
        return [ob.matrix_world @ Vector(corner) for ob in objects if ob.type == "MESH"
                for corner in ob.bound_box]

    def root_bounds(root):
        inverse = root.matrix_world.inverted()
        local = [inverse @ point for point in points(root.children_recursive)]
        return (Vector(tuple(min(v[i] for v in local) for i in range(3))),
                Vector(tuple(max(v[i] for v in local) for i in range(3))))

    # Contract checks run before rendering. They cover the integration points
    # used by sets/animation, not just the existence of meshes in the scene.
    bpy.context.view_layer.update()
    for root in roots:
        assert root.type == "EMPTY", root.name
        assert all(child.name.startswith(root.name) for child in root.children_recursive), root.name
    for ob in list(normal.objects) + list(heroes.objects):
        if ob.type in {"MESH", "CURVE"}:
            assert bool(ob.get("solid")) != bool(ob.get("noclip")), ob.name
            if ob.type == "MESH":
                assert len(ob.data.vertices) and len(ob.data.polygons), ob.name
        assert ob.type != "FONT", ob.name
    assert len(embers) == 40 and len(foam) == 60 and len(smoke) == 12
    assert all(ob.get("noclip") for ob in embers + foam + smoke + boss["flames"])
    assert abs(desk["top_z"] - 1.05) < 1e-6 and abs(desk["desk_z"] - 0.76) < 1e-6
    assert abs(stairs["top_z"] - 1.8) < 1e-6 and stairs["clear_width"] >= 1.6
    landing = bpy.data.objects[stairs.name + "_Landing"]
    assert abs(max((landing.matrix_local @ v.co).z for v in landing.data.vertices) - stairs["top_z"]) < 1e-5
    jambs = [bpy.data.objects[door.name + "_Jamb" + str(i)] for i in range(2)]
    jamb_right_edge = max((jambs[0].matrix_local @ v.co).x for v in jambs[0].data.vertices)
    jamb_left_edge = min((jambs[1].matrix_local @ v.co).x for v in jambs[1].data.vertices)
    assert abs(jamb_left_edge - jamb_right_edge - 1.6) < 1e-5
    assert abs(root_bounds(boss["root"])[1].z - 3.0) < 1e-5
    assert abs(root_bounds(hand)[0].z - hand["bottom_z"]) < 1e-5
    assert abs(root_bounds(binder)[0].z - binder["bottom_z"]) < 1e-5
    assert bpy.data.objects[panel["door_hinge"]].parent == panel
    assert bpy.data.objects[door["door_hinge"]].parent == door
    assert bpy.data.objects[panel["port"]].parent == panel
    assert bpy.data.objects[mount["can"]].parent == mount
    assert bpy.data.objects[mount.name + "_BracketBack"].parent == mount
    assert boss["head"].parent == boss["torso"] and boss["jaw"].parent == boss["head"]
    assert all(boss[key].parent == boss["torso"] for key in ("armR", "armL"))
    assert sum(child.type == "LIGHT" for child in boss["root"].children) == 3
    assert (Vector(wire["a"]) - endpoint_a).length < 1e-5
    assert (Vector(wire["b"]) - endpoint_b).length < 1e-5
    for root in (panel, panel2):
        for color in ("Green", "Red"):
            material = bpy.data.materials[root.name + "_LED" + color]
            assert material.node_tree.nodes["Blink"].bl_idname == "ShaderNodeValue"
            leds = [ob for ob in root.children_recursive if ob.name.startswith(root.name + "_LED")
                    and ob.type == "MESH" and ob.data.materials and ob.data.materials[0] == material]
            assert len(leds) == (12 if color == "Green" else 3)
    assert bpy.data.materials[panel.name + "_LEDRed"] != bpy.data.materials[panel2.name + "_LEDRed"]
    assert bpy.data.materials[laptop_a["screen_material"]] != bpy.data.materials[laptop_b["screen_material"]]
    for root, expected in ((laptop_a, 0), (laptop_b, 1), (connected, 0)):
        material = bpy.data.materials[root["screen_material"]]
        assert material.node_tree.nodes["Melt"].outputs[0].default_value == expected
        assert bpy.data.objects[root["lid"]].parent == root
    assert bpy.data.materials["StrobeLens"].node_tree.nodes["Flash"].bl_idname == "ShaderNodeValue"
    assert bpy.data.objects[door.name + "_Glass"].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value == 0
    assert all(not any(node.bl_idname == "ShaderNodeTexImage" for node in material.node_tree.nodes)
               for material in bpy.data.materials if material.use_nodes)
    assert not any(ob.type == "FONT" for ob in bpy.data.objects)

    def light(label, kind, location, energy, color, size=5):
        data = bpy.data.lights.new("EP03Sheet_" + label, kind)
        data.energy, data.color = energy, color
        if kind == "AREA":
            data.shape, data.size = "DISK", size
        ob = bpy.data.objects.new("EP03Sheet_" + label, data)
        env.objects.link(ob)
        ob.location = location
        ob.rotation_euler = (Vector((0, 0, 0.8)) - ob.location).to_track_quat("-Z", "Y").to_euler()
        return ob

    sun = light("Sun", "SUN", (-7, -10, 14), 1.65, (1.0, 0.92, 0.80))
    sun.data.angle = math.radians(12)
    light("Key", "AREA", (-5, -8, 11), 1700, (1.0, 0.94, 0.84), 9)
    light("Fill", "AREA", (7, 2, 9), 1200, (0.70, 0.83, 1.0), 8)

    def fitted_camera(label, objects, direction, padding=1.12):
        bpy.context.view_layer.update()
        vertices = points(objects)
        lower = Vector(tuple(min(v[i] for v in vertices) for i in range(3)))
        upper = Vector(tuple(max(v[i] for v in vertices) for i in range(3)))
        target = (lower + upper) / 2
        rotation = (-Vector(direction)).to_track_quat("-Z", "Y")
        projected = [rotation.inverted() @ (v - target) for v in vertices]
        left, right = min(v.x for v in projected), max(v.x for v in projected)
        bottom, top = min(v.y for v in projected), max(v.y for v in projected)
        target += rotation @ Vector(((left + right) / 2, (bottom + top) / 2, 0))
        data = bpy.data.cameras.new("EP03Sheet_" + label)
        data.type, data.ortho_scale = "ORTHO", 1
        frame = data.view_frame(scene=scene)
        frame_w = max(v.x for v in frame) - min(v.x for v in frame)
        frame_h = max(v.y for v in frame) - min(v.y for v in frame)
        data.ortho_scale = max((right - left) / frame_w, (top - bottom) / frame_h) * padding
        data.clip_end = 500
        ob = bpy.data.objects.new("EP03Sheet_" + label, data)
        env.objects.link(ob)
        ob.location = target + Vector(direction).normalized() * 35
        ob.rotation_euler = rotation.to_euler()
        return ob

    sheetcam = fitted_camera("SheetCamera", list(normal.objects) + list(heroes.objects), (0.24, -1, 0.80))
    scene.frame_set(1)
    scene.camera = sheetcam
    scene.render.filepath = os.path.join(OUT, "props_ep03_sheet.png")
    bpy.ops.render.render(write_still=True)

    # Reuse the exact boss and stair geometry at scale 1 for the hero view.
    saved = [(root, root.location.copy(), root.rotation_euler.copy()) for root in (stairs, boss["root"])]
    normal.hide_render = True
    hero_stage.hide_render = False
    stairs.location = (-3.20, -0.65, 0)
    boss["root"].location = (0, 0.10, 0)
    herocam = fitted_camera("HeroCamera", list(heroes.objects) + list(hero_stage.objects), (0.38, -1, 0.55), 1.13)
    scene.camera = herocam
    scene.render.filepath = os.path.join(OUT, "props_ep03_hero.png")
    bpy.ops.render.render(write_still=True)

    for root, location, rotation in saved:
        root.location, root.rotation_euler = location, rotation
    normal.hide_render = False
    hero_stage.hide_render = True
    hero_stage.hide_viewport = True
    herocam.hide_set(True)
    scene.camera = sheetcam
    scene.render.filepath = os.path.join(OUT, "props_ep03_sheet.png")
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "props_ep03_sheet.blend"))


if __name__ == "__main__":
    try:
        os.makedirs(OUT, exist_ok=True)
        main()
    except Exception:
        details = traceback.format_exc()
        with open(os.path.join(OUT, "props_ep03.log"), "w", encoding="utf-8") as log:
            log.write(details)
        print(details, flush=True)
        raise
    else:
        with open(os.path.join(OUT, "props_ep03.log"), "w", encoding="utf-8") as log:
            log.write("ok\n")
        print("EP03 prop sheet: ok", flush=True)
