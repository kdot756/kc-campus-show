"""Perf-only harness: build an episode's sets+cast+blocking, run Perf, then measure foot slide in-process.
Usage: blender -b --factory-startup --gpu-backend opengl -P pintest.py -- epNN Who:f0:f1 ... [dbg=Who:f0:f1]"""
import sys, importlib, json
from pathlib import Path
import bpy
from mathutils import Vector
B = Path('/opt/kc/Youtube/Shorts Rebrand/KC Campus Show/production/blender'); sys.path.insert(0, str(B))
a = sys.argv[sys.argv.index('--') + 1:]; E = importlib.import_module(a[0]); V = E.V
specs = [x for x in a[1:] if not x.startswith('dbg=')]
for x in a[1:]:
    if x.startswith('dbg='):
        w, f0, f1 = x[4:].split(':'); V.DBG_PIN.update((w + '_Root', f) for f in range(int(f0), int(f1) + 1))
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
cast = E.new_cast(); mains = [n for n in cast if n not in E.EXTRAS]
try: segs = E.blocking(cast)
except TypeError: segs = E.blocking()
perf = V.Perf(bpy.context.scene, fluid=True)
for s0, s1, sid, moves in segs:
    line = next((r for r in E.P['lines'] if r['f0'] <= s0 < max(r['f1'], E.nxt(r['id']))), None)
    spk = E.WHO.get(line['speaker'], line['speaker']) if line else None
    for n, mv in moves.items(): perf.run(cast[n], s0, s1, mv, speaking=(n == spk and not line['vo']), seed=sum(map(ord, n)) + s0)
sc = bpy.context.scene
def verts(o, dg):
    e = o.evaluated_get(dg); me = e.to_mesh(); v = [o.matrix_world @ x.co for x in me.vertices]; e.to_mesh_clear(); return v
if specs == ['all']:
    vis = {}
    for s0, s1, sid, moves in segs:
        for n in moves: vis.setdefault(n, []).append((s0, s1))
    specs = []
    for n, w in vis.items():
        w.sort(); cur = None
        for x, y in w:
            if cur and x <= cur[1]: cur[1] = max(cur[1], y)
            else:
                if cur: specs.append(f'{n}:{cur[0]}:{cur[1] - 1}')
                cur = [x, y]
        specs.append(f'{n}:{cur[0]}:{cur[1] - 1}')
for spec in specs:
    W, F0, F1 = spec.split(':'); F0, F1 = int(F0), int(F1); prev = {}; sl = []; sp = []; mz = 9.
    for f in range(F0, F1 + 1):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for s in ('R', 'L'):
            vs = verts(bpy.data.objects[f'{W}_Leg{s}Mesh'], dg); i = min(range(len(vs)), key=lambda k: vs[k].z); mz = min(mz, vs[i].z)
            con = vs[i].z < .024; pl = prev.get(s)
            if pl and pl[2] and con and pl[3] == f - 1:
                d = (vs[pl[0]].xy - pl[1]).length; sl.append(d)
                if d > .01: sp.append((f, s, round(d, 3)))
            prev[s] = (i, vs[i].xy.copy(), con, f)
    print('PINTEST', W, F0, F1, 'max', round(max(sl or [0]), 4), 'mean', round(sum(sl) / max(1, len(sl)), 4), 'minz', round(mz, 4), 'n_spikes', len(sp), 'top', sorted(sp, key=lambda q: -q[2])[:6], flush=True)
for x in a[1:]:
    if x.startswith('dbg='):
        w, f0, f1 = x[4:].split(':')
        for f in range(int(f0), int(f1) + 1):
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); R = bpy.data.objects[w + '_Root']; out = []
            for s in ('R', 'L'):
                vs = verts(bpy.data.objects[f'{w}_Leg{s}Mesh'], dg); v = min(vs, key=lambda q: q.z); out.append((s, round(v.x, 3), round(v.y, 3), round(v.z, 4)))
            print('REAL', w, f, 'root', tuple(round(q, 3) for q in R.location), 'rot', tuple(round(__import__('math').degrees(q), 1) for q in R.rotation_euler), out,
                  'legs', [tuple(round(__import__('math').degrees(q), 1) for q in bpy.data.objects[w + '_Leg' + s].rotation_euler) for s in 'RL'], flush=True)
