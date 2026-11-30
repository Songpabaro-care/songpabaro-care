import re,asyncio,json,time
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
async def main():
    t=int(time.time()*1000)
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
      "h1":{"id":"h1","name":"초코","species":"dog","category":"입원","chartNo":"1234","adm":"2026-11-30","logs":[],"tasks":[{"id":"a","name":"경구약 PO (SID)","every":24,"due":t+3600000,"h":[]}]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':1280,'height':800})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/repo/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("tkOpen('h1')");await pg.wait_for_timeout(500)
        await pg.click('#tkBody [data-act=bwpick]');await pg.wait_for_timeout(300)
        vis=await pg.evaluate("(()=>{const i=$('#bwIn');const r=i.getBoundingClientRect();return document.elementFromPoint(r.x+10,r.y+10)===i})()");print('처치표: 입력창 맨 위',vis)
        await pg.fill('#bwIn','5.2');await pg.press('#bwIn','Enter');await pg.wait_for_timeout(2500)
        print('처치표 저장',DB['rooms']['songpa-baro-care']['care_patients']['h1'].get('bw'),await pg.evaluate("$('#tkBody [data-act=bwpick]').textContent"))
        await pg.evaluate("$('#tk').classList.remove('open')")
        await pg.evaluate("scrOpen('tab',true)");await pg.wait_for_timeout(700)
        await pg.click('[data-act=tabsel][data-id=h1]');await pg.wait_for_timeout(600)
        await pg.click('[data-act=bwpick][data-id=h1] >> visible=true');await pg.wait_for_timeout(300)
        vis=await pg.evaluate("(()=>{const i=$('#bwIn');const r=i.getBoundingClientRect();return document.elementFromPoint(r.x+10,r.y+10)===i})()");print('태블릿: 입력창 맨 위',vis)
        await pg.fill('#bwIn','5.6');await pg.click('#wpS [data-act=bwset]');await pg.wait_for_timeout(600)
        print('태블릿 저장',DB['rooms']['songpa-baro-care']['care_patients']['h1'].get('bw'),await pg.evaluate("[...document.querySelectorAll('[data-act=bwpick]')].map(x=>x.textContent)"))
        await pg.screenshot(path='/home/claude/bw_tab.png')
        print('errors',errs);await b.close()
asyncio.run(main())
