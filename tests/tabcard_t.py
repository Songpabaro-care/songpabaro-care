# ⏰ 칸 보기 💊 칸: 약 이름(급한 것부터 2개 + "+N") · 💊 줄 높이 = 🩺 줄 · ⚙ 관리 접힘 · 다 끝내면 펼친 칸 저절로 접힘 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/tabcard_t.py [--shots]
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
        ctx=await b.new_context(viewport={'width':1280,'height':800},has_touch=True,device_scale_factor=1)
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("scrOpen('tab')");await pg.wait_for_timeout(1000)
        n=await pg.evaluate("[document.querySelectorAll('.tabi [data-act=phopen]').length,document.querySelectorAll('.tabi [data-act=pmore]').length]")
        check('왼쪽 카드마다 📷 · ⋯',n==[4,4],n)
        sz=await pg.evaluate("[...document.querySelectorAll('.tabi .tbx')].every(e=>{const r=e.getBoundingClientRect();return r.width>=34&&r.height>=30})")
        check('터치하기 충분한 크기',sz)
        await pg.screenshot(path='/tmp/claude-0/s/067309906118/scratchpad/tab1.png')
        await pg.locator('.tabi [data-act=phopen]').first.tap();await pg.wait_for_timeout(700)
        check('📷 → 사진 창이 뜸',await pg.evaluate("[...document.querySelectorAll('.mask.open')].some(e=>e.innerText.includes('사진'))"))
        await pg.evaluate("document.querySelector('[data-act=phx]')&&document.querySelector('[data-act=phx]').click()");await pg.wait_for_timeout(300)
        await pg.locator('.tabi [data-act=pmore]').first.tap();await pg.wait_for_timeout(500)
        txt=await pg.evaluate("document.querySelector('#pmM.open')?document.querySelector('#pmS').innerText:''")
        check('⋯ → 더보기 창에 체중·성별 고치기','체중' in txt and '성별' in txt and '사진' in txt,txt.replace('\n',' / ')[:100])
        await pg.screenshot(path='/tmp/claude-0/s/067309906118/scratchpad/tab2.png')
        await pg.locator('#pmS [data-act=bwpick]').tap();await pg.wait_for_timeout(600)
        check('체중 고치기 → 더보기 닫히고 체중 입력창',await pg.evaluate("!document.querySelector('#pmM.open')")and await pg.evaluate("[...document.querySelectorAll('.mask.open,.sheet,.pop,dialog[open]')].some(e=>e.offsetParent!==null&&/체중/.test(e.innerText||''))"))
        print('errors',errs);check('errors 없음',not errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED')
asyncio.run(main())
