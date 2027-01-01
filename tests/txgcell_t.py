# ⏰ 칸 보기 💊 칸: 약 이름(급한 것부터 2개 + "+N") · 💊 줄 높이 = 🩺 줄 · ⚙ 관리 접힘 · 다 끝내면 펼친 칸 저절로 접힘 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/txgcell_t.py [--shots]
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
    elif patch: o.setdefault(ks[-1],{}).update(v)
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
# 하루 2번(BID) 약은 앱이 09:30·20:30에 다시 잡아요. 늦은 시각(지금-N분)이 그 시각과 같은 시(時) 칸이면 한 칸에 두 번 들어가
# "+1"이 "+4"로 바뀌어요(하루 중 몇 시간대에만 실패했음). 그래서 늦은 시각을 BID 시각과 다른 시 칸에 오도록 골라요.
def late_min():
    for m in range(95,95+8*60,5):
        d=time.localtime(now/1000-m*60);nx=time.localtime(now/1000-m*60+12*3600)
        if all(not(abs(d.tm_hour*60+d.tm_min-bh*60-bm)<90 or abs((d.tm_hour*60+d.tm_min)-(bh*60+bm))>=24*60-90) for bh,bm in((9,30),(20,30))) and d.tm_hour not in (9,20): return m
    return 95
LM=late_min()
def T(i,n,due,every,h=None):
    d={"id":"t%d"%i,"name":n,"due":now+int(due*60000),"every":every,"c":now-10*H}
    if h: d["h"]=h
    return d
DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"처치실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
 "h1":{"id":"h1","name":"초코","chartNo":"20231187","species":"dog","breed":"토이푸들","bw":"3.42","category":"입원","logs":[],"tasks":[
   T(1,"세파졸린 22 mg/kg IV",-20,12),T(2,"HR 측정",-20,2,[{"due":now-2*H-20*60000,"t":now-2*H-15*60000,"by":"김간호사","v":{"hr":118,"rr":28}}]),
   T(4,"경구약 PO · 메트로니다졸 (BID)",70,12)]},
 "h2":{"id":"h2","name":"나비","chartNo":"20240312","species":"cat","breed":"코숏","bw":"4.75","category":"입원","logs":[],"tasks":[
   T(5,"부프레노르핀 0.02 mg/kg IV",130,8),T(11,"마로피턴트 1 mg/kg SC",130,24),T(12,"파모티딘 0.5 mg/kg IV",130,12),T(13,"암피실린 22 mg/kg IV",130,8),T(6,"배뇨 관찰",-5,2)]},
 "h3":{"id":"h3","name":"까미","chartNo":"1001","species":"dog","breed":"말티즈","bw":"5.53","category":"입원","logs":[],"tasks":[
   T(8,"인슐린 1U SC",-LM,12),T(14,"세파졸린 22 mg/kg IV",-LM,12),T(15,"메트로니다졸 15 mg/kg IV",-LM,12),T(9,"혈당 측정",-LM,4)]},
 "h4":{"id":"h4","name":"두부","chartNo":"20210933","species":"dog","breed":"비숑","bw":"6.1","category":"호텔","logs":[],"tasks":[T(10,"아포퀠 PO",200,24)]}}}}})
