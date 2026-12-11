"""v2.1 future lint. EP<=33 retains v2 unless --v21 is explicit.
Editorial thresholds: gang <=2, Urkel <=1, header error <=10%, no banned filler.
These are not fitted to the historic EP12 script.
"""
import argparse,json,re,runpy,sys
from pathlib import Path
from v21_core import ROOT,report
NAMES=r'KC|Mir|Michael|Wayne|Maya|Chloe|Terry|Toby|Dean|Vance|Mr\.? M\.?|MrM|Caldie'

def parse(script):
    text=Path(script).read_text(encoding='utf-8-sig');sheet=text.split('## Voice sheet',1)
    if len(sheet)>1:
        rows=re.findall(r'^(L\d+\w?)\s+.+?:\s*(.+)$',sheet[1].split('\n## ',1)[0],re.M)
        if rows:return rows
    rows=[];cells=[];id_column=0;line_column=3
    for line in text.splitlines():
        if line.strip().startswith('|'):
            f=[x.strip() for x in line.strip().strip('|').split('|')]
            clean=[re.sub(r'[*`]', '',x).strip() for x in f]
            if 'ID' in clean:
                id_column=clean.index('ID');line_column=next((i for i,x in enumerate(clean) if x.startswith('Line')),3)
            elif len(clean)>max(id_column,line_column) and re.fullmatch(r'L\d+\w?',clean[id_column]):rows.append((clean[id_column],f[line_column]))
        elif re.fullmatch(r'L\d+\w?',re.sub(r'[*`]', '',line.strip())):cells.append((re.sub(r'[*`]', '',line.strip()),[]))
        elif cells and line.strip() and not line.startswith('#'):cells[-1][1].append(line.strip())
    return rows or [(lid,values[2]) for lid,values in cells if len(values)>=3]

def audit(script,timeline=None):
    text=Path(script).read_text(encoding='utf-8-sig');rows=parse(script);issues=[]
    if not rows:issues.append('No spoken lines parsed')
    if len(dict(rows))!=len(rows):issues.append('Duplicate spoken IDs')
    names=NAMES;cast=ROOT/'Scripts/RECURRING_CAST.md'
    if cast.exists():
        extra=re.findall(r'^\|\s*([\w. ]+)\s*\|',cast.read_text(encoding='utf-8'),re.M)
        names+='|'+'|'.join(re.escape(x.strip()) for x in extra if x.strip()!='Name')
    for lid,line in rows:
        s=line.replace('’',"'")
        if lid=='L01':
            if re.search(r'\b(?:'+names+r')\b',line,re.I):issues.append('Cast name in L01')
            if re.match(r'never\b',line,re.I):issues.append('Never opener')
        if lid in ('L01','L02') and re.search(r'^(?:in (?:my|this) (?:world|town|house)|in our dorm,|(?:at|in) (?:my|our|this) (?:college|school|dorm|campus)|at oakridge(?: state)?,? if)',line,re.I):issues.append('World-rule opener '+lid)
        if re.search(r"yo\s+wayne,?\s+where|where's\s+my|let\s+me\s+explain|relax,?\s+urkel",s,re.I):issues.append('Banned filler '+lid)
        if re.match(r'^(?:\d{1,2}(?::\d\d)?\s*(?:a\.?m|p\.?m)|(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\s+(?:a\s*m|p\s*m)\b)',line,re.I):issues.append('Time/place readout '+lid)
    words=sum(len(t.split()) for _,t in rows);spoken=' '.join(t for _,t in rows)
    gang=len(re.findall(r'\bgang\b',spoken,re.I));urkel=len(re.findall(r'\burkel\b',spoken,re.I))
    plan=json.loads(Path(timeline).read_text(encoding='utf-8')) if timeline and Path(timeline).exists() else None
    approval=(plan or {}).get('user_approvals',{}).get('gang_pun',{})
    if gang>2 and not (isinstance(approval,dict) and approval.get('approved') is True and approval.get('request_quote')):issues.append('gang exceeds 2 without documented user approval')
    if urkel>1:issues.append('Urkel exceeds 1')
    plain=re.sub(r'[*`]', '',text)
    wm=re.search(r'(?i)(?:Spoken words|Word count)\s*:\s*~?(\d+)',plain)
    rm=re.search(r'(?i)Runtime(?: seconds| target)?\s*:\s*(?:(\d{1,2}):(\d\d)|([\d.]+))',plain)
    hw=int(wm[1]) if wm else None
    hr=(int(rm[1])*60+int(rm[2]) if rm[1] is not None else float(rm[3])) if rm else None;duration=None
    if hw is None:issues.append('Missing Word count: header')
    elif abs(hw-words)>max(1,words*.1):issues.append('Header word count error >10%')
    if not hr or hr<=0:issues.append('Missing positive Runtime seconds: header')
    if plan:
        duration=(plan['end']-1)/plan['fps'] if 'end' in plan else plan['duration']
        if hr and abs(hr-duration)>duration*.1:issues.append('Header runtime error >10%')
        if [(r['id'],r['text']) for r in plan['lines']]!=rows:issues.append('Script/timeline dialogue mismatch')
    else:issues.append('Measured timeline required for final header check')
    return dict(spoken_words=words,header_words=hw,header_seconds=hr,measured_seconds=duration,
                gang_count=gang,urkel_count=urkel,gang_pun_approval=approval,
                planned_wpm=words*60/hr if hr else None),issues

def main():
    p=argparse.ArgumentParser();p.add_argument('script');p.add_argument('--timeline');p.add_argument('--v21',action='store_true');p.add_argument('--out');a=p.parse_args()
    m=re.search(r'ep(\d+)',Path(a.script).name,re.I)
    if m and int(m[1])<=33 and not a.v21:
        sys.argv=[sys.argv[0],a.script];runpy.run_path(str(Path(__file__).with_name('lint_script_v2.py')),run_name='__main__');return
    ep='EP'+m[1] if m else 'QA';data,issues=audit(a.script,a.timeline or ROOT/'Audio'/ep/'timeline.json')
    return report(a.out or ROOT/'Audio'/ep,'lint_script',data,issues)
if __name__=='__main__':sys.exit(main())
