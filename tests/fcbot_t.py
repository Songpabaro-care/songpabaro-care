# 💬 떠 있는 채팅창: "아래 비우기"(fcbot) 값만큼 화면 아래를 비워 두는지 (가짜 Firebase · 8123 서버 필요)
import asyncio,glob,re,json
from urllib.parse import unquote
from playwright.async_api import async_playwright
DB={"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"Barotab1","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{},"checkup_patients":{}}}}
def get(path):
    o=DB
    for k in [x for x in path.split('/') if x]:
        if not isinstance(o,dict) or k not in o:return None
        o=o[k]
    return o
async def handle(route):
    r=route.request;u=r.url
    if 'accounts:signUp' in u:return await route.fulfill(json={"localId":"UIDtest99ZZ","idToken":"T","refreshToken":"R","expiresIn":"3600"})
    if 'securetoken' in u:return await route.fulfill(json={"user_id":"UIDtest99ZZ","id_token":"T","refresh_token":"R","expires_in":"3600"})
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if not m:return await route.abort()
    path=unquote(m.group(1))
    if r.method=='GET':
        if r.headers.get('accept')=='text/event-stream':
            return await route.fulfill(status=200,headers={"Content-Type":"text/event-stream"},body="event: put\ndata: "+json.dumps({"path":"/","data":get(path)})+"\n\n")
        return await route.fulfill(status=200,headers={"Content-Type":"application/json"},body=json.dumps(get(path)))
    return await route.fulfill(json={})
async def main():
    bad=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);pg=await (await b.new_context(viewport={'width':1200,'height':800})).new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(500)
        await pg.evaluate("document.getElementById('fchat').style.display='flex'")
        r0=await pg.evaluate("(()=>{const e=document.getElementById('fchat');fcPlace(10,99999);return [parseFloat(e.style.top),e.offsetHeight,innerHeight]})()")
        await pg.evaluate("localStorage.setItem('fcbot','200')")
        r1=await pg.evaluate("(()=>{const e=document.getElementById('fchat');fcPlace(10,99999);return [parseFloat(e.style.top),e.offsetHeight,innerHeight]})()")
        print('기본',r0,'200px',r1)
        if r0[0]+r0[1]>r0[2]-40:bad.append('기본 여백이 줄어듦 %s'%r0)
        if r1[0]+r1[1]>r1[2]-200+1:bad.append('아래 200px을 안 비움 %s'%r1)
        await pg.evaluate("localStorage.setItem('fcbot','0');localStorage.setItem('fcx','100');localStorage.setItem('fcy','450');fcPlace(100,450)")
        t0=await pg.evaluate("parseFloat(document.getElementById('fchat').style.top)")
        await pg.set_viewport_size({'width':1200,'height':500});await pg.wait_for_timeout(300)
        t1=await pg.evaluate("parseFloat(document.getElementById('fchat').style.top)")
        await pg.set_viewport_size({'width':1200,'height':800});await pg.wait_for_timeout(300)
        t2=await pg.evaluate("parseFloat(document.getElementById('fchat').style.top)")
        print('창이 작아졌다 커질 때 위치',t0,t1,t2)
        if not(t1<t0 and t2==t0):bad.append('창이 다시 커져도 원래 자리로 안 돌아옴 %s %s %s'%(t0,t1,t2))
        await b.close()
    print('bad',bad,'errors',errs)
asyncio.run(main())
