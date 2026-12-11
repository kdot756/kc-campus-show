"""Build The Snow Day as a packed, editable Blender scene."""

import json
import sys
import traceback
from pathlib import Path

import bpy

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
AUD=ROOT/"Audio"/"EP12"
REPORT=HERE/"renders"/"EP12"
sys.path.insert(0,str(HERE))

from kc import acting_ep12 as K, anim as A, camera_ep12 as C, effects_ep12 as V
from kc import props_ep12 as P, sets, sets_ep08, sets_ep12 as S
from kc.rig import srgb
from kc.util import coll


def scene_audio(scene,plan,audio_dir=AUD,episode="EP12"):
    editor=scene.sequence_editor_create()
    strips=editor.strips
    soundtrack=strips.new_sound(f"{episode} music and effects",str(audio_dir/f"{episode}-bed.wav"),channel=1,frame_start=1)
    soundtrack.sound.pack()
    for row in plan["lines"]:
        title=f"{row['id']} · {row['speaker']} · {row['text']}"
        take=strips.new_sound(title,str(audio_dir/row["file"]),channel=2,frame_start=row["f0"])
        # Frame-exact WAVs may have an additional implicit sample of strip duration.
        take.frame_final_duration=row["f1"]-row["f0"]
        if take.frame_final_start!=row["f0"] or take.frame_final_end!=row["f1"]:
            raise RuntimeError(f"Sound strip {row['id']} is misaligned.")
        take.volume=plan["dialogue_gain"]
        take.sound.pack()
    scene.render.use_sequencer=False
    scene.sync_mode="AUDIO_SYNC"


def sky(scene,bg,sun,sunny):
    tree=scene.world.node_tree
    coords=tree.nodes.new("ShaderNodeTexCoord")
    split=tree.nodes.new("ShaderNodeSeparateXYZ")
    elevation=tree.nodes.new("ShaderNodeMath")
    elevation.operation="ABSOLUTE"
    curve=tree.nodes.new("ShaderNodeMapRange")
    curve.inputs["From Min"].default_value=.01
    curve.inputs["From Max"].default_value=.57
    ramp=tree.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color=(*srgb("B4C9EC"),1)
    ramp.color_ramp.elements[1].color=(*srgb("315C9E"),1)
    middle=ramp.color_ramp.elements.new(.30)
    middle.color=(*srgb("7390BB"),1)
    tree.links.new(coords.outputs["Normal"],split.inputs[0])
    tree.links.new(split.outputs["Z"],elevation.inputs[0])
    tree.links.new(elevation.outputs[0],curve.inputs["Value"])
    tree.links.new(curve.outputs["Result"],ramp.inputs[0])
    tree.links.new(ramp.outputs[0],bg.inputs["Color"])
    energy=bg.inputs["Strength"]
    for f,val in ((1,.82),(sunny,1.12)):
        energy.default_value=val
        energy.keyframe_insert("default_value",frame=f)
        A.set_interp(tree,energy.path_from_id("default_value"),f,"CONSTANT")
    A.light_key(sun,1,1.52,"CONSTANT")
    A.light_key(sun,sunny,2.75,"CONSTANT")
    A.key(sun,"rotation_euler",1,(.66,-.53,-.37),"CONSTANT")
    A.key(sun,"rotation_euler",sunny,(.527,-.58,-.23),"CONSTANT")


def main():
    timeline=json.loads((AUD/"timeline.json").read_text(encoding="utf-8"))
    lines,beats,end=timeline["lines"],timeline["beats"],timeline["end"]

    def line(n,t=0):
        if n==20:
            return end
        row=lines[n-1]
        return row["f0"]+round((row["f1"]-row["f0"])*t)

    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj,do_unlink=True)
    scene=bpy.context.scene
    scene.name="EP12 — The Snow Day"
    scene["episode_id"]="EP12"
    scene["visible_cast_limit"]=5
    scene.frame_start,scene.frame_end=1,end-1
    sets.world_and_render(scene,30)
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    scene.view_settings.exposure=.26
    scene.render.dither_intensity=0
    scene.render.threads_mode,scene.render.threads="FIXED",6
    scene.eevee.use_raytracing=False
    scene.eevee.use_fast_gi=False
    scene.eevee.taa_render_samples=12
    outer,lobby,winter,doors=S.build()
    for obj in winter.objects:
        V.show(obj,(1,beats["dome_clear"]))
    sun,bg=S.lighting(scene)
    sky(scene,bg,sun,line(17))
    cast=K.cast_assets()
    K.act(scene,cast,line,beats,end)
    K.add_armatures(cast,scene)
    props=coll("06 Story props · grip constraints")
    remote=P.remote(props,cast["Mir"])
    mug,cup=P.drinks(props,cast)
    P.watch(props,cast)
    V.show(remote,(line(2),beats["climax"]),(line(17),end))
    V.show(mug,(line(11),beats["climax"]))
    V.show(cup,(line(7),line(9)))
    K.shovels(scene,props,cast,line,beats,end)
    drone=K.drone_flight(scene,props,cast,line,beats,end)
    book,code=K.law_flight(scene,props,cast,line,beats)
    vfx=coll("07 Blizzards, speed trails and impact debris")
    K.snow_fx(vfx,cast,line,lines,beats,end,doors,remote)
    K.expressions(cast,vfx,line,lines,beats,end,AUD)
    shots=C.build(scene,cast,line,lines,beats,end,drone,book,cup,code)
    scene_audio(scene,timeline)
    sets_ep08.smooth_materials()
    for name,frame in beats.items():
        scene.timeline_markers.new("Beat · "+name.replace("_"," ").title(),frame=frame)
    scene["shots"]=json.dumps(shots)
    scene["set_windows"]=json.dumps({"exterior":[(1,beats["black"])],"lobby":[(1,beats["black"])],
                                      "snow":[(1,beats["dome_clear"])]})
    scene["cover_frame"]=line(2)-17
    action_frames=[beats[name]+offset for name,offset in (
        ("shovel_land",4),("launch",13),("dome_slam",4),("chloe_address",6),("robot_salute",3),
        ("chloe_exit",21),("desk_slam",1),("waynes_entrance",40),("icicle_break",10),
        ("mug_sip",3),("dean_point",2),("book_release",12),("receiver_hit",4),
        ("dome_clear",4),("book_catch",3),("shovel_slap",-1))]
    scene["review_frames"]=json.dumps(sorted({*(round((row["f0"]+row["f1"]-1)/2) for row in shots),*action_frames}))
    scene.frame_set(1)
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                space=area.spaces.active
                space.region_3d.view_perspective="CAMERA"
                space.overlay.show_overlays=False
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"ep12.blend"))
    REPORT.joinpath("build.log").write_text(f"OK, {end-1} frames, {len(shots)} cuts, {len(lines)} audio strips\n",
                                           encoding="utf-8")


if __name__=="__main__":
    REPORT.mkdir(parents=True,exist_ok=True)
    try:
        main()
    except Exception:
        REPORT.joinpath("build.log").write_text(traceback.format_exc(),encoding="utf-8")
        raise
