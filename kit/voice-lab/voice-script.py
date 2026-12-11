# Voices a finished script with Chatterbox (Resemble AI, MIT license; runs on this PC's CPU) and times
# every word by forced alignment, so captions and scene beats work the same as with Kokoro.
#
#   .venv\Scripts\python.exe voice-script.py "<script .txt>" --preset energetic
#
# Presets are the voices from the samples (PRESETS below). Writes next to the script:
#   "<script name> - voiceover (<preset>, speed 1).wav"   the name make-explainer.mjs looks for
#                                                          (--voice <preset> --speed 1)
#   "<script name> - word times (<preset>).json"          every script word's start and end
# and runs make-captions.mjs for the sentence .srt and the YouTube caption text. Pop-up captions and
# the word timings make-explainer.mjs reads then come from
#   node make-word-captions.mjs "<script>" --aligned "<word times>" --voice <preset> --speed 1 --json
#
# Same sentence splitting and pauses as make-voiceover.mjs. Every sentence is cached in
# voice-cache\<preset>\ (audio + word times), so an interrupted run resumes and editing one line
# re-voices only that line. Chatterbox now and then slurs, skips or repeats words, so each sentence
# is checked against its own text by the aligner and re-voiced with a new seed when it doesn't match.

import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
import unicodedata
import wave
from pathlib import Path

import numpy as np
import torch
import torchaudio

HERE = Path(__file__).parent
SCRAPER = HERE.parent / "Reddit Stories" / "_scraper"
CACHE = HERE / "voice-cache"
RATE = 24000                  # Chatterbox's sample rate (Kokoro's too)
SENTENCE_GAP = 0.3            # these three match make-voiceover.mjs
PARAGRAPH_GAP = 0.55
LONGEST_CHUNK = 250           # characters; Chatterbox drifts on long inputs, so long sentences split at commas
TRIM_PAD = round(0.04 * RATE)
GOOD_MATCH = 0.6              # aligner score (0-1) below which a take is re-voiced
TAKES = 3


def my_voice():
    files = sorted((HERE / "my voice").glob("*.wav"))
    if not files:
        sys.exit('No recording in "my voice\\" yet (a .wav of 10-20 s of clear speech).')
    return files[0]


# name: (model, reference clip or None for Chatterbox's built-in voice, generate() settings)
PRESETS = {
    "natural": ("original", None, dict(exaggeration=0.5, cfg_weight=0.5)),
    "energetic": ("original", None, dict(exaggeration=0.85, cfg_weight=0.3)),
    "michael-energetic": ("original", lambda: HERE / "refs" / "michael.wav", dict(exaggeration=0.8, cfg_weight=0.3)),
    "turbo": ("turbo", lambda: HERE / "refs" / "michael.wav", {}),
    "kendal": ("original", my_voice, dict(exaggeration=0.7, cfg_weight=0.35)),
    "kendal-turbo": ("turbo", my_voice, {}),
}


# ---------- text (same splitting as make-voiceover.mjs) ----------

def paragraphs(text):
    return [p for p in (re.sub(r"\s+", " ", p).strip() for p in re.split(r"\r?\n\s*\r?\n", text)) if p]


def chunks(paragraph):
    sentences = [s.strip() for s in re.findall(r'.+?(?:\.\.\.|[.!?])+["”]?(?=\s|$)|.+$', paragraph) if s.strip()]
    out = []
    for s in sentences:
        if len(s) <= LONGEST_CHUNK:
            out.append(s)
            continue
        cur = ""
        for clause in re.split(r"(?<=[,;:])\s+", s):
            if cur and len(cur) + 1 + len(clause) > LONGEST_CHUNK:
                out.append(cur)
                cur = clause
            else:
                cur = f"{cur} {clause}" if cur else clause
        if cur:
            out.append(cur)
    return out


def script_words(sentence):
    """The words make-word-captions.mjs counts: space-separated, with at least one letter or digit."""
    return [w for w in sentence.split(" ") if re.search(r"[^\W_]", w)]


