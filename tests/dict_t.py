# 🎤 받아쓰기(처치 메모·검진 소견 칸): 가짜 음성인식으로 — 누를 때만 시작 · 글자만 칸에 들어감 · 확인(칸을 벗어남) 뒤 저장 · 지원 안 하는 브라우저는 버튼 숨김 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/dict_t.py
# 💊 약 안전 확인: 처치표 확정 전 확인 창(용량 2배·NSAID+스테로이드·약 알레르기·MDR1·고양이 금기) · 이유 기록 · 👥 위험 약 두 번째 확인자 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/rxsafe_t.py
import json,re,asyncio,time,sys
exec(open('tests/vitalert_t.py',encoding='utf-8').read().split('now=int(time.time()*1000)')[0].split('\n',2)[2])
now=int(time.time()*1000);H=3600000
DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"처치실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
 "h1":{"id":"h1","name":"초코","chartNo":"1","species":"dog","breed":"토이푸들","bw":"3.42","category":"입원","alerts":["페니실린 알레르기"],"logs":[],"tasks":[
   {"id":"t1","name":"덱사메타손 IV 0.07mL (0.1mg/kg SID)","due":now+5*H,"every":24,"c":now-10*H}]},
 "h2":{"id":"h2","name":"해피","chartNo":"2","species":"dog","breed":"셸티","bw":"10","category":"입원","logs":[],"tasks":[]},
 "h3":{"id":"h3","name":"나비","chartNo":"3","species":"cat","breed":"코숏","bw":"4","category":"입원","logs":[],"tasks":[
   {"id":"t9","name":"인슐린 1U SC","due":now-10*60000,"every":12,"c":now-10*H}]}}}}})
ok=True
DB["rooms"]["songpa-baro-care"]["checkup_patients"]={"c1":{"id":"c1","name":"보리","species":"dog","soap":{"s":"","o":"","a":"","p":""},"pe":{}}}
FAKE="""window.__sr={starts:0,aborts:0,last:null};window.SpeechRecognition=window.webkitSpeechRecognition=function(){const o=this;o.start=()=>{window.__sr.starts++;window.__sr.last=o};o.abort=()=>{window.__sr.aborts++;o.onend&&o.onend()};o.say=t=>{o.onresult({results:[[{transcript:t}]]});o.onend&&o.onend()}}"""
def check(n,c,info=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
async def mk(b,errs,init):
    ctx=await b.new_context(viewport={'width':1280,'height':900})
    if init: await ctx.add_init_script(init)
    pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
    await pg.route(re.compile(r'^https://'),handle)
    await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
    return ctx,pg
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        # 지원 안 함: 버튼 숨김
        ctx,pg=await mk(b,errs,"delete window.SpeechRecognition;delete window.webkitSpeechRecognition")
        await pg.evaluate("S.sel.care='h1';render()");await pg.wait_for_timeout(400)
        check('음성인식 없는 브라우저: 🎤 숨김', await pg.evaluate("getComputedStyle(document.querySelector('[data-act=voice]')).display==='none'"))
        await ctx.close()
        # 지원: 처치 메모
        ctx,pg=await mk(b,errs,FAKE)
        await pg.evaluate("S.sel.care='h1';render()");await pg.wait_for_timeout(400)
        check('지원 브라우저(PC 화면): 🎤 보임', await pg.evaluate("getComputedStyle(document.querySelector('[data-act=voice]')).display!=='none'"))
        check('누르기 전엔 마이크 시작 안 함', await pg.evaluate("__sr.starts")==0)
        await pg.click('[data-act=voice]');await pg.wait_for_timeout(200)
        check('누르면 시작 + 듣는 중 표시', await pg.evaluate("__sr.starts")==1 and 'dictOn' in await pg.evaluate("document.querySelector('[data-act=voice]').className"))
        await pg.evaluate("__sr.last.say('식욕 좋아졌어요')");await pg.wait_for_timeout(200)
        check('글자만 칸에 들어감', await pg.input_value('#note-h1')=='식욕 좋아졌어요')
        check('메모 임시 저장 값 반영 · 기록은 아직 안 생김', await pg.evaluate("getDraft('h1').memo")=='식욕 좋아졌어요' and await pg.evaluate("find('care','h1').logs.length")==0)
        await pg.click('[data-act=note][data-id=h1]');await pg.wait_for_timeout(500)
        check('추가 누르면 저장', await pg.evaluate("find('care','h1').logs.length")==1)
        await pg.click('[data-act=voice]');await pg.click('[data-act=voice]');await pg.wait_for_timeout(200)
        check('다시 누르면 멈춤', await pg.evaluate("__sr.aborts")>=1 and 'dictOn' not in await pg.evaluate("document.querySelector('[data-act=voice]').className"))
        # 오류 종류별 안내
        async def err(c):
            await pg.click('[data-act=voice]');await pg.wait_for_timeout(100)
            await pg.evaluate("__sr.last.onerror({error:%r})"%c);await pg.wait_for_timeout(100)
            return await pg.evaluate("(document.querySelector('#toast,.toast')||{}).innerText||''")
        check('권한 거부 안내', '허용' in await err('not-allowed'))
        check('소리 없음 안내', '들리지 않았어요' in await err('no-speech'))
        check('네트워크 안내', '서버' in await err('network'))
        check('기타 오류는 코드 표시', 'xyz' in await err('xyz'))
        await pg.click('[data-act=voice]');await pg.wait_for_timeout(100)
        await pg.evaluate("__sr.last.onerror({error:'aborted'})")
        check('멈춤(aborted)은 오류로 안 보이고 계속 듣는 중 유지', await pg.evaluate("!!DICT"))
        await pg.click('[data-act=voice]');await pg.wait_for_timeout(100)
        # 검진 소견 칸
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(500)
        await pg.evaluate("S.sel.checkup='c1';render()");await pg.wait_for_timeout(500)
        sb=await pg.query_selector('[data-act=soapvoice][data-k=a]')
        check('검진 소견 칸에 🎤', sb is not None)
        if sb:
            await sb.click();await pg.wait_for_timeout(200)
            await pg.evaluate("__sr.last.say('Periodontal disease Grade 2')");await pg.wait_for_timeout(200)
            check('받아쓴 뒤 바로는 저장 안 함', await pg.evaluate("find('checkup','c1').soap.a")=='')
            await pg.click('#soap-p-c1');await pg.wait_for_timeout(500)
            check('칸을 벗어나면(확인 뒤) 저장', await pg.evaluate("find('checkup','c1').soap.a")=='Periodontal disease Grade 2')
        check('에러 없음', not errs, errs)
        await b.close()
asyncio.run(main())
print('PASS ALL' if ok else 'FAILED');sys.exit(0 if ok else 1)
