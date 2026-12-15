# 📏 카드 없는 측정값 보관 → 나중에 같은 번호 카드가 열리면 자동으로 붙기 (가짜 Firebase)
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
        "care_patients":{"h1":{"id":"h1","name":"롱롱","chartNo":"1207","species":"dog","bw":"5.8","category":"입원","logs":[],"pe":{"vhs":"9.0"}}},
        "checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"77","species":"dog","soap":{"s":"","o":"","a":"","p":""},"pe":{}}},
        "vin":{"w1":{"t":now-5*864e5,"no":"555","vhs":10.4,"vlas":2.2,"src":"테스트PC"},
               "w2":{"t":now-400*864e5,"no":"556","vhs":9.1,"wait":1},
               "w3":{"t":now-1000,"no":"1207","vhs":11.0,"wait":1}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n);ok=ok and c
    V=lambda:DB['rooms']['songpa-baro-care']['vin']
    async with async_playwright() as p:
        import glob
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+['/usr/bin/google-chrome'])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);errs=[]
        pg=await (await b.new_context(viewport={'width':390,'height':844})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(1500)
        check('no-card value is kept and marked wait', V()['w1'].get('wait')==1 and 'st' not in V()['w1'])
        check('waiting values hidden from list while no card', not await pg.evaluate("vinList().some(([id])=>id==='w1'||id==='w2')"))
        check('400-day-old waiting value still kept (no expiry)', 'w2' in V() and V()['w2'].get('st') is None)
        check('existing value (h1 has VHS 9.0) not overwritten automatically', V()['w3'].get('st') is None)
        # 카드가 새로 열림 (다른 기기가 만든 것처럼 서버에 생김)
        DB['rooms']['songpa-baro-care']['checkup_patients']['c2']={"id":"c2","name":"보리","chartNo":"555","species":"dog","soap":{"s":"","o":"","a":"","p":""},"pe":{}}
        await pg.evaluate("setRoom('care')");await pg.wait_for_timeout(800);await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(2000)
        pe=await pg.evaluate("(find('checkup','c2')||{}).pe")
        check('waiting value attached when card appears', pe and pe.get('vhs')=='10.4' and pe.get('vlas')=='2.2')
        check('entry marked auto', V()['w1'].get('st')=='auto')
        await b.close()
    print('errors',errs);ok=ok and not errs
    sys.exit(0 if ok else 1)
asyncio.run(main())
