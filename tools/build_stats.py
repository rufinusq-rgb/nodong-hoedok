import json,zipfile,os
from laws2 import cites
from laws import R,lab,rowrect,stream
C=cites()[:-1]; pos={}
# 글자 인식 오류: 쪽 그림과 대조해 고친 것
for c in C:
    if c['law']=='상법' and c['art']==23: c['art']=235
    if c['law']=='산안법' and c['art']==157: c['art']=167
_s,_=stream(330); _k=_s.index('기간제법§4②'); C.append(dict(i=330,s=_k,e=_k+7,law='기간제법',art=4,sub='',detail='제2항')); C.sort(key=lambda c:(c['i'],c['s']))
for k in range(1,13):
    j=json.loads(zipfile.ZipFile(f'final/교재_r{k:02d}.zip').read(f'data/r{k:02d}.json'))
    for pg in j['pages']: pos[int(pg['label'])]=(f'r{k:02d}',pg['i'])
out=[];n={}
for c in C:
    if not c['law']: continue
    s,P=stream(c['i']); rs=[]; seg={}
    for k,j in P[c['s']:c['e']]: seg.setdefault(k,[]).append(j)
    for k,js in seg.items():
        r=R[c['i']]['rows'][k]; rs.append(rowrect(r,r['ch'][min(js)][1][0],r['ch'][max(js)][1][2]))
    if c['law']=='파견법' and lab(c['i'])==338 and c['detail']=='제1호': rs=[[r[0],.4112,r[2],.0136] for r in rs]
    rk,p=pos[lab(c['i'])]; n[rk]=n.get(rk,0)+1
    law=c['law'].replace('전자문서및전자거래기본법','전자문서 및 전자거래 기본법').replace('지방공무원수당등에관한규정','지방공무원 수당 등에 관한 규정')
    out.append(dict(id='st1-%04d'%n[rk],rk=rk,p=p,law=law,art=c['art'],sub=c['sub'],detail=__import__('re').sub(r'(?<=[항호문서단])(?=제|[가-하]목|각|단서|본문|전단|후단|후문)',' ',c['detail'].replace('.제','·제').replace(',제','·제')).replace('및',' 및 '),r=rs))
os.makedirs('spkg/data/quiz',exist_ok=True); d=json.dumps(dict(title='조문 표시',qbase=995000,stats=out),ensure_ascii=False)
with zipfile.ZipFile('final/조문 표시.zip','w',zipfile.ZIP_DEFLATED) as z: z.writestr('data/quiz/st1.json',d)
A='final/노동법 교재 전체.zip'; T='final/tmp.zip'
with zipfile.ZipFile(A) as a, zipfile.ZipFile(T,'w',zipfile.ZIP_STORED) as z:
    for i in a.infolist():
        if i.filename!='data/quiz/st1.json': z.writestr(i,a.read(i.filename))
    z.writestr('data/quiz/st1.json',d,zipfile.ZIP_DEFLATED)
os.replace(T,A); print(len(out),n,os.path.getsize('final/조문 표시.zip'),os.path.getsize(A)); json.dump(out,open('spkg/st.json','w'),ensure_ascii=False)
bad=[o for o in out if any(r[2]<=0 or r[2]>.8 for r in o['r']) or len(o['r'])>2]; print(len(bad),bad[:5])
