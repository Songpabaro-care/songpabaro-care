# ⚙ 이 기기 용도(화면·소리·공용 기기·설치 파일 한 번에) + ⏰ 간호사 폰(할 처치 늦은 순서 · 두 번 눌러 완료 · 숫자판) (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/nurse_t.py [--shots]
# 실행 시각에 따라 '오늘' 칸이 달라져 실패하지 않게, 항상 낮 12시대인 시간대에서 돌려요 (브라우저도 같은 TZ를 이어받음)
import os,time;os.environ['TZ']='Etc/GMT%+d'%(time.gmtime().tm_hour-12);time.tzset()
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
now=int(time.time()*1000);H=3600000
def T(i,n,due,every,h=None):
    d={"id":"t%d"%i,"name":n,"due":now+int(due*60000),"every":every,"c":now-10*H}
    if h: d["h"]=h
    return d
DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"처치실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
 "h1":{"id":"h1","name":"초코","chartNo":"20231187","species":"dog","breed":"토이푸들","bw":"3.42","category":"입원","logs":[],"tasks":[
   T(1,"세파졸린 22 mg/kg IV",-20,12),T(2,"HR 측정",-20,2,[{"due":now-2*H-20*60000,"t":now-2*H-15*60000,"by":"김간호사","v":{"hr":118,"rr":28}}]),
   T(4,"경구약 PO · 메트로니다졸 (BID)",70,12)]},
 "h2":{"id":"h2","name":"나비","chartNo":"20240312","species":"cat","breed":"코숏","bw":"4.75","category":"입원","logs":[],"tasks":[
   T(5,"부프레노르핀 0.02 mg/kg IV",130,8),T(11,"마로피턴트 1 mg/kg SC",130,24),T(12,"파모티딘 0.5 mg/kg IV",130,12),T(13,"암피실린 22 mg/kg IV",130,8),T(6,"배뇨 관찰",-5,2)]},
 "h3":{"id":"h3","name":"까미","chartNo":"1001","species":"dog","breed":"말티즈","bw":"5.53","category":"입원","logs":[],"tasks":[
   T(8,"인슐린 1U SC",-95,12),T(14,"세파졸린 22 mg/kg IV",-95,12),T(15,"메트로니다졸 15 mg/kg IV",-95,12),T(9,"혈당 측정",-95,4)]},
 "h4":{"id":"h4","name":"두부","chartNo":"20210933","species":"dog","breed":"비숑","bw":"6.1","category":"호텔","logs":[],"tasks":[T(10,"아포퀠 PO",200,24)]}}}}})
