"""Unpitched raw cuts for the caption aligner's fallback (captions-epNN.py reads Audio/EPNN/raw-cut/<line file without _VO>).
Each is the line's own ElevenLabs take, trimmed like voice-lines-ep37-38.py, mono at the aligner's rate.
  py production/rawcut-ep37-38.py EP37"""
import json, runpy, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
ROOT = Path(__file__).resolve().parents[1]
AUD = ROOT / 'Audio' / sys.argv[1]
RATE = runpy.run_path(str(ROOT / 'kit/voice-lab/voice-script.py'))['RATE']
out = AUD / 'raw-cut'; out.mkdir(exist_ok=True)
for lid, r in json.loads((AUD / 'voice-report.json').read_text(encoding='utf-8'))['lines'].items():
    dst = out / r['file'].replace('_VO', '')
    tmp = out / ('_' + lid + '.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(AUD / 'adam' / f'{lid}.mp3'), '-ac', '1', '-ar', str(RATE), str(tmp)], check=True)
    sr, x = wavfile.read(tmp); tmp.unlink(); x = x.astype(np.float64) / 32768
    loud = np.flatnonzero(np.abs(x) > .003); pad = round(.04 * RATE)
    x = x[max(0, loud[0] - pad):min(len(x), loud[-1] + 1 + pad)]
    wavfile.write(dst, RATE, (x * 32767).astype(np.int16))
print(sys.argv[1], 'raw cuts at', RATE, 'Hz:', len(list(out.glob('L*.wav'))))
