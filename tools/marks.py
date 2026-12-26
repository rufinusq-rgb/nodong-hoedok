import pymupdf,json,re
from collections import Counter,defaultdict
d=pymupdf.open('in/book.pdf'); M=[];lab={}
NM={(0.97,0.71,0.0):'y',(0.43,0.83,0.0):'lime',(0.2,0.77,1.0):'sky',(1.0,0.65,0.85):'pink',(0.43,0.45,0.47):'gray',(0.14,0.19,0.91):'blue',(0.0,0.27,0.82):'blue2',(0.0,0.71,0.29):'green',(0.88,0.13,0.13):'red',(0.0,0.0,0.0):'black',(0.71,0.13,0.88):'purple'}
for i,p in enumerate(d):
    T=p.transformation_matrix
    for a in p.annots() or []:
        c=tuple(round(x,2) for x in (a.colors['stroke'] or a.colors['fill'] or [])); op=round(a.opacity,2)
        v=a.vertices if a.type[1]=='Ink' else None
        pts=[[ [round(x,1) for x in (pymupdf.Point(q))] for q in s] for s in v] if v else None
        r=a.rect
        M.append(dict(p=i,ty=a.type[1],c=NM.get(c,str(c)),o=op,w=round((a.border or {}).get('width',0),1),r=[round(x,1) for x in r],pts=pts,t=(a.info.get('content') or '')[:300]))
    for b in p.get_text('blocks'):
        if b[1]>735:
            for m in re.finditer(r'(?<!\d)(\d{1,3})(?!\d)',b[4]): lab.setdefault(i,[]).append(int(m[1]))
json.dump(M,open('in/marks.json','w'))
bad=[i for i in range(len(d)) if i+1 not in lab.get(i,[])]; print('쪽번호 = 순번+1 아닌 곳',len(bad),[(i,lab.get(i)) for i in bad][:60])
H=[m for m in M if m['o']==0.6 or (m['c']=='gray' and m['o']==0.3)]
print(Counter((m['c'],m['w']) for m in H).most_common(25))
P=defaultdict(Counter)
for m in H: P[m['p']][m['c']]+=1
for c in ('y','lime','sky','pink'): print(c,'쪽수',sum(1 for p in P if P[p][c]),'많은 쪽',[(p+1,P[p][c]) for p in sorted(P,key=lambda p:-P[p][c])[:14]])
print('lime',[(m['p']+1,m['r']) for m in H if m['c']=='lime'][:40])
print(Counter(m['ty'] for m in M if m['t']),[ (m['p']+1,m['ty'],m['t'][:50]) for m in M if m['ty'] in('FreeText',)][:12])
