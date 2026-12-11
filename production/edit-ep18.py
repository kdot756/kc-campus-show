"""Make the tighter Episode 18 edit from the locked speech and source picture."""
import argparse
import hashlib
import json
import os
import re
import runpy
import shutil
import subprocess
from tempfile import TemporaryDirectory
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import uniform_filter1d


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
AUDIO = ROOT / "Audio" / "EP18"
WORK = HERE / "blender" / "renders" / "EP18" / "Pacing"
SCRIPT = ROOT / "Scripts" / "ep18_no_yelling_on_game_night_KC.md"
ORIGINAL = ROOT / "Videos" / "EP18"
DELIVERY = ORIGINAL / "Pacing Revision"
SHARED = Path("C:/Users/kenda/OpenBot/Shared/KC Campus Show/Episode 18/Pacing Revision")
TITLE = "KC-Campus-Show-EP18-No-Yelling-on-Game-Night-Pacing-Revision"
BLEND = DELIVERY / "No Yelling on Game Night - Pacing Revision.blend"
KIT = runpy.run_path(str(HERE / "mix-ep12.py"))
FPS, RATE = KIT["FPS"], KIT["RATE"]
HOP = RATE // FPS

# Source ranges are one-based and end before the listed out-frame.
CUTAWAYS = {
    "L01": [(182, 192, "Hold the cold open through the sound bridge")],
    "L04": [(598, 625, "The knock and opening door")],
    "L05": [(756, 807, "Caldie crosses into the lounge"),
            (880, 944, "Caldie sets down the handheld and plugs in the phone")],
    "L06": [(1156, 1205, "First drink pickup and sip"), (1214, 1241, "Mir scoots away"),
            (1269, 1312, "Second drink"), (1370, 1408, "Caldie sits with the handheld")],
    "L07": [(1647, 1678, "Wayne's knockout"), (1755, 1780, "Mir mashes the controller"),
            (1794, 1820, "Mir's knockout"), (1888, 1923, "Michael is up next"),
            (1970, 1997, "Michael's knockout")],
    "L08": [(2138, 2162, "KC barely moves"), (2183, 2213, "KC lands the hit"),
            (2213, 2242, "Caldie sees the loss"), (2242, 2268, "First game result")],
    "L09": [(2488, 2518, "KC stays relaxed"), (2538, 2594, "Caldie loses the rematch")],
    "L10": [(2705, 2768, "Steam into ignition"), (2768, 2801, "The table rises"),
            (2853, 2888, "Burna Mode fills the lounge")],
    "L11": [(3139, 3178, "Michael lands behind the couch")],
    "L12": [(3360, 3380, "KC interrupts Mir with the smack")],
    "L13": [(3531, 3603, "KC walks off the stage and Caldie wins"),
            (3603, 3641, "Burna Mode recedes and the furniture lands")],
    "L14": [(3732, 3756, "Caldie walks toward the hall"),
            (3792, 3852, "Caldie clears the doorway and closes it")],
    "L15": [(3963, 3989, "Hold on the boys after Wayne's punchline")],
}

