"""Rescore the original 17 lines using clearer takes and room for articulation."""
import json
import math
import re
import runpy
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

from ep17_revision_timing import FrameMap, stretch_line

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASE = ROOT/"Audio"/"EP17"
AUDIO = ROOT/"Audio"/"Revisions"/"EP17"
REPORTS = HERE/"blender"/"renders"/"EP17"/"Revised"
FFMPEG = Path("ffmpeg")
PITCH = runpy.run_path(str(REPORTS/"inspect-dialogue.py"))["pitch"]
RATE,FPS = 48000,30
HOP = RATE//FPS
PACE = {"KC":208,"Michael":192,"Mir":192,"Wayne":184,"Shadow Figure":205,"Shadow Pitcher":165}
ESTABLISHED_HZ = {"Michael":205,"Mir":236,"Wayne":158,"Shadow Figure":110,"Shadow Pitcher":122}
# Protect the exits, the handoff, and the batter's approach at their original speed.
HOLD_TAIL = {"L04":8,"L06":54,"L07":97,"L09":48,"L10":12,"L12":72,"L13":82,"L14":37,"L16":64}
KC_BOUNDS = {"L01":(166,193),"L06":(182,215),"L08":(172,200),
             "L10":(182,213),"L14":(187,212),"L15":(171,202)}


def take_path(row):
    name = re.sub(r"[^A-Za-z]","",row["speaker"])
    return AUDIO/"raw-cut"/f"{row['id']}_{name}.wav"


def tempo_filter(ratio):
    values = []
    while ratio>2:
        values.append("atempo=2")
        ratio/=2
    while ratio<.5:
        values.append("atempo=0.5")
        ratio*=2
    return ",".join((*values,f"atempo={ratio:.7f}"))


def decode_line(path,rate,factor,tempo):
    af = (f"asetrate={round(factor*rate)},aresample={RATE},{tempo_filter(tempo/factor)},"
          "highpass=f=75,equalizer=f=2850:t=q:w=1.35:g=1.6,"
          "acompressor=threshold=-15dB:ratio=2.0:attack=7:release=90")
    cmd = [str(FFMPEG),"-nostdin","-hide_banner","-v","error","-i",str(path),
           "-af",af,"-ac","1","-ar",str(RATE),"-f","f32le","pipe:1"]
    return np.frombuffer(subprocess.run(cmd,check=True,capture_output=True).stdout,dtype="<f4").copy()


