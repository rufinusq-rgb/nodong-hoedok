# 판례·조문 훈련, 모아보기, 밑줄 팝업. 인자: 크롬 프로필 폴더(교재 들어 있음), 「판례 조문 훈련.zip」, 그림 폴더
import asyncio,sys,json
from playwright.async_api import async_playwright
P,Z,O=sys.argv[1:4]; N='http://localhost:8765/nodong-hoedok/'; bad=[]
def ck(n,ok,i=''):
    print('OK ' if ok else 'BAD',n,i)
    if not ok: bad.append(n)
async def main():
    async with async_playwright() as p:
        c=await p.chromium.launch_persistent_context(P,executable_path='/usr/bin/google-chrome',args=['--no-sandbox'],viewport={'width':1280,'height':800},has_touch=True); n=await c.new_page(); er=[]; n.on('pageerror',lambda e:er.append(str(e))); n.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await n.goto(N+'index.html#stay'); await n.wait_for_timeout(500); await n.set_input_files('#zipIn',Z); await n.wait_for_function("document.querySelector('#log').textContent.includes('tr1')",timeout=60000); await n.wait_for_timeout(800)
        await n.goto(N+'app.html'); await n.wait_for_function("typeof D!=='undefined'&&D&&PG.length&&Store.mode==='db'&&has('blank')",timeout=60000); await n.wait_for_timeout(2500)
        await n.evaluate("Store.ref=k=>({path:'x/'+k,set:async v=>{},get:async()=>({exists:false})});Store.pendKey=k=>'zz:'+k;U.tr={}")
        sh=lambda f:n.screenshot(path=f'{O}/tr_{f}.png'); ev=n.evaluate
        r=await ev("[D.cases.length,D.boxes.length,D.exams.length,D.paws.size,lawItems().length,D.stats.length,lawItems().filter(x=>x.paw).length]"); print(r); ck('자료 수',r[0]==1442 and r[1]==118 and r[2]==82 and r[3]==90,r)
        ck('조각이 모두 쪽 안',await ev("D.boxes.every(b=>['i','a','c'].every(k=>b.s[k]&&b.s[k].length)&&Object.values(b.s).flat().every(([p,r])=>p>=0&&p<613&&r[0]>=0&&r[1]>=0&&r[0]+r[2]<=1&&r[1]+r[3]<=1&&r[3]>.01))"))
        ck('구법·규칙 빼고 원문 있음',await ev("D.stats.filter(t=>!/^구 |노위규칙/.test(t.law)&&!lawArt(t.law,t.art+(t.sub||''))).length")==0)
        ck('항·호 강조가 실제로 걸림',(x:=await ev("D.stats.filter(t=>/제\\d+항/.test(t.detail||'')&&lawArt(t.law,t.art+(t.sub||''))&&!lawBody(t.law,t.art+(t.sub||''),t.detail).querySelector('.on')).map(t=>t.law+' '+t.art+(t.sub||'')+' '+t.detail+' '+pageLabel(t.p))")) is not None,x)
        # 밑줄 누르기
        async def tap(sel,pg):
            await ev(f"jumpTo(D.pages.findIndex(p=>p.label==='{pg}'),0)"); await n.wait_for_timeout(1200)
            b=await ev("(s)=>{for(const i of visiblePages())for(const e of PG[i].ov.querySelectorAll(s)){const r=e.getBoundingClientRect();if(r.top>90&&r.bottom<720&&document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)===e)return [r.x+r.width/2,r.y+r.height/2,e.title]}}",sel); await n.touchscreen.tap(b[0],b[1]); await n.wait_for_timeout(700); return b[2]
        t=await tap('.st','462'); ck('조문 누르면 원문',await ev("!$('#sheet').hidden&&$('#sheet .lawtx').textContent.length>30"),t); await sh('law'); await n.click("#sheet button:has-text('닫기')")
        t=await tap('.cs','124'); ck('판례번호 누르면',await ev("!$('#sheet').hidden&&$$('#sheet .csx').length>0"),t); await n.wait_for_timeout(700); await sh('case'); await n.click("#sheet button:has-text('닫기')")
        # 판례 훈련
        await n.click('#sideOpen') if await n.is_visible('#sideOpen') else None
        await n.click('#tabSc'); await n.wait_for_timeout(300); await sh('tab'); await n.click("button:has-text('판례 훈련')"); await n.wait_for_timeout(600)
        ck('처음엔 한 칸만, 이름 가림',await ev("(()=>{TRV.i=D.boxes.findIndex(b=>b.s.f&&b.s.f.length);trDraw(true);return $$('#trv .st1').length===1&&!$('#trv .cd').textContent.includes(D.boxes[TRV.i].t)&&!$('#trv .jd')})()"))
        await ev("trSet({pick:'ex'})"); k=await ev("trList().length"); ck('기출 쟁점만',k==17,k); await ev("trOpen('case','quiz',D.boxes.find(b=>b.t==='통신사업부').id)"); await n.wait_for_timeout(900); await sh('quiz1')
        for _ in range(3): await n.keyboard.press('Space'); await n.wait_for_timeout(250)
        ck('스페이스로 끝까지',await ev("$$('#trv .st1').length===4&&!!$('#trv .jd')&&TRV.open===3")); await n.wait_for_timeout(700); await sh('quiz2')
        i0=await ev("TRV.i"); await n.click("#trv .jd .ng"); ck('틀림 → 다음 판례로, 기록',await ev("TRV.i")==i0+1 and await ev("Object.values(U.tr)[0].last")=='ng')
        await ev("trSet({pick:'ng'})"); ck('틀린 것만',await ev("trList().length")==1); await ev("(()=>{for(let k=0;k<3;k++)trStep()})()"); await n.click("#trv .jd .ok"); ck('맞히면 목록에서 빠짐',await ev("trList().length")==0)
        await ev("trSet({pick:'all',sh:123})"); a=await ev("trList().map(b=>b.id).join()"); ck('섞기 순서 유지',a==await ev("trList().map(b=>b.id).join()") and a!=await ev("D.boxes.map(b=>b.id).join()")); await ev("trSet({sh:null})")
        # 판례 모아보기
        await ev("trOpen('case','list')"); await n.wait_for_timeout(900); await sh('clist'); ck('모아보기 118개, 보이는 것만 그림',await ev("$$('#trv .cd').length===118&&$$('#trv .crop').length<60"),await ev("$$('#trv .crop').length"))
        await ev("(async()=>{const s=$('#trv .scr');for(let k=0;k<40;k++){s.scrollTop+=500;await new Promise(r=>requestAnimationFrame(r))}})()"); await n.wait_for_timeout(600); ck('내려도 그려짐',await ev("(()=>{const s=$('#trv .scr').getBoundingClientRect();return $$('#trv .cd').filter(c=>{const r=c.getBoundingClientRect();return r.bottom>s.top&&r.top<s.bottom}).every(c=>c.querySelector('.crop'))})()"))
        # 조문
        await ev("trClose()"); await n.click('#tabSt'); await n.wait_for_timeout(300); await n.click("button:has-text('조문 훈련')"); await n.wait_for_timeout(900); await sh('lq1'); ck('답이 가려짐',await ev("$$('#trv .cv').length>0&&!$('#trv .lawtx')")); await n.click('#trv .rv1'); await n.wait_for_timeout(500); await sh('lq2'); ck('열면 원문',await ev("!!$('#trv .lawtx')&&!$('#trv .cv')"))
        x=await ev("""(()=>{let bad=[];for(const x of lawItems())for(const t of x.refs){const R=ctxRect(t.p,t.r[0],4,t.r.length>1?1:0);if(!(t.r[0][1]>=R[1]-.001&&t.r[0][1]+t.r[0][3]<=R[1]+R[3]+.006)||t.r[0][0]<R[0]-.01||t.r[0][0]+t.r[0][2]>R[0]+R[2]+.02||R[3]>.2||R[3]<.015)bad.push(x.law+x.a+' '+pageLabel(t.p))}return bad})()"""); ck('교재 문장 조각이 인용을 품음',not x,x[:10])
        await ev("trSet({law:'근기법',ask:'txt'})"); await n.wait_for_timeout(300); await sh('lq3'); await ev("trSet({ask:'no'})"); ck('몇 조 → 내용',await ev("$('#trv .hd b').textContent.includes('근기법 제')&&!$('#trv .lawtx')")); await ev("trSet({pick:'paw',ask:'ctx'})"); print('근기법 발바닥',await ev("trList().length"))
        await ev("trOpen('law','list')"); await n.wait_for_timeout(500); await sh('llist'); await ev("trSet({law:'노조법'})"); await ev("(()=>{TRV.hide='n';trDraw(true)})()"); await n.wait_for_timeout(300); await sh('llist2'); ck('번호 가리기',await ev("!$('#trv .lw').textContent.includes('노조법 제')||!!$('#trv .lw .cvr')")); await n.locator('#trv .cvr').first.click(); ck('누르면 번호',await ev("$('#trv .lw .hd b').textContent.startsWith('노조법 제')"))
        await n.locator('#trv .pchip').first.click(); await n.wait_for_timeout(900); ck('쪽 누르면 교재로',await ev("!$('#trv')"))
        await ev("setSide('sc');SCH='ex';renderScholars()"); await n.wait_for_timeout(300); await sh('exam'); ck('기출 쟁점 88개',await ev("$$('#tree .exr').length")==88); await n.locator('#tree .exr').first.click(); await n.wait_for_timeout(900); await sh('exjump')
        t=await ev("(()=>{const o={};const T=(k,f)=>{const t=performance.now();f();document.body.offsetHeight;o[k]=Math.round(performance.now()-t)};T('판례 훈련',()=>trOpen('case','quiz'));T('판례 모아',()=>trOpen('case','list'));T('조문 모아(모든 법)',()=>{TRV.law='all';trOpen('law','list')});trClose();return o})()"); print('ms',t)
        await n.set_viewport_size({'width':390,'height':780}); await ev("trOpen('case','quiz')"); await n.wait_for_timeout(700); await sh('phone'); ck('폰 폭 넘치지 않음',await ev("$('#trv .scr').scrollWidth<=$('#trv .scr').clientWidth+1"))
        await ev("Object.keys(localStorage).filter(k=>k.startsWith('zz:')).forEach(k=>localStorage.removeItem(k))"); ck('오류 없음',not er,er[:3]); print('실패',bad); await c.close()
asyncio.run(main())
