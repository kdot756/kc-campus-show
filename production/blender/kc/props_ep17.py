"""Practical controller props and the Shadow League uniforms."""
import math

from . import rig
from .props_ep12 import Carried
from .sets_ep04 import color
from .sets_ep06 import label
from .sets_ep16 import wire
from .sets_ep17 import FRONT
from .util import box, cyl, emit_mat, empty, sphere

BAT_POINT=(0.,0.,.86)
BALL_RADIUS=.112


def controller(col,name,shadow=False):
    obj=empty(name,col,size=.14)
    shell=color("Vintage enamel gamepad" if not shadow else "Controller obsidian", "E7DCCD" if not shadow else "211B30",
                metal=.06 if not shadow else .30,rough=.40)
    rubber=color("Button grips graphite", "333340",rough=.68)
    indicator=emit_mat("Controller status cyan" if not shadow else "Obsidian controller violet",
                       rig.srgb("69EBEF" if not shadow else "C65CFF"),3.0)
    box("Controller sculpted crossbar",col,(.36,.194,.092),(0,0,0),shell,obj,bevel=.045)
    for side in (-1,1):
        box("Controller angled hand grip",col,(.149,.23,.092),(side*.156,.041,-.005),
            shell,obj,bevel=.047,rot=(0,-side*.080,-side*.293))
        cyl("Recessed thumbstick well",col,.057,.018,(side*.060,.033,.052),rubber,obj,verts=14)
        cyl("Tactile upper thumbstick",col,.034,.029,(side*.060,.033,.071),rubber,obj,
            verts=14,bevel=.008)
    box("Directional pad long arm",col,(.080,.024,.021),(-.145,-.043,.064),rubber,obj,bevel=.008)
    box("Directional pad cross arm",col,(.024,.080,.022),(-.145,-.043,.064),rubber,obj,bevel=.008)
    for j,(x,y) in enumerate(((.10,-.045),(.151,-.071),(.195,-.042),(.148,-.011))):
        button=indicator if shadow or j==0 else color("Gamepad burgundy buttons","914957")
        cyl("Diamond cluster button",col,.016,.016,(x,y,.057),button,obj,verts=10,bevel=.005)
    box("Center start button",col,(.039,.018,.019),(0,-.047,.056),indicator,obj,bevel=.006)
    box("Small controller plug",col,(.056,.033,.034),(0,-.110,.007),rubber,obj,bevel=.007)
    if shadow:
        paths=[((-0.21,.13,.052),(-.168,.092,.055),(-.109,.070,.052),(-.085,-.014,.052),(-.025,-.021,.058)),
               ((.202,.13,.051),(.140,.085,.056),(.108,.087,.056),(.039,.059,.054),(.014,.029,.054))]
        wire(col,"Purple veins on the controller",paths,indicator,.0075).parent=obj
        label(col,"Glyph scratched onto the black controller","IX",(0,-.007,.053),.036,indicator,obj,rotation=(0,0,0))
    return Carried(obj)


def snacks(col):
    root=empty("Wayne's open bag of Hot Cheetos",col,size=.115)
    red=color("Rust orange snack wrapper","C64629",metal=.17,rough=.27)
    dark=color("Inside of opened foil bag","594337",metal=.14,rough=.64)
    cream=color("Peach wrapper lettering","FFE4AE")
    orange=color("Spicy snack curl","F47D29",rough=.65)
    box("Soft crinkled foil pouch",col,(.234,.125,.297),(0,0,.04),red,root,bevel=.043)
    box("Top of foil bag opened",col,(.211,.097,.016),(0,-.002,.190),dark,root,bevel=.035)
    for i in range(5):
        dx=(i-2)*.035
        cyl("Curls visible above torn mouth of bag",col,.020,.073,(dx,.012*math.sin(i*2.3),.195),
            orange,root,verts=7,rot=(.13*i,.47-.19*i,.22*i))
    box("Folded foil bag bottom",col,(.221,.049,.018),(0,.003,-.111),cream,root,bevel=.006)
    label(col,"Hot snack packet label","HOT",(0,-.067,.081),.062,cream,root,rotation=FRONT)
    label(col,"Hot Cheetos packet label","CHEETOS",(0,-.067,.018),.048,cream,root,rotation=FRONT)
    return Carried(root),orange


def phone(col):
    root=empty("Mir's no-service phone",col,size=.08)
    dark=color("Mir phone anodized frame","1A2333",metal=.35)
    cold=emit_mat("Purple locked phone screen",rig.srgb("6D5FC7"),1.55)
    pale=emit_mat("Zero bars caption on phone",rig.srgb("DFE9FF"),2.2)
    box("Pocket phone frame",col,(.205,.032,.315),(0,0,.058),dark,root,bevel=.027)
    box("Small purple phone screen",col,(.176,.004,.274),(0,-.017,.062),cold,root,bevel=.013)
    label(col,"Mir phone status","NO SIGNAL",(0,-.022,.113),.035,pale,root,rotation=FRONT)
    label(col,"Mir phone zero bars","0 BARS",(0,-.022,.051),.052,pale,root,rotation=FRONT)
    return Carried(root)


