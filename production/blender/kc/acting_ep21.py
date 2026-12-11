"""Study group blocking, full door crossings, and hand-driven prop transfers."""
import math

import bpy
from mathutils import Euler, Matrix, Vector

from . import anim as A, rig, walk_ep11 as W
from .acting_ep12 import aim_hand, evaluated, snap
from .acting_ep13 import cast_assets as returning_cast, mark
from .acting_ep15 import bind_world, pose_look
from .acting_ep19 import finalize_stable, sit, stand
from .effects_ep12 import show
from .effects_ep21 import MID
from .props_ep21 import BOOK_REST, CODE_REST, PIZZA
from .sets_ep21 import BOOSTER_REST, DOOR, SOCKET, TABLE

KC = (-.65,.80)
MICHAEL = (-2.18,.49)
TERRY = (.54,1.56)
WAYNE = (1.78,1.55)
MIR_WALL = (4.24,1.43)
MIR_DUCK = (3.49,-.46)
MIR_STAY = (3.54,-.36)
WALL_RUN = (4.09,.96)
KC_TABLE = (.09,.64)
MUG_MARK = (3.31,4.56)
MUG_AWAY = (1.38,5.74)
DEAN_MARK = (4.14,4.96)
SOCKET_PLUG = Vector((SOCKET[0]-.109,SOCKET[1],SOCKET[2]))
GRADING = (6,5)
DUCK = dict(Torso=(22,0,0),Head=(-11,0,0),ArmR=(-103,26,-4),ArmL=(-93,-31,0),
            LegR=(-56,0,0),LegL=(-55,0,0))


def cast_assets():
    cast = returning_cast()
    maya = cast.pop("Maya")["Root"]
    for obj in (*maya.children_recursive,maya):
        bpy.data.objects.remove(obj,do_unlink=True)
    cast["Terry"] = rig.build("Terry")
    cast["MrM"] = rig.build("MrM")
    for obj in list(cast["Michael"]["Head"].children):
        if obj.name.startswith("Michael_GlLens"):
            bpy.data.objects.remove(obj,do_unlink=True)
    return cast


def yaw(a, b):
    return A.face_toward(a[0],a[1],b[0],b[1])


def walk(actor, f0, f1, route, *, toward=None, carry=(), stride=.54, first=None):
    if f1 <= f0+5:
        raise ValueError(f"Walk for {actor.name} is too short.")
    W.animate(actor,f0,f1,route,stride=stride,swing=23,lift=.095,carry=carry,
              first_yaw=first if first is not None else math.degrees(A.cur(actor["Root"],"rotation_euler",f0-1)[2]),
              end_yaw=None if toward is None else yaw(route[-1],toward))


def prop_world(prop, scene, f, nowhere=None):
    world = evaluated(scene,prop.root,f)
    if nowhere is not None:
        prop.at(f+1,nowhere,world.to_euler())
    return world


