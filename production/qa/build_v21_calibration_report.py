"""Assemble reproducible measurements, limitations and exact file inventory."""
import hashlib,json,statistics
from pathlib import Path
from collections import Counter
from v21_core import ROOT,thresholds,report

BASE=ROOT/'production/blender/renders/calibration'
def load(ep,name):return json.loads((BASE/ep/name).read_text(encoding='utf-8-sig'))
def summary(ep):
    look=load(ep,'look-measurements.json');idle=load(ep,'idle-measurements.json');inv=load(ep,'scene-inventory.json')
    samples=look['samples'];nonblack=[s for s in samples if 'BLACK' not in s['camera']]
    metrics={k:dict(min=min(s['metrics'][k] for s in nonblack),median=statistics.median(s['metrics'][k] for s in nonblack),max=max(s['metrics'][k] for s in nonblack)) for k in ('contrast','saturation','near_white','mean_luma')}
    caps=[r['cap_height_px'] for r in look['stakes']]
    return dict(samples=len(samples),black_samples=len(samples)-len(nonblack),look_nonblack=metrics,
                strict_look_issues=look['issues'],hook=look['hook'],stakes_cap_height_px=dict(min=min(caps),max=max(caps)) if caps else None,
                numeric_stakes_states=look['stakes_states'],ecu_count=look['ecu_count'],loop=look['loop'],
                idle_runs_by_kind=dict(Counter(r['kind'] for r in idle['runs'])),idle_runs=idle['runs'],
                lint=load(ep,'lint_script.json'),audio=load(ep,'audio_report.json'),
                dressing=dict(tagged_objects=sum(bool(x['qa_set']) for x in inv),tagged_prop_count=None,
                              reason='Historic scenes lack qa_set/qa_role metadata; no qualified dressing or extra count can be certified.'),
                story=load(ep,'story_report.json'),source=load(ep,'extraction.json'))

