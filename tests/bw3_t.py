import re,asyncio,json,time
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
async def main():
    t=int(time.time()*1000)
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
      "h1":{"id":"h1","name":"용꾸","species":"dog","bw":"4.45","category":"입원","logs":[],"tasks":[
        {"id":"a","name":"세파졸린 IV 0.89mL (20mg/kg BID)","every":12,"due":t+3600000,"h":[],"rx":{"n":"세파졸린","d":20,"c":100,"f":"BID","i":0,"r":"IV"}},
        {"id":"b","name":"메트로니다졸 IV 8.9mL (10mg/kg BID · 30분 주입 · 17.8mL/h)","every":12,"due":t+3600000,"h":[],"rx":{"n":"메트로니다졸","d":10,"c":5,"f":"BID","i":30,"r":"IV"}},
        {"id":"c","name":"식이 급여","every":6,"due":t+3600000,"h":[]}]},
      "h2":{"id":"h2","name":"까불이","species":"cat","category":"입원","logs":[],"tasks":[{"id":"d","name":"경구약 PO (SID)","every":24,"due":t+3600000,"h":[]}]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':1280,'height':800})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/repo/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("scrOpen('tab',true)");await pg.wait_for_timeout(700)
        await pg.click('[data-act=tabsel][data-id=h1]');await pg.wait_for_timeout(600)
        print('알약',await pg.evaluate("(document.querySelector('.bwpill')||{}).textContent"),await pg.evaluate("(document.querySelector('.bwpill')||{}).title"))
        await pg.screenshot(path='/home/claude/bwpill1.png')
        await pg.click('.bwpill [data-act=bwpick]');await pg.wait_for_timeout(300)
        await pg.fill('#bwIn','5');await pg.wait_for_timeout(200)
        print('미리보기',await pg.evaluate("$('#bwPv').textContent"))
        await pg.screenshot(path='/home/claude/bwpill2.png')
        await pg.click('#wpS [data-act=bwset]');await pg.wait_for_timeout(2500)
        h=DB['rooms']['songpa-baro-care']['care_patients']['h1'];print('저장',h['bw'],[x['name'] for x in h['tasks']]);print('기록',[l['text'][:60] for l in h['logs']])
        print('알약 후',await pg.evaluate("(document.querySelector('.bwpill')||{}).textContent"),await pg.evaluate("(document.querySelector('.bwpill')||{}).title"))
        await pg.click('[data-act=tabsel][data-id=h2]');await pg.wait_for_timeout(600)
        print('체중 없음 알약',await pg.evaluate("(document.querySelector('.bwpill')||{}).textContent"),await pg.evaluate("(document.querySelector('.bwpill')||{}).className"))
        # 체크 해제하면 약 그대로
        await pg.click('[data-act=tabsel][data-id=h1]');await pg.wait_for_timeout(500);await pg.click('.bwpill [data-act=bwpick]');await pg.wait_for_timeout(300)
        await pg.fill('#bwIn','6');await pg.wait_for_timeout(200);await pg.uncheck('#bwRx');await pg.click('#wpS [data-act=bwset]');await pg.wait_for_timeout(2500)
        h=DB['rooms']['songpa-baro-care']['care_patients']['h1'];print('체크 해제 저장',h['bw'],[x['name'][:22] for x in h['tasks']])
        await pg.evaluate("$('#scr').classList.remove('open');tkOpen('h1')");await pg.wait_for_timeout(400)
        print('일반 처치표에는 알약 없음',await pg.evaluate("document.body.classList.contains('tkdock')"),await pg.evaluate("!!document.querySelector('#tkBody .bwpill')"))
        print('errors',errs);await b.close()
asyncio.run(main())
