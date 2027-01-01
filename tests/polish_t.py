# 12/10 편의성 다듬기 (가짜 Firebase)
#  · 글자 인식(tesseract.js)은 첫 화면에서 안 받고, 사진 읽기를 누를 때 한 번만 받음
#  · 시각이 지났지만 빨강 전(유예 시간)인 처치는 "곧" 대신 주황 "N분 지남" (타일·카드·처치 세트) · 간호사 폰 묶음 이름은 "지금 할 처치"
#  · 손가락으로 쓰는 태블릿은 떠 있는 채팅창을 처음엔 접어 둠 · PC는 그대로 펼침
#  · 폰 검진 칸 머리줄: 제목이 쪼개지지 않고 한 줄 · 버튼은 아래 한 줄
#  · 좁은 폰 2칸 목록: 병명이 잘리지 않음 · 마취 시작에 카드 체중 미리 넣기(잰 시각 표시) · 처치 세트 안내는 첫 세트에만
#  · 🎤 메모 음성은 휴대폰에서만 · 아이패드·아이폰은 입력 칸 눌러도 확대 안 됨 · 어두운 화면 🧪 오더 버튼도 어둡게
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/polish_t.py [--shots]
import json,re,asyncio,time,sys,os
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
TESS=[]
async def handle(route):
    r=route.request;u=r.url
    if 'cdn.jsdelivr.net' in u and 'tesseract' in u:
        TESS.append(u);return await route.fulfill(status=200,headers={'Content-Type':'application/javascript'},body='window.Tesseract={recognize:async()=>({data:{text:""}}),createWorker:async()=>({})};')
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
def T(i,n,due,every):
    return {"id":"t%d"%i,"name":n,"due":now+int(due*60000),"every":every,"c":now-10*H}
DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},"rooms":{"songpa-baro-care":{
 "care_patients":{
  "h1":{"id":"h1","name":"초코","chartNo":"20231187","species":"dog","breed":"토이푸들","bw":"3.42","category":"입원","dx":"급성 췌장염 의심 · 수액 처치 중","logs":[{"id":"l1","time":"09:00","text":"구토 1회"}],"tasks":[
    T(1,"세파졸린 22 mg/kg IV",-20,12),T(3,"메트로니다졸 15 mg/kg IV",20,12)]},
  "h2":{"id":"h2","name":"레오나르도","chartNo":"20230777","species":"cat","breed":"브리티시 숏헤어","bw":"6.85","category":"입원","dx":"FLUTD · 요도 카테터 유지","logs":[],"tasks":[
    T(5,"암로디핀 0.625 mg PO",-40,24),T(6,"아포퀠 PO",200,24)]}},
 "checkup_patients":{"c1":{"id":"c1","name":"보리","chartNo":"0012345","species":"dog","sex":"M","neu":True,"birth":"2014-03-01","pe":{"wt":"5"},"soap":{"s":"","o":"","a":"","p":""}}},
 "orders":{"-o1":{"t":now-30*60000,"by":"원장님 폰","uid":"UIDtest99ZZ","pname":"초코","pid":"h1","chart":"20231187","tests":["CBC"],"memo":"","urgent":False,"parts":{"lab":{"s":"new"}}}}}}})
