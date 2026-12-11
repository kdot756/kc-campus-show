"""Measure Michael's real foot slide + arm pump + torso lean in ep35.blend (same slip metric as anim_lab.py).
Usage: blender -b ep35.blend --gpu-backend opengl -P measure_michael.py -- [who] [f0] [f1]"""
import sys, math, json
import bpy
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
WHO = args[0] if args else 'Michael'; F0 = int(args[1]) if len(args) > 1 else 1065; F1 = int(args[2]) if len(args) > 2 else 1134
sc = bpy.context.scene; G = 0.0; BASE = .012


def verts(o, dg):
    e = o.evaluated_get(dg); me = e.to_mesh(); mw = o.matrix_world; v = [mw @ x.co for x in me.vertices]; e.to_mesh_clear(); return v


prev = {}; slips = []; acc_max = 0.; minz = 9.; arm = []; lean = []; travel = 0.; lastroot = None; contact_frames = 0
for f in range(F0, F1 + 1):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    R = bpy.data.objects[WHO + '_Root']
    if R.hide_render: continue
    rp = R.matrix_world.translation.copy()
    if lastroot is not None: travel += (rp.xy - lastroot.xy).length
    lastroot = rp
    for side in ('R', 'L'):
        vs = verts(bpy.data.objects[f'{WHO}_Leg{side}Mesh'], dg); i = min(range(len(vs)), key=lambda k: vs[k].z)
        minz = min(minz, vs[i].z); con = vs[i].z < G + BASE + .012; pl = prev.get(side)
        if pl and pl['c'] and con and pl['f'] == f - 1:
            s = (vs[pl['i']].xy - pl['p']).length; slips.append(s); print("SLIP", f, side, round(s,3), flush=True) if s > .02 else None; acc = pl['acc'] + s; acc_max = max(acc_max, acc); contact_frames += 1
            prev[side] = dict(f=f, i=i, p=vs[i].xy.copy(), c=True, acc=acc)
        else:
            prev[side] = dict(f=f, i=i, p=vs[i].xy.copy(), c=con, acc=0.)
    T = bpy.data.objects[WHO + '_Torso']; A = bpy.data.objects[WHO + '_ArmR']
    arm.append(math.degrees(A.rotation_euler.x)); lean.append(math.degrees(T.rotation_euler.x + R.rotation_euler.x))
res = dict(who=WHO, frames=[F0, F1], travel_m=round(travel, 3), contact_frames=contact_frames,
           max_slip_per_frame=round(max(slips or [0]), 4), mean_slip_per_frame=round(sum(slips) / max(1, len(slips)), 4),
           max_accum_slip_per_contact=round(acc_max, 4), min_leg_z=round(minz, 4),
           armR_x_range=[round(min(arm), 1), round(max(arm), 1)], torso_lean_mean=round(sum(lean) / max(1, len(lean)), 1),
           torso_lean_range=[round(min(lean), 1), round(max(lean), 1)])
print('FOOTSLIDE', json.dumps(res), flush=True)
