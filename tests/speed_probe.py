import asyncio,sys,json
from playwright.async_api import async_playwright
N='http://localhost:8765/nodong-hoedok/'
HEAVY="""(()=>{ // 오래 쓴 상태: 내 빈칸 900, 형광펜 1500, 채점 2500, 펜 필기 200쪽
 let s=1;const R=()=>(s=(s*16807)%2147483647)/2147483647;const rk=D.rounds;
 const at=()=>{const p=Math.floor(R()*D.pages.length),r=roundOf(p);return{p,rk:r.key,lp:p-r.start}};
 for(let k=0;k<900;k++){const a=at();U.add.blanks.push({id:'m-t'+k,...a,r:[[.2+R()*.4,.1+R()*.8,.1,.014]],q:'me',mine:1,t:'시험'})}
 for(let k=0;k<1500;k++){const a=at();U.add.hls.push({id:'h-t'+k,...a,c:'ygvpob'[k%6],r:[[.2+R()*.4,.1+R()*.8,.2,.014],[.2,.1+R()*.8,.2,.014]],t:'시험 형광펜 글자'})}
 D.blanks.slice(0,2500).forEach((b,k)=>U.res[b.id]={ok:1+k%3,ng:k%2,last:k%2?'ng':'ok',t:1e12,lastT:1e12});
 for(let k=0;k<200;k++){const i=k*3,n=note(i);for(let j=0;j<40;j++){const x=R()*.7+.1,y=R()*.8+.1;n.strokes.push({c:'#c62828',w:2.2,a:1,p:Array.from({length:40},(_,q)=>[+(x+q*.004).toFixed(4),+(y+Math.sin(q/3)*.01).toFixed(4)])})}}
 DATAV++;})()"""
OP="""async(f)=>{const L=[];const po=new PerformanceObserver(l=>l.getEntries().forEach(e=>L.push(e.duration)));po.observe({entryTypes:['longtask']});
 const t=performance.now();await (0,eval)('('+f+')')();const js=performance.now()-t;await new Promise(r=>requestAnimationFrame(()=>setTimeout(r,0)));const pa=performance.now()-t;await new Promise(r=>setTimeout(r,900));po.disconnect();
 return [Math.round(js),Math.round(pa),Math.round(L.reduce((a,b)=>a+b,0))]}"""
SC="""async([px,ms,n])=>{const v=document.querySelector('#viewer');const fr=[];let last=performance.now(),run=true;const loop=()=>{const x=performance.now();fr.push(x-last);last=x;if(run)requestAnimationFrame(loop)};requestAnimationFrame(loop);
 for(let k=0;k<n;k++){v.scrollTop+=px;await new Promise(r=>setTimeout(r,ms))}await new Promise(r=>setTimeout(r,900));run=false;const tot=fr.reduce((a,b)=>a+b,0);const s=fr.slice().sort((a,b)=>a-b);
 return {fps:Math.round(1000*fr.length/tot),p95:Math.round(s[Math.floor(s.length*.95)]),max:Math.round(s[s.length-1]),over50:fr.filter(x=>x>50).length,over100:fr.filter(x=>x>100).length}}"""
