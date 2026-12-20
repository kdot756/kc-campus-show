"""EP20: write sources.json (EP19 voice settings) and download the ElevenLabs Adam takes with receipts."""
import hashlib, json, subprocess, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
FFPROBE = "C:/Users/kenda/AppData/Local/Programs/Stremio/ffprobe.exe"
FLOW = "Jo3D0yDYbPBx4clMASjV"
U = "https://elevenlabsusercontent.com/database/workspace/c40ee2175e0d401382e16fc5f6c61d51/content_generation/"
TAKES = {
    "KC": ("eleven_multilingual_v2", "GrvkIcGDtDkLm2eCWgB6", "nbsGIYsJvV9b3bE5rhDW", "GrvkIcGDtDkLm2eCWgB6/nbsGIYsJvV9b3bE5rhDW/content.mp3?Expires=1795683600&KeyName=assets-cdn-key-1&Signature=dXTMy32-00i9t3CehJ-kSIfpmd0="),
    "Mir": ("eleven_v3", "4zaq10147JlLYTxXjwEy", "JcgapWI9fCNw7F624mBG", "4zaq10147JlLYTxXjwEy/JcgapWI9fCNw7F624mBG/content.mp3?Expires=1795683600&KeyName=assets-cdn-key-1&Signature=6VLW8SIaAP-kIfd1w8YDi92TSkE="),
    "Michael": ("eleven_v3", "M1MfmAw9NnBXQMpngGTk", "9axpXUwgp061ogGAMCf2", "M1MfmAw9NnBXQMpngGTk/9axpXUwgp061ogGAMCf2/content.mp3?Expires=1795683600&KeyName=assets-cdn-key-1&Signature=RdjPwW_7JCtNxYujkTQ3OgUFxKo="),
    "Wayne": ("eleven_multilingual_v2", "WA53JXsFwjHDCvXKTqR4", "Fcu3hFfFnZ2CAmsjbVf7", "WA53JXsFwjHDCvXKTqR4/Fcu3hFfFnZ2CAmsjbVf7/content.mp3?Expires=1795683600&KeyName=assets-cdn-key-1&Signature=1S4cOs5WmjJCCqWy_Kx9bDgJ6Bk="),
    "Terry": ("eleven_multilingual_v2", "J4BeXofLsajkbd2T5vIB", "eMxDhBZrBV1t2TEBehw0", "J4BeXofLsajkbd2T5vIB/eMxDhBZrBV1t2TEBehw0/content.mp3?Expires=1795683600&KeyName=assets-cdn-key-1&Signature=RovMyOSNd138ZSQp3cpl_Op9eV8="),
    "Nia": ("eleven_v3", "I906EtR5i7ygoPgyQOKl", "G8aaTnHpyhGmHehxy0uq", "I906EtR5i7ygoPgyQOKl/G8aaTnHpyhGmHehxy0uq/content.mp3?Expires=1795683600&KeyName=assets-cdn-key-1&Signature=hqSzQacG6F1lKpKmW4FsLKOvuG0="),
    "Mr. M": ("eleven_multilingual_v2", "cJqakBRfgvO0KBQA4emq", "Q03mcumPivb4Dkmzy7Xt", "cJqakBRfgvO0KBQA4emq/Q03mcumPivb4Dkmzy7Xt/content.mp3?Expires=1795683600&KeyName=assets-cdn-key-1&Signature=KoSRJax9JfpiG6VQM26keqcQM90="),
    "Dean Vance": ("eleven_v3", "BJYJNE9M2Kfmv4E5TnkF", "jJODGv3TZpFdEyysMB8x", "BJYJNE9M2Kfmv4E5TnkF/jJODGv3TZpFdEyysMB8x/content.mp3?Expires=1795683600&KeyName=assets-cdn-key-1&Signature=vs53x5uvgHNrYGvCAQb0JO0Vpdk="),
}
# Kendal: "keep the voices the same as last video" -> EP19 settings; Nia uses EP13 Maya's (new girls);
# Mr. M from EP14/EP15, Dean Vance from EP13.
SETTINGS = {
    "KC": dict(pitch=1.45, tempo=1.3255),
    "Mir": dict(target_hz=236, maximum_pitch=1.87, tempo=1.25),
    "Michael": dict(target_hz=205, maximum_pitch=1.82, tempo=1.28),
    "Wayne": dict(target_hz=158, minimum_pitch=.85, tempo=1.36),
    "Terry": dict(target_hz=216, maximum_pitch=1.85, tempo=1.25),
    "Nia": dict(target_hz=270, maximum_pitch=2.0, tempo=1.19),
    "Mr. M": dict(target_hz=186, maximum_pitch=1.72, tempo=1.2),
    "Dean Vance": dict(pitch=.78, tempo=1.15),
}
TEXT = {
    "KC": "Never stab your boy in the back over a girl. Especially when Mir brings a homemade lie detector outside. Bro, just take the L and apologize later. You crossed the line. It feeds on cap! Business one-oh-one—liquidate the lie, Wayne!",
    "Mir": "Give that back, bro! That's a polygraph truth-wave emitter built from a smoke detector, an old D.S. battery, copper wire, and Reynolds Wrap—not mind control! Step back, Erkle! That thing is heading straight for the patio! Yo Wayne, where's my plate of loaded nachos?! I literally just set them down!",
    "Michael": "Stop calling me Erkle, bro! My name is Michael! And you built a monster out of kitchen foil—trash engineer!",
    "Wayne": "First off, my name is Wayne, gang! Second—wild coincidence, I was just telling Nia how loyal you are, gang! I.D.K. gang. Look, Nia, he's got five girls texting him right now—dude doesn't even care about school, gang! Nah gang, she's just trying to make me jealous! Watch—Mir's mind-control chip will make her come right back, gang! Nia is still going, gang! She's definitely in love with me, gang! I've seen this before, gang! Back in nineteen eighty-six, Sub-Level Lab Four built a lie-detector prototype that grew twenty feet tall until somebody pinned it with cold hard facts—yo, watch out, Terry! Okay, fine, gang! Nia doesn't want me, she never texted me, Terry only talks about you all week, and I drank her iced coffee! Gang, my name is Wayne… and yeah, we good, bro. I.D.K. gang. Hey, check out this girl from chem class—she definitely wants me. She's going, gang.",
    "Terry": "Is this really how you feel, Wallie? Man, I thought we were boys, Wilt. Trying to sabotage my date behind my back like that is wild. Ion really care about the cap, Nia—you already know I've been in the lab all week finishing my astrophysics model. Preciate you clearing the air, Wesley. Honestly, ion really care anymore—we good, bro.",
    "Nia": "Wayne, is that my iced macchiato off the patio table? And I have literally never spoken a word to you in my life. Come on, Terry, let's check in inside first. Bye, Wayne.",
    "Mr. M": "Afternoon, boys. Now see, what do y'all have go—never mind, I don't even want to know. Back when I did my bid upstate, folks lied in the yard all day and never turned the grass red. Clean it up before Vance sees.",
    "Dean Vance": "Why is there red confetti and a smoking smoke detector on my quad?! You're fired! You're all FIRED!",
}
sources, receipts = [], []
for who, (model, session, gen, tail) in TAKES.items():
    slug = who.replace(". ", "").replace(" ", "")
    dst = HERE / "adam" / f"{slug}.mp3"
    if not dst.exists():
        with urllib.request.urlopen(U + tail) as r:
            dst.write_bytes(r.read())
    seconds = float(subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(dst)],
                                   capture_output=True, text=True, check=True).stdout)
    sources.append(dict(who=who, file=f"adam/{slug}.mp3", model=model, text=TEXT[who], **SETTINGS[who]))
    receipts.append(dict(who=who, file=f"adam/{slug}.mp3", model=model, voice_id="pNInz6obpgDQGcFmaJgB", flow_id=FLOW,
                         session_id=session, generation_id=gen, seconds=seconds,
                         sha256=hashlib.sha256(dst.read_bytes()).hexdigest(), provider="ElevenLabs"))
    print(who, round(seconds, 2))
(HERE / "sources.json").write_text(json.dumps(sources, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
(HERE / "voices.json").write_text(json.dumps(receipts, indent=2) + "\n", encoding="utf-8")
