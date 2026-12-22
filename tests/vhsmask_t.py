# 📏 영상 크롭: 번호 머리글 칸이 영상 안에 걸치면 그 부분이 검게 가려져 측정 창으로 가는지, 번호 칸이 없어도 왼쪽 위 이름 자리는 가려지는지, 가리기를 끄면 경고하는지 (index.html → vhs.html 팝업 · 가짜 Firebase · 8123 서버 필요)
import json,re,asyncio,glob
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
SHOT="""()=>{navigator.mediaDevices.getDisplayMedia=async()=>{const c=document.createElement('canvas');c.width=1200;c.height=700;const x=c.getContext('2d');
 const d=()=>{x.fillStyle='#000';x.fillRect(0,0,1200,700);x.fillStyle='#8899aa';x.fillRect(100,110,700,560);x.fillStyle='#fff';x.font='bold 26px sans-serif';x.fillText('PATIENT NAME 3305',130,150)};d();setInterval(d,100);return c.captureStream(10)}}"""
async def run(sel,nosel,am=True):
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);ctx=await b.new_context(viewport={'width':1300,'height':800});pg=await ctx.new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await ctx.route(re.compile(r'^https://cdn\.jsdelivr\.net/'),lambda r:r.abort())
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(500)
        await pg.evaluate("(a)=>{localStorage.setItem('vhsSel',JSON.stringify(a[0]));if(a[1])localStorage.setItem('vhsNoSel',JSON.stringify(a[1]));else localStorage.removeItem('vhsNoSel')}",[sel,nosel])
        await pg.evaluate(SHOT)
        await pg.evaluate('window.vhsAuto=()=>null')  # 자동 제안을 꺼서, 저장된 칸(또는 번호 칸 없음)만으로 확인
        await pg.evaluate("document.getElementById('fcVh').click()");await pg.wait_for_selector('#vhsCrop canvas',timeout=8000)
        if not am:await pg.uncheck('#vhsAm')
        if not nosel and not am:
            await pg.click('#vhsGo');await pg.wait_for_timeout(300)
            warn=await pg.inner_text('#vhsCrop div')
            still=await pg.locator('#vhsCrop').count()
            async with pg.expect_popup(timeout=8000) as pi:await pg.click('#vhsGo')
        else:
            warn='';still=0
            async with pg.expect_popup(timeout=8000) as pi:await pg.click('#vhsGo')
        pop=await pi.value
        await pop.wait_for_function("window.__vhs&&window.__vhs.base",timeout=15000);await pop.wait_for_timeout(300)
        r=await pop.evaluate("""()=>{const b=__vhs.base,g=b.getContext('2d');const px=(x,y)=>Array.from(g.getImageData(Math.round(x),Math.round(y),1,1).data).slice(0,3);
          return {w:b.width,h:b.height,topleft:px(20,10),mid:px(b.width*.7,b.height*.6),text:px(35,40),masked:null}}""")
        await b.close();return r,warn,still,errs
async def main():
    bad=[]
    # 영상 칸 안에 번호 머리글이 걸침: 화면 좌표 기준 영상 (100,110)-(800,670), 머리글 (110,120)-(470,190)
    sel={"fx":100/1200,"fy":110/700,"fw":700/1200,"fh":560/700};nos={"fx":110/1200,"fy":120/700,"fw":360/1200,"fh":70/700}
    r,warn,still,e1=await run(sel,nos);print('가림',r)
    if r['topleft']!=[0,0,0] or r['text']!=[0,0,0]:bad.append('머리글 걸친 부분이 안 가려짐 %s'%r)
    if r['mid']==[0,0,0]:bad.append('영상 전체가 검게 됨 %s'%r)
    r2,warn2,still2,e2=await run(sel,None,False);print('가리기 끄고 번호 칸 없음 경고:',warn2[:60])
    if '번호 칸을 지정하지 않으면' not in warn2:bad.append('번호 칸 없을 때 경고가 안 뜸')
    r3,warn3,still3,e3=await run(sel,None);print('번호 칸 없어도 이름 자리 가림',r3)
    if r3['topleft']!=[0,0,0] or r3['text']!=[0,0,0] or r3['mid']==[0,0,0]:bad.append('번호 칸 없을 때 이름 자리 가림 이상 %s'%r3)
    print('bad',bad,'errors',e1+e2+e3)
asyncio.run(main())
