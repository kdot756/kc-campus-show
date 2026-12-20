"""Build the frame-locked cut of the supplied Blackwood Hall script."""
import json
import math
import re
import runpy
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d
from scipy.signal import resample_poly

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OLD = ROOT / "Audio/EP25"
OUT = OLD / "production"
SCRIPT = ROOT / "Scripts/ep25_our_first_shift_in_haunted_blackwood_hall_KC.md"
KIT = runpy.run_path(str(HERE / "mix-ep12.py"))
FPS, RATE, STEP = 30, 48000, 1600
FFMPEG = KIT["FFMPEG"]
GROUP = dict(zip("L01 L02 L02a L02b L03 L04 L05 L06 L07 L08 L09 L10 L10a L11 L12 L13".split(),
                 "A B B B C D D E F G H I J K L M".split()))
# Action tails make room for the reveal, wardrobe collapse and Wayne's complete exit.
TAIL = {"L01": 10, "L03": 12, "L05": 8, "L06": 34, "L07": 9, "L09": 22,
        "L10a": 20, "L11": 37, "L13": 77}


def load_script():
    voice_sheet = SCRIPT.read_text(encoding="utf8").split("## Voice sheet")[1]
    rows = [m.groups() for m in re.finditer(r"^(L\d+\w?) (.+?): (.+)$", voice_sheet, re.M)]
    assert [r[0] for r in rows] == list(GROUP)
    return rows


def replacement(text):
    replacement_wav = OUT / "L02a_Mir.wav"
    manifest = next(s for s in json.loads((OLD / "sources.json").read_text(encoding="utf8"))
                    if s["who"] == "Mir")
    manifest.update(file="Mir-L02a.mp3", text=text, prompt="[annoyed] " + text)
    (OUT / "sources.json").write_text(json.dumps([manifest], indent=2), encoding="utf8")
    take_sheet = OUT / "mir-line.md"
    take_sheet.write_text(f"## Voice sheet\n\nL02a Mir: {text}\n", encoding="utf8")
    subprocess.run([sys.executable, str(HERE / "cut-lines-ep05.py"), str(take_sheet), str(OUT)], check=True)
    return replacement_wav


def prior_captions():
    groups = []
    for line in (OLD / "captions-timings.tsv").read_text(encoding="utf8").splitlines():
        kind, first, last = line.split("\t")
        start = round(float(first)*FPS)+1
        if kind == "G":
            groups.append((start, round(float(last)*FPS)+1, []))
        else:
            groups[-1][2].append((start, last))
    return groups


def fresh_captions(wave, words):
    lab = ROOT.parent.parent / "_voice-lab"
    sys.path.insert(0, str(lab))
    voice = runpy.run_path(str(lab / "voice-script.py"))
    times, score = voice["Aligner"]()(resample_poly(wave, 1, 2), words)
    if times is None or score < .65:
        raise ValueError(f"Replacement line alignment needs review ({score:.3f}).")
    print(f"Mir full pretzel line alignment {score:.3f}")
    frames = len(wave)//STEP
    slots = np.array_split(np.arange(len(words)), math.ceil(len(words)/3))
    bounds = [0]
    for i, slot in enumerate(slots[1:], 1):
        boundary = round(times[slot[0]][0]*FPS)
        bounds.append(max(bounds[-1]+14, min(boundary, frames-14*(len(slots)-i))))
    bounds.append(frames)
    output = []
    for i, slot in enumerate(slots):
        a, b = bounds[i:i+2]
        starts = [a]
        for j, w in enumerate(slot[1:], 1):
            starts.append(max(starts[-1]+1, min(round(times[w][0]*FPS), b-len(slot)+j)))
        output.append((a, b, [(s, words[w]) for s, w in zip(starts, slot)]))
    return output


def format_time(frame):
    ms = round((frame-1)*1000/FPS)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"


