"""Episode 6 dressing for the existing Miller Hall lounge, office and hallway."""

import math

import bpy

from . import props, props_ep02, sets_ep02
from .sets import floor_mat, paint, point
from .sets_ep04 import color, light, solid
from .util import box, coll, cyl, emit_mat, empty
from .rig import srgb

ROOM_RIGHT = sets_ep02.LW / 2
HALL_Y = sets_ep02.DOOR_Y
HALL_END = 11.65
PING_PONG = (-1.32, 1.01)
LECTERN = (.45, -2.10)
LECTERN_TOP = .87
KC_CHAIR = (-.64, -1.23)
ROW_X = (.54, 1.89)
ROW_Y = (.07, 1.12, 2.17)
STACK = (2.79, 2.54)


def label(col, name, text, loc, size, mat, parent=None, rotation=(0, 0, 0), align="CENTER"):
    data = bpy.data.curves.new(name, type="FONT")
    data.body, data.size = text, size
    data.align_x, data.align_y = align, "CENTER"
    obj = bpy.data.objects.new(name, data)
    col.objects.link(obj)
    obj.parent = parent
    obj.location, obj.rotation_euler = loc, rotation
    data.materials.append(mat)
    return obj


def folding_chair(col, name, loc, yaw=0):
    chair = empty(name, col, loc)
    chair.rotation_euler.z = yaw
    frame = color("Folding Chair Steel", "778389", metal=.48)
    vinyl = color("Folding Chair Ochre", "a88c54", rough=.69)
    floorcap = color("Folding Chair Foot", "323235", rough=.85)
    solid(name+" Seat", col, (.60, .51, .045), (0, -.018, .377), vinyl, chair, bevel=.021)
    solid(name+" Back", col, (.668, .053, .156), (0, .268, .85), vinyl, chair, bevel=.021)
    for i, x in enumerate((-.351, .351)):
        for j, (start, end) in enumerate((
            ((x, -.249, .02), (x, .275, .88)),
            ((x, .274, .02), (x, -.19, .37)),
        )):
            bar = props_ep02._rod(f"{name} Tube {i}.{j}", col, start, end, .018, frame, chair)
            bar["solid"] = True
            box(f"{name} Foot {i}.{j}", col, (.053, .073, .037), start, floorcap, chair, bevel=.007)
        cyl(f"{name} Hinge {i}", col, .027, .020, (x, .048, .274), frame, chair, axis="X")
    return chair


def board(col):
    root = empty("Floor Meeting Whiteboard", col, (1.23, 2.79, 1.82))
    white = color("Whiteboard Ceramic", "e8e7da", rough=.38)
    trim = color("Whiteboard Aluminum", "737d82", metal=.35)
    ink = color("Dry Erase Ink", "152c38", rough=.67)
    blue = color("Dry Erase Blue", "276887")
    solid("Whiteboard Frame", col, (1.62, .043, .80), (0, 0, 0), trim, root, bevel=.018)
    box("Whiteboard Face", col, (1.55, .025, .73), (0, -.031, 0), white, root, bevel=.013)
    facing = (math.pi/2, 0, 0)
    label(col, "Floor Meeting Title", "FLOOR MEETING", (0, -.048, .09), .144, ink, root, facing)
    label(col, "Floor Meeting Time", "8:00 PM", (0, -.05, -.105), .106, blue, root, facing)
    box("Marker Tray", col, (1.46, .108, .028), (0, -.044, -.369), trim, root, bevel=.009)
    cyl("Blue Whiteboard Marker", col, .013, .143, (.44, -.08, -.341), blue, root, axis="X")
    for i, x in enumerate((-.70, .70)):
        solid(f"Board Stand {i}", col, (.048, .047, 1.43), (x, .012, -1.08), trim, root)
        box(f"Board Foot {i}", col, (.105, .30, .06), (x, -.09, -1.79), trim, root)


def fan(col):
    root = empty("Lounge Box Fan", col, (2.96, -2.69, 0))
    root.rotation_euler.z = -.72
    plastic = color("Box Fan Ivory", "e2d7b7")
    grill = color("Box Fan Metal Grill", "898881", metal=.28)
    blade = color("Box Fan Blades", "b7b8ad")
    dark = color("Box Fan Interior", "535d60")
    for i, x in enumerate((-.265, .265)):
        solid(f"Fan Side {i}", col, (.064, .18, .58), (x, 0, .333), plastic, root, bevel=.021)
    for i, z in enumerate((.064, .602)):
        solid(f"Fan Frame {i}", col, (.54, .18, .051), (0, 0, z), plastic, root, bevel=.017)
    box("Fan Back", col, (.49, .027, .495), (0, .078, .333), dark, root, bevel=.019)
    center = empty("Fan Rotor", col, (0, .021, .333), root)
    cyl("Fan Hub", col, .063, .064, (0, -.015, 0), plastic, center, axis="Y", bevel=.012)
    for i in range(5):
        yaw = i * math.tau / 5
        box(f"Fan Blade {i}", col, (.10, .031, .176), (.14*math.sin(yaw), 0, .14*math.cos(yaw)), blade, center,
            rot=(.25, yaw, 0), bevel=.021)
    for i in range(-9, 10):
        box(f"Fan Grill {i}", col, (.48, .012, .009), (0, -.095, .335+i*.026), grill, root, bevel=.002)
    cyl("Fan Dial", col, .033, .023, (.16, -.027, .63), dark, root, bevel=.006)


