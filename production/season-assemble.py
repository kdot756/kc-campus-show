"""Assemble a season recap: new Blender intro (Grok's intro audio kept) + new transition cards + the episodes untouched.

Episodes come from the original Shorts in Compilations/Season N/source (frame-identical to the episodes in Grok's
Season Recaps/KC_Campus_Show_SeasonN_Episodes.mp4, measured 2026-12-19); nothing in them is changed.
Usage: py production/season-assemble.py 1 [2 3]   frames dir via KCFRAMES (default C:/Users/Public/kcintro/out<N>)
Output: Compilations/Season N/KC_Campus_Show_SeasonN_Episodes_v2.mp4 (1080x1920, 30 fps, -14 LUFS).
"""
import json, os, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; COMP = ROOT.parent / 'Compilations'
V = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', '30']
A = ['-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2']


def run(cmd): subprocess.run(['ffmpeg', '-v', 'error', '-y'] + cmd, check=True)


def intro(s, work):
    fr = Path(os.environ.get('KCFRAMES', f'C:/Users/Public/kcintro/out{s}'))
    tl = json.loads((ROOT / f'Audio/INTRO_S{s}/timeline.json').read_text())
    n = len(list(fr.glob('f*.jpg'))); assert n >= tl['end'] - 1, (n, tl['end'])
    lo = COMP / f'Season {s}/cards/logo_overlay'; k = len(list(lo.glob('o*.png'))); start = (n - k) / 30
    out = work / 'intro.mp4'
    run(['-framerate', '30', '-start_number', '1', '-i', str(fr / 'f%04d.jpg'), '-framerate', '30', '-i', str(lo / 'o%03d.png'),
         '-i', str(ROOT / f'Audio/INTRO_S{s}/INTRO_S{s}-grok.wav'),
         '-filter_complex', f"[1:v]setpts=PTS+{start}/TB[o];[0:v][o]overlay=eof_action=pass:format=auto,format=yuv420p[v];[2:a]apad,atrim=0:{n / 30}[a]",
         '-map', '[v]', '-map', '[a]', '-frames:v', str(n)] + V + A + [str(out)])
    return out


def main(s):
    work = COMP / f'Season {s}/build'; work.mkdir(parents=True, exist_ok=True)
    parts = [intro(s, work)]
    eps = sorted((COMP / f'Season {s}/source').glob('*.mp4')); cards = COMP / f'Season {s}/cards'
    for i, ep in enumerate(eps, 1): parts += [cards / f'card_{i:02d}.mp4', ep]
    ins, fc = [], ''
    for j, p in enumerate(parts):
        ins += ['-i', str(p)]
        fc += (f'[{j}:v]scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30,format=yuv420p[v{j}];'
               f'[{j}:a]aformat=sample_rates=48000:channel_layouts=stereo,aresample=async=1[a{j}];')
    fc += ''.join(f'[v{j}][a{j}]' for j in range(len(parts))) + f'concat=n={len(parts)}:v=1:a=1[v][a]'
    raw = work / 'raw.mp4'
    run(ins + ['-filter_complex', fc, '-map', '[v]', '-map', '[a]'] + V + A + [str(raw)])
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(raw), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    final = COMP / f'Season {s}/KC_Campus_Show_Season{s}_Episodes_v2.mp4'
    run(['-i', str(raw), '-c:v', 'copy', '-af', ln] + A + ['-movflags', '+faststart', str(final)])
    print('DONE', final, 'parts', len(parts))


if __name__ == '__main__':
    for a in sys.argv[1:] or ['1', '2', '3']: main(int(a))
