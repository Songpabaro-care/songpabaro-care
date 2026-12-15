# 🩺 환축 카드 → 검진 · SOAP 버튼줄 · 처치 화면 채팅 숨김 · PNG 데이터 내장 · 서버 PC 보관(ckq) · 지난 검진 비교 테스트 (가짜 Firebase)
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
    now=int(time.time()*1000)
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"진료실","ok":True}},
      "rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"초코","chartNo":"0077","species":"dog","bw":"4.2","category":"외래","logs":[]}},
        "checkup_patients":{"c9":{"id":"c9","name":"딴애","chartNo":"55","species":"cat","soap":{"s":"","o":"","a":"","p":""},"pe":{"wt":"3"}}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n);ok=ok and c
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':1600,'height':900})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("S.room='care';S.sel.care='h1';render()");await pg.wait_for_timeout(400)
        check('검진 button on care card', await pg.evaluate("!!document.querySelector('[data-act=ck2][data-id=h1]')"))
        await pg.evaluate("document.querySelector('[data-act=ck2][data-id=h1]').click()");await pg.wait_for_timeout(1500)
        check('검진 button opens ⚡ quick mode by default', await pg.evaluate("S.room==='checkup'&&S.ckMode===true&&S.ckPid==='h1'"))
        await pg.evaluate("ckToFull('h1')");await pg.wait_for_timeout(3500)  # 📋 전체 검진으로 넘기기(저장은 잠깐 뒤)
        r=await pg.evaluate("[S.room,S.sel.checkup,(S.p.checkup||[]).filter(x=>x.from==='h1').length,((S.p.checkup||[]).find(x=>x.from==='h1')||{}).pe]");print(r)
        check('checkup card created + opened', r[0]=='checkup' and r[2]==1 and r[1] and r[3]['wt']=='4.2')
        sv=get('/rooms/songpa-baro-care/checkup_patients') or {};vals=list(sv.values()) if isinstance(sv,dict) else sv
        check('saved to server', any(x and x.get('from')=='h1' for x in vals))
        await pg.evaluate("S.room='care';S.sel.care='h1';render()");await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('[data-act=ck2][data-id=h1]').click()");await pg.wait_for_timeout(800)
        await pg.evaluate("ckToFull('h1')");await pg.wait_for_timeout(800)
        print(await pg.evaluate("(S.p.checkup||[]).map(x=>[x.id,x.from,x.chartNo])"));check('second time reuses card', await pg.evaluate("(S.p.checkup||[]).filter(x=>x.from==='h1').length")==1)
        # soapnav sticky right under header
        await pg.evaluate("window.scrollTo(0,1400)");await pg.wait_for_timeout(500)
        g=await pg.evaluate("(()=>{const n=document.querySelector('.ckwrap .soapnav')||document.querySelector('.soapnav'),h=document.querySelector('header');if(!n)return null;return [Math.round(n.getBoundingClientRect().top),Math.round(h.getBoundingClientRect().bottom),!!document.querySelector('.ckwrap')]})()");print('nav top / header bottom',g)
        check('soap nav sits under header (no gap)', g and abs(g[0]-g[1])<=3)
        await pg.screenshot(path='/tmp/ckpc.png')
        # floating chat hidden on tx / tab screens
        await pg.evaluate("scrOpen('tx')");await pg.wait_for_timeout(500)
        check('chat hidden on 처치 현황판', await pg.evaluate("!fcOn()"))
        await pg.evaluate("scrClose()");await pg.wait_for_timeout(300)
        # 혈압 휠 · 세밀 버튼 · 커프 · 복사 시간
        cid=await pg.evaluate("(S.p.checkup.find(x=>x.from==='h1')||{}).id")
        await pg.evaluate(f"qls('vtKp','0');peWh('{cid}','bp','bp')");await pg.wait_for_timeout(500)
        n=await pg.evaluate("document.querySelectorAll('#wpS .whl .wv').length");print('bp wheel items',n)
        check('bp wheel calmer (step 5)', 50<=n<=60)
        await pg.evaluate("S.wp.v=150;document.querySelector('[data-act=whadj][data-v=\"1\"]').click();document.querySelector('[data-act=whadj][data-v=\"1\"]').click();document.querySelector('[data-act=whadj][data-v=\"1\"]').click()")
        check('fine +1 x3 = 153', await pg.evaluate("S.wp.v")==153)
        await pg.evaluate("document.querySelector('#pecuffs [data-v=\"3\"]').click()");await pg.wait_for_timeout(200)
        await pg.evaluate("document.querySelector('[data-act=wpok]').click()");await pg.wait_for_timeout(400)
        pe=await pg.evaluate(f"find('checkup','{cid}').pe");print(pe)
        check('bp + cuff saved', pe.get('bp')=='153' and pe.get('cuff')=='3')
        txt=await pg.evaluate(f"soapChart(find('checkup','{cid}'))");print(txt.split('\n')[0])
        check('SOAP header has time + cuff in chart', re.search(r'\d\d/\d\d \d\d:\d\d\]',txt.split('\n')[0]) and '(cuff #3)' in txt)
        await b.close();print('errors',errs);print('ALL OK' if ok and not errs else 'SOME FAILED')
asyncio.run(main())
