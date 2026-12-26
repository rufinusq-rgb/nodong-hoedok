# 노동법 앱 전체 시험: 인사 앱과 같은 주소(origin)에 두고 번갈아 열어 기록·교재가 섞이지 않는지까지 본다.
# 준비: python3 tests/mk_fake.py <폴더>, 두 저장소가 나란히 있는 폴더에서 http.server 8765. 노동법 사본의 CFG.ROUNDS에 r01·r02가 있어야 한다.
import asyncio,sys,json,hashlib
from playwright.async_api import async_playwright
F=sys.argv[1]; H='http://localhost:8765/'; N=H+'nodong-hoedok/'; I=H+'insa-hoedok/'
bad=[]
def ck(name,ok,info=''):
    print('OK ' if ok else 'BAD',name,info); 
    if not ok: bad.append(name)
STATE="""async()=>{const o={ls:{},db:{},ca:{}};
 for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);o.ls[k]=localStorage.getItem(k)}
 for(const c of await caches.keys())o.ca[c]=(await (await caches.open(c)).keys()).map(r=>r.url);
 for(const d of await indexedDB.databases()){o.db[d.name]=await new Promise(ok=>{const r=indexedDB.open(d.name);r.onsuccess=()=>{const g=r.result.transaction('docs').objectStore('docs');const out={};const c=g.openCursor();c.onsuccess=()=>{const x=c.result;if(x){out[x.key]=x.value;x.continue()}else{r.result.close();ok(JSON.stringify(out))}}}})}
 return o}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':1400,'height':1000}); errs=[]
        async def new():
            pg=await ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:asyncio.ensure_future(d.accept())); return pg
        async def put(pg,base,zs):
            await pg.goto(base+'index.html#stay'); await pg.wait_for_timeout(600)
            for z in zs:
                n=(await pg.inner_text('#log')).count('넣기 완료'); await pg.set_input_files('#zipIn',F+'/'+z)
                await pg.wait_for_function(f"document.querySelector('#log').textContent.split('넣기 완료').length>{n+1}",timeout=120000); await pg.wait_for_timeout(500)
        async def openapp(pg,base):
            await pg.goto(base+'app.html'); await pg.wait_for_function("typeof D!=='undefined'&&D&&typeof PG!=='undefined'&&PG.length&&Store.mode==='db'&&has('blank')",timeout=60000); await pg.evaluate('loadWords()'); await pg.wait_for_timeout(1200)
        MAKE="""(tag)=>{const rr=roundOf(3);const base={p:3,rk:rr.key,lp:3-rr.start};const r=[[.3,.3,.1,.02]];
          U.add.blanks.push({id:'m-'+tag,q:'me',mine:1,...base,r,k:r,chk:false,note:'',t:Date.now()});
          U.add.blanks.push({id:'c-'+tag,q:'core',core:1,...base,r:[[.5,.3,.1,.02]],k:[[.5,.3,.1,.02]],chk:false,note:'',t:Date.now()});
          U.add.dumunja.push({id:'d-'+tag,mine:1,...base,t:[{p:3,lp:base.lp,r:[.12,.55,.025,.013]}],ans:[]});
          U.add.hls.push({id:'h-'+tag,c:'y',...base,r:[[.12,.6,.1,.013]],t:'x'});saveU();
          note(3).memos.push({id:'mm-'+tag,x:.3,y:.3,w:.26,h:.09,t:'메모 '+tag,f:false});saveNote(3)}"""
        IDS="()=>JSON.stringify([U.add.blanks.map(b=>b.id),U.add.dumunja.map(b=>b.id),U.add.hls.map(b=>b.id),Object.entries(NOTES).filter(([k,n])=>(n.memos||[]).length).map(([k,n])=>[k,n.memos.map(m=>m.t)]).sort((a,b)=>a[0]<b[0]?-1:1)])"
        a=await new(); await put(a,I,['in_r01.zip']); await openapp(a,I); await a.evaluate(MAKE,'insa'); await a.wait_for_timeout(2500); insa0=await a.evaluate(IDS)
        s0=await a.evaluate(STATE); insaDB=s0['db']['insa-hoedok']; insaCa=s0['ca']['insa-content-v1']
        ck('인사만 있을 때 nodong 저장소 없음',not any('nodong' in k for k in list(s0['db'])+list(s0['ca'])+list(s0['ls'])))
        await a.close()
        n=await new(); await put(n,N,['nd_r02.zip','nd_r01.zip']); await openapp(n,N)
        ck('노동법은 빈 기록으로 시작',await n.evaluate("U.add.blanks.length+U.add.hls.length+U.add.dumunja.length")==0)
        ck('700쪽·쪽 순서',await n.evaluate("D.pages.length===700&&D.pages.every((p,i)=>+p.label===5+i)"),await n.inner_text('#rangeLbl') if False else await n.evaluate('D.title'))
        await n.evaluate(MAKE,'nd'); 
        await n.evaluate("(()=>{note(55).memos.push({id:'mm55',x:.3,y:.3,w:.2,h:.09,t:'r01 56쪽',f:false});saveNote(55);note(70).memos.push({id:'mm70',x:.3,y:.3,w:.2,h:.09,t:'r02 메모',f:false});saveNote(70)})()")
        await n.wait_for_timeout(2500); nd0=await n.evaluate(IDS)
        s1=await n.evaluate(STATE)
        ck('인사 DB 그대로',s1['db']['insa-hoedok']==insaDB); ck('인사 교재 그대로',s1['ca']['insa-content-v1']==insaCa)
        ck('저장소 따로 생김','nodong-hoedok' in s1['db'] and 'nodong-content-v1' in s1['ca'],str(list(s1['ca'])))
        ck('인사 localStorage 그대로',{k:v for k,v in s1['ls'].items() if k.startswith('insa')}=={k:v for k,v in s0['ls'].items() if k.startswith('insa')})
        for r in range(2):
            a=await new(); await openapp(a,I); ck(f'번갈아 {r}: 인사 기록 그대로',await a.evaluate(IDS)==insa0); ck(f'번갈아 {r}: 인사 교재 12쪽',await a.evaluate('D.pages.length')==12); await a.evaluate("U.add.hls.push({id:'h-i%d',c:'g',p:2,rk:'r01',lp:2,r:[[.1,.6,.1,.01]],t:''});saveU()"%r); await a.wait_for_timeout(1800); insa0=await a.evaluate(IDS); await a.close()
            await n.close(); n=await new(); await openapp(n,N); ck(f'번갈아 {r}: 노동법 기록 그대로',await n.evaluate(IDS)==nd0,'' if r else nd0)
        # 두 앱을 동시에 열고 동시에 저장
        a=await new(); await openapp(a,I); await asyncio.gather(a.evaluate(MAKE,'i2'),n.evaluate(MAKE,'n2')); await a.wait_for_timeout(2500)
        x=await a.evaluate(IDS); y=await n.evaluate(IDS); await a.reload(); await n.reload(); await a.wait_for_timeout(5000); await n.wait_for_timeout(6000)
        ck('동시에 쓰고 새로고침',await a.evaluate(IDS)==x and await n.evaluate(IDS)==y and 'n2' not in x and 'i2' not in y); await a.close()
        # 드라이브 흉내: 폴더 이름·기록 표식, 인사 기록을 받아 와도 거부
        r=await n.evaluate("""async()=>{const X=NODONG;const calls=[];const s=await X.Sync.snapshot();X.Drive.find=async()=>({id:'z',modifiedTime:new Date().toISOString()});X.Drive.saveText=async(nm)=>{calls.push(nm)};
          X.Drive.readText=async()=>JSON.stringify({app:'insa-hoedok',v:1,t:Date.now()+1e9,docs:{}});const g=await X.Sync.pull();return [X.CFG.FOLDER,s.app,g.action,Object.keys(await X.Local.all()).length]}""")
        ck('드라이브 폴더·표식',r[:3]==['노동법 회독 앱','nodong-hoedok','bad'] and r[3]>0,r)
        r=await n.evaluate("""async()=>{const X=NODONG;const nm=[];X.Drive.find=async()=>null;X.Drive.saveText=async x=>{nm.push(x)};await X.Local.meta.put('pushedCounts',{b:50,d:10,m:10,h:40});let c='';try{await X.Sync.push()}catch(e){c=e.code}return [c,nm.map(x=>x.slice(0,7))]}""")
        ck('줄어듦 경고',r[0]=='shrink' and r[1]==['기록_확인필요'],r)
        # 화면: 목차·숫자·답안·판례·조문·빈칸 종류
        t=await n.evaluate("""()=>{const hs=heads(),m=headCounts();const f=s=>hs.find(h=>h.t.startsWith(s));const c=s=>m.get(f(s).id);const tr=buildTree();const an=[];(function w(x){x.forEach(k=>{if(k.ans)an.push(1);w(k.kids)})})(tr);
          return {top:tr.map(x=>x.h.t),c1:c('THEME 01'),c4:c('THEME 04'),sub:c('THEME 04-1'),ga:m.get(hs.find(h=>h.t==='1) 실질').id),ans:an.length,blk:answerBlocks().length,first:answerBlocks()[0].q+'/'+answerBlocks()[0].rows.length,themes:hs.filter(h=>(h.lv===1||h.lv===2)).length}}""")
        ck('목차 나무',t['top']==['PART 1 노동법 총론','PART 2 개별적 근로관계법'] and t['ans']==0,t); ck('목차 숫자',[t['c1'],t['c4'],t['sub'],t['ga']]==[3,2,2,2])
        ck('PART 바로가기',await n.locator('#tree .pjump button').count()==2)
        ck('분홍/초록/보라 빈칸',await n.evaluate("(()=>{renderPage(0);return [PG[0].ov.querySelectorAll('.bl.core.ag').length,PG[0].ov.querySelectorAll('.bl.core').length]})()")==[1,3])
        await n.click('#menuOpen'); await n.wait_for_timeout(400)
        for v,e in (('ag',700),('bk',1400),('mine',2),('quiz',2102)):
            await n.select_option('#sub select',v); ck('골라 보기 '+v,await n.evaluate("items('blanks').filter(inBQ).length")==e)
        await n.select_option('#sub select','0')
        for tab in ('#tabSc','#tabSt','#tabDm','#tabAn','#tabGz','#tabToc'):
            await n.click(tab); await n.wait_for_timeout(500); await n.screenshot(path=F+'/'+tab[1:]+'.png'); ck('탭 '+tab,len(await n.inner_text('#tree'))>5)
        await n.click('#tabAn'); await n.locator('#tree .gzi').first.click(); await n.wait_for_timeout(400); await n.click("#anv button:has-text('다음 하나 보기')"); await n.screenshot(path=F+'/an.png'); await n.click("#anv button:has-text('닫기')"); await n.click('#tabToc')
        # 단원 고르기
        await n.click("#sub button:has-text('단원 고르기')"); await n.wait_for_timeout(300); await n.screenshot(path=F+'/unit.png')
        await n.locator('.buc input').first.check(); await n.click("button:has-text('모든 빈칸 풀기')"); await n.wait_for_timeout(700)
        ck('단원 고르기',await n.evaluate("items('blanks').filter(inUnit).length")==36+4,await n.evaluate("items('blanks').filter(inUnit).length")); await n.click("#sub button:has-text('단원 해제')")
        # 검색(비슷한 글자)
        await n.fill('#q','사용종속'); await n.wait_for_timeout(500); ck('검색',await n.locator('#tree .res > *').count()>10); await n.fill('#q',''); await n.wait_for_timeout(300)
        # 실제 누르기: 형광펜 6색, 지우고 되돌리기, 새로고침 뒤 남는지
        await n.evaluate('jumpTo(300,.5)'); await n.wait_for_timeout(1200); await n.click('#hlBtn'); await n.wait_for_timeout(500)
        r=await n.evaluate("""()=>{const k0=U.add.hls.length;const ws=wordsOf(300).filter(w=>w[1]>.7);HLO.forEach((k,j)=>{U.hlc=k;const w=ws[j*4];mkTap(300,[w[0]+w[2]/2,w[1]+w[3]/2])});const k1=U.add.hls.length;const h=U.add.hls[k1-1].r[0];mkTap(300,[h[0]+h[2]/2,h[1]+h[3]/2]);const k2=U.add.hls.length;mkUndo();return [k1-k0,k2-k1,U.add.hls.length-k1]}""")
        ck('형광펜 6색·지우기·되돌리기',r==[6,-1,0],r); await n.screenshot(path=F+'/hl.png'); await n.click('#hlBtn'); await n.wait_for_timeout(1500)
        k=await n.evaluate(IDS)
        # 갑자기 꺼짐(기록이 많아 임시본을 미뤄 쓰는 경우까지)
        await n.evaluate("Store.pc.main=99")
        # 갑자기 꺼짐: 기기 저장을 막고 만든 뒤 탭을 바로 닫음
        await n.evaluate("Store.flush=async()=>{}"); await n.evaluate(MAKE,'kill'); await n.close(run_before_unload=False); n=await new(); await openapp(n,N)
        z=await n.evaluate(IDS); ck('갑자기 꺼져도 남음',all(q in z for q in ('m-kill','c-kill','d-kill','h-kill','메모 kill')) and all(i in z for i in json.loads(k)[0]))
        ck('r01 56쪽 메모가 r02로 복사되지 않음',await n.evaluate("Object.keys(NOTES).filter(k=>(NOTES[k].memos||[]).some(m=>m.id==='mm55')).join()")=='p55')
        # 화면 근처만 그리기
        q=await n.evaluate("PG.filter(p=>!p.dirty).length"); ck('처음 열 때 그린 쪽 수가 적음',q<80,q)
        for i in (690,350,5):
            await n.evaluate(f'jumpTo({i},.4)'); await n.wait_for_function(f"(()=>{{const v=document.querySelector('#viewer').getBoundingClientRect(),b=PG[{i}].box.getBoundingClientRect();return b.top<v.bottom&&b.bottom>v.top}})()",timeout=15000); await n.wait_for_timeout(600); ck(f'먼 쪽 {i}',await n.evaluate(f"PG[{i}].ov.querySelectorAll('.bl.core').length>=3&&!PG[{i}].dirty"))
        await n.evaluate('renderAll()'); q=await n.evaluate("PG.filter(p=>!p.dirty).length"); ck('다시 그릴 때도 근처만',q<80,q)
        cdp=await ctx.new_cdp_session(n); await cdp.send('Emulation.setCPUThrottlingRate',{'rate':4})
        ms=await n.evaluate("(()=>{const o={};for(const [k,f] of [['renderAll',()=>renderAll()],['renderTree',()=>renderTree()],['answerBlocks',()=>{ANB=null;answerBlocks()}]]){const t=performance.now();f();o[k]=Math.round(performance.now()-t)}return o})()"); print('4배 느린 CPU ms',ms); await cdp.send('Emulation.setCPUThrottlingRate',{'rate':1})
        # 오프라인
        await n.wait_for_timeout(1000); await ctx.set_offline(True); await n.goto(N+'app.html'); await n.wait_for_timeout(5000); ck('오프라인 노동법',await n.evaluate('D.pages.length')==700); await n.goto(I+'app.html'); await n.wait_for_timeout(3000); ck('오프라인 인사',await n.evaluate('D.pages.length')==12 and await n.title()=='인사노무관리론 회독'); await ctx.set_offline(False)
        ck('화면 오류 없음',not errs,errs[:4]); print('실패',bad); await b.close()
asyncio.run(main())
