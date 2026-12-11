"""Build Episode 11, Rizz Bootcamp, on the Oakridge lecture hall plaza."""

import json
import sys
import traceback
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
LOG = HERE / "renders" / "EP11"
sys.path.insert(0,str(HERE))

from kc import anim as A, blocking_ep11 as T, effects_ep11 as V, motion_ep09 as M
from kc import props_ep09, props_ep11, rig, sets, sets_ep08, sets_ep11 as S
from kc.util import coll

B, END = T.B, T.END
line = T.line


def cameras(scene,cast):
    camera = bpy.data.objects.new("Episode Camera",bpy.data.cameras.new("Bootcamp portrait lenses"))
    scene.collection.objects.link(camera)
    scene.camera, camera.data.clip_end = camera, 120.
    coverage = M.Camera(camera)

    def shot(a,b,pos,center,lens,subject=None,to=None,aim=None):
        coverage.shot(a,b,pos,center,lens,pos1=to,tgt1=aim,subject=subject)

    def follow(a,b,who,offset,aim,lens):
        def track(f):
            center=T.matrix(scene,cast[who]["Root"],f).translation
            return center+Vector(offset),center+Vector(aim)
        coverage.shot(a,b,(0,0,0),(0,1,0),lens,tracking=track)

    wide=(5.99,-2.63,2.98)
    wide_center=(1.17,3.46,1.53)
    dive=(5.74,-.59,2.27)
    dive_center=(1.94,3.10,1.18)
    shot(1,B["cold_slip"]-5,wide,wide_center,21.0,to=(5.65,-2.44,2.80))
    shot(B["cold_slip"]-5,B["freeze"],dive,dive_center,22.9,to=(5.32,-.42,2.15),aim=(2.17,2.90,1.07))
    shot(B["freeze"],B["rewind"],(5.32,-.42,2.15),(2.17,2.90,1.07),22.9)
    shot(B["rewind"],B["plaza"],(5.32,-.42,2.15),(2.17,2.90,1.07),22.9,to=dive,aim=dive_center)
    shot(B["plaza"],line(3),(2.78,2.92,2.50),(-.85,5.72,1.21),18.7,
         to=(2.50,3.13,2.40),aim=(-.86,5.80,1.19))
    shot(line(3),line(3,.71),(-1.88,6.13,1.87),(-3.50,7.60,1.26),23.8,"Terry",
         to=(-1.84,6.15,1.82))
    shot(line(3,.71),line(4),(-2.57,2.02,1.82),(-1.61,4.12,1.13),25.0,"Chloe",
         to=(-2.45,2.02,1.77))
    shot(line(4),line(5),(-2.36,6.19,1.77),(-.41,5.45,1.17),24.7,"Mir",
         to=(-2.26,6.07,1.74),aim=(-.39,5.47,1.16))
    follow(line(5),line(6),"Terry",(.42,-2.92,1.96),(0.,0.,1.04),20.2)
    shot(line(6),B["headphones"]-6,(-4.23,2.34,1.97),(-1.31,3.54,1.19),21.3,
         to=(-4.05,2.38,1.90))
    shot(B["headphones"]-6,line(7),(-2.66,2.02,1.75),(-1.60,4.11,1.21),24.9,"Chloe",
         to=(-2.55,2.07,1.71))
    shot(line(7),B["chloe_stand"]-3,(-4.39,3.38,1.68),(-1.30,3.55,1.15),22.8,
         to=(-4.22,3.32,1.65),aim=(-1.26,3.51,1.12))
    shot(B["chloe_stand"]-3,line(8),(-.83,1.39,1.95),(-1.60,3.88,1.00),22.4,
         to=(-.76,1.53,1.90),aim=(-1.58,3.25,1.21))
    shot(line(8),line(9),(-2.83,1.93,2.32),(-.90,5.35,1.19),21.6,
         to=(-2.73,1.99,2.23),aim=(-.82,5.40,1.23))
    shot(line(9),B["board_down"]+10,(6.25,3.87,2.10),(3.87,4.10,1.02),24.0,
         to=(6.10,3.80,2.04),aim=(3.82,4.01,.96))
    follow(B["board_down"]+10,line(10),"Mir",(1.04,-2.55,2.04),(0.,.05,1.10),20.9)
    shot(line(10),line(11),(-2.35,2.11,1.74),(-.61,3.29,1.30),25.3,"Mir",
         to=(-2.26,2.22,1.68))
    shot(line(11),T.CHLOE_EXIT_SHOT,(-.48,1.33,1.78),(-1.76,3.25,1.19),23.1,
         to=(-.65,1.51,1.77),aim=(-2.23,3.31,1.17))
    shot(T.CHLOE_EXIT_SHOT,line(12),(-4.65,-1.51,2.23),(-4.43,3.15,1.05),20.4)
    shot(line(12),line(13),(-2.88,.46,1.98),(-1.18,3.24,1.13),23.4,
         to=(-2.70,.46,1.96))
    shot(line(13),line(14),(-1.51,.68,1.73),(-1.22,3.18,1.22),24.2,
         to=(-1.40,.83,1.71),aim=(-1.02,3.16,1.26))
    shot(line(14),line(14,.45),(-2.18,1.96,2.65),(-2.49,6.42,1.24),19.6,
         to=(-2.05,2.01,2.61),aim=(-2.73,6.48,1.27))
    shot(line(14,.45),line(15),(.47,4.83,2.23),(.17,8.19,1.62),23.2,
         to=(.53,4.59,2.18),aim=(.22,7.62,1.55))
    shot(line(15),line(15,.77),(-1.71,7.13,1.73),(-3.54,7.47,1.32),25.5,"Terry",
         to=(-1.66,7.08,1.70))
    shot(line(15,.77),line(17),(-1.15,2.16,2.02),(.34,5.20,1.22),23.4,
         to=(-.95,2.31,1.94),aim=(.31,5.27,1.21))
    shot(line(17),line(18),(1.36,3.71,1.91),(-.67,5.45,1.23),24.1,
         to=(.89,3.54,1.88),aim=(-1.35,5.50,1.24))
    shot(line(18),line(19),(-1.65,6.27,1.80),(-3.52,7.56,1.30),25.0,"Terry",
         to=(-1.74,6.28,1.77))
    shot(line(19),line(20),(-1.26,4.35,1.80),(1.00,5.17,1.33),28.4,"Mir",
         to=(-1.16,4.38,1.75))
    shot(line(20),line(21),(.37,3.84,1.81),(-1.74,5.37,1.25),24.9,
         to=(.17,3.74,1.76),aim=(-2.00,5.30,1.24))
    shot(line(21),line(22),(-1.68,6.29,1.80),(-3.50,7.55,1.26),25.3,"Terry")
    shot(line(22),B["splash"]-4,(5.61,.09,2.79),(1.70,3.86,1.22),21.6,
         to=(5.48,.28,2.62),aim=(1.82,3.46,1.14))
    shot(B["splash"]-4,T.MAYA_EXIT_SHOT,(5.83,1.12,2.22),(2.06,2.96,1.02),24.4,
         to=(5.62,1.30,2.17))
    shot(T.MAYA_EXIT_SHOT,B["class_door"],(-4.85,.40,2.28),(-4.13,4.75,1.16),19.8)
    shot(B["class_door"],line(24),(3.94,3.64,2.65),(.11,7.75,1.49),21.1,
         to=(3.68,3.77,2.53))
    shot(line(24),line(25),(-.77,5.18,2.17),(.70,7.63,1.62),24.8,"Michael",
         to=(-.73,5.21,2.14))
    shot(line(25),line(26),(4.75,4.75,1.91),(2.62,2.97,.87),24.6,
         to=(4.94,4.53,1.89),aim=(2.64,2.97,.87))
    shot(line(26),line(27),(1.90,5.33,2.20),(.69,7.65,1.65),26.2,"Michael",
         to=(1.88,5.36,2.12))
    shot(line(27),B["grip"]-9,(-3.36,3.72,2.70),(.22,6.16,1.34),20.1,
         to=(-3.25,3.73,2.56),aim=(1.32,4.66,1.18))
    shot(B["grip"]-9,B["feet_down"]+8,(-1.25,5.61,2.27),(1.04,3.66,1.10),22.8,
         to=(-1.29,5.55,2.23),aim=(1.45,4.02,1.13))
    shot(B["feet_down"]+8,END+1,(5.39,.27,2.76),(.91,4.55,1.40),21.2,
         to=(5.21,.35,2.70),aim=(.57,4.49,1.42))
    scene["exit_shots"]=json.dumps({"Chloe":[T.CHLOE_EXIT_SHOT,B["chloe_out"]],"Maya":[T.MAYA_EXIT_SHOT,B["maya_out"]]})


