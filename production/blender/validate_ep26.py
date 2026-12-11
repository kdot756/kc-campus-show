"""Require both timeline continuity and a complete geometric contact review."""
import json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
REPORT=HERE/'renders/EP26'
try:
    import check_ep26,contacts_ep26
    contacts_ep26.scan(1)
    report=json.loads((REPORT/'body-contacts.json').read_text())
    assert report['passed'],report
    check_ep26.audit()
    (REPORT/'validation-error.log').unlink(missing_ok=True)
except Exception:
    (REPORT/'validation-error.log').write_text(traceback.format_exc())
    raise
