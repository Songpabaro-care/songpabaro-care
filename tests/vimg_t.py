# 📊 바이탈 표 그림 복사 → 글 복사에서 빠짐·되살리기 · PNG 데이터 내장 · 서버 PC 보관(ckq) · 지난 검진 비교 테스트 (가짜 Firebase)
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
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"진료실","ok":True}},
      "rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"롱롱","chartNo":"1207","species":"dog","bw":"5.83","category":"입원","logs":[],"tasks":[{"id":"t1","name":"바이탈 측정","due":now-3*H,"every":1},{"id":"t2","name":"세파졸린 IV","due":now-2*H,"every":12}]}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n);ok=ok and c
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1500,'height':900},permissions=['clipboard-read','clipboard-write']);pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("""(()=>{const p=find('care','h1');tDone(p,'t1',{v:{hr:120,rr:24,t:38.6},quiet:true,skip:false,at:Date.now()-2*3600000});tDone(p,'t1',{v:{hr:175,rr:30,t:39.6},quiet:true,at:Date.now()-3600000});tDone(p,'t2',{quiet:true});save('care')})()""")
        await pg.wait_for_timeout(500);await pg.evaluate("pcOpen();S.pcSel='h1';pcRender()");await pg.wait_for_timeout(500)
        r=await pg.evaluate("[!!document.querySelector('.pcc.vimg'),careRows(find('care','h1'),'new').length]");print(r)
        check('vitals card shown', r[0])
        n0=r[1]
        await pg.evaluate("document.querySelector('[data-act=vimgcp][data-m=tbl]').click()");await pg.wait_for_timeout(800)
        r2=await pg.evaluate("[careRows(find('care','h1'),'new').length,careRows(find('care','h1'),'new').map(l=>l.text).join('|'),Object.keys(find('care','h1').vimg||{}).length]");print(r2)
        check('vital lines removed from text copy', r2[0]==n0-2 and '세파졸린' in r2[1] and r2[2]==2)
        cnv=await pg.evaluate("(()=>{const c=vitTblCanvas(find('care','h1'),[]||[]);return 0})()") if False else None
        du=await pg.evaluate("(()=>{const p=find('care','h1');const vi=p.vimg;p.vimg={};const R=vitRows(p);p.vimg=vi;return vitTblCanvas(p,R).toDataURL()})()")
        import base64;open('/tmp/vtbl.png','wb').write(base64.b64decode(du.split(',')[1]))
        await pg.evaluate("document.querySelector('[data-act=vimgundo]').click()");await pg.wait_for_timeout(500)
        check('undo restores', await pg.evaluate("careRows(find('care','h1'),'new').length")==n0)
        await b.close();print('errors',errs);print('ALL OK' if ok and not errs else 'SOME FAILED')
asyncio.run(main())
