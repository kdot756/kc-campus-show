"""Every-frame spacing audit for EP20: flags any two visible characters whose bodies come closer than a
comfortable gap (root-to-root and torso-to-torso), and any limb that enters another character's torso.
Writes renders/EP20/spacing.json with the worst moments grouped into continuous spans."""
import json
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
scene = bpy.context.scene
CAST = ("KC", "Mir", "Michael", "Wayne", "Terry", "Nia", "MrM", "Dean")
ROOT_MIN = .78        # R6 bodies are ~0.6 m wide; below this shoulders/arms touch
LIMB_MIN = .26        # a hand or forearm this close to another torso centre is inside it
parts = {n: {k: bpy.data.objects.get(f"{n}_{k}") for k in ("Root", "Torso", "Head")} for n in CAST}


def hand(n, side):
    return bpy.data.objects.get(f"{n}_Hand{side}") or bpy.data.objects.get(f"{n}_Arm{side}")


hits = []
for f in range(1, scene.frame_end+1):
    scene.frame_set(f)
    # Anyone already inside the café wall (y > 4.4 on the patio) is out of sight.
    vis = [n for n in CAST if parts[n]["Root"] and not parts[n]["Root"].hide_render
           and not (parts[n]["Root"].matrix_world.translation.x < 0 and parts[n]["Root"].matrix_world.translation.y > 4.4)]
    for i, a in enumerate(vis):
        ra = parts[a]["Root"].matrix_world.translation
        ta = parts[a]["Torso"].matrix_world.translation
        for b in vis[i+1:]:
            rb = parts[b]["Root"].matrix_world.translation
            tb = parts[b]["Torso"].matrix_world.translation
            d = min((Vector((ra.x, ra.y)) - Vector((rb.x, rb.y))).length,
                    (Vector((ta.x, ta.y)) - Vector((tb.x, tb.y))).length)
            if d < ROOT_MIN:
                hits.append((f, a, b, "bodies", round(d, 2)))
        for b in vis:
            if b == a:
                continue
            tb = parts[b]["Torso"].matrix_world.translation + Vector((0, 0, .15))
            for side in ("L", "R"):
                h = hand(a, side)
                if h and (h.matrix_world.translation - tb).length < LIMB_MIN:
                    hits.append((f, a, b, "hand-in-body", round((h.matrix_world.translation - tb).length, 2)))
spans = []
for f, a, b, kind, d in hits:
    key = (a, b, kind)
    if spans and spans[-1]["key"] == list(key) and f - spans[-1]["f1"] <= 2:
        spans[-1]["f1"] = f
        spans[-1]["min"] = min(spans[-1]["min"], d)
    else:
        spans.append(dict(key=list(key), f0=f, f1=f, min=d))
(HERE/"renders"/"EP20"/"spacing.json").write_text(json.dumps(spans, indent=1), encoding="utf-8")
