"""Shared helpers for the KC Campus Show Blender build: materials, rounded boxes, cylinders, empties, collections.
All units are meters; Z is up; a thing's front faces -Y (Blender's front view)."""
import bpy, bmesh, math
from mathutils import Vector, Matrix


def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c


def mat(name, rgb, rough=0.5, emission=None, strength=3.0, metal=0.0, alpha=1.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emission is not None:
        b.inputs["Emission Color"].default_value = (*emission, 1)
        b.inputs["Emission Strength"].default_value = strength
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        m.surface_render_method = 'BLENDED'
    m.diffuse_color = (*rgb, 1)
    return m


def emit_mat(name, rgb, strength=4.0):
    """Pure emission (screens, lights, glow)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.name = "Emission"
    em.inputs["Color"].default_value = (*rgb, 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def _link(ob, col):
    col.objects.link(ob)
    return ob


def empty(name, col, loc=(0, 0, 0), parent=None, size=0.2):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = size
    e.location = loc
    _link(e, col)
    if parent:
        e.parent = parent
    return e


def box(name, col, size, loc=(0, 0, 0), material=None, parent=None, bevel=0.015, pivot=None, rot=(0, 0, 0)):
    """Box of size (x,y,z) centered at loc. pivot = (x,y,z) offset of the object origin relative to the box center
    (e.g. (0,0,+h/2) puts the origin on the top face, so it rotates from there)."""
    sx, sy, sz = size
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    off = Vector(pivot) if pivot else Vector((0, 0, 0))
    for v in bm.verts:
        v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz)) - off
    bm.to_mesh(me)
    bm.free()
    ob = _link(bpy.data.objects.new(name, me), col)
    ob.location = Vector(loc) + off
    ob.rotation_euler = rot
    if parent:
        ob.parent = parent
    if material:
        me.materials.append(material)
    if bevel and min(size) > bevel * 2.2:
        md = ob.modifiers.new("Bevel", 'BEVEL')
        md.width = bevel
        md.segments = 3
        md.limit_method = 'ANGLE'
        md.harden_normals = False
    for p in me.polygons:
        p.use_smooth = bool(bevel)
    return ob


def cyl(name, col, r, h, loc=(0, 0, 0), material=None, parent=None, axis='Z', verts=20, bevel=0.0, rot=None, r2=None):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r if r2 is None else r2, depth=h)
    if axis == 'X':
        bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(math.pi / 2, 3, 'Y'))
    elif axis == 'Y':
        bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(math.pi / 2, 3, 'X'))
    bm.to_mesh(me)
    bm.free()
    ob = _link(bpy.data.objects.new(name, me), col)
    ob.location = loc
    if rot:
        ob.rotation_euler = rot
    if parent:
        ob.parent = parent
    if material:
        me.materials.append(material)
    for p in me.polygons:
        p.use_smooth = True
    if bevel:
        md = ob.modifiers.new("Bevel", 'BEVEL'); md.width = bevel; md.segments = 2; md.limit_method = 'ANGLE'
    return ob


def sphere(name, col, r, loc=(0, 0, 0), material=None, parent=None, scale=(1, 1, 1), segs=16):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=max(8, segs // 2), radius=r)
    bm.to_mesh(me)
    bm.free()
    ob = _link(bpy.data.objects.new(name, me), col)
    ob.location = loc
    ob.scale = scale
    if parent:
        ob.parent = parent
    if material:
        me.materials.append(material)
    for p in me.polygons:
        p.use_smooth = True
    return ob


def plane(name, col, w, h, loc=(0, 0, 0), material=None, parent=None, rot=(math.pi / 2, 0, 0)):
    """Vertical plane w x h facing -Y by default."""
    me = bpy.data.meshes.new(name)
    hw, hh = w / 2, h / 2
    me.from_pydata([(-hw, -hh, 0), (hw, -hh, 0), (hw, hh, 0), (-hw, hh, 0)], [], [(0, 1, 2, 3)])
    me.uv_layers.new()
    for i, uv in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        me.uv_layers[0].data[i].uv = uv
    ob = _link(bpy.data.objects.new(name, me), col)
    ob.location = loc
    ob.rotation_euler = rot
    if parent:
        ob.parent = parent
    if material:
        me.materials.append(material)
    return ob


def fabric(name, rgb, kind="knit", rough=0.8):
    """Roblox clothing-texture look: base color with a fine woven/knit bump and slight color variation."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    scale = {"knit": 260, "denim": 180, "canvas": 220, "fuzz": 90, "leather": 60}[kind]
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 2
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25 if kind != "fuzz" else 0.6
    if kind == "denim":
        wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 140; wv.bands_direction = 'DIAGONAL'
        nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
        mx = nt.nodes.new("ShaderNodeMath"); mx.operation = 'ADD'
        nt.links.new(wv.outputs["Fac"], mx.inputs[0]); nt.links.new(nz.outputs["Fac"], mx.inputs[1])
        nt.links.new(mx.outputs[0], bump.inputs["Height"])
    else:
        nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    # tiny color variation so flat colors don't look like plastic
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*[c * 0.9 for c in rgb], 1)
    ramp.color_ramp.elements[1].color = (*[min(1, c * 1.08) for c in rgb], 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    m.diffuse_color = (*rgb, 1)
    return m


def part(name, col, size, center, mats, assign, parent=None, cuts_x=(), cuts_z=(), bevel=0.02, pivot=None, cuts_y=()):
    """A body part box (Roblox limb/torso) cut by planes at the given local x / z values (relative to the box
    center) and painted per face: assign(face_center_local, normal) -> material index into mats.
    No overlapping shells: clothing is painted onto the part like a Roblox Shirt/Pants texture."""
    sx, sy, sz = size
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
    for z in cuts_z:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z), plane_no=(0, 0, 1))
    for x in cuts_x:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(x, 0, 0), plane_no=(1, 0, 0))
    for y in cuts_y:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, y, 0), plane_no=(0, 1, 0))
    off = Vector(pivot) if pivot else Vector((0, 0, 0))
    for f in bm.faces:
        f.material_index = assign(f.calc_center_median(), f.normal)
        f.smooth = True
    for v in bm.verts:
        v.co -= off
    bm.to_mesh(me)
    bm.free()
    for m_ in mats:
        me.materials.append(m_)
    ob = _link(bpy.data.objects.new(name, me), col)
    ob.location = Vector(center) + off
    if parent:
        ob.parent = parent
    if bevel:
        md = ob.modifiers.new("Bevel", 'BEVEL'); md.width = bevel; md.segments = 3; md.limit_method = 'ANGLE'
    return ob


