"""The confiscated horn, attendance clipboard, and three Class of '84 ghosts."""

import math
import random

import bpy

from . import props, props_ep02, rig
from .sets_ep04 import color
from .sets_ep06 import label
from .util import box, cyl, emit_mat, empty


def horn(col, parent=None, loc=(0, 0, 0)):
    root = empty("Confiscated Megaphone", col, loc, parent)
    brass = color("Horn Aged Brass", "b68536", metal=.68, rough=.34)
    brass_edge = color("Horn Brass Rim", "e9bc61", metal=.63, rough=.25)
    black = color("Horn Grips", "2d2d23", rough=.67)
    dark = color("Horn Interior", "55441e", metal=.50, rough=.48)
    tape = color("Horn Hazard Yellow", "e5b630", rough=.53)
    button = color("Horn Red Trigger", "ba4437")
    # A hollow flared shell. The axis is -Y and the grip is centred on the origin.
    profile = ((.098,.143), (.094,.076), (.103,.016), (.150,-.105), (.220,-.279),
               (.220,-.300), (.202,-.301), (.195,-.282), (.137,-.118), (.081,.045), (.074,.113))
    sides, vertices, faces = 40, [], []
    for radius, y in profile:
        for i in range(sides):
            theta = math.tau*i/sides
            vertices.append((radius*math.cos(theta), y, .214+radius*math.sin(theta)))
    for row in range(len(profile)):
        loop = row*sides
        next_loop = ((row+1) % len(profile))*sides
        for i in range(sides):
            j = (i+1) % sides
            faces.append((loop+i, loop+j, next_loop+j, next_loop+i))
    mesh = bpy.data.meshes.new("Megaphone Shell")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    body = bpy.data.objects.new("Brass Megaphone Bell", mesh)
    col.objects.link(body)
    body.parent = root
    for mat in (brass, brass_edge, dark):
        mesh.materials.append(mat)
    for poly in mesh.polygons:
        strip = poly.index // sides
        poly.material_index = 1 if strip in (4, 5, 6) else 2 if strip > 6 else 0
        poly.use_smooth = True
    box("Megaphone Pistol Grip", col, (.092,.112,.215), (0,.026,.027), black, root, bevel=.028, rot=(.15,0,0))
    cyl("Megaphone Backplate", col, .091, .044, (0,.153,.214), black, root, axis="Y", verts=32, bevel=.007)
    cyl("Megaphone Driver", col, .049, .060, (0,.045,.214), dark, root, axis="Y", verts=24)
    box("Megaphone Trigger", col, (.061,.062,.034), (0,-.049,.116), button, root, bevel=.011)
    for y, radius in ((-.073, .142), (-.159,.178)):
        band = [(radius*math.sin(i*math.tau/64), y+.014*math.sin(2*i*math.tau/64),
                 .214+radius*math.cos(i*math.tau/64)) for i in range(64)]
        props_ep02._tube(f"Hazard Tape Band {y}", col, band, .014, tape, root, cyclic=True)
        for i in range(8):
            theta = i*math.tau/8+.16
            box(f"Hazard Mark {y} {i}", col, (.017,.030,.005),
                ((radius+.015)*math.sin(theta),y+.014*math.sin(2*theta),.214+(radius+.015)*math.cos(theta)),
                black, root, bevel=.001, rot=(0,theta,.35))
    return root


def clipboard(col):
    root = empty("Attendance Clipboard", col)
    wood = props.wood("Clipboard Walnut", rig.srgb("806042"))
    paper = color("Attendance Paper", "f9ebc5", rough=.80)
    rule = color("Attendance Rule", "8a9691", rough=.85)
    ink = color("Attendance Ink", "2b3937", rough=.79)
    spirit = color("Attendance Cyan Ink", "187989", emission=(.0,.065,.09), strength=.14)
    steel = color("Clipboard Spring Clip", "a8b7be", metal=.53, rough=.30)
    box("Clipboard Wood", col, (.425,.602,.030), (0,0,0), wood, root, bevel=.013)
    box("Attendance Sheet", col, (.368,.527,.004), (0,.008,.018), paper, root, bevel=.002)
    box("Clipboard Clip", col, (.183,.062,.026), (0,.254,.031), steel, root, bevel=.008)
    label(col, "Attendance Header", "FLOOR MEETING", (0,.193,.022), .032, ink, root)
    label(col, "Attendance Name Header", "NAME", (-.149,.126,.023), .022, ink, root, align="LEFT")
    label(col, "Attendance Date Header", "ROOM", (.117,.126,.023), .022, ink, root)
    names = ("KC", "Mir", "Michael", "Dave ’84", "Andre ’84", "Tina ’84", "Lyle ’84",
             "Jules ’84", "Rico ’84", "Rae ’84", "Carl ’84", "Pat ’84")
    signatures = []
    for i, name in enumerate(names):
        y = .106 - i*.026
        box(f"Attendance Rule {i+1}", col, (.335,.0015,.0008), (0,y-.013,.022), rule, root, bevel=0)
        label(col, f"Attendance Number {i+1}", str(i+1), (-.152,y,.023), .0155, ink, root, align="LEFT")
        sig = label(col, f"Attendance Signature {i+1}", name.replace("’", "'"), (-.100,y,.026), .023,
                    ink if i < 3 else spirit, root, rotation=(0,0,.024*math.sin(i*1.7)), align="LEFT")
        label(col, f"Attendance Room {i+1}", str(211+i) if i < 3 else "-", (.116,y,.024),
              .019, ink, root)
        signatures.append(sig)
    tallies = [label(col,f"Attendance Tally {n}",f"TOTAL: {n}",(.01,-.225,.027),.040 if n==12 else .034,
                     ink if n==3 else spirit,root) for n in range(3,13)]
    return root, signatures, tallies


