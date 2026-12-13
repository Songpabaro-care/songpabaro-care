# 📋 카드 하단 복사: 추가를 안 누른 메모도 기록한 뒤 복사 (저장소 폴더에서 실행)
import re,asyncio,json,time,os
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
      "h1":{"id":"h1","name":"예시","species":"dog","category":"외래","chartNo":"1234","logs":[]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':390,'height':844},permissions=['clipboard-read','clipboard-write'])).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file://'+os.path.abspath('index.html'),wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.click('[data-act=sel][data-id=h1]');await pg.wait_for_timeout(500)
        await pg.fill('#note-h1','구토 1회');await pg.click('[data-act=notecopy]');await pg.wait_for_timeout(700)
        clip=await pg.evaluate("navigator.clipboard.readText()");logs=DB['rooms']['songpa-baro-care']['care_patients']['h1'].get('logs',[])
        def ok(n,c):print(('PASS' if c else 'FAIL'),n)
        ok('복사에 메모 포함','구토 1회' in clip);ok('기록 한 줄 저장',len(logs)==1);ok('입력칸 비움',await pg.input_value('#note-h1')=='')
        await pg.click('[data-act=notecopy]');await pg.wait_for_timeout(500)
        ok('다시 눌러도 기록 안 늘어남',len(DB['rooms']['songpa-baro-care']['care_patients']['h1'].get('logs',[]))==1)
        print('errors',errs);await b.close()
asyncio.run(main())