def blocking(scene,cast,room,line,b,end):
    k,m,mi,t,w,mrm,dean = (cast[n] for n in ("KC","Mir","Michael","Terry","Wayne","MrM","Dean"))
    # The cold open holds the disaster in the first picture. At the rewind, every return
    # to study position happens on the cut, while the room layout remains consistent.
    for who,xy,angle in (("KC",KC,8),("Michael",MICHAEL,30),("Wayne",WAYNE,8),("Mir",MIR_DUCK,-9)):
        mark(cast[who],1,*xy,angle,z=-.21,**DUCK)
        snap(cast[who],22,Torso=(15,0,-8),Head=(-8,0,19),ArmL=(-118,-20,0))
        snap(cast[who],b["freeze"],Torso=(24,0,4),Head=(-16,0,23),ArmR=(-110,27,9))
    mark(t,1,*TERRY,0)
    stand(k,b["study"],KC,6,ArmL=(-69,-15,0),ArmR=(-74,10,0),Head=(22,0,0),Torso=(8,0,0))
    stand(mi,b["study"],MICHAEL,31,ArmL=(-59,-9,0),Head=(12,0,-7))
    sit(t,b["study"],TERRY,0,z=-.018,ArmR=(-66,12,0),ArmL=(-62,-13,0),Head=(23,0,0))
    sit(w,b["study"],WAYNE,4,z=-.025,ArmL=(-61,-10,8),Head=(16,0,-10))
    snap(k,line(2,.31),ArmR=(-57,13,-7),Head=(4,0,2),Torso=(5,0,0))
    snap(k,line(2,.73),ArmR=(-74,10,4),Head=(22,0,0))
    snap(mi,line(3,.30),ArmL=(-91,-18,12),ArmR=(-44,20,11),Head=(0,0,8))
    snap(mi,line(3,.78),ArmL=(-66,-9,9),ArmR=(-10,8,0),Head=(6,0,0))
    snap(t,line(4,.14),Head=(1,0,43),ArmR=(-74,18,3))
    snap(t,line(4,.74),Head=(10,0,32),ArmR=(-59,14,0))
    snap(w,line(5,.20),Head=(-5,0,-32),ArmR=(-40,33,0),Torso=(3,0,-10))
    snap(w,b["phone_show"],Head=(-8,0,-7),ArmL=(-111,-15,7),ArmR=(-22,15,0))
    snap(w,line(5,.94),ArmL=(-64,-13,5),Head=(12,0,0))
    snap(k,line(5,.82),Head=(14,5,9))
    snap(k,line(5,.94),Head=(22,0,0))

    # The hinge swings the slab entirely toward the wall before Mir clears the jamb.
    door=room["door"]
    A.key(door,"rotation_euler",1,(0,0,0),"CONSTANT")
    A.door(door,b["mir_entry"]-3,b["mir_clear"]+14,angle=-93,dur=15)
    entry=(DOOR[0],4.72)
    stand(m,line(6),entry,0,ArmL=(-75,-17,12),ArmR=(-20,12,0),Head=(1,0,-5))
    walk(m,b["mir_entry"],b["mir_clear"],[entry,(3.81,3.68),(3.80,2.82)],
         toward=(3.82,1.4),carry=("L","R"),first=0)
    walk(m,b["mir_clear"]+9,b["mir_at_wall"],
         [(3.80,2.82),(3.49,2.37),(3.47,1.30),MIR_WALL],toward=SOCKET,carry=("L","R"),stride=.53)
    snap(m,line(6,.60),seconds=.33,Head=(-8,0,19))
    snap(m,line(6,.88),Head=(-2,0,2))
    snap(k,line(7,.13),Head=(-1,0,38),ArmR=(-92,30,-11),Torso=(0,0,13))
    snap(k,line(7,.85),Head=(0,0,42),ArmR=(-28,18,3))
    snap(m,b["socket_reach"],Torso=(11,0,5),Head=(12,0,4),ArmL=(-69,-13,0),ArmR=(-64,12,7))
    snap(m,line(8,.12),Head=(5,0,-63),Torso=(7,0,-19))
    # Two-shot camera makes this a direct Mir-to-Michael address from across the room.
    snap(mi,line(8,.16),Head=(0,0,44),Torso=(-3,0,14))
    snap(m,b["plug_in"]-9,Head=(24,0,-3),Torso=(14,0,9))
    aim_hand(scene,m,b["plug_in"],"R",SOCKET_PLUG)
    snap(m,b["surge"]+8,Head=(-22,0,14),Torso=(-12,0,6),ArmR=(-120,21,-4))
    dodge_start=b["surge"]+10
    walk(m,dodge_start,b["born"]+40,[MIR_WALL,(4.10,.23),MIR_DUCK],toward=(4.02,-2.62),stride=.54)
    snap(m,b["born"]+47,**DUCK)
    snap(mi,line(9,.15),ArmL=(-89,-21,0),Head=(-7,0,25),Torso=(5,0,8))
    snap(mi,b["born"]+24,ArmL=(-125,-22,12),Head=(-25,0,38),Torso=(-12,0,4))
    snap(mi,line(9,.90),ArmL=(-18,-22,0),Head=(-23,0,26),Torso=(-4,0,0))
    snap(t,b["paper_lift"],Head=(-22,0,42),ArmR=(-141,19,0),Torso=(17,0,5))
    # Terry sinks behind the sofa before the full figure takes the frame.
    A.key(t["Root"],"location",b["paper_lift"]-5,(*TERRY,-.018),"BEZIER")
    A.key(t["Root"],"location",b["born"]+1,(*TERRY,-.45),"CONSTANT")
    snap(w,line(10,.14),Head=(-27,0,39),ArmR=(-129,35,0),Torso=(8,0,11))
    snap(k,b["stamp_hit"]+2,Head=(-19,0,27),Torso=(15,0,6),ArmR=(-110,35,-5))
    snap(mi,b["stamp_hit"]+3,Torso=(14,0,12),Head=(-20,0,27),ArmR=(-139,23,3))
    snap(m,b["paper_dodge"],Torso=(29,0,12),Head=(18,0,-28),ArmL=(-143,-18,0),ArmR=(-53,28,0))
    snap(m,line(11,.94),Torso=(16,0,4),Head=(-7,0,-26),ArmR=(-24,13,0))
    snap(w,line(12,.11),ArmR=(-50,39,-9),Head=(-10,0,29),Torso=(4,0,4))
    snap(w,b["lore_point"],ArmR=(-143,19,-17),Head=(-32,0,38),Torso=(11,0,12))
    snap(w,line(12,.85),ArmR=(-36,25,8),Head=(-9,0,15))

    # Mr. M peeks from the corridor, then walks out down the unobstructed hall lane.
    A.door(door,b["mrm_peek"]-13,b["mrm_retreat"]+13,angle=-92,dur=13)
    mrm_initial=(3.10,4.95)
    stand(mrm,line(13),mrm_initial,0,ArmR=(-61,14,9),ArmL=(-14,-10,0))
    walk(mrm,line(13)+3,b["mrm_peek"],[mrm_initial,MUG_MARK],toward=(3.64,2.3),carry=("R",),first=0)
    snap(mrm,line(13,.49),Head=(-4,0,13),ArmL=(-54,-15,9))
    snap(mrm,line(13,.71),Head=(5,0,-17),ArmL=(-12,-11,0))
    walk(mrm,b["mrm_retreat"],line(14,.44),[MUG_MARK,(2.95,5.46),MUG_AWAY],carry=("R",))
    dean_initial=(1.08,4.55)
    stand(dean,line(14),dean_initial,92,Head=(10,0,-7),Torso=(9,0,0))
    walk(dean,b["dean_walk"],line(14,.54),[dean_initial,(2.61,4.52),DEAN_MARK],toward=(3.95,3.65),stride=.64,first=92)
    snap(dean,b["dean_point"],ArmR=(-107,25,-13),Torso=(13,0,8),Head=(9,0,0))
    snap(dean,line(14,.87),ArmL=(-99,-40,0),ArmR=(-126,15,-6),Head=(-5,0,0))

    # KC ends the test with actual notice policy, then takes the clear aisle past the monster.
    walk(k,line(15)+4,line(15,.26),[KC,KC_TABLE],toward=BOOK_REST,carry=("L",))
    snap(k,line(15,.36),ArmL=(-112,-19,5),ArmR=(-81,27,0),Head=(4,0,3))
    snap(k,b["book_slam"]-5,Torso=(14,0,0),ArmL=(-59,-19,0))
    aim_hand(scene,k,b["book_slam"],"L",BOOK_REST)
    snap(k,b["book_slam"]+5,Head=(16,0,-4),Torso=(17,0,2),ArmR=(-84,19,0))
    snap(k,b["freeze_sentinel"]-4,Head=(-13,0,40),ArmR=(-63,27,-4),Torso=(7,0,8))
    walk(k,b["kc_run"],b["kc_wall"],[KC_TABLE,(2.02,.64),(3.13,.70),WALL_RUN],
         toward=SOCKET,stride=.74)
    snap(k,b["unplug"]-9,Torso=(11,0,6),Head=(6,0,6),ArmR=(-95,13,7))
    aim_hand(scene,k,b["unplug"],"R",SOCKET_PLUG)
    snap(k,b["unplug"]+9,ArmR=(-58,28,-7),Torso=(-11,0,0),Head=(0,0,-9))
    snap(k,b["burst"]+14,Head=(-16,0,-21),ArmL=(-86,-24,0))
    # Afterwards the held objects return to the same table, no room jump for Wayne.
    stand(k,line(17),KC_TABLE,6,Head=(9,0,-12))
    mark(m,line(17),*MIR_STAY,-29,Head=(15,0,27),Torso=(10,0,0))
    stand(mi,line(17),MICHAEL,45,Head=(16,0,9))
    snap(mi,b["handbook_grab"]-6,Torso=(31,0,7),Head=(18,0,0),LegR=(-25,0,0),LegL=(-25,0,0))
    pick=b["handbook_grab"]
    root=mi["Root"]
    A.key(root,"location",pick-13,(*MICHAEL,.010),"BEZIER")
    A.key(root,"location",pick,(*MICHAEL,-.23),"BEZIER")
    A.key(root,"location",pick+6,(*MICHAEL,-.23),"BEZIER")
    A.key(root,"location",pick+22,(*MICHAEL,.010),"CONSTANT")
    aim_hand(scene,mi,pick,"L",Vector(CODE_REST))
    snap(mi,b["handbook_grab"]+23,seconds=.69,Torso=(0,0,0),ArmL=(-74,-16,7),Head=(0,0,-8),LegR=(0,0,0),LegL=(0,0,0))
    snap(k,b["pizza_reveal"],ArmR=(-73,27,3),ArmL=(-47,-16,0),Head=(19,0,21))
    snap(k,line(18,.83),Head=(-2,0,35),Torso=(8,0,16))
    snap(w,line(19,.20),ArmR=(-102,12,15),ArmL=(-48,-15,-5),Head=(3,0,-9))
    snap(w,b["phone_up"],ArmR=(-58,16,3),ArmL=(-110,-28,14),Head=(-5,0,-6))
    for i in range(3):
        f=b["groan"]+i*6
        for j,actor in enumerate((k,m,mi)):
            snap(actor,f,seconds=.11,Head=((-13,14,-17)[i],0,(-14+14*j)*(-1)**i),
                 Torso=((-7,8,-8)[i],0,2))

    windows = {"KC":((1,b["hall"]),(line(15),end)), "Mir":((1,b["rewind"]),(b["mir_entry"],b["hall"]),(line(15),end)),
               "Michael":((1,b["hall"]),(line(15),end)), "Terry":((b["study"],b["born"]),(line(17),line(18))),
               "Wayne":((1,b["hall"]),(line(15),end)), "MrM":((line(13),line(14,.45)),),
               "Dean":((line(14),line(15)),)}
    for name,ranges in windows.items():
        show(cast[name]["Root"],*ranges)
    return windows


