"""Lock Snow Day dialogue to picture frames and build the original soundtrack."""

import json
import math
import re
import runpy
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d
from scipy.signal import resample

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
AUD = ROOT / "Audio" / "EP12"
SCRIPT = ROOT / "Scripts" / "ep12_the_snow_day_KC.md"
KIT = runpy.run_path(str(HERE / "mix-ep06.py"))
FPS, RATE = 30, 48000
SAMPLES_PER_FRAME = RATE // FPS
FFMPEG = Path(r"ffmpeg")
mix, note, noise, sweep, groove = (KIT[name] for name in ("mix", "note", "noise", "sweep", "groove"))


def lock_take(path):
    take, rate = sf.read(path, dtype="float32")
    if rate != RATE or take.ndim != 1:
        raise ValueError(f"{path.name} must be mono, {RATE} Hz.")
    # Keep breaths and internal pauses. Only remove the take's empty head and tail.
    size = RATE // 200
    levels = uniform_filter1d(take * take, size)
    speech = np.where(levels >= max(.0016, .022 * float(np.sqrt(levels.max()))) ** 2)[0]
    if not len(speech):
        raise ValueError(f"No voiced samples in {path.name}.")
    first, last = max(0, speech[0] - 350), min(len(take), speech[-1] + 670)
    cut = take[first:last].copy()
    cut[:140] *= np.linspace(0, 1, 140)
    cut[-240:] *= np.linspace(1, 0, 240)
    length = round(len(cut) / SAMPLES_PER_FRAME)
    # Between 2.5 and 3.0 seconds a line cannot fit either one or two full shots.
    # Move just those boundaries with pitch-preserving tempo adjustment.
    if 75 < length < 90:
        target = 75 if length - 75 <= 90 - length else 90
        ratio = len(cut) / (target * SAMPLES_PER_FRAME)
        command = [str(FFMPEG), "-v", "error", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-",
                   "-af", f"atempo={ratio:.8f}", "-f", "f32le", "-ar", str(RATE), "-"]
        result = subprocess.run(command, input=cut.astype("<f4").tobytes(), capture_output=True, check=True)
        cut = np.frombuffer(result.stdout, dtype="<f4")
        print(f"{path.name}: fitted the shot cadence from {length} to {target} frames.")
        length = target
    return resample(cut, length * SAMPLES_PER_FRAME), length


def plan(audio=AUD, script=SCRIPT, *, gaps=None, line_ids=None):
    gaps = {"L06": 15, "L16": 24} if gaps is None else gaps
    sheet = script.read_text(encoding="utf-8").replace("## ElevenLabs Voice Sheet", "## Voice sheet").replace("## ElevenLabs Voice sheet", "## Voice sheet").split("## Voice sheet", 1)[1].split("\n## ", 1)[0]
    rows = re.findall(r"^(L\d+) ([A-Za-z. ]+?)( \(VO\))?: (.+)$", sheet, flags=re.MULTILINE)
    expected = tuple(f"L{n:02d}" for n in range(1, 20)) if line_ids is None else tuple(line_ids)
    if tuple(row[0] for row in rows) != expected:
        raise ValueError(f"Expected {len(expected)} original lines in order.")
    locked = audio / "locked"
    locked.mkdir(exist_ok=True)
    cursor = 1
    lines, waves = [], []
    for line_id, name, vo, dialogue in rows:
        speaker_slug = re.sub('[^A-Za-z]', '', name)
        base = f"{line_id}_{speaker_slug}{'_VO' if vo else ''}.wav"
        take, length = lock_take(audio / base)
        sf.write(locked / base, take, RATE, subtype="PCM_16")
        end = cursor + length
        lines.append(dict(id=line_id, speaker=name, vo=bool(vo), text=dialogue, file=f"locked/{base}",
                          f0=cursor, f1=end, start=(cursor-1)/FPS, end=(end-1)/FPS))
        waves.append(take)
        cursor = end + gaps.get(line_id, 0)
    return lines, waves, cursor + 4


