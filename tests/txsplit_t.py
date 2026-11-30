import re,asyncio,json,time
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
async def main():
    t=int(time.time()*1000)
    T=lambda i,n,ev,m,last=None:{"id":i,"name":n,"every":ev,"due":t+m*60000,"h":[],**({"last":{"t":t-600000}} if last else {})}
    pts={}
    for i,(nm,cat_,tasks) in enumerate([
      ("초코","입원",[T("a","세파졸린 IV 0.7mL (22mg/kg BID)",12,-40)]),
      ("나비","입원",[T("b","경구약 PO · 식후 (SID)",24,20)]),
      ("보리","입원",[T("c","경구약 PO (SID)",24,60*20,1)]),
      ("몽이","입원",[T("d","파모티딘 IV 0.5mL (1mg/kg BID)",12,90)]),
      ("두부","호텔",[T("e","경구약 PO · 식전 (BID)",12,-10)]),
      ("콩이","호텔",[T("f","식이 급여",24,60*20,1)])]):
        pts["p%d"%i]={"id":"p%d"%i,"name":nm,"species":"dog","sex":"Female, Spayed","bw":"4.2","breed":"말티즈","category":cat_,"adm":"2026-11-30","logs":[],"tasks":tasks}
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":pts}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':1280,'height':800})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/repo/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("scrOpen('tx',true)");await pg.wait_for_timeout(800)
        order=await pg.evaluate("[...document.querySelectorAll('#scr .txsec')].map(s=>[...s.querySelectorAll('.txc b')].map(b=>b.textContent.trim()+([...b.closest('.txc').classList].includes('fin')?'(끝)':'')))")
        print('순서',order)
        h0=await pg.evaluate("$('#txI').getBoundingClientRect().height")
        await pg.screenshot(path='/home/claude/tx1.png')
        bx=await pg.locator('#scr .txsplit').bounding_box()
        await pg.mouse.move(bx['x']+50,bx['y']+4);await pg.mouse.down();await pg.mouse.move(bx['x']+50,bx['y']+150,steps=8);await pg.mouse.up();await pg.wait_for_timeout(300)
        h1=await pg.evaluate("$('#txI').getBoundingClientRect().height");print('끌기 전후 입원 높이',round(h0),round(h1),'저장',await pg.evaluate("qls('txsplit')"))
        await pg.evaluate("qRender()");await pg.wait_for_timeout(200);print('다시 그려도 유지',round(await pg.evaluate("$('#txI').getBoundingClientRect().height")))
        await pg.screenshot(path='/home/claude/tx2.png')
        print('errors',errs);await b.close()
asyncio.run(main())
