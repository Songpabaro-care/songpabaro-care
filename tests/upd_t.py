import re,asyncio,json,time
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
HTML=open('index.html',encoding='utf-8').read()
ST={"etag":'"a1"',"ver":None,"headfail":False}
async def page(route):
    r=route.request
    if r.method=="HEAD":
        if ST["headfail"]: return await route.abort()
        return await route.fulfill(status=200,headers={"etag":ST["etag"]},body="")
    body=HTML if not ST["ver"] else HTML.replace('버전 11/30 22:31',ST["ver"])
    await route.fulfill(status=200,headers={"content-type":"text/html; charset=utf-8","etag":ST["etag"]},body=body)
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"1진료실 PC","ok":True}},"rooms":{"songpa-baro-care":{}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1280,'height':800},service_workers='block')
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://songpabaro-care\.github\.io/songpabaro-care/(index\.html)?(\?.*)?$'),page)
        await pg.route(re.compile(r'^https?://(?!songpabaro-care\.github\.io)'),handle)
        await pg.goto('https://songpabaro-care.github.io/songpabaro-care/',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        on=lambda:pg.evaluate("document.getElementById('upBan').classList.contains('on')")
        async def chk(): await pg.evaluate("upCheck()");await pg.wait_for_timeout(400);return await on()
        print('처음',await chk())
        ST["etag"]='"a2"';print('서버 표시값만 바뀜(내용 같음)',await chk())
        ST["etag"]='"a3"';ST["headfail"]=True;print('연결 잠깐 끊김',await chk())
        ST["headfail"]=False;print('다시 연결(표시값 달라도 내용 같음)',await chk())
        ST["etag"]='"b1"';ST["ver"]='버전 12/04 15:30';print('실제 새 버전',await chk())
        print('errors',errs);await b.close()
asyncio.run(main())