def face_material(name, images, idx_name="Idx"):
    """Transparent decal material that shows images[k] when its value node `idx_name` == k (keyframe it,
    constant interpolation). Used for the drawn Roblox faces."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.surface_render_method = 'DITHERED'
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    val = nt.nodes.new("ShaderNodeValue"); val.name = idx_name; val.outputs[0].default_value = 0
    col_sum, a_sum = None, None
    for k, path in enumerate(images):
        img = bpy.data.images.load(path, check_existing=True)
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img; tx.interpolation = 'Cubic'
        cmp = nt.nodes.new("ShaderNodeMath"); cmp.operation = 'COMPARE'; cmp.inputs[1].default_value = k; cmp.inputs[2].default_value = 0.5
        nt.links.new(val.outputs[0], cmp.inputs[0])
        a = nt.nodes.new("ShaderNodeMath"); a.operation = 'MULTIPLY'
        nt.links.new(tx.outputs["Alpha"], a.inputs[0]); nt.links.new(cmp.outputs[0], a.inputs[1])
        cm = nt.nodes.new("ShaderNodeVectorMath"); cm.operation = 'SCALE'
        nt.links.new(tx.outputs["Color"], cm.inputs[0]); nt.links.new(cmp.outputs[0], cm.inputs["Scale"])
        if col_sum is None:
            col_sum, a_sum = cm.outputs[0], a.outputs[0]
        else:
            ca = nt.nodes.new("ShaderNodeVectorMath"); ca.operation = 'ADD'
            nt.links.new(col_sum, ca.inputs[0]); nt.links.new(cm.outputs[0], ca.inputs[1]); col_sum = ca.outputs[0]
            aa = nt.nodes.new("ShaderNodeMath"); aa.operation = 'ADD'
            nt.links.new(a_sum, aa.inputs[0]); nt.links.new(a.outputs[0], aa.inputs[1]); a_sum = aa.outputs[0]
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value = 0.4
    nt.links.new(col_sum, b.inputs["Base Color"])
    nt.links.new(a_sum, b.inputs["Alpha"])
    nt.links.new(b.outputs[0], out.inputs[0])
    return m


def hide_key(ob, frame, hidden):
    """Keyframe visibility (render + viewport) with constant interpolation; applies to children too."""
    for o in [ob] + list(ob.children_recursive):
        o.hide_render = hidden
        o.hide_viewport = hidden
        o.keyframe_insert("hide_render", frame=frame)
        o.keyframe_insert("hide_viewport", frame=frame)
