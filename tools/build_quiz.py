import json,os,shutil,zipfile
from build_zip import RN,ST,rnd,ix,lab
Q=json.load(open('out_q/items.json')); MP={o['no']:o for o in json.load(open('in/qmap.json'))}
shutil.rmtree('qpkg',ignore_errors=True); os.makedirs('qpkg/data/quiz'); nb=ns=0
for day in range(1,27):
    id=f'q{day:02d}'; os.makedirs(f'qpkg/quiz/{id}'); its=[];bl=[];sp=[]
    for n,r in enumerate([r for r in Q if r['day']==day],1):
        for k in('ask','ans'): shutil.copy(f"out_q/{id}/{r[k]['img']}",f'qpkg/quiz/{id}/')
        its.append(dict(q=n,no=r['no'],type=(r.get('title') or r['theme'])[:28],ask=[r['ask']],ans=[r['ans']])); m=MP[r['no']]
        for b in m['blanks']:
            ps=sorted(int(p) for p in b['r'])
            for p in ps:
                k=rnd(p); nb+=1; bl.append(dict(id=f'{id}-{len(bl)+1:03d}',rk=RN[k][0],q=n,p=p-ST[k],r=b['r'][p] if p in b['r'] else b['r'][str(p)],k=b['r'][p] if p in b['r'] else b['r'][str(p)],chk=False,note=''))
        for p,(y,h) in m['span'].items(): p=int(p); k=rnd(p); sp.append(dict(rk=RN[k][0],q=n,p=p-ST[k],y=y,h=h)); ns+=1
    json.dump(dict(v=1,id=id,qbase=100000+day*1000,quiz=dict(title='암기 기본판례',part=f'{day}회차',range=f'GS0기 {day}회차 과제·테스트',items=its),blanks=bl,qspans=sp),open(f'qpkg/data/quiz/{id}.json','w'),ensure_ascii=False,separators=(',',':'))
print('빈칸',nb,'범위',ns)
def z(out,root):
    with zipfile.ZipFile(out,'w',zipfile.ZIP_STORED) as f:
        for a,_,fs in os.walk(root):
            for x in sorted(fs): f.write(os.path.join(a,x),os.path.relpath(os.path.join(a,x),root))
    print(out,os.path.getsize(out)//1024,'KB')
shutil.rmtree('final',ignore_errors=True); os.makedirs('final')
z('final/쪽지시험 1-26회차.zip','qpkg')
for rk,_,rg in RN: z(f'final/교재_{rk}.zip',f'pkg/{rk}')
