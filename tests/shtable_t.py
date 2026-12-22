# 처치표 만들기 시간표: ⚡수시 처치 줄(경계줄)·칸 누르기·약 고르는 시트
import asyncio,re,json,time
src=open('/home/claude/songpabaro-care/tests/lis_t.py',encoding='utf-8').read()
exec(src[:src.index('async def main():')])
from playwright.async_api import async_playwright
async def main():
    now=int(time.time()*1000)
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"1진료실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"테스트견","species":"dog","category":"입원","bw":"3.2","logs":[],"tasks":[
      {"id":"t1","name":"세파졸린 IV 0.3mL (22mg/kg BID)","every":12,"due":now+3600000,"c":now-3600000},
      {"id":"t2","name":"체온 측정","every":4,"due":now+1800000,"c":now-3600000}]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium');errs=[]
        ctx=await b.new_context(viewport={'width':1180,'height':800})
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/songpabaro-care/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2200)
        await pg.evaluate("()=>{tkOpen('h1');S.tkTab='plan';tkRender()}");await pg.wait_for_timeout(500)
        print(await pg.evaluate("()=>({open:document.querySelector('#tk').classList.contains('open'),tab:S.tkTab,id:S.tkId,pt:!!find('care','h1'),h:document.querySelector('#tkBody').innerHTML.slice(0,300)})"));r=await pg.evaluate("()=>({tbl:!!document.querySelector('.sht'),bd:!!document.querySelector('tr.shbd'),rows:[...document.querySelectorAll('.sht tbody tr')].map(t=>t.querySelector('.shl b').textContent)})");print(json.dumps(r,ensure_ascii=False))
        if not r['tbl'] or not r['bd']:errs.append('표 없음')
        if r['rows'].index('⚡ 수시 처치')!=1 or len(r['rows'])!=3:errs.append('줄 순서(약→수시→관리) 이상 '+str(r['rows']))
        await pg.evaluate("()=>{document.querySelector('.sht td.shx.nw').click()}");await pg.wait_for_timeout(300)
        if not await pg.evaluate("()=>document.querySelector('#shM').classList.contains('open')"):errs.append('시트 안 열림')
        await pg.screenshot(path='/tmp/sh_sheet.png')
        await pg.evaluate("()=>{document.querySelector('.shchip[data-n=\"혈당 측정\"]').click()}");await pg.wait_for_timeout(400)
        t=await pg.evaluate("()=>{const p=find('care','h1');const t=p.tasks.find(x=>x.sh);return t?{n:t.name,h:(t.h||[]).length,sh:t.sh}:null}");print(t)
        if not t or t['h']!=1:errs.append('수시 처치 완료 기록 안 됨')
        await pg.screenshot(path='/tmp/sh_table.png')
        await b.close();print('errors',errs)
asyncio.run(main())