# Only frames with modified effects, lights, or cameras need new Blender renders.
RETAKE_WINDOWS = [(1, 192), (2340, 2391), (2641, 2919), (2981, 3648), (3963, 3989)]


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def secs(frame):
    return (frame - 1) / FPS


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def picture_edit(source):
    lines, cuts = [], []
    cursor = 1

    def append(a, z, title):
        nonlocal cursor
        if not 1 <= a < z <= source["end"] or (cuts and a < cuts[-1]["source_end"]):
            raise ValueError(f"Invalid or reordered source range for {title}")
        cuts.append(dict(f0=cursor, f1=cursor + z - a, source_start=a, source_end=z, name=title))
        cursor += z - a

    for row in source["lines"]:
        a, z = row["f0"], row["f1"]
        append(a, z, f"{row['id']} {row['speaker']}")
        cut = cuts[-1]
        lines.append(dict(row, f0=cut["f0"], f1=cut["f1"], start=secs(cut["f0"]),
                          end=secs(cut["f1"]), source_start=a, source_end=z))
        for first, last, title in CUTAWAYS.get(row["id"], ()):
            append(first, last, title)

    def locate(frame):
        for cut in cuts:
            if cut["source_start"] <= frame < cut["source_end"]:
                return cut["f0"] + frame - cut["source_start"]
        return None

    beats = {}
    for name, frame in source["beats"].items():
        edit_frame = locate(frame)
        if edit_frame is not None:
            beats[name] = edit_frame
    beats["second_drink_open"] = locate(1269)
    beats["walkoff"] = locate(3531)
    retakes = []
    for cut in cuts:
        for start, stop in RETAKE_WINDOWS:
            a, z = max(start, cut["source_start"]), min(stop, cut["source_end"])
            if a >= z:
                continue
            if retakes and a == retakes[-1][1]:
                retakes[-1][1] = z
            else:
                retakes.append([a, z])
    return dict(fps=FPS, end=cursor, duration=secs(cursor), lines=lines, cuts=cuts,
                beats=beats, retake_ranges=retakes, source_script_sha256=digest(SCRIPT),
                source_timeline_sha256=digest(AUDIO / "timeline.json"))


def caption_groups(plan, timing_path=AUDIO / "captions-timings.tsv"):
    groups = []
    data = timing_path.read_text(encoding="utf-8").splitlines()
    for row in data:
        kind, first, last = row.split("\t")
        if kind == "G":
            a, z = float(first), float(last)
            line = next(line for line in plan["lines"]
                        if secs(line["source_start"]) - .002 <= a < z <= secs(line["source_end"]) + .002)
            shift = line["f0"] - line["source_start"]
            f0, f1 = round(a * FPS) + 1 + shift, round(z * FPS) + 1 + shift
            f0 = max(f0, line["f0"])
            f1 = min(line["f1"], max(f1, f0 + 14))
            if groups and groups[-1]["line"] == line["id"]:
                previous = groups[-1]
                if f0 - previous["f1"] <= 7:
                    previous["f1"] = f0
            groups.append(dict(f0=f0, f1=f1, line=line["id"], words=[]))
        elif kind == "W":
            groups[-1]["words"].append(last)
    for cue in groups:
        if not 1 <= len(cue["words"]) <= 3 or cue["f1"] - cue["f0"] < 14:
            raise ValueError(f"Check the revised caption bounds for {cue}")
    if any(a["f1"] > z["f0"] for a, z in zip(groups, groups[1:])):
        raise ValueError("Revised captions overlap")
    return groups


def subtitle_stamp(frame, ass=False):
    scale = 100 if ass else 1000
    # A floor keeps a cue boundary from landing one video frame late.
    ticks = (frame - 1) * scale // FPS
    h, r = divmod(ticks, 3600 * scale)
    m, r = divmod(r, 60 * scale)
    s, tail = divmod(r, scale)
    return f"{h}:{m:02d}:{s:02d}.{tail:02d}" if ass else f"{h:02d}:{m:02d}:{s:02d},{tail:03d}"


def write_captions(groups, work=WORK):
    srt, ass = [], []
    for i, cue in enumerate(groups, 1):
        a, z = cue["f0"], cue["f1"]
        text = " ".join(cue["words"])
        srt.append(f"{i}\n{subtitle_stamp(a)} --> {subtitle_stamp(z)}\n{text}\n")
        y = cue.get("y", 1190)
        ass.append(f"Dialogue: 0,{subtitle_stamp(a,True)},{subtitle_stamp(z,True)},Dialogue,,0,0,0,,"
                   + rf"{{\an5\pos(540,{y})}}" + text.upper())
    (work / "EP18-captions.srt").write_text("\n".join(srt), encoding="utf-8")
    (work / "captions.ass").write_text(
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n"
        "ScaledBorderAndShadow: yes\nWrapStyle: 2\n\n[V4+ Styles]\n"
        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,"
        "Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,"
        "Alignment,MarginL,MarginR,MarginV,Encoding\n"
        "Style: Dialogue,Corbel,86,&H00E6F5FF,&H00E6F5FF,&H00121720,&H780F1522,"
        "-1,0,0,0,100,100,0,0,1,6,1,5,72,72,12,1\n\n[Events]\n"
        "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
        + "\n".join(ass) + "\n", encoding="utf-8")