def expressions(cast):
    face=A.Faces(cast,END)
    speakers={3:"Terry",4:"Mir",5:"Terry",6:"Terry",7:"Chloe",8:"Terry",10:"Mir",11:"Chloe",
              12:"Mir",13:"Terry",14:"Terry",15:"Terry",16:"Mir",17:"Maya",18:"Terry",19:"Mir",
              20:"Maya",21:"Terry",22:"Mir",24:"Michael",25:"Mir",26:"Michael",27:"KC"}
    for n,speaker in speakers.items():
        row=T.LINES[n]
        face.lipsync(speaker,str(T.AUD/row["file"]),row["start"],1.14)
    for who,a,b,eyes,mouth in (
        ("Mir",1,B["plaza"],5,8),("Mir",B["plaza"],line(5),3,8),
        ("Chloe",line(6),line(8),7,7),("Terry",line(5),line(9),7,7),
        ("Mir",line(9,.77),line(12),5,8),("Chloe",line(10,.51),B["chloe_out"],6,6),
        ("Mir",line(12),line(14),2,4),("Terry",line(13),line(16),7,7),
        ("Mir",line(16),line(17),7,7),("Maya",line(17),line(21),6,4),
        ("Mir",B["recognize"],B["splash"]+14,5,8),("Terry",line(18),line(22),5,6),
        ("Maya",B["splash"]+8,B["maya_out"],7,7),("Mir",B["splash"]+20,line(25),3,6),
        ("Michael",line(23),line(26),6,7),("Michael",line(26),line(27),2,5),
        ("KC",line(26),END,7,7),("Mir",line(25),line(27),2,4),
        ("Mir",B["feet_down"]+3,END,7,7),("Terry",line(27),END,7,7),
    ):
        face.expr(who,a,b,eyes,mouth)
    face.finalize(seed=269)
    for i in range(5):
        f=B["blink"]+i*6
        cast["Mir"].set_eyes(f,1)
        cast["Mir"].set_eyes(f+2,5)


