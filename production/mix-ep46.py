"""Lock EP46 (Never Interrupt Thayah's Prayer) and synthesize its soundtrack (v2.1 audio evidence). Structure follows mix-ep45.py.
Every prayer freeze is total silence (no music, no ambience); the harp for Mir Vision is synthesized here."""
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'production'))
import kc_mix_v21 as K
import kc_sfx_plus as X  # layered SFX + ambience

AUD = ROOT / 'Audio/EP46'
SCRIPT = ROOT / 'Scripts/ep46_never_interrupt_thayahs_prayer_KC.md'
# frames of silence after each line; prayers/beats get room, the rest stays tight
GAPS = {'L01': 8, 'L01b': 4, 'L02': 3, 'L02b': 3, 'L03': 3, 'L03b': 10, 'L04': 4, 'L04b': 3, 'L04c': 6, 'L05': 14, 'L05b': 4, 'L06': 4,
        'L06b': 8, 'L07': 4, 'L07b': 3, 'L07c': 3, 'L08': 8, 'L08b': 3, 'L09': 6, 'L10': 3, 'L10b': 3, 'L10c': 4, 'L11': 14, 'L11b': 4,
        'L11c': 8, 'L12': 3, 'L12b': 4}
RATE = X.RATE


def safe(fn):
    """kc_sfx_plus beds trip on float rounding for some lengths (shared helper, left unedited): try a nearby length, trim."""
    def g(n):
        for m in range(n, n + 4):
            try: return fn(m)[:n]
            except ValueError: pass
        raise ValueError(n)
    return g
crowd = safe(X.crowd)


def harp(d=1.6, root=72, seed=0):
    """rising harp glissando (plucked partials) for Mir Vision"""
    buf = np.zeros(int(d * RATE) + RATE, np.float32); scale = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24]
    for i, st in enumerate(scale):
        dd = d - i * .07; t = X._t(max(dd, .3)); f = 440 * 2 ** ((root + st - 69) / 12)
        x = (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t) + .1 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 3.2)
        j = int(i * .07 * RATE); buf[j:j + len(x)] += x.astype(np.float32)
    return X._norm(buf[:int(d * RATE)], .6)


def laser(d=.35, seed=0):
    """toy laser zap: falling square-ish chirp + sparkle"""
    t = X._t(d); f = 2400 * np.exp(-t * 9) + 300
    x = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / RATE)) * np.exp(-t * 6)
    return X._norm((x + .3 * X._hp(X._n(d, seed), 6000) * np.exp(-t * 14)).astype(np.float32), .55)


def ring(d=.8, seed=0):
    t = X._t(d); trem = (np.sin(2 * np.pi * 22 * t) > 0) * .8 + .2
    return X._norm(((np.sin(2 * np.pi * 1320 * t) + .7 * np.sin(2 * np.pi * 1660 * t)) * trem * np.minimum(1, (d - t) * 12)).astype(np.float32), .5)


def siren(d=1.6, seed=0):
    t = X._t(d); f = 800 + 350 * np.sin(2 * np.pi * 1.4 * t + seed)
    return X._norm(X._lp((np.sign(np.sin(2 * np.pi * np.cumsum(f) / RATE)) * np.minimum(1, (d - t) * 5)).astype(np.float32), 2400), .35)


def cuff(seed=0): return X._norm(X._hp(X._n(.08, seed), 3500) * np.exp(-X._t(.08) * 60), .5)


