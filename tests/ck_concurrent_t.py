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
        errs=[];pgs=[]
        for nm in ['A','B']:
            ctx=await b.new_context(viewport={'width':390,'height':844})
            pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route(re.compile(r'^https?://'),handle)
            await pg.goto('file:///home/claude/songpabaro-care/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2000)
            await pg.evaluate("document.querySelector('[data-r=checkup][data-act=room]').click()");await pg.wait_for_timeout(600)
            await pg.evaluate("document.querySelector('#list .tile[data-id=c1]').click()");await pg.wait_for_timeout(400)
            pgs.append(pg)
        A,B=pgs
        # 1) same field S, simultaneous
        await asyncio.gather(A.evaluate("toggleSoapChip('c1','S','식욕 저하')"),B.evaluate("toggleSoapChip('c1','S','구토')"))
        await A.wait_for_timeout(1500)
        print('1 server S:',R['checkup_patients']['c1']['soap']['s'])
        # 2) different fields
        await asyncio.gather(A.evaluate("toggleSoapChip('c1','A','Cataract')"),B.evaluate("(()=>{const p=find('checkup','c1');p.pe=p.pe||{};p.pe.mur='Grade II/VI';save('checkup')})()"))
        await A.wait_for_timeout(1500)
        c=R['checkup_patients']['c1'];print('2 server A:',c['soap']['a'],'| mur:',c.get('pe',{}).get('mur'))
        # 3) remove chip on A while B adds another
        await asyncio.gather(A.evaluate("toggleSoapChip('c1','S','식욕 저하')"),B.evaluate("toggleSoapChip('c1','S','기침')"))
        await A.wait_for_timeout(1500)
        print('3 server S:',R['checkup_patients']['c1']['soap']['s'])
        # wait for both to resync and compare local views
        await A.wait_for_timeout(5000)
        la=await A.evaluate("find('checkup','c1').soap.s");lb=await B.evaluate("find('checkup','c1').soap.s")
        print('local A:',la,'| local B:',lb)
        # 4) A deletes c2 while B edits c2
        await B.evaluate("document.querySelector('[data-act=back]')&&document.querySelector('[data-act=back]').click()")
        await asyncio.gather(A.evaluate("(()=>{S.p.checkup=S.p.checkup.filter(x=>x.id!=='c2');save('checkup')})()"),B.evaluate("(()=>{const p=find('checkup','c2');p.pe={wt:'5.0'};save('checkup')})()"))
        await A.wait_for_timeout(6000)
        print('4 server c2:',R['checkup_patients'].get('c2'))
        print('  A list:',await A.evaluate("getL('checkup').map(x=>x.name)"),'B list:',await B.evaluate("getL('checkup').map(x=>x.name)"))
        print('errors',errs);await b.close()
asyncio.run(main())
