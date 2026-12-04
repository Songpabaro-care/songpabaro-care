import re,asyncio,json,time
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
HTML=open('index.html',encoding='utf-8').read()
async def page(route):
    r=route.request
    if r.method=="HEAD": return await route.fulfill(status=200,headers={"etag":'"a"'},body="")
    await route.fulfill(status=200,headers={"content-type":"text/html; charset=utf-8"},body=HTML)
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"채팅 모니터","ok":True}},"rooms":{"songpa-baro-care":{}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=False,args=['--headless=new']) if False else await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        ctx=await b.new_context(viewport={'width':1280,'height':800},service_workers='block');errs=[]
        async def mk():
            pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route(re.compile(r'^https://songpabaro-care\.github\.io/songpabaro-care/(index\.html)?(\?.*)?$'),page)
            await pg.route(re.compile(r'^https?://(?!songpabaro-care\.github\.io)'),handle)
            await pg.goto('https://songpabaro-care.github.io/songpabaro-care/',wait_until='domcontentloaded');await pg.wait_for_timeout(2500);return pg
        mon=await mk()
        print('PIP 지원',await mon.evaluate("!!window.documentPictureInPicture"))
        # 📌 띄우기 (사용자 클릭)
        await mon.evaluate("qls('fchat','1');fcShow()");await mon.wait_for_timeout(300)
        await mon.click('#fcPip',force=True);await mon.wait_for_timeout(800)
        print('띄움',await mon.evaluate("!!FC.pip"),'주인 탭',await mon.evaluate("sessionStorage.getItem('fcpipOwn')"))
        await mon.reload();await mon.wait_for_timeout(3500)
        print('새로고침 후: 창',await mon.evaluate("!!FC.pip"),'띠',await mon.evaluate("!!document.querySelector('#fcBan.on')"))
        await mon.mouse.click(600,400);await mon.wait_for_timeout(800)
        print('한 번 클릭 후: 창',await mon.evaluate("!!FC.pip"),'띠',await mon.evaluate("!!document.querySelector('#fcBan.on')"))
        main=await mk();await main.wait_for_timeout(1500)
        await main.mouse.click(600,400);await main.wait_for_timeout(800)
        print('본 화면 탭 클릭: 본 탭이 띄움?',await main.evaluate("!!FC.pip"),'모니터 창 유지',await mon.evaluate("!!FC.pip"),'본 탭 띠',await main.evaluate("!!document.querySelector('#fcBan.on')"))
        # 다른 작은 창이 열려 닫힘 → 띠
        await mon.evaluate("FC.pip.close()");await mon.wait_for_timeout(3000)
        print('다른 이유로 닫힘: 원함 유지',await mon.evaluate("qls('fcpip')"),'띠',await mon.evaluate("!!document.querySelector('#fcBan.on')"))
        await mon.click('#fcBan .x');await mon.wait_for_timeout(300)
        print('안 띄우기: ',await mon.evaluate("qls('fcpip')"),await mon.evaluate("!!document.querySelector('#fcBan.on')"))
        print('errors',errs);await b.close()
asyncio.run(main())
