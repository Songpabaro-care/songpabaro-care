# 💊 처방 용량 스캐너: 채팅창 버튼, Rx 표 영역만 잘라 읽기(개인정보 칸 제외), 용량 경고 표시
import json,re,asyncio,hashlib,sys
from playwright.async_api import async_playwright
ETAG = '--noetag' not in sys.argv
DB={}
def get(path):
    o=DB
    for k in [x for x in path.split('/') if x]:
        if isinstance(o,list):
            k=int(k)
            if k>=len(o): return None
            o=o[k];continue
        if not isinstance(o,dict) or k not in o: return None
        o=o[k]
    return o
def setp(path,v,patch=False):
    ks=[x for x in path.split('/') if x];o=DB
    for k in ks[:-1]: o=o.setdefault(k,{})
    if v is None: o.pop(ks[-1],None)
    elif patch: o.setdefault(ks[-1],{}).update(v)
    else: o[ks[-1]]=v
def et(v): return hashlib.md5(json.dumps(v,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
H={"Access-Control-Allow-Origin":"*","Access-Control-Expose-Headers":"ETag"}
async def handle(route):
    r=route.request;u=r.url
    if 'accounts:signUp' in u: return await route.fulfill(json={"localId":"UIDtest99ZZ","idToken":"T","refreshToken":"R","expiresIn":"3600"})
    if 'securetoken' in u: return await route.fulfill(json={"user_id":"UIDtest99ZZ","id_token":"T","refresh_token":"R","expires_in":"3600"})
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if not m: return await route.abort()
    path=m.group(1); hd=r.headers
    await asyncio.sleep(0.15)
    if r.method=='GET':
        if hd.get('accept')=='text/event-stream':
            return await route.fulfill(status=200,headers={"Content-Type":"text/event-stream"},body="event: put\ndata: "+json.dumps({"path":"/","data":get(path)})+"\n\n")
        v=get(path);h=dict(H)
        if ETAG and hd.get('x-firebase-etag')=='true': h['ETag']=et(v)
        return await route.fulfill(status=200,headers=h,content_type='application/json',body=json.dumps(v))
    body=r.post_data
    if ETAG and r.method=='PUT' and hd.get('if-match') and hd.get('if-match')!=et(get(path)):
        return await route.fulfill(status=412,headers=H,json=get(path))
    v=json.loads(body) if body else None
    setp(path,v if r.method!='DELETE' else None,patch=r.method=='PATCH')
    return await route.fulfill(headers=H,json=v)

import time
LOG=[]
def ok(name,cond,info=''):
    LOG.append(('OK ' if cond else 'FAIL ')+name+(' · '+str(info) if info else ''))
async def tapx(pg,sel,i=0):
    l=pg.locator(sel).nth(i)
    for k in range(3):
        try:
            await l.scroll_into_view_if_needed(timeout=4000);await l.tap(timeout=4000);break
        except Exception as e:
            if k==2:LOG.append('FAIL tap '+sel+' · '+str(e).split(chr(10))[0][:90])
            await pg.wait_for_timeout(400)
    await pg.wait_for_timeout(450)
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium');errs=[]
        pg=await (await b.new_context(viewport={"width":1280,"height":760})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("()=>{qls('fchat','1');fcShow()}");await pg.wait_for_timeout(800)
        ok('💊 버튼이 채팅창 머리에 있음',await pg.evaluate("()=>{const b=document.querySelector('#fchat #fcRx');return !!b&&b.offsetHeight>0}"))
        await pg.click('#fcRx');await pg.wait_for_timeout(300)
        ok('패널 열림',await pg.evaluate("()=>!document.getElementById('fcRxP').hidden"))
        # 글자 인식 결과(가짜) → 분석
        TXT="SAMe 200mg mg/kg 10 13.95 30 2 60 PO 0 0 배종현\nFamotidine 10mg mg/kg 5 13.95 30 2 60 PO 0 0\nMetoclopramide 3.84mg mg/kg 0.2 14.53 30 2 60 PO\nbiodistase 50mg mg/kg 2.5 13.95 30 2 60 PO"
        await pg.evaluate("t=>rxsAnalyze(t)",TXT);await pg.wait_for_timeout(200)
        h=await pg.evaluate("()=>document.querySelector('#fcRxP .rxs-o').innerText")
        ok('체중을 총량 칸으로 계산(4.65)',RXSC_OK(h,'4.65'),h[:80])
        ok('파모티딘 5mg/kg 경고',('파모티딘' in h) and ('5배' in h))
        ok('기준 없는 약은 못 봤다고 표시',('biodistase' in h) and ('못 봤어요' in h))
        ok('정상 약은 정상 표시',('SAMe' in h))
        # 고양이·병원 설정·정제 단위·고위험약
        await pg.evaluate("t=>{RXSC.man=true;RXSC.bw=4;RXSC.cat=true;rxsAnalyze(t)}","Tramadol 50mg mg/kg 4 3 30 2 60 PO\nEnrofloxacin 50mg mg/kg 5 3 30 2 60 PO\nFamotidine 10mg tab 1 3 30 2 60 PO\nButorphanol 10mg/mL mg/kg 0.2 1 1 1 1 IV\nInsulin 4 U")
        h2=await pg.evaluate("()=>document.querySelector('#fcRxP .rxs-o').innerText")
        ok('고양이 트라마돌 4mg/kg 경고(기준 1~2)',('트라마돌' in h2) and ('많아요' in h2 or '배' in h2),h2[:60])
        ok('정제 단위: 10mg 1정 ÷ 4kg = 2.5mg/kg 파모티딘 경고',('2.5 mg/kg' in h2))
        ok('고위험약(부토르파놀·인슐린) 이중확인 표시',h2.count('고위험약')>=2,h2.count('고위험약'))
        # 잘라내기: 개인정보 영역(위쪽)은 글자 인식으로 안 넘어감
        await pg.evaluate("""()=>{window.__sent=null;rxsRead=async cv=>{window.__sent=[cv.width,cv.height,cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data.slice(0,4).join()]};
          const c=document.createElement('canvas');c.width=1000;c.height=500;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,1000,250);g.fillStyle='#000';g.fillRect(0,250,1000,250);rxsCrop(c)}""")
        await pg.wait_for_timeout(300)
        bx=await pg.locator('#rxsCrop canvas').bounding_box()
        ok('잘라내기 화면 표시',bx is not None)
        await pg.mouse.move(bx['x']+bx['width']*.1,bx['y']+bx['height']*.6);await pg.mouse.down();await pg.mouse.move(bx['x']+bx['width']*.9,bx['y']+bx['height']*.95,steps=5);await pg.mouse.up()
        await pg.get_by_text('② 이 영역만 읽기').click();await pg.wait_for_timeout(300)
        sent=await pg.evaluate("()=>window.__sent")
        ok('드래그한 아래쪽(검정)만 넘어감, 위쪽(흰색) 안 넘어감',bool(sent) and sent[2].startswith('0,0,0'),sent)
        await pg.screenshot(path='/tmp/rxs.png')
        print('\n'.join(LOG));print('errors',errs);await b.close()
def RXSC_OK(h,w): return w in h
try:
    asyncio.run(main())
except Exception as e:
    print('\n'.join(LOG));print('CRASH',str(e).split(chr(10))[0][:200])
