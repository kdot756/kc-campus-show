"""Render-only plaza batching and review camera work."""

import bpy
from mathutils import Vector

from .render_ep09 import batch_sets
from .render_ep10 import render_clips
from .sets_ep11 import LABEL


def batch_scenery(scene):
    batch_sets(scene, (("plaza", LABEL, lambda ob: ob.parent is None),))


def cover(scene, folder, still):
    for who in ("KC","Michael","Terry","Maya","Chloe"):
        root = bpy.data.objects[who+"_Root"]
        for ob in (root,*root.children_recursive):
            ob.animation_data_clear()
            ob.hide_render=True
    cam=scene.camera
    cam.rotation_mode="QUATERNION"
    for name,position,target,lens in (
        ("A",(3.76,5.14,1.71),(2.29,2.83,.98),24.1),
        ("B",(1.21,5.66,1.82),(2.18,2.88,1.04),25.8),
    ):
        cam.location=position
        cam.rotation_quaternion=(Vector(target)-cam.location).to_track_quat("-Z","Y")
        cam.data.lens=lens
        bpy.context.view_layer.update()
        still(folder/f"raw-{name}.png")


def preview(scene, folder, log, intact):
    f={item.name:item.frame for item in scene.timeline_markers}
    spans=(
        ("Phone exchange and first stand", f["Phones"]-12, f["Chloe Stand"]+34),
        ("Clipboard to bench and robot gait", f["Board Down"]-13, f["Board Down"]+69),
        ("Chloe walks clear of the frame", f["Chloe Walk"]-8, f["Chloe Out"]+1),
        ("Maya walks through the hall doors", f["Maya In"]+46, f["Maya In"]+112),
        ("Mir falls in and Maya walks away", f["Slip"]-9, f["Maya Out"]+1),
        ("KC helps Mir over the rim", f["Grip"]-11, f["Feet Down"]+31),
    )
    render_clips(scene,folder,log,intact,spans,batch_scenery,resolution=31)
