# 처치 태블릿 표 스크롤 한 겹 · PNG 데이터 내장 · 서버 PC 보관(ckq) · 지난 검진 비교 테스트 (가짜 Firebase)
# 실행 시각에 따라 '오늘' 칸이 달라져 실패하지 않게, 항상 낮 12시대인 시간대에서 돌려요 (브라우저도 같은 TZ를 이어받음)
import os,time;os.environ['TZ']='Etc/GMT%+d'%(time.gmtime().tm_hour-12);time.tzset()
import json,re,asyncio,time,random,string,sys
from playwright.async_api import async_playwright
DB={};LOG=[];ARCH={'mode':'ok'};REQ=[];BADK=[]
def get(path):
    o=DB
    for k in [x for x in path.split('/') if x]:
        if not isinstance(o,dict) or k not in o: return None
        o=o[k]
    return o
def setp(path,v,patch=False):
    ks=[x for x in path.split('/') if x];o=DB
    for k in ks[:-1]: o=o.setdefault(k,{})
    if v is None: o.pop(ks[-1],None)
    elif patch:
        d=o.setdefault(ks[-1],{})
        for kk,vv in v.items():
            sub=[x for x in kk.split('/') if x];t=d
            for s in sub[:-1]: t=t.setdefault(s,{})
            if vv is None: t.pop(sub[-1],None)
            else: t[sub[-1]]=vv
    else: o[ks[-1]]=v
async def handle(route):
    r=route.request;u=r.url
    if 'accounts:signUp' in u: return await route.fulfill(json={"localId":"UIDtest99ZZ","idToken":"T","refreshToken":"R","expiresIn":"3600"})
    if 'securetoken' in u: return await route.fulfill(json={"user_id":"UIDtest99ZZ","id_token":"T","refresh_token":"R","expires_in":"3600"})
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if not m: return await route.abort()
    from urllib.parse import unquote
    path=unquote(m.group(1));LOG.append(r.method+' '+path)
    if path.startswith('/labx/') and ARCH['mode']=='deny':
        return await route.fulfill(status=401,json={"error":"Permission denied"})
    if r.method=='GET':
        if r.headers.get('accept')=='text/event-stream':
            return await route.fulfill(status=200,headers={"Content-Type":"text/event-stream"},body="event: put\ndata: "+json.dumps({"path":"/","data":get(path)})+"\n\n")
        return await route.fulfill(status=200,headers={"Content-Type":"application/json"},body=json.dumps(get(path)))
    body=r.post_data
    def badk(o):
        if isinstance(o,dict):
            return any((k!='.sv' and re.search(r'[.$#\[\]/]',k)) or badk(v) for k,v in o.items())
        if isinstance(o,list): return any(badk(v) for v in o)
        return False
    if r.method in ('PUT','PATCH','POST') and body:
        try: jb=json.loads(body)
        except Exception: jb=None
        if r.method=='PATCH' and isinstance(jb,dict): jb={k.replace('/','_'):v for k,v in jb.items()}
        if badk(jb): BADK.append(path);return await route.fulfill(status=400,json={"error":"Invalid key"})
    mm=re.match(r'/rooms/songpa-baro-care/labreq/(\w+)$',path)
    if mm and r.method=='PUT' and ARCH['mode']=='ok':
        no=mm.group(1);REQ.append(json.loads(body))
        setp('/labx/songpa-baro-care/'+no,{"t":1,"n":0,"ck":{"2025-06-10":{"wt":5.1,"bcs":6,"crea":1.1,"sdma":12,"bun":20,"alt":60},"2026-01-05":{"wt":5.4,"bcs":7,"crea":1.3,"sdma":15,"bun":24,"alt":95}}})
        return await route.fulfill(json={})
    if r.method=='POST':
        key='-N'+''.join(random.choice(string.ascii_letters) for _ in range(10));setp(path+'/'+key,json.loads(body));return await route.fulfill(json={'name':key})
    v=json.loads(body) if body else None
    setp(path,v if r.method!='DELETE' else None,patch=r.method=='PATCH')
    return await route.fulfill(json=v)


async def main():
    now=int(time.time()*1000);H=3600000
    # BID(하루 2번) 처치는 정해진 시각 칸에만 뜨므로, 지금+6시간이 자정을 넘으면(예: UTC 서버 저녁) 오늘 칸이 사라져요. 항상 오늘 안에 있도록 오늘 0시로 잡아요.
    import datetime
    d0=int(datetime.datetime.now().replace(hour=0,minute=1,second=0,microsecond=0).timestamp()*1000)
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"Barotab1","ok":True}},
      "rooms":{"songpa-baro-care":{"care_patients":{
        "h1":{"id":"h1","name":"호두","chartNo":"1207","species":"dog","bw":"5.83","category":"입원","logs":[],"tasks":[{"id":"t1","name":"호흡수 측정","due":now-20*60000,"every":1},{"id":"t3","name":"체온 측정","due":now-20*60000,"every":1},{"id":"t2","name":"아목시실린 20 mg/kg IV","due":d0,"every":12}]}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n);ok=ok and c
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1280,'height':800},has_touch=True);pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("scrOpen('tab')");await pg.wait_for_timeout(600)
        await pg.evaluate("document.querySelector('[data-act=tabsel][data-id=h1]').click()");await pg.wait_for_timeout(800)
        # 태블릿은 처치표 만들기가 먼저 열림 → 이 테스트는 처치하기 표를 봄
        await pg.evaluate("document.querySelector('#tk [data-act=tktab][data-v=do]').click()");await pg.wait_for_timeout(500)
        r=await pg.evaluate("""(()=>{const g=document.querySelector('#tk .gwrap'),sh=document.querySelector('#tk .sheet');if(!g)return null;return {dock:document.body.classList.contains('tkdock'),gIn:g.scrollHeight-g.clientHeight,shScroll:sh.scrollHeight-sh.clientHeight}})()""");print(r)
        check('no inner vertical scroll in table', r and r['dock'] and r['gIn']<=1)
        await pg.screenshot(path='/tmp/tab1.png')
        await pg.evaluate("document.querySelector('[data-act=tksub][data-v=mon]')&&document.querySelector('[data-act=tksub][data-v=mon]').click()");await pg.wait_for_timeout(500)
        # 표에 뜨는 줄 수가 시각마다 달라서, 어떤 시각엔 머리줄이 붙는 자리까지 스크롤이 안 닿아요(12px 모자람). 아래 여백을 넣어 항상 닿게 해요
        await pg.evaluate("(()=>{const s=document.querySelector('#tk .sheet'),d=document.createElement('div');d.style.cssText='height:60px;flex:none';s.appendChild(d)})()")
        await pg.evaluate("document.querySelector('#tk .sheet').scrollTop=99999");await pg.wait_for_timeout(300)
        r3=await pg.evaluate("(()=>{const th=document.querySelector('#tk .grid thead th'),hd=document.querySelector('#tk .tkhd');return [Math.round(th.getBoundingClientRect().top),Math.round(hd.getBoundingClientRect().bottom)]})()");print('th top vs head bottom',r3)
        check('table header sticks right under fixed head', abs(r3[0]-r3[1])<=3)
        r2=await pg.evaluate("(()=>{const th=document.querySelector('#tk .grid thead th'),sh=document.querySelector('#tk .sheet');return [Math.round(th.getBoundingClientRect().top-sh.getBoundingClientRect().top),sh.scrollTop]})()");print('header offset after scroll',r2)
        await pg.screenshot(path='/tmp/tab2.png')
        await b.close();print('errors',errs);print('ALL OK' if ok and not errs else 'SOME FAILED')
asyncio.run(main())
