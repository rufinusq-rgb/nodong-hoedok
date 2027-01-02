# 목차 다시 쓰기·지나온 쪽 비우기·저장 미루기가 화면과 기록을 바꾸지 않는지. 인자: 교재를 넣은 크롬 프로필
import asyncio,sys,json,os,shutil
from playwright.async_api import async_playwright
bad=[]
def ck(n,ok,i=''):
    print('OK ' if ok else 'BAD',n,i,flush=True)
    if not ok: bad.append(n)
async def main():
    d=sys.argv[1]+'_r'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(sys.argv[1],d,ignore=shutil.ignore_patterns('Singleton*'))
    p=await async_playwright().start(); c=await p.chromium.launch_persistent_context(d,executable_path='/usr/bin/google-chrome',args=['--no-sandbox'],viewport={'width':1280,'height':800}); errs=[]
    async def op():
        n=await c.new_page(); n.on('pageerror',lambda e:errs.append(str(e))); n.on('dialog',lambda d:asyncio.ensure_future(d.accept())); await n.goto('http://localhost:8765/nodong-hoedok/app.html'); await n.wait_for_function("typeof D!=='undefined'&&D&&PG.length&&Store.mode==='db'&&has('blank')",timeout=60000); await n.wait_for_timeout(2500); return n
    n=await op(); J=n.evaluate
    await J("jumpTo(120,0)"); await n.wait_for_timeout(1500)
    # 내 기록 만들기: 빈칸 열기, 내 빈칸, 형광펜, 펜
    await J("(()=>{const i=120,r=roundOf(i);U.add.blanks.push({id:'m-zz1',p:i,rk:r.key,lp:i-r.start,r:[[.3,.5,.1,.014]],q:'me',mine:1,t:'시험'});U.add.hls.push({id:'h-zz1',c:'y',p:i,rk:r.key,lp:i-r.start,r:[[.3,.6,.1,.014]],t:'시험'});const b=blanksOf?D.blanks.find(b=>b.p===120):null;saveU();renderPage(120)})()") if await J("typeof blanksOf!=='undefined'") else await J("(()=>{const i=120,r=roundOf(i);U.add.blanks.push({id:'m-zz1',p:i,rk:r.key,lp:i-r.start,r:[[.3,.5,.1,.014]],q:'me',mine:1,t:'시험'});U.add.hls.push({id:'h-zz1',c:'y',p:i,rk:r.key,lp:i-r.start,r:[[.3,.6,.1,.014]],t:'시험'});saveU();renderPage(120)})()")
    await J("PG[120].ov.querySelector('.bl:not(.open)').click()"); await n.wait_for_timeout(500)
    H="[...PG[120].ov.children].filter(c=>c.tagName!=='CANVAS').map(c=>c.outerHTML).join('\\n')"; h0=await J(H)
    await J("async()=>{for(let i=0;i<613;i+=4){document.querySelector('#viewer').scrollTop=PG[i].box.offsetTop;await new Promise(r=>setTimeout(r,30))}}"); await n.wait_for_timeout(2500)
    ck('멀어진 쪽은 비워짐',await J("PG[120].ov.querySelectorAll('.bl').length")==0); ck('남은 쪽 수',await J("PG.filter(P=>P.ov.querySelector('.bl')).length")<=60)
    await J("jumpTo(120,0)"); await n.wait_for_timeout(1500); ck('돌아오면 똑같이 그려짐(열어 둔 빈칸 포함)',await J(H)==h0)
    T="document.querySelector('#tree').innerText.replace(/\\s+/g,' ')"
    async def tab(t): await J(f"document.querySelector('#tab{t}').click()"); await n.wait_for_timeout(350)
    await tab('Toc'); t0=await J(T)
    for t in ('St','Sc','An','Dm','St'): 
        await tab(t); ck('탭 '+t+' 맨 위부터',await J("document.querySelector('#tree').scrollTop")==0 and len(await J(T))>200)
    await tab('Toc'); ck('목차 돌아와도 같음',await J(T)==t0); ck('지금 보는 곳 표시 하나',await J("document.querySelectorAll('#tree .node.on').length")==1); ck('지금 보는 줄이 보임',await J("(()=>{const a=document.querySelector('#tree').getBoundingClientRect(),b=document.querySelector('#tree .node.on').getBoundingClientRect();return b.top>=a.top&&b.bottom<=a.bottom})()"))
    L="document.querySelectorAll('#tree .node').length"; a=await J(L); TW="[...document.querySelectorAll('#tree .node .tw')].filter(b=>b.textContent)[2].click()"; await J(TW); b=await J(L); await tab('St'); await tab('Toc'); ck('접은 것 그대로',b<a and await J(L)==b); await J(TW); ck('다시 펼침',await J(L)==a); await tab('Dm'); await tab('Toc'); ck('펼친 것 그대로',await J(L)==a)
    for w,q in (('맨 위 PART','0'),('THEME','.length>40?30:5')):
        TW=f"(()=>{{const B=[...document.querySelectorAll('#tree .node .tw')].filter(b=>b.textContent);B[{'0' if q=='0' else '30'}].click()}})()"; await J(TW); b=await J(L); await J('renderTree()'); k1=await J(L)==b; await tab('An'); await tab('Toc'); k2=await J(L)==b; await J(TW); ck(w+' 접고 다시 그려도 유지·펼치면 원래대로',b<a and k1 and k2 and await J(L)==a,(a,b))
    await J("document.querySelector('#q').value='통상임금';runSearch()"); ck('검색 결과',await J("document.querySelector('#tree').innerText.includes('통상임금')")); await J("document.querySelector('#q').value='';renderTree()"); ck('검색 지우면 목차',await J(L)==a)
    await J("document.querySelectorAll('#tree .node')[40].click()"); await n.wait_for_timeout(1200); ck('목차 눌러 이동',await J("visiblePages().length>0"))
    await J("document.querySelector('#tree .pjump button:last-child').click()"); await n.wait_for_timeout(1500); ck('PART 3 이동',await J("D.pages[visiblePages()[0]].round")>='r08',await J("D.pages[visiblePages()[0]].label"))
    await J("(()=>{document.querySelector('#tabSt').click();showStat(D.stats.find(t=>t.law==='노조법'&&t.art===81))})()"); await n.wait_for_timeout(900); ck('조문 탭에서 그 조문이 보임',await J("(()=>{const e=document.querySelector('[data-art=\"노조법|81\"]'),a=document.querySelector('#tree').getBoundingClientRect(),b=e.getBoundingClientRect();return b.top>=a.top&&b.bottom<=a.bottom})()")); await tab('Toc')
    for k in range(3): await J("document.querySelector('#zIn').click()"); await n.wait_for_timeout(60)
    await n.wait_for_timeout(800); ck('확대 뒤 펜 캔버스 크기 맞음',await J("visiblePages().every(i=>!PG[i].canvas||!PG[i].canvas.width||Math.abs(PG[i].canvas.width/PG[i].canvas.height-PG[i].box.clientWidth/PG[i].box.clientHeight)<.02)")); await J("document.querySelector('#zOut').click();document.querySelector('#zOut').click();document.querySelector('#zOut').click()")
    # 기록이 무거울 때 연달아 누르고 바로 닫아도 남는지
    await J("(()=>{for(const k of Object.keys(DEFKEY={u:1}));Store.pc=new Proxy({}, {get:()=>50,set:()=>true})})()")
    ids=await J("(()=>{const o=[];D.blanks.filter(b=>b.q==='bk').slice(0,12).forEach((b,k)=>{U.res[b.id]={ok:1,ng:0,last:'ok',t:Date.now(),lastT:Date.now()};saveU('res');o.push(b.id)});return o})()"); await n.close(run_before_unload=False)
    n=await op(); r=json.loads(await n.evaluate("JSON.stringify([U.res,U.add.blanks.map(b=>b.id),U.add.hls.map(b=>b.id)])")); ck('누르자마자 닫아도 채점 12개 남음',all(i in r[0] for i in ids)); ck('내 빈칸·형광펜 남음','m-zz1' in r[1] and 'h-zz1' in r[2]); ck('오류 없음',not errs,errs[:3]); print('실패',bad,flush=True); os._exit(0)
async def safe():
    try: await main()
    except BaseException as e: print('BAD 예외',str(e)[:700],flush=True); os._exit(1)
asyncio.run(safe())
