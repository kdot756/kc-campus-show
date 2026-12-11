"""TEMPLATE for a new KC Campus Show episode scene (EPNN). Derived from production/blender/ep35.py (structure and every V.* call order
are copied from its main()). HOW TO USE: copy to production/blender/ep<NN>.py  (NN >= 34, e.g. 37), replace every '@NN@' with the two-digit number,
then fill the TODO blocks. Never edit EP01-EP33. Never edit a check to make it pass. Keep this file compiling (python3 -m py_compile).
The scene is built by: cd "$B" && timeout 60m nice -n 10 blender -b --factory-startup --gpu-backend opengl -P ep@NN@.py
"""
import json, math, random, sys, traceback
from pathlib import Path
import bpy
from mathutils import Vector
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kc import anim as A, rig
from kc import v21_show as V
from kc import vivid as VV                      # vivid town: sky, clouds, houses, storefronts, trees, lampposts, fences, road, skyline
from kc.v21_show import tag, asset, string_lights, cone, FRONT
from kc.camera_ep12 import WIDE, ECU, TRACK, OTS  # NEVER plan the same preset twice in a row (Coverage raises)
from kc.util import box, coll, cyl, sphere, empty, emit_mat
from kc.sets_ep04 import color, light, solid
from kc.sets_ep06 import label
from ep12 import scene_audio

