"""Season recap intros: cut Grok's intro audio (kept as-is) into per-line WAVs + timeline.json.

Kendal (2026-12-19): keep Grok's season recaps, only redo the INTRO animation and the transition screens.
So the intro voices are Grok's; this only slices them so the new Blender intro can lip-sync and time its beats.
Run with any python that has numpy + soundfile:  py production/intro-seasons-audio.py
"""
import json, subprocess
from pathlib import Path
import numpy as np, soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
RECAPS = ROOT.parent / 'Season Recaps'
FPS, SR = 30, 48000
# intro end = first episode start - 2.2 s title card (measured against the source Shorts)
END_S = {1: 33.4, 2: 17.1, 3: 15.1}
# (id, speaker, vo, t0, t1, text) - speakers from Grok's framing + the words
LINES = {
    1: [('L01', 'KC', False, 0.00, 5.62, "Yo, I'm KC. RA at Miller Hall. Being an RA was supposed to be easy."),
        ('L02', 'KC', True, 5.70, 10.40, "My best friends Mir and Michael. Mir's the genius engineer whose inventions always go wrong."),
        ('L03', 'Mir', False, 10.60, 12.80, "Relax, bro. Engineering, baby."),
        ('L04', 'KC', True, 12.90, 15.62, "And Michael's the rule book with glasses who tries to keep us alive."),
        ('L05', 'KC', True, 15.75, 18.20, "Wayne knows every campus curse and talks way too much."),
        ('L06', 'KC', True, 18.28, 21.30, "And Terry, the smooth athlete who always ends up in the middle of it."),
        ('L07', 'KC', True, 21.40, 26.60, "Together we fought portals, pizza roll time loops, raid bosses, vending machines, ghosts, and a pixel dragon."),
        ('L08', 'KC', False, 26.70, 30.30, "Then our group chat predicted the future. Spoiler. Not good."),
        ('L09', 'KC', False, 30.35, 33.40, "Welcome to season one.")],
    2: [('L01', 'Mir', False, 0.00, 3.20, "Season two, baby. New invention. Totally safe."),
        ('L02', 'KC', False, 3.30, 5.90, "Last season, you opened a portal in our door."),
        ('L03', 'Michael', False, 5.95, 7.95, "And summoned ghosts with a megaphone."),
        ('L04', 'Wayne', False, 8.00, 12.10, "This season, tornado energy drinks, a ghost chef, a love chip gone wrong."),
        ('L05', 'Mir', False, 12.20, 13.05, "Mostly safe."),
        ('L06', 'KC', False, 13.10, 17.10, "Season two. Let's just survive it.")],
    3: [('L01', 'Wayne', False, 0.00, 2.25, "Season three, Nia's totally into me."),
        ('L02', 'Terry', False, 2.30, 4.50, "Wayne, she's going to dinner with me Friday."),
        ('L03', 'KC', False, 4.55, 5.35, "Oop!"),
        ('L04', 'KC', True, 5.40, 10.25, "Meanwhile, Caldie went flame mode over Smash, Carol hired ninjas, and Michael got sucked into Fortnite."),
        ('L05', 'Michael', False, 10.30, 12.35, "We do not talk about Fortnite."),
        ('L06', 'KC', False, 12.40, 15.10, "Season three!")],
}


def main():
    for s, rows in LINES.items():
        aud = ROOT / f'Audio/INTRO_S{s}'; aud.mkdir(parents=True, exist_ok=True)
        src = RECAPS / f'KC_Campus_Show_Season{s}_Episodes.mp4'; full = aud / f'INTRO_S{s}-grok.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-t', str(END_S[s]), '-ac', '1', '-ar', str(SR), str(full)], check=True)
        x, _ = sf.read(full, dtype='int16'); end = round(END_S[s] * FPS) + 1
        sf.write(aud / f'INTRO_S{s}-bed.wav', np.zeros(round(END_S[s] * SR), np.int16), SR)
        lines = []
        for lid, spk, vo, t0, t1, text in rows:
            f0, f1 = max(1, round(t0 * FPS) + 1), round(t1 * FPS) + 1
            a, b = round((f0 - 1) / FPS * SR), round((f1 - 1) / FPS * SR)
            fn = f'{lid}_{spk}{"_VO" if vo else ""}.wav'; sf.write(aud / fn, x[a:b], SR)
            lines.append(dict(id=lid, speaker=spk, vo=vo, text=text, f0=f0, f1=f1, file=fn, start=(f0 - 1) / FPS))
        (aud / 'timeline.json').write_text(json.dumps(dict(episode=f'INTRO_S{s}', fps=FPS, end=end, dialogue_gain=1.0, beats={}, lines=lines), indent=1), encoding='utf-8')
        print(s, end, [(l['id'], l['speaker'], l['f0'], l['f1']) for l in lines])


if __name__ == '__main__':
    main()
