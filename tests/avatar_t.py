# 🐶🐱 환축 얼굴 그림: 고양이=턱시도, 강아지=골든 그림으로 카드·목록에 나오는지 (저장소 폴더에서 실행)
import re,asyncio,os
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
      "h1":{"id":"h1","name":"초코","species":"dog","category":"외래","chartNo":"1111","logs":[]},
      "h2":{"id":"h2","name":"나비","species":"cat","category":"외래","chartNo":"2222","logs":[]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':390,'height':844})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file://'+os.path.abspath('index.html'),wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        def ok(n,c):print(('PASS' if c else 'FAIL'),n)
        a=await pg.evaluate("[...document.querySelectorAll('img.spi')].map(i=>i.alt+'|'+(i.naturalWidth>0))")
        ok('목록에 강아지·고양이 그림',any(x.startswith('강아지|true') for x in a) and any(x.startswith('고양이|true') for x in a))
        ok('이모지는 사라짐(카드 글자)',not await pg.evaluate("/[🐶🐱🐈]/u.test(document.querySelector('#list').textContent)"))
        await pg.click('[data-act=sel][data-id=h2]');await pg.wait_for_timeout(500)
        ok('카드 머리 고양이 그림',await pg.locator('.top .av img.spi[alt=고양이]').count()==1)
        ok('그림이 서로 다름',await pg.evaluate("SPIC.cat!==SPIC.dog"))
        print('errors',errs);await b.close()
asyncio.run(main())
