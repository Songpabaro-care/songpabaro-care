import re,asyncio,json,time
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
      "h1":{"id":"h1","name":"초코","species":"dog","breed":"말티즈","category":"입원","chartNo":"1234","adm":"2026-11-30","logs":[]},
      "h2":{"id":"h2","name":"나비","species":"cat","breed":"코숏","category":"호텔","chartNo":"5678","bw":"4.1","adm":"2026-11-30","logs":[]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':390,'height':844})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/repo/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.click('[data-act=sel][data-id=h1]');await pg.wait_for_timeout(500)
        print('버튼',await pg.evaluate("[...document.querySelectorAll('[data-act=bwpick]')].map(b=>b.textContent)"))
        await pg.click('[data-act=bwpick][data-id=h1]');await pg.wait_for_timeout(300)
        await pg.screenshot(path='/home/claude/bw1.png')
        await pg.fill('#bwIn','3,45');await pg.press('#bwIn','Enter');await pg.wait_for_timeout(700)
        h=DB['rooms']['songpa-baro-care']['care_patients']['h1'];print('저장',h.get('bw'),[l['text'] for l in h.get('logs',[])][:1])
        print('버튼 후',await pg.evaluate("(document.querySelector('[data-act=bwpick][data-id=h1]')||{}).textContent"))
        await pg.click('[data-act=bwpick][data-id=h1]');await pg.wait_for_timeout(300);await pg.fill('#bwIn','abc');await pg.click('[data-act=bwset]');await pg.wait_for_timeout(300)
        print('잘못된 값 후',DB['rooms']['songpa-baro-care']['care_patients']['h1'].get('bw'))
        await pg.screenshot(path='/home/claude/bw2.png')
        print('errors',errs);await b.close()
asyncio.run(main())
