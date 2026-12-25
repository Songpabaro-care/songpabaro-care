# 📏 측정값 대기함: 측정 PC가 올린 VHS·VLAS를 카드로 보고, 같은 환축번호 카드의 검진(pe)에 넣기·무시 (가짜 Firebase)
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
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"Barotab1","ok":True}},
      "rooms":{"songpa-baro-care":{
        "care_patients":{"h1":{"id":"h1","name":"호두","chartNo":"1207","species":"dog","bw":"5.8","category":"입원","logs":[],"pe":{"vhs":"9.0"}}},
        "checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"77","species":"dog","soap":{"s":"","o":"","a":"","p":""},"pe":{}}},
        "vin":{"a1":{"t":now-60000,"no":"0077","vhs":10.2,"vlas":2.1,"src":"테스트PC"},
               "a2":{"t":now-120000,"no":"999","vhs":9.5,"wait":1},
               "a3":{"t":now-20*864e5,"no":"77","vhs":8.8},
               "a4":{"t":now-90000,"no":"77","vhs":7.7,"st":"done"},
               "a5":{"t":now-30000,"no":"1207","vhs":10.1},"a6":{"t":now-40000,"no":"77","vhs":8.1}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n);ok=ok and c
    async with async_playwright() as p:
        import glob
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+['/usr/bin/google-chrome'])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);errs=[]
        pg=await (await b.new_context(viewport={'width':390,'height':844})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.add_init_script('window.__vinAutoOff=1')
        dlg=[];pg.on('dialog',lambda d:(dlg.append(d.message),asyncio.ensure_future(d.accept())))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(800)
        chip=await pg.evaluate("document.getElementById('vinChip')&&document.getElementById('vinChip').textContent")
        check('chip counts only new, fresh, valid (a1,a5,a6 = 3; a2 has no card so hidden)', chip=='📏 측정값 3건')
        await pg.evaluate("document.getElementById('vinChip').click()");await pg.wait_for_timeout(300)
        html=await pg.evaluate("document.getElementById('vinS').innerHTML")
        check('card shows 초코 with VHS 10.2 / VLAS 2.1', '초코' in html and '10.2' in html and '2.1' in html)
        check('no-card (wait) value hidden from list', '999' not in html)
        check('old/done/skip entries hidden', '8.8' not in html and '7.7' not in html)
        # 초코에 넣기
        await pg.evaluate("document.querySelector('#vinS [data-vin=put][data-id=a1]').click()");await pg.wait_for_timeout(500)
        pe=await pg.evaluate("find('checkup','c1').pe")
        check('put saved to pe', pe.get('vhs')=='10.2' and pe.get('vlas')=='2.1')
        check('entry marked done in DB', DB['rooms']['songpa-baro-care']['vin']['a1'].get('st')=='done')
        # 이미 값이 있는 환축은 확인 창
        await pg.evaluate("document.querySelector('#vinS [data-vin=put][data-id=a5]').click()");await pg.wait_for_timeout(500)
        check('overwrite asks first', any('9.0' in m for m in dlg))
        pe2=await pg.evaluate("find('care','h1')?.pe||find('checkup','h1')?.pe")
        check('overwrite applied after confirm', pe2 and pe2.get('vhs')=='10.1')
        # 무시
        await pg.evaluate("document.querySelector('#vinS [data-vin=skip][data-id=a6]').click()");await pg.wait_for_timeout(400)
        check('skip marks entry', DB['rooms']['songpa-baro-care']['vin']['a6'].get('st')=='skip')
        chip=await pg.evaluate("document.getElementById('vinChip').className")
        check('chip hidden when nothing left', 'on' not in chip)
        # 떠 있는 채팅창의 📏: 화면 공유 → 영역 드래그 → 측정 창에 그 영역이 열림 (가짜 화면 공유)
        check('floating chat has 📏 button', await pg.evaluate("!!document.getElementById('fcVh')"))
        await pg.evaluate("S.chartPid='c1'")
        await pg.evaluate("""navigator.mediaDevices.getDisplayMedia=async()=>{const c=document.createElement('canvas');c.width=1200;c.height=700;const x=c.getContext('2d');const d=()=>{x.fillStyle='#345';x.fillRect(0,0,1200,700);x.fillStyle='#fff';x.fillRect(300,100,400,300)};d();setInterval(d,100);return c.captureStream(10)}""")
        await pg.evaluate("document.getElementById('fcVh').click()")
        await pg.wait_for_selector('#vhsCrop canvas',timeout=8000)
        check('crop overlay appears after screen share', True)
        bx=await pg.locator('#vhsCrop canvas').bounding_box()
        await pg.mouse.move(bx['x']+bx['width']*.25,bx['y']+bx['height']*.14);await pg.mouse.down();await pg.mouse.move(bx['x']+bx['width']*.58,bx['y']+bx['height']*.57,steps=5);await pg.mouse.up()
        await pg.uncheck('#vhsAm');await pg.click('#vhsGo');check('no number box: warns first', await pg.locator('#vhsCrop').count()==1)
        async with pg.expect_popup(timeout=8000) as pi: await pg.click('#vhsGo')
        pop=await pi.value;check('opens vhs.html', pop.url.endswith('vhs.html'))
        await pop.wait_for_function("window.__vhs&&window.__vhs.mode==='measure'&&window.__vhs.base&&window.__vhs.base.width>200",timeout=8000)
        w,h=await pop.evaluate("[__vhs.base.width,__vhs.base.height]")
        check(f'measure window got the cropped region only ({w}x{h}, not the whole screen)', 300<w<500 and 250<h<420)
        await pop.wait_for_timeout(400)
        check('📏 passes chart number (초코 #77) to measure window', await pop.evaluate("document.getElementById('no').value")=='77' and '초코' in await pop.evaluate("document.getElementById('noHint').textContent"))
        check('selection is remembered for next time', bool(await pg.evaluate("localStorage.getItem('vhsSel')")))
        await b.close()
    print('errors',errs);ok=ok and not errs
    sys.exit(0 if ok else 1)
asyncio.run(main())