def process(take,row,source,original,median):
    raw,rate = sf.read(take,dtype="float32")
    speaker = row["speaker"]
    ident = row["id"]
    base_factor = source.get("pitch",1.)
    if speaker=="KC":
        low,high = KC_BOUNDS[ident]
        reference = np.clip(median*base_factor,low,high)
        shift = float(reference/median)
    else:
        target = ESTABLISHED_HZ[speaker]
        reference_factor = source.get("pitch",1.)
        if source.get("target_hz"):
            reference_factor = min(source.get("maximum_pitch",1.65),
                                   source["target_hz"]/original)
        natural = median*reference_factor
        reference = target + np.clip((natural-target)*.25,-9,9)
        shift = float(np.clip(reference/median,.68,source.get("maximum_pitch",1.65)))

    word_count = len(row["text"].split())
    if ident=="L04":
        word_count += 3  # I, D, K and K, C are voiced separately.
    if ident=="L02":
        word_count += 1  # I and Q should each read as a letter.
    native = len(raw)/rate
    old_seconds = (row["f1"]-row["f0"])/FPS
    # Leave room for the least compressed take and the longer of the two readings.
    max_tempo = min(source.get("tempo",1.),1.13)
    seconds = max(old_seconds,word_count*60/PACE[speaker],native/max_tempo+.045)
    frames = math.ceil(seconds*FPS - 1e-8)
    rate_factor = min(max_tempo,native/max(.1,frames/FPS-.045))
    samples = decode_line(take,rate,shift,rate_factor)
    voiced = np.flatnonzero(np.abs(samples)>.0028)
    if not len(voiced):
        raise ValueError(f"{ident} has no speech after processing.")
    samples = samples[max(0,int(voiced[0]) - 432):min(len(samples),int(voiced[-1]) + 481)]

    # Match the dialogue's body while keeping consonants and transients clear.
    hops = np.pad(samples,(0,(-len(samples))%960)).reshape(-1,960)
    energies = np.sqrt(np.mean(hops*hops,axis=1))
    active = energies[energies>max(.012,float(energies.max())*.17)]
    rms = float(np.sqrt(np.mean(active*active)))
    gain = min(.84/float(np.max(np.abs(samples))),.126/max(rms,1e-6))
    samples *= gain
    ramp = min(192,len(samples)//5)
    samples[:ramp] *= np.linspace(0,1,ramp,dtype=np.float32)
    samples[-ramp:] *= np.linspace(1,0,ramp,dtype=np.float32)
    # Pad only to a video frame plus a short leading and trailing safety margin.
    lead = 360
    frames = max(frames,math.ceil((len(samples)+lead+410)/HOP))
    signal = np.zeros(frames*HOP,dtype=np.float32)
    signal[lead:lead+len(samples)] = samples
    detail = dict(line=ident,speaker=speaker,raw_hz=median,original_model=source["model"],
                  pitch_factor=round(shift,4),effective_speed=round(rate_factor,4),
                  framed_seconds=round(frames/FPS,3),voice_span_seconds=round(len(samples)/RATE,3),
                  previous_seconds=round(old_seconds,3),processed_hz=PITCH(signal,RATE),
                  dialogue_gain=round(gain,4))
    return signal,frames,detail


def main():
    baseline = json.loads((BASE/"timeline.json").read_text(encoding="utf-8"))
    sources = {entry["who"]:entry for entry in json.loads((AUDIO/"sources.json").read_text(encoding="utf-8"))}
    measures = {}
    for row in baseline["lines"]:
        samples,rate = sf.read(take_path(row),dtype="float32")
        measures[row["id"]] = PITCH(samples,rate)
        if measures[row["id"]] is None:
            measures[row["id"]] = 135.
    cast_median = {speaker:float(np.median([measures[row["id"]] for row in baseline["lines"]
                   if row["speaker"]==speaker])) for speaker in sources}
    cursor,previous_end = 1,1
    rows,takes,details = [],[],[]
    anchors = {1:1}
    (AUDIO/"locked").mkdir(exist_ok=True)
    for original in baseline["lines"]:
        cursor += original["f0"]-previous_end
        p = sources[original["speaker"]]
        take,n,detail = process(take_path(original),original,p,cast_median[original["speaker"]],measures[original["id"]])
        new_end = cursor+n
        stretch_line(anchors,original["f0"],original["f1"],cursor,new_end,HOLD_TAIL.get(original["id"],0))
        sf.write(AUDIO/original["file"],take,RATE,subtype="PCM_16")
        rows.append(dict(original,f0=cursor,f1=new_end,start=(cursor-1)/FPS,end=(new_end-1)/FPS))
        takes.append(take)
        details.append(detail)
        cursor,previous_end = new_end,original["f1"]
        print(f"{detail['line']} {detail['speaker']}: {detail['processed_hz']} Hz, "
              f"{detail['previous_seconds']:.2f}s to {detail['framed_seconds']:.2f}s")
    cursor += baseline["end"]-previous_end
    anchors[baseline["end"]] = cursor
    wire = sorted(anchors.items())
    frame = FrameMap(wire)
    beats = {key:frame(value) for key,value in baseline["beats"].items()}
    score = runpy.run_path(str(HERE/"mix-ep17.py"))["score"]
    output = score(AUDIO,rows,takes,cursor,beats,clear_dialogue=True)
    output["original_frame_map"] = wire
    output["revision"] = 2
    (AUDIO/"timeline.json").write_text(json.dumps(output,indent=2)+"\n",encoding="utf-8")
    (AUDIO/"processing.json").write_text(json.dumps(details,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
