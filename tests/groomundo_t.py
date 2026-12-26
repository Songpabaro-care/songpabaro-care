# ✂ 미용 체크: ↩ 방금 체크 취소 + 📅 날짜별 변화 표 (가짜 보관소에 지난 날짜 gm을 넣어 확인)
import asyncio,re,sys
src=open('tests/ckrep_t.py',encoding='utf-8').read().split('async def main(')[0];exec(src)
SHOT='--shot' in sys.argv
async def main():
    bad=[]
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"1","species":"dog","sex":"M","pe":{}}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2 if SHOT else 1)
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(1000)
        await pg.evaluate("S.sel.checkup='c1';render()");await pg.wait_for_timeout(400)
        await pg.click('.cksb[data-v=groom]');await pg.wait_for_timeout(500)
        und="document.querySelector('.grmwrap [data-act=grundo]')"
        if not await pg.evaluate(f"{und}.disabled"): bad.append('undo should start disabled')
        # 1) 전부 정상 → 취소하면 비어야 함
        await pg.click('[data-act=grall]');await pg.wait_for_timeout(300)
        n=await pg.evaluate("Object.keys(find('checkup','c1').pe).length")
        if n<10: bad.append('grall '+str(n))
        await pg.click('.grmwrap [data-act=grundo]');await pg.wait_for_timeout(300)
        n=await pg.evaluate("Object.keys(find('checkup','c1').pe).length")
        if n!=0: bad.append('undo grall '+str(n))
        # 2) 전부 정상 → 슬개골 G2 → 취소: G2만 사라지고 나머지는 남음
        await pg.click('[data-act=grall]');await pg.wait_for_timeout(300)
        await pg.locator('.grz[data-g=patL]').dispatch_event('click');await pg.wait_for_timeout(450)
        await pg.click('#gmS [data-act=gmv][data-v=G2]');await pg.wait_for_timeout(300)
        if (await pg.evaluate("find('checkup','c1').pe.mpl_a"))!='G2': bad.append('G2 not set')
        if await pg.evaluate(f"{und}.disabled"): bad.append('undo disabled after check')
        await pg.click('.grmwrap [data-act=grundo]');await pg.wait_for_timeout(300)
        pe=await pg.evaluate("find('checkup','c1').pe")
        if pe.get('mpl_a')!='-' or pe.get('hal')!='none': bad.append('undo G2 '+str(pe))
        # 3) 두 번 눌러 비운 것도 취소 가능
        await pg.locator('.grz[data-g=heart]').dispatch_event('click');await pg.locator('.grz[data-g=heart]').dispatch_event('click');await pg.wait_for_timeout(500)
        if (await pg.evaluate("find('checkup','c1').pe.mur")): bad.append('double clear')
        await pg.click('.grmwrap [data-act=grundo]');await pg.wait_for_timeout(300)
        if (await pg.evaluate("find('checkup','c1').pe.mur"))!='No murmur': bad.append('undo double')
        # 사진 찍기 버튼: 눌러서 사진 창이 열리고, 안내에 이름_번호가 나옴
        if '초코_1' not in await pg.evaluate("document.querySelector('.grmwrap').innerText"): bad.append('photo hint')
        await pg.click('.grmwrap [data-act=phopen]');await pg.wait_for_timeout(400)
        if not await pg.evaluate("document.querySelector('#phM.open')!==null") or '초코 사진' not in await pg.evaluate("document.querySelector('#phS').innerText"): bad.append('photo open')
        await pg.evaluate("document.querySelector('#phM').classList.remove('open')")
        # 4) 날짜별 변화 표: 지난 날짜 2개를 보관소에 넣고 열기
        await pg.evaluate("""S.ckHist={};S.ckHist[ckKey(find('checkup','c1'))]={
          '2026-11-01':{gm:{hal:'none',ging:'0',calc:'0',gear_a:'NRF',gear_b:'NRF',grhy:'regular',mur:'No murmur',gskin:'NRF',ghip_a:'NRF',ghip_b:'NRF',mpl_a:'-',mpl_b:'-',gtlf:'NRF',gtrf:'NRF',gtlh:'NRF',gtrh:'NRF'}},
          '2026-12-01':{gm:{hal:'none',ging:'0',calc:'0',gear_a:'erythema',gear_b:'NRF',grhy:'regular',mur:'Grade II/VI',gskin:'NRF',ghip_a:'NRF',ghip_b:'NRF',mpl_a:'G1',mpl_b:'-',gtlf:'NRF',gtrf:'NRF',gtlh:'NRF',gtrh:'NRF'}}};render()""")
        await pg.wait_for_timeout(300)
        await pg.click('.grmwrap [data-act=grhist]');await pg.wait_for_timeout(500)
        hd=await pg.evaluate("[...document.querySelectorAll('.grht thead th')].map(x=>x.innerText).join('|')")
        if hd!='|11/01|12/01|오늘': bad.append('head '+hd)
        row=await pg.evaluate("[...document.querySelectorAll('.grht tbody tr')].find(r=>r.querySelector('th').innerText==='슬개골 L')")
        r=await pg.evaluate("[...[...document.querySelectorAll('.grht tbody tr')].find(r=>r.querySelector('th').innerText==='슬개골 L').querySelectorAll('td')].map(x=>x.innerText+(x.classList.contains('chg')?'*':'')).join('|')")
        if r!='✓|G1*|✓*': bad.append('patL row '+r)
        e=await pg.evaluate("[...[...document.querySelectorAll('.grht tbody tr')].find(r=>r.querySelector('th').innerText==='귀 L').querySelectorAll('td')].map(x=>x.innerText).join('|')")
        if '발적' not in e or not e.endswith('|✓'): bad.append('ear row '+e)
        if SHOT: await pg.screenshot(path='/tmp/groom_hist.png',full_page=True)
        # 5) 요약 글에 변화가 들어감
        t=await pg.evaluate("(()=>{let c='';window.copy=(t)=>{c=t};grHistCopy('c1');return c})()")
        if '슬개골 L: 정상(11/01) → G1(12/01) → 정상(오늘)' not in t: bad.append('copy '+t)
        # 6) 보관용 요약(gm)에 오늘 값이 들어감
        gm=await pg.evaluate("ckSum(find('checkup','c1')).gm")
        if not gm or gm.get('mpl_a')!='-' : bad.append('ckSum.gm '+str(gm))
        # 접기
        await pg.click('.grmwrap [data-act=grhist]');await pg.wait_for_timeout(300)
        if await pg.locator('.grht').count(): bad.append('fold')
        ov=await pg.evaluate("document.documentElement.scrollWidth-innerWidth")
        if ov>2: bad.append('overflow')
        print('errors',errs);bad+=errs
    print('BAD',bad)
    sys.exit(1 if bad else 0)
asyncio.run(main())
