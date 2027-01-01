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
        setp(path+'/'+key,json.loads(body));return await route.fulfill(json={'name':key})
    if path.startswith('/munjinNo/') and r.method=='PUT' and get(path) is not None:
        return await route.fulfill(status=401,json={'error':'Permission denied'})
    v=json.loads(body) if body else None
    setp(path,v if r.method!='DELETE' else None,patch=r.method=='PATCH')
    return await route.fulfill(json=v)
async def main():
    import time
    t=int(time.time()*1000)
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},
      "rooms":{"songpa-baro-care":{"config":{"lab":{"mode":"collect"}},
        "labv":{"7995":{"URINE":{"t":t-60000,"u":"fluidlab #000189 · 2026-12-06 13:36:15","items":{"USG":"1.0460","U-RBC":"30 /µL","U-WBC":"3 /µL","U-SEC":"0-5 /µL","U-nSEC":"5-25 /µL","U-세균":"Negative"}}}},
        "checkup_patients":{"c1":{"id":"c1","name":"보리","species":"dog","room":"검진 1","pe":{"ccs":"2 very soft"},"soap":{}}},"care_patients":{"h9":{"id":"h9","name":"마루","chartNo":"7995","species":"cat","category":"입원","logs":[]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        errs=[]
        ctx=await b.new_context(viewport={'width':1600,'height':1000})
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/songpabaro-care/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        r=await pg.evaluate("""()=>({an:qAnOf("요분석기(기계)"),stick:qAnOf("요스틱"),panel:qAnOf("요검사 종합"),nm:ANZN.URINE,
          mix:qAnMan(["요스틱","요분석기(기계)"]),only:qAnMan(["요분석기(기계)"]),hist:labHist("7995").map(x=>x.uk),html:labHtml().includes("요검사기")})""")
        print(r)
        c=await pg.evaluate("""()=>{const d={id:"x1",name:"초코",species:"dog",pe:{cca:"1 slightly decreased",ccs:"2 very soft",ccf:"1 slightly increased (2-3x/day) or blood/mucus"},soap:{}},
          e={id:"x2",name:"보리",species:"dog",pe:{wt:"4"},soap:{}},cat={id:"x3",name:"나비",species:"cat",pe:{},soap:{}};
          return {txt:oText(d),none:oText(e).includes("CCECAI"),catTabs:oscOf(cat).some(c=>c.t==="CCECAI"),dogTabs:oscOf(d).some(c=>c.t==="CCECAI"),
           full:ccScore({pe:{cca:"3 x",ccp:"3 x",ccv:"2 x",ccs:"3 x",ccf:"2 x",ccw:"1 x",ccb:"0 x",cce:"0 x",ccr:"0 x"}}),box:ccBox(d)}}""")
        print(c['txt']);print(c['full'],c['none'],c['catTabs'],c['dogTabs']);print(c['box'][:200])
        if 'Total: 4/27 → mild (3/9 items scored)' not in c['txt'] or c['none'] or c['catTabs'] or not c['dogTabs'] or c['full']['t']!=14 or c['full']['g']!='very severe': errs.append('ccecai')
        if r['an']!='URINE' or r['stick'] is not None or r['nm']!='요검사기': errs.append('mapping')
        if r['only'].get('man') or r['only'].get('an')!=['URINE']: errs.append('only urine should auto-complete')
        if not r['mix'].get('man'): errs.append('mixed should be manual')
        if r['hist']!=['URINE'] or not r['html']: errs.append('labv display')
        await pg.evaluate("()=>{S.p.checkup=[{id:'c1',name:'보리',species:'dog',room:'검진 1',pe:{ccs:'2 very soft',cca:'1 slightly decreased',ccv:'3 severe (>3x/week)',ccp:'0 normal',ccb:'1 1.5-1.99 g/dL',ccf:'1 slightly increased (2-3x/day) or blood/mucus',ccw:'0 none'},soap:{}}];S.room='checkup';S.oCat='CCECAI';S.sel.checkup='c1';render()}");await pg.wait_for_timeout(800)
        el=await pg.query_selector('.osub');
        print(await pg.evaluate('()=>[S.room,(S.p.checkup||[]).length,S.sel.checkup]'));await pg.screenshot(path='/tmp/cc_full.png')
        if el: await el.screenshot(path='/tmp/cc_tab.png')
        else: errs.append('no osub')
        async with pg.expect_download() as dl:
            await pg.click('[data-act="ccpng"]')
        D=await dl.value;print('download',D.suggested_filename);await D.save_as('/tmp/ccecai.png')
        if D.suggested_filename!='ccecai.png': errs.append('png name')
        await b.close()
        print('errors',errs)
asyncio.run(main())