DIGITS = "ZERO ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT NINE".split()


def spelling(word):
    """A word as the aligner's alphabet (A-Z and ') spells it; stray digits are read one by one."""
    w = unicodedata.normalize("NFKD", word).upper().replace("’", "'").replace("‘", "'")
    w = "".join(DIGITS[int(c)] if c.isdigit() else c for c in w if c.isdigit() or "A" <= c <= "Z" or c == "'")
    return w.strip("'")


# ---------- word timing: forced alignment of the known text ----------

class Aligner:
    """wav2vec2 (torchaudio's WAV2VEC2_ASR_BASE_960H, English) lined up against the text that was voiced."""

    def __init__(self):
        bundle = torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H
        self.model = bundle.get_model().eval()
        self.rate = bundle.sample_rate
        self.ids = {c: i for i, c in enumerate(bundle.get_labels())}  # 0 is the blank, "|" the word break

    def __call__(self, clip, words):
        """clip: float32 mono at RATE. Returns ([start, end] seconds per word, match score 0-1)."""
        tokens, owner = [], []
        for i, w in enumerate(words):
            s = spelling(w)
            if not s:
                continue
            if tokens:
                tokens.append(self.ids["|"])
                owner.append(-1)
            for c in s:
                tokens.append(self.ids[c])
                owner.append(i)
        wav = torchaudio.functional.resample(torch.from_numpy(clip)[None], RATE, self.rate)
        with torch.inference_mode():
            emission = torch.log_softmax(self.model(wav)[0], dim=-1)
        frames = emission.shape[1]
        if not tokens or frames < 2 * len(tokens):
            return None, 0.0
        path, probs = torchaudio.functional.forced_align(emission, torch.tensor([tokens], dtype=torch.int32), blank=0)
        spans = torchaudio.functional.merge_tokens(path[0], probs[0].exp())
        if len(spans) != len(tokens):
            return None, 0.0
        sec = wav.shape[1] / frames / self.rate
        times = [None] * len(words)
        for span, i in zip(spans, owner):
            if i < 0:
                continue
            t0, t1 = span.start * sec, span.end * sec
            times[i] = [t0, t1] if times[i] is None else [times[i][0], t1]
        # A word with nothing to spell ("&") sits in the gap before the next one.
        for i in range(len(times)):
            if times[i] is None:
                prev = times[i - 1][1] if i and times[i - 1] else 0.0
                times[i] = [prev, prev]
        score = float(np.mean([s.score for s, i in zip(spans, owner) if i >= 0]))
        return times, score


# ---------- audio ----------

def trim_silence(x):
    loud = np.flatnonzero(np.abs(x) > 0.003)  # about -50 dB, like make-voiceover.mjs
    if not len(loud):
        return x[:0]
    return x[max(0, loud[0] - TRIM_PAD):min(len(x), loud[-1] + 1 + TRIM_PAD)]


def save_wav(path, x):
    pcm = (np.clip(x, -1, 1) * 32767).round().astype("<i2")
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(pcm.tobytes())


def load_wav(path):
    with wave.open(str(path), "rb") as f:
        return np.frombuffer(f.readframes(f.getnframes()), dtype="<i2").astype(np.float32) / 32767


class Voice:
    def __init__(self, preset):
        self.name = preset
        kind, ref, self.settings = PRESETS[preset]
        self.ref = ref() if ref else None
        self.kind = kind
        self.model = None
        ref_bytes = self.ref.read_bytes() if self.ref else b""
        self.fingerprint = hashlib.sha1(json.dumps([kind, self.settings]).encode() + ref_bytes).hexdigest()

    def load(self):
        if self.model is None:
            if self.kind == "turbo":
                from chatterbox.tts_turbo import ChatterboxTurboTTS as Model
            else:
                from chatterbox.tts import ChatterboxTTS as Model
            self.model = Model.from_pretrained(device="cpu")
            if self.ref:
                self.model.prepare_conditionals(str(self.ref), exaggeration=self.settings.get("exaggeration", 0.5))

    def say(self, text, seed):
        self.load()
        torch.manual_seed(seed)
        return trim_silence(self.model.generate(text, **self.settings)[0].cpu().numpy().astype(np.float32))


