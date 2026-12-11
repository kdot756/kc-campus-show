"""Build and pack the Sub-Level Laundry Portal Blender scene."""

import json
import sys
import traceback
from pathlib import Path

import bpy

HERE=Path(__file__).resolve().parent
AUD=HERE.parents[1]/"Audio"/"EP13"
LOG=HERE/"renders"/"EP13"
sys.path.insert(0,str(HERE))

from ep12 import scene_audio
from kc import acting_ep13 as K, camera_ep13 as C, effects_ep13 as V, sets, sets_ep08, sets_ep13 as S
from kc.acting_ep12 import add_armatures
from kc.util import coll


def main():
    plan=json.loads((AUD/"timeline.json").read_text(encoding="utf-8"))
    rows,B,end=plan["lines"],plan["beats"],plan["end"]

    def line(n,t=0.):
        if n==20:
            return end
        row=rows[n-1]
        return row["f0"]+round((row["f1"]-row["f0"])*t)

    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob,do_unlink=True)
    sc=bpy.context.scene
    sc.name="EP13 — The Sub-Level Laundry Portal"
    sc["episode_id"]="EP13"
    sc["visible_cast_limit"]=5
    sc.frame_start,sc.frame_end=1,end-1
    sets.world_and_render(sc,30)
    sc.view_settings.view_transform="AgX"
    sc.view_settings.look="AgX - Medium High Contrast"
    sc.view_settings.exposure=.32
    sc.render.dither_intensity=0
    sc.render.threads_mode,sc.render.threads="FIXED",6
    sc.eevee.use_raytracing=False
    sc.eevee.use_fast_gi=False
    sc.eevee.taa_render_samples=12
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value=.48
    set_=S.build()
    fx=coll("02 Sub-Level Spin Rift and practical effects")
    actors=K.cast_assets()
    K.act(sc,actors,line,B)
    add_armatures(actors,sc)
    props=coll("03 Single tracked hero props")
    basket,bottle=K.basket_and_bottle(sc,props,actors,line,B)
    clamp=K.wire(sc,props,actors,line,B)
    wrench=K.strike_valve(sc,props,actors,line,B)
    stack,shirt=K.laundry(sc,props,actors,line,B)
    code,cup=K.secondary(sc,props,actors,line,B,rows,end,AUD)
    _,cyan,white=V.portal(fx,set_,B,line)
    V.crackle(fx,B,cyan,white)
    V.loose_laundry(fx,B,line,cyan,white)
    handles=dict(bottle=bottle,wrench=wrench,code=code,cup=cup)
    shots=C.build(sc,actors,line,rows,B,end,handles)
    scene_audio(sc,plan,AUD,"EP13")
    sets_ep08.smooth_materials()
    for name,f in B.items():
        sc.timeline_markers.new("Beat · "+name.replace("_"," ").title(),frame=f)
    sc["shots"]=json.dumps(shots)
    sc["set_windows"]=json.dumps({"room":[(1,B["black"])],"hall":[(1,B["black"])]})
    sc["cover_frame"]=line(1,.75)
    beats={B[k]+offset for k,offset in (
        ("cold_burst",5),("basket_drop",1),("clamp",3),("glasses",2),("button",1),("portal_blast",7),
        ("maya_address",4),("thumbs",6),("bottle_set",1),("maya_exit",37),("chair_yank",25),("pull",8),
        ("dry_crunch",3),("chain_wind",12),("cereal_shake",3),("dean_point",3),("tool_grab",1),
        ("tool_release",1),("climax",4),("valve_hit",2),("warm_lift",4),("stack_down",-7),
        ("dean_check",1),("reload",3),("bundle",0))}
    checks=sorted({*((shot["f0"]+shot["f1"]-1)//2 for shot in shots),*beats})
    sc["review_frames"]=json.dumps(checks)
    sc.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.region_3d.view_perspective="CAMERA"
                area.spaces.active.overlay.show_overlays=False
    sc.render.image_settings.file_format="PNG"
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"ep13.blend"))
    LOG.joinpath("build.log").write_text(f"OK, {end-1} frames, {len(shots)} cuts, {len(rows)} dialogue strips\n",encoding="utf-8")


LOG.mkdir(parents=True,exist_ok=True)
try:
    main()
except Exception:
    LOG.joinpath("build.log").write_text(traceback.format_exc(),encoding="utf-8")
    raise
