"""EP20 cover poses: A) Wayne sprinting and screaming with the Cap Golem charging behind him,
B) KC slamming the Business Law textbook onto Wayne's chest under the Golem."""
import math

import bpy
from mathutils import Vector

from .util import coll

FACE = Vector((0, -.05, .19))


def head(name):
    return bpy.data.objects[f"{name}_Head"].matrix_world @ FACE


def aim(camera, pos, target):
    camera.location = pos
    camera.rotation_quaternion = (target-pos).to_track_quat("-Z", "Y")


def cover(scene, folder, still):
    scene.timeline_markers.clear()
    data = bpy.data.cameras.new("EP20 portrait cover lens")
    data.sensor_fit = "VERTICAL"
    data.sensor_height = 36
    camera = bpy.data.objects.new("EP20 portrait cover camera", data)
    coll("EP20 cover framing").objects.link(camera)
    camera.rotation_mode = "QUATERNION"
    scene.camera = camera
    golem = bpy.data.objects["Golem head"]

    # A: the cold-open sprint, low in front of Wayne with the Golem looming over his shoulder.
    scene.frame_set(scene["cover_frame"])
    wayne = head("Wayne")
    facing = bpy.data.objects["Wayne_Root"].matrix_world.to_quaternion() @ Vector((0, -1, 0))
    facing.z = 0
    facing.normalize()
    a = -.35
    swing = Vector((facing.x*math.cos(a)-facing.y*math.sin(a), facing.x*math.sin(a)+facing.y*math.cos(a), 0))
    g = golem.matrix_world.translation
    pos = wayne+swing*2.3+Vector((0, 0, -.55))
    aim(camera, pos, wayne.lerp(g, .42)+Vector((0, 0, -.25)))
    data.lens = 22.
    still(folder/"raw-A.png")

    # B: the book slam from low on the patio side, Golem towering behind.
    scene.frame_set(scene["cover_alt_frame"])
    kc, wy = head("KC"), head("Wayne")
    mid = (kc+wy)/2
    g = golem.matrix_world.translation
    side = (kc-wy)
    side.z = 0
    side.normalize()
    perp = Vector((-side.y, side.x, 0))
    if perp.dot(mid-g) < 0:
        perp = -perp
    pos = mid+perp*2.4+Vector((0, 0, -.85))
    aim(camera, pos, mid.lerp(g, .30)+Vector((0, 0, -.1)))
    data.lens = 21.
    still(folder/"raw-B.png")
