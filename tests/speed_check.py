# 렉 줄이기 뒤 동작 확인. 인자: 교재가 들어 있는 크롬 프로필 폴더, (선택) 비교할 옛 화면 파일 이름(app_old.html)
import asyncio,sys,json
from playwright.async_api import async_playwright
N='http://localhost:8765/nodong-hoedok/'; P=sys.argv[1]; OLD=sys.argv[2] if len(sys.argv)>2 else None; bad=[]
def ck(n,ok,i=''):
    print('OK ' if ok else 'BAD',n,i)
    if not ok: bad.append(n)
READY="typeof D!=='undefined'&&D&&PG.length&&has('blank')&&Store.mode==='db'"
FAKE="""(()=>{let s=7;const R=()=>(s=(s*16807)%2147483647)/2147483647;for(let k=0;k<400;k++){const p=Math.floor(R()*613),r=roundOf(p);const a={p,rk:r.key,lp:p-r.start};U.add.blanks.push({id:'m-t'+k,...a,r:[[.2+R()*.4,.1+R()*.8,.1,.014]],q:'me',mine:1,t:1});U.add.hls.push({id:'h-t'+k,...a,c:'ygvpob'[k%6],r:[[.2+R()*.4,.1+R()*.8,.2,.014]]})}
 D.blanks.forEach((b,k)=>{if(k%5===0)opened.add(b.id)});DATAV++})()"""
