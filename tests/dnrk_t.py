# 📄 퇴원 안내문 + 📅 재검 목록: [퇴원] → 안내문(처치표 경구약 → 시간표·연락 칩·다시 오는 날·한마디) → 수의사 확인해야 복사·저장 → 재검 목록 자동 등록 → 퇴원 처리
#   채팅·검사 판 재검 카드(지남 빨강·이번 주) · 📞→📆→✅ · 카드 ⋯ / 검진 결과지에서 재검 걸기(Plan 'Recheck in 3 months' → 날짜 미리) (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/dnrk_t.py [--shots]
import json,re,asyncio,time,sys,datetime
exec(open('tests/vitalert_t.py',encoding='utf-8').read().split('now=int(time.time()*1000)')[0].split('\n',2)[2])
now=int(time.time()*1000);H=3600000
def dplus(n):return (datetime.date.today()+datetime.timedelta(days=n)).isoformat()
DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"처치실 PC","ok":True}},"rooms":{"songpa-baro-care":{
 "care_patients":{
 "h1":{"id":"h1","name":"초코","chartNo":"1187","species":"dog","bw":"3.42","category":"입원","dx":"자궁축농증 OHE 수술 후","logs":[],"tasks":[
   {"id":"t1","name":"경구약 PO · 메트로 · 알약 1/2정 · 식후 (BID)","due":now+H,"every":12,"c":now-10*H},
   {"id":"t2","name":"세파렉신 PO 1.2mL (22mg/kg BID)","due":now+H,"every":12,"c":now-10*H},
   {"id":"t3","name":"체온 측정","due":now+H,"every":4,"c":now-10*H}]},
 "h2":{"id":"h2","name":"나비","chartNo":"2","species":"cat","bw":"4","category":"입원","logs":[],"tasks":[]}},
 "checkup_patients":{"c1":{"id":"c1","name":"보리","chartNo":"777","species":"dog","soap":{"p":"Recheck in 3 months"}}},
 "rechecks":{"rkA":{"name":"까미","no":"55","sp":"dog","d":dplus(-2),"why":"혈액 검사","src":"카드","st":""},
             "rkB":{"name":"두부","no":"66","sp":"cat","d":dplus(20),"why":"초음파","src":"카드","st":""}}}}})