def main():
    episodes={ep:summary(ep) for ep in ('EP12','EP32')}
    # Emit machine-readable legacy diagnostic results as well as measurement dumps.
    for ep in episodes:
        for stem,name in [('look_report','look-measurements.json'),('idle_report','idle-measurements.json')]:
            raw=load(ep,name);issues=raw.pop('issues');raw.pop('passed',None);report(BASE/ep,stem,raw,issues)
        if not (BASE/ep/'dressing_report.json').exists():
            report(BASE/ep,'dressing_report',episodes[ep]['dressing'],['Missing historic set/extra/detail metadata'])
    findings=[
      'Installation and regression checks complete. Full reference calibration is PARTIAL, not PASS.',
      'EP12 packed scene opened with packed media. Rendered exactly 39 camera-midpoint PNGs at 1080x1920, and mixed packed audio to 48000-Hz WAV. EP32 uses 26 decoded existing MP4 samples and read-only saved animation metadata. No EP32/EP33 rendering, episode deliverable edits or new episode creation.',
      'Camera names cannot reset the hold clock. EP12 first camera spans 66 frames but moves 6.556 m. EP32 repeats the same framing over 176 frames, with only 0.100 m drift. 60-frame static-hook gate separates them.',
      'Contrast contradiction: EP12 nonblack RMS minimum 0.137657 and median 0.197379; EP32 minimum 0.204492 and median 0.252116. A minimum-RMS threshold that passes EP12 cannot fail EP32. The mandated full-frame RMS measure does not agree with the subjective flat-lighting criticism. Keep .15 and report the failure; do not invert the metric.',
      'Color: keep mean saturation >=.22 and near-white share <=.45. EP12 maximum near-white .344076 vs EP32 .601902 already separates overexposure. EP12 saturation minimum .124581 also fails the proposed saturation default. Its black button sample is zero luma/contrast/saturation, so an all-camera PASS cannot be obtained with positive minima.',
      'Stakes: EP32 cap height 32.15 px fails 86 px. EP12 has no STAKES_LABEL object or numeric stakes states. There is no EP12 positive label-size reference; lowering a threshold cannot create the missing label.',
      'Hook animation: EP12 effect motion totals 61.736 degrees but only one distinct keyed pose is present inside frames 1-90. EP32 MrsClaus rig motion totals 185.394 degrees and 15 distinct keyed poses. Retain >=10 degrees and >=3 poses. These transform measurements alone cannot certify convincing action choreography.',
      'LRA calibration: EP12 raw packed mix 1.30 LU vs EP32 encoded master .80 LU. Choose 1.05 LU (midpoint), replacing default 3 LU. EP12 raw mix is -17.38 LUFS / -5.20 dBTP, while EP32 is -14.06 LUFS / -1.49 dBTP. The raw packed mix has not undergone the release mastering stage, so do not relax the fixed -14 LUFS delivery target to make it pass.',
      'Music ducking/hush cannot be measured independently from a mixed music+effects bed and speech. Neither historic timeline supplies isolated unducked/ducked music stems or a reveal-hush interval. Source code shows EP12 duck factor .57 (4.88 dB), below 6 dB; that is source-code evidence, not per-line measurement from the packed mix. Keep 6 dB and 0.3-0.6 s hush; missing evidence FAILs.',
      'Impact peaks use final-mix EBU momentary peaks and K-weighted loudness of the exact preceding one-second segment. EP12 desk_slam +0.443 LU, dome_slam +0.525 LU, receiver_hit -1.988 LU all fail +3 LU. EP32 has no explicitly classified impact beats in its timeline. No defensible two-reference impact threshold can be fitted. Keep +3 LU.',
      'Arms-out remains >45 degrees both arms, difference <15 degrees, facing <=20 degrees, for >12 frames while visibly speaking. Idle remains >30 frames below 0.5 degrees / 2 mm. Historical failures are listed, not erased through episode-specific exceptions.',
      'Lint is editorial: gang <=2, Urkel <=1, no banned filler/readout, header error <=10%. EP12 has 258 words / 74.633 s / gang 4 / Urkel 1; EP32 has 186 words / 52.533 s / gang 6 / Urkel 2, while its header claims 296 words / 72 s. Both predate the new lint rules and fail strict diagnostics.',
      'Set dressing and story_gate are newly required evidence. Historical scenes have no qualified set tags and historical reports have no story_gate. They cannot serve as automatic PASS references for these fields. Future gates validate metadata/geometry and author-attested story evidence; Kendal still reviews narrative truth and outfit/art quality.',
      'Regression validation: eight Python unit tests pass. Blender fixtures verify 12/13-frame arms boundaries, explicit exception windows, small/large cap projection, missing/complete interior dressing, and missing common-room extras. PowerShell syntax and locked-episode/cross-episode path refusal are checked. A complete future production run is deliberately not performed because no new episode was requested.',
      'Known automation limits: outfit palette/ID counts do not replace visual wardrobe review; shadow/key/fill artistic quality is assessed through measured look plus human review; the story schema cannot prove the authored resolution is satisfying. Existing shot/clipping behavior is preserved.'
    ]
    data=dict(status='partial calibration; future gates installed',thresholds=thresholds(),episodes=episodes,findings=findings)
    out=ROOT/'production/qa/v21-calibration-report.json';out.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    lines=['KC Campus Show v2.1 checks — 2026-12-10','',*findings,'','MEASUREMENTS (nonblack look ranges explicitly exclude EP12 black button only for descriptive statistics; the strict gate includes it):',json.dumps(episodes,indent=2)]
    (ROOT/'production/qa/v21-calibration-report.txt').write_text('\n\n'.join(lines)+'\n',encoding='utf-8')
    sources=['CODEX_HANDOFF.md','production/complete-epNN.ps1','production/episode-qa.example.json']
    sources+=['production/qa/'+n for n in ('v21_core.py','lint_script.py','lint_script_v2.py','check_audio.py','check_story.py','test_v21.py','v21_thresholds.json','v21-contract.example.json','V21-USAGE.txt','build_v21_calibration_report.py','v21-calibration-report.json','v21-calibration-report.txt')]
    sources+=['production/blender/'+n for n in ('check_look.py','check_look_v2.py','check_idle.py','check_idle_v2.py','check_dressing.py','check_shots_future.py','qa_v21.py','calibrate_v21.py','test_v21_blender.py','run_v21_fixture_tests.py')]
    generated=[str(p.relative_to(ROOT)).replace('\\','/') for p in BASE.rglob('*') if p.is_file()]
    caches=[]
    for name in sources:
        source=ROOT/name
        if source.suffix=='.py':caches.extend(str(p.relative_to(ROOT)).replace('\\','/') for p in (source.parent/'__pycache__').glob(source.stem+'.*.pyc'))
    manifest=dict(source_and_report_files=sources,generated_calibration_files=sorted(generated),generated_bytecode_caches=sorted(set(caches)))
    manifest['manifest_file']='production/qa/v21-files-changed.json'
    (ROOT/manifest['manifest_file']).write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print('Wrote calibration report and exact changed/generated file manifest.')

if __name__=='__main__':main()