def pen(col):
    root = empty("Sign-In Pen", col)
    azure = color("Pen Enamel", "087c9e", metal=.23)
    steel = color("Pen Tip", "ebebe3", metal=.39)
    cyl("Pen Barrel", col, .014, .168, (0,0,.106), azure, root, verts=14, bevel=.003)
    cyl("Pen Tip", col, .004, .027, (0,0,.013), steel, root, verts=10, r2=.013)
    return root


def ghost(name, variant, col):
    designs = (
        ("afro","wayne","0b5172","8cf7f1","19accb","74e8ea","155679"),
        ("bedhead","toby","395c82","83e6ef","3c96be","adfeeb","20729b"),
        ("lowcut","mir","225a76","8decfb","498cba","95cde1","225883"),
    )
    hair, face, hair_color, skin, jacket, trim, pants = designs[variant]
    rig.SKIN[name] = rig.srgb(skin)
    rig.CAST[name] = dict(face=face, hair=hair, hair_col=rig.srgb(hair_color), shirt=rig.srgb("e1ffec"),
                         jacket=rig.srgb(jacket), jacket_trim=rig.srgb(trim), sleeves="long",
                         pants=rig.srgb(pants), pants_kind="canvas", pants_len="long",
                         shoes=rig.srgb("85eeed"), sole=rig.srgb("2d7c9d"))
    actor = rig.build(name, col, seed=81+variant)
    collection = actor["Root"].users_collection[0]
    headband = color(f"{name} Track Headband", "a6ffec", rough=.71)
    band_trim = color(f"{name} Headband Stripe", "344aa2", rough=.66)
    if variant < 2:
        for i, (z,h,material) in enumerate(((.249,.020,band_trim),(.275,.031,headband),(.299,.013,band_trim))):
            cyl(f"{name} Headband {i}", collection, .223+.003*(i==1), h, (0,-.008,z), material, actor["Head"], verts=32)
    for ob in actor["Root"].children_recursive:
        if ob.type != "MESH":
            continue
        if "Afro" in ob.name:
            ob.location.z += .048
        ob["actor"] = name
        if "Face" in ob.name:
            continue
        for mat in ob.data.materials:
            if mat.get("ghost_surface"):
                continue
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            base = mat.diffuse_color
            bsdf.inputs["Emission Color"].default_value = (base[0]*.22+.003, base[1]*.53+.075, base[2]*.71+.16, 1)
            edge = mat.node_tree.nodes.new("ShaderNodeFresnel")
            edge.inputs["IOR"].default_value = 1.29
            rim = mat.node_tree.nodes.new("ShaderNodeMapRange")
            rim.inputs["To Min"].default_value = .57 if variant == 0 else .46
            rim.inputs["To Max"].default_value = 1.72
            mat.node_tree.links.new(edge.outputs["Fac"], rim.inputs["Value"])
            mat.node_tree.links.new(rim.outputs["Result"], bsdf.inputs["Emission Strength"])
            opacity = mat.node_tree.nodes.new("ShaderNodeMapRange")
            opacity.inputs["To Min"].default_value = .77 if variant == 0 else .69
            opacity.inputs["To Max"].default_value = .98
            mat.node_tree.links.new(edge.outputs["Fac"], opacity.inputs["Value"])
            mat.node_tree.links.new(opacity.outputs["Result"], bsdf.inputs["Alpha"])
            mat.surface_render_method = "BLENDED"
            if hasattr(mat, "use_transparency_overlap"):
                mat.use_transparency_overlap = False
            mat["ghost_surface"] = True
    return actor


def particles(col, name, loc, count=19, seed=84):
    root = empty(name, col, loc)
    teal = emit_mat("Ghost Fleck Mint", (.09,.94,1), 2.7)
    pale = emit_mat("Ghost Fleck Ice", (.42,1,1), 3.35)
    rng = random.Random(seed)
    for i in range(count):
        size = rng.uniform(.012,.037)
        dot = box(f"{name} Fleck {i}", col, (size,size,size),
                  (rng.uniform(-.58,.58),rng.uniform(-.29,.29),rng.uniform(-.5,.5)),
                  teal if i % 3 else pale, root, bevel=.002, rot=(.42,-.29,i*.58))
        dot["noclip"] = True
    return root