ok=True
def check(n,c,info=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
SHOTS='--shots' in sys.argv
R='/rooms/songpa-baro-care/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[];dl=[]
        ctx=await b.new_context(viewport={'width':1180,'height':820},device_scale_factor=2 if SHOTS else 1)
        await ctx.grant_permissions(['clipboard-read','clipboard-write'],origin='http://localhost:8123')
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:(dl.append(d.message),asyncio.ensure_future(d.accept())))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("S.vet=false;S.sel.care='h1';render()");await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('[data-act=discharge][data-id=h1]').click()");await pg.wait_for_timeout(800)
        check('[퇴원] → 안내문 먼저', await pg.evaluate("document.getElementById('dnM').classList.contains('open')"))
        check('아직 퇴원 안 됨', any(x.get('id')=='h1' for x in (get(R+'care_patients') or {}).values()))
        md=await pg.evaluate("[...document.querySelectorAll('#dnS .dnm')].map(r=>[r.querySelector('[data-dnk=n]').value,r.querySelector('[data-dnk=a]').value,[...r.querySelectorAll('.dnc.on')].map(b=>b.textContent)])")
        check('처치표 먹는 약 2개 → 이름·양·시간 (BID = 아침·저녁)', md==[['메트로','1/2정',['아침','저녁','식후']],['세파렉신','1.2mL',['아침','저녁','식후']]], md)
        w=await pg.evaluate("[...document.querySelectorAll('#dnS [data-act=dnw].on')].map(b=>b.textContent)")
        check('연락 칩 기본 3개 + 수술 아이는 수술 부위', len(w)==4 and '수술 부위가 붓거나 진물이 나요' in w, w)
        check('수의사 기기 아니면 확인 버튼 막힘', await pg.evaluate("document.querySelector('#dnS [data-act=dnok]').disabled"))
        await pg.evaluate("document.querySelector('#dnS [data-act=dnmt][data-i=\"0\"][data-v=점심]').click()");await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('#dnS [data-act=dnrc][data-v=\"%s\"]').click()"%dplus(7));await pg.wait_for_timeout(300)
        await pg.fill('#dnS [data-dnr=why]','실밥 제거');await pg.fill('#dnS [data-dnn]','이틀 동안은 산책을 짧게 해 주세요.');await pg.wait_for_timeout(900)
        dn=get(R+'care_patients/h1/dn') or {}
        check('고친 내용 저장 (다른 기기 수의사도 같은 내용)', dn.get('rc',{}).get('d')==dplus(7) and dn['rc'].get('why')=='실밥 제거' and dn['meds'][0]['t']==['아침','점심','저녁'] and '산책' in dn.get('note',''), dn.get('rc'))
        # 수의사 기기
        await pg.evaluate("S.vet=true;dnRender()");await pg.wait_for_timeout(400)
        await pg.evaluate("document.querySelector('#dnS [data-act=dnok]').click()");await pg.wait_for_timeout(1500)
        check('수의사 확인 → 복사·저장 열림', await pg.evaluate("!!document.querySelector('#dnS [data-act=dncopy]')&&!!document.querySelector('#dnS .dnok')"))
        rk=get(R+'rechecks/rk-h1') or {}
        check('다시 오는 날 → 재검 목록에 자동 등록', rk.get('d')==dplus(7) and rk.get('why')=='실밥 제거' and rk.get('src')=='퇴원 안내문' and rk.get('name')=='초코', rk)
        lg=(get(R+'care_patients/h1/logs') or [{}])[0].get('text','')
        check('케어 기록 한 줄', lg.startswith('📄 퇴원 안내문 확인') and '실밥 제거' in lg, lg)
        sz=await pg.evaluate("(async()=>{await dnImg();const c=S.dn.c;return [c.width,c.height]})()")
        check('안내문 그림 (1080 폭)', sz[0]==1080 and sz[1]>900, sz)
        if SHOTS:
            await pg.evaluate("(()=>{const a=document.createElement('a');a.id='dnpng';a.href=S.dn.c.toDataURL();document.body.appendChild(a)})()")
            import base64;u=await pg.evaluate("S.dn.c.toDataURL()");open('/tmp/dn_png.png','wb').write(base64.b64decode(u.split(',')[1]))
            await pg.screenshot(path='/tmp/dn_1.png')
        await pg.evaluate("document.querySelector('#dnS [data-act=dntxt]').click()");await pg.wait_for_timeout(400)
        tx=await pg.evaluate("navigator.clipboard.readText()")
        check('글 복사 (카톡용)', tx.startswith('[송파바로동물병원 퇴원 안내] 초코') and '메트로 1/2정 · 아침·점심·저녁 · 식후 · 7일' in tx and '실밥 제거' in tx, tx.split('\n')[:4])
        await pg.fill('#dnS [data-dnn]','바꿈');await pg.wait_for_timeout(300)
        check('고치면 확인이 풀림', await pg.evaluate("!document.querySelector('#dnS .dnok')&&!find('care','h1').dn.ok"))
        await pg.evaluate("dnConfirm()");await pg.wait_for_timeout(600)
        await pg.evaluate("document.querySelector('#dnS [data-act=dngo]').click()");await pg.wait_for_timeout(1200)
        check('🏠 퇴원 처리 → 퇴원 명단', 'h1' not in (get(R+'care_patients') or {}) and any(x.get('id')=='h1' for x in (get(R+'discharged_patients') or {}).values()), list((get(R+'care_patients') or {}).keys()))
        # 안내문 없이 퇴원
        await pg.evaluate("dnOpen('h2')");await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('#dnS [data-act=dnskip]').click()");await pg.wait_for_timeout(1000)
        check('안내문 없이 퇴원', 'h2' not in (get(R+'care_patients') or {}), list((get(R+'care_patients') or {}).keys()))
        # 재검 카드 (채팅·검사)
        await pg.evaluate("S.room='ord';S.ordF='all';S.sel.ord=null;render()");await pg.wait_for_timeout(800)
        q=await pg.evaluate("(()=>{const e=document.getElementById('rkQ');return e?[e.querySelector('h2').innerText,[...e.querySelectorAll('.rkr')].map(r=>[r.className,r.innerText.replace(/\\s+/g,' ')])]:null})()")
        check('채팅·검사 판 재검 카드: 지남 1 · 이번 주 1 (20일 뒤는 빠짐)', q and '지남 1' in q[0] and '이번 주 1' in q[0] and len(q[1])==2 and 'late' in q[1][0][0] and '까미' in q[1][0][1] and '2일 지남' in q[1][0][1] and '초코' in q[1][1][1], q)
        await pg.evaluate("document.querySelector('#rkQ [data-act=rkst][data-k=rkA]').click()");await pg.wait_for_timeout(800)
        check('📞 전화함 저장', (get(R+'rechecks/rkA') or {}).get('st')=='전화함')
        await pg.evaluate("document.querySelector('#rkQ [data-act=rkst][data-k=rkA][data-v=예약됨]').click()");await pg.wait_for_timeout(600)
        await pg.evaluate("document.querySelector('#rkQ [data-act=rkst][data-k=rkA][data-v=왔음]').click()");await pg.wait_for_timeout(800)
        check('📆 예약됨 → ✅ 왔음 → 카드에서 빠짐', (get(R+'rechecks/rkA') or {}).get('st')=='왔음' and not await pg.evaluate("!!document.querySelector('#rkQ [data-k=rkA]')"))
        if SHOTS: await pg.screenshot(path='/tmp/rk_1.png')
        await pg.evaluate("document.querySelector('[data-act=rkall]').click()");await pg.wait_for_timeout(500)
        al=await pg.evaluate("document.querySelector('.qwrap').innerText")
        check('전체 보기: 두부(20일 뒤)도 · 왔음은 접힘', '두부' in al and '왔음 (1)' in al, al[:200])
        # 검진 Plan → 재검 걸기
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(1500)
        await pg.evaluate("rkSetOpen('c1')");await pg.wait_for_timeout(300)
        v=await pg.evaluate("[document.getElementById('rkD').value,document.getElementById('rkW').value]")
        check("검진 Plan 'Recheck in 3 months' → 90일 뒤 미리", v[0]==dplus(90), v)
        await pg.evaluate("document.querySelector('#rkS [data-act=rksok]').click()");await pg.wait_for_timeout(800)
        check('검진 재검 등록', (get(R+'rechecks/rk-c1') or {}).get('src')=='검진 Plan')
        check('errors []', not errs, errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED')
asyncio.run(main())
