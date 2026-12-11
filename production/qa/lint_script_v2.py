"""Validate the creative opening rules in an episode voice sheet."""
import re
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
NAMES=r'KC|Mir|Michael|Wayne|Maya|Chloe|Terry|Toby|Dean|Vance|Mr\.? M\.?|MrM|Caldie'


def parse(script):
    text=Path(script).read_text(encoding='utf-8')
    sheet=text.split('## Voice sheet',1)[-1].split('\n## ',1)[0]
    return [(m[1],m[2]) for m in re.finditer(r'^(L\d+\w?) .+?: (.+)$',sheet,re.M)]


def main():
    script=Path(sys.argv[1]);rows=parse(script);issues=[];warn=[]
    if not rows:issues.append('No voice-sheet lines found')
    for lid,text in rows[:2]:
        if lid=='L01' and re.search(r'\b('+NAMES+r')\b',text,re.I):issues.append('Rule 2, cast name in L01')
        if lid=='L01' and re.match(r'never\b',text,re.I):issues.append('Rule 3, Never opener')
        if re.search(r'^(in (my|this) (world|town|house)|in our dorm,|(at|in) (my|our|this) (college|school|dorm|campus)|at oakridge( state)?,? if)',text,re.I):issues.append('Rule 4, world-rule opener')
    words=sum(len(t.split()) for _,t in rows)
    if sum(t.lower().count('gang') for _,t in rows)>1:warn.append('Repeated gang retained from supplied script')
    lines=[str(script),f'Spoken words {words}',*warn,*issues,'FAIL: '+str(len(issues))+' issue(s)' if issues else 'PASS']
    ep=re.search(r'ep\d+',script.name,re.I)[0].upper()
    out=ROOT/'Audio'/ep/'lint_script.txt';out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text('\n'.join(lines)+'\n',encoding='utf-8');print('\n'.join(lines));return bool(issues)


if __name__=='__main__':sys.exit(main())
