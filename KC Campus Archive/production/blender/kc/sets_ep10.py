"""Build Java Junction and the connected blocks of Main Street at twilight."""

import math
import random

import bpy

from .rig import srgb
from .sets import area, floor_mat, point
from .sets_ep04 import color, solid
from .sets_ep06 import label
from .sets_ep09 import aim, bench, brick, double_doors, oak, text
from .util import box, coll, cyl, emit_mat, mat, sphere
from .props_ep09 import ribbon

JAVA, MILLER = -11.00, 15.00
JAVA_DOOR, DORM_DOOR = 3.36, 4.24
LANDING = .22
SEAT = (JAVA - 3.10, 4.86)
NAPKIN = (JAVA - 3.16, 5.71, .982)


def table(col, name, x, y, wood, iron, z=.84, radius=.45):
    cyl(name + " top", col, radius, .055, (x, y, z), wood, verts=32, bevel=.012)["solid"] = True
    cyl(name + " post", col, .067, z, (x, y, z / 2), iron, verts=14)["solid"] = True
    cyl(name + " foot", col, radius * .68, .058, (x, y, .029), iron, verts=16, bevel=.011)["solid"] = True


def chair(col, x, y, name, wood, iron):
    solid(name + " seat", col, (.635, .50, .060), (x, y - .018, .478), wood, bevel=.028)
    solid(name + " back", col, (.640, .056, .34), (x, y - .322, .798), wood, bevel=.018)
    for dx in (-.248, .248):
        for dy in (-.204, .174):
            solid(name + " leg", col, (.058, .059, .440), (x + dx, y + dy, .22), iron, bevel=.008)


