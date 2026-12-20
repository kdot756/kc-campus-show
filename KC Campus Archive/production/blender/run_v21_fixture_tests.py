"""Fresh result/error sentinel for the Store Blender launch wrapper."""
import runpy,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
out=HERE/'renders/calibration/fixture-tests.txt'
out.unlink(missing_ok=True)
try:runpy.run_path(str(HERE/'test_v21_blender.py'),run_name='__main__')
except Exception:
    out.write_text(traceback.format_exc()+'\nFAIL\n',encoding='utf-8');raise
