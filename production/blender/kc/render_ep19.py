"""EP19 cover poses: A) Wayne caught by Terry and the bouquet, B) the lounge laughing at red-faced Wayne."""
import math

import bpy
from mathutils import Vector

from .util import coll

FACE = Vector((0, -.05, .19))


def head(name):
    return bpy.data.objects[f"{name}_Head"].matrix_world @ FACE


def cover(scene, folder, still):
    scene.timeline_markers.clear()
    data = bpy.data.cameras.new("EP19 portrait cover lens")
    data.sensor_fit = "VERTICAL"
    data.sensor_height = 36
    camera = bpy.data.objects.new("EP19 portrait cover camera", data)
    coll("EP19 cover framing").objects.link(camera)
    camera.rotation_mode = "QUATERNION"
    scene.camera = camera

    # A: the instant before the freeze, Wayne has turned to find Terry holding the flowers.
    scene.frame_set(scene["cover_frame"]-1)
    wayne, terry = head("Wayne"), head("Terry")
    facing = bpy.data.objects["Wayne_Head"].matrix_world.to_quaternion() @ Vector((0, -1, 0))
    facing.z = 0
    facing.normalize()
    a = .70
    swing = Vector((facing.x*math.cos(a)-facing.y*math.sin(a), facing.x*math.sin(a)+facing.y*math.cos(a), 0))
    shots = [("A", wayne+swing*2.6+Vector((0, 0, .02)), wayne.lerp(terry, .40)+Vector((0, 0, -.22)), 28.)]
    for label, pos, target, lens in shots:
        camera.location = pos
        camera.rotation_quaternion = (target-pos).to_track_quat("-Z", "Y")
        data.lens = lens
        still(folder/f"raw-{label}.png")

    # B: low wide in the lounge while the trio howls on the floor and Wayne turns red.
    scene.frame_set(scene["cover_alt_frame"])
    pos, target = Vector((27.30, -.95, 1.05)), Vector((27.10, 1.75, .95))
    camera.location = pos
    camera.rotation_quaternion = (target-pos).to_track_quat("-Z", "Y")
    data.lens = 24.
    still(folder/"raw-B.png")
