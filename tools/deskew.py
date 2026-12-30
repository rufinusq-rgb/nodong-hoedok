# 기운 쪽(0.1도 이상)을 원본 PDF에서 크게 뽑아 돌리고 추가 파일 rt01..로 나눈다
import json,zipfile,io,os,cv2,numpy as np,pypdfium2 as P
from multiprocessing import Pool
F='final/노동법 교재 전체.zip'; W,H=1309,1851
S=json.load(open('spkg/skew.json')); L=[(n,s) for n,s in enumerate(S) if s[3] is not None and abs(s[3])>=.095 and 0<n<612]
_d={}
def one(t):
    n,s=t
    if not _d: _d['d']=P.PdfDocument('in/book.pdf')
    im=np.array(_d['d'][n].render(scale=2618/595).to_pil().convert('RGB').resize((2*W,2*H)))[:,:,::-1]
    M=cv2.getRotationMatrix2D((W,H),s[3],1); r=cv2.warpAffine(im,M,(2*W,2*H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    # 잘리는 가장자리의 잉크: 되돌렸을 때 화면 밖으로 나가는 자리
    m=cv2.warpAffine(np.full((2*H,2*W),255,np.uint8),M,(2*W,2*H)); back=cv2.warpAffine(m,cv2.invertAffineTransform(M),(2*W,2*H)); g=im.min(2)
    lost=int(((back<128)&(g<150)).sum())
    out=cv2.resize(r,(W,H),interpolation=cv2.INTER_AREA); ok,b=cv2.imencode('.jpg',out,[cv2.IMWRITE_JPEG_QUALITY,78]); os.makedirs('t/dsk',exist_ok=True); open(f't/dsk/{s[0]}_p{s[1]:02d}.jpg','wb').write(b.tobytes()); return (s[2],s[3],lost,len(b))
if __name__=='__main__':
    with Pool(2) as p: R=p.map(one,L,chunksize=4)
    print(len(R),'쪽', sum(r[3] for r in R)/1e6,'MB'); print('가장자리 잉크',sorted([(r[2],r[0],r[1]) for r in R if r[2]>30],reverse=True))
