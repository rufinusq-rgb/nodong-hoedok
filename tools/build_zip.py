import sys,os,json,zipfile,shutil,difflib
from dm1 import *
from multiprocessing import Pool
RN=[('r01',1,'THEME 01~08'),('r02',47,'THEME 09~12'),('r03',91,'THEME 13~21'),('r04',154,'THEME 22~28'),('r05',195,'THEME 29~30'),('r06',253,'THEME 31~32'),('r07',310,'THEME 33~36'),('r08',372,'THEME 37~43'),('r09',429,'THEME 44~48'),('r10',477,'THEME 49~50'),('r11',517,'THEME 51'),('r12',570,'THEME 52')]
ST=[ix(a) if a>1 else 0 for _,a,_ in RN]+[613]
rnd=lambda i:max(k for k in range(12) if ST[k]<=i)
CN={371:'한국도로공사',516:'중재재정의 대상으로 할 수 있는 특별한 경우',587:'개별 교섭 중 특정노조에만 금품을 지급하는 행위',75:'배셋·존 울리·종지봉'}
GEN=re.compile(r'^(\(?\S{1,2}[\).]\s*)?(의의|의의 및 취지|의의 및 종류|판례의 입장|최근 판례의 입장|원칙|판단기준|판단 기준|구체적 판단기준|구체적인 판단기준|원칙적인 판단기준|판단의 원칙|요건)$')
def build():
    H=final_heads(); B=boxes(H); D=[dict(heads=[],blanks=[],dumunja=[],scholars=[]) for _ in range(12)]
    for h in H:
        k=rnd(h['p']); w=h['x1']-h['x'] if h['x1'] else 0; rc=[0,max(0,r4((h['y'] if h['y']>0 else 0)/Hh)),0,0]
        if w: rr=rowrect(dict(y0=h['y'],y1=h['y1']),h['x'],h['x1']); rc=rr if h['lv']<5 else [rr[0],rr[1],rr[2],r4(rr[3]+2.6/Hh)]
        D[k]['heads'].append(dict(id='h%04d'%len(D[k]['heads']),p=h['p']-ST[k],lv=h['lv'],t=h['t'],x=rc[0],y=rc[1],w=rc[2],h=rc[3],_i=h['p'],_y=h['y']))
    allh=[(x['_i'],x['_y'],x,k) for k in range(12) for x in D[k]['heads']]; allh.sort(key=lambda a:(a[0],a[1],a[2]['lv']))
    # A급: 연두 형광펜
    A=set(); Ainfo=[]; boxrows={}
    for b in B:
        for z in b['con']: boxrows[z]=b
    ABOX=[]
    for i in sorted(HL):
        for m in HL[i]:
            if m['c']!='lime': continue
            y=(m['r'][1]+m['r'][3])/2; b=next((b for b in B if b['p']==i and abs(b['ty']+5-y)<14),None)
            if b: ABOX.append(id(b)); Ainfo.append((lab(i),'판례박스',b['title'][:20])); continue
            g=[a for a in allh if a[0]==i and a[2]['w'] and abs(a[1]+5-y)<11]
            if not g: Ainfo.append((lab(i),'?? 못 찾음',[round(v) for v in m['r']])); continue
            h=g[0]; e=next((a for a in allh if (a[0],a[1])>(h[0],h[1]) and a[2]['lv']<=h[2]['lv']),(613,0)); bx=next((b for b in B if (h[0],h[1])<(b['p'],b['y'])<(e[0],e[1])),None); e2=(bx['p'],bx['y']) if bx else (e[0],e[1])
            A.add(((h[0],h[1]),e2)); Ainfo.append((lab(i),'본문',h[2]['t'][:30]))
    inA=lambda p,y:any(a<(p,y)<b for a,b in A)
    cnt=Counter()
    for i in range(613):
        k=rnd(i); ys=join(i,snap(i,('y',))); used=set()
        for g in ys:
            y=R[i]['rows'][g[0][0]]['y0']; bx=boxrows.get((i,g[0][0])); a=1 if (bx is not None and id(bx) in ABOX) or (bx is None and inA(i,y)) else 0
            if len(''.join(txt(i,g).split()))<2: cnt['한 글자 버림']+=1; continue
            used|={r[0] for r in g} if a else set(); D[k]['blanks'].append((i,g,a)); cnt['A급 노랑' if a else '노랑']+=1
    # 결론·A급 본문에 노란 형광펜이 없으면 회색·분홍, 그것도 없으면 결론 줄 전체
    for b in B:
        if id(b) not in ABOX: continue
        has=any(a and (i,g[0][0]) in set(b['con']) for k in range(12) for i,g,a in D[k]['blanks'])
        if has: continue
        n=0
        for i in sorted({p for p,_ in b['con']}):
            rows={r for p,r in b['con'] if p==i}
            for g in join(i,snap(i,('gray','pink'))):
                if g[0][0] in rows and len(txt(i,g))>2: D[rnd(i)]['blanks'].append((i,g,1)); n+=1
        if not n:
            for i,r in b['con']:
                L=R[i]['rows'][r]; s0=2 if re.match(r'^결\s*론',L['t']) else 0; D[rnd(i)]['blanks'].append((i,[(r,s0,len(L['ch']))],1)); n+=1
        cnt['A급 결론(노랑 아님)']+=n; Ainfo.append((lab(b['p']),'회색·분홍/줄 전체로',b['title'][:16],n))
    for a,b in A:
        if any(f and a<(i,R[i]['rows'][g[0][0]]['y0'])<b for k in range(12) for i,g,f in D[k]['blanks']): continue
        n=0
        for i in range(a[0],b[0]+1):
            for g in join(i,snap(i,('gray','pink'))):
                if a<(i,R[i]['rows'][g[0][0]]['y0'])<b and len(txt(i,g))>2: D[rnd(i)]['blanks'].append((i,g,1)); n+=1
        cnt['A급 본문(노랑 아님)']+=n; Ainfo.append((lab(a[0]),'본문 회색·분홍',n))
    for k in range(12):
        D[k]['blanks'].sort(key=lambda z:(z[0],z[1][0])); O=[]
        for n,(i,g,a) in enumerate(D[k]['blanks']):
            r=rcs(i,g); x=dict(id=f'b{k+1}-{n+1:04d}',q='bk',p=i-ST[k],r=r,k=r,chk=False,note='',_t=txt(i,g)); 
            if a: x['a']=1
            O.append(x)
        D[k]['blanks']=O
    # 두문자
    G,BL=groups(); four=[]; dn=0; DL=[]
    for s,v in G.items():
        L=lab(s[1])
        if s[0]=='box' : continue
        if L in(387,388,389):
            if not s[3].startswith('1) 의의') and not s[3].startswith('3) 검토') : four+=v
            continue
        if (L,s[3][:2]) in((276,'1)'),(276,'2)')) or L in(105,450,491,492) or L==449 and s[3].startswith('1. '): continue
        DL.append((s,v))
    fs=next(a for a in allh if a[0]==ix(387) and a[2]['t'].startswith('2. 소극적')); DL.append((('h',fs[0],fs[1],fs[2]['t']),sorted(four)))
    for s,v in sorted(DL,key=lambda z:(z[0][1],z[0][2])):
        k=rnd(v[0][0]); z=next(j for j,a in enumerate(allh) if a[0]==s[1] and a[1]==s[2] and a[2]['t']==s[3]); chain=[];lv=99
        for a in reversed(allh[:z+1]):
            if a[2]['lv']<lv and a[2]['lv']>=1: chain.append(a[2]['t']); lv=a[2]['lv']
            if lv==1: break
        cue=[re.sub(r'^(\(\S+\)|\S{1,2}\)|\d+\.)\s*','',c) for c in chain]; pick=[cue[0]]
        for c in cue[1:-1]:
            if GEN.match(pick[-1]): pick.append(c)
            else: break
        th=re.sub(r'^THEME \S+ ','',next(c for c in chain if c.startswith('THEME'))); pick=[p for p in pick if not p.startswith('THEME')]
        T=[]
        for p,q,a,b,c in v:
            ch=R[p]['rows'][q]['ch']
            assert rnd(p)==k
            for j in range(a,b): T.append(dict(p=p-ST[k],r=rowrect(R[p]['rows'][q],ch[j][1][0],ch[j][1][2]),c=ch[j][0]))
        dn+=1; D[k]['dumunja'].append(dict(id=f'dm{dn:03d}',p=T[0]['p'],t=T,ans=[],cue=allh[z][2]['id'] if allh[z][3]==k else None,cueText=th+' — '+' · '.join(reversed(pick))))
    # 판례 목록
    for b in B:
        k=rnd(b['p']); L=lab(b['p']); nm=CN.get(L) if L in CN and (L!=75 or '배셋' in b['title']) else tidy(re.sub(r'\s*\(\s*대법원.*','',b['title']))
        t=' '.join(R[p]['rows'][r]['t'] for p,r in b['con']); t=re.sub(r'^결\s*론\s*','',t.replace('\u200b','')); t=re.sub(r'\s+',' ',t); t=re.sub(r'\(\s*[1lIV■❶❷❸①]{1,3}\s*\)?(?=\s|$)|(?<=\s)\(\s*\)','',t); t=re.sub(r'\s*(상고기각|일부\s*파기환송|파기환송|파기자판|청구기각|상고각하)\s*$',r' [\1]',t); t=re.sub(r'\s+',' ',t).strip()
        thm=next(a for a in reversed(allh) if (a[0],a[1])<=(b['p'],b['y']) and a[2]['lv'] in(1,2)); gname=thm[2]['t']
        S=D[k]['scholars']
        if not S or S[-1]['g']!=gname: S.append(dict(g=gname,s='',items=[]))
        S[-1]['items'].append(dict(n=nm,k='A급' if id(b) in ABOX else '',t=t,p=[b['p']-ST[k]]))
    return D,cnt,Ainfo,H,B
