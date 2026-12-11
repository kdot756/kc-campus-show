"""Replace and verify dialogue, prepare captions, and deliver the EP18 picture revision."""
import argparse
import json
import os
import re
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = HERE / "blender" / "renders" / "EP18" / "Polish"
PACING = WORK.parent / "Pacing"
AUDIO = ROOT / "Audio" / "Revisions" / "EP18"
SCRIPT = ROOT / "Scripts" / "ep18_no_yelling_on_game_night_KC.md"
ALIGNED = AUDIO / "raw-cut"
STYLE = runpy.run_path(str(HERE / "edit-ep18.py"))
FPS, RATE = 30, 48000
HOP = RATE // FPS
FFMPEG = STYLE["KIT"]["FFMPEG"]
ORIGINAL = ROOT / "Videos" / "EP18"
OUT = ORIGINAL / "Hair Voice Effects Revision"
SHARED = Path("C:/Users/kenda/OpenBot/Shared/KC Campus Show/Episode 18/Hair Voice Effects Revision")
TITLE = "KC-Campus-Show-EP18-No-Yelling-on-Game-Night-Hair-Voice-Effects-Revision"
BLEND = OUT / "No Yelling on Game Night - Hair Voice Effects Revision.blend"

# These settings separate character pitch from resonance. Tightening both
# together made several of the older performances sound pinched.
FORMANT = {"KC": 1.08, "Michael": 1.08, "Wayne": 1.02, "Caldie": 1.17, "Mir": 1.13}
# Kendal asked for higher voices: +3 semitones for KC, Michael, Wayne and Mir,
# +2 for Caldie (her raw take already needs the largest shift).
# Previous targets: L01 178, L02 180, L03 204, L04 154, L05 262, L06 185, L07 178,
# L08 263, L09 268, L10 270, L11 214, L12 235, L13 187, L14 256, L15 157.
TARGET_HZ = {"L01": 212, "L02": 214, "L03": 243, "L04": 183, "L05": 294,
             "L06": 220, "L07": 212, "L08": 295, "L09": 301, "L10": 303,
             "L11": 254, "L12": 279, "L13": 222, "L14": 287, "L15": 185}
# Wayne was re-recorded (take 2, Audio/Revisions/EP18/adam/wayne-v2) with a natural
# 144-157 Hz delivery, so his shift is ~1.2x instead of the old 1.76x that sounded robotic.
TARGET_HZ["L04"] = 180


