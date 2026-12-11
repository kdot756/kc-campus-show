"""Render Crunk Mir's current scene, covers, and local review frames."""
import hashlib
import json
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from kc.render_ep09 import batch_sets
from kc.util import coll

REPORT=HERE/"renders"/"EP21"/"CrunkMir"
OUTPUT=HERE/"frames_ep21_crunk_mir"
COVER=HERE.parents[1]/"Videos"/"EP21"/"Crunk Mir"/"cover"
SCENE=bpy.context.scene
a=sys.argv[sys.argv.index("--")+1:]
mode=a[0]


def still(file):
    SCENE.render.filepath=str(file)
    bpy.ops.render.render(write_still=True)


def intact(path):
    if not path.is_file() or path.stat().st_size<1000:
        return False
    with path.open("rb") as fp:
        fp.seek(-2,2)
        return fp.read(2)==b"\xff\xd9"


def bulk_render(folder,start,stop,step=1):
    folder.mkdir(parents=True,exist_ok=True)
    SCENE.frame_start,SCENE.frame_end,SCENE.frame_step=start,stop,step
    SCENE.render.use_file_extension=True
    SCENE.render.use_overwrite=False
    SCENE.render.filepath=str(folder/"f")
    missing=[f for f in range(start,stop+1,step) if not intact(folder/f"f{f:04}.jpg")]
    for f in missing:
        p=folder/f"f{f:04}.jpg"
        if p.is_file():
            p.unlink()
    if missing:
        SCENE.frame_start=missing[0]
        bpy.ops.render.render(animation=True)
    if any(not intact(folder/f"f{f:04}.jpg") for f in range(start,stop+1,step)):
        raise RuntimeError(f"Incomplete render for {start}-{stop}.")


def settings(resolution,samples,encoding="JPEG"):
    SCENE.render.resolution_percentage=resolution
    SCENE.eevee.taa_render_samples=samples
    SCENE.render.image_settings.file_format=encoding
    if encoding=="JPEG":
        SCENE.render.image_settings.quality=97 if resolution==100 else 92


if SCENE.get("edition")!="CrunkMir":
    raise ValueError("Load the saved Crunk Mir scene.")
SCENE["set_windows"]=json.dumps({x:[(1,SCENE.frame_end+1)] for x in ("room","city","props")})
batch_sets(SCENE,tuple((key,c,lambda ob:ob.parent is None and ob.animation_data is None) for key,c in (
    ("room","01 Miller Hall common lounge"),("city","02 Oakridge State through the windows"),
    ("props","21 Game-night revision set dressing"))))
b=json.loads(SCENE["beats"])
if mode in ("review","source"):
    folder=REPORT/mode
    folder.mkdir(parents=True,exist_ok=True)
    settings(35 if mode=="review" else 100,3 if mode=="review" else 16)
    frames=[int(f) for f in a[1].split(",")] if len(a)>1 else json.loads(SCENE["review_frames"])
    for f in frames:
        SCENE.frame_set(f)
        still(folder/f"f{f:04}.jpg")
elif mode=="motion":
    settings(28,3)
    spans=[("cup",b["cup_grab"]-9,b["cup_grab"]+16),("door",b["zoe_entry"]+15,b["zoe_inside"]),
           ("phone",b["swap_phone"]-8,b["phone_back"]+12),("shades",b["table_dj"]-9,b["table_dj"]+21),
           ("milk",b["pour"]-8,b["pour"]+19),("panic",b["panic"]-6,b["robot"]+8)]
    for name,first,last in spans:
        bulk_render(REPORT/"motion"/name,first,last,2)
    (REPORT/"motion"/"spans.json").write_text(json.dumps(spans,indent=2),encoding="utf-8")
elif mode=="cover":
    settings(100,24,"PNG")
    COVER.mkdir(parents=True,exist_ok=True)
    data=bpy.data.cameras.new("Crunk Mir cover portrait lens")
    data.sensor_fit="VERTICAL"
    data.sensor_height=36
    c=bpy.data.objects.new("Crunk Mir cover lens",data)
    coll("Crunk Mir cover setup").objects.link(c)
    SCENE.timeline_markers.clear()
    for tag,f,p,q,lens in (
        ("A",22,(.74,-2.35,1.36),(.70,-.25,2.04),30),
        ("B",b["table_dj"]+8,(1.50,-2.29,1.58),(.70,-.20,1.98),28),
    ):
        SCENE.frame_set(f)
        SCENE.camera=c
        c.location=p
        c.rotation_euler=(Vector(q)-c.location).to_track_quat("-Z","Y").to_euler()
        data.lens=lens
        still(COVER/f"raw-{tag}.png")
elif mode=="frames":
    settings(100,16)
    start,stop=map(int,a[1:])
    if not 1<=start<=stop<=SCENE.frame_end:
        raise ValueError("Frame request is outside the locked cut.")
    now=time.monotonic()
    with (REPORT/"frames.log").open("a",encoding="utf-8",buffering=1) as log:
        log.write(f"Rendering {start} to {stop}\n")
        bulk_render(OUTPUT,start,stop)
        log.write(f"Verified {start} to {stop} in {time.monotonic()-now:0.1f} seconds\n")
else:
    raise ValueError("Unknown render action "+mode)
