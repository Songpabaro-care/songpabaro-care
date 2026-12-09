# 떠 있는 채팅창 피해 화면 비키기 · PNG 데이터 내장 · 서버 PC 보관(ckq) · 지난 검진 비교 테스트 (가짜 Firebase)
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
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"진료실","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"77","species":"dog","soap":{"s":"","o":"","a":"","p":""},"pe":{}}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n);ok=ok and c
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':1600,'height':900})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(600);await pg.evaluate("S.sel.checkup='c1';render()");await pg.wait_for_timeout(400)
        # 화면 안 채팅을 오른쪽 아래 크게 둔 상황 흉내
        Q="(()=>{const q=document.querySelector('main.wrap').getBoundingClientRect();return [document.body.classList.contains('fcov'),Math.round(q.left),Math.round(q.right)]})()"
        async def chat(l,w,t=250,h=520):
            await pg.evaluate(f"(()=>{{const el=$('#fchat');el.style.display='flex';el.classList.remove('min');el.style.left='{l}px';el.style.top='{t}px';el.style.width='{w}px';el.style.height='{h}px'}})()");await pg.wait_for_timeout(1300)
            return await pg.evaluate(Q)
        # 1) PC 넓게 보기(검진 화면, 글씨 1.12배): 오른쪽 아래 큰 채팅 -> 본문 오른쪽 끝이 채팅 왼쪽(1000)에 딱 맞게
        r=await chat(1000,560);print(r)
        check('wide PC: content ends left of chat (zoom ok)', r[0] and 975<=r[2]<=1000)
        await pg.screenshot(path='/tmp/fcov.png')
        # 2) 일반 화면(가운데 좁은 본문): 창이 본문을 안 가리면 그대로, 창 쪽으로 끌려가지 않음
        await pg.evaluate("$('#fchat').classList.add('min')");await pg.wait_for_timeout(1300)
        await pg.evaluate("document.body.classList.remove('pcmode','ckfull')");await pg.wait_for_timeout(300)
        nat=await pg.evaluate(Q);print('natural',nat)
        r=await chat(nat[2]+40,340);print(r)
        check('normal: chat beside content -> no shift (not pulled toward chat)', not r[0] and r[1]==nat[1])
        # 3) 오른쪽 창이 본문 끝을 조금 가리면 왼쪽으로 필요한 만큼만 (창 쪽으로 가지 않음)
        r=await chat(nat[2]-100,340);print(r)
        check('normal: right chat -> content moves left, away from chat', r[0] and r[1]<nat[1] and r[2]<=nat[2]-100 and r[2]>=nat[2]-125)
        # 4) 왼쪽 창이 가리면 오른쪽으로 비킴
        r=await chat(nat[1]-200,300);print(r)
        check('normal: left chat -> content moves right, away from chat', r[0] and r[1]>=nat[1]+100 and r[1]<=nat[1]+125)
        await pg.evaluate("$('#fchat').classList.add('min')");await pg.wait_for_timeout(1300)
        check('collapsed chat -> no shift', not await pg.evaluate("document.body.classList.contains('fcov')"))
        await b.close();print('errors',errs);print('ALL OK' if ok and not errs else 'SOME FAILED')
asyncio.run(main())
