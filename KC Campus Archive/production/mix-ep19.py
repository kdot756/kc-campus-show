"""Lock EP19's fifteen lines and score the lounge roast, sabotage montage and cliffhanger."""
import json
import runpy
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

HERE = Path(__file__).resolve().parent
AUDIO = HERE.parent / "Audio" / "EP19"
SCRIPT = HERE.parent / "Scripts" / "ep19_shes_going_gang_part_1_KC.md"
KIT = runpy.run_path(str(HERE / "mix-ep12.py"))
FPS, RATE = KIT["FPS"], KIT["RATE"]
HOP = RATE // FPS
CEILING = 170  # Kendal: "videos can only go as high as 2:50"
# Frames of picture after a line for scripted physical beats.
GAPS = {"L01": 10, "L02": 8, "L03": 56, "L04": 18, "L05": 4, "L06": 4, "L07": 44,
        "L08": 6, "L09": 6, "L10": 6, "L11": 58, "L12": 112, "L13": 26, "L14": 52, "L15": 124}
# Kendal's notes: L14 now holds 0.5 s of silence, the whip-pan and a second of Terry's
# hurt face before he speaks; L15 holds his betrayed look before Wayne turns and the freeze.


def main():
    ids = tuple(f"L{i:02d}" for i in range(1, 16))
    lines, takes, end = KIT["plan"](AUDIO, SCRIPT, gaps=GAPS, line_ids=ids)

    def at(n, t=0.):
        row = lines[n-1]
        return row["f0"] + round((row["f1"]-row["f0"])*t)

    def done(n):
        return lines[n-1]["f1"]

    m0 = at(12)
    beats = dict(
        plate_stare=1, basket_reveal=at(1, .52), fry_shove=at(2, .05), chew=at(2, .16),
        phone_out=at(2, .20), phone_show=at(2, .33),
        laugh_start=at(3, .22), door_open=done(3)+2, terry_enter=done(3)+6, terry_mark=done(3)+50,
        terry_phone=at(4, .33), wayne_rage=done(4)+1,
        mir_point=at(5, .30), knee_slap=at(6, .45), wayne_red=at(6, .55),
        collapse=at(7, .45), floor_thud=done(7)+4, howl=done(7)+14,
        arms_cross=at(8, .12), twitch=at(9, .68), chest_point=at(10, .10), shrug=at(10, .62),
        book_open=at(11, .58), terry_exit=at(11, .66), exit_door=done(11)+18, terry_clear=done(11)+42,
        door_close=done(11)+50,
        montage=m0, drill_run=m0+2, leg_out=m0+36, terry_hop=m0+42, overbalance=m0+50,
        hedge_crash=m0+62, leaves_settle=m0+96,
        sauce_scene=m0+104, squirt1=m0+118, squirt2=m0+128, squirt3=m0+138,
        football_pass=m0+152, startle=m0+160, chug=m0+166, chug_end=m0+188,
        spicy=m0+192, steam=m0+198, fan_mouth=m0+216, montage_end=done(12)+GAPS["L12"],
        patio=at(13), march=at(13, .18), arrive=done(13)+20,
        lean_in=at(14, .02), whisper=at(14, .10), nia_shock=at(14, .72),
        silence=done(14), whip=done(14)+16, reveal=done(14)+21, terry_hurt=done(14)+27,
        bouquet_sag=done(14)+40, terry_look_down=done(15)+6, terry_exhale=done(15)+16,
        wayne_turn=done(15)+32, freeze=done(15)+40, text_slam=done(15)+42, black=end-4,
    )

    mix, note, noise, sweep, groove = (KIT[key] for key in ("mix", "note", "noise", "sweep", "groove"))
    spoken, music, effects = (np.zeros((end-1)*HOP, dtype=np.float32) for _ in range(3))
    duck = np.ones_like(spoken)

    def sec(frame):
        return (frame-1)/FPS

    def smp(frame):
        return (frame-1)*HOP

    def cue(key, data, gain, offset=0.):
        mix(effects, data, sec(beats[key])+offset, gain)

    talking = np.zeros_like(spoken)
    for row, take in zip(lines, takes):
        a, z = smp(row["f0"]), smp(row["f1"])
        spoken[a:z] = .90*take
        duck[a:z] = .40
        talking[a:z] = 1.
    duck = uniform_filter1d(duck, round(RATE*.06))

    # Kendal: "we need to actually hear the boys laughing". Real Adam laugh takes for KC, Mir
    # and Michael (Audio/EP19/laughs), loud in the gaps and tucked under whoever is talking.
    laughs = np.zeros_like(spoken)
    takes_laugh = {who: sf.read(AUDIO/"laughs"/f"{who}.wav", dtype="float32")[0] for who in ("KC", "Mir", "Michael")}

    def laugh(who, frame, length, gain, offset=0., fade_in=.08, fade_out=.45):
        clip = takes_laugh[who]
        a = round(offset*RATE)
        piece = clip[a:a+round(length/FPS*RATE)].copy()
        fi, fo = min(len(piece), round(fade_in*RATE)), min(len(piece), round(fade_out*RATE))
        piece[:fi] *= np.linspace(0., 1., fi)
        piece[len(piece)-fo:] *= np.linspace(1., 0., fo)
        start = smp(frame)
        laughs[start:start+len(piece)] += gain*piece[:len(laughs)-start]

    laugh("Mir", beats["laugh_start"], 94, .55, offset=.2)
    laugh("Michael", beats["laugh_start"]+16, 80, .50, offset=.3)
    laugh("KC", done(3)-6, 52, .85, offset=.6, fade_out=.7)
    laugh("Mir", done(3)-2, 40, .55, offset=1.6, fade_out=.6)
    laugh("Michael", at(5, .55), 70, .55, offset=1.2)
    laugh("KC", at(5, .75), 60, .45, offset=2.4)
    laugh("Mir", at(6), 75, .60, offset=2.2)
    laugh("KC", at(6, .3), 60, .45, offset=3.4)
    laugh("KC", done(7)-4, 120, 1.0, offset=.2, fade_out=.8)
    laugh("Mir", done(7)+2, 110, .95, offset=.1, fade_out=.8)
    laugh("Michael", done(7)+6, 110, .95, offset=.1, fade_out=.8)
    laugh("Mir", at(8, .4), 55, .5, offset=3.0)
    laugh("Michael", at(8, .5), 50, .5, offset=3.2)
    under = uniform_filter1d(np.where(talking > 0, .38, 1.).astype(np.float32), round(RATE*.08))
    spoken += .80*laughs*under

    # Lounge hangout beat, the same funk kit EP12-EP16 use, at an easy dorm tempo.
    groove(music, 0., sec(beats["montage"]), 92, "funk")
    for n, t in enumerate(np.arange(0., sec(beats["montage"])-.2, .652)):
        chord = (57, 60, 64, 62, 55, 59, 62, 60)[n % 8]
        mix(music, note(chord, .52, 6, (1., .44, .22, .09)), t, .17)
        mix(music, note(chord+12, .26, 11, (1., .31, .12)), t+.326, .07)
    # Comic bounce for the sabotage montage: staccato tuba-style hops and a xylophone line.
    for n, t in enumerate(np.arange(sec(beats["montage"]), sec(beats["montage_end"])-.1, .231)):
        bass = (43, 50, 47, 50, 45, 52, 47, 52)[n % 8]
        mix(music, note(bass, .16, 22, (1., .62, .33, .15)), t, .34)
        if n % 2 == 0:
            mix(music, note((79, 76, 74, 79, 81, 79, 76, 72)[(n//2) % 8], .11, 30, (1., .2, .06)), t+.116, .12)
    # Friday patio: a sneaky pizzicato walk under KC and Wayne's lies.
    for n, t in enumerate(np.arange(sec(beats["patio"]), sec(beats["silence"])-.12, .361)):
        pitch = (45, 48, 52, 51, 50, 48, 45, 44)[n % 8]
        mix(music, note(pitch, .19, 18, (1., .48, .21)), t, .30)
        mix(music, note(pitch+24, .08, 34, (1., .15)), t+.18, .07)
    # A low, sad pad once Terry is revealed, so his hurt reads before the slam.
    hurt = sec(beats["reveal"])
    for interval, gain in ((0, .16), (3, .10), (7, .08)):
        mix(music, note(45+interval, sec(beats["freeze"])-hurt-.1, .55, (1., .35, .12)), hurt, gain)
    # Cliffhanger bass slam held under the freeze frame.
    slam = sec(beats["freeze"])
    for interval, gain in ((0, .62), (-12, .45), (7, .18)):
        mix(music, note(33+interval, 2.4, 1.6, (1., .55, .28, .12), bend=-20), slam, gain)
    mix(music, noise(1.3, 40, 900, 3), slam, .48)

    for name, dur, low, high, decay, gain in (
        ("basket_reveal", .09, 900, 6200, 28, .16), ("chew", .16, 600, 5200, 20, .22),
        ("door_open", .22, 110, 2400, 12, .22), ("knee_slap", .08, 300, 8000, 40, .42),
        ("floor_thud", .28, 50, 900, 10, .62), ("door_close", .17, 90, 2800, 16, .30),
        ("hedge_crash", .62, 400, 9000, 7, .66), ("squirt1", .07, 900, 7000, 35, .21),
        ("squirt2", .07, 900, 7000, 35, .21), ("squirt3", .07, 900, 7000, 35, .21),
        ("chug", .62, 120, 700, 5, .24), ("text_slam", .22, 200, 9000, 16, .52),
    ):
        cue(name, noise(dur, low, high, decay), gain)
    cue("floor_thud", note(38, .28, 13, (1., .4, .2), bend=-40), .48)
    cue("floor_thud", noise(.24, 60, 1200, 12), .44, 5/FPS)
    cue("floor_thud", noise(.24, 60, 1200, 12), .40, 9/FPS)
    cue("wayne_rage", sweep(.30, 140, 90), .34)
    cue("wayne_red", sweep(.48, 300, 1500), .16)
    cue("twitch", note(88, .05, 40, (1., .2)), .17)
    cue("twitch", note(88, .05, 40, (1., .2)), .17, .12)
    cue("terry_hop", sweep(.18, 380, 1100), .26)
    cue("overbalance", sweep(.30, 900, 220), .30)
    cue("hedge_crash", note(41, .22, 14, (1., .4, .2), bend=-60), .40)
    cue("football_pass", sweep(.34, 1800, 420), .42)
    cue("startle", note(84, .10, 25, (1., .3), bend=120), .24)
    cue("spicy", sweep(1.1, 700, 3400), .30)
    cue("steam", noise(.9, 2000, 9000, 3), .24)
    cue("steam", note(95, .9, 2.5, (1., .1), bend=60), .20)
    cue("whip", sweep(.24, 600, 5200), .58)
    cue("whip", noise(.26, 1200, 9000, 9), .32)
    cue("freeze", noise(.55, 30, 600, 5), .70)
    cue("freeze", note(29, .9, 3.5, (1., .5, .3), bend=-25), .66)

    # Half a second of dead silence before Terry's line.
    a, z = smp(beats["silence"]), smp(beats["whip"])
    music[a-1200:a] *= np.linspace(1., 0., 1200)
    music[a:smp(beats["reveal"])] = 0
    effects[a:z] = 0

    bed = .30*music*duck + .58*effects
    bed[-1600:] *= np.linspace(1., 0., 1600)
    master = spoken + bed
    gain = min(1., .94/max(.02, float(np.max(np.abs(master)))))
    for name, track in (("EP19-mix", master), ("EP19-bed", bed)):
        sf.write(AUDIO/(name+".wav"), track*gain, RATE, subtype="PCM_16")
    timeline = dict(fps=FPS, duration=(end-1)/FPS, lines=lines, beats=beats, end=end,
                    gaps=GAPS, dialogue_gain=.90*gain, runtime_ceiling=CEILING)
    if timeline["duration"] + 8/FPS > CEILING:
        raise ValueError("Program and cover exceed Kendal's 2:50 ceiling.")
    (AUDIO/"timeline.json").write_text(json.dumps(timeline, indent=2)+"\n", encoding="utf-8")
    print(f"{timeline['duration']:.3f} seconds, {end-1} frames, {len(lines)} lines")
    for row in lines:
        print(row["id"], row["speaker"], row["f0"], row["f1"], row["f1"]-row["f0"])


if __name__ == "__main__":
    main()
