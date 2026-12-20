"""Run another Blender script and keep any traceback, including import errors.

  blender -b [file.blend] -P run_logged.py -- <script.py> <log path> [script args...]
"""
import runpy
import sys
import traceback
from pathlib import Path

args = sys.argv[sys.argv.index("--")+1:]
script, log = Path(args[0]), Path(args[1])
sys.argv = [str(script), "--", *args[2:]]
try:
    runpy.run_path(str(script), run_name="__main__")
    log.write_text("OK\n", encoding="utf-8")
except SystemExit:
    log.write_text("OK (exit)\n", encoding="utf-8")
except Exception:
    log.write_text(traceback.format_exc(), encoding="utf-8")
    raise
