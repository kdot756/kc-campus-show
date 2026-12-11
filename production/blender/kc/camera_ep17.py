"""Read the action vertically while cutting on the locked dialogue."""
import math
from mathutils import Vector

from . import anim as A, motion_ep09 as M
from .acting_ep12 import evaluated
from .camera_ep12 import Coverage, ECU, OTS, TRACK, WIDE
from .effects_ep17 import screen_graphics
from .sets_ep17 import BATTER, FIELD_X, JACK, MOUND, ROOF, WALL_HIT
from .util import coll, emit_mat, plane


def build(scene, cast, props, rows, b, end, hit):
    cam = Coverage(scene,shakes=[(b["strikeout"],.014),(b["wall_hit"],.089,9),
       (b["door_slam"],.062,7),(b["portal_open"],.047,9),(b["void_land"],.051,8),
       (b["pitch_miss"],.051,7),(b["grand_slam"],.082,10),(b["roof_hit"],.108,9),
       (b["rug_land"],.048,9),(b["bonk_kc"],.039,7),(b["double_bonk"],.068,7)])
    line = lambda n: rows[n-1]["f0"]

    def follow(who, offset, focus, *, move=None, aim=None):
        root = cast[who]["Root"]
        def track(f,t):
            p = Vector(A.cur(root,"location",f))
            u = M.ease(t)
            return (p+Vector(offset).lerp(Vector(move or offset),u),
                    p+Vector(focus).lerp(Vector(aim or focus),u))
        return track

    def prop_track(prop, offset, focus):
        def track(f,t):
            center = evaluated(scene,prop.root,f).translation
            return center+Vector(offset),center+Vector(focus)
        return track

    def moving(a,z,style,description,lens,track):
        return cam.shot(a,z,style,description,(0,0,0),(0,1,0),lens,track=track)

    start = cam.shot(1,65,WIDE,"L01 - KC walks onto the floating diamond",
         (-32.67,-3.83,.59),(-29.66,2.62,1.58),34,to=(-32.02,-3.54,.76),aim=(-29.55,2.24,1.62))
    cam.shot(65,b["rewind"],TRACK,"L01b - The pitcher gathers the purple ball",
         (-33.04,1.65,1.49),(-28.94,5.65,2.35),37,to=(-32.63,1.99,1.45),aim=(-28.82,5.60,2.58))
    rewind = cam.shot(b["rewind"],line(2),OTS,"Rewind to Miller Hall",
         (-33.02,1.99,1.38),(-28.94,5.64,2.28),40,to=(-32.64,-3.78,.64),aim=(-29.64,2.64,1.72))

    cam.shot(line(2),211,WIDE,"L02 - Two players on the Miller Hall couch",
         (-2.46,1.53,1.51),(.28,-.48,1.06),29,to=(-2.31,1.51,1.49),aim=(.22,-.48,1.10))
    cam.shot(211,274,OTS,"L02b - Twelve to nothing on the screen",
         (.18,-1.20,1.61),(.85,2.16,1.45),42,to=(.23,-1.16,1.58),aim=(1.02,2.16,1.39))
    cam.shot(274,line(3),ECU,"L02c - Michael laughs at KC",
         (.15,.99,1.44),(1.11,-.42,1.20),45,to=(.21,.89,1.43),aim=(1.08,-.42,1.22))

    cam.shot(line(3),b["snack_reveal"],OTS,"L03 - Mir points to the empty snack spot",
         (-3.59,-.33,1.54),(-2.51,1.65,1.17),35,to=(-3.47,-.12,1.55),aim=(-2.50,1.61,1.12))
    cam.shot(b["snack_reveal"],line(4),TRACK,"L03b - Wayne has the open Cheetos bag",
         (2.06,.53,1.44),(3.62,2.20,1.03),38,to=(2.27,.69,1.43),aim=(3.59,2.18,1.13))
    cam.shot(line(4),rows[3]["f1"],ECU,"L04 - Wayne takes another bite",
         (2.32,1.02,1.68),(3.57,2.23,1.42),58,to=(2.46,1.13,1.65),aim=(3.57,2.25,1.38))
    cam.shot(rows[3]["f1"],line(5),TRACK,"Wayne clears the doorway",
         (2.14,.32,1.17),(3.71,3.55,1.03),35,to=(2.66,.55,1.22),aim=(3.69,4.69,1.14))

    cam.shot(line(5),561,OTS,"L05 - Michael keeps taunting",
         (-.01,.98,1.46),(1.15,-.46,1.20),48,to=(.02,.98,1.42),aim=(1.13,-.46,1.26))
    cam.shot(561,line(6),ECU,"L05b - KC grips the controller and snaps",
         (1.05,.36,1.32),(-.65,-.43,1.23),49,to=(.79,.48,1.33),aim=(-.68,-.43,1.24))
    cam.shot(line(6),b["throw"]+1,TRACK,"L06 - KC stands and hurls the controller",
         (-2.62,-.79,1.55),(-.68,.04,1.06),38,to=(-2.45,-.30,1.61),aim=(-.73,.54,1.26))
    cam.shot(b["throw"]+1,line(7),WIDE,"L06b - Mir ducks the controller as it hits drywall",
         (-4.27,.38,1.74),(-2.52,2.51,1.36),32,to=(-4.02,.51,1.69),aim=(-2.49,2.52,1.46))
    cam.shot(line(7),725,ECU,"L07 - Mir checks his dreads",
         (-1.35,.48,1.66),(-2.14,1.92,1.50),43,to=(-1.05,.56,1.62),aim=(-2.11,1.92,1.51))
    cam.shot(725,rows[6]["f1"],TRACK,"L07b - KC storms out and slams the dorm door",
         (1.73,.28,1.31),(3.53,2.59,1.07),36,to=(2.31,.45,1.44),aim=(3.65,3.75,1.16))

    cam.shot(rows[6]["f1"],line(8),OTS,"Dorm door slams shut",
         (2.42,.51,1.55),(3.69,3.13,1.25),33,to=(2.48,.52,1.42),aim=(3.63,3.10,1.17))
    cam.shot(line(8),843,WIDE,"L08 - The lamplight on an empty college quad",
         (22.21,-2.26,1.64),(25.15,1.77,1.40),36,to=(22.86,-1.67,1.52),aim=(25.37,1.98,1.37))
    cam.shot(843,line(9),TRACK,"L08b - A hooded silhouette rounds the stone pillar",
         (24.16,-.26,1.52),(27.60,5.03,1.54),35,to=(24.79,-.25,1.57),aim=(26.61,1.90,1.48))
    cam.shot(line(9),938,ECU,"L09 - The figure offers help",
         (24.92,1.04,1.83),(26.61,1.85,2.13),50,to=(25.02,1.04,1.83),aim=(26.61,1.85,2.15))
    cam.shot(938,985,OTS,"L09b - An obsidian gamepad glows between them",
         (25.32,-.01,1.57),(25.90,1.53,1.36),42,to=(25.53,.07,1.56),aim=(25.91,1.53,1.40))
    cam.shot(985,line(10),TRACK,"L09c - KC snatches the controller",
         (25.20,-.58,1.62),(25.89,1.48,1.42),37,to=(25.42,-.29,1.54),aim=(25.84,1.64,1.38))

    cam.shot(line(10),rows[9]["f1"],WIDE,"L10 - KC charges back into the room",
         (1.82,.10,1.37),(3.55,3.62,1.13),29,to=(2.15,-.30,1.42),aim=(2.28,2.33,1.09))
    cam.shot(rows[9]["f1"],1098,ECU,"KC plugs in the controller and presses Start",
         (.01,2.03,1.12),(1.32,2.00,.80),35,to=(.20,2.05,1.06),aim=(1.44,1.92,.92))
    cam.shot(1098,line(11),TRACK,"The TV pulls all three into the vortex",
         (-.72,-2.31,1.61),(.78,1.31,1.43),37,to=(-.65,-2.06,1.75),aim=(.94,1.95,1.54))

    cam.shot(line(11),1174,WIDE,"L11 - All three friends land inside the Shadow League",
         (-34.42,-5.11,3.40),(-28.24,4.47,1.51),39,
         to=(-33.96,-4.51,3.12),aim=(-28.09,4.56,1.48))
    cam.shot(1174,line(12),ECU,"L11b - Michael panics about the physics",
         (-29.33,9.48,1.82),(-27.15,8.63,1.43),47,
         to=(-29.11,9.33,1.80),aim=(-27.16,8.61,1.48))
    cam.shot(line(12),1286,WIDE,"L12 - The pitcher blocks their way home",
         (-30.12,1.82,1.07),(-28.71,5.93,2.01),34,to=(-27.87,1.70,1.22),aim=(-28.63,5.93,2.17))
    cam.shot(1286,line(13),TRACK,"L12b - Purple fastball brushes past Mir's helmet",
         (-27.53,2.07,1.55),(-25.63,4.47,1.48),38,
         to=(-27.01,2.29,1.51),aim=(-25.67,4.42,1.36))

    cam.shot(line(13),1409,ECU,"L13 - Mir gets zero bars on his phone",
         (-27.88,4.02,1.83),(-25.58,4.38,1.41),37,to=(-27.51,3.92,1.83),aim=(-25.67,4.38,1.35))
    cam.shot(1409,1467,OTS,"L13b - Mir grabs his dreads as Michael dives",
         (-27.85,3.41,1.85),(-25.74,4.42,1.36),36,to=(-27.55,3.36,1.78),aim=(-25.68,4.43,1.36))
    moving(1467,line(14),TRACK,"L13c - Michael slides safely back to second",36,
           follow("Michael",(-2.58,1.84,1.92),(-.72,.24,.48),
                  move=(-2.38,1.77,1.73),aim=(-.71,.25,.43)))
    moving(line(14),b["quiet"],ECU,"L14 - KC grips the energy bat and takes the plate",40,
           follow("KC",(.69,-2.19,1.73),(.06,.01,1.30),
                  move=(1.22,-2.10,1.68),aim=(.08,.01,1.26)))
    cam.shot(b["quiet"],b["grand_slam"]+3,WIDE,"The pitcher lets go and KC takes his swing",
         (-27.59,-2.37,1.08),(-29.76,.78,1.28),32,to=(-27.81,-2.17,1.14),aim=(-29.71,.73,1.38))
    moving(b["grand_slam"]+3,b["roof_hit"],TRACK,"The ball races through the roof",32,
           prop_track(props["ball"],(-2.66,-2.9,.37),(0,.36,.13)))
    flash = cam.shot(b["roof_hit"],line(15),WIDE,"The Shadow League roof breaks",
         (-32.63,4.23,3.75),ROOF,38,to=(-32.84,4.34,3.69),aim=(-29.10,8.56,6.45))

    cam.shot(line(15),b["crumble"],TRACK,"L15 - The three land back on the Miller Hall rug",
         (-3.24,-1.01,2.15),(-.06,.71,1.33),27,to=(-2.79,-.91,2.12),aim=(-.01,.68,1.11))
    cam.shot(b["crumble"],1702,OTS,"L15b - The controller crumbles to dust",
         (2.04,1.28,.90),(.69,.43,.20),39,to=(1.96,1.39,.98),aim=(.65,.47,.39))
    cam.shot(1702,line(16),WIDE,"L15c - Back in the dorm", (1.08,-2.10,1.96),(.05,.81,1.22),29,to=(1.04,-1.83,1.94),aim=(.04,.73,1.22))
    cam.shot(line(16),1806,ECU,"L16 - Michael tells KC off",
         (-.05,-1.14,1.67),(.79,.22,1.41),43,to=(-.13,-1.18,1.66),aim=(.41,.22,1.41))
    cam.shot(1806,line(17),TRACK,"L16b - Michael bonks KC with the regular controller",
         (-.29,-1.59,1.70),(-.35,.42,1.39),31,to=(-.39,-1.56,1.68),aim=(-.45,.41,1.40))
    cam.shot(line(17),1919,OTS,"L17 - Mir tries to make the math work",
         (-.08,-.37,1.73),(.10,1.62,1.43),45,to=(.00,-.27,1.72),aim=(.10,1.62,1.44))
    cam.shot(1919,1987,ECU,"L17b - Mir's brain is melting",
         (.15,-.13,1.71),(.10,1.61,1.45),50,to=(.13,-.02,1.70),aim=(.10,1.60,1.48))
    cam.shot(1987,b["black"],WIDE,"KC and Michael bonk Mir at the same time",
         (.04,-1.61,1.89),(.09,1.74,1.35),27,to=(.04,-1.58,1.88),aim=(.09,1.76,1.37))
    plane("Final black frame",coll("Blackout"),9,9,(0,-90,1),emit_mat("Black",(0,0,0),1))
    cam.shot(b["black"],end,"BLACK","Cut to black",(0,-94,1),(0,-90,1),48)
    scene.camera=start
    screen_graphics(coll("06 Camera-bound story graphics"),rewind,flash,b)
    return cam.shots
