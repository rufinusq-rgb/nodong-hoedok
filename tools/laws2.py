from laws import *
import laws
EX=['새마을금고법','안전보건규칙','징수법','전자문서및전자거래기본법','지방공무원수당등에관한규정','공무원수당등에관한규정','폐기물관리법','공유재산법','지방교육자치법']
LAWRE='|'.join(sorted(map(re.escape,L0+EX),key=len,reverse=True))
TAIL=re.compile(r'(제\s*[\d,·~]+(?:내지\d+)?\s*항)?(본문|단서|전문|후문|전단|후단)?(제\s*[\d,·~]+(?:의\d+)?\s*호(?:의\d)?)?(본문|단서|전문|후문|전단|후단)?([가-하]목)?')
MORE=re.compile(r'(?:및|,|·|ㆍ|\.|내지|와|과|또는|부터|~|-)제\d+(?:의\d+)?(?:항|호)(?!조)(?:본문|단서)?(?:제\d+호)?(?:본문|단서)?')
CON=re.compile(r'^(?:및|,|·|ㆍ|내지|와|과|또는|~|부터|나|이나|에서|[,·]?및)?$')
BAD=re.compile(r'(취업규칙|단체협약|협약|규약|규정|조례|세칙|특수조건|계약서?|합의서?|예규|정관|요령|조항|수련계약|노사합의)\(?$')
def cites():
    out=[]; un=[]
    for i in range(613):
        s,P=stream(i); prev=None
        for m in ART.finditer(s):
            a=m.start(); e=m.end(); t=TAIL.match(s,e); e=t.end()
            while True:
                q=MORE.match(s,e)
                if not q: break
                e=q.end()
            pre=s[max(0,a-60):a]; law=None; st=a; how=''
            q=re.search(r'(구|개정|제정)?[「『]?('+LAWRE+r')[」』]?(시행령|시행규칙)?[」』]?$',pre)
            if q:
                law=q[2]; suf=q[3] or ''; st=a-(len(q[0])); old=q[1]in('구','제정')
                if old:
                    k,j=P[a-len(q[0])]; row=R[i]['rows'][k]['ch']
                    if j and re.match('[가-힣]',row[j-1][0]): 
                        gap=row[j][1][0]-row[j-1][1][2]
                        if gap<1.5: old=False; how='구?'
                if q[1] and not old: st+=len(q[1])
                law=('구 ' if old else '')+law+(' '+suf if suf else '')
            elif prev and prev['law'] and CON.match(s[prev['e']:a]): law=prev['law']; how='이음'
            elif prev and prev['law'] and re.search(r'(같은법|동법)(시행령|시행규칙)?$',pre):
                g=re.search(r'(같은법|동법)(시행령|시행규칙)?$',pre); law=re.sub(r' 시행.*','',prev['law'])+(' '+g[2] if g[2] else ''); st=a-len(g[0]); how='같은법'
            c=dict(i=i,s=st,a=a,e=e,law=law,art=int(m[1]),sub='의'+m[2] if m[2] else '',detail=re.sub(r'\s','',s[m.end():e]),how=how,pre=pre[-24:],post=s[e:e+16],bad=bool(BAD.search(pre)))
            out.append(c); prev=c
    G='근기법';N='노조법';F={}
    def A(law,t):
        for x in t.split(): F[x]=law
    A(G+' 시행령','20/7의2 110/2: 110/3: 134/17:'); A('남녀고평법','37/11'); A('고령자고용법','55/19')
    A(G,'69/17 81/24 110/2:제1항제6호 159/50 159/69 165/53 165/59 165/69 166/53 166/50 174/15 190/60 193/60 272/24 278/26 282/84 287/2 287/30 287/33 287/111 288/30 289/28 289/29 291/31 324/23 324/24 485/15 485/97')
    A('민사집행법','139/246'); A('구 새마을금고법','226/79 226/74의2 226/74의3'); A('기간제법 시행령','327/3'); A('기간제법','334/4 335/5 335/8 335/9')
    A('파견법','341/5 341/6 341/7 348/6의2'); A('구 파견법','348/6'); A('산재법','372/37'); A('산안법','378/63 379/167'); A('구 산안법','381/71 381/66의2'); A('구 안전보건규칙','381/237')
    A(N,'385/2 393/2 393/10 393/12 399/41 399/29의5 399/37 412/11 416/24의2 446/29의2 448/29의2 448/29 452/85 452/86 453/29의4 456/69 456/70 460/29 480/31 493/4 504/32 513/92 521/37 521/38 521/41 521/42 521/42의2 521/42의6 521/44 521/45 524/71 536/92 538/61의2 540/29의2 543/42 584/82 584/84 594/81 594/82 594/84 594/90 596/81')
    A('구 노조법 시행규칙','395/2'); A('구 노조법','415/24 504/35'); A('노조법 시행령','448/14의2 448/14의9 448/14의10'); A('헌법','463/119'); A('공유재산법','594/94의2 594/14 594/98 595/94의2'); A('지방교육자치법','594/20')
    used=set()
    for c in out:
        k=f"{lab(c['i'])}/{c['art']}{c['sub']}"
        if c['law'] is None:
            for kk in (k+':'+c['detail'],k):
                if kk in F: c['law']=F[kk]; c['how']='손'; used.add(kk); break
    out.append(dict(unused=set(F)-used)); return out
if __name__=='__main__':
    C=cites(); print(C.pop()); OK=[c for c in C if c['law']]; print(len(C),len(OK)); print(collections.Counter(c['law'] for c in OK))
    print('-- 뺀 것 중 규정류'); 
    for c in C:
        if not c['law']: print(f"{lab(c['i'])}/{c['art']}{c['sub']} {c['pre'][-16:]}", end=' ; ')
    print('\n-- 구');
    for c in OK:
        if c['law'].startswith('구 ') and c['how']!='손': print(lab(c['i']),c['pre'][-14:],c['law'],c['art'],end=' ; ')
    print('\n-- 이음');
    for c in OK:
        if c['how']=='이음': print(lab(c['i']),c['pre'][-14:],c['law'],c['art'],c['sub'],end=' ; ')