def score(plan, *, audio_dir=AUDIO, work=WORK, revised_effects=False):
    mix, note, noise, sweep, groove = (KIT[key] for key in ("mix", "note", "noise", "sweep", "groove"))
    size = (plan["end"] - 1) * HOP
    spoken, music, FX, room = (np.zeros(size, dtype=np.float32) for _ in range(4))
    duck = np.ones(size, dtype=np.float32)
    fx_duck = np.ones(size, dtype=np.float32)
    beats = plan["beats"]
    voice_gain = .88
    for row in plan["lines"]:
        wave, rate = sf.read(audio_dir / row["file"], dtype="float32")
        a, z = (row["f0"] - 1) * HOP, (row["f1"] - 1) * HOP
        if rate != RATE or wave.shape != (z - a,):
            raise ValueError(f"{row['id']} no longer matches the locked 48 kHz take")
        spoken[a:z] = voice_gain * wave
        # Wayne's deadpan lines sit low in his range: give them extra room.
        if row["speaker"] == "Wayne":
            duck[a:z], fx_duck[a:z] = .30, .55
        else:
            duck[a:z] = .49
    duck = uniform_filter1d(duck, round(RATE * .15))
    fx_duck = uniform_filter1d(fx_duck, round(RATE * .15))

    # Keep one rhythmic bed across the edits. Shifts in energy follow the story.
    duration = plan["duration"]
    groove(music, 0, duration, 106, "funk")
    for i, at in enumerate(np.arange(0., duration - .18, 60 / 106)):
        for pitch in ((50, 57, 65), (48, 55, 64))[(i // 8) % 2]:
            mix(music, note(pitch, 1.12, 3.2, (1, .14, .04)), at, .030)
    beat_grid = np.arange(0, duration-.15, 30/106)
    intensity_sections = [(0, plan["lines"][1]["start"]-.1, .20),
                          (secs(beats["round_wayne"]), secs(beats["rematch_ko"]), .12),
                          (secs(beats["ignite"]), secs(beats["final_game"]), .24)]
    for start, end, gain in intensity_sections:
        for i, at in enumerate(beat_grid[(beat_grid >= start) & (beat_grid < end - .08)]):
            pitch = (41, 41, 47, 42, 39, 46, 42, 46)[i % 8]
            mix(music, note(pitch, .25, 7.1, (1, .31, .20)), at, gain)
    for at in np.arange(0., duration, 1.64):
        mix(room, noise(2.1, 120, 1580, .6), at, .055)

    def cue(name, signal, gain):
        if name in beats:
            mix(FX, signal, secs(beats[name]), gain)

    for name, length, low, high, decay, gain in (
        ("bite", .20, 360, 6620, 18, .22), ("knock", .13, 92, 2080, 22, .43),
        ("can_one_crack", .17, 430, 9820, 21, .36),
        ("can_one_sip", .40, 96, 420, 8, .28), ("can_two_sip", .40, 96, 470, 8, .27),
        ("ignite", .83, 82, 8800, 4, .47), ("quake", .36, 79, 4625, 9, .40),
        ("cushion_throw", .45, 153, 4350, 7, .31), ("smack", .13, 232, 5600, 23, .45),
        ("furniture_home", .28, 60, 1950, 13, .39), ("phone_unplug", .12, 670, 2200, 19, .19),
        ("exit_close", .17, 98, 2900, 15, .26), ("worms_empty", .22, 780, 6500, 19, .24),
    ):
        cue(name, noise(length, low, high, decay), gain)
    if revised_effects:
        # The second can is already at Caldie's face when this insert starts.
        # Cue the drink rather than an off-screen can opening.
        cue("second_drink_open", noise(.24, 125, 640, 9), .17)
        cue("lift", note(31, .60, 7, (1, .22, .11), bend=11), .23)
        cue("furniture_home", note(36, .26, 17, (1, .33, .08), bend=-40), .30)
    else:
        cue("second_drink_open", noise(.15, 480, 9520, 21), .32)
    for name, length, low, high, gain in (
        ("rewind", .28, 1490, 380, .22), ("first_hit", .18, 100, 2270, .40),
        ("second_hit", .21, 220, 2700, .40), ("steam", .42, 765, 2400, .23),
        ("cushion_pass", .38, 608, 130, .26), ("walkoff", .37, 939, 253, .24),
    ):
        cue(name, sweep(length, low, high), gain)
    for name in ("wayne_ko", "mir_ko", "michael_ko", "rematch_ko", "phone_plug"):
        cue(name, note(82, .21, 17, (1, .25, .28), bend=-78), .29)
    cue("smack", note(79, .15, 21, (1, .19, .25), bend=-170), .37)

    take, _ = sf.read(audio_dir / plan["lines"][1]["file"], dtype="float32")
    if revised_effects:
        begin, end = plan["game_announcement_samples"]
        game = take[begin:end].copy()
    else:
        game = take[:round(RATE*.27)].copy()
    game[-720:] *= np.linspace(1., 0., 720)
    for name in ("first_game", "final_game"):
        cue(name, game, .48)
        cue(name, note(60, .30, 14, (1, .30, .32), bend=425), .38)

    # Keep audible lounge tone under the win reaction and the ending look.
    win0 = round((secs(beats["final_game"]) + .22) * RATE)
    win1 = win0 + round(.60 * RATE)
    music[win0:win1] *= 1. - .79 * np.sin(np.linspace(0, np.pi, win1 - win0)) ** 2
    bed = .37 * music * duck + .54 * FX * fx_duck + room
    fade = round(.18 * RATE)
    bed[-fade:] *= np.linspace(1., .20, fade)
    master = spoken + bed
    gain = min(1., .91 / max(.01, float(np.max(np.abs(master)))))
    sf.write(work / "EP18-bed.wav", bed * gain, RATE, subtype="PCM_16")
    sf.write(work / "EP18-mix.wav", master * gain, RATE, subtype="PCM_16")
    plan["dialogue_gain"] = voice_gain * gain


def prepare():
    WORK.mkdir(parents=True, exist_ok=True)
    source = json.loads((AUDIO / "timeline.json").read_text(encoding="utf-8"))
    plan = picture_edit(source)
    plan["captions"] = caption_groups(plan)
    write_captions(plan["captions"])
    score(plan)
    write_json(WORK / "edit-plan.json", plan)
    print(f"{plan['duration'] + 8/FPS:.2f}s including the cover; {len(plan['lines'])} voice lines; "
          f"{sum(z-a for a,z in plan['retake_ranges'])} updated picture frames.")


def link_picture(plan):
    cache = HERE / "blender" / "frames_ep18"
    retakes = WORK / "retakes"
    selected = WORK / "picture"
    selected.mkdir(exist_ok=True)
    old_hash = (cache / "scene.sha256").read_text(encoding="utf-8-sig").strip()
    manifest = json.loads((WORK / "editable.json").read_text(encoding="utf-8"))
    if old_hash != manifest["source_sha256"] or digest(BLEND) != manifest["sha256"]:
        raise ValueError("The frame cache or revised Blender project differs from its saved revision.")
    graphics = json.loads((WORK / "graphics-readback.json").read_text(encoding="utf-8"))
    if graphics["blend_sha256"] != manifest["sha256"]:
        raise ValueError("The corrected graphic-effect frames must match the final Blender project.")
    if digest(WORK / "edit-plan.json") != manifest["edit_plan_sha256"]:
        raise ValueError("The edited render and Blender project have different timings.")

    new_frames = {f for start, end in plan["retake_ranges"] for f in range(start, end)}
    for cut in plan["cuts"]:
        for frame in range(cut["source_start"], cut["source_end"]):
            edit_frame = cut["f0"] + frame - cut["source_start"]
            src = (retakes if frame in new_frames else cache) / f"f{frame:04d}.jpg"
            dst = selected / f"f{edit_frame:04d}.jpg"
            with src.open("rb") as file:
                file.seek(-2, 2)
                if file.read() != b"\xff\xd9":
                    raise ValueError(f"Source picture {src} is incomplete.")
            if dst.is_file():
                if dst.samefile(src):
                    continue
                dst.unlink()
            os.link(src, dst)
    return selected


def master_sound(assembler, path, scratch, limit=.798):
    ff = assembler["ff"]
    pan = "pan=stereo|c0=0.707*c0|c1=0.707*c0,"
    measured = ff("-i", path, "-af", pan + "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                  "-vn", "-f", "null", "NUL", capture=True)
    stats = json.loads(re.findall(r"\{[^{}]+\}", measured)[-1])
    gain = -14.0 - float(stats["input_i"])
    filters = (f"{pan}volume={gain:.3f}dB,aresample=192000,"
               f"alimiter=limit={limit:.4f}:attack=5:release=65:level=0:latency=1,aresample=48000")
    ff("-i", path, "-af", filters, "-c:a", "pcm_s16le", scratch)
    return gain


def max_quiet_seconds(mix, limit_db=-50.):
    rms = np.sqrt(np.mean(mix.reshape(-1, HOP) ** 2, axis=1))
    count, longest = 0, 0
    for quiet in rms < 10 ** (limit_db / 20):
        count = count + 1 if quiet else 0
        longest = max(longest, count)
    return longest / FPS


def audio_waveform(readback, video, frames):
    decoded = readback["run"](KIT["FFMPEG"], "-nostdin", "-v", "error", "-i", video,
                              "-vn", "-ac", "1", "-ar", RATE, "-f", "f32le", "pipe:1", binary=True)
    program_samples = frames * HOP
    waveform = np.frombuffer(decoded, dtype="<f4")[:program_samples]
    if len(waveform) != program_samples:
        raise ValueError(f"The soundtrack does not span the program in {video.name}.")
    return waveform


def probe_audio(readback, plan, program, reference):
    sync = readback["sample_sync"](plan, program, reference)
    waveform = audio_waveform(readback, program, plan["end"] - 1)
    longest = max_quiet_seconds(waveform)
    if longest > .15:
        raise ValueError(f"The export still has a {longest:.2f}s low-level stretch.")
    return sync, longest


def readback_sheet(readback, video, plan, *, work=WORK, picks=None):
    beats = plan["beats"]
    picks = picks or [("Cold open", 33), ("Sound bridge", beats["rewind"]+2), ("Dorm reset", plan["lines"][1]["f0"]+5),
             ("Door knock", beats["knock"]), ("Charger", beats["phone_plug"]),
             ("First drink", beats["can_one_sip"]+2), ("Second drink", beats["can_two_sip"]+2),
             ("Mir's round", beats["mir_ko"]), ("Caldie rematch", plan["lines"][9]["f0"]+45),
             ("Flames rise", beats["ignite"]+24), ("Cushion passes", beats["cushion_pass"]),
             ("Smack, after removing the rays", beats["smack"]+4), ("Caldie wins", beats["final_game"]+4),
             ("Furniture settles", beats["furniture_home"]), ("Clear doorway", beats["exit_clear"]+5),
             ("Wayne's punchline", beats["worms_empty"]), ("Last reaction", plan["end"]-2),
             ("Main cover", plan["end"]+2)]
    path = work / "export-readback"
    path.mkdir(exist_ok=True)
    select = "+".join(f"eq(n\\,{frame-1})" for _, frame in picks)
    readback["run"](KIT["FFMPEG"], "-nostdin", "-v", "error", "-y", "-i", video, "-vf",
                    f"select={select}", "-fps_mode", "passthrough", path / "sample-%02d.png")
    font = ImageFont.truetype("/opt/kc/fonts/corbelb.ttf", 16)
    sheet = Image.new("RGB", (1230, ((len(picks)+5)//6) * 391 + 12), "#19232b")
    draw = ImageDraw.Draw(sheet)
    for i, (name, frame) in enumerate(picks):
        x, y = 10 + i%6*204, 10 + i//6*391
        with Image.open(path / f"sample-{i+1:02d}.png") as image:
            if image.size != (1080, 1920):
                raise ValueError("A sample did not decode at delivery size.")
            sheet.paste(image.convert("RGB").resize((190, 338), Image.Resampling.LANCZOS), (x, y))
        draw.text((x, y+342), f"{secs(frame):.2f}s  {name}", fill="#f9f6ee", font=font)
    sheet.save(work / "EP18 revised export review.jpg", quality=93)
    return dict(picks)


def stage_delivery(video, captions, report):
    for name in ("Short-cover.png", "Short-cover-feed200.png",
                 "alt-cover-game-night.png", "alt-cover-game-night-feed200.png"):
        path = DELIVERY / "cover" / name
        path.parent.mkdir(exist_ok=True)
        shutil.copy2(ORIGINAL / "cover" / name, path)
    research = "EP18 No Yelling on Game Night - tag research.md"
    shutil.copy2(ORIGINAL / research, DELIVERY / research)
    base_note = ORIGINAL / "UPLOAD - EP18 No Yelling on Game Night.md"
    text = base_note.read_text(encoding="utf-8").split("\n## Verified export\n", 1)[0].rstrip()
    note_path = DELIVERY / base_note.name
    seconds = report["seconds"]
    clock = f"{int(seconds//60)}:{seconds%60:05.2f}"
    note_path.write_text(text + "\n\n## Verified pacing revision\n\n"
        f"Use the Pacing Revision MP4 and matching SRT. The Short runs {clock} with the main cover tail.\n",
        encoding="utf-8")
    SHARED.mkdir(parents=True, exist_ok=True)
    for src in (video, BLEND, captions, note_path, DELIVERY / "render-report.json"):
        dst = SHARED / src.name
        shutil.copy2(src, dst)
        if digest(src) != digest(dst):
            raise ValueError(f"The delivery copy differs for {src.name}.")


def encode_cut(plan, pictures, out, cover, *, work=WORK, peak_limit=.798, picks=None):
    assembler = runpy.run_path(str(HERE / "assemble-ep05.py"))
    reading = runpy.run_path(str(HERE / "verify-ep18.py"))
    ffmpeg = KIT["FFMPEG"]
    encode = assembler["ENCODE"].copy()
    encode[encode.index("-crf") + 1] = "19"
    encode += ["-maxrate", "7400k", "-bufsize", "12000k"]
    out.parent.mkdir(exist_ok=True)
    reference = work / "EP18-mix.wav"
    with TemporaryDirectory(dir=work, prefix="master-") as folder:
        staging = Path(folder)
        video_only = staging / "picture.mp4"
        pcm = staging / "master.wav"
        candidate = staging / out.name
        gain = master_sound(assembler, reference, pcm, limit=peak_limit)
        filters = ("format=yuv420p,hqdn3d=1.05:0.85:0:0,"
                   "scale=1080:1920:flags=lanczos:out_range=tv,"
                   "setsar=1,ass=captions.ass,format=yuv420p")
        subprocess.run([str(ffmpeg), "-nostdin", "-v", "error", "-y", "-framerate", str(FPS),
                        "-start_number", "1", "-i", str(pictures / "f%04d.jpg"), "-frames:v",
                        str(plan["end"] - 1), "-an", "-vf", filters, *encode,
                        "-movflags", "+faststart", str(video_only)], cwd=work, check=True)
        assembler["finish"](candidate, video_only, cover, plan["duration"], encode, program_audio=pcm)
        frames, loudness, peak, cover_error = assembler["verify"](candidate, plan["duration"], cover)
        _, seconds = reading["verify_streams"](candidate, plan)
        if candidate.stat().st_size >= 100_000_000 or not -2.1 <= peak <= -1.0:
            raise ValueError(f"Check the attachment size or the {peak:.1f} dBTP level.")
        reading["run"](ffmpeg, "-nostdin", "-v", "error", "-xerror", "-i", candidate, "-f", "null", "NUL")
        sync, quiet = probe_audio(reading, plan, candidate, reference)
        samples = readback_sheet(reading, candidate, plan, work=work, picks=picks)
        candidate.replace(out)
    return dict(output=out.name, seconds=seconds, frames=frames, fps=FPS, size=[1080,1920],
                pictureCodec="H.264", audioCodec="AAC stereo 48 kHz", sourceSize=[842,1497],
                bytes=out.stat().st_size, sha256=digest(out), fileDecode="passed",
                longestQuietRunSeconds=round(quiet,3), quietRunThresholdDBFS=-50,
                decodedDialogueOffsets=sync, loudnessLUFS=loudness, truePeakDBTP=peak,
                appliedGainDB=round(gain,2), finalCoverFrames=8,
                coverFrameMaxMeanColorError=round(cover_error,2), visualReadbackFrames=samples)


def assemble():
    plan = json.loads((WORK / "edit-plan.json").read_text(encoding="utf-8"))
    pictures = link_picture(plan)
    out = DELIVERY / (TITLE + ".mp4")
    media = encode_cut(plan,pictures,out,ORIGINAL/"cover"/"Short-cover.png")
    subs = DELIVERY / "EP18-captions-Pacing-Revision.srt"
    shutil.copy2(WORK / "EP18-captions.srt", subs)
    old = json.loads((AUDIO / "timeline.json").read_text(encoding="utf-8"))
    reading = runpy.run_path(str(HERE / "verify-ep18.py"))
    prior_mix = audio_waveform(reading, reading["VIDEO"], old["end"] - 1)
    gaps = [z["f0"] - a["f1"] for a, z in zip(plan["lines"], plan["lines"][1:])]
    project = json.loads((WORK / "editable.json").read_text(encoding="utf-8"))
    caption_font = ImageFont.truetype("/opt/kc/fonts/corbelb.ttf", 86)
    if max(caption_font.getlength(" ".join(c["words"]).upper()) for c in plan["captions"]) > 980:
        raise ValueError("One of the revised captions extends past the mobile safe width.")
    report = dict(media,
        originalSeconds=135.0,
        sourceScriptSha256=plan["source_script_sha256"], editableBlendSha256=project["sha256"],
        longestSpeechGapSeconds=round(max(gaps) / FPS, 3),
        previousLongestSpeechGapSeconds=round(max(old["gaps"].values()) / FPS, 3),
        previousLongestQuietRunSeconds=round(max_quiet_seconds(prior_mix), 3),
        rerenderedPictureFrames=sum(z-a for a,z in plan["retake_ranges"]),
        shotSegments=len(project["picture_strips"]), voiceLines=len(plan["lines"]),
        captionGroups=len(plan["captions"]), captionWords=sum(len(c["words"]) for c in plan["captions"]),
        minimumCaptionSeconds=round(min(c["f1"] - c["f0"] for c in plan["captions"]) / FPS, 3),
        captionStyle="Static warm-white Corbel Bold with dark outline", sourceVoices="Original 15 locked ElevenLabs takes",
        audioReview="Checked by waveform, alignment and level measurement",
        editorialChanges=[
            "Trimmed entrances, drinks, gameplay waits and the final reaction.",
            "Held one opening angle and removed rewind graphics and the impact rays.",
            "Reduced flame emission and movement, eased the lighting changes, and held the final scoreboard angle.",
            "Rebuilt the score as a continuous bed and kept room tone underneath the win reaction.",
        ],
    )
    write_json(DELIVERY / "render-report.json", report)
    stage_delivery(out, subs, report)
    print(f"Verified {media['seconds']:.3f}s, {media['frames']} frames, {len(media['decodedDialogueOffsets'])} dialogue offsets, "
          f"{report['captionGroups']} caption groups and {report['bytes']/1e6:.1f} MB.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("prepare", "assemble"), default="prepare", nargs="?")
    args = parser.parse_args()
    if args.stage == "prepare":
        prepare()
    else:
        assemble()
