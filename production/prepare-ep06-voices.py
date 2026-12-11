"""Prepare the six Adam takes from the Episode 6 voice sheet."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "Scripts" / "ep06_the_mandatory_hall_meeting_KC.md"
AUDIO = ROOT / "Audio" / "EP06"
TAKE_PATTERN = re.compile(r"^(L[0-9]{2}) (.*?)(?: \(VO\))?: (.+)$", re.M)
DIRECTIONS = {
    "L04": "[playful]",
    "L06": "[dismissive]",
    "L07": "[angry]",
    "L09": "[excited]",
    "L15": "[panicked]",
    "L17": "[stern]",
}


def main():
    sheet = SCRIPT.read_text(encoding="utf-8").split("## Voice sheet", 1)[1].split("\n## ", 1)[0]
    lines = TAKE_PATTERN.findall(sheet)
    if [line for line, _, _ in lines] != [f"L{n:02d}" for n in range(1, 20)]:
        raise ValueError("The voice sheet must contain L01 through L19 in order.")
    old = json.loads((AUDIO.parent / "EP05" / "sources.json").read_text(encoding="utf-8"))
    cast = [{key: value for key, value in actor.items() if key != "line_pitch"} for actor in old]
    cast.append(dict(who="Ghost Dave", file="adam/GhostDave.mp3", target_hz=259,
                     tempo=1.20, model="eleven_v3"))
    for actor in cast:
        takes = [(line, phrase) for line, who, phrase in lines if who == actor["who"]]
        actor["text"] = " ".join(phrase for _, phrase in takes)
        if actor["who"] == "Wayne":
            # These two Adam takes measured 245 and 255 Hz before pitch correction.
            actor["line_pitch"] = {"L11": 0.645, "L13": 0.650}
        if actor.get("model") == "eleven_v3":
            actor["prompt"] = " ".join(
                f"{DIRECTIONS[line]} {phrase}" if line in DIRECTIONS else phrase
                for line, phrase in takes
            )
    AUDIO.mkdir(parents=True, exist_ok=True)
    (AUDIO / "sources.json").write_text(json.dumps(cast, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
