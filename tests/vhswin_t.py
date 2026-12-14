# 🪟 측정 화면 공유 방식: 기본은 모니터 공유, 크롭 화면의 "🪟 인투팍스 창만 찍기"로 창 공유(displaySurface=window)로 바뀌고 그 스트림은 재사용·영역 저장 키는 따로·모니터 공유(처방 스캐너와 같이 씀)는 그대로인지 (가짜 화면 공유 · 가짜 Firebase · 8123 서버 필요)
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
SHOT="""()=>{window.__gdm=[];navigator.mediaDevices.getDisplayMedia=async(o)=>{window.__gdm.push(o.video.displaySurface);const c=document.createElement('canvas');c.width=1200;c.height=700;const x=c.getContext('2d');
 const d=()=>{x.fillStyle='#000';x.fillRect(0,0,1200,700);x.fillStyle='#8899aa';x.fillRect(100,110,700,560);x.fillStyle='#fff';x.font='bold 26px sans-serif';x.fillText('PATIENT NAME 3305',130,150)};d();setInterval(d,100);return c.captureStream(10)}}"""
async def main():
    bad=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);ctx=await b.new_context(viewport={'width':1300,'height':800});pg=await ctx.new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await ctx.route(re.compile(r'^https://cdn\.jsdelivr\.net/'),lambda r:r.abort())
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(500)
        await pg.evaluate(SHOT)
        await pg.evaluate("window.vhsAuto=()=>({s:{fx:.1,fy:.15,fw:.6,fh:.8},n:{fx:.1,fy:.15,fw:.3,fh:.07}})")
        # 1) 기본 = 모니터 공유
        await pg.evaluate("document.getElementById('fcVh').click()");await pg.wait_for_selector('#vhsCrop canvas',timeout=8000)
        g=await pg.evaluate('window.__gdm');t1=await pg.inner_text('#vhsSh');print('기본',g,t1)
        if g!=['monitor']:bad.append('기본은 모니터 공유여야 함 %s'%g)
        if '인투팍스 창' not in t1:bad.append('전환 버튼 글자 %s'%t1)
        # 2) 창 공유로 전환
        await pg.click('#vhsSh');await pg.wait_for_selector('#vhsCrop canvas',timeout=8000);await pg.wait_for_timeout(400)
        g=await pg.evaluate('window.__gdm');t2=await pg.inner_text('#vhsSh');mode=await pg.evaluate("qls('vhsShare')");print('전환 뒤',g,t2,mode)
        if g!=['monitor','window']:bad.append('창 공유를 요청해야 함 %s'%g)
        if mode!='win':bad.append('설정이 저장돼야 함 %s'%mode)
        if '모니터' not in t2:bad.append('전환 버튼이 모니터로 바뀌어야 함 %s'%t2)
        st=await pg.evaluate("[rxsLive(),vstLive()]")
        if st!=[True,True]:bad.append('모니터(처방 스캐너) 공유는 그대로, 창 공유도 살아 있어야 함 %s'%st)
        # 3) 영역 저장 키는 창 모드 전용
        async with pg.expect_popup(timeout=8000) as pi:await pg.click('#vhsGo')
        pop=await pi.value;await pop.wait_for_timeout(500)
        keys=await pg.evaluate("[qls('vhsSelW')!=null,qls('vhsSel')!=null,qls('vhsNoSelW')!=null]");print('저장 키(창,모니터,번호창)',keys)
        if keys!=[True,False,True]:bad.append('창 모드 영역은 vhsSelW에만 저장돼야 함 %s'%keys)
        await pop.close()
        # 4) 다시 📏 → 스트림 재사용(공유 창을 다시 안 물음)
        await pg.evaluate("document.getElementById('fcVh').click()");await pg.wait_for_selector('#vhsCrop canvas',timeout=8000)
        g=await pg.evaluate('window.__gdm');print('다시 누른 뒤',g)
        if len(g)!=2:bad.append('창 공유를 다시 묻지 않아야 함 %s'%g)
        # 5) 모니터로 되돌리기
        await pg.click('#vhsSh');await pg.wait_for_selector('#vhsCrop canvas',timeout=8000);await pg.wait_for_timeout(300)
        mode=await pg.evaluate("qls('vhsShare')");st=await pg.evaluate("[rxsLive(),vstLive()]");g=await pg.evaluate('window.__gdm');print('되돌림',mode,st,g)
        if mode is not None:bad.append('모니터로 돌아가면 설정이 지워져야 함 %s'%mode)
        if st!=[True,False]:bad.append('창 공유는 멈추고 모니터 공유는 유지돼야 함 %s'%st)
        if len(g)!=2:bad.append('이미 있는 모니터 공유를 다시 쓰지 않았음 %s'%g)
        print('errors',errs)
        if errs:bad.append('페이지 오류')
        await b.close()
    print('bad',bad)
asyncio.run(main())
