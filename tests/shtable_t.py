# 처치표 만들기 = 시간표 한 화면: 약 줄 → ＋ 빈 줄 → ⚡수시 처치 경계줄 → 관찰 줄 → ＋ 빈 줄, 팝업으로 약·관찰·수시 처치 넣기
import asyncio,re,json,time
src=open('/home/claude/songpabaro-care/tests/lis_t.py',encoding='utf-8').read()
exec(src[:src.index('async def main():')])
from playwright.async_api import async_playwright
async def main():
    now=int(time.time()*1000)
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"1진료실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"테스트견","species":"dog","category":"입원","bw":"3.2","logs":[],"tasks":[
      {"id":"t1","name":"세파졸린 IV 0.3mL (22mg/kg BID)","every":12,"due":now+3600000,"c":now-3600000},
      {"id":"t2","name":"체온 측정","every":4,"due":now+1800000,"c":now-3600000},{"id":"t3","name":"귀 세정","every":24,"due":now+1800000,"c":now-3600000}]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium');errs=[]
        ctx=await b.new_context(viewport={'width':1180,'height':900})
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await pg.goto('file:///home/claude/songpabaro-care/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2200)
        await pg.evaluate("()=>{tkOpen('h1');S.tkTab='plan';tkRender()}");await pg.wait_for_timeout(500)
        r=await pg.evaluate("()=>({cols:document.querySelectorAll('.sht thead th').length,rows:[...document.querySelectorAll('.sht tbody tr')].map(t=>t.className+':'+t.querySelector('.shl b').textContent)})");print(json.dumps(r,ensure_ascii=False))
        if r['cols']!=13:errs.append('12시간 칸이 아님 %s'%r['cols'])
        k=[x.split(':')[0].split(' ')[0] for x in r['rows']]
        if k!=['','','shadd','shadd','shbd','shbd','','shadd','shadd']:errs.append('줄 순서 이상 %s'%k)
        # 약 ＋ 팝업
        await pg.evaluate("()=>document.querySelector('tr.shadd .shp').click()");await pg.wait_for_timeout(300)
        if not await pg.evaluate("()=>document.querySelector('#dpM').classList.contains('open')"):errs.append('약 팝업 안 열림')
        await pg.evaluate("()=>document.querySelector('#dpM .dpc[data-act=dppick]').click()");await pg.wait_for_timeout(300)
        await pg.screenshot(path='/tmp/sh_drug.png')
        await pg.evaluate("()=>document.querySelector('[data-act=dpgo]').click()");await pg.wait_for_timeout(600)
        st=await pg.evaluate("()=>({n:find('care','h1').tasks.length,safe:document.querySelector('#rsM')&&document.querySelector('#rsM').classList.contains('open'),open:document.querySelector('#dpM').classList.contains('open')})");print(st)
        if st['n']<3 and not st['safe']:errs.append('약이 안 들어가고 안전확인도 안 뜸')
        # 관찰 ＋ 팝업
        await pg.evaluate("()=>{document.querySelectorAll('.mask.open').forEach(m=>{if(m.id==='rsM')m.classList.remove('open')})}")
        n0=await pg.evaluate("()=>find('care','h1').tasks.length")
        await pg.evaluate("()=>{const r=[...document.querySelectorAll('tr.shadd .shp')];r[r.length-1].click()}");await pg.wait_for_timeout(300)
        await pg.evaluate("()=>document.querySelector('[data-act=obpick][data-v=\"혈당 측정\"]').click()");await pg.wait_for_timeout(200)
        await pg.evaluate("()=>document.querySelector('[data-act=obgo]').click()");await pg.wait_for_timeout(500)
        n1=await pg.evaluate("()=>find('care','h1').tasks.length")
        if n1!=n0+1:errs.append('관찰 처치가 안 들어감 %s→%s'%(n0,n1))
        # 수시 처치
        await pg.evaluate("()=>document.querySelector('.sht tr.shbd:not(.shinj) td.shx.nw').click()");await pg.wait_for_timeout(300)
        await pg.evaluate("()=>document.querySelector('#shM .shchip[data-n=\"체온 측정\"]').click()");await pg.wait_for_timeout(400)
        t=await pg.evaluate("()=>{const t=find('care','h1').tasks.find(x=>x.sh);return t?{n:t.name,h:(t.h||[]).length}:null}");print(t)
        if not t or t['h']!=1:errs.append('수시 처치 완료 기록 안 됨')
        await pg.evaluate("()=>document.querySelectorAll('.mask.open').forEach(m=>m.classList.remove('open'))")
        # 수시 주사: 약 팝업 → 바로 기록
        await pg.evaluate("()=>document.querySelector('.sht tr.shinj td.shx.nw').click()");await pg.wait_for_timeout(300)
        await pg.evaluate("()=>document.querySelector('#dpM .dpc[data-act=dppick]').click()");await pg.wait_for_timeout(200)
        await pg.evaluate("()=>document.querySelector('[data-act=dpgo]').click()");await pg.wait_for_timeout(700)
        ti=await pg.evaluate("()=>find('care','h1').tasks.filter(x=>x.sh&&isDrug(x)).map(x=>[x.name.slice(0,8),(x.h||[]).length,x.every])");print(ti)
        if len(ti)!=1 or ti[0][1]!=1 or ti[0][2]!=0:errs.append('수시 주사 기록 안 됨 %s'%ti)
        # 통합: 칸을 눌러 완료
        c0=await pg.evaluate("()=>find('care','h1').tasks.find(x=>x.id==='t3').n||0")
        await pg.evaluate("()=>{const c=document.querySelector('.sht td.on[data-t=t3]:not(.dn)');if(c)c.click()}");await pg.wait_for_timeout(400)
        print(await pg.evaluate("()=>({c:!!document.querySelector('.sht td[data-t=t3]'),all:[...document.querySelectorAll('.sht td[data-t]')].map(x=>x.dataset.t+x.className)})"));c1=await pg.evaluate("()=>find('care','h1').tasks.find(x=>x.id==='t3').n||0")
        print('칸 눌러 완료',c0,c1)
        if c1!=c0+1:errs.append('칸 눌러 완료 안 됨')
        await pg.screenshot(path='/tmp/sh_table.png')
        await b.close();print('errors',errs)
asyncio.run(main())
