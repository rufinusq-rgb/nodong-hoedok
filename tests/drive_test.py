# 구글 서버를 흉내 내어 PC → 드라이브 → 태블릿을 처음부터 끝까지 돌린다. 인자: 「노동법 교재 전체.zip」(조문 포함), 「판례 조문 훈련.zip」
import asyncio,sys,json,re,urllib.parse,zipfile,tempfile,os,datetime
from playwright.async_api import async_playwright
Z,S=sys.argv[1:3]; N='http://localhost:8765/nodong-hoedok/'; bad=[]
def ck(n,ok,i=''):
    print('OK ' if ok else 'BAD',n,i)
    if not ok: bad.append(n)
class G:
    def __init__(s): s.f={}; s.n=0; s.up={}; s.t=0; s.unk=[]
    def now(s): return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3]+'Z'
    def put(s,meta,body,id=None):
        if not id: s.n+=1; id='F%d'%s.n; s.f[id]={'id':id,'name':meta['name'],'parents':meta.get('parents',[]),'mime':meta.get('mimeType','')}
        s.f[id].update(body=body,size=str(len(body)),modifiedTime=s.now()); return id
    async def h(s,route):
        r=route.request; u=urllib.parse.urlparse(r.url); q=dict(urllib.parse.parse_qsl(u.query)); H={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*','access-control-expose-headers':'Location'}
        async def js(o,**k): await route.fulfill(status=200,headers={**H,'content-type':'application/json',**k},body=json.dumps(o))
        if r.method=='OPTIONS': return await route.fulfill(status=204,headers=H)
        if u.netloc=='accounts.google.com': return await route.fulfill(status=200,content_type='text/javascript',body="window.google={accounts:{oauth2:{initTokenClient:o=>({requestAccessToken(){setTimeout(()=>o.callback({access_token:'T',expires_in:3600}),30)}})}}}")
        b=r.post_data_buffer or b''; m=re.search(r'/files/([^/?]+)',u.path)
        if u.path.startswith('/upload/session/'):
            k=u.path.split('/')[-1]; meta,id=s.up.pop(k); return await js({'id':s.put(meta,b,id)})
        if u.path.startswith('/upload/'):
            if q['uploadType']=='resumable': s.t+=1; s.up[str(s.t)]=(json.loads(b or b'{}'),m and m[1]); return await js({},Location=f'https://www.googleapis.com/upload/session/{s.t}')
            if q['uploadType']=='media': return await js({'id':s.put({},b,m[1])})
            p=b.split(b'\r\n\r\n',2); return await js({'id':s.put(json.loads(p[1].split(b'\r\n--')[0]),p[2].rsplit(b'\r\n--',1)[0])})
        if m and q.get('alt')=='media': return await route.fulfill(status=200,headers=H,body=s.f[m[1]]['body'])
        if r.method=='POST': return await js({'id':s.put(json.loads(b),b'')})
        qs=q.get('q',''); L=list(s.f.values()); a=re.search(r"name='((?:[^'\\]|\\.)*)'",qs); c=re.search(r"name contains '([^']*)'",qs); p=re.search(r"'([^']+)' in parents",qs)
        if a: L=[x for x in L if x['name']==a[1]]
        if c: L=[x for x in L if x['name'].startswith(c[1])]
        if p: L=[x for x in L if p[1] in x['parents']]
        if 'folder' in qs: L=[x for x in L if 'folder' in x['mime']]
        await js({'files':[{k:x[k] for k in('id','name','size','modifiedTime')} for x in L]})
READY="typeof D!=='undefined'&&D&&PG.length&&Store.mode==='db'&&has('blank')"
async def main():
    g=G(); d=tempfile.mkdtemp(); old=d+'/old.zip'
    with zipfile.ZipFile(Z) as a, zipfile.ZipFile(old,'w') as o:
        for i in a.infolist():
            if 'st1' not in i.filename and 'tr1' not in i.filename: o.writestr(i,a.read(i.filename))
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); er=[]
        async def dev(w,h,t):
            c=await b.new_context(viewport={'width':w,'height':h},has_touch=t); await c.route(re.compile(r'https://(www\.googleapis|accounts\.google)\.com/'),g.h); n=await c.new_page(); n.on('pageerror',lambda e:er.append(str(e))); n.on('dialog',lambda x:asyncio.ensure_future(x.accept())); return c,n
        async def log(n,t,k=1,ms=300000): await n.wait_for_function("([t,k])=>document.querySelector('#log').textContent.split(t).length>k",arg=[t,k],timeout=ms)
        # PC: 연결 → 예전 zip → 조문 zip
        c,n=await dev(1400,1000,False); await n.goto(N+'index.html#stay'); await n.wait_for_timeout(800); await n.click('#drBtn'); await n.wait_for_timeout(1200); ck('PC 드라이브 연결',await n.inner_text('#drSt')=='연결됨')
        await n.set_input_files('#zipIn',old); await log(n,'드라이브 보관 완료',13); await n.wait_for_timeout(1000)
        await n.set_input_files('#zipIn',S); await log(n,'st1'); await n.wait_for_timeout(2500); nm=sorted(x['name'] for x in g.f.values()); ck('드라이브에 교재 12개·쪽지 26개·조문',sum(x.startswith('교재_') for x in nm)==12 and sum(x.startswith('쪽지_q') for x in nm)==26 and '쪽지_st1.zip' in nm and '쪽지_tr1.zip' in nm,len(nm))
        ck('PC 줄마다 보관됨',(await n.inner_text('#ctRows')).count('드라이브 보관됨')==12)
        await n.click('#go'); await n.wait_for_function(READY,timeout=60000); await n.wait_for_timeout(4500); ck('PC 조문·판례',await n.evaluate('[D.stats.length,D.boxes.length,D.cases.length].join()')=='1048,118,1442')
        MK="""(t)=>{const i=300,q=roundOf(i),b={p:i,rk:q.key,lp:i-q.start,r:[[.3,.3,.1,.02]]};U.add.blanks.push({id:'m-'+t,q:'me',mine:1,...b});U.add.hls.push({id:'h-'+t,c:'y',...b});note(i).memos.push({id:'e'+t,x:.1,y:.1,w:.2,h:.1,t:'메모 '+t,m:Date.now()});saveNote(i);saveU();judge(D.blanks[t==='pc'?0:1].id,'ok',true);trOpen('case','quiz');TRV.i=t==='pc'?3:4;trMark(trList()[TRV.i],'ng');trClose()}"""
        await n.evaluate(MK,'pc'); await n.wait_for_function("document.querySelector('#cloudPill').textContent.includes('저장됨')&&!document.querySelector('#cloudPill').textContent.includes('곧')",timeout=30000); await n.wait_for_timeout(1500)
        lat=lambda:json.loads(next(x for x in g.f.values() if x['name']=='기록_최신.json')['body']); ck('PC 기록이 드라이브에','m-pc' in json.dumps(lat()) and '메모 pc' in json.dumps(lat(),ensure_ascii=False))
        # 태블릿: 연결 → 드라이브에서 받기 12번
        c2,t=await dev(1280,800,True); await t.goto(N+'index.html#stay'); await t.wait_for_timeout(800); await t.click('#drBtn'); await log(t,'쪽지시험 28개'); await t.wait_for_timeout(800)
        for k in range(12): await t.locator("#ctRows button:has-text('드라이브에서 받기')").first.click(); await log(t,'준비 완료',k+1); await t.wait_for_timeout(300)
        ck('태블릿 교재 준비됨',await t.inner_text('#ctSt')=='준비됨'); await t.click('#go'); await t.wait_for_function(READY,timeout=60000); await t.wait_for_timeout(4500)
        ID="()=>JSON.stringify([D.pages.length,D.stats.length,D.quiz.items.length,U.add.blanks.map(b=>b.id).sort(),U.add.hls.map(b=>b.id).sort(),(NOTES['p'+sk(300)]||{memos:[]}).memos.map(m=>m.t).sort(),Object.keys(U.res).length,Object.keys(U.tr||{}).length])"
        r=json.loads(await t.evaluate(ID)); ck('태블릿에 교재·조문·기록 그대로',r==[613,1048,89,['m-pc'],['h-pc'],['메모 pc'],1,1],r)
        # 태블릿에서 쓰고 PC로
        await t.evaluate(MK,'tab'); await t.wait_for_timeout(9000); ck('태블릿 기록이 드라이브에','m-tab' in json.dumps(lat()))
        await t.close(); await n.goto(N+'index.html'); await n.wait_for_url('**/app.html',timeout=60000); await n.wait_for_function(READY,timeout=60000); await n.wait_for_timeout(4500)
        r=json.loads(await n.evaluate(ID)); ck('PC가 태블릿 기록을 받음',r==[613,1048,89,['m-pc','m-tab'],['h-pc','h-tab'],['메모 pc','메모 tab'],2,2],r)
        # 다시 열어도 그대로, 인터넷 끊겨도 열림
        await c.set_offline(True); await n.goto(N+'app.html'); await n.wait_for_function(READY,timeout=60000); await n.wait_for_timeout(3000); ck('인터넷 없이도 그대로',json.loads(await n.evaluate(ID))==r); await n.evaluate("jumpTo(300,0)"); await n.wait_for_timeout(1500); ck('인터넷 없이 쪽 그림',await n.evaluate("PG[300].img.naturalWidth>0"))
        # 교재를 먼저 넣고 나중에 연결, 올라가는 도중 회독 시작 → 회독 화면에서 이어 올림, 같은 파일이 두 번 생기지 않음
        await c.close(); g.f.clear(); g.n=0; c3,m=await dev(1400,1000,False); await m.goto(N+'index.html#stay'); await m.wait_for_timeout(500); await m.set_input_files('#zipIn',Z); await log(m,'tr1'); await m.wait_for_timeout(1200)
        await m.click('#drBtn'); await m.wait_for_timeout(2500); k0=sum(x['name'].startswith('교재_') for x in g.f.values()); m2=await c3.new_page(); await m2.goto(N+'index.html#stay'); await m2.wait_for_timeout(300); await m.click('#go'); await m.wait_for_function(READY,timeout=60000); await m2.close()
        cnt=lambda:sum(x['name'].startswith('교재_') for x in g.f.values())
        for _ in range(150):
            if cnt()>=12 and sum(x['name'].startswith('쪽지_') for x in g.f.values())>=28: break
            await m.wait_for_timeout(1000)
        await m.wait_for_timeout(3000); nm=[x['name'] for x in g.f.values() if x['name'][:3] in('교재_','쪽지_')]; ck('떠나도 이어서 다 올라감',cnt()==12 and k0<12,(k0,cnt())); ck('같은 파일이 두 번 없음',len(nm)==len(set(nm))==40,len(nm))
        ck('오류 없음',not er,er[:3]); print('실패',bad); await b.close()
asyncio.run(main())
