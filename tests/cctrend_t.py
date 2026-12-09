# CCECAI 점수 추세: 보관 요약에 합계(ccecai) 저장 · 지난 검진 불러오면 앱 그래프 · 보호자 이미지에 '점수 변화' · 지난 기록 없으면 안내
import asyncio,re,sys,base64
src=open('tests/ckrep_t.py',encoding='utf-8').read().split('async def main(')[0];exec(src)
async def main():
    bad=[]
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"12345","species":"dog","sex":"M","pe":{"cca":"1","ccp":"1","ccv":"0","ccs":"1","ccf":"0","ccw":"0","ccb":"0","cce":"0","ccr":"0"}}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1280,'height':1100},device_scale_factor=2,permissions=['clipboard-read','clipboard-write'])
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(1200)
        await pg.evaluate("S.sel.checkup='c1';S.oCat='CCECAI';render()");await pg.wait_for_timeout(400)
        print('before:',await pg.evaluate("document.querySelector('[data-act=cctrend]')?.textContent"))
        sm=await pg.evaluate("ckSum(find('checkup','c1'))");print('sum',sm);bad+=[] if sm.get('ccecai')==3 else ['sum']
        # 서버 PC 응답 흉내: labreq PUT 하면 labx에 ck 넣기
        await pg.evaluate("""S.ckHist['12345']={'2026-03-02':{ccecai:9,ccn:9,wt:5},'2026-05-11':{ccecai:7,ccn:9},'2026-07-20':{ccecai:5,ccn:9},'2026-09-28':{wt:5.2},'2026-10-30':{ccecai:4,ccn:9}};render()""");await pg.wait_for_timeout(400)
        el=await pg.query_selector('.cctr');await el.scroll_into_view_if_needed();await pg.wait_for_timeout(200)
        box=await pg.evaluate("(()=>{const r=document.querySelector('.cctr').closest('.meta').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
        bad+=[] if await pg.evaluate("document.querySelectorAll('.cctr circle').length")==5 else ['app dots']
        await pg.evaluate("navigator.clipboard.writeText('x')");await pg.click('[data-act="ccpngc"]');await pg.wait_for_timeout(1500)
        d=await pg.evaluate("""(async()=>{const it=await navigator.clipboard.read();const b=await it[0].getType('image/png');const fr=new FileReader();return await new Promise(r=>{fr.onload=()=>r(fr.result);fr.readAsDataURL(b)})})()""")
        h=await pg.evaluate("(async()=>{const im=new Image();im.src=arguments[0];await im.decode();return im.height})()".replace('arguments[0]',repr(d)))
        bad+=[] if h>2*1100 else ['png no trend %s'%h]
        await pg.evaluate("S.ckHist['12345']={};render()");em=(await pg.evaluate("document.querySelector('.meta')&&[...document.querySelectorAll('.meta')].map(x=>x.innerText).find(t=>t.includes('📈'))")) or '';bad+=[] if '아직 없어요' in em else ['empty']
        print('errs',errs);print('ALL OK' if not bad and not errs else 'FAIL '+str(bad))
asyncio.run(main())
