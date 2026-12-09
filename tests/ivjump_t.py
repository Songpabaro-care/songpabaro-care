# 📋 모든 차트·그림 복사 → 인투벳 창 앞으로(sbintovet://go, 윈도우 PC) · 링크 복사는 제외 · 차트 복사 보드: 돌아오면 다음 환축 자동 선택 · 기기별 끄기 (가짜 Firebase)
# 📊 바이탈 그림: 다른 환축에도 버튼, 모두 담은 뒤에도 버튼 유지, 추가 측정 → 앞 기록 합친 업데이트 그림, ⬇ 사진 파일 (가짜 Firebase)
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
    def L(ago,txt):
        t=now-ago;import datetime;d=datetime.datetime.fromtimestamp(t/1000)
        return {"id":f"l{t}","time":d.strftime("%H:%M"),"d":d.strftime("%Y-%m-%d"),"at":t,"text":txt}
    lg=[L(2*H,"세파졸린 IV"),L(1*H,"배뇨 정상")]
    mk=lambda i,n,cp:{"id":i,"name":n,"chartNo":i[1:]+"07","species":"dog","category":"입원","logs":lg,"cpAt":cp}
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"진료실","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{"h1":mk("h1","초코",now-3*H),"h2":mk("h2","나비",now),"h3":mk("h3","두부",0)}}}})
    ok=True
    def check(n,c):
        nonlocal ok;print(("PASS " if c else "FAIL ")+n);ok=ok and c
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1500,'height':900},permissions=['clipboard-read','clipboard-write'],user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36');pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("window.__fr=[];new MutationObserver(m=>m.forEach(r=>r.addedNodes.forEach(n=>{if(n.tagName==='IFRAME')__fr.push(n.src)}))).observe(document.body,{childList:true})")
        src=await pg.evaluate("ivJump.toString()");check('real ivJump opens sbintovet://go','sbintovet://go' in src)
        await pg.evaluate("ivJump=function(){if(ivJumpOn()&&innerWidth>=1000&&/Windows/i.test(navigator.userAgent))__fr.push('JUMP')};pcOpen();pcPick('h1')");await pg.wait_for_timeout(400)
        check('hint mentions jump','인투벳 창이 앞으로' in await pg.inner_text('.pcpanel'))
        await pg.click('.pcbig');await pg.wait_for_timeout(500)
        check('board copy jumps once', await pg.evaluate("__fr.filter(x=>x==='JUMP').length")==1)
        check('clipboard ok','세파졸린' in await pg.evaluate("navigator.clipboard.readText()"))
        await pg.reload();await pg.wait_for_timeout(2500);await pg.evaluate("window.__fr=[];ivJump=function(){if(ivJumpOn()&&innerWidth>=1000&&/Windows/i.test(navigator.userAgent))__fr.push('JUMP')};pcOpen();pcPick('h1')");await pg.wait_for_timeout(300)
        await pg.evaluate("S.pcNx={id:'h1',t:Date.now(),away:false};dispatchEvent(new Event('blur'));dispatchEvent(new Event('focus'))");await pg.wait_for_timeout(400)
        check('next patient = 두부 (skips 나비 with 0 new)', await pg.evaluate("S.pcSel")=='h3')
        await pg.click('.pcbig');await pg.wait_for_timeout(300)
        await pg.evaluate("dispatchEvent(new Event('blur'));dispatchEvent(new Event('focus'))");await pg.wait_for_timeout(400)
        check('all done stays', await pg.evaluate("S.pcSel")=='h3')
        # focus without blur after a pick -> no advance
        await pg.evaluate("dispatchEvent(new Event('focus'))")
        # toggle off
        await pg.evaluate("__fr.length=0");await pg.click('.ivj');await pg.wait_for_timeout(300)
        check('toggle off saved', await pg.evaluate("localStorage.getItem('ivjump')")=='0' and not await pg.is_checked('.ivj input'))
        await pg.evaluate("pcPick('h1');S.pcMode='all'");await pg.evaluate("pcRender()");await pg.click('.pcbig');await pg.wait_for_timeout(400)
        check('no jump when off', await pg.evaluate("__fr.filter(x=>x==='JUMP').length")==0)
        await pg.click('.ivj');await pg.wait_for_timeout(200);await pg.evaluate("__fr.length=0;copy('마취 기록','m')");await pg.wait_for_timeout(500)
        check('any chart copy jumps (copy())', await pg.evaluate("__fr.length")==1)
        await pg.evaluate("__fr.length=0;copy('https://x','link',1)");await pg.wait_for_timeout(500)
        check('link copy does not jump', await pg.evaluate("__fr.length")==0)
        await pg.evaluate("ivJump=function(){if(ivJumpOn()&&innerWidth>=1000&&/Windows/i.test(navigator.userAgent))__fr.push('JUMP')}")
        await pg.evaluate("copy('x','m')");await pg.wait_for_timeout(500)
        check('non-Windows device does not jump', await pg.evaluate("__fr.length")==0)
        el=await pg.query_selector('#pcb');await pg.evaluate("pcPick('h2');pcPick('h1')");await pg.wait_for_timeout(300);await el.screenshot(path='/tmp/ivjump.png')
        await b.close();print('errors',errs);print('ALL OK' if ok and not errs else 'SOME FAILED')
asyncio.run(main())
