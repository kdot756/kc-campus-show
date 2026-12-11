"""Time the 15 locked performances and score Miller Hall's game night."""
import json
import math
import re
import runpy
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
AUDIO = ROOT / "Audio" / "EP18"
SCRIPT = ROOT / "Scripts" / "ep18_no_yelling_on_game_night_KC.md"
KIT = runpy.run_path(str(HERE / "mix-ep12.py"))
FPS, RATE = KIT["FPS"], KIT["RATE"]
HOP = RATE // FPS
GAPS = {"L01": 48, "L02": 39, "L04": 33, "L05": 248, "L06": 354, "L07": 437,
        "L08": 211, "L09": 250, "L10": 302, "L11": 117, "L12": 32,
        "L13": 135, "L14": 143, "L15": 76}
PACE = {"KC": 207, "Michael": 192, "Wayne": 184, "Caldie": 188, "Mir": 194}


def process_dialogue():
    script = SCRIPT.read_text(encoding="utf-8")
    sheet = script.split("## ElevenLabs Voice sheet", 1)[1].split("\n## ", 1)[0]
    rows = re.findall(r"^(L\d+) ([A-Za-z. ]+?)( \(VO\))?: (.+)$", sheet, flags=re.MULTILINE)
    if [row[0] for row in rows] != [f"L{i:02d}" for i in range(1, 16)]:
        raise ValueError("Expected 15 original voice lines in order.")
    staged = AUDIO / "locked"
    staged.mkdir(exist_ok=True)
    aligned = []
    for ident, person, vo, text in rows:
        leaf = f"{ident}_{person}{'_VO' if vo else ''}.wav"
        source = AUDIO / leaf
        raw_seconds = sf.info(source).duration
        word_count = len(text.split()) + (2 if ident == "L04" else 1 if ident == "L14" else 0)
        spoken_target = max(word_count * 60 / PACE[person], 1.41 if ident == "L10" else 0.)
        rate = max(.50, min(1., raw_seconds / spoken_target))
        if rate < .99:
            paced = AUDIO / "raw-cut" / f"paced-{leaf}"
            subprocess.run([str(KIT["FFMPEG"]), "-nostdin", "-y", "-v", "error", "-i", str(source),
                            "-af", f"atempo={rate:.7f}", "-ar", str(RATE), "-ac", "1", str(paced)],
                           check=True)
            source = paced
        take, frames = KIT["lock_take"](source)
        sf.write(staged / leaf, take, RATE, subtype="PCM_16")
        aligned.append((dict(id=ident, speaker=person, vo=bool(vo), text=text, file=f"locked/{leaf}",
                             applied_pacing=round(rate, 3)), take, frames))
    return aligned


def beat_sheet(at, end):
    finish = lambda line: at(line, 1)
    return dict(
        cold_freeze=finish(1)-13, rewind=finish(1)+1, lobby_game=finish(2)+4,
        worms_reveal=at(3,.57), bite=at(4,.32), knock=finish(4)+8,
        entry_open=finish(4)+13, entry_walk=finish(5)+2, room_clear=finish(5)+70,
        switch_set=finish(5)+146, phone_plug=finish(5)+177,
        stand_at_table=finish(6)+24, can_one=finish(6)+39, can_one_crack=finish(6)+47,
        can_one_sip=finish(6)+70, can_one_down=finish(6)+113,
        can_two=finish(6)+126, can_two_crack=finish(6)+136,
        can_two_sip=finish(6)+156, can_two_down=finish(6)+198,
        mir_scoot=finish(6)+83, mir_clear=finish(6)+149,
        switch_take=finish(6)+235, sit=finish(6)+282,
        round_wayne=at(7)+25, wayne_ko=finish(7)+36, round_mir=finish(7)+86,
        mir_ko=finish(7)+175, round_michael=finish(7)+244, michael_ko=finish(7)+354,
        first_round=finish(8)+6, first_hit=finish(8)+65, first_game=finish(8)+115,
        rematch=finish(9)+6, second_hit=finish(9)+158, rematch_ko=finish(9)+195,
        steam=at(10)+7, ignite=finish(10)+10, lift=finish(10)+39,
        quake=finish(10)+67, ceiling=finish(10)+171,
        duck=at(11,.49), cushion_throw=at(11,.61), cushion_pass=at(11,.69),
        shelter=finish(11)+31, smack=finish(12)+1, mir_react=finish(12)+15,
        walkoff=finish(13)+5, final_game=finish(13)+69, silence=finish(13)+90,
        calm=finish(13)+106, furniture_home=finish(13)+119,
        phone_unplug=at(14,.42), wave=at(14,.77), exit_walk=finish(14)-2,
        exit_open=finish(14)+40, exit_clear=finish(14)+116, exit_close=finish(14)+125,
        worms_empty=at(15,.70), last_look=finish(15)+11, black=end-6)