def café():
    col = coll("01 Java Junction inside")
    x = JAVA
    cream = color("Café warm plaster", "C6AB8F")
    deep = color("Café dark teal paint", "365F65")
    wood = color("Café varnished walnut", "895B42", rough=.43)
    iron = color("Café satin bronze", "3D3C42", rough=.39, metal=.30)
    chalk = emit_mat("Café chalk lettering", srgb("F4DFC4"), .85)
    tile = floor_mat("Java Junction floor tile", srgb("818D86"), srgb("B4AA91"), "tile")
    box("Café floor", col, (9.60, 6.37, .10), (x, 6.485, -.05), tile, bevel=0)["noclip"] = True
    solid("Café rear wall", col, (9.60, .16, 3.49), (x, 9.72, 1.745), cream, bevel=0)
    solid("Café west wall", col, (.144, 6.37, 3.49), (x - 4.80, 6.485, 1.745), cream, bevel=0)
    for y, length in ((5.06, 3.40), (9.25, .93)):
        solid("Café east wall by staff exit", col, (.144, length, 3.49), (x + 4.80, y, 1.745), cream, bevel=0)
    # Keep the staff passage open all the way to the alley.
    solid("Staff passage lintel", col, (.16, 1.99, .80), (x + 4.80, 7.79, 3.07), cream, bevel=0)
    box("Staff passage side wall", col, (1.90, .13, 2.52), (x + 5.70, 8.84, 1.26), deep, bevel=.008)
    box("Staff passage floor", col, (2.28, 2.05, .10), (x + 5.85, 7.79, -.05), tile, bevel=0)["noclip"] = True
    box("Café ceiling", col, (9.66, 6.37, .092), (x, 6.485, 3.536), cream, bevel=0)
    box("Back teal paneling", col, (9.50, .048, 1.23), (x, 9.61, .615), deep)
    box("Back wall chair rail", col, (9.50, .062, .077), (x, 9.575, 1.234), wood, bevel=.009)
    for dx in (-4.70, 4.70):
        box("Side café wood trim", col, (.04, 3.04, .11), (x + dx, 4.89, .055), wood, bevel=.009)

    counter = x + .45
    solid("Counter paneled base", col, (3.48, .72, .94), (counter, 7.34, .47), deep, bevel=.035)
    solid("Counter walnut top", col, (3.62, .798, .093), (counter, 7.34, 1.005), wood, bevel=.028)
    for j in range(11):
        box("Counter face walnut fluting", col, (.054, .029, .765),
            (counter - 1.54 + .308 * j, 6.976, .469), wood, bevel=.008)
    solid("Café service sideboard", col, (4.55, .36, .913), (x, 9.44, .458), deep, bevel=.023)
    solid("Café sideboard worktop", col, (4.62, .39, .093), (x, 9.43, .963), wood, bevel=.020)
    chrome = color("Espresso brushed copper", "A27854", metal=.47, rough=.25)
    black = color("Espresso matte charcoal", "38353C", rough=.37)
    box("Espresso machine", col, (.92, .35, .565), (x - 1.28, 9.43, 1.27), black, bevel=.058)
    box("Espresso brushed front", col, (.80, .033, .216), (x - 1.28, 9.236, 1.42), chrome, bevel=.024)
    box("Espresso drip tray", col, (.77, .29, .050), (x - 1.28, 9.23, 1.043), chrome, bevel=.009)
    for side in (-.22, .22):
        cyl("Espresso group", col, .069, .090, (x - 1.28 + side, 9.155, 1.261), chrome, verts=16)
        box("Espresso portafilter", col, (.085, .183, .038), (x - 1.28 + side, 9.026, 1.217), black, bevel=.012)
    for i in range(5):
        cyl("Stacked espresso cup", col, .065, .129 - .009 * i,
            (x - 1.60 + .155 * i, 9.40, 1.61), cream, verts=16, bevel=.008, r2=.049)

    wax = color("Pastry gold", "BD854F")
    bread = color("Pastry rose sugar", "CA917A")
    glass = mat("Café display glass", srgb("A2CCD6"), rough=.19, alpha=.14)
    pc = x - .61
    solid("Pastry case base", col, (1.09, .60, .068), (pc, 7.38, 1.091), iron, bevel=.023)
    for side in (-1, 1):
        box("Pastry case end", col, (.017, .61, .484), (pc + side * .536, 7.387, 1.35), glass, bevel=0)
    box("Pastry case clear face", col, (1.067, .018, .48), (pc, 7.070, 1.35), glass, bevel=0)
    box("Pastry case clear top", col, (1.085, .61, .020), (pc, 7.381, 1.594), glass, bevel=0)
    for shelf_z in (1.145, 1.358):
        box("Pastry case shelf", col, (1.047, .533, .025), (pc, 7.36, shelf_z), chrome, bevel=.009)
        for i in range(4):
            sphere("Fresh café pastry", col, .116, (pc - .36 + i * .24, 7.317, shelf_z + .065),
                   wax if (i + round(shelf_z*10)) % 3 else bread, scale=(1.05, .71, .51), segs=10)
    box("Till pedestal", col, (.44, .302, .089), (x + 1.83, 7.503, 1.095), black, bevel=.016)
    box("Till display", col, (.37, .057, .247), (x + 1.83, 7.47, 1.255), black, bevel=.017, rot=(.24, 0, 0))

    for i, (dx, words, entries) in enumerate(((-.62, "JAVA JUNCTION", "ESPRESSO   |   COLD BREW"),
                                              (1.79, "PASTRIES", "MUFFINS   |   CROISSANTS"))):
        dark = color("Café chalkboard black", "314143")
        box("Café chalkboard wood frame", col, (2.15, .070, .91), (x + dx, 9.61, 2.56), wood, bevel=.033)
        box("Café chalkboard inset", col, (2.045, .025, .802), (x + dx, 9.563, 2.56), dark, bevel=.014)
        text(col, f"Café menu title {i}", words, (x + dx, 9.546, 2.707), .175, chalk)
        text(col, f"Café menu items {i}", entries, (x + dx, 9.545, 2.413), .095, chalk)
    box("Cafe staff cabinet", col, (.78, .25, .96), (x + 4.20, 9.47, 1.29), wood, bevel=.032)
    for i, tone in enumerate(("A1796E", "637F7D", "CF9C61", "ABB69A")):
        box("Café retail coffee bag", col, (.263, .148, .324), (x + 3.55 + .29 * i, 9.39, 1.90),
            color(f"Café package {i}", tone), bevel=.035, rot=(0, .07 * (-1) ** i, 0))
    table(col, "Mir round table", x - 3.15, 5.98, wood, iron, z=.858, radius=.441)
    chair(col, *SEAT, "Mir café chair", wood, iron)
    table(col, "Window round table", x - 3.52, 7.76, wood, iron, z=.775, radius=.415)
    cyl("Second table sugar jar", col, .073, .13, (x - 3.61, 7.82, .883), cream, verts=15, bevel=.006)
    box("Napkin dispenser bronze body", col, (.193, .141, .173), NAPKIN, chrome, bevel=.031)
    box("Napkin dispenser ivory napkins", col, (.144, .017, .111),
        (NAPKIN[0], NAPKIN[1] - .077, NAPKIN[2] + .003), chalk, bevel=.008)

    shade = color("Café pendant shade", "876448", rough=.43, metal=.24)
    pendant = emit_mat("Café pendant opal bulb", srgb("FFE0A4"), 1.65)
    for dx, dy in ((-.52, 6.33), (1.44, 6.35), (-3.46, 5.70)):
        cyl("Pendant stem", col, .0173, .50, (x + dx, dy, 3.239), iron, verts=9)
        cyl("Pendant copper bell", col, .246, .205, (x + dx, dy, 2.938), shade, verts=15, bevel=.016, r2=.103)
        sphere("Pendant warm globe", col, .088, (x + dx, dy, 2.836), pendant, scale=(1.0, 1.0, .54), segs=12)
    key = aim(area(col, "Café soft warm key", (x - .34, 4.79, 3.31), (0, 0, 0), 278, 5.2,
                   (1, .90, .77), size_y=2.9), (x, 6.22, .85))
    key.data.use_shadow = False
    light = point(col, "Café warm contact shadows", (x - .69, 6.27, 3.41), 62, (1, .93, .78), .021)
    bounce = aim(area(col, "Café window fill", (x - 2, 3.69, 2.34), (0, 0, 0), 79, 4.2,
                      (.77, .88, 1), size_y=2.2), (x, 6.04, 1.06))
    bounce.data.use_shadow = False
    return col, (key, light, bounce)


