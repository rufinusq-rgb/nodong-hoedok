# 진짜 묶음 시험. 인자: 「노동법 교재 전체.zip」, 그림 저장 폴더
import asyncio,sys,json
from playwright.async_api import async_playwright
Z,O=sys.argv[1:3]; N='http://localhost:8765/nodong-hoedok/'; bad=[]
def ck(n,ok,i=''):
    print('OK ' if ok else 'BAD',n,i)
    if not ok: bad.append(n)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); ctx=await b.new_context(viewport={'width':1500,'height':1050},device_scale_factor=1.3); n=await ctx.new_page(); errs=[]; n.on('pageerror',lambda e:errs.append(str(e))); n.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await n.goto(N+'index.html#stay'); await n.wait_for_timeout(600); await n.set_input_files('#zipIn',Z); await n.wait_for_function("document.querySelector('#log').textContent.includes('쪽지시험 넣기 완료')",timeout=240000); await n.wait_for_timeout(1500); print((await n.inner_text('#log'))[-300:]); await n.screenshot(path=O+'/r_index.png',full_page=True)
        await n.goto(N+'app.html'); await n.wait_for_function("typeof D!=='undefined'&&D&&PG.length&&Store.mode==='db'&&has('blank')",timeout=60000); await n.evaluate('loadWords()'); await n.wait_for_timeout(3000)
        i=json.loads(await n.evaluate("JSON.stringify({p:D.pages.length,h:heads().length,b:items('blanks').length,ov:items('blanks').filter(b=>b.ov).length,ag:items('blanks').filter(b=>b.a).length,d:items('dumunja').length,q:D.quiz.items.length,s:D.qspans.length,sc:D.scholars.reduce((a,g)=>a+g.items.length,0),t:D.title,an:answerBlocks().length,hc:headCounts().size})")); print(i)
        ck('쪽 613',i['p']==613); ck('쪽 번호 순서',await n.evaluate("D.pages.every((p,k)=>!k||+p.label>+D.pages[k-1].label)")); ck('판례 89문항',i['q']==89); ck('답 범위 있음',await n.evaluate("D.quiz.items.every(it=>D.qspans.some(s=>s.q===it.q))")); ck('문항마다 빈칸',await n.evaluate("D.quiz.items.every(it=>items('blanks').some(b=>b.q===it.q))"))
        ck('조문 1049곳·좌표',await n.evaluate("D.stats.length===1049&&D.stats.every(t=>t.law&&t.p>=0&&t.p<613&&t.r.every(r=>r[0]>=0&&r[2]>0&&r[0]+r[2]<1&&r[1]+r[3]<1))"))
        ck('두문자 글자 있음',await n.evaluate("items('dumunja').every(d=>dmT(d).every(t=>dmChar(t)))"))
        ck('겹치는 띠·빈칸 좌표 범위',await n.evaluate("items('blanks').every(b=>b.r.every(r=>r[0]>=0&&r[1]>0&&r[2]>0&&r[0]+r[2]<=1.01&&r[1]+r[3]<1))"))
        for lb in (24,31,265,406,154,488):
            k=await n.evaluate(f"D.pages.findIndex(p=>p.label==='{lb}')"); await n.evaluate(f"NOFOLLOW=0;PG[{k}].box.scrollIntoView();document.querySelector('#viewer').scrollTop-=0"); await n.wait_for_timeout(1500); await n.screenshot(path=f'{O}/r_{lb}.png')
        ck('짝수 쪽이 왼쪽',await n.evaluate("PG.every((P,k)=>k===0||(+D.pages[k].label%2===0)===(P.box.parentElement.firstElementChild===P.box)||P.box.parentElement.children.length===1)"))
        await n.click('#menuOpen') if await n.is_visible('#menuOpen') else None; await n.wait_for_timeout(300)
        for t in ('#tabToc','#tabDm','#tabSc','#tabAn'): await n.click(t); await n.wait_for_timeout(500); await n.screenshot(path=f'{O}/r_{t[4:]}.png')
        ck('목차 개수 숫자 없음',await n.locator('.hcn,.hcnp').count()==0 and not await n.is_visible('#hnBtn'))
        await n.click('#tabToc'); await n.click('#quizBtn'); await n.wait_for_timeout(900); await n.screenshot(path=O+'/r_quiz.png'); await n.evaluate("document.querySelector('#sheet').hidden=true;openQuiz(D.quiz.items.find(x=>x.no==='17-3').q)"); await n.click("button:has-text('답 보기')"); await n.wait_for_timeout(700); await n.screenshot(path=O+'/r_card.png')
        await n.click("#sheet button:has-text('이 문항 빈칸')"); await n.wait_for_timeout(1500); await n.screenshot(path=O+'/r_qblank.png'); await n.evaluate("BQ=0;renderAll();updateSub()")
        await n.fill('#q','조정적상계'); await n.wait_for_timeout(600); ck('검색',await n.locator('#tree .res > *').count()>=2); await n.fill('#q','')
        cdp=await ctx.new_cdp_session(n); await cdp.send('Emulation.setCPUThrottlingRate',{'rate':4}); print('4배 느린 CPU ms',await n.evaluate("(()=>{const o={};for(const [k,f] of [['renderAll',()=>renderAll()],['renderTree',()=>renderTree()],['updateSub',()=>updateSub()]]){const t=performance.now();f();o[k]=Math.round(performance.now()-t)}return o})()"))
        ck('오류 없음',not errs,errs[:3]); print('실패',bad); await b.close()
asyncio.run(main())