def props(scene,cast,p,line,b,end):
    k,m,mi,t,w,mrm = (cast[n] for n in ("KC","Mir","Michael","Terry","Wayne","MrM"))
    # Hero props start at the existing hand sockets. The opened book and shut book
    # share a table transform, with the swap after the physical impact frame.
    law = p["law"]
    hit=b["book_slam"]
    initial=Vector((.029,-.12,.01))
    grip=law.hand(k,"L",b["study"],hit+1,offset=initial,rotation=(55,0,-8))
    table_world=Matrix.Translation(Vector(BOOK_REST))@Euler((0,0,-.13)).to_matrix().to_4x4()
    palm=evaluated(scene,k.hand("L"),hit)
    fitted=palm.inverted()@table_world
    # Follow KC's lowering arm into the desk, keeping the held prop continuous.
    A.key(grip,"location",b["study"],initial,"CONSTANT")
    A.key(grip,"location",hit-9,initial,"BEZIER")
    A.key(grip,"rotation_euler",b["study"],A.rad((55,0,-8)),"CONSTANT")
    A.key(grip,"rotation_euler",hit-9,A.rad((55,0,-8)),"BEZIER")
    A.key(grip,"location",hit,fitted.translation,"CONSTANT")
    A.key(grip,"rotation_euler",hit,fitted.to_euler(),"CONSTANT")
    landed = prop_world(law,scene,hit)
    law.at(hit+1,landed.translation,landed.to_euler())
    p["opened"].location=BOOK_REST
    p["opened"].rotation_euler.z=-.13
    law.visible(b["study"],hit+3)
    show(p["opened"],(hit+3,end))
    hi=p["highlighter"]
    hi.hand(k,"R",b["study"],line(3),offset=(-.015,-.077,.022),rotation=(62,0,37))
    hi.at(line(3),(.64,-.82,.625),(0,0,.66))
    hi.visible(b["study"],end)
    p["astro"].hand(t,"R",b["study"],b["paper_lift"],offset=(.014,-.118,.023),rotation=(55,1,12))
    astro=prop_world(p["astro"],scene,b["paper_lift"]-1)
    p["astro"].at(b["paper_lift"],astro.translation,astro.to_euler(),"BEZIER")
    p["astro"].at(b["born"]+3,(2.29,.26,2.63),(2.1,-.9,1.9))
    p["astro"].visible(b["study"],b["born"]+4)
    p["syllabus"].at(b["study"],(1.25,-.26,.642),(0,0,.18))
    p["syllabus"].visible(b["study"],end)

    phone=p["phone"]
    phone.hand(w,"L",b["study"],offset=(.042,-.088,-.055),rotation=(88,6,18))
    show(phone.root,(b["study"],b["hall"]),(line(15),end))
    mug=p["mug"]
    mug.hand(mrm,"R",line(13),offset=(.059,-.070,-.040),rotation=(55,0,11))
    mug.visible(line(13),line(14,.45))

    code=p["code"]
    airborne=b["born"]+20
    code.hand(mi,"L",b["study"],airborne,offset=(.029,-.120,.025),rotation=(61,3,2))
    world=prop_world(code,scene,airborne-1)
    code.at(airborne,world.translation,world.to_euler(),"BEZIER")
    for f,pos,rot in ((airborne+23,(-.76,.26,2.57),(1.1,1.5,1.8)),
                      (line(10),(.97,1.06,2.89),(1.9,2.,3.5)),
                      (b["burst"],(.97,1.06,2.89),(1.9,2.,3.5)),
                      (b["burst"]+12,(-.66,.33,1.48),(.5,2.2,5.2)),
                      (b["handbook_lands"],CODE_REST,(0,0,6.08))):
        code.at(f,pos,rot,"BEZIER" if f < b["handbook_lands"] else "CONSTANT")
    grab=b["handbook_grab"]
    bind_world(code,scene,mi.hand("L"),grab,None,
               Matrix.Translation(Vector(CODE_REST))@Euler((0,0,6.08)).to_matrix().to_4x4(),"Michael picks up his handbook")
    show(code.root,(b["study"],b["hall"]),(line(15),end))

    machine=p["booster"]
    set_down=b["socket_reach"]-3
    machine.hand(m,"L",b["mir_entry"],set_down,offset=(.035,-.11,-.094),rotation=(70,0,12))
    from_hand=prop_world(machine,scene,set_down-1)
    machine.at(set_down,from_hand.translation,from_hand.to_euler(),"BEZIER")
    machine.at(set_down+10,BOOSTER_REST,(0,0,-.15))
    machine.visible(b["mir_entry"],end)
    plug=p["plug"]
    insert=b["plug_in"]
    pull=b["unplug"]
    target=Matrix.Translation(SOCKET_PLUG)
    plug.hand(m,"R",b["mir_entry"],insert,offset=(.050,-.024,-.021),rotation=(68,0,-9))
    plug.at(insert,SOCKET_PLUG)
    bind_world(plug,scene,k.hand("R"),pull,line(17),target,"KC pulls from Lab 4")
    at_release=prop_world(plug,scene,line(17)-1)
    plug.at(line(17),at_release.translation,at_release.to_euler(),"BEZIER")
    plug.at(line(17)+12,(4.39,1.65,.094),(0,-.33,.65))
    plug.visible(b["mir_entry"],end)

    show(p["pizza"],(b["study"],end))
    for i,id in enumerate(("slice_a","slice_b")):
        slice_prop=p[id]
        x,y,z=PIZZA
        slice_prop.at(b["study"],(x-.15+.29*i,y+.014,z+.052),(0,0,.28-.38*i))
        if i==0:
            slice_prop.visible(b["study"],line(18))
        else:
            # The steal happens on KC's reaction cut. The button reveals the same slice.
            slice_prop.hand(w,"R",line(18),offset=(.084,-.03,-.015),rotation=(81,8,28))
            show(slice_prop.root,(b["study"],line(18)),(line(19),end))