def main():
    rows = K.script_rows(SCRIPT)
    end, waves = K.lock(rows, AUD, GAPS, default_gap=4)
    end += 22  # her head turns to camera, then the loop cut into L01
    R = {r['id']: r for r in rows}
    def at(lid, t=0): r = R[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
    unfreeze = at('L01b', .55); dive = at('L01b', .85)
    cash = at('L02', .1); doors = at('L04') - 2; tray = at('L04', .25)
    freeze1 = at('L05', .72); ring1 = at('L05b') - 10; chair = at('L05b', .55); stick = at('L05b', 1) + 2
    cutter = at('L06b', .55); slice_ = at('L06b', .9); vision1 = at('L07'); back1 = at('L07b')
    vision2 = at('L08', .3); cut_music = at('L08b') - 3; unfold = at('L09', .6)
    beam1 = at('L10', .1); beam2 = at('L10', .55); beam3 = at('L10b', .3); beam4 = at('L10c', .1)
    slide = at('L11', .5); spin = at('L11', .78); stop = at('L11', 1) + 3; freeze2 = stop + 6
    burst = at('L11b'); hats = at('L11b', .7); click = at('L11c', .8)
    look = at('L13', .5)
    beats = dict(B0_HOOK=1, B1_UNFREEZE=unfreeze, B1_STAKES=at('L02'), B2_GIRL=at('L02b'), B3_ENTRY=at('L04'), B3_REVEAL=at('L04c'),
                 B4_PLANT=at('L05'), B4_PHONE=at('L05b'), REHOOK=at('L06b'), B5_VISION=vision1, B5_DRAG=back1, B6_BEHIND=at('L08b'),
                 B6_CANNON=at('L09'), B7_CHASE=at('L10'), B7_IDEA=at('L10c'), B8_KCMOVE=at('L11'), B9_POLICE=burst, B9_AMEN=at('L11c'),
                 B10_CURB=at('L12'), B11_TWIST=at('L13'),
                 IMPACT_DIVE=dive, CASH=cash, IMPACT_DOORS=doors, TRAY=tray, FREEZE1=freeze1, RING=ring1, IMPACT_CHAIR=stick, CUTTER=cutter, SLICE=slice_,
                 VISION2=vision2, CUTMUSIC=cut_music, UNFOLD=unfold, IMPACT_BEAM1=beam1, IMPACT_BEAM2=beam2, BEAM3=beam3, BEAM4=beam4,
                 SLIDE=slide, SPIN=spin, IMPACT_STOP=stop, FREEZE2=freeze2, IMPACT_BURST=burst, HATS=hats, CLICK=click, LOOK=look, hook_hit=4)
    S = lambda lid, t=0: (at(lid, t) - 1) / 30
    E = (end - 1) / 30; T = lambda f: (f - 1) / 30
    # music; gaps = silence: the frozen opening (L01), both prayers (L05 freeze -> L05b, L11 stop -> L11b) and the "she's right there" cut (L08b)
    sections = [(T(unfreeze), S('L02'), 'chase'), (S('L02'), S('L04'), 'celesta'), (S('L04'), T(freeze1), 'tense'), (S('L06'), S('L07'), 'tense'),
                (S('L07b'), S('L08', .3), 'chase'), (S('L09', .5), S('L10c', .8), 'chase'), (S('L11'), T(stop), 'hero'),
                (S('L11c', .9), S('L13'), 'celesta'), (T(look) + .3, E, 'tense')]
    fx = [(dive, K.boom(), .8), (doors, K.boom(), .9), (doors, K.flash(), .4), (stick, K.thud(), .7), (cutter, K.jingle(), .4),
          (unfold, K.sweep(.6, 180, 1400), .5), (beam1, K.flash(), .5), (beam2, K.boom(), .8), (stop, K.boom(), 1.0), (stop, K.flash(), .6),
          (burst, K.boom(), .9), (click, K.thud(), .3), (look, K.sweep(.5, 200, 60), .5), (end - 8, K.flash(), .5)]
    fx += [(at('L01', .05), X.footstep(False, seed=1), .25), (at('L01', .45), X.footstep(False, seed=2), .25), (at('L01', .85), X.footstep(False, seed=3), .25),
           (unfreeze - 3, X.riser(.3, 4), .5), (unfreeze, X.crash(5), .7), (dive - 4, X.whoosh(.4, 200, 2800, 6), .7), (dive, X.impact(1.6, 7), .8),
           (cash, X.impact(.6, 8), .35), (at('L03', .2), X.hit(9), .2),
           (doors, X.door(10), .9), (doors, X.impact(1.8, 11), .8), (tray, X.crash(12), .6),
           (freeze1 - 6, K.sweep(.3, 900, 120), .4),
           (ring1, ring(.8), .6), (chair - 6, X.whoosh(.5, 150, 2600, 13), .8), (stick, X.impact(1.8, 14), .9),
           (at('L06b') - 6, X.riser(.4, 15), .4), (cutter, X.zap(16), .3), (slice_, X.whoosh(.2, 900, 5200, 17), .5),
           (vision1 - 2, harp(1.6, 72), .7), (back1 - 2, X.crash(18), .4), (at('L07b', .5), X.whoosh(.3, 200, 2000, 19), .4),
           (vision2 - 2, harp(1.3, 77, 1), .55), (at('L08b', .2), X.hit(20), .25),
           (unfold - 10, X.riser(.5, 21), .5), (unfold, X.impact(1.3, 22), .6)]
    for i, f in enumerate([beam1, beam1 + 9, beam2, beam2 + 7, beam3, beam4, beam4 + 8]):
        fx += [(f, laser(.35, 30 + i), .55 + .03 * i), (f + 3, X.crash(40 + i), .35 + .05 * (i % 3))]
    for i, f in enumerate(range(at('L10'), at('L10c'), 6)): fx.append((f, X.footstep(True, seed=60 + i), .4))
    fx += [(at('L11') - 6, K.sweep(.4, 900, 120), .3), (slide - 3, X.whoosh(.7, 150, 2600, 70), .75), (spin, X.whoosh(.4, 600, 4200, 71), .6),
           (stop, X.impact(2.2, 72), .9), (burst, X.door(73), .9), (burst, X.impact(2.0, 74), .8), (burst + 6, siren(1.6), .25),
           (hats, X.whoosh(.2, 300, 1500, 75), .2), (click, cuff(76), .7), (at('L12') - 4, siren(2.0, 1), .2),
           (at('L12b', .8), X.hit(77), .3), (look - 8, X.riser(.4, 78), .4), (end - 5, X.riser(.2, 79), .3)]
    # ambience off while frozen (L01 until unfreeze; prayers)
    amb = X.bed((end - 1) * K.STEP, [(T(unfreeze), T(freeze1), X.room_tone, .8), (T(unfreeze), T(freeze1), crowd, .12),
                                     (S('L05b'), T(stop), X.room_tone, .8), (S('L05b'), S('L07b'), crowd, .1),
                                     (S('L11b'), E, X.room_tone, .7)])
    K.write('EP46', AUD, rows, waves, end, beats, sections, fx, reveal_beat='B8_KCMOVE',
            impact_beats=[k for k in beats if k.startswith('IMPACT')], hush_line='L11', ambience=amb, fx_duck=.6)
    for r in rows: print(r['id'], r['f0'], r['f1'], round((r['f1'] - r['f0']) / 30, 2))
    print('END', end, round((end - 1) / 30, 2))


if __name__ == '__main__':
    main()
