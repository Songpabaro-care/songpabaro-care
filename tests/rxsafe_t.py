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
        put="(id,L)=>{const p=find('care',id);tkOpen(id);S.cart[id]=[];L.forEach(([n,d])=>{const x={...rxCfg().list.find(x=>x.n===n),d};cartRx(p,x)});S.cartOpen=true;cartGo(p)}"
        await pg.evaluate(f"({put})('h1',[['멜록시캄',2],['암피실린',22]])");await pg.wait_for_timeout(500)
        W=await pg.evaluate("[...document.querySelectorAll('#rsS .rsw')].map(e=>(e.classList.contains('r')?'R:':'Y:')+e.querySelector('b').textContent)")
        check('확인 창이 뜸', await pg.evaluate("document.getElementById('rsM').classList.contains('open')"))
        check('멜록시캄 2mg/kg 빨강', any(w.startswith('R:멜록시캄 2 mg/kg') for w in W), W)
        check('NSAID+스테로이드(이미 걸린 덱사) 노랑', 'Y:NSAID + 스테로이드 함께' in W, W)
        check('페니실린 알레르기 → 암피실린 노랑', 'Y:약 알레르기 표시 · 암피실린' in W, W)
        n0=await pg.evaluate("find('care','h1').tasks.length")
        await pg.click('#rsS [data-act=rsok]');await pg.wait_for_timeout(300)
        check('빨간 항목이면 이유 없이는 안 넣음', await pg.evaluate("find('care','h1').tasks.length")==n0)
        await pg.click('#rsS [data-act=rsback]');await pg.wait_for_timeout(300)
        check('돌아가서 고치기: 창 닫히고 담은 것 그대로', await pg.evaluate("!document.getElementById('rsM').classList.contains('open')&&S.cart.h1.length===2"))
        await pg.evaluate("cartGo(find('care','h1'))");await pg.wait_for_timeout(300)
        await pg.fill('#rsWhy','원장님 지시 · 첫날 용량');await pg.click('#rsS [data-act=rsok]');await pg.wait_for_timeout(1500)
        T=get('/rooms/songpa-baro-care/care_patients/h1/tasks') or []
        new=[t for t in T if t['id']!='t1']
        check('이유 쓰고 넣기 → 2개 걸림·이유 저장', len(new)==2 and all(t.get('why',{}).get('r')=='원장님 지시 · 첫날 용량' for t in new), [t.get('why') for t in new])
        lg=(get('/rooms/songpa-baro-care/care_patients/h1/logs') or [{}])[0].get('text','')
        check('케어 기록에 약 안전 확인 한 줄', lg.startswith('💊 약 안전 확인') and '이유: 원장님 지시' in lg, lg)
        # 문제 없는 약은 창 없이 바로
        await pg.evaluate(f"({put})('h1',[['파모티딘',0.5]])");await pg.wait_for_timeout(400)
        check('문제 없으면 창 없이 바로 걸림', await pg.evaluate("!document.getElementById('rsM').classList.contains('open')&&find('care','h1').tasks.some(t=>/파모티딘/.test(t.name))"))
        # MDR1
        await pg.evaluate(f"({put})('h2',[['부토르파놀',0.2]])");await pg.wait_for_timeout(400)
        W=await pg.evaluate("[...document.querySelectorAll('#rsS .rsw b')].map(e=>e.textContent)")
        check('셸티 + 부토르파놀 → MDR1 노랑', any('MDR1 견종' in w for w in W), W)
        await pg.click('#rsS [data-act=rsok]');await pg.wait_for_timeout(500)
        check('노랑만이면 이유 없이 확인하고 넣기', await pg.evaluate("find('care','h2').tasks.length")==1)
        await pg.evaluate("document.querySelectorAll('.mask.open').forEach(m=>m.classList.remove('open'))")
        # 위험 약 두 번째 확인자
        await pg.evaluate("localStorage.setItem('whoRecent','김간호|박간호');tDone(find('care','h3'),'t9',{by:'김간호'})");await pg.wait_for_timeout(1200)
        btn=await pg.evaluate("[...document.querySelectorAll('#dckS [data-act=dckpick]')].map(b=>b.textContent)")
        check('인슐린 완료 → 두 번째 확인자 카드 (준 사람 빼고)', await pg.evaluate("document.getElementById('dckM').classList.contains('open')") and '박간호' in btn and '김간호' not in btn, btn)
        await pg.evaluate("document.querySelector('#dckS [data-act=dckpick][data-v=\"박간호\"]').click()");await pg.wait_for_timeout(1500)
        h=get('/rooms/songpa-baro-care/care_patients/h3/tasks/0/h')[-1];lg=get('/rooms/songpa-baro-care/care_patients/h3/logs')[0]['text']
        check('확인자 기록·케어 기록에 확인: 박간호', h.get('ck',{}).get('by')=='박간호' and '확인: 박간호' in lg, [h.get('ck'),lg])
        check('errors []', not errs, errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED')
asyncio.run(main())
