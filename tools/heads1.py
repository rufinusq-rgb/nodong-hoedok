import pymupdf,json,re,sys,numpy as np,pypdfium2 as P
from multiprocessing import Pool
S=1309/595
_D={}
def work(i):
    if not _D: _D['d']=pymupdf.open('in/book.pdf'); _D['q']=P.PdfDocument('in/book.pdf')
    p=_D['d'][i]; q=_D['q']
    im=np.asarray(q[i].render(scale=S,draw_annots=False).to_pil().convert('RGB')).astype(np.int16)
    R,G,B=im[...,0],im[...,1],im[...,2]; org=(R>190)&(G>35)&(G<175)&(B<125)&(R-B>95)&(R-G>50); drk=(R<120)&(G<120)&(B<120)
    for a in list(p.annots() or []): p.delete_annot(a)   # 직접 타자로 넣은 메모 글자가 본문 줄에 섞이지 않게
    fr=[]
    for b in p.get_text('rawdict',flags=pymupdf.TEXT_PRESERVE_WHITESPACE)['blocks']:
        for l in b.get('lines',[]):
            ch=[(c['c'],[round(v,2) for v in c['bbox']]) for s in l['spans'] for c in s['chars'] if c['c'].strip() and ord(c['c'])!=0x200b]
            if ch: fr.append(dict(ch=ch,x0=min(c[1][0] for c in ch),x1=max(c[1][2] for c in ch),y0=l['bbox'][1],y1=l['bbox'][3],t=''.join(c['c'] for s in l['spans'] for c in s['chars'])))
    fr.sort(key=lambda f:(f['y0']+f['y1'])/2); rows=[]
    for f in fr:
        cy=(f['y0']+f['y1'])/2
        if rows and abs(rows[-1]['cy']-cy)<4.5: rows[-1]['f'].append(f)
        else: rows.append(dict(cy=cy,f=[f]))
    out=[]
    for r in rows:
        r['f'].sort(key=lambda f:f['x0']); y0=min(f['y0'] for f in r['f']); y1=max(f['y1'] for f in r['f']); x0=r['f'][0]['x0']; x1=max(f['x1'] for f in r['f'])
        a,b,c,e=[int(round(v*S)) for v in (y0,y1,x0,x1)]; sb=org[a:b,c:e]; sd=drk[a:b,c:e]; no,nd=int(sb.sum()),int(sd.sum())
        # 왼쪽 주황 번호 상자
        l0=max(0,int((x0-34)*S)); box=org[a:b,l0:c+int(6*S)]; bx=int(box.sum())/(max(1,b-a)*20*S)
        out.append(dict(p=i,x0=round(x0,1),x1=round(x1,1),y0=round(y0,1),y1=round(y1,1),t=' '.join(f['t'].strip() for f in r['f']),o=round(no/(no+nd+1),2),dens=round((no+nd)/max(1,(x1-x0)*(y1-y0)*S*S),3),box=round(bx,2),ch=[c for f in r['f'] for c in f['ch']]))
    # 왼쪽 여백 근처의 꽉 찬 주황 상자(Ⅰ 상자): 가로 15~32pt, 세로 12~22pt
    m=org[:, int(40*S):int(140*S)]
    rr=[]
    for y in range(int(70*S),int(760*S)):
        w=m[y]; 
        if w.sum()>=11*S:
            xs=np.where(w)[0]; rr.append((y,xs[0]/S+40,xs[-1]/S+40,w.sum()/S))
    grp=[]
    for t in rr:
        if grp and t[0]-grp[-1][-1][0]<=2: grp[-1].append(t)
        else: grp.append([t])
    bx=[(round(g[0][0]/S,1),round(g[-1][0]/S,1),round(float(np.median([t[1] for t in g])),1),round(float(np.median([t[2] for t in g])),1)) for g in grp if 9<(g[-1][0]-g[0][0])/S]
    return dict(p=i,rows=out,bx=bx)
if __name__=='__main__':
    with Pool(2) as po: R=po.map(work,range(613),chunksize=20)
    json.dump(R,open('in/rows.json','w'),ensure_ascii=False)
