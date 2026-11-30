import re,asyncio,json,time,sys
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
async def main():
    t=int(time.time()*1000);d=__import__('datetime');tm=d.datetime.now().replace(hour=9,minute=30,second=0,microsecond=0)+d.timedelta(days=1);due=int(tm.timestamp()*1000)
    T=lambda i,n:{"id":i,"name":n,"every":24,"due":due,"h":[{"due":due-86400000,"t":t-600000,"by":"x"}],"last":{"t":t-600000}}
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
     "a":{"id":"a","name":"용꾸","species":"dog","sex":"Male(중성화)","bw":"4.45","breed":"포메라니안 (Pomeranian)","category":"입원","logs":[],"tasks":[T("1","세파졸린 IV 0.45mL (20mg/kg SID)"),T("2","트라마돌 IV 0.18mL (2mg/kg SID)"),T("3","파모티딘 IV 1.11mL (0.5mg/kg SID)"),T("4","경구약 PO (SID)")]},
     "b":{"id":"b","name":"까불이","species":"cat","sex":"Female, Spayed","bw":"4.47","breed":"Korean Shot Hair","category":"입원","logs":[],"tasks":[T("5","세파졸린 IV 0.45mL (20mg/kg SID)"),T("6","파모티딘 IV 1.12mL (0.5mg/kg SID)"),T("7","메트로니다졸 IV 8.93mL (10mg/kg SID · 30분 주입 · 17.9mL/h)")]},
     "d":{"id":"d","name":"늦음이","species":"dog","bw":"3","category":"입원","logs":[],"tasks":[{"id":"9","name":"메트로니다졸 IV 8.93mL (10mg/kg BID · 30분 주입 · 17.9mL/h)","every":12,"due":t-3*3600000-1500000,"h":[]},{"id":"10","name":"세파졸린 IV 0.45mL (20mg/kg BID)","every":12,"due":t-25*60000,"h":[]}]},
     "c":{"id":"c","name":"두부","species":"dog","bw":"6","category":"호텔","logs":[],"tasks":[T("8","경구약 PO · 식후 (SID)")]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':1280,'height':720})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/repo/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("qls('txz','1.4');scrOpen('tx',true)");await pg.wait_for_timeout(800)
        ov=await pg.evaluate("[...document.querySelectorAll('#scr .txc')].map(c=>{const r=c.getBoundingClientRect();return [...c.querySelectorAll('*')].filter(e=>e.getBoundingClientRect().right>r.right+1).length})")
        print('카드 밖으로 넘친 요소 수',ov)
        await pg.screenshot(path='/home/claude/txlay.png')
        print('errors',errs);await b.close()
asyncio.run(main())
