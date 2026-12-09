# 🩺 검진 S 예방 · 관리: 예방접종·심장사상충·외부기생충 '안 함' 고르기, 했음↔안 함 서로 풀림, 기존 기록 그대로, SOAP 복사에 들어감 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/prev_t.py [--shots]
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
EXE='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None
SHOTS='--shots' in sys.argv
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"진료실","ok":True}},
      "rooms":{"songpa-baro-care":{"care_patients":{},
        "checkup_patients":{"c9":{"id":"c9","name":"보리","chartNo":"55","species":"dog","soap":{"s":"식욕 좋음, 예방접종 최신, 심장사상충 예방 중","o":"","a":"","p":""},"pe":{"wt":"5"}}}}}})
    ok=True
    def check(n,c,info=''):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
    async with async_playwright() as p:
        b=await p.chromium.launch(**({'executable_path':EXE} if EXE else {}));errs=[]
        ctx=await b.new_context(viewport={'width':1280,'height':1000},device_scale_factor=2 if SHOTS else 1);pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(1200)
        await pg.evaluate("S.ckMode=false;S.sel.checkup='c9';render()");await pg.wait_for_timeout(600)
        sel=lambda v:pg.evaluate(f"!!document.querySelector('[data-act=soap][data-k=S][data-v=\"{v}\"].sel')")
        check('old record: 예방접종 최신 still selected', await sel('예방접종 최신'))
        check('old record: 사상충 예방 중 still selected', await sel('심장사상충 예방 중'))
        check('안 함 chips shown', await pg.evaluate("['예방접종 안 함','심장사상충 예방 안 함','외부기생충 예방 안 함'].every(v=>document.querySelector(`[data-act=soap][data-k=S][data-v=\"${v}\"]`))"))
        click=lambda v:pg.evaluate(f"document.querySelector('[data-act=soap][data-k=S][data-v=\"{v}\"]').click()")
        await click('심장사상충 예방 안 함');await pg.wait_for_timeout(300)
        check('안 함 replaces 예방 중', await sel('심장사상충 예방 안 함') and not await sel('심장사상충 예방 중'))
        await click('외부기생충 예방 안 함');await pg.wait_for_timeout(300)
        s=await pg.evaluate("S.p.checkup.find(x=>x.id==='c9').soap.s")
        check('stored text', s=='식욕 좋음, 예방접종 최신, 심장사상충 예방 안 함, 외부기생충 예방 안 함', s)
        if SHOTS:
            el=await pg.query_selector('[data-act=soap][data-k=S][data-v="외부기생충 예방 안 함"]')
            await el.scroll_into_view_if_needed();await pg.evaluate("window.scrollBy(0,-180)");await pg.wait_for_timeout(300)
            await pg.screenshot(path='/tmp/prev_chips.png')
        txt=await pg.evaluate("soapChart(S.p.checkup.find(x=>x.id==='c9'))")
        check('chart copy has 안 함', '심장사상충 예방 안 함' in txt and '외부기생충 예방 안 함' in txt and '예방접종 최신' in txt and '심장사상충 예방 중' not in txt, txt[:400])
        print(txt[:600])
        await click('심장사상충 예방 중');await pg.wait_for_timeout(300)
        check('back to 예방 중 clears 안 함', await sel('심장사상충 예방 중') and not await sel('심장사상충 예방 안 함'))
        await click('심장사상충 예방 중');await pg.wait_for_timeout(300)
        check('can unselect both', not await sel('심장사상충 예방 중') and not await sel('심장사상충 예방 안 함'))
        await ctx.close()
        check('no page errors',not errs,errs[:3])
        await b.close()
    print('ALL PASS' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
asyncio.run(main())