ok=True
def check(n,c,info=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
SHOTS='--shots' in sys.argv
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1920,'height':1080},has_touch=True,device_scale_factor=2 if SHOTS else 1)
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("qls('txgrid','1');scrOpen('tx')");await pg.wait_for_timeout(1000)
        if SHOTS: await pg.screenshot(path='/tmp/txgcell_1.png')
        late=pg.locator('td[data-act=txgsel][data-id=h3][data-k=d].r').first
        txt=await late.inner_text()
        check('늦은 칸에 약 이름 · 늦은 것부터', '인슐린' in txt and '⚠' in txt, txt.replace('\n',' / '))
        check('3개면 2개 + "+1"', '+1' in txt, txt.replace('\n',' / '))
        check('용량·경로는 빼고 이름만', 'mg' not in txt and ' SC' not in txt and ' IV' not in txt, txt.replace('\n',' / '))
        many=await pg.evaluate("[...document.querySelectorAll('td[data-act=txgsel][data-id=h2][data-k=d]')].map(e=>e.innerText).filter(x=>x.includes('+'))")
        check('4개 걸린 칸은 2개 + "+2"', any('+2' in x for x in many), many)
        vis=await pg.evaluate("[...document.querySelectorAll('td.txc2.kdr .dmore')].every(b=>{const r=b.getBoundingClientRect(),c=b.closest('td').getBoundingClientRect();return r.width>0&&r.right<=c.right+1&&r.left>=c.left-1})")
        check('긴 이름이어도 "+N"은 칸 안에 보임', vis)
        po=await pg.evaluate("[...document.querySelectorAll('td[data-act=txgsel][data-id=h1][data-k=d]')].map(e=>e.innerText).join('|')")
        check('경구약은 "경구약 PO ·" 없이 약 이름', '메트로니다졸' in po and '경구약' not in po, po)
        hd=await pg.evaluate("Math.round(document.querySelector('tr.txgd td.txc2.kdr').getBoundingClientRect().height)")
        hm=await pg.evaluate("Math.round(document.querySelector('tr.txgm td.txc2').getBoundingClientRect().height)")
        check('💊 줄 높이 = 🩺 줄 높이', abs(hd-hm)<=4, (hd,hm))
        await late.tap();await pg.wait_for_timeout(600)
        check('펼치면 관리는 접혀 있음', await pg.evaluate("!!document.querySelector('.txgpr') && !document.querySelector('.txgpr .txgmg') && !document.querySelector('.txgpr [data-act=txgev]')"))
        if SHOTS: await pg.screenshot(path='/tmp/txgcell_2.png')
        await pg.evaluate("document.querySelector('.txgpr [data-act=txgmgt]').click()");await pg.wait_for_timeout(300)
        check('⚙ 관리 누르면 간격 버튼', await pg.evaluate("!!document.querySelector('.txgpr .txgmg [data-act=txgev]')"))
        await pg.evaluate("document.querySelector('.txgpr [data-act=txgmgt]').click()");await pg.wait_for_timeout(300)
        check('⚙ 관리 접기', await pg.evaluate("!document.querySelector('.txgpr .txgmg')"))
        n=await pg.locator('.txgpr [data-act=txdo]').count()
        check('펼친 칸에 할 처치 3개', n==3, n)
        for k in range(n):
            r=pg.locator('.txgpr [data-act=txdo]').first
            await r.tap();await pg.wait_for_timeout(250);await r.tap();await pg.wait_for_timeout(700)
            if k<n-1: check(f'{k+1}개 끝내도 아직 펼쳐짐', await pg.locator('.txgpr').count()==1)
        if SHOTS: await pg.screenshot(path='/tmp/txgcell_3.png')
        check('다 끝내면 펼친 칸 저절로 접힘', await pg.locator('.txgpr').count()==0)
        done=[t for t in get('/rooms/songpa-baro-care/care_patients/h3')['tasks'] if t['id'] in ('t8','t14','t15')]
        check('세 처치 모두 완료 기록', all(t.get('h') for t in done), [len(t.get('h') or []) for t in done])
        txt=await pg.locator('td[data-act=txgsel][data-id=h3][data-k=d].g').first.inner_text()
        check('완료 칸은 ✓', '✓' in txt, txt)
        # 관리 펼친 채로 끝내면 그대로 둠
        c=pg.locator('td[data-act=txgsel][data-id=h1][data-k=d]:not(:empty)').first
        await c.tap();await pg.wait_for_timeout(500)
        await pg.evaluate("document.querySelector('.txgpr [data-act=txgmgt]').click()");await pg.wait_for_timeout(300)
        r=pg.locator('.txgpr [data-act=txdo]').first
        await r.tap();await pg.wait_for_timeout(250);await r.tap();await pg.wait_for_timeout(700)
        check('관리 펼친 동안엔 안 접힘', await pg.locator('.txgpr').count()==1)
        # 측정: 🩺 칸은 바이탈 시트(세로 표)로 열리고, 기록해도 저절로 접히지 않음
        await pg.locator('td[data-act=txgsel][data-id=h3][data-k=m].r').first.tap();await pg.wait_for_timeout(500)
        check('🩺 칸은 바이탈 시트로 열림', await pg.locator('.txgpr .vs .vst').count()==1)
        await pg.fill('.vsi[data-k=bg]','120');await pg.click('[data-act=vssave]');await pg.wait_for_timeout(900)
        bg=[t for t in get('/rooms/songpa-baro-care/care_patients/h3')['tasks'] if t['id']=='t9'][0]
        check('혈당이 정기 처치(혈당 측정)에 기록', (bg.get('h') or [{}])[0].get('v')=={'bg':120}, bg.get('h'))
        check('🩺 시트는 기록해도 안 접힘', await pg.locator('.txgpr .vs').count()==1)
        print('errors',errs);check('errors 없음', not errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED')
asyncio.run(main())