def main():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj,do_unlink=True)
    scene=bpy.context.scene
    sets.world_and_render(scene)
    scene["episode_id"]="EP11"
    scene["visible_cast_limit"]=4
    scene.frame_start,scene.frame_end=1,END
    scene.render.image_settings.file_format="JPEG"
    scene.render.image_settings.quality=96
    scene.render.resolution_percentage=67
    scene.render.dither_intensity=0
    scene.render.threads_mode,scene.render.threads="FIXED",5
    scene.eevee.use_raytracing=False
    scene.eevee.use_fast_gi=False
    scene.eevee.taa_render_samples=5
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    scene.view_settings.exposure=.19
    S.sky(scene)
    ground,doors,water,tones=S.build()
    scene["set_windows"]=json.dumps({"plaza":[(1,END+1)]})
    rig.CAST["Mir"]={**rig.CAST["Mir"],"hair":"locs"}
    cast={who:rig.build(who) for who in ("Mir","Terry","KC","Michael")}
    cast["Maya"]=props_ep09.maya()
    cast["Chloe"],cup=props_ep11.chloe()
    for loc in cast["Mir"]["Head"].children:
        if loc.name.startswith("Mir_Loc") and "Bun" not in loc.name:
            loc.scale.z=.72
            loc.location.z+=.041
    T.cold_open(cast)
    T.first_trial(scene,cast)
    T.second_trial(cast,doors)
    T.aftermath(cast)
    T.show(cast["Chloe"]["Root"],(B["plaza"],B["chloe_out"]))
    T.show(cast["Maya"]["Root"],(1,B["plaza"]),(B["maya_in"],B["maya_out"]))
    for who in ("KC","Michael"):
        T.show(cast[who]["Root"],(B["class_out"],END+1))
    props=coll("EP11 story props and water")
    V.stage(scene,props,cast,cup,water,tones)
    binder=props_ep09.textbook(props,"Michael's RA handbook",(0,-.182,.077),cast["Michael"].hand("R"),binder=True)
    binder.rotation_euler=A.rad((84,0,4))
    T.show(binder,(B["class_out"],END+1))
    expressions(cast)
    cameras(scene,cast)
    sets_ep08.smooth_materials()
    for name,frame in B.items():
        scene.timeline_markers.new(name.replace("_"," ").title(),frame=frame)
    scene["cover_frame"]=B["splash"]+9
    scene.frame_set(1)
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"ep11.blend"))


LOG.mkdir(parents=True,exist_ok=True)
try:
    main()
    (LOG/"build.log").write_text(f"OK, {END} frames\n",encoding="utf-8")
except Exception:
    (LOG/"build.log").write_text(traceback.format_exc(),encoding="utf-8")
    raise
