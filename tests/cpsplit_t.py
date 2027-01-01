# 💉 수의 처치 / 🩺 간호 기록 나눠 복사 (PC 차트 복사 보드): 분류 · 전체는 두 구역 · 따로 복사해도 서로의 '새 기록'은 남음 · 바이탈 그림 카드 위치 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/cpsplit_t.py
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
td=time.strftime('%Y-%m-%d')
def L(i,tx,mn,**k):
    d={"id":"l%d%s"%(now-mn*60000,i),"time":time.strftime('%H:%M',time.localtime(now/1000-mn*60)),"d":td,"at":now-mn*60000,"text":tx};d.update(k);return d
def Hh(i,lid,mn,**k):
    d={"lid":lid,"t":now-mn*60000,"due":now-mn*60000,"by":"간호사"};d.update(k);return d
l1=L(1,"✓ 세파졸린 22 mg/kg IV · 처치: 김수의",50);l2=L(2,"✓ 경구약 PO · 메트로니다졸 · 처치: 박간호",45)
l3=L(3,"✓ 호흡수 측정 · 처치: 박간호",40);l4=L(4,"✓ 드레싱 · 처치: 김수의",35);l5=L(5,"✓ 💧 LR 수액 확인 · 처치: 박간호",30)
l6=L(6,"",25,category="식욕",detail="양호");l6.pop("text")
T=lambda i,n,l,**k:dict({"id":"t%d"%i,"name":n,"due":now+H,"every":12,"c":now-5*H,"h":[Hh(i,l["id"],0)]},**k)
t3=T(3,"호흡수 측정",l3);t3["h"][0]["v"]={"rr":28}
DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"진료실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
 "h1":{"id":"h1","name":"초코","chartNo":"20231187","species":"dog","breed":"토이푸들","bw":"3.42","category":"입원","dx":"췌장염","logs":[l6,l5,l4,l3,l2,l1],"tasks":[
   T(1,"세파졸린 22 mg/kg IV",l1),T(2,"경구약 PO · 메트로니다졸 (BID)",l2),t3,T(4,"드레싱",l4),T(5,"💧 LR 수액 확인",l5)]}}}}})
