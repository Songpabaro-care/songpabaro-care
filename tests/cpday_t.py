# 📅 케어 카드: 날짜 골라 복사 (기록이 여러 날이면 고른 날짜 것만 복사, '새 기록' 기준은 그대로) (저장소 폴더에서 실행)
import re,asyncio,json,time,os
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
async def main():
    L=[{"id":"l1700000000001","time":"09:00","d":"2026-12-14","text":"식욕 양호"},{"id":"l1700000000002","time":"10:00","d":"2026-12-15","text":"구토 1회"},{"id":"l1700000000003","time":"11:00","d":"2026-12-15","text":"수액 유지"}]
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
      "h1":{"id":"h1","name":"예시","species":"dog","category":"외래","chartNo":"1234","logs":L},"h2":{"id":"h2","name":"하나","species":"dog","category":"외래","chartNo":"1235","logs":L[:1]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':390,'height':844},permissions=['clipboard-read','clipboard-write'])).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file://'+os.path.abspath('index.html'),wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        def ok(n,c):print(('PASS' if c else 'FAIL'),n)
        await pg.click('[data-act=sel][data-id=h1]');await pg.wait_for_timeout(500)
        sel=pg.locator('select[data-cpday=h1]');ok('날짜 고르기 칸 있음',await sel.count()==1)
        ok('날짜 2개',await sel.locator('option').count()==3)
        await sel.select_option('2026-12-15');await pg.wait_for_timeout(600)
        clip=await pg.evaluate("navigator.clipboard.readText()")
        ok('12/15 것만 복사','구토 1회' in clip and '수액 유지' in clip and '식욕 양호' not in clip)
        ok('복사 시각(새 기록 기준) 안 바뀜',not DB['rooms']['songpa-baro-care']['care_patients']['h1'].get('cpAt'))
        ok('선택 칸 되돌아감',await sel.input_value()=='')
        await pg.click('[data-act=back]') if await pg.locator('[data-act=back]').count() else None
        print('errors',errs);await b.close()
asyncio.run(main())
