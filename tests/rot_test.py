# 기운 쪽 바로잡기 시험. 인자: 교재 전체.zip, 기울기 폴더(쪽지_rtNN.zip들), 결과 폴더
import asyncio,sys,json,glob
from playwright.async_api import async_playwright
Z,R,O=sys.argv[1:4]; N='http://localhost:8765/nodong-hoedok/'; bad=[]
def ck(n,ok,i=''):
    print('OK ' if ok else 'BAD',n,i)
    if not ok: bad.append(n)
DUMP="""(async()=>{await loadWords();const o={};for(const pg of D.pages){o[pg.round+'|'+(pg.i-D.rounds.find(r=>r.key===pg.round).start)]={a:pg.rot||0,src:pg.src,m:[]}}
const key=p=>D.pages[p].round+'|'+(p-D.rounds.find(r=>r.key===D.pages[p].round).start);const add=(k,p,r,t)=>o[key(p)].m.push([k,...r.slice(0,4),t||'']);
for(const b of D.blanks)b.r.forEach(r=>add('빈칸',b.p,r,b.id));for(const h of D.heads)if(h.w)add('목차',h.p,[h.x,h.y,h.w,h.h],h.id);for(const s of D.stats)s.r.forEach(r=>add('조문',s.p,r,s.id));for(const s of D.cases)s.r.forEach(r=>add('판례',s.p,r,s.id));
for(const d of D.dumunja)d.t.forEach(t=>add('두문자',t.p,t.r,d.id));for(const s of D.search)add('검색줄',s[0],s.slice(1,5),'');for(const b of D.boxes)for(const k in b.s)b.s[k].forEach(([p,r])=>add('박스',p,r,b.id));for(const p in WORDS)WORDS[p].forEach(w=>add('낱말',+p,w,JSON.stringify(w[5])));return JSON.stringify(o)})()"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); ctx=await b.new_context(viewport={'width':1500,'height':1050},device_scale_factor=1.3); n=await ctx.new_page(); errs=[]; n.on('pageerror',lambda e:errs.append(str(e))); n.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        async def put(f,w): await n.set_input_files('#zipIn',f); await n.wait_for_function(f"document.querySelector('#log').textContent.includes('{w}')",timeout=240000); await n.wait_for_timeout(1200)
        async def app(): await n.goto(N+'app.html'); await n.wait_for_function("typeof D!=='undefined'&&D&&PG.length&&Store.mode==='db'&&has('blank')",timeout=60000); await n.wait_for_timeout(1500)
        async def shot(t):
            for lb in (122,188,484,244): 
                await n.evaluate(f"PG[D.pages.findIndex(p=>p.label==='{lb}')].box.scrollIntoView()"); await n.wait_for_timeout(1300); await n.screenshot(path=f'{O}/{t}_{lb}.png')
        await n.goto(N+'index.html#stay'); await n.wait_for_timeout(600); await put(Z,'쪽지시험 넣기 완료'); await app(); A=json.loads(await n.evaluate(DUMP)); await shot('전')
        await n.goto(N+'index.html#stay'); await n.wait_for_timeout(600)
        fs=sorted(glob.glob(R+'/쪽지_rt*.zip'))
        for f in fs: await put(f,f[-8:-4])
        await app(); B=json.loads(await n.evaluate(DUMP)); await shot('후')
        json.dump([A,B],open(O+'/dump.json','w'),ensure_ascii=False)
        rot=[k for k in B if B[k]['a']]; ck('돌린 쪽 101',len(rot)==101,len(rot)); ck('안 돌린 쪽은 표시가 그대로',all(A[k]==B[k] for k in B if not B[k]['a'])); ck('개수 그대로',all(len(A[k]['m'])==len(B[k]['m']) for k in B))
        ck('그림 다 열림',await n.evaluate("(async()=>{for(const p of D.pages)if(p.rot){const r=await fetch(p.src);if(!r.ok||(await r.blob()).size<20000)return false}return true})()"))
        ck('쪽지 문항 수 그대로',await n.evaluate('D.quiz.items.length')==89); ck('오류 없음',not errs,errs[:3]); print('실패',bad); await b.close()
asyncio.run(main())
