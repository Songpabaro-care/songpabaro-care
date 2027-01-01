# 🎨 파스텔 톤(밝은 화면): 현황판 · 처치표 만들기 · 그 팝업 — 색만 바뀌고 자리·크기는 그대로 · 상태 색(지남·고름)은 그대로 · 야간 모드엔 영향 없음 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/pastel_t.py
import json,re,asyncio,time,os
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
now=int(time.time()*1000);H=3600000
def T(i,n,due,every,h=None):
    d={"id":"t%d"%i,"name":n,"due":now+int(due*60000),"every":every,"c":now-10*H}
    if h: d["h"]=h
    return d
DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"처치실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
 "h1":{"id":"h1","name":"초코","chartNo":"1001","species":"dog","breed":"토이푸들","bw":"3.4","category":"입원","logs":[],"tasks":[
   T(1,"세파졸린 IV 0.3mL (22mg/kg BID)",-200,12),T(2,"심박수 측정",40,4),T(3,"귀 세정",-150,24)]},
 "h2":{"id":"h2","name":"나비","chartNo":"1002","species":"cat","breed":"코숏","bw":"4.7","category":"입원","logs":[],"tasks":[
   T(5,"혈당 측정",-130,4),T(6,"드레싱",240,24)]}}}}})
ok=True
def check(n,c,info=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
def rgb(s):
    m=re.search(r'rgba?\(([^)]+)\)',s or '');return [float(x) for x in m.group(1).split(',')][:3] if m else None
def lum(c):
    f=lambda v:(v/255)/12.92 if v/255<=0.03928 else ((v/255+0.055)/1.055)**2.4
    return 0.2126*f(c[0])+0.7152*f(c[1])+0.0722*f(c[2])
def cr(a,b):
    a,b=rgb(a),rgb(b)
    if not a or not b: return 0
    x,y=lum(a),lum(b);x,y=max(x,y),min(x,y);return round((x+0.05)/(y+0.05),2)
# 파스텔 규칙만 잠깐 빼고(false) 다시 넣는(true) 스위치 · 모든 요소의 자리/색을 적어 오는 함수
JS=r"""
window.__pst=null;
window.pastel=(on)=>{const has=r=>r.selectorText&&r.selectorText.includes(':where(:root:not(');
  const sh=window.__sh||[...document.styleSheets].find(x=>{try{return [...x.cssRules].some(has)}catch(e){return false}});window.__sh=sh;
  if(!on){const L=[];for(let i=sh.cssRules.length-1;i>=0;i--){const r=sh.cssRules[i];if(has(r)){L.push([i,r.cssText]);sh.deleteRule(i)}}window.__pst=L;return L.length}
  const L=(window.__pst||[]).slice().reverse();L.forEach(([i,t])=>sh.insertRule(t,i));window.__pst=null;return L.length};
window.snap=()=>{const P=['backgroundColor','color','borderTopColor','borderRightColor','borderBottomColor','borderLeftColor','boxShadow'];
  return [...document.querySelectorAll('body *')].filter(e=>e.getClientRects().length&&e.id!=='toast').map(e=>{const c=getComputedStyle(e),r=e.getBoundingClientRect();
    return {s:e.tagName+'.'+[...e.classList].join('.'),r:[r.left,r.top,r.width,r.height].map(v=>Math.round(v*4)/4).join(','),c:P.map(k=>c[k]).join('|')}})};
window.cs=(sel,props)=>{const e=document.querySelector(sel);if(!e)return null;const c=getComputedStyle(e);return props.map(k=>c[k])};
"""
async def page(b,errs,theme):
    ctx=await b.new_context(viewport={'width':1180,'height':820})
    await ctx.add_init_script("try{localStorage.setItem('themeMode','%s')}catch(e){}"%theme)
    pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.route(re.compile(r'^https://'),handle)
    await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
    await pg.evaluate(JS)
    return ctx,pg
async def diff(pg):
    # 파스텔 규칙을 뺐을 때와 넣었을 때를 견줘요. 1분마다 화면이 다시 그려지는 순간과 겹치면 달라 보일 수 있어 3번까지 다시 봐요.
    best=None
    for _ in range(3):
        await pg.wait_for_timeout(300)
        A=await pg.evaluate("snap()");n=await pg.evaluate("pastel(false)");await pg.wait_for_timeout(300)
        B=await pg.evaluate("snap()");m=await pg.evaluate("pastel(true)");await pg.wait_for_timeout(100)
        assert n==m and n>0,(n,m)
        if len(A)!=len(B): continue
        mv=[x['s'] for x,y in zip(A,B) if x['r']!=y['r']];cl=[x['s'] for x,y in zip(A,B) if x['c']!=y['c']]
        if best is None or len(mv)+len(cl)<len(best[0])+len(best[1]): best=(mv,cl,len(A))
        if not mv: break
    return best or (['요소 수가 계속 달라요'],[],0)
OPEN_PLAN="()=>{Q.txgSel='';tkOpen('h1');S.tkTab='plan';tkRender()}"
# 파스텔 규칙을 뺐을 때의 테두리 두께(화면 배율에 따라 1.5px가 1px로 읽혀서 숫자를 못 박아 두지 않고 견줘요)
OFF="(s)=>{pastel(false);const w=getComputedStyle(document.querySelector(s)).borderTopWidth;pastel(true);return w}"
CLOSE="()=>{document.querySelectorAll('.mask.shmk').forEach(m=>{const x=m.querySelector('[data-act=shclose]');if(x&&m.getClientRects().length)x.click()})}"
def block_scoped():
    # 파스텔 블록 안의 규칙은 하나도 빠짐없이 '밝은 화면 전용' 머리말로 시작해야 해요(머리말 없는 규칙이 섞이면 야간 모드 색이 바뀌어요)
    src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','index.html'),encoding='utf-8').read()
    i=src.find('/* ==== 파스텔 톤 (밝은 화면만)');j=src.find('/* ==== 파스텔 톤 끝 ==== */')
    if i<0 or j<i: return None
    css=re.sub(r'/\*.*?\*/','',src[i:j],flags=re.S);PRE=':where(:root:not([data-theme=dark])) '
    sels=[x.strip() for r in css.split('}') if '{' in r for x in r.split('{')[0].split(',')]
    return [len(sels),[x for x in sels if not x.startswith(PRE)]]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        bs=block_scoped()
        check('파스텔 규칙은 모두 밝은 화면 전용(머리말 없는 규칙 없음)', bs and bs[0]>=10 and not bs[1], bs)
        # ── 밝은 화면 ──
        ctx,pg=await page(b,errs,'light')
        check('밝은 화면으로 열림', await pg.evaluate("document.documentElement.dataset.theme")=='light')
        await pg.evaluate("qls('txgrid','1');scrOpen('tx')");await pg.wait_for_timeout(900)
        moved=0;seen=0
        check('현황판 바탕이 아이폰식 연한 회색', await pg.evaluate("cs('#scr',['backgroundColor'])")==['rgb(242, 242, 247)'])
        for nm,sel in (('화면 고르기(고른 것)','.qsw .qtg.on'),('+ 검사 오더','[data-act=qord].qtg.pri'),('카드/칸(고른 것)','.txsw button.on')):
            c=await pg.evaluate("(s)=>cs(s,['backgroundColor','color'])",sel)
            check(nm+': 연한 바탕 + 진한 글자(대비 4.5 이상)', c and lum(rgb(c[0]))>0.6 and cr(c[0],c[1])>=4.5, [c,cr(c[0],c[1])] if c else c)
        nw=await pg.evaluate("[...document.querySelectorAll('.txg td.txc2.now')].map(e=>{const c=getComputedStyle(e);return [c.backgroundColor,c.boxShadow]})")
        rr=[cr(x[0],x[1]) for x in nw]
        check("'지금' 칸 테두리: 2px 그대로 · 어느 칸 색 위에서도 3:1 이상", len(nw)>=4 and all('2px inset' in x[1] for x in nw) and min(rr)>=3.0, [len(nw),min(rr) if rr else None])
        late=await pg.evaluate("[...document.querySelectorAll('.txg td.txc2.r')].map(e=>{const c=getComputedStyle(e);return [c.backgroundColor,c.color]})")
        check("'지남' 빨강 칸은 그대로(상태 색이 이김)", len(late)>=1 and all(x==['rgb(253, 227, 226)','rgb(180, 35, 24)'] for x in late), late[:2])
        d=await diff(pg);moved+=len(d[0]);seen+=d[2]
        check('현황판(칸 보기): 색만 바뀌고 자리·크기 그대로', not d[0] and len(d[1])>20, [d[0][:3],len(d[1]),d[2]])
        await pg.locator('.txg td.txc2.r').first.click();await pg.wait_for_timeout(500)
        on=await pg.evaluate("cs('.txg td.txc2.on',['backgroundColor','boxShadow'])")
        check('고른 칸 테두리: 3px 그대로 · 또렷함(4.5 이상)', on and '3px inset' in on[1] and cr(on[0],on[1])>=4.5, [on,cr(on[0],on[1])] if on else on)
        pane=await pg.evaluate("cs('.txgpr .txgp',['borderTopColor','borderTopWidth','backgroundColor'])");w0=await pg.evaluate(OFF,'.txgpr .txgp')
        check('펼친 칸 테두리는 연한 남색 · 두께 그대로', pane and pane[1]==w0 and lum(rgb(pane[0]))>0.35 and pane[2]=='rgb(255, 255, 255)', [pane,w0])
        d=await diff(pg);moved+=len(d[0]);seen+=d[2]
        check('현황판(칸 펼침): 자리·크기 그대로', not d[0], [d[0][:3],d[2]])
        # 처치표 만들기
        await pg.evaluate(OPEN_PLAN);await pg.wait_for_timeout(600)
        h=await pg.evaluate("cs('.sht th.nwh',['backgroundColor','color','boxShadow'])")
        check("처치표 '지금' 머리칸: 연한 주황 + 진한 글자(대비 4.5 이상) + 아래 주황 줄", h and cr(h[0],h[1])>=4.5 and 'rgb(240, 160, 32)' in h[2], [h,cr(h[0],h[1])] if h else h)
        n2=await pg.evaluate("cs('.sht td.nw',['boxShadow'])")
        check("처치표 '지금' 칸의 주황 테두리는 그대로", n2 and 'rgb(240, 160, 32)' in n2[0] and '2px inset' in n2[0], n2)
        bd=await pg.evaluate("cs('.sht tr.shbd td',['borderTopColor','borderTopWidth'])")
        check('수시 줄 굵은 선: 3px 그대로 · 색만 연하게', bd and bd[1]=='3px' and lum(rgb(bd[0]))>0.5, bd)
        tdon=await pg.evaluate("()=>{const a=cs('.sht td.on',['backgroundColor','color']);pastel(false);const b=cs('.sht td.on',['backgroundColor','color']);pastel(true);return [a,b]}")
        check("예정 칸(●) 색은 그대로", tdon[0] and tdon[0]==tdon[1], tdon)
        d=await diff(pg);moved+=len(d[0]);seen+=d[2]
        check('처치표 만들기: 색만 바뀌고 자리·크기 그대로', not d[0] and len(d[1])>20, [d[0][:3],len(d[1]),d[2]])
        # 팝업
        await pg.evaluate("()=>document.querySelector('tr.shadd [data-k=drug].shp').click()");await pg.wait_for_timeout(400)
        sh=await pg.evaluate("cs('#dpM .sheet',['backgroundColor'])");dc=await pg.evaluate("cs('#dpM .dpc',['backgroundColor'])")
        check('약 고르기 팝업: 회색 바탕 + 흰 카드', sh==['rgb(242, 242, 247)'] and dc==['rgb(255, 255, 255)'], [sh,dc])
        await pg.locator('#dpM .dpc').first.click();await pg.wait_for_timeout(400)
        br=await pg.evaluate("[getComputedStyle(document.documentElement).getPropertyValue('--brand').trim(),getComputedStyle(document.documentElement).getPropertyValue('--brand-s').trim()]")
        don=await pg.evaluate("cs('#dpM .dpc.on',['borderTopColor','backgroundColor'])")
        check('고른 약 카드는 또렷한 청록 테두리 그대로(상태 색이 이김)', don and cr(don[0],br[0].replace('#0b7a75','rgb(11,122,117)'))==1.0 and don[1]!='rgb(255, 255, 255)', [don,br])
        dpd=await pg.evaluate("cs('#dpM .dpd',['backgroundColor','borderTopWidth'])");w0=await pg.evaluate(OFF,'#dpM .dpd')
        check('용량 카드: 흰 바탕 · 테두리 두께 그대로', dpd and dpd[0]=='rgb(255, 255, 255)' and dpd[1]==w0, [dpd,w0])
        d=await diff(pg);moved+=len(d[0]);seen+=d[2]
        check('약 고르기 팝업: 자리·크기 그대로', not d[0], [d[0][:3],d[2]])
        await pg.evaluate(CLOSE);await pg.evaluate("()=>document.querySelector('tr.shadd [data-k=obs].shp').click()");await pg.wait_for_timeout(400)
        await pg.locator('#obM .shchip:not(.obv4)').first.click();await pg.wait_for_timeout(300)
        con=await pg.evaluate("cs('#obM .shchip.on',['borderTopColor','backgroundColor'])");cof=await pg.evaluate("cs('#obM .shchip:not(.on):not(.obv4)',['borderTopColor','backgroundColor'])")
        check('관찰·처치: 고른 것은 청록 테두리 그대로 · 안 고른 것은 흰 바탕', con and cof and con[0]=='rgb(11, 122, 117)' and cof[1]=='rgb(255, 255, 255)' and con[1]!=cof[1], [con,cof])
        d=await diff(pg);moved+=len(d[0]);seen+=d[2]
        check('관찰·처치 팝업: 자리·크기 그대로', not d[0], [d[0][:3],d[2]])
        check('밝은 화면 합계: 자리·크기 달라진 요소 0', moved==0 and seen>3000, [moved,seen])
        await ctx.close()
        # ── 야간 모드: 파스텔 규칙이 있어도 없어도 똑같아야 해요 ──
        ctx,pg=await page(b,errs,'dark')
        check('야간 모드로 열림', await pg.evaluate("document.documentElement.dataset.theme")=='dark')
        await pg.evaluate("qls('txgrid','1');scrOpen('tx')");await pg.wait_for_timeout(900)
        await pg.locator('.txg td.txc2.r').first.click();await pg.wait_for_timeout(500)
        d=await diff(pg);check('야간 현황판: 색도 자리도 그대로', not d[0] and not d[1] and d[2]>300, [d[0][:3],d[1][:3],d[2]])
        await pg.evaluate(OPEN_PLAN);await pg.wait_for_timeout(600)
        d=await diff(pg);check('야간 처치표 만들기: 색도 자리도 그대로', not d[0] and not d[1] and d[2]>300, [d[0][:3],d[1][:3],d[2]])
        await pg.evaluate("()=>document.querySelector('tr.shadd [data-k=drug].shp').click()");await pg.wait_for_timeout(400)
        await pg.locator('#dpM .dpc').first.click();await pg.wait_for_timeout(400)
        d=await diff(pg);check('야간 약 고르기 팝업: 색도 자리도 그대로', not d[0] and not d[1] and d[2]>300, [d[0][:3],d[1][:3],d[2]])
        dk=await pg.evaluate("cs('#scr',['backgroundColor'])")
        check('야간 현황판 바탕은 어두움', dk and lum(rgb(dk[0]))<0.05, dk)
        await ctx.close()
        print('errors',errs);check('errors 없음', not errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED')
asyncio.run(main())
