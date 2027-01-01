import json,re,asyncio
from playwright.async_api import async_playwright
DB={}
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
    elif patch: o.setdefault(ks[-1],{}).update(v)
    else: o[ks[-1]]=v
LOG=[]
async def handle(route):
    r=route.request;u=r.url
    if 'accounts:signUp' in u: return await route.fulfill(json={"localId":"UIDtest99ZZ","idToken":"T","refreshToken":"R","expiresIn":"3600"})
    if 'securetoken' in u: return await route.fulfill(json={"user_id":"UIDtest99ZZ","id_token":"T","refresh_token":"R","expires_in":"3600"})
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if not m: return await route.abort()
    path=m.group(1)
    LOG.append(r.method+' '+path)
    if r.method=='GET':
        if r.headers.get('accept')=='text/event-stream':
            return await route.fulfill(status=200,headers={"Content-Type":"text/event-stream"},body="event: put\ndata: "+json.dumps({"path":"/","data":get(path)})+"\n\n")
        return await route.fulfill(content_type='application/json',body=json.dumps(get(path)))
    body=r.post_data
    if r.method=='POST':
        import random,string
        key='-N'+''.join(random.choice(string.ascii_letters) for _ in range(10))
        _o=json.loads(body)
        if isinstance(_o.get('t'),dict): _o['t']=int(__import__('time').time()*1000)
        setp(path+'/'+key,_o);return await route.fulfill(json={'name':key})
    if path.startswith('/munjinNo/') and r.method=='PUT' and get(path) is not None:
        return await route.fulfill(status=401,json={'error':'Permission denied'})
    v=json.loads(body) if body else None
    setp(path,v if r.method!='DELETE' else None,patch=r.method=='PATCH')
    return await route.fulfill(json=v)
async def run(vet, adm=False):
    DB.clear()
    dev={"name":"1진료실 PC","ok":True}
    if vet: dev["vet"]=True
    DB.update({"admins":({"UIDtest99ZZ":True} if adm else {"UIDadmin":True}),"devices":{"UIDtest99ZZ":dev},
      "rooms":{"songpa-baro-care":{"drugs":{"list":[{"n":"세파졸린","d":22,"c":100,"f":"BID","r":"IV","i":0}],"ok":True,"by":"원장님 폰","seen":[]}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        errs=[]
        ctx=await b.new_context(viewport={'width':390,'height':844})
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/repo/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        print('S.vet',await pg.evaluate("S.vet"),'canRx',await pg.evaluate("canRx()"))
        await pg.evaluate("rxCfgOpen()");await pg.wait_for_timeout(300)
        dis=await pg.evaluate("document.querySelector('#rxRows [data-rxf=d]').disabled")
        btn=await pg.evaluate("!!document.querySelector('[data-act=rxcfgsave]')")
        print('입력 막힘',dis,'저장 버튼',btn)
        if btn:
            await pg.fill('#rxRows [data-rxf=d]','25');await pg.click('[data-act=rxcfgsave]');await pg.wait_for_timeout(600)
            d=DB['rooms']['songpa-baro-care']['drugs'];print('저장',d['list'][0]['d'],d['by'],d.get('log'))
            await pg.evaluate("rxCfgOpen()");await pg.wait_for_timeout(300)
            print('기록 표시',await pg.evaluate("(document.querySelector('#rxS details')||{}).textContent"))
        print('errors',errs);await b.close()
async def main():
    print('== 수의사 기기');await run(True)
    print('== 일반 기기');await run(False)
    print('== 관리자');await run(False,True)
asyncio.run(main())

async def dev_toggle():
    DB.clear()
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True},"U2":{"name":"1진료실 PC","ok":True}},"rooms":{"songpa-baro-care":{}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':390,'height':844})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await pg.goto('file:///home/claude/repo/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("$('#dv').classList.add('open');devLoad()");await pg.wait_for_timeout(500)
        await pg.evaluate("document.querySelectorAll('details.dvg').forEach(x=>x.open=true)")
        await pg.click('[data-act=devvet][data-u=U2]');await pg.wait_for_timeout(600)
        print('지정 후',DB['devices']['U2'].get('vet'),await pg.evaluate("(document.querySelector('[data-act=devvet][data-u=U2]')||{}).textContent"))
        await pg.click('[data-act=devvet][data-u=U2]');await pg.wait_for_timeout(600)
        print('해제 후',DB['devices']['U2'].get('vet'))
        print('errors',errs);await b.close()
print('== 기기 관리 토글');asyncio.run(dev_toggle())
