"""판례·조문 훈련 자료 → final/판례 조문 훈련.zip (data/quiz/tr1.json + st1.json), 전체 zip에도 넣는다"""
import json,re,zipfile,os,collections
from bookdata import *
from laws import stream
z=zipfile.ZipFile('final/노동법 교재 전체.zip'); pos={};J={}
for k in range(1,13):
    j=J[f'r{k:02d}']=json.loads(z.read(f'data/r{k:02d}.json'))
    for p in j['pages']: pos[int(p['label'])]=(f'r{k:02d}',p['i'])
back={v:k for k,v in pos.items()}
# 1. 조문 원문
L=json.load(open('spkg/law.json')); LAW={}
# 노조법 자료에 섞인 한자는 국가법령정보센터 화면처럼 한글로
HJ=dict(zip('勞動關係當事者聯合團體人組構成終了日不行爲別員數分','노동관계당사자연합단체인조구성종료일부행위별원수분'))
import unicodedata
hj=lambda t:''.join(HJ.get(unicodedata.normalize('NFKC',c),c) if '\uf900'<=c<='\ufaff' or '\u4e00'<=c<='\u9fff' else c for c in t)
def clean(t):
    t=re.sub(r'\*\*(.*?)\*\*',r'\1',t); t=t.replace('\\.','.').replace('\\','')
    t=re.sub(r'(?<!삭제) ?<(?:개정|신설|전문개정|단서신설|본조신설|제목개정|종전|시행일)[^>]*>','',t); t=re.sub(r'\n?\[(?:전문개정|본조신설|제목개정|종전|시행일|단순위헌|헌법불합치|법률|제\d+조)[^\]]*\]','',t)
    t=re.sub(r'\n\s*\n+','\n',t); return '\n'.join(x.rstrip() for x in t.split('\n')).strip()
for l,A in L['arts'].items():
    m=L['meta'][l]; LAW[l]=dict(name=m['제목'],date=m['시행일자'],arts={a:[h,hj(clean(t)) if l.startswith('노조법') else clean(t)] for a,(h,t) in A.items()})
# 2. 판례번호
FX={('2002두13627'):'2009두13627',('99다2422'):'99다72422'}
C=[dict(id='cs-%04d'%n,rk=o['rk'],p=o['p'],no=FX.get(o['no'],o['no']),r=o['r']) for n,o in enumerate(json.load(open('spkg/cases.json')))]
# 3. 기출 표시
EX=[]
for i in range(613):
    for r in R[i]['rows']:
        t=re.sub(r'\s','',r['t']); m=re.search(r'((?:\d{2}년,?)+)노무사',t)
        if not m: continue
        ys=[int(y) for y in re.findall(r'(\d{2})년',m[1])]; rk,p=pos[lab(i)]; y=(r['y0']+r['y1'])/2/Hh
        hs=sorted([h for h in J[rk]['heads'] if h['p']==p and h.get('w') and h['y']<y+.012],key=lambda h:h['y'])
        if not hs: hs=sorted([h for h in J[rk]['heads'] if h.get('w') and h['p']<p],key=lambda h:(h['p'],h['y']))
        EX.append(dict(rk=rk,p=p,y=r4(r['y0']/Hh),years=ys,h=hs[-1]['id'],t=hs[-1]['t'],d=abs(hs[-1]['y']+hs[-1]['h']/2-y) if hs[-1]['p']==p else 9))
print('기출',len(EX),sum(len(e['years']) for e in EX),collections.Counter(y for e in EX for y in e['years'])); print([ (back[(e['rk'],e['p'])],e['t'],e['years']) for e in EX if e['d']>.02])
for e in EX:
    hs=sorted([h for h in J[e['rk']]['heads'] if h.get('w')],key=lambda h:(h['p'],h['y'])); k=next(n for n,h in enumerate(hs) if h['id']==e['h']); a=(hs[k]['p'],hs[k]['y']-.005); q=next(((h['p'],h['y']-.005) for h in hs[k+1:] if h['lv']<=hs[k]['lv']),(999,0))
    e['rng']=(a,q)
# 4. 판례 박스 구획
H=final_heads(); B=boxes(H); stop=defaultdict(list)
for h in H:
    if h['lv']>=1 and h['y']>0: stop[h['p']].append(h['y'])
