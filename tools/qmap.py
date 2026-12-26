import json,re,difflib
import bookdata as BD
R=json.load(open('out_q/items.json')); W,H=595.,841.
r4=lambda v:round(v,4)
LC={}
def L(i):
    if i not in LC: LC[i]=[dict(cy=(r['y0']+r['y1'])/2,y0=r['y0'],y1=r['y1'],ch=r['ch'],t=r['t']) for r in BD.R[i]['rows'] if r['ch']]
    return LC[i]
def rects(cs):
    """cs: [(쪽, 줄번호, 글자번호)] → 쪽별 사각형"""
    out={}
    for p,l,k in cs: out.setdefault((p,l),[]).append(k)
    res={}
    for (p,l),ks in sorted(out.items()):
        ln=L(p)[l]; b=[ln['ch'][k][1] for k in range(min(ks),max(ks)+1)]; x0=min(q[0] for q in b); x1=max(q[2] for q in b)
        hh=max(11.4,min(15,ln['y1']-ln['y0'])); cy=(ln['y0']+ln['y1'])/2
        res.setdefault(p,[]).append([r4(x0/W),r4((cy-hh/2)/H),r4((x1-x0)/W),r4(hh/H)])
    return res
out=[]
if __name__=='__main__':
    low=[]
    for r in R:
        pg=r['pages']; ps=list(range(pg[0]-2,(pg[-1]-2)+1)); best=None
        for PS in (ps,ps+[ps[-1]+1],[ps[0]-1]+ps):
            st=[(p,l,k,c) for p in PS for l,ln in enumerate(L(p)) if 60<ln['cy']<745 for k,(c,b) in enumerate(ln['ch'])]
            s=''.join(x[3] for x in st); a=r['text']; mp=[None]*len(a)
            for m in difflib.SequenceMatcher(None,a,s,autojunk=False).get_matching_blocks():
                for k in range(m.size): mp[m.a+k]=m.b+k
            # 흩어져 맞은 것은 버린다: 3글자 이상 이어진 것만
            k=0
            while k<len(a):
                if mp[k] is None: k+=1; continue
                e=k
                while e+1<len(a) and mp[e+1] is not None and mp[e+1]==mp[e]+1: e+=1
                if e-k<2: 
                    for z in range(k,e+1): mp[z]=None
                k=e+1
            cov=sum(x is not None for x in mp)/len(a)
            if best is None or cov>best[0]+.02: best=(cov,mp,st,PS)
        cov,mp,st,PS=best; bl=[];bad=[]
        for x,y in r['blanks']:
            g=[mp[k] for k in range(x,y) if mp[k] is not None]
            if not g or len(g)/(y-x)<.5 or max(g)-min(g)>(y-x)*1.6+4:
                # 빈칸 양옆 글자로 끼워 맞춘다
                lft=next((mp[k] for k in range(x-1,max(-1,x-12),-1) if mp[k] is not None),None); rgt=next((mp[k] for k in range(y,min(len(mp),y+12)) if mp[k] is not None),None)
                if lft is not None and rgt is not None and 0<rgt-lft-1<=(y-x)*2+6: g=[lft+1,rgt-1]
                else: bad.append(r['text'][x:y]); continue
            a0,a1=min(g),max(g)
            bt=''.join(st[k][3] for k in range(a0,a1+1)); cut=re.search(r'\(대법원',bt)
            if cut and '대법원' not in r['text'][x:y] and cut.start()>2: a1=a0+cut.start()-1
            if mp[x] is None and x and mp[x-1] is not None and 0<a0-mp[x-1]<=6: a0=mp[x-1]+1
            if y<len(mp) and mp[y-1] is None and mp[y] is not None and 0<mp[y]-a1<=6 and '(' not in ''.join(st[k][3] for k in range(a1,mp[y])): a1=mp[y]-1
            bl.append(dict(t=r['text'][x:y],bt=''.join(st[k][3] for k in range(a0,a1+1)),r=rects([st[k][:3] for k in range(a0,a1+1)])))
        al=[m for m in mp if m is not None]; sp={}
        if al:
            for p in PS:
                ys=[L(st[m][0])[st[m][1]] for m in al if st[m][0]==p]
                if len(ys)>=8: sp[p]=[r4(min(l['y0'] for l in ys)/H-.004),r4((max(l['y1'] for l in ys)-min(l['y0'] for l in ys))/H+.008)]
        out.append(dict(no=r['no'],day=r['day'],cov=round(cov,2),blanks=bl,span=sp,bad=bad))
        if cov<.85 or bad: low.append((r['day'],r['no'],r['pages'],round(cov,2),bad))
    json.dump(out,open('in/qmap.json','w'),ensure_ascii=False)
    print('문항',len(out),'빈칸',sum(len(o['blanks']) for o in out),'못 옮김',sum(len(o['bad']) for o in out)); [print(x) for x in low]
    dif=[(o['no'],b['t'],b['bt']) for o in out for b in o['blanks'] if difflib.SequenceMatcher(None,b['t'],b['bt']).ratio()<.8]; print('글자가 다른 빈칸',len(dif)); [print(x) for x in dif[:60]]
