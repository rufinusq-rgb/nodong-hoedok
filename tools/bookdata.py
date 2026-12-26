import re,json
from collections import defaultdict,Counter
from chk import *
ix=lambda L:L-1 if L<=14 else L-2
lab=lambda i:i+1 if i<14 else i+2
W,Hh=595.,841.; r4=lambda v:round(v,4)
OV={}
def tidy(t):
    t=re.sub(r'\s+',' ',t).strip(); t=re.sub(r'^\(\s*(\S{1,2})\s*\)\s*',r'(\1) ',t); t=re.sub(r'^(\S{1,2})\s*\)\s*',r'\1) ',t); t=re.sub(r'^(\d+)\s*[.,·]\s*',r'\1. ',t)
    t=re.sub(r'\(?\s*(?:대법원|헌법재판소|서울고등법원|서울행정법원|헌재)\s*(?:19|20)\d\d.*$','',t).rstrip(' (').lstrip()   # 제목 옆 사건번호는 목차에서 뺀다
    p=re.match(r'^(\(\S+\)|\S+\)|\d+\.)\s',t); head,b=(p[0],t[p.end():]) if p else ('',t)
    b=re.sub(r'(?<![가-힣])((?:[가-힣] ){1,}[가-힣])(?![가-힣])',lambda m:m[1].replace(' ',''),b) if re.search(r'(?<![가-힣])[가-힣] [가-힣](?![가-힣])',b) and len(b)<=9 else b
    return (head+b).strip(' |]')
def final_heads():
    H=heads(); 
    H=[h for h in H if h['lv']!=0 and not h.get('th')]
    def ins(L,y0,y1,x0,x1,lv,t): H.append(dict(p=ix(L),x=x0,y=y0,x1=x1,y1=y1,lv=lv,t=t,e=''))
    has=lambda L,y:any(h['p']==ix(L) and abs(h['y']-y)<4 for h in H)
    for h in H:
        if h['p']==ix(73) and abs(h['y']-602)<3: h['lv']=7; h['t']='(가) 판단의 원칙'
        if h['p']==ix(145) and h['t'].startswith('1) 파견법'): h['t']='1) 파견법 제34조 제2항을 적용하려면 적법 근로자파견이어야 하는지'
    if not has(19,126): ins(19,124.5,135,77,111,7,'(가) 원칙')
    for L,key,lv,t in ((357,') 신청권자',5,'(1) 신청권자'),(592,'(1 0 폐',5,'(10) 폐업'),(596,'근로자 개인',6,'1) 근로자 개인')):
        r=next(r for r in R[ix(L)]['rows'] if r['t'].strip().startswith(key) or (key=='(1 0 폐' and '폐' in r['t'] and abs(r['y0']-489)<3))
        if not has(L,r['y0']): ins(L,r['y0'],r['y1'],r['x0'],r['x1'],lv,t)
    import fix406
    H=[h for h in H if h['p'] not in(404,405)]
    for i,k,lv in fix406.H406:
        r=R[i]['rows'][k]; H.append(dict(p=i,x=r['x0'],y=r['y0'],x1=r['x1'],y1=r['y1'],lv=lv,t=r['t'],e=''))
    if not has(548,105.6): ins(548,105.6,116,125,487,3,'도급인 사업장에서의 쟁의행위')
    for h in H: h['t']=tidy(h['t'])
    subs={n.split('-')[0] for n,_,_ in TOC if '-' in n}
    for n,t,pg in TOC:
        i=ix(pg)
        if n[0]=='P': H.append(dict(p=i,y=-2,x=0,x1=0,y1=0,lv=0,t=f'PART {n[1]} {t}')); continue
        if n in subs: H.append(dict(p=i,y=-1 if True else 0,x=0,x1=0,y1=0,lv=1,t=f'THEME {n} {t}')); continue
        r=next((r for r in R[i]['rows'] if re.match(r'^THEME\s*'+n.replace('-',r'\s*[-–]\s*')+r'(?![\d-])',r['t']) and r['x0']<200),None)
        H.append(dict(p=i,y=r['y0'] if r else 100,x=r['x0'] if r else 0,x1=r['x1'] if r else 0,y1=r['y1'] if r else 0,lv=2 if '-' in n else 1,t=f'THEME {n} {t}'))
        if not r: print('THEME 줄 없음',n)
    H.sort(key=lambda h:(h['p'],h['y'],h['lv'])); return H
def rowrect(r,x0,x1):
    hh=max(11.4,min(15,r['y1']-r['y0'])); cy=(r['y0']+r['y1'])/2; return [r4(x0/W),r4((cy-hh/2)/Hh),r4((x1-x0)/W),r4(hh/Hh)]