def shopfront(col, x, width, paint, glass, iron, light, sign, trim):
    y = JAVA_DOOR
    box("City row building", col, (width, 5.24, 6.88), (x, y + 2.71, 3.44), paint, bevel=.032)
    box("City lit plate display", col, (width - .44, .078, 1.69), (x, y + .054, 1.34), glass, bevel=.010)
    box("City storefront sign fascia", col, (width - .21, .143, .56), (x, y + .015, 2.76), iron, bevel=.017)
    text(col, "City storefront lettering", sign, (x, y - .064, 2.75), .249 if width > 4 else .195, light)
    for side in (-1, 1):
        at = x + width * side * .262
        box("City storefront frame", col, (.095, .055, 1.79), (at, y, 1.31), iron, bevel=.011)
        for z in (4.20, 5.69):
            box("City apartment window trim", col, (.952, .097, 1.128), (at, y + .055, z), trim, bevel=.015)
            box("City apartment window pane", col, (.810, .044, .965), (at, y - .014, z), glass, bevel=.012)
            box("City apartment window division", col, (.039, .027, .945), (at, y - .046, z), iron, bevel=.006)


def sidewalk():
    c = coll("02 Main Street and Miller Hall")
    asphalt = color("Main Street violet asphalt", "474B5C", rough=.95)
    sidewalk = color("Main Street concrete", "ABA9AA", rough=.91)
    seam = color("Main Street expansion joints", "777889", rough=.89)
    stone = color("Miller Hall limestone", "D5C3A8", rough=.82)
    iron = color("Main Street painted iron", "29323E", metal=.26)
    warm = emit_mat("Street golden lamp glass", srgb("FFD59A"), 2.0)
    white = color("Street cream crosswalk paint", "EBDCC7")
    gold = color("Street yellow paint", "D3A040")
    campus = brick("Miller Hall red brick", "8E4D46", "794044", "B58D7D", "XZ")
    grass = color("Oakridge twilight lawn", "495E45", rough=.91)
    glass = color("Downtown shop glass", "414A64", metal=.20, rough=.27)
    mint = emit_mat("Java Junction mint tubing", srgb("AEE8CC"), 1.49)
    plum = color("Java Junction plum facade", "6B4A5B")
    lit = emit_mat("Shop lettering warm", srgb("FFD2A4"), 1.35)
    planks = color("Java Junction painted teal", "3D6467")

    for n, xy, size, matl, z in (
        ("Ground", (0, 0), (83, 55), grass, -.151),
        ("Main Street road", (-.4, -4.19), (63, 7.85), asphalt, -.098),
        ("North sidewalk", (-.4, 1.38), (63, 4.10), sidewalk, -.049),
        ("South sidewalk", (-.4, -9.22), (63, 2.02), sidewalk, -.051),
        ("Campus approach walk", (MILLER, 3.39), (14, 3.84), sidewalk, -.056),
    ):
        box(n, c, (*size, .098), (*xy, z), matl, bevel=0)["noclip"] = True
    for x in range(-28, 31, 4):
        if abs(x + 6) > 4 and abs(x - 8) > 3:
            box("Main Street yellow center dash", c, (2.34, .126, .009), (x, -4.19, -.043), gold, bevel=.003)
        box("Main Street sidewalk expansion joint", c, (.023, 3.80, .004), (x + .44, 1.49, .006), seam, bevel=0)
    for x in (-6.60, 8.70):
        for j in range(7):
            box("Main Street painted crosswalk", c, (2.24, .336, .009), (x, -.91 - .52 * j, -.043), white, bevel=.006)
    cyl("City fire hydrant body", c, .137, .61, (3.82, -.55, .31), color("Hydrant enamel", "AC3B40"),
        verts=13, bevel=.010)["solid"] = True
    cyl("City fire hydrant bonnet", c, .194, .123, (3.82, -.55, .61), color("Hydrant enamel", "AC3B40"),
        verts=13, r2=.12)
    for side in (-1, 1):
        cyl("Hydrant side cap", c, .079, .133, (3.82 + .16 * side, -.55, .425),
            color("Hydrant cap brass", "BB7060"), axis="X", verts=12, bevel=.007)

    j = JAVA
    for side, lo, hi in ((-1, -4.80, -1.52), (1, 1.52, 4.80)):
        mid, width = j + (lo + hi) / 2, hi - lo
        solid("Java Junction lower facade", c, (width, .22, .48), (mid, JAVA_DOOR, .24), plum, bevel=.015)
        for offset in (lo + .035, (lo + hi) / 2, hi - .035):
            solid("Java Junction window mullion", c, (.076, .169, 2.08), (j + offset, JAVA_DOOR, 1.502), iron, bevel=.008)
        solid("Java Junction picture window", c, (width - .10, .022, 1.995),
              (mid, JAVA_DOOR + .015, 1.50), mat("Java Junction clear glass", srgb("B1CEDD"), alpha=.098, rough=.24), bevel=0)
        box("Java Junction stone window ledge", c, (width + .02, .262, .07), (mid, JAVA_DOOR - .057, .51), stone, bevel=.010)
    box("Java Junction sign band", c, (9.69, .26, 1.00), (j, JAVA_DOOR + .002, 3.04), plum, bevel=.028)
    box("Java Junction painted name panel", c, (4.08, .09, .52), (j, JAVA_DOOR - .175, 3.09), planks, bevel=.032)
    text(c, "Java Junction exterior letters", "JAVA JUNCTION", (j, JAVA_DOOR - .230, 3.08), .33, mint)
    box("Java Junction copper roof cap", c, (9.73, .38, .215), (j, JAVA_DOOR, 3.58), iron, bevel=.024)
    leaves = double_doors(c, "Java Junction glass door", j, JAVA_DOOR, 0, -1)
    entrance = tuple((hinge, math.copysign(174, angle)) for hinge, angle in leaves)
    table(c, "Java Junction patio round table", j - 3.30, 2.71, color("Outdoor oak table", "856448"), iron, z=.80, radius=.382)
    bulb = emit_mat("Patio string gold", srgb("FFDD9E"), 2.5)
    coords = [(j - 4.66 + i * .26, 2.52, 2.89 + .26 * ((i - 16) / 16) ** 2) for i in range(33)]
    ribbon(c, "String light cable", None, coords, .014, iron)
    for i, (x, y, z) in enumerate(coords[::2]):
        sphere(f"Patio hanging bulb {i}", c, .045, (x, y, z - .036), bulb, scale=(.81, .81, 1.18), segs=10)
    for x, w, tone, word in ((-23.6, 5.20, "735368", "RECORD SHOP"), (-18.4, 4.84, "805C58", "MAIN ST BOOKS"),
                              (-1.75, 5.60, "815553", "CORNER PIZZA"), (4.18, 5.65, "645669", "CITY MARKET")):
        shopfront(c, x, w, color("City masonry " + tone, tone), glass, iron, lit, word, stone)
    rose = emit_mat("Pizza sign pink neon", srgb("FFA174"), 2.30)
    ribbon(c, "Neon pizza outline", None, [(-1.98, 3.245, 3.63), (-.97, 3.245, 3.47), (-1.61, 3.245, 4.19),
           (-1.98, 3.245, 3.63)], .030, rose)
    for a, z in ((-1.49, 3.83), (-1.63, 3.65), (-1.32, 3.61)):
        sphere("Neon pizza topping", c, .039, (a, 3.232, z), rose, segs=9)

    for i, (x,y,w,h) in enumerate(((-27, 14, 6, 8.6), (-19,13,6,11.7), (-11,16,5,8.4), (-3,17,6.8,13.4),
                                    (6,17,6.9,10.3),(16,18,7.1,10.8),(24,16,6.0,13.5),
                                    (-22,-15.9,5.5,8.8),(-14,-15.7,6.1,9.5),(-5,-15.5,7,10.1),
                                    (4,-16.7,7.1,7.9),(13,-16.2,6,11.0),(21,-14.9,6.1,8.6))):
        tone = ("5F586C", "6B5B72", "62586B", "69697E")[i % 4]
        box("Skyline masonry", c, (w, 4.9, h), (x, y, h / 2), color("Twilight skyline " + tone, tone), bevel=.028)
        for z in range(3, int(h), 2):
            for side in (-1, 1):
                box("Skyline window band", c, (w*.78,.066,.307), (x, y + side*2.49,z),
                    color("Skyline blue windows", "504E67") if z%3 else color("Skyline warm windows","957484"), bevel=.012)
    for i, (x, y) in enumerate(((-18,-9.43),(-9,-9.30),(-1,-9.54),(8,-9.33),(16,-9.31),(24,-9.34),
                                (7.38,4.26),(11.4,5.38),(21.7,4.80),(27.0,1.95))):
        oak(c, 40+i, x, y, 3.45 + .39*(i%3), i%3!=1)
    lamps = []
    for i,x in enumerate((-21.1,-16.3,-10.3,-4.8,1.5,5.61,11.0,18.8,24.6)):
        y = -.67
        cyl("Main Street lamp base",c,.116,.201,(x,y,.101),iron,verts=12)["solid"] = True
        cyl("Main Street lamp pole",c,.043,2.79,(x,y,1.41),iron,verts=10,r2=.031)["solid"] = True
        box("Street lantern opal",c,(.234,.226,.367),(x,y,2.922),warm,bevel=.033)
        cyl("Street lantern cap",c,.16,.154,(x,y,3.159),iron,verts=4,r2=.014)
        lamp = point(c,f"Street lamp pool {i}",(x,y+.11,2.82),52,(1,.756,.48),.083)
        lamp.data.use_shadow = False
        lamps.append(lamp)

    campus_x = 7.10
    for side in (-1, 1):
        solid("Campus walk gate block",c,(.40,.43,1.63),(campus_x+side*2.17,4.05,.815),campus,bevel=.021)
        box("Campus walk stone cap",c,(.53,.57,.154),(campus_x+side*2.17,4.05,1.678),stone,bevel=.025)
    box("Campus branding sign",c,(3.15,.13,.39),(campus_x,4.03,1.47),planks,bevel=.021)
    text(c,"Oakridge State lettering","OAKRIDGE STATE",(campus_x,3.953,1.47),.243,mint)

    x, y = MILLER, DORM_DOOR
    for side in (-1, 1):
        solid("Miller residence wing",c,(5.03,.53,6.10),(x+side*4.02,y+.19,3.05),campus,bevel=.016)
        for dx in (2.74,4.26,5.80):
            for z in (1.87,3.53,5.08):
                box("Miller sash limestone",c,(.93,.118,1.25),(x+side*dx,y-.125,z),stone,bevel=.024)
                box("Miller sash dark glass",c,(.802,.030,1.10),(x+side*dx,y-.197,z),
                    color("Dorm sapphire glass","52627A",rough=.28,metal=.22),bevel=.020)
                box("Miller sash mullion",c,(.041,.033,1.088),(x+side*dx,y-.220,z),iron,bevel=.005)
        solid("Miller stone pilaster",c,(.352,.24,5.91),(x+side*1.93,y+.025,3.07),stone,bevel=.023)
    solid("Miller front wall over doors",c,(3.01,.41,3.37),(x,y+.119,4.45),campus,bevel=.017)
    box("Miller Hall lintel band",c,(4.89,.335,.48),(x,y-.152,3.254),stone,bevel=.029)
    text(c,"Miller Hall engraved title","MILLER HALL",(x,y-.329,3.257),.322,iron)
    box("Miller cornice",c,(13.44,.67,.224),(x,y-.003,6.06),stone,bevel=.024)
    for i, (front, height) in enumerate(((2.79,.109),(3.09,LANDING))):
        depth=y+1.11-front
        solid("Miller entrance tread",c,(6.32-.16*i,depth,.108),(x,front+depth/2,height-.054),stone,bevel=.014)
    dorm = double_doors(c, "Miller oak and glass door", x, y, LANDING, 1)
    solid("Dorm entry left wall",c,(.115,2.67,2.65),(x-1.55,y+1.36,LANDING+1.325),plum,bevel=.008)
    solid("Dorm entry right wall",c,(.115,2.67,2.65),(x+1.55,y+1.36,LANDING+1.325),plum,bevel=.008)
    box("Dorm entry marble floor",c,(3.12,2.65,.09),(x,y+1.33,LANDING-.05),stone,bevel=.0)["noclip"] = True
    box("Dorm foyer warm painted back",c,(3.14,.14,2.55),(x,y+2.68,LANDING+1.275),cream_color(),bevel=.020)
    foyer = point(c,"Miller foyer spill",(x,y+1.11,2.19),57,(1,.79,.56),.087)
    foyer.data.use_shadow = False
    bench(c, x-3.44, 2.42, 0)
    hedge = color("Dorm clipped hedge", "526349")
    for dx in (-6.1, 4.38, 6.08):
        box("Miller planter lip",c,(1.63,.74,.23),(x+dx,3.62,.115),stone,bevel=.032)
        box("Miller clipped hedge",c,(1.55,.66,.62),(x+dx,3.63,.49),hedge,bevel=.093)
    set_sky_details(c)
    sun = bpy.data.lights.new("Last sunlight on Main Street","SUN")
    sun.energy,sun.angle,sun.color = 1.09,math.radians(4),(1,.78,.67)
    key = bpy.data.objects.new(sun.name,sun)
    c.objects.link(key)
    key.rotation_euler=(math.radians(48),math.radians(-26),math.radians(-16))
    data=bpy.data.lights.new("Twilight blue bounce","SUN")
    data.energy,data.color,data.use_shadow=.47,(.59,.68,1),False
    fill=bpy.data.objects.new(data.name,data)
    c.objects.link(fill)
    fill.rotation_euler=(math.radians(-35),math.radians(22),0)
    return c, entrance, dorm


