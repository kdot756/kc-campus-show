"""Render-time environment batching and cover camera placement."""

import bpy
from mathutils import Vector

from . import anim as A
from .render_ep09 import batch_sets
from .sets import area
from .sets_ep09 import aim
from .sets_ep13 import HALL_NAME, ROOM_NAME
from .util import coll


def batch_scenery(scene):
    batch_sets(scene,(
        ("room",ROOM_NAME,lambda o: o.parent is None),
        ("hall",HALL_NAME,lambda o: o.parent is None),
    ))


def cover(scene,folder,still):
    mir=bpy.data.objects["Mir_Root"]
    mir.animation_data_clear()
    mir.location=(.51,4.16,.01)
    mir.rotation_euler=A.rad((0,0,-14))
    rig=bpy.data.objects["Mir · R6 animation rig"]
    rig.animation_data_clear()
    pose={"Torso":(-8,-3,-11),"Head":(-8,5,-6),"RightArm":(-58,27,9),"LeftArm":(-36,-27,5)}
    for bone in rig.pose.bones:
        bone.rotation_euler=A.rad(pose.get(bone.name,(0,0,0)))
    for name,index in (("Mir_Eyes",5),("Mir_Mouth",5)):
        nodes=bpy.data.materials[name].node_tree
        nodes.animation_data_clear()
        nodes.nodes["Idx"].outputs[0].default_value=index
    deco=coll("Cover front soft light")
    key=area(deco,"Cover face key",(1.15,1.99,2.51),(0,0,0),139,3.70,(.94,.97,1))
    aim(key,(.47,4.41,1.28)); key.data.use_shadow=False
    camera=scene.camera
    camera.rotation_mode="QUATERNION"
    for letter,pos,look,lens in (
        ("A",(-.93,1.26,1.49),(-.10,4.83,1.19),26),
        ("B",(-3.08,1.58,1.30),(-.22,4.93,1.26),29),
    ):
        camera.location=pos
        camera.rotation_quaternion=(Vector(look)-camera.location).to_track_quat("-Z","Y")
        camera.data.lens=lens
        bpy.context.view_layer.update()
        still(folder/f"raw-{letter}.png")
