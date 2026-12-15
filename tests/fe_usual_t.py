# 🍽 식이: 습식·건식 기본 칩, ⚡ 일반 습식/건식 한 번에 등록(다 먹음) 확인
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/fe_usual_t.py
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
def check(n,c,info=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1280,'height':900})
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("feOpen('h2')");await pg.wait_for_timeout(400)
        await pg.click('#feS [data-act=fefold][data-v=give]');await pg.wait_for_timeout(200)
        chips=await pg.evaluate("[...document.querySelectorAll('#feS [data-act=fefood]')].map(e=>e.dataset.v)")
        check('습식·건식 기본 사료 칩', '습식' in chips and '건식' in chips, chips)
        await pg.click('#feS [data-act=feusual][data-v="일반 건식"]');await pg.wait_for_timeout(800)
        f=await pg.evaluate("feList(find('care','h2'))")
        check('일반 건식 한 번에 등록 + 다 먹음', len(f)==1 and f[0]['food']=='일반 건식' and f[0]['eat']['v']=='all', f)
        lg=await pg.evaluate("find('care','h2').logs[0].text")
        check('기록 줄에 먹은 양', '일반 건식' in lg and '다 먹음' in lg, lg)
        await pg.click('#feS [data-act=feundo]');await pg.wait_for_timeout(600)
        check('되돌리기: 기록·차트 줄 사라짐', await pg.evaluate("feList(find('care','h2')).length==0&&!find('care','h2').logs.some(l=>l.text.includes('일반 건식'))"))
        await pg.click('#feS [data-act=feuv]');await pg.wait_for_timeout(300)
        t=await pg.inner_text('#feS')
        check('평소 양 창: 체중 기준 kcal·사료량', '하루 필요' in t and '건식' in t and '한 끼 약' in t, t[:160])
        await pg.click('#feS [data-act=feusug][data-v=dry]');await pg.wait_for_timeout(500)
        u=await pg.evaluate("find('care','h2').usual&&find('care','h2').usual.dry")
        check('계산값을 평소 양으로 저장', bool(u) and u.endswith('g'), u)
        await pg.click('#feS [data-act=feuv]');await pg.wait_for_timeout(300)
        await pg.click('#feS [data-act=feur][data-v="1/2"]');await pg.click('#feS [data-act=feusual][data-v="일반 건식"]');await pg.wait_for_timeout(800)
        f=await pg.evaluate("feList(find('care','h2'))")
        check('평소 양 + 반 먹음 기록', len(f)==1 and f[0]['amt']==u and f[0]['eat']['v']=='1/2', f)
        line=await pg.evaluate("feLine(feList(find('care','h2'))[0])")
        check('기록 줄에 먹은 g', '반 먹음(' in line or '1/2 먹음(' in line, line)
        await pg.click('#feS [data-act=femode][data-v=care]');await pg.wait_for_timeout(300)
        await pg.click('#feS [data-act=fefood][data-v="k/d"]');await pg.click('#feS [data-act=fesetg]');await pg.click('#feS [data-act=fesp][data-v="구토"]')
        await pg.fill('#feMemo','약 먹인 뒤 1회');await pg.click('#feS [data-act=fesp][data-v="식욕저하"]');await pg.click('#feS [data-act=fegive]');await pg.wait_for_timeout(800)
        f=await pg.evaluate("feList(find('care','h2')).slice(-1)[0]")
        check('처방식 기록: 처방식·특이사항·메모', f['food']=='k/d' and f['sp']==['구토','식욕저하'] and f.get('memo')=='약 먹인 뒤 1회' and f['amt'].endswith('g'), f)
        check('처방식 모드 저장', await pg.evaluate("find('care','h2').fmode")=='care')
        await pg.click('#feS [data-act=fedm][data-v=dry]');await pg.wait_for_timeout(300)
        await pg.fill('#feDmK','365');await pg.wait_for_timeout(200)
        t=await pg.inner_text('#feDmRes')
        check('당뇨 건식: 칼로리 입력 → 그램수 계산', '394' in t and '108' in t, t)
        await pg.click('#feS [data-act=fedmn][data-v="w/d"]');await pg.click('#feS [data-act=fedmgive]');await pg.wait_for_timeout(800)
        f=await pg.evaluate("feList(find('care','h2')).slice(-1)[0]")
        check('당뇨 건식은 처방식 모드에서 줬어요만 기록(먹은 양 나중에)', f['food']=='당뇨 건식(w/d)' and f['amt'].endswith('g') and abs(f['kd']-3.65)<.001 and 'eat' not in f, f)
        check('일반 모드에는 당뇨 버튼 없음', (await pg.evaluate("p=find('care','h2');p.fmode='usual';S.fd.dv=null;S.fd.uv=false;feDraw();document.querySelectorAll('#feS [data-act=fedm]').length"))==0)
        await pg.evaluate("find('care','h2').fmode='care';feDraw()")
        check('저장됨 p.dm', await pg.evaluate("find('care','h2').dm.dry.k")==365)
        await pg.click('#feS [data-act=fedm][data-v=dry]');await pg.wait_for_timeout(600)
        check('저장 후 버튼 한 번으로 기록', await pg.evaluate("feList(find('care','h2')).filter(f=>f.food.startsWith('당뇨')).length")==2)
        check('RER 작은 글씨', 'RER×' in await pg.inner_text('#feS'))
        await pg.click('#feS [data-act=fedmx]') if await pg.query_selector('#feS [data-act=fedmx]') else None
        await pg.evaluate("S.fd.dv=null;S.fd.uv=true;feDraw()");await pg.wait_for_timeout(200)
        await pg.click('#feS [data-act=feefo]');await pg.click('#feS [data-act=feef][data-v="1.2"]');await pg.wait_for_timeout(300)
        check('일반 계수 작은 설정으로 고치기', await pg.evaluate("find('care','h2').ef")==1.2 and await pg.evaluate("feNeed(find('care','h2')).k")==1.2)
        await pg.evaluate("S.fd.efo=true;feDraw()");await pg.click('#feS [data-act=feef][data-v=auto]');await pg.wait_for_timeout(300)
        check('자동으로 되돌리기', await pg.evaluate("find('care','h2').ef")==None)
        check('에러 없음', not errs, errs)
        await b.close()
asyncio.run(main())
print('PASS ALL' if ok else 'FAILED');sys.exit(0 if ok else 1)