def stadium_props(col):
    bat=empty("KC's cyan and gold energy bat",col,size=.19)
    gold=color("Energy bat caramel gold","CD9868",metal=.75,rough=.27)
    grip=color("Energy bat smoky graphite grip","1C2635",rough=.67)
    cyan=emit_mat("Energy bat ionized cyan",rig.srgb("7AF5FF"),3.25)
    cyl("Energy bat pommel",col,.055,.045,(0,0,-.147),gold,bat,verts=14,bevel=.01)
    cyl("Bat no-slip handle",col,.045,.32,(0,0,.025),grip,bat,verts=14,bevel=.008)
    cyl("Cyan inner bat barrel",col,.074,.78,(0,0,.607),cyan,bat,verts=14,bevel=.008,r2=.086)
    for j,z in enumerate((.255,.390,.572,.955,1.033)):
        rig.torus("Gold band around energy barrel",col,.068+.004*j,.011,(0,0,z),gold,
                  bat,seg=16,rseg=5)
    label(col,"Letters on energy bat","MILLER",(0,-.078,.782),.059,gold,bat,rotation=FRONT)
    ball=empty("Shadow League pitch",col,size=.15)
    purple=emit_mat("Burning violet pitch core",rig.srgb("D881FF"),4.0)
    hot=emit_mat("Bright seam on the shadow ball",rig.srgb("FFD5FF"),3.7)
    sphere("Flaming purple baseball",col,BALL_RADIUS,(0,0,0),purple,ball,segs=18)
    rig.torus("Single helix seam on shadow baseball",col,BALL_RADIUS,.008,(0,0,0),hot,ball,
              rot=(.39,1.22,.5),seg=20,rseg=5)
    return Carried(bat),Carried(ball)


def shadow_parts(actor,giant=False,cloak=False):
    head=actor["Head"]
    col=head.users_collection[0]
    dark=color("Shadow creature polished slate","2C223C",metal=.25,rough=.43)
    inner=color("Black inside of the hood","151322",rough=.77)
    violet=emit_mat("White eyes in the hood" if cloak else "Fields of purple crystal",
                    rig.srgb("F7EDFF" if cloak else "CB7EF5"),3.2)
    if cloak:
        sphere("Obsidian hood form",col,1,(0,.033,.215),dark,head,scale=(.294,.270,.313),segs=10)
        box("Hooded face opening",col,(.282,.054,.262),(0,-.242,.203),inner,head,bevel=.056)
        torso=actor["Torso"]
        cyl("Tapered shoulder cape",col,.185,.48,(0,.137,.39),dark,torso,verts=5,r2=.305,bevel=.012)
        box("Long cloak hem drape",col,(.515,.16,.57),(0,.137,.02),inner,torso,bevel=.036)
    else:
        box("Cut prism face mask",col,(.340,.101,.313),(0,-.168,.201),dark,head,bevel=.062)
        for side in (-1,1):
            cyl("Obsidian ridge over baseball monster",col,.108,.246,(side*.142,.031,.436),dark,
                head,verts=5,r2=.011,rot=(.19,side*.40,.14))
        torso=actor["Torso"]
        paths=[[(-.24,-.173,.487),(-.120,-.194,.349),(-.061,-.198,.374),(.048,-.180,.20),(.131,-.165,.115)],
               [(.265,-.168,.463),(.174,-.192,.37),(.221,-.183,.331),(.090,-.188,.297)]]
        wire(col,"Visible purple seams following the pitcher's chest",paths,violet,.012).parent=torso
        for side in ("L","R"):
            arm=actor["Arm"+side]
            d=.14 if side=="L" else -.14
            cyl("Crystal slab on pitching shoulder",col,.156,.30,(d,.013,-.06),dark,arm,verts=5,r2=.083)
            wire(col,"Purple fissure forming a pitching stripe",
                 [[(d,-.157,-.157),(d+.021,-.164,-.245),(d-.047,-.176,-.316),
                   (d+.02,-.153,-.405)]],violet,.009).parent=arm
    for x in (-.078,.078):
        box("Two fixed glows in the hollow face",col,(.080,.022,.050),
            (x,-.277 if cloak else -.225,.252),violet,head,bevel=.011,rot=(0,-.085 if x<0 else .085,0))
    if giant:
        jaw=empty("Articulated jaw on shadow pitcher",col,(0,-.183,.157),head,size=.05)
        box("Fractured slate jaw",col,(.326,.112,.112),(0,-.008,-.039),dark,jaw,bevel=.032)
        wire(col,"Purple light beneath the crystal chin",[[(-.113,-.070,-.045),(-.043,-.076,-.058),
              (.004,-.073,-.040),(.052,-.081,-.057),(.109,-.067,-.053)]],violet,.009).parent=jaw
        return jaw
    return None


def helmet(actor):
    head=actor["Head"]
    col=head.users_collection[0]
    obj=empty("Mir's batter helmet",col,(0,0,0),head,.065)
    navy=color("Mir midnight batting shell","253757",rough=.39)
    line=emit_mat("Mir helmet rim cool white",rig.srgb("82CDEE"),1.25)
    sphere("Batter roof cap",col,1,(0,.010,.410),navy,obj,scale=(.232,.218,.104),segs=14)
    box("Short batting visor",col,(.33,.185,.047),(0,-.201,.349),navy,obj,bevel=.021)
    box("Near-side batting helmet ear flap",col,(.054,.158,.205),(-.210,-.014,.249),navy,obj,bevel=.021)
    box("White seam across visor",col,(.30,.019,.013),(0,-.284,.350),line,obj,bevel=.005)
    return obj


def build(col):
    bag,crumb=snacks(col)
    bat,ball=stadium_props(col)
    return dict(kc_pad=controller(col,"KC's original white controller"),
                michael_pad=controller(col,"Michael's white controller"),
                shadow_pad=controller(col,"One obsidian Shadow League controller",True),
                bag=bag,crumb=crumb,phone=phone(col),bat=bat,ball=ball)