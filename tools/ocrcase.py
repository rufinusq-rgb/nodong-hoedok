import json,zipfile,io,re,os
os.environ['OMP_THREAD_LIMIT']='1'
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
import pytesseract,glob
from cases import cases
from laws import R,lab,rowrect,stream
z=zipfile.ZipFile('final/노동법 교재 전체.zip'); pos={}
for k in range(1,13):
    j=json.loads(z.read(f'data/r{k:02d}.json'))
    for p in j['pages']: pos[int(p['label'])]=(f'r{k:02d}',p['i'])
C=cases(); out=[];c={}
for o in C:
    s,P=stream(o['i']); seg={}
    for k,j in P[o['s']:o['e']]: seg.setdefault(k,[]).append(j)
    rs=[rowrect(R[o['i']]['rows'][k],R[o['i']]['rows'][k]['ch'][min(js)][1][0],R[o['i']]['rows'][k]['ch'][max(js)][1][2]) for k,js in seg.items()]
    o['rk'],o['p']=pos[lab(o['i'])]; o['r']=rs
ims=[]
for o in C:
    key=(o['rk'],o['p'])
    if key not in c: c={key:Image.open(io.BytesIO(z.read(f"pages/{o['rk']}/p{o['p']:02d}.jpg"))).convert('RGB')}
    g=c[key];W,H=g.size;Q=[g.crop((int(r[0]*W-3),int(r[1]*H-3),int((r[0]+r[2])*W+3),int((r[1]+r[3])*H+3))) for r in o['r']]
    im=Image.new('RGB',(sum(q.width for q in Q)+30,max(q.height for q in Q)+16),'white');x=15
    for q in Q: im.paste(q,(x,8));x+=q.width
    ims.append(im)
f=lambda im:re.sub(r'\s','',pytesseract.image_to_string(im.resize((im.width*3,im.height*3),Image.LANCZOS).convert('L'),lang='kor+eng',config='--psm 7'))
with ThreadPoolExecutor(3) as ex: T=list(ex.map(f,ims))
json.dump(C,open('spkg/cases.json','w'),ensure_ascii=False)
dg=lambda s:re.findall(r'\d+',s)
D=[(k,t) for k,(o,t) in enumerate(zip(C,T)) if dg(o['no'])!=dg(t)[-len(dg(o['no'])):]]
# 같은 번호가 다른 곳에서 맞게 읽혔으면 믿는다
ok={o['no'] for k,o in enumerate(C) if k not in {d[0] for d in D}}
E=[d for d in D if C[d[0]]['no'] not in ok]; print(len(C),len(D),len(E))
ft=ImageFont.truetype([x for x in glob.glob('/usr/share/fonts/**/*',recursive=True) if 'CJK' in x and x.endswith(('.ttc','.otf'))][0],17)
im=Image.new('RGB',(1900,(len(E)+4)//5*36),'white');d=ImageDraw.Draw(im)
for n,(k,t) in enumerate(E):
    X=n%5*380;Y=n//5*36;d.text((X+2,Y+6),f"{k} {C[k]['no']}",fill='blue',font=ft);q=ims[k];im.paste(q.resize((min(190,q.width),int(q.height*min(190,q.width)/q.width))),(X+185,Y))
im.save('t/ocr/case.png')