HTML="(a)=>a.map(i=>{renderPage(i);const c=PG[i].ov.cloneNode(true);c.querySelectorAll('canvas').forEach(x=>x.remove());return c.innerHTML})"
async def main():
    async with async_playwright() as p:
        c=await p.chromium.launch_persistent_context(P,executable_path='/usr/bin/google-chrome',args=['--no-sandbox'],viewport={'width':1280,'height':800},has_touch=True); errs=[]
        async def op(f):
            n=await c.new_page(); n.on('pageerror',lambda e:errs.append(str(e))); n.on('dialog',lambda d:asyncio.ensure_future(d.accept())); await n.goto(N+f); await n.wait_for_function(READY,timeout=60000); await n.wait_for_timeout(2500)
            await n.evaluate("Store.ref=k=>({path:'x/'+k,set:async v=>{},get:async()=>({exists:false})});Store.pendKey=k=>'zz:'+k"); return n
        pages=list(range(0,613,3)); res={}
        for f in ['app.html']+([OLD] if OLD else []):
            n=await op(f); await n.evaluate(FAKE); L=[]
            for st in ("BQ=0","BQ='bk'","BQ='tst'","BQ='ag'","BQ=0;recallShown.clear();ON.add('recall')","ON.delete('recall');U.bunit=[heads().filter(h=>h.lv===1)[5].id]"): await n.evaluate("()=>{"+st+"}"); L.append(await n.evaluate(HTML,pages))
            await n.evaluate("U.bunit=[]"); L.append(await n.evaluate("['통상임금','근로자성','조정적상계','묵시적근로계약','쟁의행위'].map(q=>{$('#q').value=q;runSearch();return $('#tree').innerText})")); await n.evaluate("$('#q').value='';renderTree()")
            L.append(await n.evaluate("[...document.querySelectorAll('#tree .node')].map(e=>e.dataset.hid+e.className+e.textContent.replace(/[▶▼]/g,'')).map(x=>x.replace(' on',''))")); L.append(await n.evaluate("hiddenSeq().map(x=>x.o.id).join()")); res[f]=L; await n.close()
        if OLD:
            for k,nm in enumerate(['전체','노란 형광펜','과제','A급','목차 가리기','단원 고르기','검색','목차','여는 순서']): ck('예전 화면과 같음: '+nm,res['app.html'][k]==res[OLD][k])
        n=await op('app.html')
        # 다 그려지는지: 여러 방법으로 옮긴 뒤 보이는 쪽에 안 그린 쪽이 없어야 한다
        vis="(()=>{const v=$('#viewer'),r=v.getBoundingClientRect();return PG.map((P,i)=>[P,i]).filter(([P])=>{const b=P.box.getBoundingClientRect();return b.bottom>r.top&&b.top<r.bottom})})()"
        async def seen(nm): ck(nm,await n.evaluate(vis+".length>0&&"+vis+".every(([P,i])=>!P.dirty&&P.canvas&&P.ov.querySelectorAll('.bl').length>=onPage('blanks',i).filter(b=>inBQ(b)).length)"))
        for k in (50,300,612,0): await n.evaluate(f"jumpTo({k},0)"); await n.wait_for_timeout(700); await seen(f'이동 뒤 그려짐 {k}')
        await n.evaluate("(async()=>{for(let k=0;k<60;k++){$('#viewer').scrollTop+=900;await new Promise(r=>requestAnimationFrame(r))}})()"); await n.wait_for_timeout(500); await seen('휙 넘긴 뒤 그려짐')
        await n.evaluate("BQ='bk';renderAll();$('#viewer').scrollTop+=650"); await n.wait_for_timeout(500); await seen('종류 바꾸고 넘긴 뒤 그려짐'); await n.evaluate("BQ=0;renderAll();updateSub()")
        # 목차 따라가기·접기
        for k in (120,480,30): 
            await n.evaluate(f"NOFOLLOW=0;jumpTo({k},.3)"); await n.wait_for_timeout(1200); ck(f'목차가 따라옴 {k}',await n.evaluate("(()=>{const r=document.querySelector('#tree .node.on');if(!r||r.dataset.hid!==CUR.id)return false;const a=r.getBoundingClientRect(),t=$('#tree').getBoundingClientRect();return a.top>=t.top&&a.bottom<=t.bottom+2})()"))
        a=await n.evaluate("document.querySelectorAll('#tree .node').length"); await n.evaluate("document.querySelector('#tree .node .tw').click()"); b=await n.evaluate("document.querySelectorAll('#tree .node').length"); await n.evaluate("document.querySelector('#tree .node .tw').click()"); d=await n.evaluate("document.querySelectorAll('#tree .node').length"); ck('접기·펼치기',b<a==d,(a,b,d))
        await n.evaluate("document.querySelector('#tree .node .tw').click();renderTree()"); ck('접은 상태 유지',await n.evaluate("document.querySelectorAll('#tree .node').length")==b); await n.evaluate("document.querySelector('#tree .node .tw').click()")
        # 펜: 안 쓴 쪽은 메모리 0, 긋고·멀리 갔다 와도 남는다
        await n.evaluate("jumpTo(200,0)"); await n.wait_for_timeout(700); ck('빈 쪽 캔버스 메모리 0',await n.evaluate("PG.every(P=>!P.canvas||P.canvas.width===0)"))
        await n.evaluate("PENKEEP=true;pen={c:'#c62828',w:2.2,a:1,er:false}"); INK="(()=>{const c=PG[200].canvas;if(!c||!c.width)return 0;const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let k=0;for(let i=3;i<d.length;i+=4)if(d[i]>100)k++;return k})()"
        DR="""(i,al)=>{const c=PG[i].canvas,b=c.getBoundingClientRect();c.setPointerCapture=()=>{};const ev=(t,x,y)=>c.dispatchEvent(new PointerEvent(t,{pointerId:9,pointerType:'pen',clientX:x,clientY:y,bubbles:true,cancelable:true}));ev('pointerdown',b.left+80,b.top+300);for(let k=1;k<40;k++)ev('pointermove',b.left+80+k*6,b.top+300+Math.sin(k/4)*30);return ev}"""
        await n.evaluate(f"window.__ev=({DR})(200)"); live=await n.evaluate(INK); await n.evaluate("(()=>{const b=PG[200].canvas.getBoundingClientRect();__ev('pointerup',b.left+320,b.top+300)})()"); full=await n.evaluate(INK); ck('긋는 중 선 = 다 그린 선',live>200 and abs(live-full)<full*.05,(live,full))
        await n.evaluate("jumpTo(400,0)"); await n.wait_for_timeout(900); ck('떠나면 메모리 비움',await n.evaluate("PG[200].canvas.width===0")); await n.evaluate("jumpTo(200,0)"); await n.wait_for_timeout(900); ck('돌아오면 필기 다시 보임',await n.evaluate(INK)==full)
        await n.evaluate("$('#zIn').click()"); await n.wait_for_timeout(500); ck('확대해도 필기 보임',await n.evaluate(INK)>full); await n.evaluate("$('#zLbl').click()"); await n.wait_for_timeout(400)
        await n.evaluate("undoPen()"); ck('되돌리기',await n.evaluate("(NOTES['p'+sk(200)].strokes||[]).length")==0 and await n.evaluate(INK)==0)
        # 두 손가락 확대
        T="""(ty,a,b)=>{const v=$('#viewer');const m=(id,x,y)=>new Touch({identifier:id,target:v,clientX:x,clientY:y});const t=ty==='touchend'?[]:[m(1,a[0],a[1]),m(2,b[0],b[1])];v.dispatchEvent(new TouchEvent(ty,{touches:t,cancelable:true,bubbles:true}))}"""
        pt="(()=>{const h=zoomAnchor(800,400);return [h.i,h.rx,h.ry]})()"; a0=await n.evaluate(pt); await n.evaluate(f"({T})('touchstart',[750,400],[850,400])")
        for k in range(1,11): await n.evaluate(f"({T})('touchmove',[{750-k*5},400],[{850+k*5},400])"); await n.wait_for_timeout(20)
        mid=await n.evaluate(pt); await n.evaluate(f"({T})('touchend')"); await n.wait_for_timeout(300); e=await n.evaluate(pt); z=await n.evaluate("[U.zoom,$('#pages').style.transform]")
        near=lambda x,y:x[0]==y[0] and abs(x[1]-y[1])<.02 and abs(x[2]-y[2])<.02
        ck('두 손가락 확대: 짚은 곳이 그대로',near(a0,mid) and near(a0,e) and abs(z[0]-2)<.05 and z[1]=='',(a0,mid,e,z))
        await n.evaluate("$('#zLbl').click()")
        # 저장: 누른 직후 화면을 끄거나, 0.2초 뒤 갑자기 꺼져도 임시본이 남는다
        await n.evaluate("localStorage.clear&&0;U.res['시험']={ok:1};saveU('res')"); await n.wait_for_timeout(200); ck('0.2초 안에 임시본',await n.evaluate("(localStorage.getItem('zz:main')||'').includes('시험')||!('main' in Store.q)"))
        r=await n.evaluate("""(()=>{const w=[];const o=Store.ref;Store.ref=k=>({path:'x/'+k,set:async v=>{w.push(k)},get:async()=>({exists:false})});const i=visiblePages()[0],q=roundOf(i);U.add.blanks.push({id:'m-zz',p:i,rk:q.key,lp:i-q.start,r:[[.3,.3,.1,.01]],mine:1,q:'me'});saveU();window.dispatchEvent(new Event('pagehide'));Store.ref=o;return [w,JSON.parse(localStorage.getItem('nodong:mineMirror')||'{"blanks":[]}').blanks.some(b=>b.id==='m-zz')]})()"""); ck('나갈 때 바로 저장·백업',{'main','bk_latest'}<=set(r[0]) and r[1],r)
        await n.evaluate("localStorage.removeItem('nodong:mineMirror');Object.keys(localStorage).filter(k=>k.startsWith('zz:')).forEach(k=>localStorage.removeItem(k))")
        ck('오류 없음',not errs,errs[:3]); print('실패',bad); await c.close()
asyncio.run(main())
