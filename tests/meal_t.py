import re,asyncio,json,time
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
async def main():
    t=int(time.time()*1000)
    tk=lambda i,n,ev:{"id":f"t{i}","name":n,"every":ev,"due":t+3600000,"h":[]}
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},
      "rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"초코","species":"dog","category":"입원","adm":"2026-11-30","logs":[],
        "tasks":[tk(1,"경구약 PO · 메트로 · 알약 1정 · 식후 (BID)",12),tk(2,"경구약 PO · 식전 (SID)",24),tk(3,"경구약 PO · 처방약 (BID)",12)]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':1280,'height':900})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/repo/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        print(await pg.evaluate("['경구약 PO · 메트로 · 알약 1정 · 식후 (BID)','경구약 PO · 식전 (SID)','경구약 PO · 사료에 섞어 (BID)','경구약 PO · 처방약 (BID)','세파졸린 식후 2.2 mL'].map(n=>[poMeal(n),txLbl(n)])"))
        h=await pg.evaluate("txBoard()")
        print('현황판 배지',re.findall(r'class="tmeal[^"]*">([^<]+)',h))
        await pg.set_content('<html><head>'+await pg.evaluate("document.head.innerHTML")+'</head><body style="padding:10px;width:700px">'+h+'</body></html>');await pg.screenshot(path='/home/claude/meal_board.png')
        await pg.goto('file:///home/claude/repo/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("S.tkId='h1';S.po={fq:'BID',at:0,m:'식후'}")
        ph=await pg.evaluate("poPanel(find('care','h1'))")
        i=ph.find('먹이는 때');j=ph.find('<details');print('먹이는 때가 details보다 앞',0<i<j, 'on 식후', 'class="on" data-act="poset" data-k="m" data-v="식후"' in ph)
        await pg.evaluate("tkOpen&&tkOpen('h1')") if await pg.evaluate("typeof tkOpen==='function'") else None
        await pg.wait_for_timeout(800)
        gh=await pg.evaluate("[...document.querySelectorAll('th.gh')].map(x=>x.textContent)")
        print('처치표 머리',gh)
        await pg.screenshot(path='/home/claude/meal_grid.png')
        print('errors',errs);await b.close()
asyncio.run(main())
