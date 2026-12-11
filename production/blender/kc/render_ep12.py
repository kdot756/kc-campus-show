"""Render-only batching and two Snow Day cover angles."""

import bpy
from mathutils import Vector

from . import anim as A
from .render_ep09 import batch_sets
from .sets import area
from .sets_ep09 import aim
from .util import coll


def batch_scenery(scene):
    batch_sets(scene,(
        ("exterior","01 Miller Hall · Oakridge State",lambda ob: ob.parent is None),
        ("lobby","02 Miller Hall · main lobby",lambda ob: ob.parent is None),
        ("snow","03 Snowbanks",lambda ob: True),
    ))


def cover(scene,folder,still):
    mir=bpy.data.objects["Mir_Root"]
    mir.animation_data_clear()
    mir.location=(.24,.42,.014)
    mir.rotation_euler=A.rad((0,0,-5))
    body=bpy.data.objects["Mir · R6 animation rig"]
    body.animation_data_clear()
    look={"Torso":(7,0,-10),"Head":(-11,-9,6),"RightArm":(-21,25,4),"LeftArm":(-56,-37,-6)}
    for bone in body.pose.bones:
        bone.rotation_euler=A.rad(look.get(bone.name,(0,0,0)))
    for name in ("LegL","LegR"):
        obj=bpy.data.objects[f"Mir_{name}"]
        obj.animation_data_clear()
        obj.location.z=.60
    for name,index in (("Mir_Eyes",5),("Mir_Mouth",5)):
        tree=bpy.data.materials[name].node_tree
        tree.animation_data_clear()
        tree.nodes["Idx"].outputs[0].default_value=index
    drone=bpy.data.objects["Meteorology club heat drone"]
    drone.animation_data_clear()
    drone.location=(.48,1.68,2.49)
    drone.rotation_euler=A.rad((21,-14,-18))
    light=coll("Cover front key")
    fill=area(light,"Light on Mir and the icy drone",(-1.6,-1.45,2.98),(0,0,0),183,3.75,(.89,.95,1.0))
    aim(fill,(.3,.54,1.48))
    fill.data.use_shadow=False
    camera=scene.camera
    camera.rotation_mode="QUATERNION"
    for label,position,target,lens in (
        ("A",(-.37,-3.21,1.47),(.19,.90,1.72),39),
        ("B",(-2.84,-4.65,1.48),(.31,2.34,2.38),33),
    ):
        camera.location=position
        camera.rotation_quaternion=(Vector(target)-camera.location).to_track_quat("-Z","Y")
        camera.data.lens=lens
        bpy.context.view_layer.update()
        still(folder/f"raw-{label}.png")
