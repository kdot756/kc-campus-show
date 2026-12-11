"""Author-attested story evidence, reviewed by Kendal. No numerical calibration."""
import argparse,json,sys
from pathlib import Path
from v21_core import report
def audit(gate,plan):
    issues=[];ids=[x['id'] for x in plan['lines']]
    if not isinstance(gate,dict):return ['Missing story_gate object']
    for key in ('climax_line_id','plant_line_id','payoff_line_id'):
        if gate.get(key) not in ids:issues.append('Invalid '+key)
    if gate.get('kc_solves') is not True:issues.append('KC does not solve this episode')
    for key in ('two_parter_requested_by_kendal','continues_to_next_episode'):
        if type(gate.get(key)) is not bool:issues.append('Missing boolean '+key)
    if gate.get('continues_to_next_episode') and gate.get('two_parter_requested_by_kendal') is not True:issues.append('Unrequested two-parter')
    if gate.get('two_parter_requested_by_kendal') and not gate.get('user_request_quote'):issues.append('Missing two-parter request evidence')
    if gate.get('plant_line_id') in ids and gate.get('payoff_line_id') in ids and ids.index(gate['plant_line_id'])>=ids.index(gate['payoff_line_id']):issues.append('Plant must precede payoff')
    if not gate.get('resolution_evidence'):issues.append('Missing explanation of KC solution and climax')
    return issues
def main():
    p=argparse.ArgumentParser();p.add_argument('render_report');p.add_argument('timeline');p.add_argument('--out');a=p.parse_args()
    data=json.loads(Path(a.render_report).read_text(encoding='utf-8'));plan=json.loads(Path(a.timeline).read_text(encoding='utf-8'))
    return report(a.out or Path(a.render_report).parent,'story_report',{'story_gate':data.get('story_gate')},audit(data.get('story_gate'),plan))
if __name__=='__main__':sys.exit(main())
