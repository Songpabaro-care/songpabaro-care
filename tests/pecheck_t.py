# ✓ 부위 확인(정상 확인·안 봄·미확인) · Not examined 복사 · 고른 항목 '어제와 같음' · 👆 터치 수 재기 (가짜 Firebase)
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
    yday=int(time.time()*1000)-26*3600*1000
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"진료실","ok":True}},
      "rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"초코","chartNo":"0077","species":"dog","bw":"3.4","category":"입원","logs":[],
            "pe":{"er_b":"mild"},"peOk":{"Ear":yday}}},
        "checkup_patients":{"c9":{"id":"c9","name":"보리","chartNo":"55","species":"dog","soap":{"s":"","o":"","a":"","p":""},"pe":{"wt":"5"}}}}}})
    ok=True
    def check(n,c,info=''):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':900,'height':1000},permissions=['clipboard-read','clipboard-write']);pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await ctx.add_init_script("try{localStorage.removeItem('tapLog');localStorage.setItem('ckCats','[\"Ear\"]')}catch(e){}")
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(1000)
        await pg.evaluate("S.ckMode=false;S.sel.checkup='c9';S.oCat='PE';render()");await pg.wait_for_timeout(400)
        await pg.evaluate("(document.querySelector('[data-act=pqall]')||{click(){}}).click()");await pg.wait_for_timeout(400)  # 빠른검진(#69) 파트 고르기 화면 건너뛰기
        check('no bulk NRF button', await pg.evaluate("!document.querySelector('[data-act=peall]')"))
        pr=await pg.evaluate("document.querySelector('.pepg').textContent")
        check('progress 0/8', '0/8' in pr, pr)
        check('must list shown', '심음' in pr and '체온' in pr)
        check('Eye tab unchecked mark', await pg.evaluate("document.querySelector('.otab[data-c=Eye]').classList.contains('st-no')"))
        check('wt prefill does not confirm PE', await pg.evaluate("peSt(OSC.find(c=>c.t==='PE'),find('checkup','c9'))")=='no')
        await pg.click('[data-act=penorm][data-c=PE]');await pg.wait_for_timeout(300)
        pe=await pg.evaluate("find('checkup','c9').pe")
        check('PE normal filled', pe.get('mm')=='pink' and pe.get('crt')=='<1.5sec', pe)
        check('must rows not auto-filled', not pe.get('mur') and not pe.get('lung'))
        check('progress 1/8', '1/8' in await pg.evaluate("document.querySelector('.pepg').textContent"))
        check('PE confirmed stamp', await pg.evaluate("peSt(OSC.find(c=>c.t==='PE'),find('checkup','c9'))")=='ok')
        await pg.evaluate("S.oCat='Ortho';render()");await pg.wait_for_timeout(200)
        await pg.click('[data-act=pene][data-c=Ortho]');await pg.wait_for_timeout(200)
        check('Ortho not examined state', await pg.evaluate("peSt(OSC.find(c=>c.t==='Ortho'),find('checkup','c9'))")=='ne')
        check('progress 2/8', '2/8' in await pg.evaluate("document.querySelector('.pepg').textContent"))
        # Eye: pick one finding directly -> confirmed
        await pg.evaluate("S.oCat='Eye';render()");await pg.wait_for_timeout(200)
        await pg.evaluate("(()=>{const p=find('checkup','c9');p.pe.menace_a='-';save('checkup');render()})()");await pg.wait_for_timeout(300)
        check('Eye confirmed by entering a finding', await pg.evaluate("peSt(OSC.find(c=>c.t==='Eye'),find('checkup','c9'))")=='ok', await pg.evaluate("JSON.stringify(find('checkup','c9').pe)"))
        ot=await pg.evaluate("oText(find('checkup','c9'))")
        ne=[l for l in ot.split('\n') if l.startswith('- ') and 'Ear' in l]
        check('no Not examined block (unchecked parts are simply left out)', '[Not examined]' not in ot and '[Ear]' not in ot and '[Eye]' in ot, ot[-200:])
        check('firebase-safe keys', await pg.evaluate("Object.keys(find('checkup','c9').peOk||{}).every(k=>!/[\\/.#$\\[\\]]/.test(k))"))
        await pg.evaluate("document.querySelector('[data-act=copy][data-id=c9]').click()");await pg.wait_for_timeout(400)
        tst=await pg.evaluate("[...document.querySelectorAll('.toast,#toast')].map(t=>t.textContent).join(' ')")
        check('copy toast tells unchecked count', '차트에 안 들어갔어요' in tst, tst)
        if SHOTS:
            await pg.evaluate("S.oCat='PE';render();window.scrollTo(0,0)");await pg.wait_for_timeout(200)
            el=await pg.query_selector('.ckbar');await pg.evaluate("document.querySelector('.ckbar').scrollIntoView();window.scrollBy(0,-140)")
            await pg.screenshot(path='/tmp/pecheck_full.png')
        # quick panel stale
        await pg.evaluate("S.sel.checkup=null;S.ckMode=true;S.ckPid='h1';render()");await pg.wait_for_timeout(400)
        check('stale banner shown', await pg.evaluate("!!document.querySelector('.ckold [data-act=pesame]')"))
        check('copy text marks stale', '오늘 미확인' in await pg.evaluate("ckText(ckCur())"))
        if SHOTS: await pg.evaluate("document.querySelector('.ckold').scrollIntoView();window.scrollBy(0,-200)");await pg.screenshot(path='/tmp/pecheck_quick.png')
        await pg.click('[data-act=pesame]');await pg.wait_for_timeout(300)
        check('same as yesterday clears', await pg.evaluate("!document.querySelector('.ckold')") and '오늘 미확인' not in await pg.evaluate("ckText(ckCur())"))
        await pg.click('[data-act=ckcopy]');await pg.wait_for_timeout(300)
        tl=await pg.evaluate("JSON.parse(localStorage.getItem('tapLog')||'[]')")
        check('tap log recorded', any(x[0]=='고른 항목 차트 복사' and x[1]>=1 for x in tl), tl)
        await pg.evaluate("qsRender&&document.getElementById('qsBody')&&qsRender()")
        check('settings shows tap table', 'taptb' in (await pg.evaluate("(document.getElementById('qsBody')||{}).innerHTML||''")))
        await ctx.close()
        check('no page errors',not errs,errs[:3])
        await b.close()
    print('ALL PASS' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
asyncio.run(main())