def faces(cast,plan,audio):
    b,rows,end=(plan[key] for key in ("beats","lines","end"))
    tone=A.Faces(cast,end)
    t=lambda n:rows[n-1]["f0"]
    for who in ("KC","Mir","Michael","Wayne"):
        tone.expr(who,1,b["rewind"]-1,eyes=6,mouth=7)
    expressions = {
        "KC":((t(2),t(7),3,0),(t(7),t(9),6,7),(t(9),t(15),6,4),
              (t(15),t(17),5,5),(t(17),t(18),2,3),(t(18),end,5,4)),
        "Michael":((t(2),t(8),4,0),(t(8),t(9),5,5),(t(9),t(15),6,7),
                   (t(15),t(17),3,4),(t(17),t(18),2,3),(t(18),end,3,4)),
        "Mir":((t(6),t(8),2,3),(t(8),b["surge"],4,3),(b["surge"],t(11),6,7),
               (t(11),t(12),5,7),(t(12),t(17),6,4),(t(17),end,3,4)),
        "Wayne":((t(2),t(8),4,3),(t(8),t(12),6,5),(t(12),t(15),6,7),(t(15),t(18),3,0),
                 (t(18),end,4,3)),
        "Terry":((t(2),t(8),3,0),(t(8),t(9),6,5),(t(17),end,2,3)),
        "MrM":((t(13),t(15),3,0),),
        "Dean":((t(14),t(15),5,5),)
    }
    for who,items in expressions.items():
        for a,z,eyes,mouth in items:
            tone.expr(who,a,z-1,eyes=eyes,mouth=mouth)
    cast_names={"Mr. M":"MrM","Dean Vance":"Dean"}
    for row in rows:
        actor=cast_names.get(row["speaker"],row["speaker"])
        if actor in cast and not row["vo"]:
            tone.lipsync(actor,str(audio/row["file"]),row["start"])
    finalize_stable(tone,2174,blink_until=b["black"])
