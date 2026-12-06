import re,asyncio,json,time
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
async def main():
    t=int(time.time()*1000)
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"검사실 PC","ok":True}},"rooms":{"songpa-baro-care":{"orders":{"o1":{"pname":"두부","tests":["LDDST"],"t":t-600000,"parts":{"lab":{"s":"wait"}}}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':1280,'height':800})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/repo/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        print('오더 로드',await pg.evaluate("!!(Q.ords&&Q.ords.o1)"))
        await pg.evaluate("stimStart('o1')");await pg.wait_for_timeout(800)
        st=DB['rooms']['songpa-baro-care']['orders']['o1'].get('stim');print('접수 시각',time.strftime('%H:%M',time.localtime(st['t']/1000)),[time.strftime('%H:%M',time.localtime(x['at']/1000)) for x in st['d']])
        await pg.click('#stimS [data-act=stimedit]');await pg.wait_for_timeout(300)
        await pg.click('#stimS [data-act=stimadj][data-v="-15"]');await pg.wait_for_timeout(200)
        print('미리보기',await pg.evaluate("$('#stimPv').innerText"))
        await pg.screenshot(path='/home/claude/stim.png')
        await pg.click('#stimS [data-act=stimset]');await pg.wait_for_timeout(800)
        st=DB['rooms']['songpa-baro-care']['orders']['o1'].get('stim');print('고친 뒤',time.strftime('%H:%M',time.localtime(st['t']/1000)),[time.strftime('%H:%M',time.localtime(x['at']/1000)) for x in st['d']],'기록',bool(st.get('ed')))
        # 미래 시각 막기
        await pg.evaluate("stimEdit('o1')");await pg.wait_for_timeout(200)
        fut=time.strftime('%H:%M',time.localtime(time.time()+3600));await pg.fill('#stimIn',fut);await pg.wait_for_timeout(200)
        print('미래 입력 처리',await pg.evaluate("$('#stimPv').innerText"))
        print('errors',errs);await b.close()
asyncio.run(main())
