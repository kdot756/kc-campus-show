"""EP36 Michael re-take (2026-12-13): rebuild captions after the lock retime WITHOUT the torch aligner (not installed).
Unchanged lines reuse their earlier alignment (word-times.json from captions-ep36.py, shifted to the line's new start);
the re-taken Michael lines use the word timings ElevenLabs returned with each take (adam/new/processed.json).
The grouping/clamping below is the same as captions-ep36.py. Usage: python captions-ep34-retime.py OLD_TIMELINE OLD_WORD_TIMES"""
import json, math, re, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]; AUD = ROOT / 'Audio/EP36'
old_plan = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8')); old_words = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8'))
new = json.loads((AUD / 'adam/new/processed.json').read_text(encoding='utf-8'))  # Michael re-takes 2026-12-13
plan = json.loads((AUD / 'timeline.json').read_text(encoding='utf-8'))
old_start = {r['id']: (r['f0'] - 1) / 30 for r in old_plan['lines']}
script_words = lambda text: re.findall(r"[A-Za-z0-9][A-Za-z0-9'’.\-]*[A-Za-z0-9!?.,…—]*|[A-Za-z0-9]", text)
groups = []; words = []
for row in plan['lines']:
    lid = row['id']
    if lid in new:
        tokens = [w for w, a, b in new[lid]['words']]; times = [(a, b) for w, a, b in new[lid]['words']]
    else:
        ws = [w for w in old_words if w['line'] == lid]
        tokens = [w['text'] for w in ws]; times = [(w['start'] - old_start[lid], w['end'] - old_start[lid]) for w in ws]
    frames = row['f1'] - row['f0']
    slices = np.array_split(np.arange(len(tokens)), max(1, math.ceil(len(tokens) / 3)))
    if frames < 14 * len(slices):  # short line: fewer, longer groups (same 14-frame minimum as captions-ep36.py)
        slices = np.array_split(np.arange(len(tokens)), max(1, frames // 14))
    bounds = [0]
    for i, slot in enumerate(slices[1:], 1):
        bounds.append(max(bounds[-1] + 14, min(round(times[slot[0]][0] * 30), frames - 14 * (len(slices) - i))))
    bounds.append(frames)
    for i, slot in enumerate(slices):
        first, last = row['f0'] + bounds[i], row['f0'] + bounds[i + 1]
        if last - first < 14: raise ValueError(f'Caption group too short in {lid}')
        entries = []
        for index in slot:
            f = max(first, min(row['f0'] + round(times[index][0] * 30), last - 1))
            entries.append((f, tokens[index]))
            words.append(dict(text=tokens[index], start=(f - 1) / 30, end=min((last - 1) / 30, row['start'] + times[index][1]), line=lid))
        entries[0] = (first, entries[0][1])
        groups.append((first, last, entries))


def stamp(frame):
    ms = round((frame - 1) * 1000 / 30)
    return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'


tsv = []; srt = []
for i, (first, last, entries) in enumerate(groups, 1):
    tsv.append(f'G\t{(first - 1) / 30:.5f}\t{(last - 1) / 30:.5f}')
    tsv.extend(f'W\t{(f - 1) / 30:.5f}\t{w}' for f, w in entries)
    srt.append(f'{i}\n{stamp(first)} --> {stamp(last)}\n' + ' '.join(w for f, w in entries))
(AUD / 'captions.srt').write_text('\n\n'.join(srt) + '\n', encoding='utf-8')
(AUD / 'captions-timings.tsv').write_text('\n'.join(tsv) + '\n', encoding='utf-8')
(AUD / 'word-times.json').write_text(json.dumps(words, indent=2), encoding='utf-8')
print(len(groups), 'groups, minimum', min(b - a for a, b, _ in groups) / 30, 'seconds;', len(words), 'words')