ok=True
def check(n,c,info=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
SHOTS='--shots' in sys.argv
AND='Mozilla/5.0 (Linux; Android 14; SM-S921N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36'
IPAD='Mozilla/5.0 (iPad; CPU OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'
CHROME='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None
async def page(b,errs,w,h,touch=False,ua=None,dark=False):
    kw={'viewport':{'width':w,'height':h},'has_touch':touch,'is_mobile':touch}
    if ua: kw['user_agent']=ua
    ctx=await b.new_context(**kw)
    await ctx.add_init_script("try{if(!sessionStorage.getItem('_i')){sessionStorage.setItem('_i','1');localStorage.setItem('sb_guide_care','1');"+("localStorage.setItem('themeMode','dark');" if dark else "")+"}}catch(e){}")
    pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.route(re.compile(r'^https://'),handle)
    await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
    return ctx,pg
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**({'executable_path':CHROME} if CHROME else {}));errs=[]
        # ── 폰 (안드로이드) ──
        ctx,pg=await page(b,errs,390,844,touch=True,ua=AND)
        check('첫 화면에 글자 인식 프로그램을 안 받음', not TESS and await pg.evaluate("!window.Tesseract&&!document.querySelector('script[src*=tesseract]')&&typeof tessLoad==='function'"), TESS)
        r=await pg.evaluate("Promise.all([tessLoad(),tessLoad()]).then(()=>!!window.Tesseract)")
        check('사진 읽기를 누르면 한 번만 받음', r and len(TESS)==1, TESS)
        await pg.evaluate("setRoom('care')");await pg.wait_for_timeout(500)
        tl=await pg.evaluate("Object.fromEntries([...document.querySelectorAll('.tile')].map(t=>[t.dataset.id,(t.querySelector('.t2nx')||{}).innerText||'']))")
        check('타일: 지난 처치는 "N분 지남" (다음 X)', '20분 지남' in tl.get('h1','') and '다음' not in tl.get('h1','') and '40분 지남' in tl.get('h2',''), tl)
        dx=await pg.evaluate("[...document.querySelectorAll('.t2dx')].map(e=>[e.innerText,e.scrollWidth<=e.clientWidth+1,getComputedStyle(e).whiteSpace])")
        check('폰 2칸 목록: 병명이 안 잘림', len(dx)==2 and all(x[1] and x[2]=='normal' for x in dx), dx)
        if SHOTS: await pg.screenshot(path='/tmp/polish_home.png')
        await pg.evaluate("S.sel.care='h1';render();scrollTo(0,0)");await pg.wait_for_timeout(500)
        du=await pg.evaluate("[...document.querySelectorAll('.trow .tdue')].map(e=>e.innerText)")
        check('카드: 지난 처치 "N분 지남" · 앞으로 30분 안 처치는 "곧"', any('20분 지남' in x for x in du) and any(x.startswith('곧') for x in du) and not any('곧' in x and '지남' in x for x in du), du)
        check('휴대폰: 🎤는 음성인식이 되는 브라우저에서만 보임', await pg.evaluate("(getComputedStyle(document.querySelector('[data-act=voice]')).display!=='none')===!!(window.SpeechRecognition||window.webkitSpeechRecognition)"))
        check('기록 지우기 버튼은 회색', await pg.evaluate("(()=>{const b=document.querySelector('.log-del');return !!b&&getComputedStyle(b).color!==getComputedStyle(document.documentElement).getPropertyValue('--bad')&&getComputedStyle(b).backgroundColor==='rgba(0, 0, 0, 0)'})()"))
        hb=await pg.evaluate("Math.round(document.querySelector('.hb').getBoundingClientRect().height)")
        check('손가락 기기: 카드 버튼 36px', hb>=36, hb)
        # 폰 카드를 내려 본 채로 화면이 다시 그려져도(다른 기기 저장 등) "← 목록으로" 줄이 머리 바로 밑에 붙어 있음
        await pg.set_viewport_size({'width':390,'height':520});await pg.wait_for_timeout(300)
        for _ in range(4):
            await pg.mouse.wheel(0,300);await pg.wait_for_timeout(600)
        await pg.evaluate("render()");await pg.wait_for_timeout(400)
        g=await pg.evaluate("(()=>{const h=document.querySelector('header').getBoundingClientRect(),b=document.querySelector('.backbar').getBoundingClientRect();return [document.body.classList.contains('hdmin'),Math.round(b.top-h.bottom),Math.round(scrollY)]})()")
        check('폰 카드: 내려 본 채로 새로 그려도 "← 목록으로" 줄이 머리 밑에 붙음', g[0] and abs(g[1])<=2, g)
        await pg.evaluate("scrollTo(0,0)");await pg.set_viewport_size({'width':390,'height':844});await pg.wait_for_timeout(500)
        # 마취 시작: 카드 체중을 미리 넣고 언제 잰 체중인지 보여 줌 · 다른 환축을 열면 앞 환축 체중이 남지 않음
        await pg.evaluate("document.querySelector('[data-act=anopen][data-id=h1]').click()");await pg.wait_for_timeout(500)
        r=await pg.evaluate("[$('#anBw').value,(document.querySelector('#an .anbwh')||{}).className||'',(document.querySelector('#an .anbwh')||{}).innerText||'',!!document.querySelector('[data-an=bwcard]')]")
        check('마취 시작: 카드 체중 3.42kg이 미리 들어감 · 잰 시각 모르면 주황 "오늘 다시 쟀으면 고쳐 주세요"', r[0]=='3.42' and 'old' in r[1] and '고쳐 주세요' in r[2] and not r[3], r)
        await pg.evaluate("S.anBw='';anRender()");await pg.wait_for_timeout(200)
        bt=await pg.evaluate("(document.querySelector('[data-an=bwcard]')||{}).innerText||''")
        check('체중 칸을 비우면 "카드 체중 3.42kg 넣기" 버튼', '3.42kg' in bt, bt)
        await pg.click('[data-an=bwcard]');await pg.wait_for_timeout(300)
        check('누르면 체중 칸에 들어가고 버튼은 사라짐', await pg.evaluate("$('#anBw').value==='3.42'&&!document.querySelector('[data-an=bwcard]')"))
        await pg.fill('#anBw','9.9');await pg.evaluate("document.querySelector('#an [data-an=close]').click()");await pg.wait_for_timeout(200)
        await pg.evaluate("find('care','h2').bwAt=Date.now();document.querySelector('[data-act=anopen][data-id=h2]')?document.querySelector('[data-act=anopen][data-id=h2]').click():anOpen('h2')");await pg.wait_for_timeout(500)
        r=await pg.evaluate("[$('#anBw').value,(document.querySelector('#an .anbwh')||{}).className||'',(document.querySelector('#an .anbwh')||{}).innerText||'']")
        check('다른 환축을 열면 앞 환축 체중(9.9)이 안 남고 그 환축 체중 · 오늘 잰 체중은 "오늘 HH:MM에 잰"', r[0]=='6.85' and 'old' not in r[1] and '오늘' in r[2] and '잰 카드 체중' in r[2], r)
        await pg.evaluate("document.querySelectorAll('.mask.open').forEach(m=>m.classList.remove('open'))")
        # 처치 세트 (약물 및 처치)
        await pg.evaluate("document.querySelector('[data-act=tkopen][data-id=h1]').click();S.tkTab='do';S.tkSub='rx';tkRender()");await pg.wait_for_timeout(600)
        st=await pg.evaluate("[document.querySelectorAll('#tk .tset').length,[...document.querySelectorAll('#tk .tset')].filter(s=>s.innerText.includes('누를 때마다')).length,document.querySelectorAll('#tk .tset .tsnone').length,(document.querySelector('#tk .tset')||{}).innerText||'']")
        check('처치 세트 2개 · 안내는 첫 세트에만 · 작은 "전부 안 함"', st[0]==2 and st[1]==1 and st[2]==2, st[:3])
        check('지난 세트 머리에 "20분 지남"', '20분 지남' in st[3], st[3][:60])
        if SHOTS: await pg.screenshot(path='/tmp/polish_tk.png')
        await pg.evaluate("document.getElementById('tk').classList.remove('open')")
        # 간호사 폰: 시각이 지난(유예) 처치와 곧 할 처치를 "지금 할 처치"로 묶음
        await pg.evaluate("scrOpen('nurse')");await pg.wait_for_timeout(600)
        r=await pg.evaluate("[[...document.querySelectorAll('#scr .nsh')].map(e=>e.innerText.replace(/\\s+/g,' ').trim()),[...document.querySelectorAll('#scr .nsn')].map(e=>e.innerText.replace(/\\s+/g,' ').trim())]")
        check('간호사 폰: "지금 할 처치" 묶음 · 요약 "지금" ("곧 할 처치 · 30분 안" 아님)', any(h.startswith('지금 할 처치') for h in r[0]) and not any('곧 할 처치' in h for h in r[0]) and any('지금' in x for x in r[1]), r)
        await pg.evaluate("scrClose()");await pg.wait_for_timeout(300)
        # 폰 검진 칸 머리줄
        for w in (360,390):
            await pg.set_viewport_size({'width':w,'height':844})
            await pg.evaluate("setRoom('checkup');S.ckMode=false;S.sel.checkup='c1';S.oCat='PE';render();scrollTo(0,0)");await pg.wait_for_timeout(600)
            await pg.evaluate("(document.querySelector('[data-act=pqall]')||{click(){}}).click()");await pg.wait_for_timeout(300)  # 빠른검진 파트 고르기 화면(#69) 건너뛰기
            hd=await pg.evaluate("(()=>{const t=[...document.querySelectorAll('.otitle')].find(e=>/^▾ PE/.test(e.textContent.trim()));if(!t)return null;const a=t.getBoundingClientRect(),r=t.parentElement.getBoundingClientRect();return [Math.round(a.width),Math.round(a.height),Math.round(r.height)]})()")
            check(f'{w}px 검진 머리줄: 제목 한 줄 · 머리 높이 70px 미만', hd and hd[0]>100 and hd[1]<24 and hd[2]<70, hd)
        if SHOTS: await pg.screenshot(path='/tmp/polish_pe.png')
        await ctx.close()
        # ── 어두운 화면 ──
        ctx,pg=await page(b,errs,390,844,touch=True,ua=AND,dark=True)
        await pg.evaluate("S.sel.care='h1';render();scrollTo(0,0)");await pg.wait_for_timeout(500)
        bg=await pg.evaluate("(b=>[b.classList.contains('on'),getComputedStyle(b).backgroundColor])(document.querySelector('[data-act=qord][data-id=h1]'))")
        lum=sum(int(x) for x in re.findall(r'\d+',bg[1])[:3])/3
        check('어두운 화면: 오더 걸린 🧪 오더 버튼도 어두움', bg[0] and lum<90, bg)
        await ctx.close()
        # ── 아이패드 (손가락) ──
        ctx,pg=await page(b,errs,820,1180,touch=True,ua=IPAD)
        r=await pg.evaluate("[localStorage.getItem('fcmin'),document.getElementById('fchat').classList.contains('min'),getComputedStyle(document.getElementById('fchat')).display,document.querySelector('meta[name=viewport]').content]")
        check('아이패드: 떠 있는 채팅창은 처음에 접힘', r[0]=='1' and r[1] and r[2]!='none', r[:3])
        check('아이패드: 입력 칸 눌러도 확대 안 됨 (maximum-scale=1)', 'maximum-scale=1' in r[3], r[3])
        await pg.evaluate("S.sel.care='h1';render()");await pg.wait_for_timeout(400)
        check('아이패드: 🎤도 음성인식이 되는 브라우저에서만 보임', await pg.evaluate("(getComputedStyle(document.querySelector('[data-act=voice]')).display!=='none')===!!(window.SpeechRecognition||window.webkitSpeechRecognition)"))
        await pg.evaluate("document.getElementById('fcMin').click()");await pg.wait_for_timeout(300)
        check('한 번 펼치면 기억', await pg.evaluate("localStorage.getItem('fcmin')==='0'&&!document.getElementById('fchat').classList.contains('min')"))
        await ctx.close()
        # ── PC (마우스) ──
        ctx,pg=await page(b,errs,1366,900)
        r=await pg.evaluate("[localStorage.getItem('fcmin'),document.getElementById('fchat').classList.contains('min'),getComputedStyle(document.getElementById('fchat')).display,document.querySelector('meta[name=viewport]').content,Math.round(document.querySelector('.hb')?document.querySelector('.hb').getBoundingClientRect().height:0)]")
        check('PC: 채팅창은 지금처럼 펼침', r[0] is None and not r[1] and r[2]=='flex', r[:3])
        check('PC: 확대 설정 그대로', 'maximum-scale' not in r[3], r[3])
        await pg.evaluate("S.sel.care='h1';render()");await pg.wait_for_timeout(400)
        hb=await pg.evaluate("Math.round(document.querySelector('.hb').getBoundingClientRect().height)")
        check('PC: 카드 버튼 크기 그대로 (30px)', hb==30, hb)
        await ctx.close()
        check('화면 오류 없음', not errs, errs[:3])
        await b.close()
    print('ALL PASS' if ok else 'SOME FAILED')
asyncio.run(main())
