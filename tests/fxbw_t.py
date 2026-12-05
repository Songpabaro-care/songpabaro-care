import re,asyncio,json,time
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
async def main():
    t=int(time.time()*1000)
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
      "h1":{"id":"h1","name":"용꾸","species":"dog","bw":"4","category":"입원","logs":[],"tasks":[{"id":"old","name":"💧 수액 확인 · 하트만(LRS) 500mL 10mL/h","every":4,"due":t+3600000,"h":[]}]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':1280,'height':900})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await pg.goto('file:///home/claude/repo/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("tkOpen('h1');S.fxOpen=true;S.fx.t=0;S.fx.rate='2.5';S.fx.mlh='';S.fx.cri={0:true};S.fx.crV=50;tkRender()");await pg.wait_for_timeout(400)
        print('CRI 이름',await pg.evaluate("fxCfg().cri.map(c=>c.n)"))
        await pg.evaluate("fxGo(find('care','h1'))");await pg.wait_for_timeout(500)
        print('걸린 처치',await pg.evaluate("find('care','h1').tasks.map(t=>[t.name.slice(0,70),t.fxg||'',t.fxi??''])"))
        await pg.click('#tkBody [data-act=bwpick]');await pg.wait_for_timeout(300);await pg.fill('#bwIn','5');await pg.wait_for_timeout(300)
        print('미리보기',await pg.evaluate("$('#bwPv').innerText"))
        await pg.screenshot(path='/home/claude/fxbw.png')
        await pg.click('#wpS [data-act=bwset]');await pg.wait_for_timeout(600)
        print('바뀐 처치',await pg.evaluate("find('care','h1').tasks.map(t=>[t.name.slice(0,80),t.fl?t.fl.mlh:''])"))
        # mL/h 직접 입력 수액은 그대로
        await pg.evaluate("S.fx.mlh='12';S.fx.cri={};fxGo(find('care','h1'))");await pg.wait_for_timeout(300)
        print('직접 mL/h 변화',await pg.evaluate("fxReweigh(find('care','h1'),6).map(x=>x.a+'→'+x.b)"))
        print('errors',errs);await b.close()
asyncio.run(main())