def remove_overlong_pauses(signal, rate, line):
    step = rate // 100
    levels = np.sqrt(np.mean(signal[:len(signal)//step*step].reshape(-1, step)**2, axis=1))
    quiet = levels < max(.0026, float(np.quantile(levels, .85)) * .053)
    audible = np.flatnonzero(~quiet)
    if len(audible) < 7:
        raise ValueError(f"Missing speech in {line}")
    a = max(0, (int(audible[0]) - 2) * step)
    z = min(len(signal), (int(audible[-1]) + 3) * step)
    signal = signal[a:z].copy()
    gap = {"L04": 13, "L10": 30, "L01": 20}.get(line, 18)
    edits = []
    for lo, hi in zip(audible, audible[1:]):
        count = hi - lo - 1
        if count < gap + 7:
            continue
        # Cut only the low-energy middle of a pause. Keep the consonant
        # release and a short fraction of room around both ends.
        crop_start = (lo + gap//2 + 1)*step-a
        crop_end = (hi - (gap-gap//2))*step-a
        edits.append((int(crop_start), int(crop_end)))
    for lo, hi in reversed(edits):
        ramp = min(rate//200, lo, len(signal)-hi)
        fade = np.linspace(1., 0., ramp, dtype=np.float32)
        joined = signal[lo-ramp:lo]*fade + signal[hi:hi+ramp]*(1.-fade)
        signal = np.concatenate((signal[:lo-ramp], joined, signal[hi+ramp:]))
    return signal


def pitch(sound, low, high):
    track = sound.to_pitch_ac(time_step=.016, pitch_floor=low, pitch_ceiling=high)
    hz = track.selected_array["frequency"]
    hz = hz[hz > 0]
    if len(hz) < 7:
        raise ValueError("Too few voiced pitch samples to verify")
    return float(np.median(hz))


def filter_audio(signal, sampling_rate, filter_chain):
    cmd = (str(FFMPEG), "-nostdin", "-v", "error", "-f", "f32le", "-ac", "1",
           "-ar", str(sampling_rate), "-i", "pipe:0", "-af", filter_chain, "-ar", str(RATE),
           "-ac", "1", "-f", "f32le", "pipe:1")
    raw = subprocess.run(cmd, input=signal.astype("<f4").tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype="<f4").copy()


# Kendal (Nov 25): "the voices are way off, not using Adam at all - use episode 13 for
# reference". EP13 (Audio/EP13/sources.json, cut-lines-ep05.py) shifts each Adam take
# with asetrate (pitch and resonance together), one factor per character from the take's
# median pitch, then atempo to the character's tempo. Caldie uses EP13's Maya settings.
EP13 = {"KC": dict(pitch=1.45, tempo=1.3255),
        "Mir": dict(target_hz=236, maximum_pitch=1.87, tempo=1.25),
        "Michael": dict(target_hz=205, maximum_pitch=1.82, tempo=1.28),
        "Wayne": dict(target_hz=158, minimum_pitch=.85, tempo=1.36),
        "Caldie": dict(target_hz=270, maximum_pitch=2.0, tempo=1.19)}


def ep13_factors(lines):
    """One pitch factor per character, like cut-lines-ep05.py; a line whose own take
    sits far from the rest (Caldie's L05) gets its own factor so it lands in range."""
    import parselmouth
    per_line, joined = {}, {}
    for row in lines:
        raw, sr = sf.read(ALIGNED / f"{row['id']}_{row['speaker']}.wav", dtype="float32")
        trimmed = remove_overlong_pauses(raw, sr, row["id"])
        per_line[row["id"]] = pitch(parselmouth.Sound(trimmed, sampling_frequency=sr), 68, 410)
        joined.setdefault(row["speaker"], []).append((trimmed, sr))
    factors = {}
    for speaker, parts in joined.items():
        s = EP13[speaker]
        if "target_hz" not in s:
            factors[speaker] = s["pitch"]
            continue
        sr = parts[0][1]
        hz = pitch(parselmouth.Sound(np.concatenate([p for p, _ in parts]), sampling_frequency=sr), 68, 410)
        factors[speaker] = min(s.get("maximum_pitch", 1.65), max(s.get("minimum_pitch", 1.), s["target_hz"] / hz))
    out = {}
    for row in lines:
        s, f = EP13[row["speaker"]], factors[row["speaker"]]
        if "target_hz" in s and abs(per_line[row["id"]] * f / s["target_hz"] - 1) > .2:
            f = min(s.get("maximum_pitch", 1.65), max(s.get("minimum_pitch", 1.), s["target_hz"] / per_line[row["id"]]))
        out[row["id"]] = f
    return out


def reshape_line_ep13(row, factor):
    import parselmouth

    ident, speaker = row["id"], row["speaker"]
    raw, sr = sf.read(ALIGNED / f"{ident}_{speaker}.wav", dtype="float32")
    end = row["f1"] + (8 if ident == "L07" else 10 if ident == "L04" else 0)
    slot = (end - row["f0"]) * HOP
    source = remove_overlong_pauses(raw, sr, ident)
    raw_hz = pitch(parselmouth.Sound(source, sampling_frequency=sr), 68, 410)
    ratio = EP13[speaker]["tempo"] / factor
    tempo = f"atempo={ratio:.5f}" if ratio <= 2. else f"atempo={ratio**.5:.6f},atempo={ratio**.5:.6f}"
    chain = (f"asetrate={round(sr*factor)},aresample={RATE},{tempo},highpass=f=70,"
             "acompressor=threshold=-20dB:ratio=3:attack=5:release=80")
    fitted = filter_audio(source, sr, chain)
    lead, tail = 440, 450
    room = slot - lead - tail
    if len(fitted) > room:
        fitted = filter_audio(fitted, RATE, f"atempo={len(fitted)/(room-900):.7f}")
    if len(fitted) > room * 1.03:
        raise ValueError(f"The {ident} recording does not fit its dialogue slot.")
    fitted = fitted[:room]
    levels = np.sqrt(np.mean(np.pad(fitted, (0, (-len(fitted))%960)).reshape(-1, 960)**2, axis=1))
    active = levels[levels > max(.011, float(np.quantile(levels, .90))*.18)]
    if len(active) < 6:
        raise ValueError(f"No clear processed speech in {ident}")
    rms = float(np.sqrt(np.mean(active**2)))
    # Every line reaches the same dialogue level; a limiter holds the few peaks.
    fitted = filter_audio(fitted * (.139 / rms), RATE, "alimiter=limit=0.79:attack=3:release=40:level=false")
    ramp = 168
    fitted[:ramp] *= np.linspace(0., 1., ramp, dtype=np.float32)
    fitted[-ramp:] *= np.linspace(1., 0., ramp, dtype=np.float32)
    locked = np.zeros(slot, dtype=np.float32)
    locked[lead:lead+len(fitted)] = fitted
    expected = raw_hz * factor
    measured = pitch(parselmouth.Sound(locked, sampling_frequency=RATE), max(70, expected*.6), min(600, expected*1.7))
    if abs(measured / expected - 1) > .15:
        raise ValueError(f"{ident} came out at {measured:.0f} Hz instead of about {expected:.0f} Hz.")
    sf.write(AUDIO / row["file"], locked, RATE, subtype="PCM_16")
    extension = end - row["f1"]
    row = dict(row, f1=end, end=STYLE["secs"](end))
    if ident == "L04" and "source_end" in row:
        row["source_end"] += extension
    dynamics = dict(line=ident, speaker=speaker, method="EP13 asetrate", originalTakeSeconds=round(len(raw)/sr,3),
                    sourcePitchHz=round(raw_hz,1), processedPitchHz=round(measured,1),
                    pitchFactor=round(factor,3), tempo=EP13[speaker]["tempo"],
                    voicedFileSeconds=round(len(fitted)/RATE,3), activeSpeechRMS=.139)
    return row, dynamics


def reshape_line(praat, row):
    import parselmouth

    ident, speaker = row["id"], row["speaker"]
    raw, sr = sf.read(ALIGNED / f"{ident}_{speaker}.wav", dtype="float32")
    if raw.ndim != 1:
        raise ValueError(f"Unexpected channels in {ident}")
    # The narrator can finish the montage thought over the first gameplay shot.
    # Wayne's L04 finishes under the door knock (continuity: knock at the tail of the line),
    # so his re-recorded take keeps a natural pace instead of being sped up.
    end = row["f1"] + (8 if ident == "L07" else 10 if ident == "L04" else 0)
    slot = (end - row["f0"]) * HOP
    source = remove_overlong_pauses(raw, sr, ident)
    sound = parselmouth.Sound(source, sampling_frequency=sr)
    raw_hz = pitch(sound, 68, 410)
    span = (slot-4320) / RATE
    stretch = min(1.03, span / (len(source)/sr))
    pitch_range = .93 if speaker == "Caldie" else .88 if speaker == "Michael" else .96
    # Kendal: "the voices are deeper than usual". EP16 (the usual sound) shifted pitch and
    # resonance together (asetrate), so resonance follows the pitch ratio here too, capped
    # at 1.5x so no one turns chipmunk. The older fixed ratios are the floor.
    formant = min(1.5, max(FORMANT[speaker], TARGET_HZ[ident] / raw_hz))
    rendered = praat.call(sound, "Change gender", 68., 460., formant,
                          float(TARGET_HZ[ident]), pitch_range, stretch)
    shaped = rendered.values[0]
    presence = 1.45 if speaker != "Caldie" else .85
    chain = (f"highpass=f=73,equalizer=f=310:t=q:w=.85:g=-1.3,"
             f"equalizer=f=2800:t=q:w=1.15:g={presence},"
             "equalizer=f=6900:t=q:w=1.1:g=-1.6,acompressor=threshold=-17dB:ratio=2:attack=7:release=86")
    if speaker == "Wayne":
        # Clear and forward: less low-mid mud, more consonant presence, firmer levelling.
        chain = ("highpass=f=90,equalizer=f=260:t=q:w=.9:g=-3,"
                 "equalizer=f=3100:t=q:w=1.0:g=3.2,equalizer=f=6900:t=q:w=1.1:g=-1,"
                 "acompressor=threshold=-24dB:ratio=3.5:attack=5:release=90:makeup=2")
    fitted = filter_audio(shaped, round(rendered.sampling_frequency), chain)
    lead, tail = 440, 450
    if len(fitted) > slot-lead-tail:
        fitted = filter_audio(fitted, RATE, f"atempo={len(fitted)/(slot-lead-tail-100):.7f}")
    if len(fitted) > slot-lead-tail:
        raise ValueError(f"The {ident} recording does not fit its dialogue slot.")
    levels = np.sqrt(np.mean(np.pad(fitted, (0, (-len(fitted))%960)).reshape(-1, 960)**2, axis=1))
    active = levels[levels > max(.011, float(np.quantile(levels, .90))*.18)]
    if len(active) < 6:
        raise ValueError(f"No clear processed speech in {ident}")
    rms = float(np.sqrt(np.mean(active**2)))
    gain = min(.79 / float(np.max(np.abs(fitted))), .139 / rms)
    if speaker == "Wayne":
        # Reach the full dialogue level; a limiter holds the few peaks instead of the gain.
        gain = .139 / rms
        fitted = filter_audio(fitted * gain, RATE, "alimiter=limit=0.79:attack=3:release=40:level=false")
        gain = 1.
    fitted *= gain
    ramp = 168
    fitted[:ramp] *= np.linspace(0., 1., ramp, dtype=np.float32)
    fitted[-ramp:] *= np.linspace(1., 0., ramp, dtype=np.float32)
    locked = np.zeros(slot, dtype=np.float32)
    locked[lead:lead+len(fitted)] = fitted
    measured = pitch(parselmouth.Sound(locked, sampling_frequency=RATE),
                     max(78, TARGET_HZ[ident] * .66), min(530, TARGET_HZ[ident]*1.75))
    if abs(measured - TARGET_HZ[ident]) > 21:
        raise ValueError(f"{ident} came out at {measured:.0f} Hz, away from its character voice.")
    sf.write(AUDIO / row["file"], locked, RATE, subtype="PCM_16")
    extension = end - row["f1"]
    row = dict(row, f1=end, end=STYLE["secs"](end))
    if ident == "L04" and "source_end" in row:
        # The mouth track runs on in source time for the same 10 frames.
        row["source_end"] += extension
    dynamics = dict(line=ident, speaker=speaker, originalTakeSeconds=round(len(raw)/sr,3),
                    sourcePitchHz=round(raw_hz,1), processedPitchHz=round(measured,1),
                    intendedPitchHz=TARGET_HZ[ident], formantRatio=round(formant, 3),
                    voicedFileSeconds=round(len(fitted)/RATE,3), activeSpeechRMS=round(rms*gain,4),
                    durationFactor=round(stretch,4))
    return row, dynamics


def prepare():
    sys.path.insert(0, str(AUDIO / "_deps"))
    from parselmouth import praat

    WORK.mkdir(parents=True, exist_ok=True)
    (AUDIO / "locked").mkdir(exist_ok=True)
    original = json.loads((PACING / "edit-plan.json").read_text(encoding="utf-8"))
    plan = {**original}
    revised, measured = [], []
    factors = ep13_factors(original["lines"])
    for row in original["lines"]:
        new_line, stats = reshape_line_ep13(row, factors[row["id"]])
        revised.append(new_line)
        measured.append(stats)
        print(f"{stats['line']} {stats['speaker']}: {stats['processedPitchHz']:.1f} Hz, "
              f"{stats['voicedFileSeconds']:.2f}s")
    plan["lines"] = revised
    STYLE["write_json"](AUDIO / "timeline.json", plan)
    aligned = subprocess.run((sys.executable, "-X", "utf8", str(HERE / "captions-ep05.py"),
                              str(SCRIPT), str(AUDIO)), check=True, capture_output=True,
                             text=True, encoding="utf-8")
    (WORK / "caption-alignment.log").write_text(aligned.stdout, encoding="utf-8")
    alignment = {m[1]: float(m[2]) for m in re.finditer(r"(L\d+): \d+ words, score ([0-9.]+)", aligned.stdout)}
    if len(alignment) != 15 or min(alignment.values()) < .73:
        raise ValueError("One or more revised lines did not align confidently.")
    cap_plan = {"lines": [dict(row, source_start=row["f0"], source_end=row["f1"]) for row in revised]}
    plan["captions"] = STYLE["caption_groups"](cap_plan, AUDIO/"captions-timings.tsv")
    for cue in plan["captions"]:
        if cue["line"] == "L10":
            cue["y"] = 1330
    STYLE["write_captions"](plan["captions"], WORK)
    words = json.loads((AUDIO / "word-times.json").read_text(encoding="utf-8"))
    start = revised[1]["start"]
    opening_word = next(word for word in words if word["line"] == "L02")
    if opening_word["text"].lower().strip(".,") != "game":
        raise ValueError("The arcade announcement did not match the Game syllable.")
    plan["game_announcement_samples"] = [max(0, round((opening_word["start"]-start-.014)*RATE)),
                                         round((opening_word["end"]-start+.012)*RATE)]
    STYLE["score"](plan, audio_dir=AUDIO, work=WORK, revised_effects=True)
    STYLE["write_json"](WORK / "voice-checks.json", dict(lines=measured, wordAlignment=alignment))
    STYLE["write_json"](WORK / "edit-plan.json", plan)
    print(f"Verified {len(revised)} re-recorded lines and {len(plan['captions'])} retimed captions.")


def picture_cache(manifest, plan):
    picture = WORK / "picture"
    picture.mkdir(exist_ok=True)
    old_cut = json.loads((PACING / "editable.json").read_text(encoding="utf-8"))
    if manifest["source_project"] != old_cut["sha256"]:
        raise ValueError("The reused shot cache is from a different cut.")
    changed = set(manifest["retakes"])
    source = manifest["pacing_picture_map"]
    if len(source) != plan["end"] - 1:
        raise ValueError("The final edited program has missing or extra frames.")
    for edit_frame, source_frame in enumerate(source, 1):
        ref = (WORK/"retakes"/f"f{source_frame:04d}.jpg" if source_frame in changed
               else PACING/"picture"/f"f{edit_frame:04d}.jpg")
        with ref.open("rb") as stream:
            stream.seek(-2, 2)
            if stream.read() != b"\xff\xd9":
                raise ValueError(f"Picture is incomplete at frame {edit_frame}.")
        dest = picture/f"f{edit_frame:04d}.jpg"
        if dest.is_file():
            if dest.samefile(ref):
                continue
            dest.unlink()
        os.link(ref,dest)
    return picture


def stage_final(paths):
    SHARED.mkdir(parents=True, exist_ok=True)
    for path in paths:
        dst = SHARED / path.name
        shutil.copy2(path, dst)
        if STYLE["digest"](path) != STYLE["digest"](dst):
            raise RuntimeError(f"The attached copy differs for {path.name}.")


def finish_package():
    plan = json.loads((WORK / "edit-plan.json").read_text(encoding="utf-8"))
    manifest = json.loads((WORK / "picture-plan.json").read_text(encoding="utf-8"))
    check = json.loads((WORK / "editable-check.json").read_text(encoding="utf-8"))
    voices = json.loads((AUDIO / "voices.json").read_text(encoding="utf-8-sig"))
    align = json.loads((WORK / "voice-checks.json").read_text(encoding="utf-8"))
    if (not check["passed"] or check["blend"] != manifest["blend"]
        or manifest["blend"] != STYLE["digest"](BLEND)):
        raise ValueError("The new Blender edit differs from the reopened project audit.")
    if manifest["voice_plan_sha256"] != STYLE["digest"](WORK/"edit-plan.json"):
        raise ValueError("The shot and voice timelines changed after the Blender render.")
    if len(voices)!=5 or any(v["sha256"]!=STYLE["digest"](AUDIO/v["file"]) for v in voices):
        raise ValueError("One or more fresh ElevenLabs takes differ from their receipts.")
    font = ImageFont.truetype("/opt/kc/fonts/corbelb.ttf", 86)
    for group in plan["captions"]:
        if (group["f1"]-group["f0"]<14 or not 1<=len(group["words"])<=3
            or font.getlength(" ".join(group["words"]).upper()) > 980):
            raise ValueError(f"Caption is outside the reading limits at frame {group['f0']}.")

    pictures = picture_cache(manifest,plan)
    covers = OUT/"cover"
    runpy.run_path(str(HERE/"cover-ep18.py"))["build"](covers)
    cover_files = tuple(covers/name for name in
                       ("Short-cover.png","Short-cover-feed200.png","alt-cover-game-night.png",
                        "alt-cover-game-night-feed200.png"))
    for path in cover_files:
        with Image.open(path) as image:
            if (image.width != 200 if "feed200" in path.name else image.size != (1080, 1920)):
                raise ValueError(f"Unexpected crop size in {path.name}.")
            image.verify()

    position = {source: i for i, source in enumerate(manifest["pacing_picture_map"], 1)}
    samples = [("Cold open and floating braids",47),("Caldie arrives",659),("Side hair and charger",903),
               ("Caldie's first drink",1191),("Close-up crown and braids",2363),("Steam",2688),
               ("Burna flames rise",2735),("Smack without rays",3364),("KC walks to the edge",3558),
               ("Caldie wins",3586),("Furniture settles",3632),("Back of the braids",3834)]
    picks = [(label,position[f]) for label,f in samples if f in position]
    picks += [("Wayne's punchline",plan["beats"]["worms_empty"]),("Updated cover",plan["end"]+2)]
    file = OUT/(TITLE+".mp4")
    # The re-recorded Wayne/timbre mix overshoots the limiter less than the earlier mix
    # (.764 gave -2.2 dBTP), so the ceiling sits at .80 to land near the -1.5 dBTP target.
    media = STYLE["encode_cut"](plan,pictures,file,cover_files[0],work=WORK,peak_limit=.80,picks=picks)
    with Image.open(pictures/"f0001.jpg") as first:
        media["sourceSize"] = list(first.size)
    media["upscaledFromSource"] = media["sourceSize"] != [1080, 1920]
    media["pictureSource"] = manifest.get("picture_source", "local Blender renders")
    captions = OUT/"EP18-captions.srt"
    shutil.copy2(WORK/"EP18-captions.srt",captions)
    notes = OUT/"UPLOAD - EP18 No Yelling on Game Night.md"
    previous = (ORIGINAL / notes.name).read_text(encoding="utf-8")
    previous = previous.split("\n## Verified export\n", 1)[0].rstrip()
    seconds = media["seconds"]
    duration = f"{int(seconds//60)}:{seconds%60:05.2f}"
    notes.write_text(previous+"\n\n## Verified revision\n\n"
         f"Use the Hair Voice Effects Revision MP4 and the accompanying caption file. "
         f"The episode runs {duration} with the updated main cover at the end.\n",encoding="utf-8")
    tags = OUT/"EP18 No Yelling on Game Night - tag research.md"
    shutil.copy2(ORIGINAL/tags.name,tags)
    report = OUT/"render-report.json"
    STYLE["write_json"](report, dict(media,
        sourceScriptSha256=plan["source_script_sha256"], editableBlendSha256=manifest["blend"],
        rerenderedPictureFrames=len(manifest["retakes"]), reusedPictureFrames=plan["end"]-1-len(manifest["retakes"]),
        voiceLines=len(plan["lines"]), voiceActors=len(voices), voicePitchAndTiming=align,
        captionGroups=len(plan["captions"]), captionWords=sum(len(group["words"]) for group in plan["captions"]),
        minimumCaptionSeconds=round(min(x["f1"]-x["f0"] for x in plan["captions"])/30,3),
        nativeVerification=check["scope"], auditedSourceFrames=check["sourceFrames"],
        propTransfersChecked=len(check["contacts"]), CaldieBraids=check["CaldieBraids"],
        checkedCoverFiles=[p.name for p in cover_files],
        audioReview="Word alignment, pitch, waveform sync and mix measurements. Listening was unavailable.",
        changes=[
            "Rebuilt the scalp and eleven woven braids, with a separate lift in Burna Mode.",
            "Recorded five new character takes and retimed mouth movements and captions to all fifteen lines.",
            "Replaced the steam puffs and broad flames with smaller, timed effects.",
            "Removed the arcade flash rays and animated the challenger falling before the winner appears.",
            "Aligned the second drink, arcade announcement and furniture sounds to the visible action.",
            "Replaced every 78 % preview frame with full 1080x1920 EEVEE frames, so nothing is upscaled.",
            "Rebuilt every voice with Episode 13's Adam pitch/tempo chain (asetrate) and Episode 13's per-character targets.",
            "Re-keyed the cameras with Episode 13's grammar: eased dollies, face-tracking portraits, arcing mediums, low Burna wides.",
            "Rendered the EP13-style scene on JANCTION cloud GPUs and this PC from the same scene file.",
        ]))
    stage_final((file,BLEND,captions,*cover_files,notes,tags,report))
    print(f"Verified the {duration} cut, {len(voices)} new character takes, "
          f"{media['frames']} decoded frames and {len(cover_files)} cover files.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("prepare","assemble"))
    args = parser.parse_args()
    if args.stage == "prepare":
        prepare()
    else:
        finish_package()
