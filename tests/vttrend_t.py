# 검진 바이탈 추세: 검진만이면 오늘 것만(지난 검진까지 보기로 펼침) · 입원으로 이어지면(같은 동물 번호) 지난 검진+입원 전부 · 날짜 칸 안에 시각별 점(1개면 1점) · 값 넣을 때 시각과 함께 쌓임(2분 안 재입력은 고침) · vitals.png 저장·복사 · 기록 없으면 안내
import asyncio,re,sys,base64
src=open('tests/ckrep_t.py',encoding='utf-8').read().split('async def main(')[0];exec(src)
async def main():
    bad=[]
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"12345","species":"dog","sex":"M","pe":{}}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1280,'height':1100},device_scale_factor=2,permissions=['clipboard-read','clipboard-write'])
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("ckPre=()=>{};setRoom('checkup')");await pg.wait_for_timeout(1200)
        await pg.evaluate("S.sel.checkup='c1';S.oCat='PE';render()");await pg.wait_for_timeout(400)
        await pg.evaluate("(document.querySelector('[data-act=pqall]')||{click(){}}).click()");await pg.wait_for_timeout(300)  # 빠른검진 파트 고르기 화면(#69) 건너뛰기
        bad+=[] if await pg.evaluate("!!document.querySelector('[data-act=vttrend]')") else ['no load button']
        # 오늘: 값 넣을 때마다 시각과 함께 쌓임 (앞 두 번은 몇 시간 전 기록, 세 번째는 지금)
        await pg.evaluate("document.querySelector('[data-act=pewh][data-k=hr]').click()");await pg.wait_for_timeout(400)
        r=await pg.evaluate("""(()=>{const p=find('checkup','c1'),n=Date.now();p.pe={};p.vth={d:todayStr(),a:[{t:n-4*36e5,k:'hr',v:140},{t:n-1*36e5,k:'hr',v:132}]};
          const go=v=>{S.wp={pe:1,num:1,id:'c1',q:'hr',k:'hr',rk:'pe_hr',v};peApply(String(v))};go(128);const a=p.vth.a.length;go(129);return [a,p.vth.a.length,p.vth.a[p.vth.a.length-1].v,JSON.stringify(ckSum(p).vt.hr.length)]})()""")
        print('log',r);bad+=[] if r==[3,3,129,'3'] else ['log']
        # 지난 검진(시각별 · 1개짜리 날) 기록이 있어도, 검진만이면 오늘 것만
        await pg.evaluate("""(()=>{const T=s=>new Date(s).getTime();S.p.care=[];
          S.ckHist['12345']={'2026-03-02':{hr:155,vt:{hr:[{t:T('2026-03-02T09:10:00'),v:160},{t:T('2026-03-02T15:30:00'),v:150}]}},'2026-06-11':{hr:148},'2026-09-28':{hr:140,wt:5}};render()})()""");await pg.wait_for_timeout(500)
        a=await pg.evaluate("(()=>{const pl=document.querySelectorAll('.cctr svg polyline');return [pl.length,pl[0].getAttribute('points').trim().split(' ').length,(document.querySelector('.cctr .otitle')||{}).innerText||'',!!document.querySelector('.cctr [data-act=vttrend]')]})()")
        print('today only',a);bad+=[] if a[0]==1 and a[1]==3 and '오늘' in a[2] and a[3] else ['today only']
        # 지난 검진까지 보기 → 지난 검진 포함 (심박: 03-02 2점 + 06-11 1 + 09-28 1 + 오늘 3 = 7)
        await pg.evaluate("document.querySelector('.cctr [data-act=vttrend]').click()");await pg.wait_for_timeout(800)
        a=await pg.evaluate("(()=>{const pl=document.querySelector('.cctr svg polyline');return [pl.getAttribute('points').trim().split(' ').length,[...document.querySelectorAll('.cctr svg circle')].filter(x=>x.getAttribute('fill')==='#fff').length]})()")
        print('with past',a);bad+=[] if a==[7,0] else ['with past']
        # 입원으로 이어지면(같은 동물 번호 입원 환축이 있으면) 지난 검진+입원 전부: +입원 2(속 빈 점) = 9
        await pg.evaluate("""(()=>{const T=s=>new Date(s).getTime(),d=new Date(Date.now()-864e5),y=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');S.vtAll=null;
          S.p.care=[{id:'k1',name:'초코',chartNo:'12345',tasks:[{h:[{t:T(y+'T08:00:00'),v:{hr:'150',rr:'40'}},{t:T(y+'T20:00:00'),v:{hr:'138',rr:'36'}}]}]}];render()})()""");await pg.wait_for_timeout(500)
        c=await pg.evaluate("(()=>{const pl=document.querySelector('.cctr svg polyline');const cs=[...document.querySelectorAll('.cctr svg circle')].slice(0,9);return [document.querySelectorAll('.cctr svg polyline').length,pl.getAttribute('points').trim().split(' ').length,cs.filter(x=>x.getAttribute('fill')==='#fff').length]})()""")
        print('inpatient',c);bad+=[] if c==[2,9,2] else ['inpatient']
        tm=await pg.evaluate("[...document.querySelectorAll('.cctr svg text')].map(t=>t.textContent).filter(t=>/^\\d\\d:\\d\\d$/.test(t))");print('times',tm)
        bad+=[] if '09:10' in tm and '15:30' in tm else ['time labels']
        el=await pg.query_selector('.cctr');await el.scroll_into_view_if_needed();await pg.wait_for_timeout(200)
        await el.screenshot(path='/tmp/vt_app.png')
        await pg.evaluate("navigator.clipboard.writeText('x')");await pg.click('[data-act="vtpngc"]');await pg.wait_for_timeout(1500)
        d=await pg.evaluate("""(async()=>{const it=await navigator.clipboard.read();const b=await it[0].getType('image/png');const fr=new FileReader();return await new Promise(r=>{fr.onload=()=>r(fr.result);fr.readAsDataURL(b)})})()""")
        open('/tmp/vt_png.png','wb').write(base64.b64decode(d.split(',')[1]))
        bad+=[] if len(d)>20000 else ['clip']
        async with pg.expect_download() as dl: await pg.click('[data-act="vtpng"]')
        fn=(await dl.value).suggested_filename;print('download',fn);bad+=[] if fn=='vitals.png' else ['download']
        # 퇴원: 입원 중 혈압은 동물 번호별로 보관 · 퇴원 뒤에도 혈압은 이어지고 심박은 입원 중 값이 빠짐
        pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await pg.evaluate("""(()=>{const T=s=>new Date(s).getTime(),d=new Date(Date.now()-864e5),y=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
          const p=find('checkup','c1');p.pe={hr:'128',bp:'150'};p.vth=null;S.vtAll='c1';S.bph={};
          S.ckHist['12345']={'2026-03-02':{hr:155,bp:170},'2026-06-11':{hr:148,bp:165}};
          S.p.care=[{id:'k1',name:'초코',chartNo:'12345',species:'dog',tasks:[{h:[{t:T(y+'T08:00:00'),v:{hr:'150',bp:'160'}},{t:T(y+'T20:00:00'),v:{hr:'138',bp:'152'}}]}]}];discharge('k1')})()""");await pg.wait_for_timeout(1200)
        bph=get('/rooms/songpa-baro-care/bph/12345') or {};print('bph',bph);bad+=[] if sorted(bph.values())==[152,160] else ['bph keep']
        await pg.evaluate("S.sel.checkup='c1';S.oCat='PE';render()");await pg.wait_for_timeout(1500)
        await pg.evaluate("(document.querySelector('[data-act=pqall]')||{click(){}}).click()");await pg.wait_for_timeout(300)  # 빠른검진 파트 고르기 화면(#69) 건너뛰기
        c=await pg.evaluate("""(()=>{const sv=[...document.querySelectorAll('.cctr svg')][0];const out={};[...document.querySelectorAll('.cctr svg')].forEach(svg=>{});const ps=[...document.querySelectorAll('.cctr svg polyline')].map(p=>p.getAttribute('points').trim().split(' ').length);const hol=[...document.querySelectorAll('.cctr svg circle')].filter(x=>x.getAttribute('fill')==='#fff').length;return [ps,hol]})()""");print('after discharge',c)
        # 심박: 지난 검진 2 + 오늘 1 = 3 (입원 값 없음) · 혈압: 지난 검진 2 + 입원 2(속 빈 점, 보관분) + 오늘 1 = 5
        bad+=[] if c==[[3,5],2] else ['after discharge']
        await pg.evaluate("S.ckHist['12345']={};S.bph={'12345':{}};S.vtAll=null;S.p.care=[];find('checkup','c1').pe={};find('checkup','c1').vth=null;render()")
        em=await pg.evaluate("[...document.querySelectorAll('.meta')].map(x=>x.innerText).find(t=>t.includes('📈'))") or ''
        bad+=[] if '오늘 잰 값이 아직 1개뿐' in em else ['empty today']
        await pg.evaluate("S.vtAll='c1';render()");await pg.wait_for_timeout(300)
        em=await pg.evaluate("[...document.querySelectorAll('.meta')].map(x=>x.innerText).find(t=>t.includes('📈'))") or ''
        bad+=[] if '아직 없어요' in em else ['empty past']
        print('errs',errs);print('ALL OK' if not bad and not errs else 'FAIL '+str(bad))
asyncio.run(main())
