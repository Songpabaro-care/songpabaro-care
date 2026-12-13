# 🔢 측정 창 환축번호 자동 읽기: 머리글 칸을 글자 인식(tesseract.js 로컬 파일 필요: /tmp/tt 에서 npm i tesseract.js@5.1.1 @tesseract.js-data/eng) → 케어 노트에 있는 번호와 맞을 때만 채택 · 없으면 경고 (가짜 화면 공유, 가짜 환자)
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


import os
NM='/tmp/tt/node_modules'
def local(u):
    b=u.split('?')[0].split('/')[-1]
    for pat in [NM+'/tesseract.js/dist/'+b,NM+'/tesseract.js-core/'+b,NM+'/@tesseract.js-data/eng/4.0.0_best_int/'+b]:
        if os.path.exists(pat): return pat
async def cdn(route):
    f=local(route.request.url)
    if not f: return await route.abort()
    ct='application/javascript' if f.endswith('.js') else 'application/wasm' if f.endswith('.wasm') else 'application/octet-stream'
    await route.fulfill(path=f,content_type=ct,headers={'Access-Control-Allow-Origin':'*'})
SHOT="""(hdr)=>{navigator.mediaDevices.getDisplayMedia=async()=>{const c=document.createElement('canvas');c.width=1200;c.height=700;const x=c.getContext('2d');
 const d=()=>{x.fillStyle='#000';x.fillRect(0,0,1200,700);x.fillStyle='#9aa';x.fillRect(100,110,700,560);x.fillStyle='#fff';x.font='bold 26px sans-serif';hdr.forEach((t,i)=>x.fillText(t,16,34+i*32))};d();setInterval(d,100);return c.captureStream(10)}}"""
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"Barotab1","ok":True}},
      "rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"테스트견","chartNo":"3305","species":"dog","bw":"5.8","category":"입원","logs":[]}},
        "checkup_patients":{"c1":{"id":"c1","name":"테스트냥","chartNo":"20345","species":"dog","soap":{"s":"","o":"","a":"","p":""},"pe":{}}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n);ok=ok and c
    async def run(hdr):
        async with async_playwright() as p:
            import glob
            ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+['/usr/bin/google-chrome'])[0]
            b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox'])
            ctx=await b.new_context(viewport={'width':1300,'height':800});pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
            await ctx.route(re.compile(r'^https://cdn\.jsdelivr\.net/'),cdn)
            await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
            await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
            await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(800)
            await pg.evaluate("localStorage.setItem('vhsSel',JSON.stringify({fx:.08,fy:.15,fw:.6,fh:.8}));localStorage.setItem('vhsNoSel',JSON.stringify({fx:0,fy:0,fw:.3,fh:.16}))")
            await pg.evaluate(SHOT,hdr);await pg.evaluate('window.vhsAuto=()=>null')
            await pg.evaluate("document.getElementById('fcVh').click()");await pg.wait_for_selector('#vhsCrop canvas',timeout=8000)
            async with pg.expect_popup(timeout=8000) as pi: await pg.click('#vhsGo')
            pop=await pi.value
            try: await pop.wait_for_function("document.getElementById('noHint').textContent.includes('·')&&document.getElementById('noHint').textContent!=='넣으면 케어 노트 📏 대기함으로 보내요'",timeout=40000)
            except Exception: pass
            r=await pop.evaluate("({no:document.getElementById('no').value,hint:document.getElementById('noHint').textContent,col:document.getElementById('noHint').style.color})")
            await b.close();return r,errs
    r,e1=await run(["test dog M 018Y","3305","23170"]);print(r)
    check('reads 3305 and shows matching card 테스트견 (age 018 ignored)', r['no']=='3305' and '테스트견' in r['hint'] and not r['col'])
    r,e2=await run(["test cat F 001Y","20345","23111"]);print(r)
    check('reads 5-digit 20345 -> 테스트냥 (study no 23111 not used)', r['no']=='20345' and '테스트냥' in r['hint'])
    r,e3=await run(["no name M 003Y","555","23999"]);print(r)
    check('unknown number: filled but warned in orange', r['no'] in ('555','23999') and '카드가 없어요' in r['hint'] and r['col']!='')
    print('errors',e1+e2+e3);ok=ok and not (e1+e2+e3)
    sys.exit(0 if ok else 1)
asyncio.run(main())
