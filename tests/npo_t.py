# 🚫 NPO(금식) 칸: 처치 현황판 칸 보기의 회색 줄무늬가 밝은 화면·밤 화면 모두에서 보이는지 · 먹은 기록이 있는 칸은 그 색이 이김 · 칸 크기는 그대로 (가짜 Firebase)
# 줄 바탕색(식이 주황) 규칙이 뒤에 있어서 줄무늬가 가려져 있었어요(12/26 고침). 규칙 순서를 바꾸면 여기서 잡혀요.
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/npo_t.py [--shots]
import json,re,asyncio,time,sys
from playwright.async_api import async_playwright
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
    for k in ks[:-1]: o=o.setdefault(k,{})
    if v is None: o.pop(ks[-1],None)
    elif patch: o.setdefault(ks[-1],{}).update(v)
    else: o[ks[-1]]=v
async def handle(route):
    r=route.request;u=r.url
    if 'accounts:signUp' in u: return await route.fulfill(json={"localId":"UIDtest99ZZ","idToken":"T","refreshToken":"R","expiresIn":"3600"})
    if 'securetoken' in u: return await route.fulfill(json={"user_id":"UIDtest99ZZ","id_token":"T","refresh_token":"R","expires_in":"3600"})
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if not m: return await route.abort()
    path=m.group(1)
    if r.method=='GET':
        if r.headers.get('accept')=='text/event-stream':
            return await route.fulfill(status=200,headers={"Content-Type":"text/event-stream"},body="event: put\ndata: "+json.dumps({"path":"/","data":get(path)})+"\n\n")
        return await route.fulfill(content_type='application/json',body=json.dumps(get(path)))
    body=r.post_data
    if r.method=='POST':
        key='-N%d'%int(time.time()*1000);setp(path+'/'+key,json.loads(body));return await route.fulfill(json={'name':key})
    v=json.loads(body) if body else None
    setp(path,v if r.method!='DELETE' else None,patch=r.method=='PATCH')
    return await route.fulfill(json=v)
now=int(time.time()*1000);H=3600000;SHOTS='--shots' in sys.argv
P=lambda i,n,ct,**k:{"id":i,"name":n,"chartNo":"100"+i[1:],"species":"dog","bw":"4.7","category":ct,"logs":[],"tasks":[{"id":"t"+i,"name":"세파졸린 IV 0.3mL (22mg/kg BID)","due":now+3*H,"every":12,"c":now-10*H}] if ct=="입원" else [],**k}
fd=lambda ago,v:{"id":"f%d"%ago,"t":now-ago*H,"food":"i/d","amt":"1/2캔","eat":{"v":v,"t":now-ago*H+600000,"by":"김간호"}}
DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"처치실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
 "h1":P("h1","초코","입원",npo={"on":True,"from":now-4*H,"until":now+4*H,"by":"김수의"}),                              # 금식 중(4시간 전 ~ 4시간 뒤)
 "h2":P("h2","나비","입원",npo={"on":True,"from":now-6*H,"until":now+2*H,"by":"김수의"},feed=[fd(3,"all"),fd(1,"none")]), # 금식 중에 먹은 기록(다 먹음 · 안 먹음)
 "h3":P("h3","까미","입원"),                                                                                        # 금식 아님
 "h4":P("h4","두부","호텔",npo={"on":True,"from":now-2*H,"until":now+3*H,"w":True,"by":"김수의"}),                   # 호텔(식이 줄이 맨 위)
 "h5":P("h5","구름","입원",npo={"on":False,"from":now-6*H,"end":now-2*H})}}}})                                       # 금식 끝남
