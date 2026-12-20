"""Makes the raw Adam takes for one episode with the ElevenLabs API (one mp3 per character, everything that
character says in one take, so the delivery stays consistent). cut-lines.py then cuts/pitches them into L##.wav.

  py tts-elevenlabs.py "../Audio/EP04/sources.json"

Needs the user environment variable ELEVENLABS_API_KEY (Kendal's ElevenLabs Creator account: elevenlabs.io ->
profile -> API keys). sources.json is the same file cut-lines.py reads; each entry needs "who", "text", "file"
(output mp3, relative to the sources.json folder) and optionally "model" ("eleven_v3" lets you put [excited] /
[playful] tags in the text, used for Mir). Existing mp3s are skipped, so delete one to regenerate it.
Written by Claude on 2026-11-14 for the Codex handoff; not yet run (no key was set on that day)."""
import json, os, sys, urllib.request
from pathlib import Path

ADAM = "pNInz6obpgDQGcFmaJgB"          # every character is Adam; pitch/tempo differences are added in cut-lines.py
key = os.environ.get("ELEVENLABS_API_KEY")
if not key:
    sys.exit("ELEVENLABS_API_KEY is not set (ask Kendal to add it as a user environment variable)")
src_path = Path(sys.argv[1]).resolve()
for s in json.loads(src_path.read_text(encoding="utf-8")):
    out = src_path.parent / s["file"]
    if out.exists():
        print("skip (exists)", out.name); continue
    out.parent.mkdir(parents=True, exist_ok=True)
    body = {"text": s["text"], "model_id": s.get("model", "eleven_multilingual_v2"),
            "voice_settings": {"stability": 0.4, "similarity_boost": 0.75, "style": 0.35, "use_speaker_boost": True}}
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{ADAM}?output_format=mp3_44100_128",
                                 data=json.dumps(body).encode(), method="POST",
                                 headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    with urllib.request.urlopen(req, timeout=180) as r:
        out.write_bytes(r.read())
    print("wrote", out.name, len(s["text"]), "chars")