def score(lines, takes, beats, end):
    mix, note, noise, sweep, groove = (KIT[key] for key in ("mix", "note", "noise", "sweep", "groove"))
    spoken, music, effects = (np.zeros((end-1)*HOP, dtype=np.float32) for _ in range(3))
    duck = np.ones_like(spoken)
    voice_gain = .94

    def sec(frame):
        return (frame-1) / FPS

    def cue(name, signal, gain):
        mix(effects, signal, sec(beats[name]), gain)

    for row, take in zip(lines, takes):
        a, b = (row["f0"]-1)*HOP, (row["f1"]-1)*HOP
        spoken[a:b] = voice_gain * take
        duck[a:b] = .24
    duck = uniform_filter1d(duck, round(RATE*.075))

    groove(music, sec(lines[1]["f0"]), sec(beats["round_wayne"]), 89, "funk")
    groove(music, sec(beats["round_wayne"]), sec(beats["steam"]), 138, "funk")
    groove(music, 0, sec(beats["cold_freeze"]), 145, "funk")
    groove(music, sec(beats["ignite"]), sec(beats["final_game"]), 148, "funk")
    groove(music, sec(beats["calm"]), sec(beats["black"])-.24, 89, "funk")
    for start, stop, step, sequence, gain in (
        (lines[1]["f0"], beats["round_wayne"], .337, (60,67,70,65,62,70,72,65), .21),
        (beats["round_wayne"], beats["steam"], .218, (69,76,72,74,77,81,74,72), .22),
        (1, beats["cold_freeze"], .206, (41,41,47,42,39,46,42,46), .48),
        (beats["ignite"], beats["final_game"], .203, (41,41,47,42,39,46,42,46), .48),
        (beats["calm"], beats["black"]-8, .337, (60,67,70,65,62,70,72,65), .16),
    ):
        for i, t in enumerate(np.arange(sec(start), sec(stop)-.12, step)):
            mix(music, note(sequence[i%len(sequence)], step*.94, 18, (1,.31,.24,.09)), t, gain)
    for name, duration, low, high, decay, gain in (
        ("bite", .20, 360, 6620, 18, .25), ("knock", .11, 92, 2080, 24, .45),
        ("can_one_crack", .16, 430, 9820, 21, .38), ("can_two_crack", .16, 480, 9520, 21, .38),
        ("can_one_sip", .40, 96, 420, 8, .28), ("can_two_sip", .44, 96, 470, 8, .29),
        ("can_one_down", .10, 281, 2110, 22, .25), ("can_two_down", .10, 218, 2810, 23, .22),
        ("ignite", .86, 82, 9300, 4, .67), ("quake", .37, 79, 4625, 9, .52),
        ("cushion_throw", .52, 153, 4350, 7, .35), ("smack", .12, 232, 7190, 27, .57),
        ("furniture_home", .26, 60, 1950, 13, .39), ("phone_unplug", .11, 670, 2800, 19, .21),
        ("exit_close", .17, 98, 3070, 15, .29), ("worms_empty", .25, 780, 7560, 19, .27),
    ):
        cue(name, noise(duration, low, high, decay), gain)
    for name, dur, low, high, gain in (
        ("rewind", .66, 2600, 150, .47), ("first_hit", .19, 100, 2270, .46),
        ("second_hit", .22, 220, 2700, .46), ("steam", .48, 765, 3048, .30),
        ("ignite", .75, 133, 841, .40), ("cushion_pass", .41, 608, 130, .34),
        ("walkoff", .39, 959, 206, .27), ("final_game", .25, 670, 1880, .28),
    ):
        cue(name, sweep(dur, low, high), gain)
    for name in ("wayne_ko", "mir_ko", "michael_ko", "rematch_ko", "phone_plug"):
        cue(name, note(82, .21, 17, (1,.25,.28), bend=-78), .36)
    cue("smack", note(79,.18,21,(1,.19,.25),bend=-170), .48)
    # "Game" is taken from KC's existing line with a distinct, processed arcade-sting treatment.
    announcer = subprocess.run(
        [str(KIT["FFMPEG"]), "-nostdin", "-v", "error", "-i", str(AUDIO / lines[1]["file"]),
         "-t", "0.29", "-af", f"asetrate={int(RATE*.81)},aresample={RATE},aecho=.8:.9:80:.33",
         "-ar", str(RATE), "-ac", "1", "-f", "f32le", "-"],
        capture_output=True, check=True)
    game = np.frombuffer(announcer.stdout, dtype="<f4")
    for name in ("first_game", "final_game"):
        cue(name, game, .70)
        cue(name, note(60, .30, 14, (1,.30,.32), bend=425), .47)
    # Taper into the scripted half-second of silence.
    a, b = (beats["silence"]-1)*HOP, (beats["calm"]-1)*HOP
    music[a-960:a] *= np.linspace(1.,0.,960)
    music[a:b] = effects[a:b] = 0
    bed = .26*music*duck + .53*effects
    last = (beats["black"]-1)*HOP
    bed[last-1200:last] *= np.linspace(1.,0.,1200)
    bed[last:] = 0
    master = spoken + bed
    gain = min(1., .90/max(.01,float(np.max(np.abs(master)))))
    for name, data in (("EP18-bed", bed), ("EP18-mix", master)):
        sf.write(AUDIO/f"{name}.wav", data*gain, RATE, subtype="PCM_16")
    return voice_gain*gain


