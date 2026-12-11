"""Midnight redress of the established Miller Hall lounge and connecting corridor."""
import math

import bpy

from . import props, sets_ep18 as lounge
from .rig import srgb
from .sets_ep04 import color, light, solid
from .sets_ep06 import label
from .util import box, coll, cyl, emit_mat, empty

SOCKET = (5.105, 1.44, .96)
BOOSTER_REST = (4.75, 2.07, .754)
TABLE = lounge.TABLE
DOOR = (3.82, lounge.DOOR_Y)
COLLECTION = "21 Midnight study dressing"


def build():
    room = lounge.build()
    setcol = bpy.data.collections["01 Miller Hall common lounge"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith(("Wayne's student lounge recliner", "USB power block", "Charge station label",
                                "Charging station leg", "Narrow charging table", "Residence quiet hours")):
            bpy.data.objects.remove(obj, do_unlink=True)
    col = coll(COLLECTION)
    dark = color("Midnight espresso finish","382C31")
    brass = color("Lab Four aged brass","9C7549",metal=.44)
    enamel = color("Old outlet ivory","DFD2AA")
    porcelain = color("Black outlet inset","292D40")
    velvet = color("Wine red study placard","552C43")
    letter = color("Quiet hours warm lettering","FFF2CA")
    red = emit_mat("Lab aux red status",srgb("FF457A"),1.6)
    cool = emit_mat("Hall fluorescent milk glass",srgb("A3E9FF"),1.1)
    x,y,z = SOCKET
    solid("Booster station top",col,(.69,.78,.062),(4.80,2.07,.72),dark,bevel=.028)
    for px in (4.53,5.06):
        for py in (1.76,2.38):
            box("Booster station brass legs",col,(.052,.052,.69),(px,py,.37),brass,bevel=.010)
    box("1974 Lab Four outlet",col,(.063,.185,.282),(x+.019,y,z),enamel,bevel=.012)
    for off in (-.042,.042):
        box("Socket slot",col,(.016,.023,.080),(x-.016,y+off,z+.010),porcelain,bevel=.004)
    box("Lab AUX cable trunk",col,(.030,.065,.735),(x+.040,y,.49),brass,bevel=.006)
    # Front of label faces the room along negative X.
    label(col,"Outlet asset tag","LAB 4 AUX",(x-.016,y,z+.22),.075,letter,
                      rotation=(math.pi/2,0,-math.pi/2))
    box("Socket tag backing",col,(.037,.54,.16),(x+.014,y,z+.22),velvet,bevel=.014)
    lounge.sign(setcol,"Quiet hours sign updated","QUIET HOURS","AFTER 11 PM",
                (1.40,3.530,1.73),1.30,velvet,letter)
    lounge.sign(setcol,"Study group notice","MIDTERMS","LOUNGE OPEN LATE",
                (-.11,3.527,2.06),.76,velvet,letter)
    box("1974 Lab 4 hallway breaker",col,(.74,.17,.72),(3.03,6.46,1.75),porcelain,bevel=.030)
    box("Circuit breaker brass badge",col,(.59,.042,.16),(3.03,6.35,1.90),brass,bevel=.009)
    label(col,"1974 Lab 4 AUX badge","1974 LAB 4 AUX",(3.03,6.325,1.905),.056,porcelain,
          rotation=(math.pi/2,0,0))
    box("Circuit breaker lock",col,(.071,.043,.115),(3.23,6.34,1.67),brass,bevel=.01)
    box("Circuit breaker live light",col,(.041,.05,.041),(2.84,6.343,1.67),red,bevel=.006)
    for x in (1.80,4.45):
        box("Hallway ceiling fluorescent",col,(1.70,.32,.08),(x,5.40,3.45),cool,bevel=.020)
    light(col,"Cold corridor fill",(2.58,5.75,3.41),(3.6,4.6,1.05),232,2.35,(.55,.74,1.0),True)
    props.desk_lamp(col,"Warm lounge study lamp",(-.24,-.70,TABLE[2]),glow=(1.,.58,.30))
    return room
