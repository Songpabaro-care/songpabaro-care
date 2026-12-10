# 🦷 치아 차트: 옆 펼친 그림(뿌리 점선)·잇몸 눌러 종괴·뿌리 눌러 치주 소견·발치함·지난 검진 발치 치아는 없는 치아로 — `python3 -m http.server 8123` 후 실행
import asyncio,re,sys,json
src=open('tests/ckrep_t.py',encoding='utf-8').read().split('async def main(')[0];exec(src)
async def handle2(route):
    r=route.request;u=r.url
    if r.method=='PUT' and re.search(r'/rooms/songpa-baro-care/labreq/\w+\.json',u):
        no=re.search(r'/labreq/(\w+)\.json',u).group(1)
        setp('/labx/songpa-baro-care/'+no,{"t":1,"n":0,"ck":{"2026-11-01":{"wt":5.1,"ext":"108, 410"}}})
        return await route.fulfill(json={})
    return await handle(route)
async def main():
    bad=[]
    def check(n,c):
        print(("PASS " if c else "FAIL ")+n)
        if not c: bad.append(n)
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"0012345","species":"dog","sex":"M","pe":{"tfx":"204","miss":"105"}}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1180,'height':820},permissions=['clipboard-read','clipboard-write'],accept_downloads=True)
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(1200)
        await pg.evaluate("S.sel.checkup='c1';S.oCat='Dent';render()");await pg.wait_for_timeout(300)
        check('side strip drawn', await pg.evaluate("!!document.querySelector('.dsx .dfull .lt[data-n=\"409\"]')"))
        check('roots drawn (3-root 108)', await pg.evaluate("document.querySelectorAll('.dsx .dfull .rt3').length>=4"))
        # 지난 검진 불러오기(서버 PC) → 108·410 없는 치아
        for i in range(30):
            if await pg.evaluate("document.querySelectorAll('.dsvg .dt.gone').length")==2: break
            await pg.wait_for_timeout(500)
        check('gone teeth from last checkup', await pg.evaluate("document.querySelectorAll('.dsvg .dt.gone').length===2 && document.querySelectorAll('.dsx .dfull .lt.gone').length===2"))
        check('gone banner', '108, 410' in (await pg.evaluate("(document.querySelector('.dgone')||{}).textContent||''")))
        await pg.click('.dsvg .dt.gone[data-n="108"]');await pg.wait_for_timeout(200)
        check('gone tooth tap = toast', '발치한 치아' in await pg.evaluate("document.body.innerText"))
        check('gone tooth not saved', await pg.evaluate("!(find('checkup','c1').pe.tfx||'').includes('108')"))
        # 발치함
        await pg.click('[data-act="dmode"][data-m="ext"]');await pg.click('.dsvg .dt[data-n="204"]');await pg.wait_for_timeout(200)
        check('extracted saved', await pg.evaluate("find('checkup','c1').pe.ext==='204'"))
        check('extracted X in both views', await pg.evaluate("!!document.querySelector('.dsvg .dt[data-n=\"204\"] path[d*=\"l10,10\"]') && !!document.querySelector('.dsx .dfull .lt[data-n=\"204\"] .xm')"))
        check('ckSum keeps ext', await pg.evaluate("ckSum(find('checkup','c1')).ext==='204'"))
        # 옆 그림 잇몸 → 종괴
        await pg.evaluate("[...document.querySelectorAll('.dsx .ghit[data-n="+'"206"'+"]')].find(e=>e.getBoundingClientRect().width>0).dispatchEvent(new MouseEvent('click',{bubbles:true}))");await pg.wait_for_timeout(200)
        check('mass sheet open', await pg.evaluate("$('#dmM').classList.contains('open') && $('#dmS').innerText.includes('206')"))
        await pg.fill('#domw','1.2');await pg.fill('#domh','0.8');await pg.click('[data-act="domd"][data-v="pedunculated"]');await pg.click('[data-act="domx"][data-v="save"]');await pg.wait_for_timeout(200)
        pe=await pg.evaluate("find('checkup','c1').pe")
        check('mass saved + fields filled', len(pe.get('oms',[]))==1 and pe.get('omloc')=='206 outer side' and '1.2 x 0.8' in pe.get('omass','') and pe.get('omdesc')=='pedunculated')
        # 위 그림 안쪽 잇몸 → 혀 쪽
        pt=await pg.evaluate("""(()=>{const s=document.querySelector('.dsvg'),r=s.getBoundingClientRect(),k=r.width/340,t=occPos('dog').find(o=>o.n===409),[cx,cy]=DJC(false),dx=t.X-cx,dy=t.Y-cy,L=Math.hypot(dx,dy),d=t.r+5;return {x:r.left+(t.X-dx/L*d)*k,y:r.top+(t.Y-dy/L*d)*k}})()""")
        await pg.mouse.click(pt['x'],pt['y']);await pg.wait_for_timeout(200)
        check('occlusal inner gum → 409 inner side', await pg.evaluate("$('#dmS').innerText.includes('409') && $('#dmS').innerText.includes('내측') && !!document.querySelector('#dmS [data-act=domside].on')"))
        await pg.click('[data-act="domx"][data-v="save"]');await pg.wait_for_timeout(200)
        check('second mass inner side', await pg.evaluate("find('checkup','c1').pe.omloc==='206 outer side, 409 inner side'"))
        # 뿌리 → 치주 소견
        await pg.evaluate("[...document.querySelectorAll('.dsx .rhit[data-n="+'"409"'+"]')].find(e=>e.getBoundingClientRect().width>0).dispatchEvent(new MouseEvent('click',{bubbles:true}))");await pg.wait_for_timeout(200)
        await pg.click('[data-act="dpk"][data-k="bl"][data-v="3"]');await pg.click('[data-act="dpk"][data-k="fu"][data-v="2"]');await pg.fill('#dppd','6');await pg.click('[data-act="dpx"][data-v="save"]');await pg.wait_for_timeout(200)
        pe=await pg.evaluate("find('checkup','c1').pe")
        check('perio saved', pe.get('perio',{}).get('409',{}).get('bl')=='3' and 'PD4' in pe.get('dperio','') and 'furcation F2' in pe.get('dperio','') and '409' in pe.get('ppk',''))
        check('perio drawn', await pg.evaluate("!!document.querySelector('.dsx .dfull .pbl') && !!document.querySelector('.dsvg .pdb')"))
        check('chart text has dental lines', await pg.evaluate("/Periodontal|bone loss/i.test(catBlock(OSC.find(c=>c.t==='Dent'),find('checkup','c1'),[])||'')"))
        # dental.png: 누르는 칸(hit)이 검게 안 나옴 · 종괴 칸 "206 outer side"에서 치아 번호만 · 긴 번호 줄바꿈
        png=await pg.evaluate("(()=>{let o;const f=svgOut;svgOut=(s,w,h)=>{o=s};dentPng(find('checkup','c1'),false);svgOut=f;return o})()")
        check('png hit rects transparent', '.hit,.rhit,.ghit{fill:none}' in png)
        check('png legend tooth numbers only', 'outer side' not in png.split('표시한 치아')[1].split('옆에서 본 모습')[0])
        check('dentSets numbers only', await pg.evaluate("[...dentSets(find('checkup','c1')).sets.omloc].every(x=>/^\\d{3}$/.test(x))"))
        # 글 칸을 비우면 그림 종괴·치주 표시도 사라짐 (다시 쓰면 돌아옴)
        n0=await pg.evaluate("document.querySelectorAll('.dsvg .omk').length")
        await pg.evaluate("document.querySelectorAll('.dtx').forEach(d=>d.open=true)");await pg.fill('input[data-pe="omloc"]','206 outer side');await pg.press('input[data-pe="omloc"]','Tab');await pg.wait_for_timeout(300)
        n1=await pg.evaluate("document.querySelectorAll('.dsvg .omk').length")
        check('partly cleared omloc → 1 mass left', n0==2 and n1==1 and await pg.evaluate("document.querySelectorAll('.dor').length")==1)
        await pg.evaluate("document.querySelectorAll('.dtx').forEach(d=>d.open=true)");await pg.fill('input[data-pe="omloc"]','');await pg.press('input[data-pe="omloc"]','Tab');await pg.evaluate("document.querySelectorAll('.dtx').forEach(d=>d.open=true)");await pg.fill('input[data-pe="dperio"]','');await pg.press('input[data-pe="dperio"]','Tab');await pg.wait_for_timeout(300)
        check('cleared fields → marks gone', await pg.evaluate("document.querySelectorAll('.omk,.dor,.dpr,.dsx .pbl,.dsvg .pdb').length")==0)
        png2=await pg.evaluate("(()=>{let o;const f=svgOut;svgOut=(s,w,h)=>{o=s};dentPng(find('checkup','c1'),false);svgOut=f;return o||''})()")
        check('cleared → not in png', '잇몸 · 뼈' not in png2 and 'class="omk' not in png2)
        # 치아 누를 때 아래 칸이 안 움직임 (넓은 화면)
        await pg.set_viewport_size({'width':1920,'height':1000});await pg.wait_for_timeout(300)
        y0=await pg.evaluate("document.querySelector('.dbot').getBoundingClientRect().top+scrollY")
        await pg.evaluate("document.querySelector('.dsvg .dt[data-n=\"307\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))");await pg.wait_for_timeout(200)
        y1=await pg.evaluate("document.querySelector('.dbot').getBoundingClientRect().top+scrollY")
        check('layout stable on tooth tap', abs(y0-y1)<2)
        await pg.evaluate("document.querySelector('.dsvg .dt[data-n=\"307\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))");await pg.wait_for_timeout(200)
        await pg.set_viewport_size({'width':1180,'height':820});await pg.wait_for_timeout(300)
        # 보호자 그림
        await pg.evaluate("navigator.clipboard.writeText('x')");await pg.click('[data-act="dentpngc"]');await pg.wait_for_timeout(1500)
        sz=await pg.evaluate("(async()=>{const it=await navigator.clipboard.read();const b=await it[0].getType('image/png');return b.size})()")
        print('png bytes',sz);check('guardian png copied', sz>30000)
        await pg.screenshot(path='/tmp/dl/int/t_tablet.png')
        # 폰: 반쪽 그림 두 줄
        await pg.set_viewport_size({'width':390,'height':844});await pg.wait_for_timeout(300)
        check('phone halves', await pg.evaluate("getComputedStyle(document.querySelector('.dsx .dfull')).display==='none' && getComputedStyle(document.querySelector('.dsx .dhalf')).display==='block'"))
        await pg.screenshot(path='/tmp/dl/int/t_phone.png',full_page=True)
        print('errs',errs);check('no page errors', not errs)
        print('ALL OK' if not bad else 'FAIL '+str(bad))
asyncio.run(main())
