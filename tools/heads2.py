import json,re
from toc import TOC
R=json.load(open('in/rows.json'))
import fix406; fix406.run(R)
KO='가나다라마바사아자차카타파하'
EX=re.compile(r"[\s|｜\[\(]*(?:\d{2}['’]?\s*년?[\s,·.]*)*\d{2}\s*[년넌]?\s*(?:노무사|노무|사법|변호사|행시|입법).*$")
def clean(t):
    t=t.replace('\u200b','').replace('\n',' '); t=re.sub(r'\s+',' ',t).strip(); e=''
    m=re.search(r"\s*[|\[(]*\s*(\d{2}\s*년.*?노\s*무\s*사.*)$",t)
    if m: e=m[1]; t=t[:m.start()]
    t=re.sub(r'(?<=[가-힣]) (?=[가-힣]$)','',t) if re.fullmatch(r'(.*\s)?[가-힣] [가-힣]',t) else t
    return t.strip(' |'),e.strip(' |')
def heads():
    H=[]
    for n,t,pg in TOC:
        if n[0]=='P': H.append(dict(p=pg-2,lv=0,t=f'PART {n[1]} {t}',x=0,y=0,w=0,h=0,tag=n))
    for i,pg in enumerate(R):
        lab=i+2
        if lab<12 or lab>602: continue
        for r in pg['rows']:
            t=r['t'].replace('\u200b','').strip(); 
            if r['dens']<.003 or r['y0']<85 or r['y0']>745: continue
            t,e=clean(t); base=dict(p=i,x=r['x0'],y=r['y0'],x1=r['x1'],y1=r['y1'],e=e,d=r['dens'],raw=r['t'])
            if re.match(r'^THEME\s*\d',t) and r['y0']<140 and r['o']<.9: H.append(dict(base,lv=1,t=t,th=1)); continue
            inb=any(q['y0']<r['y0'] for q in pg['rows'] if '박스' in q['t'] and '판례' in q['t'] and q['o']>.5); lblk=re.match(r'^(적용|쟁점|결론|사실|관계)',t)
            if .35<r['box']<1 and r['o']<.35 and 55<r['x0']<150 and r['dens']>(.2 if '대법원' in t else .24) and r['y1']-r['y0']>8.5 and not inb and not lblk: H.append(dict(base,lv=3,t=re.sub(r'^[1lI▪■□]{1,2}\s+','',t))); continue
            if .1<r['o']<.72 and r['box']>.15 and r['dens']>.38 and 55<r['x0']<128 and not inb and not lblk and not re.match(r'^\d+\s*[.]',t): H.append(dict(base,lv=3,t=re.sub(r'^([1lI▪■□]{1,2}|교)\s*','',t))); continue
            if not inb and not lblk and r['dens']>.24 and r['x1']-r['x0']<345 and r['y1']-r['y0']>8.5 and (r['o']<.1 and r['box']>.08 and (81.5<r['x0']<87 or 133.5<r['x0']<140) and not re.match(r'^[\d(（①-⑳]',t) or r['dens']>.255 and re.match(r'^[1▪■ㅍ]\s',t) and 55<r['x0']<125 and r['o']<.7): H.append(dict(base,lv=3,t=re.sub(r'^[1lI▪■□ㅍ]{1,2}\s+','',t))); continue
            if r['o']>.25 and r['dens']>.2 and 55<r['x0']<135 and '박스' not in t and 'THEME' not in t and (re.match(r'^[\dlI]{1,2}\s*[.,·]',t) or r['o']>.75 and re.match(r'^[\dlI]{1,2}\s*[가-힣]',t)): H.append(dict(base,lv=4,t=t)); continue
            m=re.match(r'^[\(（]\s*(\d{1,2}|[lI가나다라마바사아자차카타파하])\s*[\)）]',t)
            col=60<r['x0']<80.6 or 114<r['x0']<132.8
            if m and not inb and r['x0']<175 and (r['dens']>.185 or col and r['dens']>.003): H.append(dict(base,lv=7 if m[1] in KO else 5,t=t)); continue
            m=re.match(r'^(\d{1,2}|[lI가나다라마바사아자차카타파하])\s*[\)）]',t)
            if m and not inb and r['x0']<185 and r['x1']-r['x0']<400 and (r['dens']>.165 or (60<r['x0']<84.5 or 114<r['x0']<136.5) and r['dens']>(.003 if col else .11)): H.append(dict(base,lv=8 if m[1] in KO else 6,t=t))
    return H
if __name__=='__main__':
    H=heads(); from collections import Counter; print(Counter(h['lv'] for h in H))
    for h in H[:75]: print(h['p']+2,h['lv'],'  '*h['lv']+h['t'][:50],h.get('e',''),h.get('d',''))