def sentence_take(voice, aligner, text):
    """One sentence: (audio, word times within it), from the cache or voiced now."""
    key = hashlib.sha1(f"{voice.fingerprint}|{text}".encode()).hexdigest()
    folder = CACHE / voice.name
    audio_file, times_file = folder / f"{key}.wav", folder / f"{key}.json"
    if audio_file.exists() and times_file.exists():
        return load_wav(audio_file), json.loads(times_file.read_text())["times"], False
    words = script_words(text)
    best = None
    for take in range(TAKES):
        audio = voice.say(text, int(key[:8], 16) + take)
        times, score = aligner(audio, words) if len(audio) else (None, 0.0)
        if best is None or score > best[2]:
            best = (audio, times, score)
        if score >= GOOD_MATCH:
            break
        print(f"    take {take + 1} matched its text poorly (score {score:.2f}): \"{text[:70]}\"", flush=True)
    audio, times, score = best
    if times is None:  # nothing lined up: spread the words over the clip by letters
        letters = [max(1, len(spelling(w))) for w in words]
        edges = np.concatenate([[0], np.cumsum(letters)]) / sum(letters) * len(audio) / RATE
        times = [[float(edges[i]), float(edges[i + 1])] for i in range(len(words))]
    folder.mkdir(parents=True, exist_ok=True)
    save_wav(audio_file, audio)
    times_file.write_text(json.dumps({"text": text, "score": round(score, 3), "times": times}))
    return load_wav(audio_file), times, True


# ---------- main ----------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--preset", default="energetic", choices=sorted(PRESETS))
    args = ap.parse_args()
    script = Path(args.script).resolve()
    voice = Voice(args.preset)
    aligner = Aligner()

    pieces = [chunks(p) for p in paragraphs(script.read_text(encoding="utf-8"))]
    total = sum(len(p) for p in pieces)
    parts = [np.zeros(round(0.2 * RATE), np.float32)]  # a moment of silence to start
    at = len(parts[0])
    words, done, voiced, started = [], 0, 0, time.time()
    for p, sentences in enumerate(pieces):
        for s, sentence in enumerate(sentences):
            audio, times, new = sentence_take(voice, aligner, sentence)
            for w, (t0, t1) in zip(script_words(sentence), times):
                words.append({"text": w, "start": round(at / RATE + t0, 3), "end": round(at / RATE + t1, 3)})
            last = s == len(sentences) - 1
            gap = np.zeros(round((1 if last and p == len(pieces) - 1 else PARAGRAPH_GAP if last else SENTENCE_GAP) * RATE), np.float32)
            parts += [audio, gap]
            at += len(audio) + len(gap)
            done += 1
            voiced += new
            if new and (voiced % 5 == 0 or done == total):
                mins = (time.time() - started) / 60
                print(f"  {done}/{total} sentences, {mins:.1f} min so far, ~{mins / voiced * (total - done):.0f} min to go", flush=True)

    out = script.parent / f"{script.stem} - voiceover ({voice.name}, speed 1).wav"
    save_wav(out, np.concatenate(parts))
    times_out = script.parent / f"{script.stem} - word times ({voice.name}).json"
    times_out.write_text(json.dumps(words, indent=1))
    secs = at / RATE
    print(f"\nVoiceover: {int(secs // 60)}:{round(secs % 60):02d} long, {len(words) / (secs / 60):.0f} words/min, "
          f"made in {(time.time() - started) / 60:.1f} min\nSaved: {out}\n       {times_out}\n")
    subprocess.run(["node", str(SCRAPER / "make-captions.mjs"), str(script), str(out)], check=False)


if __name__ == "__main__":
    main()