def cream_color():
    return color("Miller foyer cream","C49076")


def set_sky_details(col):
    cream = emit_mat("Crescent moon warm opal",srgb("FFE4BF"),1.25)
    sky = emit_mat("Bright twilight pinpoints", srgb("E6DBF8"),1.35)
    rng = random.Random(1158)
    for side in (-1,1):
        y=side*25.5
        for ix in range(26):
            x=-31+ix*2.49+rng.uniform(-.51,.61)
            z=rng.uniform(10.6,20.9)
            if ix%5==0:
                z -= 2.05
            box("Little city star",col,(.036,.029,.034),(x,y,z),sky,bevel=.006)
    # Construct the crescent as a single ribbon so there are no coplanar sky surfaces.
    cx, cy, cz = 11.6, 23.0, 10.8
    vertices = []
    for k in range(32):
        a=math.radians(-96+192*k/31)
        for inward in (False, True):
            r=.715-(.21+.06*math.cos(a))*(1 if inward else 0)
            u=math.cos(a)*r
            if inward:
                u-=.083*math.cos(a)
            vertices.append((cx-u,cy,cz+math.sin(a)*r))
    mesh=bpy.data.meshes.new("Crescent moon surface")
    mesh.from_pydata(vertices,[],[(2*k,2*k+2,2*k+3,2*k+1) for k in range(31)])
    mesh.materials.append(cream)
    moon=bpy.data.objects.new("Twilight crescent moon",mesh)
    col.objects.link(moon)


def build():
    outside, entrance, dorm = sidewalk()
    inside, lamps = café()
    return inside, outside, entrance, dorm, lamps
