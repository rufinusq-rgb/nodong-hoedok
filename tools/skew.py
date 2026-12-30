import zipfile,json,cv2,numpy as np
from concurrent.futures import ProcessPoolExecutor
F='final/노동법 교재 전체.zip'
def ang(t):
    rk,p,l=t; g=cv2.imdecode(np.frombuffer(zipfile.ZipFile(F).read(f'pages/{rk}/p{p:02d}.jpg'),np.uint8),0)
    b=(g<110).astype(np.uint8)*255; h,w=b.shape; b[:int(h*.08)]=0; b[int(h*.92):]=0; b[:,:int(w*.1)]=0; b[:,int(w*.9):]=0
    if (b>0).sum()<4000: return (l,None,0)
    def sc(a):
        M=cv2.getRotationMatrix2D((w/2,h/2),a,1); r=cv2.warpAffine(b,M,(w,h),flags=cv2.INTER_LINEAR).sum(1,dtype=np.float64); return ((r[1:]-r[:-1])**2).sum()
    A=np.arange(-2.5,2.51,.1); S=[sc(a) for a in A]; a0=A[int(np.argmax(S))]; B=np.arange(a0-.12,a0+.121,.02); T=[sc(a) for a in B]; a=B[int(np.argmax(T))]
    return (l,round(float(a),2),round(max(T)/np.median(S),2))
if __name__=='__main__':
    z=zipfile.ZipFile(F); L=[]
    for k in range(1,13):
        for p in json.loads(z.read(f'data/r{k:02d}.json'))['pages']: L.append((f'r{k:02d}',p['i'],int(p['label'])))
    with ProcessPoolExecutor(2) as ex: R=list(ex.map(ang,L,chunksize=10))
    json.dump([[*t,r[1],r[2]] for t,r in zip(L,R)],open('spkg/skew.json','w'))
    V=np.array([r[1] for r in R if r[1] is not None]); print(len(R),'잰 쪽',len(V)); 
    for t in (.1,.2,.3,.5,.8,1,1.5): print(t,int((abs(V)>=t).sum()))
    print(sorted([(abs(r[1]),r[0],r[1],r[2]) for r in R if r[1] is not None],reverse=True)[:30])