M=json.load(open('in/marks.json')); HL=defaultdict(list); INK=defaultdict(list)
for m in M:
    if m['pts'] and (m['o']==.6 or (m['c']=='gray' and m['o']==.3)): HL[m['p']].append(m)
    elif m['c'] in('blue','blue2') and m['pts']: INK[m['p']].append(m)
def snap(i,colors):
    """형광펜 → (줄, 처음, 끝) 글자 범위. 같은 줄에서 겹치거나 붙은 것은 합친다"""
    L=R[i]['rows']; S=[]
    for m in HL[i]:
        if m['c'] not in colors: continue
        xs=[q[0] for s in m['pts'] for q in s]; ys=[q[1] for s in m['pts'] for q in s]; x0,x1,y=min(xs),max(xs),sum(ys)/len(ys)
        c=[(abs((r['y0']+r['y1'])/2-y),k) for k,r in enumerate(L) if r['x0']-12<x1 and r['x1']+12>x0]
        if not c or min(c)[0]>8: continue
        k=min(c)[1]; ch=L[k]['ch']; w=x1-x0
        if w<4:
            j=min(range(len(ch)),key=lambda j:abs((ch[j][1][0]+ch[j][1][2])/2-(x0+x1)/2)); 
            if abs((ch[j][1][0]+ch[j][1][2])/2-(x0+x1)/2)>9: continue
            S.append((k,j,j+1)); continue
        g=[j for j,(c_,b) in enumerate(ch) if x0-4.6<=(b[0]+b[2])/2<=x1+4.6]
        if g: S.append((k,g[0],g[-1]+1))
    S.sort(); O=[]
    for s in S:
        if O and O[-1][0]==s[0] and s[1]<=O[-1][2]: O[-1]=(s[0],O[-1][1],max(O[-1][2],s[2]))
        else: O.append(s)
    return O
def join(i,S):
    """줄 끝에서 다음 줄 처음으로 이어지는 것은 한 빈칸"""
    L=R[i]['rows']; G=[]
    for s in S:
        if G:
            k,a,b=G[-1][-1]
            if s[0]>k and b>=len(L[k]['ch'])-1 and s[1]<=(2 if L[s[0]]['t'][:2] in('쟁점','적용','결론') else 0) and L[s[0]]['y0']-L[k]['y0']<24 and not any(L[q]['x1']-L[q]['x0']>40 for q in range(k+1,s[0])): G[-1].append(s); continue
        G.append([s])
    return G
txt=lambda i,g:' '.join(''.join(c[0] for c in R[i]['rows'][k]['ch'][a:b]) for k,a,b in g)
rcs=lambda i,g:[rowrect(R[i]['rows'][k],R[i]['rows'][k]['ch'][a][1][0],R[i]['rows'][k]['ch'][b-1][1][2]) for k,a,b in g]
def boxes(H):
    """판례 박스 목록: 제목, 결론 줄들(다음 쪽까지)"""
    B=[]; stop=defaultdict(list)
    for h in H: 
        if h['lv']>=1 and h['y']>0: stop[h['p']].append(h['y'])
    seq=[(i,k,r) for i,p in enumerate(R) if 12<=lab(i)<=602 for k,r in enumerate(p['rows']) if 85<r['y0']<745 and r['dens']>.02]
    st=[z for z,(i,k,r) in enumerate(seq) if '박스' in r['t'] and '판례' in r['t'] and r['o']>.45 and r['x0']>250]
    for q,z in enumerate(st):
        i,k,r=seq[z]; e=st[q+1] if q+1<len(st) else len(seq); rows=seq[z+1:e]
        near=[x for x in seq[max(0,z-2):z+4] if x[0]==i and x[1]!=k and abs(x[2]['y0']-r['y0'])<22 and '박스' not in x[2]['t'] and x[2]['x0']<200]
        ti=next((x for x in near if '선고' in x[2]['t'] or '대법원' in x[2]['t']),near[0] if near else None)
        con=[];on=False
        for a in rows:
            if a[0]>i+3 or any(abs(y-a[2]['y0'])<3 for y in stop[a[0]]): break
            if re.match(r'^결\s*론',a[2]['t']) and a[2]['x0']<160: on=True
            elif on and re.match(r'^(쟁점|적용|사실)',a[2]['t']) and a[2]['x0']<160: break
            if on: con.append((a[0],a[1]))
        B.append(dict(p=i,y=r['y0'],title=ti[2]['t'] if ti else '',ty=ti[2]['y0'] if ti else r['y0'],con=con))
    return B
