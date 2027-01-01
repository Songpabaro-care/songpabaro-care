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
    elif patch:
        t=o.setdefault(ks[-1],{})
        for kk,vv in v.items():
            pp=kk.split('/');q=t
            for x in pp[:-1]: q=q.setdefault(x,{})
            if vv is None: q.pop(pp[-1],None)
            else: q[pp[-1]]=vv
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
    import hashlib
    et=lambda v:'"'+hashlib.md5(json.dumps(v,sort_keys=True,ensure_ascii=False).encode()).hexdigest()+'"'
    if r.method=='GET' and r.headers.get('x-firebase-etag')=='true':
        v=get(path);return await route.fulfill(json=v,headers={'ETag':et(v),'Access-Control-Expose-Headers':'ETag'})
    if r.method=='PUT' and r.headers.get('if-match') and r.headers.get('if-match')!=et(get(path)):
        return await route.fulfill(status=412,json={'error':'etag'})
    if r.method=='GET':
        if r.headers.get('accept')=='text/event-stream':
            return await route.fulfill(status=200,headers={"Content-Type":"text/event-stream"},body="event: put\ndata: "+json.dumps({"path":"/","data":get(path)})+"\n\n")
        return await route.fulfill(content_type='application/json',body=json.dumps(get(path)))
    body=r.post_data
    if r.method=='POST':
        import random,string
        key='-N'+''.join(random.choice(string.ascii_letters) for _ in range(10))
        setp(path+'/'+key,json.loads(body));return await route.fulfill(json={'name':key})
    if path.startswith('/munjinNo/') and r.method=='PUT' and get(path) is not None:
        return await route.fulfill(status=401,json={'error':'Permission denied'})
    v=json.loads(body) if body else None
    setp(path,v if r.method!='DELETE' else None,patch=r.method=='PATCH')
    return await route.fulfill(json=v)
async def main():
    import time
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},"rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"보리","chartNo":"55","species":"dog","soap":{"s":"","o":"","a":"","p":""},"pe":{}},"c2":{"id":"c2","name":"콩이","chartNo":"56","species":"dog","soap":{"s":"","o":"","a":"","p":""}}}}}})
    R=DB["rooms"]["songpa-baro-care"]
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        errs=[]
        ctx=await b.new_context(viewport={'width':390,'height':844},accept_downloads=True);pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https?://'),handle)
        R['care_patients']={'h1':{'id':'h1','name':'초코','chartNo':'777','species':'dog','category':'입원'}}
        await pg.goto('file:///home/claude/songpabaro-care/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("document.querySelector('[data-r=ord][data-act=room]').click()");await pg.wait_for_timeout(400)
        await pg.click('[data-act=ordf][data-k=gc]');await pg.wait_for_timeout(300)
        await pg.select_option('#gcPt','h1');await pg.click('[data-act=gcmk]');await pg.wait_for_timeout(2500)
        print('open',await pg.evaluate("!!document.querySelector('#gcM.open')"),list((R.get('gc') or {}).keys()))
        import time
        await pg.fill('[data-gcf=kcal]','3500');await pg.press('[data-gcf=kcal]','Tab');await pg.fill('.gcfdb [data-gci=bw]','5');await pg.press('.gcfdb [data-gci=bw]','Tab');await pg.wait_for_timeout(800)
        print('food',await pg.evaluate("document.querySelector('.gcfd summary').innerText"))
        await pg.click('[data-act=gcstart][data-v="2"]');await pg.wait_for_timeout(1500)
        print('plan',list(R['gc'].values())[0].get('plan'))
        print('slots',await pg.evaluate("[...document.querySelectorAll('.gcsl button')].map(b=>b.innerText).join(' ')"))
        for i,(g,ins) in enumerate([('320',False),('210',False),('120',False)]):
            if i: await pg.click(f'.gcsl button >> nth={i}')
            await pg.fill('#gcG',g)
            if i==1:
                await pg.click('[data-act=gctg][data-v=fd]');await pg.click('[data-act=gcfr][data-v=".5"]')
            if i==2:
                await pg.click('[data-act=gctg][data-v=fd]');await pg.fill('#gcFg','30')
            await pg.click('[data-act=gcadd]');await pg.wait_for_timeout(1500)
        print('ptsd',[(v.get('g'),v.get('ins'),v.get('u'),v.get('fg'),v.get('fr')) for v in list(R['gc'].values())[0].get('pts',{}).values()]);print('pts',len(list(R['gc'].values())[0].get('pts',{})))
        print('stat',await pg.evaluate("document.querySelector('.gcst')&&document.querySelector('.gcst').innerText"))
        await pg.select_option('[data-gci=n]','카닌슐린 (Vetsulin)');await pg.wait_for_timeout(1200)
        await pg.click('[data-act=gcu]');await pg.wait_for_timeout(300)
        await pg.evaluate("S.wp.v=1.375");await pg.click('[data-act=wpok]');await pg.wait_for_timeout(1500)
        print('ins',list(R['gc'].values())[0].get('ins'))
        print('dose',await pg.evaluate("document.querySelector('.gcdose').innerText"))
        await pg.click('[data-act=gcdil][data-v="10"]');await pg.wait_for_timeout(1500)
        print('dose10',await pg.evaluate("document.querySelector('.gcdose').innerText"))
        await pg.evaluate("gcTick()");print('alarm',await pg.evaluate("document.querySelector('#gcW')&&document.querySelector('#gcW').innerText"))
        await pg.screenshot(path='/tmp/gc.png')
        async with pg.expect_download() as dl:
            await pg.click('[data-act=gcpng]')
        d=await dl.value;await d.save_as('/tmp/gc_out.png');print('png',d.suggested_filename)
        await pg.click('[data-act=gcclose] >> nth=0');await pg.wait_for_timeout(1500)
        pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await pg.click('[data-act=gcopen] >> nth=0');await pg.wait_for_timeout(800)
        await pg.click('[data-act=gcrm]');await pg.wait_for_timeout(1500);print('after rm',list((R.get('gc') or {}).keys()))
        print('list',await pg.evaluate("[...document.querySelectorAll('.gccard')].map(x=>x.innerText.replace(/\\n/g,' '))"))
        print('errors',errs);await b.close()
asyncio.run(main())