ok=True
def check(n,c,info=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1400,'height':1000})
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("window.__cp=[];navigator.clipboard.writeText=t=>{window.__cp.push(t);return Promise.resolve()};1")
        await pg.evaluate("pcOpen();S.pcSel='h1';pcRender()");await pg.wait_for_timeout(600)
        K=await pg.evaluate("(()=>{const p=find('care','h1'),M=logKindMap(p);return p.logs.map(l=>logKind(l,M)).join(',')})()")
        check('분류: 주사·드레싱=수의 / 경구약·바이탈·수액·식욕=간호',K=="nurse,nurse,vet,nurse,nurse,vet",K)
        C=await pg.evaluate("({a:careRows(find('care','h1'),'new','all').length,v:careRows(find('care','h1'),'new','vet').length,n:careRows(find('care','h1'),'new','nurse').length})")
        check('건수: 전체6 = 수의2 + 간호4',C=={'a':6,'v':2,'n':4},C)
        btn=await pg.evaluate("[...document.querySelectorAll('[data-act=pcsc]')].map(b=>b.textContent.replace(/\\s+/g,' ')).join(' | ')")
        check('범위 버튼 3개(전체·수의·간호)와 건수가 보임',btn.count('|')==2 and '6건' in btn and '2건' in btn and '4건' in btn,btn)
        # 전체 복사: 두 구역
        await pg.evaluate("document.querySelector('[data-act=pccopy]').click()");await pg.wait_for_timeout(500)
        t=await pg.evaluate("window.__cp.pop()")
        check('전체 복사: 두 구역 제목',t and '■ 수의 처치' in t and '■ 간호 기록' in t,t[:60] if t else t)
        iv=t.index('■ 수의 처치');ni=t.index('■ 간호 기록')
        check('수의 구역에 주사·드레싱, 간호 구역에 경구약·호흡수(표)·수액 확인·식욕',('세파졸린' in t[iv:ni] and '드레싱' in t[iv:ni] and '메트로니다졸' in t[ni:] and '시각 \tRR \t측정' in t[ni:] and ' \t28 \t' in t[ni:] and 'LR' in t[ni:] and '식욕' in t[ni:]) and '메트로니다졸' not in t[iv:ni])
        P=await pg.evaluate("(()=>{const p=find('care','h1');return [!!p.cpAt,!!p.cpV,!!p.cpN]})()")
        check('전체 복사는 cpAt만 기록',P==[True,False,False],P)
        # 새 기록 초기화 후 수의만 복사
        await pg.evaluate("(()=>{const p=find('care','h1');delete p.cpAt;delete p.cpV;delete p.cpN;S.pcDone=null;S.pcSc='vet';pcRender()})()");await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('[data-act=pccopy]').click()");await pg.wait_for_timeout(500)
        t=await pg.evaluate("window.__cp.pop()")
        check('수의만 복사: 제목·내용',t and '수의 처치' in t.split('\n')[0] and '세파졸린' in t and '드레싱' in t and '메트로니다졸' not in t and '호흡수' not in t and '\t' not in t,t.split('\n')[0] if t else t)
        C=await pg.evaluate("({a:careRows(find('care','h1'),'new','all').length,v:careRows(find('care','h1'),'new','vet').length,n:careRows(find('care','h1'),'new','nurse').length,u:disUncopied(find('care','h1'))})")
        check('수의만 복사 뒤: 간호 새 기록 4건은 그대로 남음',C['v']==0 and C['n']==4 and C['a']==4,C)
        vc=await pg.evaluate("!!document.querySelector('.pcc.vimg')")
        # 간호 쪽 보기
        await pg.evaluate("S.pcDone=null;S.pcSc='nurse';pcRender()");await pg.wait_for_timeout(300)
        vc2=await pg.evaluate("!!document.querySelector('.pcc.vimg')")
        check('수의 범위에서는 바이탈 그림 카드 숨김, 간호 범위에서는 보임',(not vc) and vc2,(vc,vc2))
        await pg.evaluate("document.querySelector('[data-act=pccopy]').click()");await pg.wait_for_timeout(500)
        t=await pg.evaluate("window.__cp.pop()")
        check('간호만 복사: 제목·내용',t and '간호 기록' in t.split('\n')[0] and ' \t28 \t' in t and '식욕' in t and '세파졸린' not in t,t.split('\n')[0] if t else t)
        C=await pg.evaluate("({a:careRows(find('care','h1'),'new','all').length,u:disUncopied(find('care','h1'))})")
        check('둘 다 따로 복사하면 전체 새 기록 0건 · 퇴원 전 확인도 0건',C['a']==0 and C['u']==0,C)
        # 새 간호 기록이 생기면 간호 새 기록만 늘어남
        await pg.evaluate("(()=>{const p=find('care','h1');p.logs.unshift({id:'l'+(Date.now()+5)+'z',time:'23:59',d:todayStr(),text:'✓ 호흡수 측정 · 처치: 박간호'});p.tasks[2].h.push({lid:p.logs[0].id,t:Date.now(),due:Date.now(),by:'박간호',v:{rr:30}})})()")
        C=await pg.evaluate("({v:careRows(find('care','h1'),'new','vet').length,n:careRows(find('care','h1'),'new','nurse').length})")
        check('새 간호 기록만 새로 잡힘',C=={'v':0,'n':1},C)
        # 선택 기억
        await pg.evaluate("document.querySelector('[data-act=pcsc][data-v=vet]').click()");await pg.wait_for_timeout(200)
        await pg.evaluate("document.querySelector('[data-act=pcsc][data-v=nurse]').click()");await pg.wait_for_timeout(200)
        ls=await pg.evaluate("localStorage.getItem('pcsc')");check('고른 범위를 이 PC가 기억',ls=='nurse',ls)
        check('페이지 오류 없음',not errs,errs)
        await b.close()
asyncio.run(main())
print("ALL OK" if ok else "SOME FAILED")
