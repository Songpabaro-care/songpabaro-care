# 🐕 미용 후 신체검사(Groom 탭): 서 있는 강아지 그림 번호 누르기 → 정상 채움/지움, 이상이면 빨강, 차트 글 [Post-grooming PE]
import asyncio,re,sys
src=open('tests/ckrep_t.py',encoding='utf-8').read().split('async def main(')[0];exec(src)
SHOT='--shot' in sys.argv
async def main():
    bad=[]
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"1","species":"dog","sex":"M","pe":{}}}}}})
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
            if n!=10: bad.append(f'zones{W}')
            ov=await pg.evaluate("document.documentElement.scrollWidth-innerWidth");print('overflow',ov)
            if ov>2: bad.append(f'overflow{W}')
            if W!=1280:
                await pg.locator('.grmwrap').scroll_into_view_if_needed()
                if SHOT: await pg.locator('.fs-Groom').screenshot(path=f'/tmp/groom_{W}.png')
                continue
            # 번호 누름 → 정상 채움
            for g in ['oral','ear','heart','skin','hip','pat','tlf','trf','tlh','trh']:
                await pg.locator(f'.grmleg [data-g="{g}"]').click();await pg.wait_for_timeout(150)
            pe=await pg.evaluate("find('checkup','c1').pe");print(pe)
            for k,v in {'goral':'NRF','gear_a':'NRF','gear_b':'NRF','grhy':'regular','gmur':'No murmur','gskin':'NRF','ghip_a':'NRF','gpat_b':'-','gtlf':'NRF','gtrf':'NRF','gtlh':'NRF','gtrh':'NRF'}.items():
                if pe.get(k)!=v: bad.append('fill '+k)
            st=await pg.evaluate("GRG.map(g=>grmSt(find('checkup','c1'),g)).join()");print(st)
            if st!='ok,ok,ok,ok,ok,ok,ok,ok,ok,ok': bad.append('st '+st)
            # 이상 하나 → 빨강, 누르면 지워지지 않고 그 칸으로
            await pg.evaluate("find('checkup','c1').pe.gpat_a='G2';render()");await pg.wait_for_timeout(300)
            st=await pg.evaluate("grmSt(find('checkup','c1'),GRG[5])")
            if st!='bad': bad.append('bad '+st)
            await pg.locator('.grmleg [data-g="pat"]').click();await pg.wait_for_timeout(300)
            if (await pg.evaluate("find('checkup','c1').pe.gpat_a"))!='G2': bad.append('abn cleared')
            # 정상 부위 다시 누르면 지움
            await pg.locator('.grmleg [data-g="oral"]').click();await pg.wait_for_timeout(200)
            if await pg.evaluate("find('checkup','c1').pe.goral"): bad.append('toggle')
            t=await pg.evaluate("oText(find('checkup','c1'))");print(t)
            if '[Post-grooming PE]' not in t or 'Patella (MPL): LT G2' not in t: bad.append('text')
            # 탭이 다른 환축 검진 진행률(신체검사 n/m)에 안 들어감
            ex=await pg.evaluate("exTabs(find('checkup','c1')).map(c=>c.t).includes('Groom')")
            if ex: bad.append('exTabs')
            if SHOT:
                await pg.add_style_tag(content='header,.topbar,.tabs,.soapbar,[class*=sticky],[class*=bar]{position:static!important}');await pg.locator('.fs-Groom').scroll_into_view_if_needed();await pg.locator('.fs-Groom').screenshot(path='/tmp/groom_1280.png')
        await b.close()
    print('errors',errs,'bad',bad)
    sys.exit(1 if (errs or bad) else 0)
asyncio.run(main())
