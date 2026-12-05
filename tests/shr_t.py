import re,asyncio,json,time
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True},"U2":{"name":"1진료실 PC","ok":True}},"rooms":{"songpa-baro-care":{}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':390,'height':844})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/repo/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("$('#dv').classList.add('open');devLoad()");await pg.wait_for_timeout(500)
        await pg.evaluate("document.querySelectorAll('details.dvg').forEach(x=>x.open=true)")
        await pg.click('[data-act=devshr][data-u=U2]');await pg.wait_for_timeout(600)
        print('지정',DB['devices']['U2'].get('shared'),await pg.evaluate("(document.querySelector('[data-act=devshr][data-u=U2]')||{}).textContent"))
        await pg.click('[data-act=devshr][data-u=U2]');await pg.wait_for_timeout(600)
        print('해제',DB['devices']['U2'].get('shared'))
        await b.close()
    # 그 기기에서: 원장 지정이 로컬 설정보다 우선
    DB['devices']['UIDtest99ZZ']['shared']=True;DB['admins']={"UIDadmin":True}
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg=await (await b.new_context(viewport={'width':390,'height':844})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/repo/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(500)
        await pg.evaluate("localStorage.setItem('shared','0')");await pg.reload();await pg.wait_for_timeout(2500)
        print('원장 지정 켬 + 로컬 끔 → 공용?',await pg.evaluate("isShared()"),await pg.evaluate("S.devShared"))
        DB['devices']['UIDtest99ZZ']['shared']=False
        await pg.evaluate("(async()=>{const r=await fetch(`${DBH}/devices/${AU.uid}.json`);const d=await r.json();S.devShared=typeof d.shared==='boolean'?d.shared:null})()");await pg.wait_for_timeout(300)
        print('원장이 해제 → 공용?',await pg.evaluate("isShared()"))
        print('errors',errs);await b.close()
asyncio.run(main())