SC=[(g['g'],it) for k in sorted(J) for g in J[k]['scholars'] for it in g['items']]; assert len(SC)==len(B)
NM={'사실':'f','쟁점':'i','적용':'a','결론':'c'}; BX=[]
for q,(b,(g,it)) in enumerate(zip(B,SC)):
    rows=[]
    end=False
    for i in range(b['p'],b['p']+4):
        # 새 THEME 첫 쪽이나 PART 표지면 끝, 쪽 위 THEME 꼬리표 줄은 건너뛴다
        if i>b['p'] and (any(re.match(r'^THEME\s*\d+(-\d+)?\b',r['t']) and r['x0']<200 and r['y0']<190 for r in R[i]['rows']) or lab(i) in(382,383) or lab(i)>602): break
        for r in R[i]['rows']:
            if r['x0']>330 and 'THEME' in r['t'] and r['y0']<130: continue
            if i==b['p'] and r['y0']<=b['y']+1 or not 85<r['y0']<745: continue
            if q+1<len(B) and (i,r['y0'])>=(B[q+1]['p'],B[q+1]['y']-3) or any(abs(y-r['y0'])<3 for y in stop[i]): end=True;break
            rows.append((i,r))
        if end: break
    cur=None;P=defaultdict(lambda:defaultdict(list)); order=[]
    for i,r in rows:
        m=re.match(r'^(사\s*실|쟁\s*점|적\s*용|결\s*론)',r['t'])
        if m and r['x0']<160: cur=NM[re.sub(r'\s','',m[1])]; order.append((i,r['y0'],cur))
        if cur: P[cur][i].append(r)
    parts={}
    for c,pg in P.items():
        L2=[]
        for i,rr in sorted(pg.items()):
            y0=min(r['y0'] for r in rr); y1=max(r['y1'] for r in rr); nx=[r['y0'] for ii,r in rows if ii==i and r['y0']>y1-2 and r not in rr]; e=min([y1+5]+[n-2 for n in nx]); al=[r for ii,r in rows if ii==i]
            x0=min(r['x0'] for r in al)-7; x1=max(r['x1'] for r in al)+7; rk,p=pos[lab(i)]
            L2.append([rk,p,r4(x0/W),r4((y0-4)/Hh),r4((x1-x0)/W),r4((e-y0+4)/Hh)])
        parts[c]=L2
    rk,p=pos[lab(b['p'])]; nos=[c['no'] for c in C if (c['rk'],c['p'])==(rk,p) and any(abs(r[1]*Hh-b['ty'])<16 for r in c['r'])]
    yrs=[]
    BX.append(dict(id='bx-%03d'%(q+1),rk=rk,p=p,y=r4((b['ty']-3)/Hh),t=it['n'],k=it['k'],g=g,no=nos,ex=yrs,s=parts))
# 기출: 기출 표시가 붙은 목차의 본문(판례 박스 밖)에 이 박스의 판례번호가 나오거나, 표시가 박스 제목 옆에 있을 때만
def inbox(c):
    y=c['r'][0][1]+.005
    return any(any(v[0]==c['rk'] and v[1]==c['p'] and v[3]<=y<=v[3]+v[5] for l in x['s'].values() for v in l) or ((x['rk'],x['p'])==(c['rk'],c['p']) and abs(y-x['y']-.012)<.02) for x in BX)
C2=[c for c in C if not inbox(c)]
for e in EX: e['nos']={c['no'] for c in C2 if c['rk']==e['rk'] and e['rng'][0]<=(c['p'],c['r'][0][1])<e['rng'][1]}
for x in BX: x['ex']=sorted({y for e in EX if set(x['no'])&e['nos'] for y in e['years']}|{y for e in EX if e['rk']==x['rk'] and e['p']==x['p'] and abs(e['y']-x['y'])<.02 for y in e['years']})
print('박스',len(BX),'번호 없는 것',[(back[(x['rk'],x['p'])],x['t']) for x in BX if not x['no']],'기출',sum(bool(x['ex']) for x in BX))
print('A급 기출',[(x['t'],x['k'],x['ex']) for x in BX if x['ex']][:60])
# 5. 발바닥 조문
st=json.loads(z.read('data/quiz/st1.json'))['stats']; px=json.load(open('spkg/pawpx.json')); assert len(px)==len(st); PW=[(o['rk']+':' if o['rk']!='r01' else '')+o['id'] for o,v in zip(st,px) if v>=300]; print('발바닥',len(PW))
for e in EX: e.pop('d'); e.pop('nos'); e.pop('rng')
d=json.dumps(dict(title='판례·조문 훈련',qbase=994000,lawtx=LAW,cases=C,boxes=BX,exams=EX,paws=PW),ensure_ascii=False); print(len(d))
s1=z.read('data/quiz/st1.json')
with zipfile.ZipFile('final/판례 조문 훈련.zip','w',zipfile.ZIP_DEFLATED) as o: o.writestr('data/quiz/tr1.json',d); o.writestr('data/quiz/st1.json',s1)
T='final/tmp.zip'
with zipfile.ZipFile(T,'w') as o:
    for i in z.infolist():
        if i.filename!='data/quiz/tr1.json': o.writestr(i,z.read(i.filename))
    o.writestr('data/quiz/tr1.json',d,zipfile.ZIP_DEFLATED)
z.close(); os.replace(T,'final/노동법 교재 전체.zip'); json.dump(json.loads(d),open('spkg/tr1.json','w'),ensure_ascii=False)