def main():
    aligned = process_dialogue()
    gaps = GAPS.copy()
    # The corrected second reading needs its pauses. Borrow their length from
    # the following action allowance so the rest of the locked episode stays put.
    revised_line_frames = next(frames for row,_,frames in aligned if row["id"]=="L10")
    gaps["L10"] += 38-revised_line_frames
    program_frames = sum(frames for _,_,frames in aligned) + sum(gaps.values()) + 4
    excess = max(0, program_frames + 8 - FPS*140)
    if excess > 54:
        raise ValueError(f"The cut needs {excess} frames trimmed to fit 2:20.")
    gaps["L02"] -= min(excess, 30)
    gaps["L15"] -= max(excess-30, 0)
    cursor, lines, takes = 1, [], []
    for row, take, frames in aligned:
        f0, f1 = cursor, cursor+frames
        lines.append(dict(row, f0=f0, f1=f1, start=(f0-1)/FPS, end=(f1-1)/FPS))
        takes.append(take)
        cursor = f1 + gaps.get(row["id"], 0)
    end = cursor+4

    def at(number, ratio=0):
        row = lines[number-1]
        return row["f0"] + round((row["f1"]-row["f0"])*ratio)

    beats = beat_sheet(at, end)
    gain = score(lines, takes, beats, end)
    plan = dict(fps=FPS, duration=(end-1)/FPS, end=end, lines=lines, gaps=gaps,
                beats=beats, dialogue_gain=gain, runtime_ceiling=140)
    (AUDIO/"timeline.json").write_text(json.dumps(plan,indent=2)+"\n",encoding="utf-8")
    print(f"EP18: {(end-1)/FPS:.2f}s before the cover, {len(lines)} lines.")
    for line in lines:
        print(line["id"],line["f0"],line["f1"],line["applied_pacing"])


if __name__ == "__main__":
    main()
