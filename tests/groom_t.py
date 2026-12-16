# 🐕 미용 체크(검진 화면 위 3칸 중 하나, Groom 서식): 피부 그림(등쪽) 부위 누르면 작은 창 · [✓ 정상] 한 번 · 이상 고르기 · 전부 정상 · 차트 글 [Post-grooming PE]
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
            DB['rooms']['songpa-baro-care']['checkup_patients']['c1']={"id":"c1","name":"초코","chartNo":"1","species":"dog","sex":"M","pe":{}};DB['rooms']['songpa-baro-care']['checkup_patients']['c2']={"id":"c2","name":"나비","chartNo":"2","species":"cat","sex":"F","pe":{}}
            ctx=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=2 if SHOT else 1)
            pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
            await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
            await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(1000)
            await pg.evaluate("S.sel.checkup='c1';render()");await pg.wait_for_timeout(400)
            # 위쪽 칸 3개: 건강검진 · 빠른 체크 · 미용 체크
            sg=await pg.evaluate("[...document.querySelectorAll('.cksb')].map(b=>b.querySelector('b').innerText.replace(/\\s*지금$/,'')).join('|')");print(sg)
            if sg!='건강검진|빠른 체크|미용 체크': bad.append('seg '+sg)
            tabs=await pg.evaluate("[...document.querySelectorAll('.otabs .otab')].map(b=>b.innerText.split('\\n')[0]).join('|')")
            if 'Groom' in tabs: bad.append('Groom tab in full '+tabs)
            await pg.click('.cksb[data-v=groom]');await pg.wait_for_timeout(500)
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
            pe0=await pg.evaluate("find('checkup','c1').pe")
            if pe0.get('hal')!='none' or pe0.get('ging')!='0' or pe0.get('calc')!='0': bad.append('oral normal '+str(pe0))
            # 슬개골 왼쪽 G2 (한 줄 선택은 누르면 바로 닫힘), 심장은 여러 칸
            await pg.locator('.grz[data-g=patL]').dispatch_event('click');await pg.wait_for_timeout(200)
            await pg.click('#gmS [data-act=gmv][data-v=G2]');await pg.wait_for_timeout(300)
            pe=await pg.evaluate("find('checkup','c1').pe")
            if pe.get('mpl_a')!='G2' or pe.get('mpl_b'): bad.append('pat '+str(pe))
            await pg.locator('.grz[data-g=heart]').dispatch_event('click');await pg.wait_for_timeout(200)
            await pg.click('#gmS [data-act=gmnorm]');await pg.wait_for_timeout(300)
            # 전부 정상 → 빈 곳만 채움(G2 그대로)
            await pg.click('[data-act=grall]');await pg.wait_for_timeout(300)
            pe=await pg.evaluate("find('checkup','c1').pe");print(pe)
            for k,v in {'hal':'none','ging':'0','calc':'0','gear_a':'NRF','gear_b':'NRF','grhy':'regular','mur':'No murmur','gskin':'NRF','ghip_a':'NRF','ghip_b':'NRF','mpl_a':'G2','mpl_b':'-','gtlf':'NRF','gtrf':'NRF','gtlh':'NRF','gtrh':'NRF'}.items():
                if pe.get(k)!=v: bad.append('fill '+k)
            st=await pg.evaluate("GRG.filter(g=>grmSt(find('checkup','c1'),g)==='bad').map(g=>g.g).join()");print('bad zones',st)
            if st!='patL': bad.append('bad '+st)
            # 구강: 종괴 있음 → 구강 그림에서 이빨 누르기 → 빨강, 흔들리는 이빨, 없음으로 되돌리기
            await pg.locator('.grz[data-g=oral]').dispatch_event('click');await pg.wait_for_timeout(200)
            await pg.click('#gmS [data-act=gmm][data-q=omloc][data-v=yes]');await pg.wait_for_timeout(300)
            if await pg.locator('#gmS .gmmouth .dt').count()<30: bad.append('mouth view')
            await pg.locator('#gmS .gmmouth .dt[data-n="208"]').dispatch_event('click');await pg.wait_for_timeout(300)
            await pg.locator('#gmS .gmmouth .dt[data-n="108"]').dispatch_event('click');await pg.wait_for_timeout(300)
            om=await pg.evaluate("find('checkup','c1').pe.omloc||''")
            if '108' not in om or '208' not in om or await pg.evaluate("dOmsR(find('checkup','c1')).length")!=2: bad.append('omloc '+om)
            if SHOT: await pg.screenshot(path='/tmp/groom_mouth.png')
            await pg.click('#gmS [data-act=gmmd]');await pg.wait_for_timeout(200)
            await pg.click('#gmS [data-act=gmm][data-q=gloose][data-v=yes]');await pg.wait_for_timeout(300)
            await pg.locator('#gmS .gmmouth .dt[data-n="404"]').dispatch_event('click');await pg.wait_for_timeout(300)
            await pg.click('#gmS [data-act=gmmd]');await pg.wait_for_timeout(200)
            if (await pg.evaluate("grmSt(find('checkup','c1'),GRG[0])"))!='bad': bad.append('oral bad')
            await pg.click('#gmS [data-act=gmm][data-q=rdec][data-v=yes]');await pg.wait_for_timeout(300)
            await pg.locator('#gmS .gmmouth .dt[data-n="104"]').dispatch_event('click');await pg.wait_for_timeout(300)
            await pg.locator('#gmS .gmmouth .dt[data-n="109"]').dispatch_event('click');await pg.wait_for_timeout(300)
            gd=await pg.evaluate("find('checkup','c1').pe.rdec")
            if gd!='504': bad.append('gdec '+str(gd))
            await pg.click('#gmS [data-act=gmmd]');await pg.wait_for_timeout(200)
            await pg.click('#gmS [data-act=gmv][data-q=hal][data-v=severe]');await pg.wait_for_timeout(200)
            await pg.click('#gmS [data-act=gmx]');await pg.wait_for_timeout(200)
            t0=await pg.evaluate("oText(find('checkup','c1'))")
            if '108' not in t0 or '208' not in t0 or '404' not in t0 or '504' not in t0 or 'Halitosis: severe' not in t0 or '[Dent]' not in t0: bad.append('oral text '+t0)
            await pg.locator('.grz[data-g=oral]').dispatch_event('click');await pg.wait_for_timeout(200)
            await pg.click('#gmS [data-act=gmnorm]');await pg.wait_for_timeout(300)
            pe1=await pg.evaluate("find('checkup','c1').pe")
            if pe1.get('omloc') or pe1.get('oms') or pe1.get('gloose') or pe1.get('rdec') or pe1.get('hal')!='none': bad.append('oral reset')
            # 피부 여러 개 선택 + 정상 고르면 나머지 빠짐
            await pg.locator('.grz[data-g=skin]').dispatch_event('click');await pg.wait_for_timeout(200)
            await pg.click('#gmS [data-act=gmv][data-v="nick / cut"]');await pg.click('#gmS [data-act=gmv][data-v=erythema]');await pg.wait_for_timeout(200)
            if (await pg.evaluate("find('checkup','c1').pe.gskin"))!='nick / cut, erythema': bad.append('multi')
            await pg.click('#gmS [data-act=gmx]');await pg.wait_for_timeout(200)
            t=await pg.evaluate("oText(find('checkup','c1'))");print(t)
            if '[Post-grooming PE]' not in t or 'G2' not in t or t.count('Halitosis')>1 or 'Within normal limits: Ears' not in t or 'Ears: LT' in t or 'Skin (after grooming): nick / cut, erythema' not in t or 'Skin (after grooming): nick / cut, erythema' not in t: bad.append('text')
            if await pg.evaluate("exTabs(find('checkup','c1')).map(c=>c.t).includes('Groom')"): bad.append('exTabs')
            ga=await pg.evaluate("groomAbn(find('checkup','c1'))")
            zs=[x['z'] for x in ga['items']] if ga else []
            if not ga or 'skin' not in zs or 'pat' not in zs or ga['total']!=13 or not any('nick' in x['t'] or '찢' in x['t'] or '베임' in x['t'] for x in ga['items']): bad.append('groomAbn '+str(ga))
            if 'ear' in zs or 'hip' in zs: bad.append('groomAbn normal leaked '+str(zs))
            # 고양이도 그림이 나옴
            await pg.evaluate("ckToGroom('c2')");await pg.wait_for_timeout(400)
            if await pg.locator('.grmsvg .grz').count()!=13: bad.append('cat')
        await b.close()
    print('errors',errs,'bad',bad)
    sys.exit(1 if (errs or bad) else 0)
asyncio.run(main())
