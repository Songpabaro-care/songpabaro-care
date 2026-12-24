# 같은 환축에 두 기기가 동시에 기록해도 사라지지 않는지 (ETag 지원/미지원 둘 다)
import json,re,asyncio,hashlib,sys
from playwright.async_api import async_playwright
ETAG = '--noetag' not in sys.argv
DB={}
def get(path):
    o=DB
    for k in [x for x in path.split('/') if x]:
        if isinstance(o,list):
            k=int(k)
            if k>=len(o): return None
            o=o[k];continue
        if not isinstance(o,dict) or k not in o: return None
        o=o[k]
    return o
def setp(path,v,patch=False):
    ks=[x for x in path.split('/') if x];o=DB
    for k in ks[:-1]: o=o[int(k)] if isinstance(o,list) else o.setdefault(k,{})
    if isinstance(o,list):  # 배열의 한 칸만 쓰기 (tasks/3, logs/57)
        i=int(ks[-1]);o.extend([None]*(i+1-len(o)));o[i]={**(o[i] or {}),**v} if patch else v
    elif v is None: o.pop(ks[-1],None)
    elif patch: o.setdefault(ks[-1],{}).update(v)
    else: o[ks[-1]]=v
def et(v): return 'null_etag' if v is None else hashlib.md5(json.dumps(v,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
H={"Access-Control-Allow-Origin":"*","Access-Control-Expose-Headers":"ETag"}
async def handle(route):
    r=route.request;u=r.url
    if 'accounts:signUp' in u: return await route.fulfill(json={"localId":"UIDtest99ZZ","idToken":"T","refreshToken":"R","expiresIn":"3600"})
    if 'securetoken' in u: return await route.fulfill(json={"user_id":"UIDtest99ZZ","id_token":"T","refresh_token":"R","expires_in":"3600"})
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if not m: return await route.abort()
    path=m.group(1); hd=r.headers
    await asyncio.sleep(0.15)
    if r.method=='GET':
        if hd.get('accept')=='text/event-stream':
            return await route.fulfill(status=200,headers={"Content-Type":"text/event-stream"},body="event: put\ndata: "+json.dumps({"path":"/","data":get(path)})+"\n\n")
        v=get(path);h=dict(H)
        if ETAG and hd.get('x-firebase-etag')=='true': h['ETag']=et(v)
        return await route.fulfill(status=200,headers=h,content_type='application/json',body=json.dumps(v))
    body=r.post_data
    if ETAG and r.method=='PUT' and hd.get('if-match') and hd.get('if-match')!=et(get(path)):
        return await route.fulfill(status=412,headers=H,json=get(path))
    v=json.loads(body) if body else None
    setp(path,v if r.method!='DELETE' else None,patch=r.method=='PATCH')
    return await route.fulfill(headers=H,json=v)

import time
LOG=[]
def ok(name,cond,info=''):
    LOG.append(('OK ' if cond else 'FAIL ')+name+(' · '+str(info) if info else ''))
async def tapx(pg,sel,i=0):
    l=pg.locator(sel).nth(i)
    for k in range(3):
        try:
            await l.scroll_into_view_if_needed(timeout=4000);await l.tap(timeout=4000);break
        except Exception as e:
            if k==2:LOG.append('FAIL tap '+sel+' · '+str(e).split(chr(10))[0][:90])
            await pg.wait_for_timeout(400)
    await pg.wait_for_timeout(450)
async def main():
    now=int(time.time()*1000)
    def T(i,n,ev,m): return {"id":i,"name":n,"every":ev,"due":now+m*60000,"c":now-3600000,"h":[{"due":now-3600000,"t":now-3500000,"by":"원장","lid":"l"+i}]}
    pts={"h1":{"id":"h1","name":"까미","chartNo":"1001","species":"dog","category":"입원","bw":"5","tasks":[T("a%d"%k,"심박수 측정 %d"%k,4,-10) for k in range(8)],"logs":[{"id":"la%d"%k,"time":"09:00","d":"","at":now-3500000,"text":"✓ 심박수 측정 · 처치: 원장"} for k in range(8)]}}
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":pts}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={"width":1280,"height":760})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("()=>{qls('fchat','1');const p=find('care','h1');p.logs.forEach(l=>l.d=todayStr());fcShow();scrOpen('tab',true)}");await pg.wait_for_timeout(1500)
        await pg.evaluate("()=>{tkOpen('h1');}");await pg.wait_for_timeout(800)
        vis=await pg.evaluate("(()=>{const c=document.getElementById('fchat');return !!c&&getComputedStyle(c).display!=='none'&&c.offsetHeight>0})()")
        LOG.append('fchat visible '+str(vis)+' '+str(await pg.evaluate("[fcPref(),OKD,Q.view,document.getElementById('fchat').style.display,!!FC.pip,getComputedStyle(document.getElementById('fchat')).display,JSON.stringify(document.getElementById('fchat').getBoundingClientRect())]")))
        await pg.evaluate("()=>{FC.pip={closed:false,screenX:screenX+innerWidth-340,screenY:screenY+Math.max(0,outerHeight-innerHeight)+innerHeight-320,outerWidth:330,outerHeight:310,document:document.implementation.createHTMLDocument('x'),addEventListener(){},close(){}}}")
        await pg.wait_for_timeout(1500)
        await pg.evaluate("(()=>{const s=document.querySelector('#tk .sheet');s.scrollTop=s.scrollHeight})()");await pg.wait_for_timeout(300)
        cov=await pg.evaluate("""(()=>{const bt=document.querySelector('#tk [data-act=tkcopy]'),w=FC.pip;if(!bt)return 'nobtn';const a=bt.getBoundingClientRect(),bx=Math.max(0,(outerWidth-innerWidth)/2),by=Math.max(0,outerHeight-innerHeight-bx),l=w.screenX-screenX-bx,t=w.screenY-screenY-by,b={left:l,top:t,right:l+w.outerWidth,bottom:t+w.outerHeight};return (a.right>b.left&&a.left<b.right&&a.bottom>b.top&&a.top<b.bottom)?'covered':'clear'})()""")
        LOG.append('dbg0 '+str(await pg.evaluate("(()=>{try{fcAvoid();const w=FC.pip;return [typeof w, w&&w.closed, w&&w.screenX, screenX, screenY, outerWidth, outerHeight, innerWidth, innerHeight, w&&w.screenY]}catch(e){return 'ERR '+e.message}})()")))
        LOG.append('dbg '+str(await pg.evaluate("(()=>{const s=document.querySelector('#tk .sheet'),bt=document.querySelector('#tk [data-act=tkcopy]');return [s.style.paddingBottom,s.scrollTop,s.scrollHeight,s.clientHeight,JSON.stringify(s.getBoundingClientRect()),JSON.stringify(bt.getBoundingClientRect()),innerHeight]})()")))
        ok('복사 버튼이 채팅창에 안 가림',cov=='clear',cov)
        await pg.screenshot(path='/tmp/fc.png')
        print('\n'.join(LOG));print('errors',errs);await b.close()
try:
    asyncio.run(main())
except Exception as e:
    print('\n'.join(LOG));print('CRASH',str(e).split(chr(10))[0][:200])
