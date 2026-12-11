import bpy, json
from pathlib import Path
Path(r"C:/Users/kenda/OpenBot/Agents/agent-8e61d64d-c679-4503-af88-0b866414f4fd/work/ep20/shots.json").write_text(bpy.context.scene["shots"], encoding="utf-8")