def words(i):
    W_=[];S=[]
    for q,r in enumerate(R[i]['rows']):
        ch=r['ch']; 
        if not ch: continue
        x0=min(c[1][0] for c in ch); x1=max(c[1][2] for c in ch); S.append([r4(x0/W),r4(r['y0']/Hh),r4((x1-x0)/W),r4((r['y1']-r['y0'])/Hh),''.join(c[0] for c in ch)])
        j=0
        for tk in r['t'].replace('\u200b','').split():
            n=len(tk); c=ch[j:j+n]; j+=n
            if not c: break
            bs=[c[0][1][0]]+[z[1][2] for z in c]; W_.append([r4(bs[0]/W),r4(r['y0']/Hh),r4((bs[-1]-bs[0])/W),r4((r['y1']-r['y0'])/Hh),f'{q}-0',[r4(v/W) for v in bs]])
    return S,W_
_P={}
def page(i):
    import pypdfium2 as P
    if not _P: _P['d']=P.PdfDocument('in/book.pdf')
    im=_P['d'][i].render(scale=1309/595).to_pil().convert('RGB').resize((1309,1851)); k=rnd(i); im.save(f'pkg/{RN[k][0]}/pages/{RN[k][0]}/p{i-ST[k]:02d}.jpg',quality=72,optimize=False); return i
