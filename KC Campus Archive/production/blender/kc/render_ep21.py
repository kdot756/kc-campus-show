"""Native-frame render preparation and source-scene cover compositions."""
import json

import bpy
from mathutils import Vector

from .render_ep09 import batch_sets
from .sets_ep21 import COLLECTION
from .util import coll


def batch_scenery(scene):
    scene["set_windows"]=json.dumps({key:[(1,scene.frame_end+1)] for key in ("lounge","outside","study")})
    batch_sets(scene,tuple((key,name,lambda ob:ob.parent is None and ob.animation_data is None)
        for key,name in (("lounge","01 Miller Hall common lounge"),
                         ("outside","02 Oakridge State through the windows"),
                         ("study",COLLECTION))))


def cover(scene,folder,still):
    batch_scenery(scene)
    data=bpy.data.cameras.new("EP21 cover lens")
    data.sensor_fit="VERTICAL"
    data.sensor_height=36
    camera=bpy.data.objects.new("EP21 cover camera",data)
    coll("21 cover angles").objects.link(camera)
    scene.timeline_markers.clear()
    for letter,f,p,q,lens in (
        ("A",scene["cover_frame"],(2.34,-1.65,1.33),(2.99,2.17,1.89),34),
        ("B",scene["cover_alt_frame"],(3.54,-.45,1.21),(3.90,2.0,1.76),24),
    ):
        scene.frame_set(f)
        scene.camera=camera
        camera.location=p
        camera.rotation_euler=(Vector(q)-camera.location).to_track_quat("-Z","Y").to_euler()
        data.lens=lens
        still(folder/f"raw-{letter}.png")
