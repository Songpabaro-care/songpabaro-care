# 새 버전 알림: 내용이 같으면 안 뜨고, 진짜 새 버전이면 뜨고, 그 뒤에는 앱을 또 안 받음 (앱 전체 약 2.4MB)
import re,asyncio,json,time,sys
GOT=[];BAD=[]
def check(n,c,x=''):
    print(('PASS ' if c else 'FAIL ')+n+('' if c else ' → '+str(x)))
    if not c: BAD.append(n)
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
HTML=open('index.html',encoding='utf-8').read()
ST={"etag":'"a1"',"ver":None,"headfail":False}
async def page(route):
    r=route.request
    if r.method=="HEAD":
        if ST["headfail"]: return await route.abort()
        return await route.fulfill(status=200,headers={"etag":ST["etag"]},body="")
    body=HTML if not ST["ver"] else re.sub(r'(<span id="appv">)[^<]*',lambda m:m[1]+ST["ver"],HTML);GOT.append(1)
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
        check('처음에는 안 떠요',not await chk())
        ST["etag"]='"a2"';check('서버 표시값만 바뀜(내용 같음)',not await chk())
        ST["etag"]='"a3"';ST["headfail"]=True;check('연결 잠깐 끊김',not await chk())
        ST["headfail"]=False;check('다시 연결(표시값 달라도 내용 같음)',not await chk())
        ST["etag"]='"b1"';ST["ver"]='버전 12/04 15:30';GOT.clear();check('실제 새 버전이면 떠요',await chk());n=len(GOT)
        for _ in range(4): await chk()
        check('새로고침을 안 해도 앱을 또 안 받아요',n==1 and len(GOT)==1,(n,len(GOT)))
        await pg.evaluate("UPB.classList.remove('on');UP.snooze=0");check('알림을 닫아도 나중에 다시 떠요(안 받고)',await chk() and len(GOT)==1,len(GOT))
        ST["etag"]='"c1"';ST["ver"]='버전 12/05 09:00';check('또 새 버전이 나오면 한 번만 더 받아요',await chk() and len(GOT)==2,len(GOT))
        print('errors',errs);await b.close();sys.exit(1 if BAD or errs else 0)
asyncio.run(main())
