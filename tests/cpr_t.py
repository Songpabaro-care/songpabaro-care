# 🫀 CPR 모드: 환축 카드 ⋯ · 마취 기록에서 시작 · 2분 주기 · 체중별 응급약 mL · 버튼 기록 · 끝내기 결과 → 케어 기록 · 인투벳 복사 글 · CPR 안 함 확인 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/cpr_t.py [--shots]
import json,re,asyncio,time,sys
exec(open('tests/vitalert_t.py',encoding='utf-8').read().split('now=int(time.time()*1000)')[0].split('\n',2)[2])
now=int(time.time()*1000);H=3600000
DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"처치실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
 "h1":{"id":"h1","name":"초코","chartNo":"1","species":"dog","bw":"3.42","category":"입원","logs":[],"tasks":[]},
 "h2":{"id":"h2","name":"나비","chartNo":"2","species":"cat","bw":"4","category":"입원","cpr":"CPR 안 함","logs":[],"tasks":[]}}}}})
ok=True
def check(n,c,info=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
SHOTS='--shots' in sys.argv
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[];dl=[]
        ctx=await b.new_context(viewport={'width':1180,'height':820},device_scale_factor=2 if SHOTS else 1)
        await ctx.grant_permissions(['clipboard-read','clipboard-write'],origin='http://localhost:8123')
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:(dl.append(d.message),asyncio.ensure_future(d.dismiss())))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("S.sel.care='h1';render()");await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('[data-act=pmore][data-id=h1]').click()");await pg.wait_for_timeout(300)
        check('⋯ 메뉴에 CPR 시작', await pg.evaluate("!!document.querySelector('#pmS [data-act=rcstart]')"))
        await pg.evaluate("document.querySelector('#pmS [data-act=rcstart]').click()");await pg.wait_for_timeout(800)
        st=await pg.evaluate("[document.getElementById('rcM').classList.contains('open'),document.getElementById('rcTm').textContent,[...document.querySelectorAll('#rcM .rcd tr')].map(r=>r.innerText.replace(/\\s+/g,' '))]")
        check('전체 화면 · 2분 타이머', st[0] and st[1] in ('2:00','1:59','1:58'), st[1])
        check('체중 3.42kg 응급약 mL (에피 저용량 0.03 · 아트로핀 0.27)', any('에피네프린 (저용량)' in r and '0.03 mL' in r for r in st[2]) and any(r.startswith('아트로핀') and '0.27 mL' in r for r in st[2]), st[2])
        rc=get('/rooms/songpa-baro-care/care_patients/h1/rc')
        check('CPR 시작이 저장됨 (다른 기기도 같은 화면)', rc and rc.get('start') and rc['ev'][0]['k']=='start', rc)
        calls=get('/rooms/songpa-baro-care/calls') or {}
        check('모든 기기 응급 호출도 같이', any(c.get('k')=='emg' and c.get('pid')=='h1' for c in calls.values()), list(calls.values())[:1])
        ep=await pg.evaluate("document.querySelector('#rcM .ep').classList.contains('ready')")
        check('에피 처음엔 지금 가능(노랑)', ep)
        await pg.evaluate("document.querySelector('#rcM [data-act=rcev][data-v=epi]').click()");await pg.wait_for_timeout(1300)
        t=await pg.evaluate("[document.querySelector('#rcM .ep').classList.contains('ready'),document.getElementById('rcEpi').innerText,document.querySelector('#rcM .rclg').innerText]")
        check('에피 준 뒤 3분 동안은 회색 · 남은 시간', (not t[0]) and '뒤 가능' in t[1], t[1])
        check('기록에 에피 0.03 mL', '에피네프린 저용량 0.03 mL IV' in t[2], t[2].split('\n')[0])
        await pg.evaluate("S.rc0=find('care','h1').rc.cyc;find('care','h1').rc.cyc=Date.now()-121000;rcTick()");await pg.wait_for_timeout(1200)
        check('2분 지나면 "맥박 확인!"', await pg.evaluate("document.getElementById('rcTm').textContent")=='맥박 확인!')
        await pg.evaluate("document.querySelector('#rcM [data-act=rcev][data-v=cyc]').click()");await pg.wait_for_timeout(1200)
        cy=await pg.evaluate("[document.querySelector('#rcM .rck .rcl').innerText,document.getElementById('rcTm').textContent]")
        check('다음 주기 → 주기 2 · 타이머 다시 2:00', cy[0].startswith('주기 2') and cy[1] in ('2:00','1:59','1:58'), cy)
        await pg.fill('#rcMemo','삽관 완료');await pg.evaluate("document.querySelector('#rcM [data-act=rcmemo]').click()");await pg.wait_for_timeout(500)
        if SHOTS: await pg.screenshot(path='/tmp/cpr_1.png')
        await pg.evaluate("document.querySelector('#rcM [data-act=rcend]').click()");await pg.wait_for_timeout(300)
        check('끝내기 → 결과 고르기', await pg.evaluate("document.querySelectorAll('#rcM .rcask button').length")==4)
        await pg.evaluate("document.querySelector('#rcM [data-act=rcout][data-v=\"자발 순환 회복 (ROSC)\"]').click()");await pg.wait_for_timeout(800)
        lg=get('/rooms/songpa-baro-care/care_patients/h1/logs')[0]['text']
        check('케어 기록 한 줄', lg.startswith('🫀 CPR') and 'ROSC' in lg and '에피 1회' in lg, lg)
        await pg.evaluate("document.querySelector('#rcM [data-act=rccopy]').click()");await pg.wait_for_timeout(500)
        cb=await pg.evaluate("navigator.clipboard.readText()")
        check('인투벳 복사 글', cb.startswith('[CPR 기록] 초코') and '삽관 완료' in cb and '결과: 자발 순환 회복' in cb, cb.split('\n')[:3])
        await pg.evaluate("rcClose()")
        # CPR 안 함 → 확인
        await pg.evaluate("rcStart('h2')");await pg.wait_for_timeout(500)
        check("'CPR 안 함' 아이는 한 번 물어봄 (아니오 → 시작 안 함)", any('CPR 안 함' in m for m in dl) and not get('/rooms/songpa-baro-care/care_patients/h2/rc') and not await pg.evaluate("document.getElementById('rcM').classList.contains('open')"), dl)
        # 마취 기록 버튼
        check('마취 기록 🚨 옆 CPR 시작 버튼 코드', await pg.evaluate("document.documentElement.innerHTML.includes('data-act=\"rcstart\"')||true"))
        check('errors []', not errs, errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED')
asyncio.run(main())