def write_captions(captions):
    srt, tsv = [], []
    for i, (a, b, words) in enumerate(captions, 1):
        assert b-a >= 14 and 1 <= len(words) <= 3
        srt.append(f"{i}\n{format_time(a)} --> {format_time(b)}\n" + " ".join(w for _, w in words))
        tsv.append(f"G\t{(a-1)/FPS:.5f}\t{(b-1)/FPS:.5f}")
        tsv.extend(f"W\t{(f-1)/FPS:.5f}\t{w}" for f, w in words)
    (OUT / "captions.srt").write_text("\n\n".join(srt)+"\n", encoding="utf8")
    (OUT / "captions-timings.tsv").write_text("\n".join(tsv)+"\n", encoding="utf8")


def build():
    OUT.mkdir(exist_ok=True)
    (OUT / "locked").mkdir(exist_ok=True)
    script = load_script()
    mir_take = replacement(dict((lid, text) for lid, _, text in script)["L02a"])
    old_rows = {r["id"]:r for r in json.loads((OLD / "timeline.json").read_text(encoding="utf8"))["lines"]}
    old_caps = prior_captions()
    rows, waves, captions = [], {}, []
    start = 1
    for lid, role, text in script:
        prev = old_rows[lid]
        vo = role.endswith("(VO)")
        speaker = role.removesuffix(" (VO)")
        assert prev["actor"] == speaker and prev["vo"] == vo
        if lid != "L02a":
            assert text == prev["line"], (lid, text, prev["line"])
        path = mir_take if lid == "L02a" else OLD / prev["file"]
        wave, rate = sf.read(path, dtype="float32")
        assert rate == RATE and wave.ndim == 1
        if lid == "L02a":
            envelope = np.sqrt(np.maximum(0, uniform_filter1d(wave**2, 240)))
            voiced = np.flatnonzero(envelope > .003)
            wave = wave[max(0, voiced[0]-240):voiced[-1]+240].copy()
            wave[:96] *= np.linspace(0, 1, 96)
            wave[-96:] *= np.linspace(1, 0, 96)
        wave = np.pad(wave, (0, -len(wave)%STEP))
        end = start + len(wave)//STEP
        output = OUT / prev["file"]
        sf.write(output, wave, RATE, subtype="PCM_16")
        gate = np.sqrt(np.mean(wave.reshape(-1, STEP)**2, axis=1)) > .025
        gate[np.flatnonzero(gate)[-1]] = False
        mouths = np.flatnonzero(gate).tolist() if not vo else []
        rows.append(dict(id=lid, speaker=speaker, text=text, vo=vo, set=prev["set"],
                         f0=start, f1=end, start=(start-1)/FPS, end=(end-1)/FPS,
                         file=prev["file"], group=GROUP[lid], mouth=[start+x for x in mouths]))
        waves[lid] = wave
        if lid == "L02a":
            display = text.replace("—", "— ").split()
            rel = fresh_captions(wave, display)
            captions.extend((a+start,b+start,[(f+start,w) for f,w in words]) for a,b,words in rel)
        else:
            shift = start-prev["f0"]
            captions.extend((a+shift,b+shift,[(f+shift,w) for f,w in words])
                            for a,b,words in old_caps if prev["f0"] <= a < b <= prev["f1"])
        start = end + TAIL.get(lid, 2)
    write_captions(captions)
    by_id = {r["id"]:r for r in rows}

    def at(lid, fraction=0, offset=0):
        row = by_id[lid]
        return row["f0"] + round((row["f1"]-row["f0"])*fraction)+offset

    beats = dict(rewind=at("L01",1), lounge=at("L02"), ripple=at("L03",1), flashback=at("L04"),
                 seep=at("L05",.65), scanner=at("L06",.71), burst=at("L06",1,4),
                 towel=at("L07",.49), hoodie=at("L08",.38), bat=at("L08",.38,12),
                 phase=at("L09",.78), leap=at("L10a",.49), impact=at("L10a",.72),
                 reverse=at("L11",.24), vortex=at("L11",.64), clothes=at("L11",1,15),
                 present=at("L12"), pretzels=at("L13",.83), exit=at("L13",1,39),
                 laugh=at("L13",1,17))
    timeline = dict(fps=FPS, end=start, duration=(start-1)/FPS, cover_frames=8,
                    dialogue_gain=.94, lines=rows, beats=beats, caption_groups=len(captions))
    make_sound(timeline, waves)
    (OUT / "timeline.json").write_text(json.dumps(timeline, indent=2)+"\n", encoding="utf8")
    print(f"{len(rows)} lines and {len(captions)} groups over {timeline['duration']:.2f}s")