ok=True
def check(n,c,info=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
def cols(s): return [[float(x) for x in m.split(',')][:3] for m in re.findall(r'rgba?\(([^)]+)\)',s or '')]
def lum(c):
    f=lambda v:(v/255)/12.92 if v/255<=0.03928 else ((v/255+0.055)/1.055)**2.4
    return 0.2126*f(c[0])+0.7152*f(c[1])+0.0722*f(c[2])
def cr(a,b):
    x,y=lum(a),lum(b);x,y=max(x,y),min(x,y);return round((x+0.05)/(y+0.05),2)
# 식이 줄의 칸들: 지금 칸에서 몇 시간 떨어졌는지(o) · 글자 · 상태(r/y/g/npo) · 그려진 바탕 그림/색 · 글자색 · 크기 · 지금 테두리
FOOD="""(id)=>{const t=document.querySelector('table.txg'),n=+t.dataset.now,td=[...t.querySelectorAll('td.txc2.kfe')].filter(e=>e.dataset.id===id);
 return td.map((e,i)=>{const c=getComputedStyle(e),r=e.getBoundingClientRect();return {o:i-n,x:e.innerText.trim(),k:['r','y','g','npo'].filter(k=>e.classList.contains(k)).join(''),im:c.backgroundImage,bg:c.backgroundColor,co:c.color,w:Math.round(r.width*4)/4,h:Math.round(r.height*4)/4,sh:c.boxShadow}})}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        for th,ko in (('light','밝은 화면'),('dark','밤 화면')):
            ctx=await b.new_context(viewport={'width':1280,'height':800},device_scale_factor=2 if SHOTS else 1)
            await ctx.add_init_script("try{localStorage.setItem('themeMode','%s')}catch(e){}"%th)
            pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https://'),handle)
            await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
            await pg.evaluate("qls('txgrid','1');scrOpen('tx')");await pg.wait_for_timeout(900)
            if SHOTS: await pg.screenshot(path='/tmp/npo_%s.png'%th)
            C={k:await pg.evaluate(FOOD,k) for k in ('h1','h2','h3','h4','h5')};strip=lambda x:'repeating-linear-gradient' in x['im']
            check(f'{ko}으로 열림',await pg.evaluate("document.documentElement.dataset.theme")==th)
            n1=[x for x in C['h1'] if x['x']=='NPO'];o1=[x['o'] for x in n1]
            check(f'{ko}: 금식 칸(4시간 전~4시간 뒤)에 NPO',o1 and o1==list(range(o1[0],o1[-1]+1)) and o1[0]==-4 and o1[-1] in (3,4),o1)
            check(f'{ko}: NPO 칸마다 회색 줄무늬가 실제로 보임',len(n1)>=8 and all(strip(x) for x in n1),[len(n1),sum(strip(x) for x in n1),n1[0]['im'][:90]])
            s=cols(n1[0]['im'])[:1]+cols(n1[0]['im'])[-1:] if strip(n1[0]) else []
            check(f'{ko}: 줄무늬 두 색이 서로 구별됨(1.15 이상)',len(s)==2 and cr(*s)>=1.15,[s,cr(*s)] if len(s)==2 else s)
            t=[cr(cols(n1[0]['co'])[0],x) for x in s] or [cr(cols(n1[0]['co'])[0],cols(n1[0]['bg'])[0])]
            check(f'{ko}: NPO 글자가 또렷함(대비 4.5 이상)',min(t)>=4.5,t)
            nw=[x for x in n1 if x['o']==0][0]
            if th=='light': check("밝은 화면: NPO 칸에서도 '지금' 테두리가 보임(3 이상)",len(s)==2 and '2px inset' in nw['sh'] and min(cr(cols(nw['sh'])[0],x) for x in s)>=3,[nw['sh'],[cr(cols(nw['sh'])[0],x) for x in s]])
            else: check("밤 화면: '지금' 테두리 그대로",'2px inset' in nw['sh'],nw['sh'])
            e=[x for x in C['h2'] if x['k'] in ('g','r')]
            check(f'{ko}: 금식 중에 먹은 기록이 있는 칸은 줄무늬가 아니라 그 상태(다 먹음 초록 · 안 먹음 빨강)',sorted((x['o'],x['k']) for x in e)==[(-3,'g'),(-1,'r')] and not any(strip(x) for x in e),[(x['o'],x['k'],strip(x)) for x in e])
            check(f'{ko}: 금식이 아닌 아이·금식이 끝난 뒤에는 줄무늬 없음',not any(strip(x) for x in C['h3']) and not any(strip(x) for x in C['h5'] if x['o']>=-1) and any(strip(x) for x in C['h5'] if x['o']<=-3),[x['o'] for x in C['h5'] if strip(x)])
            n4=[x for x in C['h4'] if x['x']=='NPO'];check(f'{ko}: 호텔(식이 줄이 맨 위)도 줄무늬',len(n4)>=5 and all(strip(x) for x in n4),len(n4))
            sz=[{(x['w'],x['h']) for x in C[k]} for k in ('h1','h3','h4')]
            check(f'{ko}: NPO 칸 크기 = 다른 식이 칸 크기',all(len(z)==1 for z in sz) and sz[0]==sz[1],[sorted(z) for z in sz])
            await ctx.close()
        print('errors',errs);check('errors 없음',not errs);await b.close()
    print('ALL OK' if ok else 'SOME FAILED')
asyncio.run(main())
sys.exit(0 if ok else 1)
