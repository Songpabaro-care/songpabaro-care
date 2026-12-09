# 😣 통증 평가: 간단 0~4 · Glasgow(개) · Grimace(고양이) 골라 쓰기 · 설명 접기 · 점수·기준선 · 30분 뒤 재평가 · 처치 "통증 평가" 완료 · 📈 그래프 통증 줄·진통제 표시·요약 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/pain_t.py [--shots]
import json,re,asyncio,time,sys
exec(open('tests/vitalert_t.py',encoding='utf-8').read().split('now=int(time.time()*1000)')[0].split('\n',2)[2])
now=int(time.time()*1000);H=3600000
def hc(hrs,v):return {"due":now-int(hrs*H),"t":now-int(hrs*H),"by":"김간호","c":{"통증 점수":v}}
DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"처치실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
 "h1":{"id":"h1","name":"초코","chartNo":"1","species":"dog","bw":"3.42","category":"입원","logs":[],"tasks":[
   {"id":"t1","name":"통증 평가","due":now+2*H,"every":4,"c":now-30*H,"h":[hc(20,"Glasgow 9/24"),hc(18,"Glasgow 4/24"),hc(12,"2"),hc(8,"Glasgow 7/24"),hc(7,"Glasgow 3/24"),hc(2,"Glasgow 2/24")]},
   {"id":"t2","name":"부토르파놀 IV 0.1mL (0.2mg/kg BID)","due":now+5*H,"every":12,"c":now-30*H,"h":[{"due":now-19.5*H,"t":now-19.5*H,"by":"김간호"},{"due":now-7.5*H,"t":now-7.5*H,"by":"김간호"}]}]},
 "h2":{"id":"h2","name":"나비","chartNo":"2","species":"cat","bw":"4","category":"입원","logs":[],"tasks":[
   {"id":"t3","name":"통증 평가","due":now-10*60000,"every":4,"c":now-10*H}]}}}}})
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
        await pg.evaluate("S.sel.care='h1';render()");await pg.wait_for_timeout(500)
        await pg.evaluate("document.querySelector('[data-act=lpopen][data-k=pain]').click()");await pg.wait_for_timeout(400)
        st=await pg.evaluate("[document.getElementById('pnM').classList.contains('open'),S.pn.m,!!document.querySelector('#pnS .pnguide:not(.fold) ol')]")
        check('환축 카드 통증 칸 → 통증 시트 (개는 Glasgow · 설명 펼침)', st==[True,'g',True], st)
        check('Glasgow 6문항·항목 설명', await pg.evaluate("document.querySelectorAll('#pnS .pnq').length===6&&document.querySelectorAll('#pnS .pnqi').length===6"))
        check('다 고르기 전엔 기록 버튼 꺼짐', await pg.evaluate("document.querySelector('#pnS [data-act=pnsave]').disabled"))
        for k,v in [('voc',1),('wnd',1),('mob',1),('tch',2),('dem',1),('pos',1)]:
            await pg.evaluate(f"document.querySelector('#pnS [data-act=pnpick][data-k={k}][data-v=\"{v}\"]').click()")
        res=await pg.evaluate("document.querySelector('#pnS .pnres').innerText")
        check('합계 7/24 · 진통제 검토', 'Glasgow 7/24' in res and '진통제 추가를 검토' in res, res.replace('\n',' / '))
        if SHOTS: 
            h=await pg.evaluate("document.querySelector('#pnS').scrollHeight");await pg.set_viewport_size({'width':390,'height':min(h+60,2600)});await pg.wait_for_timeout(300);await pg.locator('#pnS').screenshot(path='/tmp/pn_g.png');await pg.set_viewport_size({'width':390,'height':844})
        await pg.evaluate("document.querySelector('#pnS [data-act=pnpick][data-k=mob][data-v=x]').click()")
        res=await pg.evaluate("document.querySelector('#pnS .pnres').innerText")
        check('못 걸음 → 20점 만점 6/20 · 검토(5 이상)', 'Glasgow 6/20' in res and '검토' in res, res.split('\n')[0])
        await pg.evaluate("document.querySelector('#pnS [data-act=pnsave][data-v=\"30\"]').click()");await pg.wait_for_timeout(600)
        r=await pg.evaluate("[getDraft('h1').f.pain,find('care','h1').tasks.filter(t=>t.name==='통증 평가 (재평가)').map(t=>Math.round((t.due-Date.now())/60000))]")
        check('카드 기록 칸에 "Glasgow 6/20" · 30분 뒤 재평가 처치', r[0]=='Glasgow 6/20' and r[1] and 28<=r[1][0]<=31, r)
        check('마지막 척도 기억', await pg.evaluate("qls('pnMode')")=='g')
        # 설명 접기
        await pg.evaluate("pnOpen({pid:'h1'})");await pg.wait_for_timeout(200)
        await pg.evaluate("document.querySelector('#pnS [data-act=pnguide]').click()");await pg.wait_for_timeout(200)
        check('다시 안 보기 → 설명 접힘·기억', await pg.evaluate("!!document.querySelector('#pnS .pnguide.fold')&&qls('pnGuide')==='1'"))
        await pg.evaluate("document.querySelector('#pnS [data-act=pnmode][data-v=s]').click()");await pg.evaluate("document.querySelector('#pnS [data-act=pnpick][data-k=s][data-v=\"2\"]').click()")
        res=await pg.evaluate("document.querySelector('#pnS .pnres').innerText")
        check('간단 2 → 자세한 척도 권함', '자세한 척도' in res, res.split('\n')[0])
        await pg.evaluate("document.getElementById('pnM').classList.remove('open');qls('pnGuide','0');qls('pnMode',null)")
        # 고양이 처치 "통증 평가" 완료 → Grimace
        await pg.evaluate("chOpen(find('care','h2'),find('care','h2').tasks[0])");await pg.wait_for_timeout(300)
        check('고양이 처치 → Grimace 시트 · 얼굴 그림', await pg.evaluate("S.pn.m==='f'&&document.querySelectorAll('#pnS .pnfaces svg').length===3&&document.querySelectorAll('#pnS .pnq').length===5"))
        for k,v in [('ear',1),('eye',2),('muz',1),('whk','x'),('hed',1)]:
            await pg.evaluate(f"document.querySelector('#pnS [data-act=pnpick][data-k={k}][data-v=\"{v}\"]').click()")
        res=await pg.evaluate("document.querySelector('#pnS .pnres').innerText")
        check('안 보임 1개 → 나머지로 환산 6.3/10 · 검토', 'Grimace 6.3/10' in res and '검토' in res, res.split('\n')[0])
        if SHOTS:
            h=await pg.evaluate("document.querySelector('#pnS').scrollHeight");await pg.set_viewport_size({'width':390,'height':min(h+60,2600)});await pg.wait_for_timeout(300);await pg.locator('#pnS').screenshot(path='/tmp/pn_f.png');await pg.set_viewport_size({'width':390,'height':844})
        await pg.evaluate("document.querySelector('#pnS [data-act=pnsave][data-v=\"0\"]').click()");await pg.wait_for_timeout(700)
        h=get('/rooms/songpa-baro-care/care_patients/h2/tasks/0/h')
        check('처치 완료 기록에 통증 점수', h and h[-1].get('c',{}).get('통증 점수')=='Grimace 6.3/10', h)
        # 그래프
        await pg.set_viewport_size({'width':1280,'height':900})
        await pg.evaluate("vgOpen('h1')");await pg.wait_for_timeout(600)
        g=await pg.evaluate("[S.vg.k.has('pain'),!!S.vg.c,(document.querySelector('#vgS .pnsum')||{}).innerText||'',[...document.querySelectorAll('#vgS [data-act=vgk]')].map(b=>b.textContent)]")
        check('바이탈 그래프에 😣 통증 줄', g[0] and g[1] and any('통증' in x for x in g[3]), g[3])
        check('통증 요약: 처음 → 가장 높음 → 지금 · 진통제 횟수', 'Glasgow 9/24' in g[2] and '지금 Glasgow 2/24' in g[2] and '기준선 아래' in g[2] and '진통제 2회' in g[2], g[2])
        if SHOTS:
            await pg.evaluate("S.vg.k=new Set(['pain']);vgDraw()");await pg.wait_for_timeout(300)
            await pg.locator('#vgS').screenshot(path='/tmp/pn_graph.png')
        check('errors []', not errs, errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED')
asyncio.run(main())