def add_corridor(hall):
    start = ROOM_RIGHT + 3.5
    bpy.data.objects.remove(bpy.data.objects["LHall_End"], do_unlink=True)
    length = HALL_END - start
    center = (start + length/2, HALL_Y)
    tile = floor_mat("HallFloor", (.86, .84, .78), (.72, .7, .64), "tiles")
    upper = paint("HallUpper", (.93, .89, .78))
    lower = paint("MeetingHallLower", srgb("57767c"))
    skirting = color("Meeting Hall Trim", "c0bca8")
    box("Extended Hall Tile", hall, (length, 2.4, .1), (*center,-.05), tile, bevel=0)
    box("Extended Hall Ceiling", hall, (length, 2.4, .1), (*center,2.65), color("Meeting Hall Ceiling", "c5bfaf"), bevel=0)
    solid("Extended Hall End", hall, (.12, 2.4, 2.6), (HALL_END+.06,HALL_Y,1.3), upper, bevel=0)
    for side in (-1, 1):
        y = HALL_Y + side*1.26
        solid(f"Extended Hall Wall {side}", hall, (length, .12, 2.6), (center[0],y,1.3), upper, bevel=0)
        box(f"Extended Hall Wainscot {side}", hall, (length, .027, .99), (center[0], y-side*.072,.495), lower, bevel=0)
        box(f"Extended Hall Trim {side}", hall, (length, .038, .069), (center[0], y-side*.085,1.02), skirting)
    for x in (8.33, 10.32):
        props.door(hall, f"Extended Hall Room {x}", x, HALL_Y+1.168, facing=-1)
        props.ceiling_panel(hall, f"Extended Hall Fixture {x}", (x,HALL_Y,2.556))
    props.bulletin_board(hall, "Hall Student Notices", (9.56,HALL_Y+1.163,1.59))


def build():
    lounge = sets_ep02.build_lounge()
    office = sets_ep02.build_office()
    room = bpy.data.collections["Set_Lounge"]
    hall = bpy.data.collections["Set_LoungeHall"]
    office_col = bpy.data.collections["Set_Office"]
    names = bpy.data.objects
    lounge["pingpong"].location = (*PING_PONG, 0)
    lounge["pingpong"].rotation_euler.z = math.pi/2
    # Clear the signing end of the original table and leave the paddles at the far end.
    for obj in list(lounge["pingpong"].children):
        if any(s in obj.name for s in ("StudyNote", "Pencil", "Paddle0")):
            bpy.data.objects.remove(obj, do_unlink=True)
    names["CouchA"].location.y = -.83
    names["CouchB"].location = (3.018, .63, 0)
    names["CouchB"].rotation_euler.z = -math.pi/2
    names["Armchair"].location = (-2.86, 1.57, 0)
    names["Armchair"].rotation_euler.z = 1.4
    names["Beanbag"].location = (-2.86, -2.58, 0)
    names["FloorLamp"].location = (3.15,1.90,0)
    names["LClockH"].rotation_euler.y = math.radians(-126)
    names["LClockM"].rotation_euler.y = math.pi
    board(room)
    fan(room)
    oak = props.wood("Attendance Table Wood", srgb("816851"))
    steel = color("Attendance Table Frame", "43484b", metal=.24)
    lectern = empty("Attendance Table", room, (*LECTERN, 0))
    solid("Attendance Table Top", room, (1.05, .64, .066), (0, 0, LECTERN_TOP-.033), oak, lectern, bevel=.017)
    for i, x in enumerate((-.43, .43)):
        for j, y in enumerate((-.237, .237)):
            solid(f"Attendance Table Leg {i}.{j}", room, (.048,.048,LECTERN_TOP-.058),
                  (x,y,(LECTERN_TOP-.058)/2), steel, lectern, bevel=.007)
    kc_chair = folding_chair(room, "KC Folding Chair", (*KC_CHAIR, 0), -math.pi/2)
    rows = [folding_chair(room, f"Floor Meeting Chair {j+1}.{i+1}", (x,y,0))
            for j,y in enumerate(ROW_Y) for i,x in enumerate(ROW_X)]
    # Rotate the familiar lounge door outside the walking lane before the meeting starts.
    lounge["door_hinge"].rotation_euler.z = math.radians(-102)
    office["closet_hinge"].rotation_euler.z = math.radians(-131)
    label(office_col, "Confiscated Closet Placard", "CONFISCATED", (31.41, 1.471, 2.155), .129,
          emit_mat("Closet Sign White", srgb("fff2c5"), .65), rotation=(math.pi/2,0,0))
    add_corridor(hall)
    lamps = coll("EP06 Lights")
    for obj in bpy.data.collections["Light_Lounge"].objects:
        if obj.name.startswith("LoungeLight"):
            obj.data.energy *= .56
            obj.data.use_shadow = False
    light(lamps, "Meeting Warm Key", (-.50,-.96,2.69), (0,.23,1.0), 120, 2.85, (1,.86,.73), shadows=True)
    light(lamps, "Meeting Cool Fill", (-1.57,2.25,2.61), (-.70,0,1), 83, 2.36, (.52,.72,1))
    light(lamps, "Hall Approach", (8.28,HALL_Y,2.52), (7.15,HALL_Y,1.08), 162, 2.43, (1,.87,.72), shadows=True)
    light(lamps, "Hall Spill", (10.69,HALL_Y,2.55), (9.89,HALL_Y,1.05), 127, 2.1, (.82,.92,1))
    light(lamps, "Confiscated Shelf Key", (31.65,.61,2.57), (31.63,1.46,1.12), 115, 1.25, (1,.83,.67), shadows=True)
    for bulb in bpy.data.lights:
        if hasattr(bulb, "use_shadow_jitter"):
            bulb.use_shadow_jitter = False
    cyan = point(lamps, "Ghost Bounce", (-1.15,.06,1.2), 0., (.04,.69,1), .52)
    cyan.data.use_shadow = False
    return room, office_col, hall, kc_chair, rows, cyan
