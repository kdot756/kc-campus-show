"""Regression fixtures for failure detection, missing evidence, and thresholds."""
import json,tempfile,unittest,subprocess
from pathlib import Path
from unittest.mock import patch
import numpy as np
import soundfile as sf
import lint_script,check_story,check_audio
from v21_core import image_metrics,color_issues,bad_runs
from v21_core import ROOT

class Gates(unittest.TestCase):
    def test_supervisor_refuses_locked_and_cross_episode_paths(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'config.json'
            for cfg,expected in [({'episode':'EP12'},'future episodes'),({'episode':'EP32'},'future episodes'),({'episode':'EP33'},'future episodes'),({'episode':'EP99','script':'Scripts/ep12_script.md'},'another episode')]:
                path.write_text(json.dumps(cfg))
                result=subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(ROOT/'production/complete-epNN.ps1'),'-Config',str(path)],capture_output=True,text=True)
                self.assertNotEqual(result.returncode,0);self.assertIn(expected,result.stderr)
    def test_flat_and_saturated_images(self):
        self.assertIn('contrast below threshold',color_issues(image_metrics(np.ones((10,10,3)))))
        rgb=np.zeros((10,10,3));rgb[:5,:]=(.8,.2,.1);rgb[5:,:]=(.1,.5,.9)
        self.assertGreater(image_metrics(rgb)['saturation'],.22)
    def test_run_boundaries(self):
        self.assertEqual(bad_runs([(i,True) for i in range(1,13)],12),[])
        self.assertEqual(bad_runs([(i,True) for i in range(1,14)],12),[(1,13)])
        self.assertEqual(bad_runs([(1,True),(3,True)],1),[])
    def lint(self,body,header_words=None,seconds=10):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'ep99_test.md';p=Path(d)/'timeline.json'
            text='\n'.join(f'{lid} KC: {s}' for lid,s in body)
            count=sum(len(s.split()) for _,s in body)
            f.write_text(f'Word count: {count if header_words is None else header_words}\nRuntime seconds: {seconds}\n## Voice sheet\n{text}\n')
            p.write_text(json.dumps(dict(fps=30,end=301,lines=[dict(id=lid,text=s) for lid,s in body])))
            return lint_script.audit(f,p)
    def test_good_header(self):
        self.assertEqual(self.lint([('L01','A snowstorm ate the dorm.')])[1],[])
    def test_bad_headers_and_filler(self):
        _,issues=self.lint([('L01','A snowstorm ate the dorm.'),('L02',"Yo Wayne, where's my coat? Gang gang gang. Urkel Urkel.")],header_words=999,seconds=30)
        for term in ('filler','gang','Urkel','word count','runtime'):
            self.assertTrue(any(term in x for x in issues),issues)
    def test_table_formats(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'script.md'
            for text in ('| L01 | Room | KC | A snowstorm ate the dorm. | panic | jump |',
                         '| Time | ID | Set | Speaker | Line (Captions) | Action |\n| 00:00 | **L01** | Room | KC | A snowstorm ate the dorm. | jump |',
                         'L01\nRoom\nKC\nA snowstorm ate the dorm.\npanic\njump'):
                p.write_text(text);self.assertEqual(lint_script.parse(p),[('L01','A snowstorm ate the dorm.')])
    def test_story_fail_closed(self):
        plan={'lines':[{'id':'L01'},{'id':'L02'}]}
        gate=dict(climax_line_id='L02',kc_solves=True,plant_line_id='L01',payoff_line_id='L02',two_parter_requested_by_kendal=False,continues_to_next_episode=False,resolution_evidence='KC applies the planted rule at the climax.')
        self.assertEqual(check_story.audit(gate,plan),[])
        self.assertTrue(check_story.audit(None,plan))
        self.assertTrue(check_story.audit({**gate,'continues_to_next_episode':True},plan))
        self.assertTrue(check_story.audit({**gate,'kc_solves':False},plan))
    def test_audio_stems_and_negative_control(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);sr=48000;ref=np.ones(sr*4,dtype=np.float32)*.1;duck=ref*.4;duck[2*sr:round(2.4*sr)]=ref[2*sr:round(2.4*sr)]*.1
            sf.write(base/'ref.wav',ref,sr);sf.write(base/'duck.wav',duck,sr)
            plan=dict(fps=30,end=121,lines=[dict(id='L01',f0=1,f1=61)],beats=dict(REHOOK=73,IMPACT_WISH=76),
                audio_qa=dict(music_reference='ref.wav',music_ducked='duck.wav',biggest_reveal_beat='REHOOK',hush=dict(start=2,end=2.4)))
            path=base/'timeline.json';path.write_text(json.dumps(plan))
            moments=[(s,-20 if s<2.5 else -15) for s in np.arange(.1,4,.1)]
            with patch.object(check_audio,'meter',return_value=(dict(integrated_lufs=-14,true_peak_dbtp=-1.5,lra_lu=4),moments)):
                self.assertEqual(check_audio.audit(base/'ref.wav',path)[1],[])
                sf.write(base/'duck.wav',ref,sr)
                issues=check_audio.audit(base/'ref.wav',path)[1]
                self.assertTrue(any('duck below' in x for x in issues));self.assertTrue(any('Hush' in x for x in issues))
                del plan['audio_qa'];path.write_text(json.dumps(plan));self.assertTrue(check_audio.audit(base/'ref.wav',path)[1])

if __name__=='__main__':unittest.main()