ok=True
def check(n,c,info=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
SHOTS='--shots' in sys.argv
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':390,'height':844},has_touch=True,device_scale_factor=2 if SHOTS else 1)
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.tap('#qSetBtn');await pg.wait_for_timeout(500)
        grp=await pg.evaluate("[...document.querySelectorAll('#qsBody .usegrp')].map(e=>e.textContent)")
        check('용도는 장소별로 묶임', grp==['약','진료','입원·처치','검사','접수','그 밖에'], grp)   # '약' = 처방 전용 태블릿·노트북(12/27)
        check('예전 번호(①~⑧) 없음', await pg.evaluate("!/[①-⑧]/.test(document.querySelector('#qsBody').innerText)"))
        check('설치 용도 버튼 따로 없음', await pg.locator('#qsBody [data-act=pcrole]').count()==0)
        if SHOTS:
            h=await pg.evaluate("document.querySelector('#qs .sheet').scrollHeight")
            await pg.set_viewport_size({'width':390,'height':min(h+40,2400)});await pg.wait_for_timeout(300);await pg.screenshot(path='/tmp/use_1.png');await pg.set_viewport_size({'width':390,'height':844})
        # 처치 현황판 모니터 → 공용 기기 켬 · 화면 tx
        await pg.evaluate("document.querySelector('#qsBody [data-act=quse][data-v=tx]').click()");await pg.wait_for_timeout(600)
        st=await pg.evaluate("[localStorage.getItem('sb_q_screen')||'',qScreen(),isShared(),useCur()]")
        check('처치 현황판 모니터: 화면·공용 기기', st[1]=='tx' and st[2] is True and st[3]=='tx', st)
        # 서버 PC → 오더 소리 켬 · 설치 파일에 보관소
        await pg.evaluate("document.querySelector('#qsBody [data-act=quse][data-v=srv]').click()");await pg.wait_for_timeout(600)
        r=await pg.evaluate("[qScreen(),qSnd('ord'),[...document.querySelectorAll('#qsBody .inst a')].map(a=>a.getAttribute('href')),document.querySelector('#qsBody .usesum')&&document.querySelector('#qsBody .usesum').innerText]")
        check('서버 PC: 검사실 화면·오더 소리·서버 설치 파일', r[0]=='lab' and r[1] and any('lab-setup' in h for h in r[2]) and any('lis.zip' in h for h in r[2]), r)
        # 간호사 폰
        await pg.evaluate("document.querySelector('#qsBody [data-act=quse][data-v=nurse]').click()");await pg.wait_for_timeout(600)
        check('간호사 폰: 화면 nurse', await pg.evaluate("qScreen()")=='nurse')
        check('간호사 폰은 개인 기기 (공용 기기 끔)', await pg.evaluate("isShared()")==False)
        await pg.evaluate("document.getElementById('qs').classList.remove('open')");await pg.wait_for_timeout(400)
        check('할 처치 화면이 열림', await pg.evaluate("Q.view==='nurse'&&!!document.querySelector('#scr .nsw')"))
        if SHOTS: await pg.screenshot(path='/tmp/nurse_1.png')
        names=await pg.evaluate("[...document.querySelectorAll('#scr .nsr')].map(r=>r.querySelector('.nsp b').textContent.trim()+'|'+r.querySelector('.txr').innerText.split('\\n').join(' '))")
        check('늦은 처치가 맨 위', len(names)>0 and '까미' in names[0], names[:3])
        k=await pg.evaluate("document.querySelector('#scr .nsr').querySelectorAll('.txr').length")
        check('같은 아이의 늦은 처치는 한 카드에', k==4, k)
        top=await pg.evaluate("[...document.querySelectorAll('#scr .nsn b')].map(e=>e.textContent)")
        check('요약: 늦음·곧·완료 숫자', len(top)==3 and int(top[0])>=3, top)
        check('호텔 아포퀠(오늘 남은)도 목록에', await pg.evaluate("document.querySelector('#scr .nsw').innerText.includes('아포퀠')"))
        n0=len(names)
        r=pg.locator('#scr .nsr .txr[data-t=t8]')
        await r.tap();await pg.wait_for_timeout(300)
        check('한 번 누르면 "한 번 더"', '한 번 더' in await r.inner_text())
        await r.tap();await pg.wait_for_timeout(800)
        t8=[t for t in get('/rooms/songpa-baro-care/care_patients/h3')['tasks'] if t['id']=='t8'][0]
        check('두 번 누르면 완료 기록', bool(t8.get('h')), t8.get('h'))
        check('완료한 줄은 늦음에서 빠짐', await pg.locator('#scr .nsr.late .txr[data-t=t8]').count()==0)
        check('인슐린 완료 → 👥 두 번째 확인자 카드', await pg.evaluate("document.getElementById('dckM').classList.contains('open')"))
        await pg.locator('#dckM [data-act=dcklater]').tap();await pg.wait_for_timeout(300)
        # 측정: 숫자판
        await pg.locator('#scr .nsr .txr[data-t=t9]').tap();await pg.wait_for_timeout(700)
        for k in '135': await pg.keyboard.press(k)
        btn=pg.locator('button:has-text("기록하고 완료")').first
        if SHOTS: await pg.screenshot(path='/tmp/nurse_2.png')
        await btn.click();await pg.wait_for_timeout(800)
        t9=[t for t in get('/rooms/songpa-baro-care/care_patients/h3')['tasks'] if t['id']=='t9'][0]
        check('혈당 숫자판으로 기록', bool(t9.get('h')) and any((h.get('v') or {}).get('bg') in (135,'135') for h in t9['h']), t9.get('h'))
        # 이름 누르면 처치표
        await pg.locator('#scr .nsr .nsp').first.tap();await pg.wait_for_timeout(700)
        check('이름 누르면 그 아이 처치표', await pg.evaluate("document.getElementById('tk').classList.contains('open')"))
        await pg.evaluate("document.getElementById('tk').classList.remove('open')")
        # 케어 노트 보기 → 돌아가기 버튼
        await pg.evaluate("document.querySelector('#scr [data-act=scrhide]').click()");await pg.wait_for_timeout(500)
        bk=await pg.evaluate("[getComputedStyle(document.getElementById('scrBack')).display,document.getElementById('scrBack').innerText]")
        check('케어 노트에서 "할 처치로" 돌아가기', bk[0]!='none' and '할 처치로' in bk[1], bk)
        await pg.tap('#scrBack');await pg.wait_for_timeout(500)
        check('다시 할 처치 화면', await pg.evaluate("Q.view==='nurse'"))
        if SHOTS:
            await pg.evaluate("document.querySelector('#scr').scrollTop=0");await pg.screenshot(path='/tmp/nurse_3.png',full_page=False)
        # 다시 읽어도 간호사 폰으로 시작
        await pg.reload(wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        check('새로 열어도 할 처치 화면', await pg.evaluate("Q.view==='nurse'"))
        print('errors',errs);check('errors 없음', not errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED')
asyncio.run(main())
