import re,asyncio,json,time
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
async def main():
    t=int(time.time()*1000);due=t-60000
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"1진료실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
      "h1":{"id":"h1","name":"용꾸","species":"dog","bw":"4","category":"입원","logs":[],"tasks":[{"id":"a","name":"세파졸린 IV 1mL (20mg/kg BID)","every":12,"due":due,"h":[]},{"id":"b","name":"파모티딘 IV 0.4mL (1mg/kg BID)","every":12,"due":due,"h":[]},{"id":"c","name":"트라마돌 IV 0.2mL (2mg/kg BID)","every":12,"due":due+3600000*3,"h":[]}]},
      "h2":{"id":"h2","name":"까불이","species":"cat","bw":"4","category":"입원","logs":[],"tasks":[{"id":"x","name":"세파졸린 IV 1mL (20mg/kg BID)","every":12,"due":due,"h":[]},{"id":"y","name":"파모티딘 IV 0.4mL (1mg/kg BID)","every":12,"due":due,"h":[]}]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':1280,'height':800})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/repo/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(500)
        await pg.evaluate("localStorage.setItem('shared','1')");await pg.reload();await pg.wait_for_timeout(2500)
        await pg.evaluate("scrOpen('tx',true)");await pg.wait_for_timeout(600)
        op=lambda:pg.evaluate("!!($('#whoM')&&$('#whoM').classList.contains('open'))")
        async def done(tid):
            await pg.click(f'#scr [data-act=txdo][data-t={tid}]');await pg.wait_for_timeout(150);await pg.click(f'#scr [data-act=txdo][data-t={tid}]');await pg.wait_for_timeout(900)
        await done('a');print('1개 끝(같은 시간 1개 남음) → 묻기?',await op())
        await done('b');print('같은 시간 다 끝 → 묻기?',await op(),await pg.evaluate("$('#whoS b').textContent"))
        await pg.fill('#whoIn','박간호');await pg.click('#whoS button.btn[data-act=whopick]');await pg.wait_for_timeout(2500)
        h=DB['rooms']['songpa-baro-care']['care_patients']['h1'];print('기록',[(x['id'],[(y.get('by'),y.get('pw')) for y in x.get('h',[])]) for x in h['tasks']]);print('로그',[l['text'][-22:] for l in h['logs']])
        # 세트 체크(처치 태블릿) 경로
        await pg.evaluate("S.who=null")
        await pg.evaluate("scrOpen('tab',true)");await pg.wait_for_timeout(600);await pg.click('[data-act=tabsel][data-id=h2]');await pg.wait_for_timeout(600)
        ticks=await pg.evaluate("[...document.querySelectorAll('#tkBody [data-act=tick]')].map(b=>b.dataset.t)");print('세트 체크',ticks)
        for i,tid in enumerate(ticks):
            await pg.click(f'#tkBody [data-act=tick][data-t={tid}] >> nth=0');await pg.wait_for_timeout(900)
            print(' ',tid,'체크 후 묻기?',await op())
        if await op():
            await pg.fill('#whoIn','김간호');await pg.click('#whoS button.btn[data-act=whopick]');await pg.wait_for_timeout(2500)
        print('로컬',await pg.evaluate("find('care','h2').tasks.map(t=>[t.id,(t.h||[]).map(h=>h.by+'/'+(h.pw||''))])"));await pg.wait_for_timeout(3000);h=DB['rooms']['songpa-baro-care']['care_patients']['h2'];print('요청',[x for x in LOG if 'care' in x][-8:]);print('세트 기록',[(x['id'],[y.get('by') for y in x.get('h',[])]) for x in h['tasks']])
        print('errors',errs);await b.close()
asyncio.run(main())
