# 🦷 뿌리 흡수·잔존 치근: 뿌리별로 [흡수][잔존 치근] 켜고 끄기 → 차트 문구·그림 표시 — `python3 -m http.server 8123` 후 실행
import asyncio,re,sys
src=open('tests/ckrep_t.py',encoding='utf-8').read().split('async def main(')[0];exec(src)
async def main():
    bad=[]
    def check(n,c):
        print(("PASS " if c else "FAIL ")+n)
        if not c: bad.append(n)
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"0012345","species":"dog","sex":"M","pe":{"tfx":"204"}}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1180,'height':820})
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(1200)
        await pg.evaluate("S.sel.checkup='c1';S.oCat='Dent';render()");await pg.wait_for_timeout(2500)
        await pg.evaluate("dPerioOpen(find('checkup','c1'),108)");await pg.wait_for_timeout(200)
        check('3 root rows (3-root tooth)', await pg.evaluate("document.querySelectorAll('#dmS .drr').length")==3)
        await pg.click('#dmS [data-act=dpt][data-k=res][data-r=mb]');await pg.click('#dmS [data-act=dpt][data-k=ret][data-r=p]');await pg.click('#dmS [data-act=dpt][data-k=res][data-r=db]')
        check('chips toggle on', await pg.evaluate("document.querySelectorAll('#dmS .drr button.on').length")==3)
        await pg.click('#dmS [data-act=dpt][data-k=res][data-r=db]')
        check('chip toggles off', await pg.evaluate("document.querySelectorAll('#dmS .drr button.on').length")==2)
        await pg.click('[data-act="dpx"][data-v="save"]');await pg.wait_for_timeout(200)
        pe=await pg.evaluate("find('checkup','c1').pe")
        check('saved res/ret', pe['perio']['108'].get('res')=='mb' and pe['perio']['108'].get('ret')=='p')
        check('chart text', 'root resorption (mesiobuccal)' in pe['dperio'] and 'retained root (palatal)' in pe['dperio'])
        check('drawn in strip', await pg.evaluate("document.querySelectorAll('.lsvg path[style*=\"7c3aed\"]').length>0 && document.querySelectorAll('.lsvg rect[style*=\"475467\"]').length>0"))
        # 뿌리 1개 치아: 치아 전체 줄 1개, 문구에 괄호 없음
        await pg.evaluate("dPerioOpen(find('checkup','c1'),101)");await pg.wait_for_timeout(200)
        check('1 root row', await pg.evaluate("document.querySelectorAll('#dmS .drr').length")==1)
        await pg.click('#dmS [data-act=dpt][data-k=ret][data-r=w]');await pg.click('[data-act="dpx"][data-v="save"]');await pg.wait_for_timeout(200)
        check('single root text no paren', await pg.evaluate("/101 retained root(;|$)/.test(find('checkup','c1').pe.dperio)"))
        # 지우기
        await pg.evaluate("dPerioOpen(find('checkup','c1'),108)");await pg.wait_for_timeout(200)
        await pg.click('[data-act="dpx"][data-v="del"]');await pg.wait_for_timeout(200)
        check('delete clears', await pg.evaluate("!find('checkup','c1').pe.perio['108'] && !/108/.test(find('checkup','c1').pe.dperio)"))
        print('errors',errs)
        if errs: bad.append('errors')
        await b.close()
    print('FAILED' if bad else 'ALL PASS',bad);sys.exit(1 if bad else 0)
asyncio.run(main())