EP = 'EP@NN@'
ROOT = HERE.parents[1]; AUD = ROOT / ('Audio/' + EP); REPORT = HERE / ('renders/' + EP)
P = json.loads((AUD / 'timeline.json').read_text(encoding='utf-8')); END = P['end']
ROWS = {r['id']: r for r in P['lines']}; B = P['beats']
WHO = {}  # TODO speaker label in the script -> actor name, e.g. {'Mr. M': 'MrM', 'Dean Vance': 'Dean'}
def at(lid, t=0): r = ROWS[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
def nxt(lid):
    ids = [r['id'] for r in P['lines']]; i = ids.index(lid)
    return P['lines'][i + 1]['f0'] if i + 1 < len(ids) else END - 3

SX = 0.   # set origins: keep sets far apart on X (EP35 uses 0, 40, 80)


# ------------------------------------------------------------------ sets (one function per set; tag everything the dressing check reads)
def hero_set():
    c = coll(EP + ' hero set'); s = 'hero'
    floor = color('Hero floor', '3D7EA6'); wall = color('Hero wall', '1F7A8C')
    solid('Hero floor', c, (16, 16, .15), (SX, 0, -.09), floor)
    tag(solid('Hero back wall', c, (16, .2, 5), (SX, 6.1, 2.5), wall), s, 'wall_surface', None)
    # TODO: >= 8 dressing props (tag(..., s, 'dressing', 'prop-id')) and >= 2 wall details (tag(..., s, 'wall_detail', 'id')) per interior set.
    # TODO: windows/picture window onto a vivid town (VV.*), checker floor, wainscot/trim, pendant lamps. Decor: o['noclip'] = True. Props actors touch: solid.
    light(c, 'Hero key', (SX - 1, -7, 6), (SX, 1, 1.3), 4200, 12, (1, .88, .76))
    light(c, 'Hero rim', (SX + 6, 5, 4.5), (SX, 0, 1.4), 1800, 6, (1, .45, .7))
    return c


# ------------------------------------------------------------------ cast
EXTRAS = {}  # TODO extras each need a distinct outfit= id (see EXTRAS in ep35.py)


def new_cast():
    cast = V.build_cast(['KC', 'Mir', 'Michael', 'Wayne'], {k: dict(v) for k, v in EXTRAS.items()})  # TODO add this episode's mains
    for n, a in cast.items(): V.mark_actor(a, n)
    return cast


# ------------------------------------------------------------------ blocking: (f0, f1, set_id, {actor: move})
def blocking(cast):
    S = []
    end0 = END - 3
    Hh = lambda x, y: (SX + x, y, 0)
    # Move kinds: stand lookup walk run sprint stomp stagger crouch duck dive prone sit sitslide jump land leap swing flinch
    # fields: kind p0 p1 yaw yaw1 pose={Part:(x,y,z)} impact= at= up= heavy= h= ground=
    S.append((1, nxt('L01'), 'hero', dict(KC=dict(kind='stand', p0=Hh(0, 0), yaw=180))))   # TODO one entry per beat; time them to line IDs/beats
    S.append((nxt('L01'), end0, 'hero', dict(KC=dict(kind='walk', p0=Hh(0, 0), p1=Hh(2, -2), yaw=150))))
    return S


# SHOTS: {line_id: [(STYLE, subject, listener_or_None[, opts])]}; opts: prefer=[az offsets], dist=metres, fixed=((x,y,z),(tx,ty,tz)[,focal_mm])
# Rules: no two consecutive identical presets; ECU on a giant is an unreadable slab (use WIDE/TRACK); stunt lines get WIDE/TRACK with whole bodies.
SHOTS = {
    'L01': [(WIDE, 'KC', None), (TRACK, 'KC', None)],   # TODO every line ID in the timeline needs an entry
}
STUNT_LINES = ()      # TODO line IDs with big action: shots get stunt=True
THREAT = None        # TODO actor everyone looks at during panic lines (ep35: 'Golem')
PANIC_LINES = ()      # TODO line IDs where everyone is scared (panic faces + head turns + camera_fx panic)
HUD = [('B0_HOOK', 'STAKES\n100%'), ('B1_STAKES', 'STAKES\n50%')]   # TODO >= 3 numeric states; names must be keys of B (beats in the mix file)
SETS = {}             # exterior/common_room sets that need extras: {'id': dict(kind='exterior', area=(x0, x1, y0, y1, z))}


def effects(cast, c):
    """TODO: sparks, dust, lasers, beacons. Every effect object: o['noclip'] = True and V.show_window(o, [(f0, f1)], END)."""
    return empty('FX anchor', c, (SX, 0, 0))


def main():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene; V.render_settings(scene, END)
    V.sky(scene, '2F80ED', '9AD0FF', .75)  # vivid sky; a pale horizon at strength 1.0 washes the sets out
    hero_set()
    cast = new_cast(); mains = [n for n in cast if n not in EXTRAS]
    c = coll(EP + ' props and effects')
    # TODO hand props: V.handprop(cast['KC'], 'R', 'name', 'trophy'); show them with V.show_window(prop, [(f0, f1)], END)
    segs = blocking(cast)
    perf = V.Perf(scene, fluid=True)
    PANIC_WIN = [(at(l), nxt(l)) for l in PANIC_LINES]
    perf.panic = PANIC_WIN
    windows = {n: [] for n in mains}
    for a, b, sid, moves in segs:
        line = next((r for r in P['lines'] if r['f0'] <= a < max(r['f1'], nxt(r['id']))), None)
        spk = WHO.get(line['speaker'], line['speaker']) if line else None
        perf.focus_name = THREAT if THREAT in moves and any(x <= a < y for x, y in PANIC_WIN) else spk  # heads turn to the threat in panic lines, else to the speaker
        perf.focus = Vector(moves[perf.focus_name]['p0']) if perf.focus_name in moves else None
        for n, mv in moves.items():
            perf.run(cast[n], a, b, mv, speaking=(n == spk and not line['vo']), seed=sum(map(ord, n)) + a)
            windows[n].append((a, b))
    V.secondary({n: cast[n] for n in mains}, END)
    for n in mains: V.visibility(cast[n], windows[n] + [(END - 3, END + 1)], END)
    beacon = effects(cast, c)
    for n in EXTRAS: V.visibility(cast[n], [(END + 5, END + 6)], END)
    H = V.sample_heads(scene, {n: cast[n] for n in mains}, END)
    shots = V.Shots(scene, cast, H, shakes=[(8, .04)])   # TODO (beat_frame, amplitude) for every impact
    shots.kscale = 1.6
    seg_set = lambda f: next(s for a, b, s, m in segs if a <= f < b)
    def inwin(n, f0, f1):  # contiguous performance windows count as one
        ws = sorted(windows.get(n, [])); cur = None
        for x, y in ws:
            cur = [x, y] if cur is None or x > cur[1] else [cur[0], max(cur[1], y)]
            if cur[0] <= f0 and f1 <= cur[1]: return True
        return False
    for i, row in enumerate(P['lines']):
        a = row['f0'] if i else 1; b = nxt(row['id'])
        plan = SHOTS[row['id']]; cap = 45 if row['id'] == 'L01' else 72   # hook shots <= 1.5 s, others <= 2.4 s
        n = max(min(len(plan), (b - a) // 24), math.ceil((b - a) / cap), 1)
        cuts = [a + round((b - a) * k / n) for k in range(n + 1)]
        for k in range(n):
            st, subj, lis, *opt = plan[k % len(plan)]; opt = opt[0] if opt else {}
            f0, f1 = cuts[k], cuts[k + 1]
            if not inwin(subj, f0, f1):
                subj = next((m for m in mains if inwin(m, f0, f1)), None)
                if subj is None: subj = next(m for m in mains if any(x <= f0 + 1 < y for x, y in windows[m]))
            shots.add(f0, f1, st, subj, row['id'] + ' ' + str(k + 1), listener=lis if lis and inwin(lis, f0, f1) else None,
                      set_id=seg_set(f0), stunt=row['id'] in STUNT_LINES, prefer=opt.get('prefer'), dist=opt.get('dist'), fixed=opt.get('fixed'))
    cov = shots.cov
    impacts = [B[k] for k in B if k.startswith('IMPACT_') or k == 'SMASH']
    V.camera_fx(scene, cov, END, panic=tuple(PANIC_LINES), extra_shakes=[], footfalls=perf.footfalls)
    V.loop_to_opening(scene, cov, {n: cast[n] for n in mains}, END, keep_objects=[beacon])
    V.IMPACTS[:] = impacts
    rep = V.place_extras(scene, cov.shots, cast, {n: cast[n] for n in EXTRAS}, SETS, H, END, None)
    # exterior episodes instead: rep = V.place_extras_framed(..., defer_verify=True) and AFTER faces.finalize(): rep += V.LAST_VERIFY()  (see ep34.py)
    V.hitstop(cast, impacts, 3)
    V.squash(cast, perf)
    V.action_fx(scene, coll(EP + ' action FX'), cast, perf, END, heavy=())   # heavy=('Golem',) etc. for giants
    V.fx_finalize(scene, cov, cast, END)
    V.hud(scene, coll(EP + ' stakes HUD'), cov.shots, HUD, B, END, hold=45, plate=False)  # white text + thick black outline, no box, 1.5 s per state
    faces = A.Faces({n: cast[n] for n in mains + list(EXTRAS)}, END)
    mood = {}   # TODO line_id -> eyes index (5 = scared); mouth=5 when eyes == 5
    for row in P['lines']:
        who = WHO.get(row['speaker'], row['speaker']); e = mood.get(row['id'], 0)
        for nme in mains: faces.expr(nme, row['f0'], nxt(row['id']), eyes=e, mouth=5 if e == 5 else 0)
        faces.expr(who, row['f0'], row['f1'], eyes=e)
        faces.lipsync(who, str(AUD / row['file']), row['start'])
    V.react_faces(faces, segs, mains, skip=('Gary', 'SantaFig', 'Golem', 'Hulk', 'Officer'))
    V.danger_faces(faces, segs, mains, skip=('Gary', 'SantaFig', 'Golem', 'Hulk', 'Officer'), panic=PANIC_WIN)  # keep Gary's face: eyes=2 mouth=8
    faces.finalize()
    V.pop_light(scene, [(SX, 6.1, -3.0)])   # one (x, y, z) per set centre
    scene_audio(scene, P, AUD, EP)
    from kc.sets_ep08 import smooth_materials
    smooth_materials()
    for name, frame in B.items(): scene.timeline_markers.new(name, frame=frame)
    meta = dict(spectacle_objects=[], exception_windows=[], sets=[dict(id='hero', kind='interior')], vehicles=[], buildings=[])  # TODO spectacle_objects: real object names
    scene['qa_v21'] = json.dumps(meta)
    scene['episode'] = EP; scene['shots'] = json.dumps(cov.shots)
    scene.frame_set(1); scene.camera = bpy.data.objects[cov.shots[0]['camera']]
    bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'ep@NN@.blend'))
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / 'build.log').write_text(f'Built {END - 1} frames, {len(cov.shots)} shots; extras gaps {rep}', encoding='utf-8')


if __name__ == '__main__':
    try: main()
    except Exception:
        REPORT.mkdir(parents=True, exist_ok=True)
        (REPORT / 'build.log').write_text(traceback.format_exc(), encoding='utf-8'); raise