async def main():
    p=await async_playwright().start()
    if p:
        c=await p.chromium.launch_persistent_context(sys.argv[1],executable_path='/usr/bin/google-chrome',args=['--no-sandbox'],viewport={'width':1280,'height':800},device_scale_factor=2,has_touch=True)
        n=await c.new_page(); errs=[]; n.on('pageerror',lambda e:errs.append(str(e))); n.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        cdp=await c.new_cdp_session(n); await cdp.send('Emulation.setCPUThrottlingRate',{'rate':4}); await cdp.send('Performance.enable')
        await n.goto(N+'app.html'); await n.wait_for_function("typeof D!=='undefined'&&D&&PG.length&&has('blank')&&document.querySelectorAll('#tree .node').length>100",timeout=120000)
        print('열기 ms',await n.evaluate("Math.round(performance.now())")); await n.wait_for_timeout(5000)
        # 기기 저장은 막고(시험 기록이 프로필에 안 남게) 저장 계산은 그대로 둔다
        await n.evaluate("Store.ref=k=>({path:'x/'+k,set:async v=>{JSON.parse(JSON.stringify(v))},get:async()=>({exists:false})})")
        await n.evaluate(HEAVY); await n.evaluate("renderAll();renderTree();updateSub()"); await n.wait_for_timeout(2500)
        async def op(name,f): 
            r=[]
            for _ in range(3): r.append(await n.evaluate(OP,f)); 
            r.sort(key=lambda x:x[1]); print(f'{name:18} 계산 {r[1][0]:5} 화면까지 {r[1][1]:5} 멈춤합 {r[1][2]:5}')
        await n.evaluate("jumpTo(120,0)"); await n.wait_for_timeout(1500)
        print('느린 넘기기',await n.evaluate(SC,[60,16,150])); M=lambda:cdp.send('Performance.getMetrics'); a={x['name']:x['value'] for x in (await M())['metrics']}; print('빠른 넘기기',await n.evaluate(SC,[500,16,120])); b={x['name']:x['value'] for x in (await M())['metrics']}; print('  그동안 쓴 시간(초)',{k:round(b[k]-a[k],2) for k in ('Timestamp','TaskDuration','ScriptDuration','LayoutDuration','RecalcStyleDuration')})
        await n.evaluate("jumpTo(120,0)"); await n.wait_for_timeout(1500)
        await op('빈칸 열기',"()=>{let b;for(const i of visiblePages()){b=PG[i].ov.querySelector('.bl:not(.open)');if(b)break}if(b)b.click();else revealNext()}")
        await n.evaluate("(()=>{for(const i of visiblePages()){const e=PG[i].ov.querySelector('.bl:not(.open)');if(e)e.click()}})()")
        await op('맞음 누르기',"()=>{const i=visiblePages()[0];let j=PG[i].ov.querySelector('.judge .o');if(!j){const q=PG[i].ov.querySelector('.bl:not(.open)');if(!q){revealNext();return}q.click();j=PG[i].ov.querySelector('.judge .o')}j&&j.click()}")
        await op('다음 빈칸',"()=>revealNext()")
        await op('전체 열기/닫기',"()=>document.querySelector('#coreTg').click()")
        await op('빈칸 종류 바꾸기',"()=>{BQ=BQ?0:'bk';renderAll();updateSub()}")
        await op('형광펜 칠하기',"()=>{const i=visiblePages()[0];const r=roundOf(i);U.add.hls.push({id:'h-z'+Math.random(),c:'y',rk:r.key,lp:i-r.start,p:i,r:[[.2,.3,.2,.014]]});saveU();renderPage(i)}")
        await op('멀리 이동',"()=>{window.__k=(window.__k||0)+1;jumpTo(100+window.__k*150,0)}"); await n.wait_for_timeout(1500)
        await op('목차 접기',"()=>document.querySelector('#tree .node .tw').click()")
        for t in ('An','Dm','Sc','Toc'): await op('탭 '+t,f"()=>document.querySelector('#tab{t}').click()")
        await op('검색',"()=>{const q=document.querySelector('#q');q.value=q.value==='통상임금'?'근로자성':'통상임금';runSearch()}"); await n.evaluate("document.querySelector('#q').value='';renderTree()")
        await op('확대',"()=>document.querySelector('#zIn').click()") if await n.query_selector('#zIn') else None
        await n.evaluate("U.zoom=1;sizePages()")
        await n.evaluate("ON.add('pen');setMode&&setMode(mode);ON.add('pen');PENKEEP=true;renderAll();jumpTo(120,0)"); await n.wait_for_timeout(2500)
        print('펜 긋기',await n.evaluate("""async()=>{const i=visiblePages().find(i=>(NOTES['p'+sk(i)]||{strokes:[]}).strokes.length>=40);if(i==null)return '필기 쪽 없음';ensureCanvas(i);const c=PG[i].canvas,b=c.getBoundingClientRect();c.setPointerCapture=()=>{};
          const ev=(t,x,y)=>c.dispatchEvent(new PointerEvent(t,{pointerId:9,pointerType:'pen',clientX:x,clientY:y,bubbles:true,cancelable:true}));const x0=b.left+60,y0=Math.max(b.top,0)+200;ev('pointerdown',x0,y0);const d=[];
          for(let k=1;k<=60;k++){const t=performance.now();ev('pointermove',x0+k*5,y0+Math.sin(k/4)*30);d.push(performance.now()-t);await new Promise(r=>requestAnimationFrame(r))}const t=performance.now();ev('pointerup',x0+300,y0);const up=performance.now()-t;d.sort((a,b)=>a-b);return {선한번ms:+d[30].toFixed(1),최대:+d[59].toFixed(1),뗄때:Math.round(up)}}"""))
        m={x['name']:x['value'] for x in (await cdp.send('Performance.getMetrics'))['metrics']}
        cv=await n.evaluate("PG.reduce((a,P)=>a+(P.canvas?P.canvas.width*P.canvas.height*4:0),0)/1048576|0")
        print('메모리 MB',round(m['JSHeapUsedSize']/1048576),'요소',int(m['Nodes']),'펜 캔버스 MB',cv); print('오류',errs[:3]); await c.close()
async def safe():
    import traceback,os
    try: await asyncio.wait_for(asyncio.shield(t:=asyncio.ensure_future(wrapped())),240)
    except BaseException: traceback.print_exc()
    sys.stdout.flush(); os._exit(0)
async def wrapped():
    try: await main()
    except BaseException as e: print('BAD',str(e)[:600],flush=True); raise
asyncio.run(safe())
