"""Check shot continuity, actual door crossings and the latte path."""

import json
import math
import traceback
from pathlib import Path

import bpy
from mathutils import Vector


SC = bpy.context.scene
LOG = Path(__file__).resolve().parent / "renders" / "EP10" / "motion-check.txt"
OBJECTS = bpy.data.objects
MARKERS = {marker.name: marker.frame for marker in SC.timeline_markers}


def check():
    notes, issues = [], []

    def expect(test, issue):
        if not test:
            issues.append(issue)

    cuts = json.loads(SC.camera["shots"])
    expect(cuts[0]["f0"] == 1 and cuts[-1]["f1"] == SC.frame_end + 1
           and all(a["f1"] == b["f0"] for a, b in zip(cuts, cuts[1:])), "Shot spans do not tile the program.")
    cup = OBJECTS["KC held clear iced latte"]
    cafe = MARKERS["Cafe"]
    gaps = []
    move, spin = 0, 0
    for shot in cuts:
        previous = None
        for frame in range(shot["f0"], shot["f1"]):
            SC.frame_set(frame)
            if frame >= cafe and cup.hide_render:
                gaps.append(frame)
            matrix = SC.camera.matrix_world.copy()
            if previous is not None:
                move = max(move, (matrix.translation - previous.translation).length)
                a, b = previous.to_quaternion(), matrix.to_quaternion()
                spin = max(spin, math.degrees(2 * math.acos(min(1, abs(a.dot(b))))))
            previous = matrix
    notes.append(f"Peak camera movement within a cut {move:.3f} m or {spin:.2f} degrees per frame.")
    expect(move < .26 and spin < 6, "The camera jumps inside a shot.")

    def cross(who, label, door_y, first, last, heading):
        actor, hinge = OBJECTS[who + "_Root"], OBJECTS[label + " left"]
        passed, previous = [], None
        for frame in range(first, last + 1):
            SC.frame_set(frame)
            y = actor.matrix_world.translation.y
            if previous is not None and (y - door_y) * heading >= 0 > (previous - door_y) * heading:
                passed.append(frame)
                expect(not actor.hide_render, f"{who} briefly disappears at the {label} threshold.")
                expect(abs(hinge.rotation_euler.z) > math.radians(95), f"{who} reaches the {label} before it is open.")
            previous = y
        expect(len(passed) == 1, f"{who} needs one continuous crossing at the {label}, found {passed}.")
        notes.append(f"{who} passes {label} at {passed}.")

    cross("Terry", "Java Junction glass door", 3.36, MARKERS["Java Open"], MARKERS["Terry Out"], -1)
    for who in ("KC", "Mir", "Michael"):
        cross(who, "Java Junction glass door", 3.36, MARKERS["Shockwave"] - 10, MARKERS["Dash"] + 5, -1)
    cross("MrM", "Miller oak and glass door", 4.24, MARKERS["Mrm"], MARKERS["Mrm Out"], -1)
    cross("Dean", "Miller oak and glass door", 4.24, MARKERS["Dean"], MARKERS["Dean Out"], -1)
    cross("Mir", "Miller oak and glass door", 4.24, MARKERS["Recoil"], MARKERS["Button"] + 10, 1)

    maya = OBJECTS["Maya_Root"]
    staff_x = -6.20
    staff_pass = None
    for frame in range(MARKERS["Shockwave"], MARKERS["Street"]):
        SC.frame_set(frame)
        if not maya.hide_render and maya.location.x >= staff_x:
            staff_pass = frame
            break
    expect(staff_pass is not None, "Maya does not cross the staff passage before the street cut.")
    notes.append(f"Maya takes the Java Junction staff passage at frame {staff_pass}.")

    fill = OBJECTS["Latte liquid level"]
    outlet = OBJECTS["Confidence chip splash contact"]
    stream = sorted((ob for ob in SC.objects if ob.name.startswith("Continuous iced latte stream")), key=lambda ob: ob.name)
    expect(cup.parent == OBJECTS["KC_ArmR"], "The iced latte is not attached to KC's grip.")
    expect(not gaps, f"The cup disappears in program frames {gaps[:10]}.")
    SC.frame_set(MARKERS["Windup"])
    full = fill.scale.z
    SC.frame_set(MARKERS["Splash"])
    hit = outlet.matrix_world.translation
    tip = stream[-1].matrix_world @ Vector((0, 0, .5))
    error = (tip - hit).length
    expect(error < .045 and not stream[-1].hide_render, "The latte stream misses the chip.")
    SC.frame_set(MARKERS["Quiet"])
    empty = fill.hide_render and fill.scale.z < .05 and not cup.hide_render
    expect(full > .98 and empty, "The cup does not drain while remaining in KC's hand.")
    expect(OBJECTS["Golem_Root"].hide_render, "The collapsed Golem remains visible.")
    notes.append(f"Coffee tip is {error:.3f} m from the chip at the splash cue.")
    notes.append("The same cup stays in KC's hand from Java Junction into the end shot.")

    golem = OBJECTS["Golem_Root"]
    SC.frame_set(MARKERS["Collapse"] - 1)
    # The root has no parent. Its keyed location remains current across visibility changes.
    boss = golem.location.xy.copy()
    SC.frame_set(MARKERS["Collapse"] + 1)
    bpy.context.view_layer.update()
    pieces = [ob.location.xy for ob in SC.objects
              if ob.name.startswith("Golem dislocated granite block") and not ob.hide_render]
    stone_error = max(((piece - boss).length for piece in pieces), default=100)
    expect(len(pieces) >= 20 and stone_error < 2.4, "The crumbling blocks jump away from the Golem's last pose.")
    notes.append(f"{len(pieces)} crumbling pieces within {stone_error:.2f} m of the Golem.")

    return notes + issues + [f"{len(issues)} motion continuity issues."]


try:
    LOG.write_text("\n".join(check()) + "\n", encoding="utf-8")
except Exception:
    LOG.write_text(traceback.format_exc(), encoding="utf-8")
    raise
