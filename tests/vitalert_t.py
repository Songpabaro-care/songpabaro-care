# ⚠ 바이탈 조기 경보: 목표 범위 밖·3회 연속·쇼크 지수 → 현황판 이름 칸·환축 카드·간호사 폰 띠, 아이별 목표 범위 저장 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/vitalert_t.py [--shots]
import json,re,asyncio,time,sys
from playwright.async_api import async_playwright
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
    elif patch:
        t=o.setdefault(ks[-1],{})
        for kk,vv in v.items():   # 실제 Firebase처럼 'a/b' 경로 키도 반영
            q=t;ps=kk.split('/')
            for x in ps[:-1]: q=q.setdefault(x,{})
            if vv is None: q.pop(ps[-1],None)
            else: q[ps[-1]]=vv
    else: o[ks[-1]]=v
async def handle(route):
    r=route.request;u=r.url
    if 'accounts:signUp' in u: return await route.fulfill(json={"localId":"UIDtest99ZZ","idToken":"T","refreshToken":"R","expiresIn":"3600"})
    if 'securetoken' in u: return await route.fulfill(json={"user_id":"UIDtest99ZZ","id_token":"T","refresh_token":"R","expires_in":"3600"})
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if not m: return await route.abort()
    path=m.group(1)
    if r.method=='GET':
        if r.headers.get('accept')=='text/event-stream':
            return await route.fulfill(status=200,headers={"Content-Type":"text/event-stream"},body="event: put\ndata: "+json.dumps({"path":"/","data":get(path)})+"\n\n")
        return await route.fulfill(content_type='application/json',body=json.dumps(get(path)))
    body=r.post_data
    if r.method=='POST':
        key='-N%d'%int(time.time()*1000);setp(path+'/'+key,json.loads(body));return await route.fulfill(json={'name':key})
    v=json.loads(body) if body else None
    setp(path,v if r.method!='DELETE' else None,patch=r.method=='PATCH')
    return await route.fulfill(json=v)
now=int(time.time()*1000);H=3600000
def V(hrs,v):return {"due":now-int(hrs*H),"t":now-int(hrs*H),"by":"김간호사","v":v}
DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"처치실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
 "h1":{"id":"h1","name":"초코","chartNo":"20231187","species":"dog","bw":"3.42","category":"입원","logs":[],"tasks":[
   {"id":"t1","name":"체온 측정","due":now+H,"every":2,"c":now-10*H,"h":[V(6,{"t":38.4}),V(4,{"t":38.8}),V(2,{"t":39.3})]}]},
 "h2":{"id":"h2","name":"나비","chartNo":"20240312","species":"cat","bw":"4.75","category":"입원","logs":[],"tasks":[
   {"id":"t2","name":"바이탈 측정","due":now+H,"every":4,"c":now-10*H,"h":[V(3,{"hr":180,"rr":28,"t":38.6})]}]},
 "h3":{"id":"h3","name":"까미","chartNo":"1001","species":"dog","bw":"5.53","category":"입원","logs":[],"tasks":[
   {"id":"t3","name":"HR 측정","due":now+H,"every":2,"c":now-10*H,"h":[V(1,{"hr":130})]},{"id":"t4","name":"혈압 측정","due":now+H,"every":2,"c":now-10*H,"h":[V(1,{"bp":70})]}]},
 "h4":{"id":"h4","name":"두부","chartNo":"20210933","species":"dog","bw":"6.1","category":"입원","logs":[],"vr":{"rr":["",40]},"tasks":[
   {"id":"t5","name":"호흡수 측정","due":now+H,"every":2,"c":now-10*H,"h":[V(1,{"rr":36})]}]},
 "h5":{"id":"h5","name":"보리","chartNo":"777","species":"dog","bw":"8","category":"입원","logs":[],"tasks":[
   {"id":"t6","name":"체온 측정","due":now+H,"every":2,"c":now-30*H,"h":[V(20,{"t":40.5})]}]}}}}})
