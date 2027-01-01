# 🧪 검사 오더 창: 앞 환축·묶음이 남지 않음 · 아래 고정 줄 · 지난번과 같게 · 넓은 화면 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/qorder_t.py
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
now=int(time.time()*1000)
pt=lambda n,no:{"name":n,"species":"dog","room":"1","chartNo":no,"status":"입원","ts":now}
DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"1진료실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{"pa":pt("초코","111"),"pb":pt("나비","222")}}}})
ok=True
def check(n,c,info=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
async def main():
    global ok
    async with async_playwright() as p:
        b=await p.chromium.launch();errs=[]
        pg=await b.new_page(viewport={'width':390,'height':844});pg.on('pageerror',lambda e:errs.append(str(e)));dialogs=[]
        pg.on('dialog',lambda d:(dialogs.append(d.message),asyncio.ensure_future(d.accept())))
        await pg.route('**/*',lambda r:handle(r) if not r.request.url.startswith('http://localhost') else r.continue_())
        await pg.goto('http://localhost:8123/index.html');await pg.wait_for_timeout(2500)
        ev=pg.evaluate
        opened=lambda:ev("()=>document.getElementById('qom').classList.contains('open')")
        # 목록에서 고른 환축이 다음 환축에 남지 않음
        await ev("()=>qomOpen(null)");await pg.select_option('#qPt','pa');await pg.click('[data-act=qomclose]')
        await ev("()=>qomOpen(null)")
        check('닫았다 열면 앞 환축 연결이 없음',await ev("()=>!Q.prePid&&!Q.preRoom"))
        await pg.select_option('#qPt','pa');await pg.fill('#qName','콩이')
        check('목록에서 고른 뒤 이름을 고쳐 쓰면 연결을 풂',await ev("()=>!Q.prePid&&document.getElementById('qPt').value===''"))
        await pg.fill('#qNo','333');await pg.click('[data-act=qtest][data-v="CBC"] >> nth=0')
        check('고른 검사가 아래 줄에 보임','CBC ✕' in await pg.inner_text('#qSelBar'))
        bb=await pg.locator('[data-act=qosend]').bounding_box();check('보내기가 스크롤 없이 화면 안에',bb and bb['y']+bb['height']<=844 and bb['y']>500,bb)
        await pg.mouse.click(5,5);check('고른 것이 있으면 바깥을 눌러도 안 닫힘',await opened())
        await pg.click('[data-act=qdrop][data-v="CBC"]');check('아래 줄에서 눌러 빼기',await ev("()=>Q.sel.size===0"))
        # 검진 묶음 + 낱개는 확인 창 없이 · 앞 묶음이 다음 환축 선택을 지우지 않음
        await ev("()=>qomOpen({pid:'pa',name:'초코',room:'1',chart:'111'})");await pg.click('[data-act=qpkg][data-v=si]');await pg.click('[data-act=qtest][data-v="CPK"]')
        await pg.click('[data-act=qosend]');await pg.wait_for_timeout(1200)
        check('Plan 없이 묶음+낱개는 확인 창 없이 보냄',not dialogs and not await opened(),dialogs)
        await ev("()=>qomOpen({pid:'pb',name:'나비',room:'1',chart:'222'})")
        check('보낸 적 없는 환축엔 [지난번과 같게]가 없음',await pg.locator('[data-act=qlast]').count()==0)
        await pg.click('[data-act=qtest][data-v="CPK"]');await pg.click('[data-act=qpkg][data-v=si]')
        check('앞 환축의 묶음이 손으로 고른 검사를 지우지 않음',await ev("()=>Q.sel.has('CPK')"))
        await pg.click('[data-act=qomclose]')
        await ev("()=>qomOpen({pid:'pa',name:'초코',room:'1',chart:'111'})")
        check('같은 환축은 [지난번과 같게]',await pg.locator('[data-act=qlast]').count()==1)
        await pg.click('[data-act=qlast]');check('누르면 지난 검사가 골라짐(보내지는 않음)',await ev("()=>Q.sel.has('CPK')&&Q.sel.has('ALT')") and await opened())
        await pg.screenshot(path='/home/claude/work/preview/검사오더 폰 개선안.png')
        await pg.set_viewport_size({'width':1920,'height':1080});await pg.wait_for_timeout(300)
        w=await ev("()=>document.querySelector('#qom .sheet').getBoundingClientRect().width");h=await ev("()=>{const e=document.querySelector('#qom .sheet');return e.scrollHeight}")
        check('넓은 화면에서는 넓게 펼침',w>1200 and h<=1300,(w,h))
        await pg.screenshot(path='/home/claude/work/preview/검사오더 PC 개선안.png')
        check('errors []',not errs,errs);await b.close()
asyncio.run(main())
sys.exit(0 if ok else 1)
