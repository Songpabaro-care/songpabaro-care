# ⏰ 칸 보기: 펼친 칸에서 바로 처치 넣기 (＋ 약 · ⚡ 수시 주사 · ＋ 관찰·처치 · ⚡ 수시 처치) — 처치표 창을 열지 않고 누른 시간 그대로 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/txgadd_t.py
import json,re,asyncio,time,sys,os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'txgcell_t.py'),encoding='utf-8').read()
exec(src[:src.index('async def main')])
async def main():
    now=int(time.time()*1000);H=3600000
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"처치실 태블릿","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
     "h1":{"id":"h1","name":"초코","species":"dog","category":"입원","bw":"3.2","logs":[],"tasks":[{"id":"t1","name":"귀 세정","every":24,"due":now+H,"c":now-H}]},
     "h3":{"id":"h3","name":"나비","species":"cat","category":"입원","bw":"8.0","logs":[],"tasks":[]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else '/opt/pw-browsers/chromium');errs=[]
        ctx=await b.new_context(viewport={'width':1180,'height':820})
        pg=await ctx.new_page();pg.set_default_timeout(6000);pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://(?!localhost)'),handle)
        pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        async def ck(n,ok,x=''):
            print('PASS' if ok else 'FAIL',n,x)
            if not ok:errs.append(n)
        async def vis(sel):return await pg.locator(sel).count()>0 and await pg.locator(sel).first.is_visible()
        async def cell(pid,k,off):
            await pg.evaluate("(a)=>{const n=new Date();n.setMinutes(0,0,0);const t=+n+a[2]*3600000;[...document.querySelectorAll('[data-act=txgsel]')].find(e=>e.dataset.id===a[0]&&e.dataset.k===a[1]&&+e.dataset.ts===t).click()}",[pid,k,off]);await pg.wait_for_timeout(250)
        T="()=>find('care','h3').tasks.map(t=>[t.name,t.every,Math.round((t.due-(()=>{const n=new Date();n.setMinutes(0,0,0);return +n})())/3600000),!!t.sh])"
        await pg.click('#txBtn');await pg.wait_for_timeout(500)
        await cell('h3','d',2)
        lb=await pg.evaluate("()=>[...document.querySelectorAll('.txgadd button')].map(b=>b.textContent)")
        await ck('빈 💊 칸에 넣기 버튼 4개',lb==['＋ 약','⚡ 수시 주사','＋ 관찰·처치','⚡ 수시 처치'],lb)
        await pg.click('.txgadd [data-k=drug]');await ck('약 팝업이 처치표 창 없이 열림',await vis('#dpM') and not await vis('#tk'))
        await pg.locator('#dpM .dpc',has_text='파모티딘').first.click();await pg.wait_for_timeout(150)
        await ck('약을 고르면 용량 칸이 뜸(현황판에서 연 환축 기준)',await vis('#dpD') and '8kg' in await pg.inner_text('#dpM'))
        await pg.click('#dpM [data-act=dpfq][data-v=SID]');await pg.click('[data-act=dpgo]');await pg.wait_for_timeout(500)
        if await vis('#rsM'):await pg.fill('#rsWhy','시험');await pg.click('[data-act=rsok]');await pg.wait_for_timeout(400)
        t=await pg.evaluate(T)
        await ck('누른 시간(2시간 뒤)부터 약이 들어감',len(t)==1 and '파모티딘' in t[0][0] and t[0][1:]==[24,2,False],t)
        await ck('처치표 창은 안 열리고 현황판 칸에 보임',not await vis('#tk') and await pg.evaluate("()=>[...document.querySelectorAll('td.txc2.kdr')].some(e=>e.dataset.id==='h3'&&/파모티딘/.test(e.textContent))"))
        await cell('h3','m',3)
        lb=await pg.evaluate("()=>[...document.querySelectorAll('.txgadd button')].map(b=>b.textContent)")
        await ck('🩺 칸은 관찰·처치와 수시 처치만',lb==['＋ 관찰·처치','⚡ 수시 처치'],lb)
        await pg.click('.txgadd [data-k=obs]');await pg.locator('#obM button',has_text='체온 측정').first.click();await pg.locator('#obM button',has_text='처치 ·').click();await pg.wait_for_timeout(400)
        t=await pg.evaluate(T);await ck('관찰이 누른 시간(3시간 뒤)부터 들어감',len(t)==2 and t[1][0]=='체온 측정' and t[1][2]==3 and not t[1][3],t)
        await cell('h3','d',4);await pg.click('.txgadd [data-k=tx]');await pg.locator('#shM button',has_text='드레싱').first.click();await pg.wait_for_timeout(400)
        t=await pg.evaluate(T);await ck('앞 칸 수시 처치는 한 번짜리 예정',len(t)==3 and t[2][0]=='드레싱' and t[2][1]==0 and t[2][3],t)
        # 여러 개 한 번에
        n0=len(await pg.evaluate(T));await cell('h3','m',2);await pg.click('.txgadd [data-k=obs]');await ck('안 고르면 처치 버튼이 눌리지 않음',await pg.locator('#obGo').is_disabled())
        await pg.click('[data-act=obv4]');await ck('바이탈 4종은 이미 있는 체온을 빼고 3개',await pg.inner_text('#obGo')!='' and '3개' in await pg.inner_text('#obGo') and '체온' not in await pg.inner_text('#obSum'),await pg.inner_text('#obSum'))
        await pg.fill('#obName','눈 닦기');await pg.click('[data-act=obpick][data-v="혈당 측정"]')
        await ck('직접 쓴 이름이 남고 모두 5개, 권장 간격이 항목마다 보임',await pg.input_value('#obName')=='눈 닦기' and '5개' in await pg.inner_text('#obGo') and '4시간' in await pg.inner_text('#obSum'),await pg.inner_text('#obSum'))
        if '--shots' in sys.argv:await pg.screenshot(path='/tmp/ob_multi.png')
        await pg.click('[data-act=obpick][data-v="혈압 측정"]');await pg.click('#obGo');await pg.wait_for_timeout(400)
        t=(await pg.evaluate(T))[n0:];await ck('4개가 권장 간격대로 한 번에 들어감',[x[:3] for x in t]==[['심박수 측정',8,2],['호흡수 측정',8,2],['혈당 측정',4,2],['눈 닦기',4,2]],t)
        await cell('h1','m',2);await pg.click('.txgadd [data-k=obs]');await pg.click('[data-act=obv4]');await pg.click('#obM [data-act=obev][data-v="6"]');await pg.click('#obGo');await pg.wait_for_timeout(400)
        t=await pg.evaluate("()=>find('care','h1').tasks.slice(1).map(t=>[t.name,t.every])");await ck('간격을 고르면 모두 같은 간격',t==[['심박수 측정',6],['호흡수 측정',6],['체온 측정',6],['혈압 측정',6]],t)
        if '--shots' in sys.argv:await pg.wait_for_timeout(300);await pg.screenshot(path='/tmp/ob_after.png')
        await cell('h3','d',-2);tx=await pg.inner_text('.txgadd .meta');await ck('지난 칸은 "지금부터 넣기"로 알림','지금부터' in tx,tx)
        await cell('h1','d',1);await ck('처치가 있는 칸에도 넣기 버튼',await pg.locator('.txgadd button').count()==4 and '귀 세정' in await pg.inner_text('.txgp'))
        print('errors',errs);await b.close()
        if errs:sys.exit(1)
        print('ALL OK')
asyncio.run(main())
