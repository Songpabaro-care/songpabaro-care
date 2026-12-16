# ✂ 건강검진 목록의 "미용 체크(외래만)" 버튼: 누르면 미용 체크 화면, 환축 고르기에는 외래만 (저장소 폴더에서 실행)
import re,asyncio,json,time,os
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
      "h1":{"id":"h1","name":"외래개","species":"dog","category":"외래","chartNo":"1111","logs":[]},
      "h2":{"id":"h2","name":"입원개","species":"dog","category":"입원","chartNo":"2222","logs":[]},
      "h3":{"id":"h3","name":"호텔개","species":"dog","category":"호텔","chartNo":"3333","logs":[]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':390,'height':844})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file://'+os.path.abspath('index.html'),wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        def ok(n,c):print(('PASS' if c else 'FAIL'),n)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(600)
        ok('미용 체크 버튼 있음',await pg.locator('[data-act=ckmode][data-v=g]').count()==1)
        await pg.click('[data-act=ckmode][data-v=g]');await pg.wait_for_timeout(600)
        ok('미용 체크 화면',await pg.evaluate("S.ckMode")=="groom")
        opts=await pg.evaluate("[...document.querySelectorAll('#ckPt option')].map(o=>o.textContent.trim())")
        ok('외래만 나옴 '+str(opts),any('외래개' in o for o in opts) and not any('입원개' in o or '호텔개' in o for o in opts))
        print('errors',errs);await b.close()
asyncio.run(main())
