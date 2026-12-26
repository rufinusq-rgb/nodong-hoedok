# 가짜 교재 묶음(교재 내용 없음). 노동법: r01 60쪽 + r02 640쪽(합 700쪽), 인사: r01 12쪽. 인자: 출력 폴더
import json,zipfile,io,sys
from PIL import Image
O=sys.argv[1]
b=io.BytesIO(); Image.new('RGB',(400,566),'white').save(b,'JPEG'); J=b.getvalue()
TX=['근로자는임금을목적으로사업에','근로를제공하는사람을말한다','실질에있어사용종속관계를본다']
def book(rk,first,n,rng,theme0,part):
    heads=[];blanks=[];search=[];words={};stats=[];dm=[];sch=[]
    def H(p,lv,t,y):
        heads.append(dict(id='h%04d'%len(heads),p=p,lv=lv,t=t,x=.12,y=y,w=0 if lv<1 else .3,h=.015))
    if part: H(0,0,part,.02)
    th=theme0
    for i in range(n):
        if i%12==0:
            H(i,1,f'THEME {th:02d} 시험용 주제 {th}',.05)
            if th%4==0: H(i,2,f'THEME {th:02d}-1 세부 하나',.08)
            H(i,3,'Ⅰ. 의의',.12); H(i,3,'Ⅱ. 요건',.2); H(i,4,'1. 원칙',.25); H(i,5,'(1) 판단기준',.3); H(i,6,'1) 실질',.35); H(i,7,'(가) 업무 내용',.4); H(i,7,'(나) 지휘 감독',.45); H(i,4,'2. 예외',.5)
        if i%12==6:
            if th%4==0: H(i,2,f'THEME {th:02d}-2 세부 둘',.08); H(i,3,'Ⅰ. 개념',.12)
            H(i,3,'Ⅲ. 효과',.2) if th%4 else H(i,3,'Ⅱ. 효과',.2)
        if i%12==11: th+=1
        W=[]
        for k in range(20):
            y=.55+k*.018; t=TX[k%3]; w=len(t)*.025
            search.append([i,.12,round(y,4),round(w,4),.013,t])
            for a in range(0,len(t),4):
                g=t[a:a+4]; xs=[round(.12+(a+c)*.025,4) for c in range(len(g)+1)]
                W.append([xs[0],round(y,4),round(xs[-1]-xs[0],4),.013,f'0-{k}',xs])
        words[str(i)]=W
        for k in range(3):
            r=[[W[k*5][0],W[k*5][1],W[k*5][2],.013]]
            z=dict(id=f'b{int(rk[1:])}-{len(blanks)+1:04d}',q='bk',p=i,r=r,k=r,chk=False,note='')
            if k==2: z['a']=1
            blanks.append(z)
        if i%20==3: stats.append(dict(id=f's{i}',p=i,law='근로기준법',art=11+i%30,sub='',detail='①',r=[[.5,.7,.1,.013]]))
        if i%30==5: dm.append(dict(id=f'dd{i}',p=i,t=[dict(p=i,r=[.12+c*.025,.55+c*.018,.025,.013]) for c in range(3)],ans=[]))
    sch=[dict(g='A급 판례',s='',items=[dict(n='시험 판례 '+rk,k='A급',t='결론 문장',p=[2])])]
    d=dict(round=rk,title=f'묶음 {int(rk[1:])}',range=rng,exam='',pages=[dict(i=i,label=str(first+i),w=595,h=841,tl=.12) for i in range(n)],heads=heads,blanks=blanks,links=[],dumunja=dm,search=search,clues=[],maps={},stats=stats,caseMarks=[],proseMarks=[],scholars=sch)
    return d,words
def wr(fn,rk,d,w,n):
    with zipfile.ZipFile(f'{O}/{fn}','w') as z:
        z.writestr(f'data/{rk}.json',json.dumps(d,ensure_ascii=False)); z.writestr(f'data/{rk}_words.json',json.dumps(w))
        for i in range(n): z.writestr(f'pages/{rk}/p{i:02d}.jpg',J)
d,w=book('r01',5,60,'THEME 01~05 (5 ~ 64쪽)',1,'PART 1 노동법 총론'); wr('nd_r01.zip','r01',d,w,60)
d,w=book('r02',65,640,'THEME 06~58 (65 ~ 704쪽)',6,'PART 2 개별적 근로관계법'); wr('nd_r02.zip','r02',d,w,640)
d,w=book('r01',5,12,'제1편 (5 ~ 16쪽)',1,'제1편 인사 시험'); d['title']='인사 시험본'; wr('in_r01.zip','r01',d,w,12)
print('ok')
