# ⚡ 고른 항목 ↔ 📋 전체 검진 전환 (같은 아이 차트 하나) · 자주 쓰는 묶음 · 묶음 저장 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/ckseg_t.py [--shots]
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

SHOTS='--shots' in sys.argv
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"진료실","ok":True}},
      "rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"초코","chartNo":"0077","species":"dog","bw":"4.2","category":"입원","logs":[]}},
        "checkup_patients":{"c9":{"id":"c9","name":"보리","chartNo":"55","species":"cat","soap":{"s":"","o":"","a":"","p":""},"pe":{"wt":"3"}}}}}})
    ok=True
    def check(n,c,info=''):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        for W in (1280,600):
          ctx=await b.new_context(viewport={'width':W,'height':1000});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
          await ctx.add_init_script("try{localStorage.removeItem('ckCats');localStorage.removeItem('ckBun')}catch(e){}")
          await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
          await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
          tag=f'[{W}] '
          await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(1200)
          await pg.evaluate("S.sel.checkup=null;S.ckMode=true;S.ckPid=null;render()");await pg.wait_for_timeout(300)
          check(tag+'bundle chips shown', await pg.evaluate("document.querySelectorAll('.ckpanel [data-act=ckbun]').length")>=6)
          check(tag+'no toggle before patient', await pg.evaluate("!document.querySelector('.ckpanel .ckseg')"))
          await pg.evaluate("[...document.querySelectorAll('[data-act=ckbun]')].find(b=>b.textContent.includes('피부·귀')).click()");await pg.wait_for_timeout(200)
          check(tag+'bundle sets cats', await pg.evaluate("JSON.stringify(ckCats())")=='["Ear","Skin/LN"]')
          check(tag+'bundle chip selected', await pg.evaluate("[...document.querySelectorAll('[data-act=ckbun].sel')].map(b=>b.textContent).join()")=='피부·귀')
          check(tag+'no save button when matches bundle', await pg.evaluate("!document.querySelector('[data-act=ckbunadd]')"))
          await pg.select_option('#ckPt','h1');await pg.wait_for_timeout(400)
          check(tag+'toggle shown quick on', await pg.evaluate("(()=>{const s=document.querySelector('.ckpanel .ckseg');return !!s&&s.classList.contains('q')&&s.querySelector('.cksb.on').dataset.v==='quick'})()"))
          k=await pg.evaluate("OSC.find(c=>c.t==='Ear').r[2].k")
          await pg.evaluate(f"(()=>{{const p=ckCur();p.pe=p.pe||{{}};p.pe['{k}_b']='mild';save('checkup');render()}})()");await pg.wait_for_timeout(300)
          check(tag+'saved on care card', await pg.evaluate(f"(S.p.care.find(x=>x.id==='h1').pe||{{}})['{k}_b']")=='mild')
          check(tag+'copy label', await pg.evaluate("document.querySelector('[data-act=ckcopy]').textContent.includes('고른 소견 복사')"))
          await pg.evaluate("document.querySelector('.ckseg [data-v=full]').click()");await pg.wait_for_timeout(1500)
          cid=await pg.evaluate("S.sel.checkup")
          check(tag+'full opens checkup card', bool(cid) and cid!='h1' and await pg.evaluate("(S.p.checkup.find(x=>x.id===S.sel.checkup)||{}).from")=='h1',cid)
          check(tag+'finding carried into checkup', await pg.evaluate(f"(S.p.checkup.find(x=>x.id===S.sel.checkup).pe||{{}})['{k}_b']")=='mild')
          check(tag+'full toggle on', await pg.evaluate("(()=>{const s=document.querySelector('.ckseg');return !!s&&s.classList.contains('f')})()"))
          check(tag+'note shows Ear', 'Ear' in (await pg.evaluate("(document.querySelector('.cknote')||{}).textContent||''")))
          check(tag+'SOAP still below', await pg.evaluate("!!document.querySelector('.ckseg')&&document.querySelector('.ckseg').compareDocumentPosition(document.querySelector('[data-act=soap]'))&4"))
          if SHOTS and W==1280: await pg.screenshot(path='/tmp/ckseg_full.png')
          await pg.evaluate("document.querySelector('.ckseg [data-v=quick]').click()");await pg.wait_for_timeout(500)
          check(tag+'back to quick on same checkup card', await pg.evaluate("S.ckMode&&!S.sel.checkup&&S.ckPid")==cid)
          check(tag+'quick shows saved value', 'mild' in await pg.evaluate("document.getElementById('ckpv').textContent"))
          # pick care patient again -> goes to linked checkup card
          await pg.evaluate("S.ckPid=null;render()");await pg.select_option('#ckPt','h1');await pg.wait_for_timeout(300)
          check(tag+'care pick uses linked card', await pg.evaluate("S.ckPid")==cid)
          # custom bundle
          await pg.evaluate("[...document.querySelectorAll('[data-act=ckcat]')].find(b=>b.dataset.c==='Eye').click()");await pg.wait_for_timeout(200)
          check(tag+'save button appears', await pg.evaluate("!!document.querySelector('[data-act=ckbunadd]')"))
          pg.once('dialog',lambda d:asyncio.ensure_future(d.accept('피부눈귀')))
          await pg.click('[data-act=ckbunadd]');await pg.wait_for_timeout(300)
          check(tag+'custom bundle saved', await pg.evaluate("JSON.parse(localStorage.getItem('ckBun')||'[]').map(b=>b.n).join()")=='피부눈귀')
          check(tag+'custom chip selected', (await pg.evaluate("[...document.querySelectorAll('[data-act=ckbun].sel')].map(b=>b.textContent).join()")).startswith('피부눈귀'))
          if SHOTS and W==1280: await pg.screenshot(path='/tmp/ckseg_quick.png')
          await pg.evaluate("document.querySelector('[data-act=ckbundel]').click()");await pg.wait_for_timeout(200)
          check(tag+'custom bundle deleted', await pg.evaluate("localStorage.getItem('ckBun')")=='[]')
          # 환축 카드 🩺 검진 merges care findings
          await pg.evaluate("S.ckNote=null;S.p.care[0].pe=S.p.care[0].pe||{};S.p.care[0].pe['zz_test']='x';setRoom('care');S.sel.care='h1';render()");await pg.wait_for_timeout(500)
          await pg.evaluate("document.querySelector('[data-act=ck2][data-id=h1]').click()");await pg.wait_for_timeout(1500)
          await pg.evaluate("ckToFull('h1')");await pg.wait_for_timeout(1000)
          check(tag+'검진 button merges care pe', await pg.evaluate("(S.p.checkup.find(x=>x.id===S.sel.checkup).pe||{}).zz_test")=='x')
          check(tag+'one linked checkup card', await pg.evaluate("S.p.checkup.filter(x=>x.from==='h1').length")==1)
          await ctx.close()
        check('no page errors',not errs,errs[:3])
        await b.close()
    print('ALL PASS' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
asyncio.run(main())
