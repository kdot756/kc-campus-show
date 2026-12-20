"""Download the EP19 ElevenLabs Adam takes and write voices.json receipts."""
import hashlib
import json
import subprocess
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
FFPROBE = "C:/Users/kenda/AppData/Local/Programs/Stremio/ffprobe.exe"
FLOW = "Jo3D0yDYbPBx4clMASjV"
TAKES = [
    ("KC", "eleven_multilingual_v2", "eMKwZnXPplp2zjgilRFY", "lA3HfN1bP6U4LRvPYOjE",
     "https://elevenlabsusercontent.com/database/workspace/c40ee2175e0d401382e16fc5f6c61d51/content_generation/eMKwZnXPplp2zjgilRFY/lA3HfN1bP6U4LRvPYOjE/content.mp3?Expires=1795665600&KeyName=assets-cdn-key-1&Signature=9tBAIeAq-_IPxY4yA3f_57nIIPI="),
    ("Mir", "eleven_v3", "WN7qQlKWFPHcq3vRChqE", "0sCvhpbxHRYgZyimXCau",
     "https://elevenlabsusercontent.com/database/workspace/c40ee2175e0d401382e16fc5f6c61d51/content_generation/WN7qQlKWFPHcq3vRChqE/0sCvhpbxHRYgZyimXCau/content.mp3?Expires=1795665600&KeyName=assets-cdn-key-1&Signature=J5EJmTyB4Qf65cir0G_rV_82agc="),
    ("Michael", "eleven_v3", "I50S8OPa27vqffMrYjwP", "eUWYiGdAdia0PxJM900W",
     "https://elevenlabsusercontent.com/database/workspace/c40ee2175e0d401382e16fc5f6c61d51/content_generation/I50S8OPa27vqffMrYjwP/eUWYiGdAdia0PxJM900W/content.mp3?Expires=1795665600&KeyName=assets-cdn-key-1&Signature=igihH0xzgyb7kKpErbDd_i6VCow="),
    ("Wayne", "eleven_multilingual_v2", "Ua9RpgaxHYKFfdQfOzLx", "Vy8PZoYvxtranqZpwEQp",
     "https://elevenlabsusercontent.com/database/workspace/c40ee2175e0d401382e16fc5f6c61d51/content_generation/Ua9RpgaxHYKFfdQfOzLx/Vy8PZoYvxtranqZpwEQp/content.mp3?Expires=1795665600&KeyName=assets-cdn-key-1&Signature=IJzFf9GkmDDamOauRnTl3JZrifM="),
    ("Terry", "eleven_multilingual_v2", "4nfcN6aAPWNWdQSQU9G1", "C4oZovvBWry0iZsf4Sbu",
     "https://elevenlabsusercontent.com/database/workspace/c40ee2175e0d401382e16fc5f6c61d51/content_generation/4nfcN6aAPWNWdQSQU9G1/C4oZovvBWry0iZsf4Sbu/content.mp3?Expires=1795665600&KeyName=assets-cdn-key-1&Signature=VGZCbOycOSanFwSTnl_SEl0Gtl4="),
]
receipts = []
for who, model, session, gen, url in TAKES:
    dst = HERE / "adam" / f"{who}.mp3"
    if not dst.exists():
        with urllib.request.urlopen(url) as r:
            dst.write_bytes(r.read())
    seconds = float(subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(dst)],
                                   capture_output=True, text=True, check=True).stdout)
    receipts.append(dict(who=who, file=f"adam/{who}.mp3", model=model, voice_id="pNInz6obpgDQGcFmaJgB",
                         flow_id=FLOW, session_id=session, generation_id=gen, seconds=seconds,
                         sha256=hashlib.sha256(dst.read_bytes()).hexdigest(), provider="ElevenLabs"))
    print(who, round(seconds, 2))
(HERE / "voices.json").write_text(json.dumps(receipts, indent=2) + "\n", encoding="utf-8")
