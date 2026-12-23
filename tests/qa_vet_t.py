# 같은 환축에 두 기기가 동시에 기록해도 사라지지 않는지 (ETag 지원/미지원 둘 다)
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
    for k in ks[:-1]: o=o[int(k)] if isinstance(o,list) else o.setdefault(k,{})
    if isinstance(o,list):  # 배열의 한 칸만 쓰기 (tasks/3, logs/57)
        i=int(ks[-1]);o.extend([None]*(i+1-len(o)));o[i]={**(o[i] or {}),**v} if patch else v
    elif v is None: o.pop(ks[-1],None)
    elif patch: o.setdefault(ks[-1],{}).update(v)
    else: o[ks[-1]]=v
def et(v): return 'null_etag' if v is None else hashlib.md5(json.dumps(v,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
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
    now=int(time.time()*1000)
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},
      "rooms":{"songpa-baro-care":{"care_patients":{
        "h1":{"id":"h1","name":"밍크","chartNo":"1001","species":"dog","category":"입원","bw":"4.75","dx":"췌장염","breed":"말티즈","sex":"F/S","logs":[{"id":"l%d"%(now-60000),"time":"13:00","d":time.strftime('%Y-%m-%d'),"text":"식욕 50%"}]},
        "h2":{"id":"h2","name":"보리","chartNo":"1002","species":"dog","category":"호텔","bw":"6.3"},
        "h3":{"id":"h3","name":"나비","chartNo":"1003","species":"cat","category":"입원","bw":"4.1","dx":"FLUTD"}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={"width":400,"height":820},device_scale_factor=2,is_mobile=True,has_touch=True);pg=await ctx.new_page()
        pg.on('pageerror',lambda e:errs.append(str(e)))
        dl=[]
        async def ond(d):
            dl.append(d.message);await d.accept()
        pg.on('dialog',lambda d:asyncio.ensure_future(ond(d)))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        # 1 tile -> card
        ok('카드 타일 3개',await pg.locator('.tile').count()==3)
        await tapx(pg,'.tile:has-text("밍크") .tn')
        ok('카드 열림',await pg.locator('[data-act=pmore]').count()>0)
        await tapx(pg,'[data-act=pmore]');ok('⋯ 메뉴',await pg.locator('#pmM.open [data-act=pmdel]').count()==1)
        await tapx(pg,'[data-act=pmx]')
        # 2 plan: injection
        await tapx(pg,'[data-act=tkopen]')
        await pg.evaluate("()=>{const b=[...document.querySelectorAll('#tk button')].find(x=>/처치표 만들기/.test(x.textContent));b.click()}");await pg.wait_for_timeout(500)
        await tapx(pg,'#tk .rxc:has-text("세파졸린")')
        ok('주사 패널',await pg.locator('#tk [data-act=rxaddc]').count()==1)
        await tapx(pg,'#tk [data-act=rxaddc]')
        await tapx(pg,'#tk [data-act=posel]')
        ok('경구 패널(입원)',await pg.locator('#tk [data-act=poput]').is_visible())
        await tapx(pg,'#tk [data-act=poput]')
        cart=await pg.evaluate("()=>cartOf(find('care','h1')).map(x=>x.name)");ok('카트 2개',len(cart)==2,cart)
        for k in range(2):
            if await pg.evaluate("()=>!(find('care','h1').tasks||[]).length"):
                await tapx(pg,'#tk [data-act=cartgo]')
        names=await pg.evaluate("()=>(find('care','h1').tasks||[]).map(t=>t.name)");ok('처치표 확정',len(names)==2,names)
        await pg.screenshot(path='/tmp/qa_v1.png')
        ok('확정 뒤 처치하기 탭으로',await pg.evaluate("S.tkTab")=='do',await pg.evaluate("S.tkTab"))
        await pg.evaluate("()=>{const b=[...document.querySelectorAll('#tk button')].find(x=>/처치표 만들기/.test(x.textContent));b.click()}");await pg.wait_for_timeout(500)
        # 3 list: expand vital? edit dose inline
        n_tpc=await pg.locator('#tk .tpc').count();ok('지금 처치표 칸',n_tpc==2,n_tpc)
        await tapx(pg,'#tk .tpc.rx')
        ok('펼침',await pg.locator('#tk [data-tke]').count()==1)
        await tapx(pg,'#tk [data-act=rxedit]')
        ok('용량 수정 칸 목록 안',await pg.locator('#rxEditBox').count()==1)
        await pg.locator('#rxD').fill('25',timeout=4000);await pg.wait_for_timeout(400)
        await tapx(pg,'#tk [data-act=rxeditsave]')
        nm=await pg.evaluate("()=>find('care','h1').tasks.find(t=>/세파/.test(t.name)).name");ok('용량 저장',('25mg/kg' in nm),nm)
        # select delete
        await tapx(pg,'#tk [data-act=tksdon]');await tapx(pg,'#tk [data-act=tksel]',1)
        await tapx(pg,'#tk [data-act=tkdelsel]')
        left=await pg.evaluate("()=>find('care','h1').tasks.length");ok('골라서 지우기',left==1,left)
        await pg.evaluate("()=>{const b=document.querySelector('#toast button');b&&b.click()}");await pg.wait_for_timeout(1200)
        ok('되돌리기',await pg.evaluate("()=>find('care','h1').tasks.length")==2)
        # hotel oral
        await pg.evaluate("()=>{document.querySelectorAll('.mask.open').forEach(m=>m.classList.remove('open'));tkOpen('h2')}");await pg.wait_for_timeout(400)
        await pg.evaluate("()=>{const b=[...document.querySelectorAll('#tk button')].find(x=>/처치표 만들기/.test(x.textContent));b.click()}");await pg.wait_for_timeout(400)
        await tapx(pg,'#tk [data-act=posel]');ok('경구 패널(호텔)',await pg.locator('#tk [data-act=poput]').is_visible())
        # 4 discharge warning
        await pg.evaluate("()=>{document.querySelectorAll('.mask.open').forEach(m=>m.classList.remove('open'))}")
        dl.clear()
        pg.remove_listener('dialog',None) if False else None
        await pg.evaluate("()=>{window.__c=window.confirm;window.confirm=m=>{window.__m=m;return false}}")
        await pg.evaluate("discharge('h1')")
        ok('퇴원 경고',bool(await pg.evaluate("window.__m||''")),(await pg.evaluate("window.__m||''"))[:40])
        await pg.evaluate("()=>{window.confirm=window.__c}")
        # 5 calc
        await pg.evaluate("setRoom('calc')");await pg.wait_for_timeout(400)
        await pg.select_option('select[data-cw=pid]','h3');await pg.wait_for_timeout(500)
        ok('계산 체중 자동',await pg.evaluate("S.cw.bw")=='4.1',await pg.evaluate("S.cw.bw"))
        await pg.evaluate("()=>{S.ck='kcl';render()}");await pg.wait_for_timeout(300)
        await pg.locator('[data-cin=kc_k]').fill('3.0');await pg.wait_for_timeout(300)
        t500=await pg.evaluate("document.getElementById('cres').textContent")
        await tapx(pg,'[data-act=cset][data-k=bag][data-v="100"]')
        await pg.locator('[data-cin=kc_k]').fill('3.0');await pg.wait_for_timeout(300)
        t100=await pg.evaluate("document.getElementById('cres').textContent")
        ok('칼륨 500/100 백',('500 mL 백' in t500) and ('100 mL 백' in t100))
        await pg.screenshot(path='/tmp/qa_v2.png')
        # 6 quick chat {이름}
        await pg.evaluate("setRoom('care')");await pg.wait_for_timeout(300)
        await pg.evaluate("qqOpen('h3')");await pg.wait_for_timeout(300)
        await pg.locator('#qqT').fill('보호자 면회 ');await tapx(pg,'[data-act=qqins]')
        ok('{이름} 버튼',await pg.evaluate("document.getElementById('qqT').value")=='보호자 면회 {이름}')
        print('\n'.join(LOG));print('errors',errs)
        await b.close()
try:
    asyncio.run(main())
except Exception as e:
    print('\n'.join(LOG));print('CRASH',str(e).split(chr(10))[0][:200])