ok=True
def check(n,c,info=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
SHOTS='--shots' in sys.argv
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':390,'height':844},has_touch=True,device_scale_factor=2 if SHOTS else 1)
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        L=await pg.evaluate("Object.fromEntries(S.p.care.map(p=>[p.name,vaList(p).map(x=>x.lv+':'+x.m)]))")
        check('초코: 체온 3회 연속 상승(노랑)', L['초코']==['1:체온 3회 연속 상승'], L['초코'])
        check('나비(고양이 HR 180): 경보 없음', L['나비']==[], L['나비'])
        check('까미: 혈압 70 낮음(빨강) + 쇼크 지수(빨강)', set(L['까미'])=={'2:혈압 70 낮음','2:쇼크 지수 1.86'}, L['까미'])
        check('두부: 목표 범위 호흡 <40이면 36은 경보 없음', L['두부']==[], L['두부'])
        check('보리: 20시간 전 값은 안 봄', L['보리']==[], L['보리'])
        # 환축 카드
        await pg.click('[data-act=sel][data-id=h3]');await pg.wait_for_timeout(600)
        t=await pg.evaluate("(document.querySelector('.vac.r')||{}).innerText||''")
        check('까미 카드에 빨간 경보 띠·목표 범위 버튼', '혈압 70 낮음' in t and '쇼크 지수' in t and '목표 범위' in t, t.replace('\n',' / '))
        if SHOTS: await pg.locator('.vac').screenshot(path='/tmp/va_card.png')
        # 목표 범위 저장 (까미 혈압 하한 65)
        await pg.click('.vac [data-act=vropen]');await pg.wait_for_timeout(500)
        check('주의 창에 목표 범위 칸', await pg.evaluate("document.getElementById('al').classList.contains('open')&&document.querySelectorAll('#vrBox .vri').length===10"))
        if SHOTS: await pg.locator('#vrBox').screenshot(path='/tmp/va_range.png')
        await pg.fill('#vrBox .vri[data-k=bp][data-i="0"]','65');await pg.click('#vrBox [data-act=vrsave]');await pg.wait_for_timeout(700)
        vr=get('/rooms/songpa-baro-care/care_patients/h3/vr')
        check('목표 범위가 저장됨', vr and vr.get('bp')==[65,""], vr)
        L2=await pg.evaluate("vaList(find('care','h3')).map(x=>x.lv+':'+x.m)")
        check('하한 65로 바꾸면 혈압 경보는 빠지고 쇼크 지수만', L2==['2:쇼크 지수 1.86'], L2)
        await pg.fill('#vrBox .vri[data-k=hr][data-i="0"]','200');await pg.fill('#vrBox .vri[data-k=hr][data-i="1"]','100');await pg.click('#vrBox [data-act=vrsave]');await pg.wait_for_timeout(400)
        check('아래>위면 저장 안 함', get('/rooms/songpa-baro-care/care_patients/h3/vr').get('hr') is None)
        await pg.click('#vrBox [data-act=vrreset]');await pg.wait_for_timeout(500)
        check('기본으로 → 목표 범위 지움', get('/rooms/songpa-baro-care/care_patients/h3/vr') is None)
        await pg.evaluate("document.getElementById('al').classList.remove('open')")
        # 처치 현황판 칸 보기
        await pg.set_viewport_size({'width':1600,'height':900})
        await pg.evaluate("qls('txgrid','1');scrOpen('tx')");await pg.wait_for_timeout(1000)
        nm=await pg.evaluate("Object.fromEntries([...document.querySelectorAll('.txg td.nm')].map(td=>[td.querySelector('b').textContent.replace(td.querySelector('b .txph')?td.querySelector('b .txph').textContent:'','').trim(),(td.querySelector('.vab')||{}).className+'|'+((td.querySelector('.vab')||{}).innerText||'')]))")
        check('현황판 이름 칸: 초코 노랑 띠', nm.get('초코','').startswith('vab|') and '3회 연속 상승' in nm['초코'], nm.get('초코'))
        check('현황판 이름 칸: 까미 빨강 띠 +1', nm.get('까미','').startswith('vab r|') and '+1' in nm['까미'], nm.get('까미'))
        check('현황판 이름 칸: 나비 띠 없음', nm.get('나비','').startswith('undefined'), nm.get('나비'))
        if SHOTS: await pg.locator('.txg').screenshot(path='/tmp/va_board.png')
        # 간호사 폰
        await pg.set_viewport_size({'width':390,'height':844})
        await pg.evaluate("scrOpen('nurse')");await pg.wait_for_timeout(800)
        top=await pg.evaluate("[...document.querySelectorAll('#scr .nsn')].map(e=>e.innerText.replace('\\n',' '))")
        check('간호사 폰 맨 위에 경보 칸', any('경보' in x and x.startswith('2') for x in top), top)
        sec=await pg.evaluate("[...document.querySelectorAll('#scr .nsva')].map(e=>e.innerText)")
        check('간호사 폰 경보 목록 3줄(초코1·까미2)', len(sec)==3, sec)
        if SHOTS: await pg.screenshot(path='/tmp/va_nurse.png')
        # 소리: 빨간 경보는 한 번만
        r=await pg.evaluate("(()=>{localStorage.removeItem('vaSeen');let n=0;const o=window.qBeep;window.qBeep=()=>n++;localStorage.setItem('snd_ord','1');vaTick();vaTick();window.qBeep=o;return [n,JSON.parse(localStorage.getItem('vaSeen')).length]})()")
        check('빨간 경보 새로 생기면 한 번만 소리', r==[1,2], r)
        check('errors []', not errs, errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED')
asyncio.run(main())
