# 검진 바이탈 추세: 지난 검진 보관 요약의 심박·호흡수·혈압 + 오늘 값 → 앱 그래프·vitals.png 저장·📋 복사, 지난 기록 없으면 안내
import asyncio,re,sys,base64
src=open('tests/ckrep_t.py',encoding='utf-8').read().split('async def main(')[0];exec(src)
async def main():
    bad=[]
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"12345","species":"dog","sex":"M","pe":{"hr":"128","rr":"32","bp":"150"}}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1280,'height':1100},device_scale_factor=2,permissions=['clipboard-read','clipboard-write'])
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(1200)
        await pg.evaluate("S.sel.checkup='c1';S.oCat='PE';render()");await pg.wait_for_timeout(400)
        sm=await pg.evaluate("ckSum(find('checkup','c1'))");print('sum',sm)
        bad+=[] if (sm.get('hr'),sm.get('rr'),sm.get('bp'))==(128,32,150) else ['sum']
        bad+=[] if await pg.evaluate("!!document.querySelector('[data-act=vttrend]')") else ['no load button']
        await pg.evaluate("""S.ckHist['12345']={'2026-03-02':{hr:160,rr:48,bp:170},'2026-06-11':{hr:148,rr:40,bp:165},'2026-09-28':{hr:140,wt:5},'2026-10-30':{hr:132,rr:34,bp:155}};render()""");await pg.wait_for_timeout(400)
        bad+=[] if await pg.evaluate("document.querySelectorAll('.cctr svg polyline').length")==3 else ['3 panels']
        el=await pg.query_selector('.cctr');await el.scroll_into_view_if_needed();await pg.wait_for_timeout(200)
        await el.screenshot(path='/tmp/vt_app.png')
        await pg.evaluate("navigator.clipboard.writeText('x')");await pg.click('[data-act="vtpngc"]');await pg.wait_for_timeout(1500)
        d=await pg.evaluate("""(async()=>{const it=await navigator.clipboard.read();const b=await it[0].getType('image/png');const fr=new FileReader();return await new Promise(r=>{fr.onload=()=>r(fr.result);fr.readAsDataURL(b)})})()""")
        open('/tmp/vt_png.png','wb').write(base64.b64decode(d.split(',')[1]))
        bad+=[] if len(d)>20000 else ['clip']
        async with pg.expect_download() as dl: await pg.click('[data-act="vtpng"]')
        fn=(await dl.value).suggested_filename;print('download',fn);bad+=[] if fn=='vitals.png' else ['download']
        await pg.evaluate("S.ckHist['12345']={};render()")
        em=await pg.evaluate("[...document.querySelectorAll('.meta')].map(x=>x.innerText).find(t=>t.includes('📈'))") or ''
        bad+=[] if '아직 없어요' in em else ['empty']
        print('errs',errs);print('ALL OK' if not bad and not errs else 'FAIL '+str(bad))
asyncio.run(main())
