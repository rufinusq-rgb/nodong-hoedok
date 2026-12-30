# 두문자·조문 보완(fx1)과 전체 점검. 인자: 교재 전체.zip, 추가 zip들..., 결과 폴더(마지막)
import asyncio,sys,json
from playwright.async_api import async_playwright
F=sys.argv[1:-1]; O=sys.argv[-1]; N='http://localhost:8765/nodong-hoedok/'; bad=[]
def ck(n,ok,i=''):
    print('OK ' if ok else 'BAD',n,i)
    if not ok: bad.append(n)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); ctx=await b.new_context(viewport={'width':1500,'height':1050},device_scale_factor=1.3); n=await ctx.new_page(); errs=[]; n.on('pageerror',lambda e:errs.append(str(e))); n.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await n.goto(N+'index.html#stay'); await n.wait_for_timeout(600)
        for k,f in enumerate(F): await n.set_input_files('#zipIn',f); await n.wait_for_function(f"(document.querySelector('#log').textContent.match(/쪽지시험 넣기 완료/g)||[]).length>{k}",timeout=240000); await n.wait_for_timeout(1000)
        await n.goto(N+'app.html'); await n.wait_for_function("typeof D!=='undefined'&&D&&PG.length&&Store.mode==='db'&&has('blank')",timeout=60000); await n.evaluate('loadWords()'); await n.wait_for_timeout(2000)
        J=lambda q:n.evaluate(q)
        dm=json.loads(await J("JSON.stringify(items('dumunja').slice().sort((a,b)=>dmOrd(a)-dmOrd(b)).map(d=>[D.pages[dmT(d)[0].p].label,dmT(d).map(dmChar).join(''),d.cueText,!!heads().find(h=>h.id===d.cue)]))"))
        ck('두문자 64개',len(dm)==64,len(dm)); ck('105 퇴연휴재감보·387 실구지자',['105','퇴연휴재감보'] in [d[:2] for d in dm] and ['387','실구지자'] in [d[:2] for d in dm],[d for d in dm if d[0] in('105','387')]); ck('276쪽 유돈원없유시효과',['276','유돈원없유시효과'] in [d[:2] for d in dm]); ck('사경공주',['387','사경공주'] in [d[:2] for d in dm]); ck('내관인종 없음',not any(d[1]=='내관인종' for d in dm)); ck('두문자마다 목차가 이어짐',all(d[3] for d in dm)); json.dump(dm,open(O+'/dm.json','w'),ensure_ascii=False)
        ck('조문 1057곳',await J('D.stats.length')==1057); ck('돌린 쪽',await J('D.pages.filter(p=>p.rot).length')==101)
        ck('id 겹침 없음',await J("['blanks','heads','dumunja','stats','cases'].every(k=>new Set(D[k].map(x=>x.id)).size===D[k].length)"))
        ck('자리가 쪽 안',await J("[...D.blanks,...D.stats,...D.cases].every(b=>b.p>=0&&b.p<613&&b.r.every(r=>r.every(isFinite)&&r[0]>=-.005&&r[1]>=0&&r[2]>0&&r[0]+r[2]<=1.01&&r[1]+r[3]<=1))"))
        ck('쪽 그림 613장',await J("(async()=>{const c=await caches.open('nodong-content-v1');for(const p of D.pages)if(!(await c.match(new URL(p.src,location.href).href)))return p.label;return true})()")==True)
        ck('쪽지 그림',await J("(async()=>{const c=await caches.open('nodong-content-v1');for(const q of D.quiz.items)for(const x of [...q.ask,...q.ans])if(!(await c.match(new URL(q.dir+x.img,location.href).href)))return q.no;return true})()")==True)
        ck('조문 원문 뜨는 곳',True,await J("JSON.stringify({뜸:D.stats.filter(t=>lawArt(t.law,t.art+(t.sub||''))).length,없음:[...new Set(D.stats.filter(t=>!lawArt(t.law,t.art+(t.sub||''))).map(t=>t.law+' '+t.art+(t.sub||'')))]})"))
        for lb in ('273','276','387','105'): await J(f"PG[D.pages.findIndex(p=>p.label==='{lb}')].box.scrollIntoView()"); await n.wait_for_timeout(1500); await n.screenshot(path=f'{O}/f_{lb}.png')
        # 273쪽 밑줄 9개를 실제로 눌러 본다
        await J("PG[D.pages.findIndex(p=>p.label==='273')].box.scrollIntoView()"); await n.wait_for_timeout(1000)
        for t in json.loads(await J("JSON.stringify(D.stats.filter(t=>t.id.includes('fx1')).map(t=>({p:t.p,r:t.r[0],a:t.art,l:t.law})))")):
            q=json.loads(await J(f"JSON.stringify(PG[{t['p']}].box.getBoundingClientRect())")); r=t['r']; await n.mouse.click(q['x']+(r[0]+r[2]/2)*q['width'],q['y']+(r[1]+r[3]/2)*q['height']); await n.wait_for_timeout(500)
            tx=await J("document.querySelector('.lawtx')?[...document.querySelectorAll('body *')].filter(e=>e.children.length===0&&e.offsetParent).map(e=>e.textContent).join(' '):''"); ck(f"{t['l']} 제{t['a']}조 눌러서 뜸",{389:'강제이행',390:'손해배상',46:'휴업수당',538:'채권자'}[t['a']] in tx); 
            if t['a']==389: await n.screenshot(path=O+'/f_pop.png')
            await n.keyboard.press('Escape'); await J("(()=>{const c=[...document.querySelectorAll('button')].find(b=>b.offsetParent&&/^(닫기|×|✕)$/.test(b.textContent.trim()));if(c)c.click()})()"); await n.wait_for_timeout(300)
        ck('오류 없음',not errs,errs[:3]); print('실패',bad); await b.close()
asyncio.run(main())
