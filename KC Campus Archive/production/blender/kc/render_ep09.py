"""Render the revised episode and its shorter choreography review."""

import json
from collections import defaultdict

import bpy

from . import anim as A


STREET_DETAILS = (
    "Main Street", "Campus crosswalk", "City ", "Storefront", "Upper apartment", "Corner Mart canvas",
    "Crossing", "Distant city", "Skyline", "Campus annex", "Neighboring campus", "Campus hall roof",
    "Campus hall first-floor", "Morning cloud",
)


def batch_scenery(scene):
    """Bake flat-color background meshes together for the render, leaving the saved set editable."""
    batch_sets(scene, (
        ("quad", "02 Oakridge State campus quad", lambda obj: obj.name.startswith(STREET_DETAILS)),
        ("store", "01 Corner Mart", lambda obj: obj.parent and obj.parent.name.startswith("Cooler stock")),
    ))


def batch_sets(scene, groups):
    windows = json.loads(scene["set_windows"])
    for key, label, valid in groups:
        c = bpy.data.collections[label]
        scene.frame_set(windows[key][0][0])
        materials = defaultdict(list)
        for obj in c.objects:
            if obj.type != "MESH" or not valid(obj) or len(obj.data.materials) != 1:
                continue
            material = obj.data.materials[0]
            shader = material.node_tree.nodes.get("Principled BSDF") if material and material.use_nodes else None
            if not shader or shader.inputs["Base Color"].is_linked or shader.inputs["Alpha"].default_value < 1:
                continue
            materials[material].append(obj)
        graph = bpy.context.evaluated_depsgraph_get()
        for material, objects in materials.items():
            if len(objects) < 3:
                continue
            vertices, faces, smooth = [], [], []
            for obj in objects:
                ev = obj.evaluated_get(graph)
                mesh = ev.to_mesh()
                try:
                    n = len(vertices)
                    vertices.extend(ev.matrix_world @ v.co for v in mesh.vertices)
                    faces.extend(tuple(n + i for i in p.vertices) for p in mesh.polygons)
                    smooth.extend(p.use_smooth for p in mesh.polygons)
                finally:
                    ev.to_mesh_clear()
            merged_mesh = bpy.data.meshes.new(f"{label} {material.name}")
            merged_mesh.from_pydata(vertices, [], faces)
            merged_mesh.materials.append(material)
            for polygon, flag in zip(merged_mesh.polygons, smooth):
                polygon.use_smooth = flag
            merged = bpy.data.objects.new(f"Batched {material.name}", merged_mesh)
            c.objects.link(merged)
            for f in sorted({1, *(f for span in windows[key] for f in span if f <= scene.frame_end)}):
                visible = any(a <= f < b for a, b in windows[key])
                A.hide(merged, f, not visible)
            for obj in objects:
                bpy.data.objects.remove(obj, do_unlink=True)
            graph = bpy.context.evaluated_depsgraph_get()


def clips(scene):
    mark = {item.name: item.frame for item in scene.timeline_markers}
    track = next(shot for shot in json.loads(scene.camera["shots"])
                 if shot["subject"] == "Mir" and mark["Dash"] < shot["f0"] < mark["Tornado"])
    return (
        ("Can pickup", mark["Grab"] - 21, mark["Grab"] + 37),
        ("Can drink", mark["Chug"] - 16, mark["Chug"] + 32),
        ("Can toss", mark["Toss"] - 13, mark["Bin"] + 10),
        ("Terry and Maya", mark["Terry"] - 9, mark["Dash"] + 34),
        ("Sprint tracking shot", track["f0"], track["f1"]),
        ("Textbook and landing", mark["Release"] - 17, mark["Landing"] + 31),
        ("Book pickup", mark["Pickup"] - 24, mark["Pickup"] + 28),
        ("Lecture hall entrance", mark["Lecture"], scene.frame_end + 1),
    )


def preview(scene, root, log, intact):
    root.mkdir(parents=True, exist_ok=True)
    plan = []
    batch_scenery(scene)
    scene.render.resolution_percentage = 40
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 92
    scene.eevee.taa_render_samples = 2
    scene.render.use_overwrite = True
    scene.render.use_file_extension = True
    for index, (label, first, until) in enumerate(clips(scene), 1):
        if (until - first) % 2:
            until -= 1
        path = root / f"{index:02d}"
        path.mkdir(exist_ok=True)
        scene.frame_start, scene.frame_end, scene.frame_step = first, until - 2, 2
        scene.render.filepath = str(path / "f")
        log.write(f"{label}, {first}–{until - 2}\n")
        bpy.ops.render.render(animation=True)
        frames = [str(path / f"f{f:04d}.jpg") for f in range(first, until, 2)]
        if any(not intact(path / f"f{f:04d}.jpg") for f in range(first, until, 2)):
            raise ValueError(f"Incomplete motion clips in {label}.")
        plan.append(dict(label=label, first=first, end=until, frames=frames))
    (root / "clips.json").write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