def main():
    lines, waves, end = plan()

    def at(n, fraction=0):
        row = lines[n - 1]
        return row["f0"] + round((row["f1"] - row["f0"]) * fraction)

    beats = {
        "rewind": at(1, 1), "shovel_release": at(3, .55), "shovel_land": at(3, .84),
        "launch": at(4, .76), "warning": at(6, .52), "dome_descent": at(6, .80), "dome_slam": at(6, 1),
        "chloe_address": at(7, .12), "robot_salute": at(8, .18), "chloe_exit": at(8, .47),
        "desk_slam": at(9, .81), "remote_smoke": at(10, .12), "waynes_entrance": at(11, .06),
        "icicle_break": at(13, .68), "mug_sip": at(14, .66), "dean_point": at(15, .68),
        "book_release": at(16, .77), "climax": at(16, 1), "receiver_hit": at(16, 1) + 12,
        "dome_clear": at(16, 1) + 18, "book_catch": at(17, .24), "check_watch": at(18, .21),
        "shovel_slap": at(19, 1), "black": at(19, 1),
    }
    duration = (end - 1) / FPS
    spoken, music, effects = (np.zeros((end-1)*SAMPLES_PER_FRAME, dtype=np.float32) for _ in range(3))
    duck = np.ones_like(spoken)
    for row, wave in zip(lines, waves):
        a = (row["f0"] - 1) * SAMPLES_PER_FRAME
        b = (row["f1"] - 1) * SAMPLES_PER_FRAME
        spoken[a:b] = wave * .86
        duck[a:b] = .57
    duck = uniform_filter1d(duck, int(.05*RATE))

    def secs(f):
        return (f - 1) / FPS

    def fx(name, sound, gain, offset=0):
        mix(effects, sound, secs(beats[name]) + offset, gain)

    intro = secs(at(2))
    groove(music, 0., intro, 144, "funk")
    for i, t in enumerate(np.arange(.02, intro-.12, .207)):
        mix(music, note((86, 91, 93, 88)[i%4], .11, 27, (1, .28, .20), bend=4), t, .22)
        mix(music, noise(.088, 4500, 9800, 37), t+.006, .088)
    music[int(intro*RATE):] = 0
    for t in np.arange(intro, secs(at(6, 1))-.15, 1.6):
        mix(effects, noise(1.72, 170, 1550, 2.5), t, .14)
    for i, t in enumerate(np.arange(secs(at(6, 1)), secs(at(16))-.04, .255)):
        if secs(at(8)) <= t < secs(at(8, 1)) or t+.12 > secs(at(16)):
            continue
        mix(music, note((40, 40, 43, 41, 37, 37, 45, 42)[i%8], .19, 15, (1, .37, .13, .09)), t, .34)
        if i%4 in (0, 3):
            mix(music, noise(.079, 1300, 6100, 29), t, .18)
    groove(music, secs(at(17)), secs(at(19, 1))-.04, 110, "funk")
    music[int(secs(at(19, 1))*RATE):] = 0

    fx("rewind", sweep(.26, 2420, 218), .24)
    fx("shovel_release", sweep(.21, 270, 1030), .21)
    fx("shovel_land", noise(.20, 115, 2500, 16), .32)
    fx("launch", sweep(.52, 180, 1710), .27)
    fx("launch", noise(.17, 1550, 8000, 20), .22, .041)
    fx("warning", sweep(.34, 1210, 386), .29)
    fx("dome_slam", note(32, .50, 8, (1,.42,.22), bend=-83), .59)
    fx("dome_slam", noise(.48, 160, 7100, 8), .38)
    fx("robot_salute", sweep(.15, 2100, 340), .23, -.10)
    fx("robot_salute", noise(.18, 810, 4560, 20), .18, -.10)
    fx("desk_slam", note(37, .16, 22, (1,.60,.13), bend=-25), .49)
    fx("desk_slam", noise(.17, 410, 3200, 26), .33)
    fx("remote_smoke", noise(.38, 850, 5900, 13), .19)
    fx("icicle_break", sweep(.092, 1920, 410), .32)
    fx("icicle_break", noise(.17, 1510, 8100, 21), .14, .2)
    fx("book_release", sweep(.41, 170, 1130), .33)
    fx("receiver_hit", noise(.22, 560, 7850, 14), .57)
    fx("receiver_hit", note(33, .35, 13, (1,.21,.11), bend=-40), .47)
    for i, pitch in enumerate((93, 88, 81, 85, 76, 80)):
        fx("receiver_hit", note(pitch, .22, 15, (1,.2,.49)), .12, .031*i)
    fx("book_catch", noise(.132, 230, 2400, 24), .25)
    fx("shovel_slap", noise(.125, 230, 4140, 24), .52)
    fx("shovel_slap", note(46, .105, 26, (1,.21), bend=-18), .44)

    bed = music * .29 * duck + effects * .66
    bed[-int(.025*RATE):] *= np.linspace(1., 0., int(.025*RATE))
    result = spoken + bed
    gain = min(1., .93 / max(.01, float(np.max(np.abs(result)))))
    sf.write(AUD / "EP12-mix.wav", result*gain, RATE, subtype="PCM_16")
    sf.write(AUD / "EP12-bed.wav", bed*gain, RATE, subtype="PCM_16")
    (AUD / "timeline.json").write_text(json.dumps(dict(fps=FPS, duration=duration, lines=lines, beats=beats,
                                                      end=end, dialogue_gain=.86*gain), indent=2) + "\n", encoding="utf-8")
    print(f"{duration:.3f} s, {end-1} frames, {len(lines)} locked dialogue cuts.")


if __name__ == "__main__":
    main()