if __name__=='__main__':
    D,cnt,Ainfo,H,B=build(); print(cnt); print('A급',len(Ainfo)); [print('  ',*a) for a in Ainfo]
    if '--img' in sys.argv: shutil.rmtree('pkg',ignore_errors=True)
    for k,(rk,a,rg) in enumerate(RN):
        os.makedirs(f'pkg/{rk}/data',exist_ok=True); os.makedirs(f'pkg/{rk}/pages/{rk}',exist_ok=True); n=ST[k+1]-ST[k]; S=[];WW={}
        for i in range(ST[k],ST[k+1]):
            s,w=words(i); S+=[[i-ST[k]]+x for x in s]; WW[str(i-ST[k])]=w
        d=D[k]; hd=[{q:v for q,v in h.items() if q[0]!='_'} for h in d['heads']]; bl=[{q:v for q,v in b.items() if q[0]!='_'} for b in d['blanks']]
        tl=[min([s[1] for s in S if s[0]==j and .1<s[2]<.9 and len(s[5])>5] or [.12]) for j in range(n)]
        X=dict(round=rk,title=rg,range=f'{rg} ({lab(ST[k])} ~ {lab(ST[k+1]-1)}쪽)',exam='',pages=[dict(i=j,label=str(lab(ST[k]+j)),w=595,h=841,tl=r4(min(max(tl[j],.09),.25))) for j in range(n)],heads=hd,blanks=bl,links=[],dumunja=d['dumunja'],search=S,clues=[],maps={},stats=[],caseMarks=[],proseMarks=[],scholars=d['scholars'])
        json.dump(X,open(f'pkg/{rk}/data/{rk}.json','w'),ensure_ascii=False,separators=(',',':')); json.dump(WW,open(f'pkg/{rk}/data/{rk}_words.json','w'),separators=(',',':'))
        print(rk,rg,n,'쪽 목차',len(hd),'빈칸',len(bl),'두문자',len(d['dumunja']),'판례',sum(len(g['items']) for g in d['scholars']))
    if '--img' in sys.argv:
        with Pool(2) as po: print('그림',len(po.map(page,range(613),chunksize=10)))
