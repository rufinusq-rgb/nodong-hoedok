from bookdata import *
H=final_heads(); HP=[(h['p'],h['y'],h) for h in H if h['lv']>=2 and h['y']>0]; B=boxes(H)
def sec(p,y):
    s=None
    for a in HP:
        if (a[0],a[1]-6)<=(p,y): s=a
        else: break
    bx=[b for b in B if b['p']==p and b['y']-8<=y] ; 
    if bx and (s is None or (bx[-1]['p'],bx[-1]['y'])>(s[0],s[1])): return ('box',p,bx[-1]['y'],bx[-1]['title'])
    return ('h',s[0],s[1],s[2]['t'])
def groups():
    G={}
    for p in sorted(HL):
        for k,a,b in snap(p,('sky',)):
            r=R[p]['rows'][k]; y=(r['y0']+r['y1'])/2; s=sec(p,y); G.setdefault(s,[]).append((p,k,a,b,''.join(c[0] for c in r['ch'][a:b])))
    BL={}
    for p in INK:
        for m in INK[p]:
            y=(m['r'][1]+m['r'][3])/2; s=sec(p,y); BL[s]=BL.get(s,0)+1
    return G,BL
if __name__=='__main__':
    G,BL=groups(); print(len(G),'묶음')
    for s,g in G.items(): print(lab(s[1]),s[0],s[3][:30],'| 파랑',BL.get(s,0),'|',' '.join(x[4] for x in g))
    print('파란 글씨만 있는 곳',[(lab(s[1]),s[3][:18],n) for s,n in BL.items() if s not in G and n>=6])