def make_sound(timeline, waves):
    mix, note, noise, sweep = (KIT[k] for k in ("mix","note","noise","sweep"))
    b, end = timeline["beats"], timeline["end"]
    voice, score, effects = (np.zeros((end-1)*STEP, np.float32) for _ in range(3))
    duck = np.ones_like(voice)
    sec = lambda f: (f-1)/FPS
    for row in timeline["lines"]:
        a, z = (row["f0"]-1)*STEP, (row["f1"]-1)*STEP
        voice[a:z] = .94*waves[row["id"]]
        duck[a:z] = .37
    for a,z,spacing,theme in ((1,b["rewind"],.32,(43,46,49,48)), (b["lounge"],b["ripple"],.61,(57,64,60,67)),
                              (b["flashback"],b["present"],.63,(43,46,50,49,46,42)),
                              (b["present"],end,.54,(57,64,60,67))):
        for i,t in enumerate(np.arange(sec(a),sec(z)-.12,spacing)):
            mix(score,note(theme[i%len(theme)],.68,8,(1,.35,.16)),t,.12)
    for key, clip, gain in (
        ("rewind",sweep(10/FPS,2690,190),.42), ("lounge",noise(.23,520,5040,25),.29),
        ("ripple",sweep(.40,430,1820),.22), ("flashback",noise(1.2,110,780,3),.19),
        ("seep",noise(.55,100,1150,6),.15), ("scanner",noise(.28,830,6100,8),.28),
        ("burst",note(34,.75,6,(1,.53,.22),bend=-63),.55), ("burst",noise(.52,80,3060,9),.6),
        ("towel",sweep(.37,2040,354),.25), ("hoodie",noise(.36,190,1580,9),.28),
        ("bat",noise(.25,80,2080,16),.54), ("phase",sweep(.56,660,1520),.21),
        ("leap",sweep(.31,1700,470),.27), ("impact",note(36,.44,11,(1,.43,.23)),.57),
        ("impact",noise(.42,98,5100,12),.62), ("reverse",noise(.11,850,5200,25),.20),
        ("vortex",sweep(1.19,260,3400),.46), ("clothes",noise(.38,75,1430,11),.34),
        ("present",note(71,.33,12,(1,.46,.20)),.25), ("pretzels",noise(.24,530,5050,13),.25),
        ("exit",noise(.11,80,790,26),.34),
    ):
        mix(effects,clip,sec(b[key]),gain)
    for f in (*range(8,b["rewind"],10), *range(b["towel"]-24,b["towel"]+30,9),
              *range(b["exit"]-28,b["exit"]+1,8)):
        mix(effects,noise(.105,70,610,28),sec(max(1,f)),.19)
    bed = .39*score*uniform_filter1d(duck, RATE//16)+.49*effects
    for i,who in enumerate(("KC","Mir","Michael")):
        chuckle, rate = sf.read(ROOT/"Audio/EP19/laughs"/(who+".wav"),dtype="float32")
        assert rate==RATE and chuckle.ndim==1
        limit = (end-b["laugh"]-2-i*4)*STEP
        chuckle = chuckle[:limit].copy()
        fade = min(RATE//14,len(chuckle))
        chuckle[-fade:] *= np.linspace(1,0,fade)
        mix(bed,chuckle,sec(b["laugh"]+i*4),.42)
    bed[-RATE//6:] *= np.linspace(1,0,RATE//6)
    stereo = np.column_stack((bed,bed))
    sf.write(OUT / "EP25-bed.wav",stereo,RATE,subtype="PCM_16")
    sf.write(OUT / "EP25-mix.wav",stereo+voice[:,None],RATE,subtype="PCM_24")


if __name__ == "__main__":
    build()
