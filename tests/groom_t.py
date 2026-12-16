# 🐕 미용 후 신체검사(Groom 탭): 피부 그림(등쪽) 부위 누르면 작은 창 · [✓ 정상] 한 번 · 이상 고르기 · 전부 정상 · 차트 글 [Post-grooming PE]
import asyncio,re,sys
src=open('tests/ckrep_t.py',encoding='utf-8').read().split('async def main(')[0];exec(src)
SHOT='--shot' in sys.argv
async def main():
    bad=[]
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"1","species":"dog","sex":"M","pe":{}},"c2":{"id":"c2","name":"나비","chartNo":"2","species":"cat","sex":"F","pe":{}}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        for W,H in [(1280,1000),(820,1100),(390,844)]:
            ctx=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=2 if SHOT else 1)
            pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
            await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
            await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(1000)
            await pg.evaluate("S.sel.checkup='c1';S.oCat='Groom';render()");await pg.wait_for_timeout(400)
            await pg.evaluate("(document.querySelector('[data-act=pqall]')||{click(){}}).click()");await pg.wait_for_timeout(300)
            n=await pg.locator('.grmsvg .grz').count();print(W,'zones',n)
            if n!=13: bad.append(f'zones{W}')
            ov=await pg.evaluate("document.documentElement.scrollWidth-innerWidth");print('overflow',ov)
            if ov>2: bad.append(f'overflow{W}')
            if W!=1280: continue
            # 부위 누르면 창 · 정상 한 번에 닫힘
            await pg.locator('.grz[data-g=oral]').dispatch_event('click');await pg.wait_for_timeout(200)
            if not await pg.evaluate("$('#gmM').classList.contains('open')"): bad.append('popup')
            await pg.click('#gmS [data-act=gmnorm]');await pg.wait_for_timeout(300)
            if await pg.evaluate("$('#gmM').classList.contains('open')"): bad.append('norm close')
            if (await pg.evaluate("find('checkup','c1').pe.goral"))!='NRF': bad.append('oral NRF')
            # 슬개골 왼쪽 G2 (한 줄 선택은 누르면 바로 닫힘), 심장은 여러 칸
            await pg.locator('.grz[data-g=patL]').dispatch_event('click');await pg.wait_for_timeout(200)
            await pg.click('#gmS [data-act=gmv][data-v=G2]');await pg.wait_for_timeout(300)
            pe=await pg.evaluate("find('checkup','c1').pe")
            if pe.get('gpat_a')!='G2' or pe.get('gpat_b'): bad.append('pat '+str(pe))
            await pg.locator('.grz[data-g=heart]').dispatch_event('click');await pg.wait_for_timeout(200)
            await pg.click('#gmS [data-act=gmnorm]');await pg.wait_for_timeout(300)
            # 전부 정상 → 빈 곳만 채움(G2 그대로)
            await pg.click('[data-act=grall]');await pg.wait_for_timeout(300)
            pe=await pg.evaluate("find('checkup','c1').pe");print(pe)
            for k,v in {'goral':'NRF','gear_a':'NRF','gear_b':'NRF','grhy':'regular','gmur':'No murmur','gskin':'NRF','ghip_a':'NRF','ghip_b':'NRF','gpat_a':'G2','gpat_b':'-','gtlf':'NRF','gtrf':'NRF','gtlh':'NRF','gtrh':'NRF'}.items():
                if pe.get(k)!=v: bad.append('fill '+k)
            st=await pg.evaluate("GRG.filter(g=>grmSt(find('checkup','c1'),g)==='bad').map(g=>g.g).join()");print('bad zones',st)
            if st!='patL': bad.append('bad '+st)
            # 피부 여러 개 선택 + 정상 고르면 나머지 빠짐
            await pg.locator('.grz[data-g=skin]').dispatch_event('click');await pg.wait_for_timeout(200)
            await pg.click('#gmS [data-act=gmv][data-v="nick / cut"]');await pg.click('#gmS [data-act=gmv][data-v=erythema]');await pg.wait_for_timeout(200)
            if (await pg.evaluate("find('checkup','c1').pe.gskin"))!='nick / cut, erythema': bad.append('multi')
            await pg.click('#gmS [data-act=gmx]');await pg.wait_for_timeout(200)
            t=await pg.evaluate("oText(find('checkup','c1'))");print(t)
            if '[Post-grooming PE]' not in t or 'Patella (MPL): LT G2' not in t or 'Skin (after grooming): nick / cut, erythema' not in t: bad.append('text')
            if await pg.evaluate("exTabs(find('checkup','c1')).map(c=>c.t).includes('Groom')"): bad.append('exTabs')
            # 고양이도 그림이 나옴
            await pg.evaluate("S.sel.checkup='c2';S.oCat='Groom';render()");await pg.wait_for_timeout(300);await pg.evaluate("(document.querySelector('[data-act=pqall]')||{click(){}}).click()");await pg.wait_for_timeout(300)
            if await pg.locator('.grmsvg .grz').count()!=13: bad.append('cat')
        await b.close()
    print('errors',errs,'bad',bad)
    sys.exit(1 if (errs or bad) else 0)
asyncio.run(main())
