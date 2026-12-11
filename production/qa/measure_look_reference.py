"""Read-only v2.1 reference measurements. Never substitutes stills for MP4 approval.

Defaults from Creative Standard section 3.6: contrast .15, saturation .22,
near-white share .45. No calibrated overrides: the approved EP12 MP4 is missing.
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
FFMPEG = 'ffmpeg'


def metrics(rgb):
    rgb = np.asarray(rgb, dtype=np.float64) / 255
    luma = rgb @ np.array([.2126, .7152, .0722])
    high, low = rgb.max(axis=-1), rgb.min(axis=-1)
    saturation = np.divide(high-low, high, out=np.zeros_like(high), where=high > 0)
    values = dict(mean_luma=float(luma.mean()), contrast=float(luma.std()),
                  saturation=float(saturation.mean()), near_white=float((luma > .85).mean()))
    values['default_pass'] = values['contrast'] >= .15 and values['saturation'] >= .22 and values['near_white'] <= .45
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('episode')
    args = parser.parse_args()
    ep = args.episode.upper()
    folder = ROOT/'Videos'/ep
    masters = sorted(folder.glob('KC-Campus-Show-*.mp4'))
    samples = []
    if len(masters) == 1:
        plan = json.loads((ROOT/'Audio'/ep/'timeline.json').read_text(encoding='utf-8'))
        for row in plan['lines']:
            time = (row['start']+row['end'])/2
            raw = subprocess.run([FFMPEG, '-v', 'error', '-ss', str(time), '-i', str(masters[0]),
                                  '-frames:v', '1', '-vf', 'scale=270:480', '-f', 'rawvideo',
                                  '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
            rgb = np.frombuffer(raw, dtype=np.uint8).reshape(480,270,3)
            samples.append(dict(line=row['id'], time=time, **metrics(rgb)))
        source = str(masters[0].relative_to(ROOT))
        scope = 'Encoded MP4, dialogue midpoints. Shot-level calibration still requires shot metadata.'
    else:
        for path in sorted((folder/'check').glob('shot-*.png')):
            rgb = Image.open(path).convert('RGB').resize((270,480))
            samples.append(dict(image=str(path.relative_to(ROOT)), **metrics(rgb)))
        source = 'Archived stills only; approved MP4 unavailable'
        scope = 'Diagnostic only. Cannot validate audio, hook duration, motion or encoded stakes size.'
    report = dict(episode=ep, source=source, scope=scope, samples=samples,
                  calibration_complete=False,
                  reason='EP12 approved master must be supplied before thresholds can be calibrated.')
    if samples:
        report['medians'] = {key: float(np.median([s[key] for s in samples]))
                             for key in ('mean_luma','contrast','saturation','near_white')}
        report['samples_failing_defaults'] = sum(not s['default_pass'] for s in samples)
    out = ROOT/'production/qa/calibration'/f'{ep}-look-measurements.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in report.items() if key != 'samples'}, indent=2))


if __name__ == '__main__':
    main()
