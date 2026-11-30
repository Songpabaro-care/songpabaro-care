import re,asyncio,json,time
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},"rooms":{"songpa-baro-care":{}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':900,'height':900})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/repo/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        r=await pg.evaluate("""(()=>{const d0=new Date();d0.setHours(0,0,0,0);const T=d0.getTime(),D=864e5,H=36e5,f=a=>a.map(x=>((x-T)/H).toFixed(1));
         const sidY={every:24,due:T-D+9*H,c:T-2*D,h:[]}, sidT={every:24,due:T+9*H,c:T-D,h:[{due:T-D+9*H,t:T-D+9*H}]}, tidY={every:8,due:T-D+10*H,c:T-2*D,h:[]}, one={every:0,due:T+15*H,h:[]};
         return {'SID 어제 안함→오늘':f(tOccur(sidY,T)),'SID 어제 안함→내일':f(tOccur(sidY,T+D)),'SID 오늘→오늘':f(tOccur(sidT,T)),'SID 오늘→내일':f(tOccur(sidT,T+D)),'SID 오늘→모레':f(tOccur(sidT,T+2*D)),'SID 오늘→어제(기록)':f(tOccur(sidT,T-D)),'TID 어제→오늘':f(tOccur(tidY,T)),'1회→내일':f(tOccur(one,T+D))}})()""")
        for k,v in r.items(): print(k,v)
        t=int(time.time()*1000)
        h=await pg.evaluate("""(()=>{S.p.care=[{id:'h1',name:'초코',category:'입원',tasks:[{id:'a',name:rxName({n:'세파졸린',d:22,c:100,f:'BID',r:'IV',i:0},{ml:1.1}),every:12,due:Date.now()+36e5,h:[]},{id:'b',name:rxName({n:'메트로니다졸',d:15,c:5,f:'BID',r:'IV',i:60},{ml:15}),every:12,due:Date.now()+36e5,h:[]},{id:'c',name:'경구약 PO · 식후 (SID)',every:24,due:Date.now()+36e5,h:[]}]}];return txBoard()})()""")
        await pg.set_content('<html><head>'+await pg.evaluate("document.head.innerHTML")+'</head><body style="padding:10px;width:700px">'+h+'</body></html>');await pg.screenshot(path='/home/claude/board_dose.png')
        print('errors',errs);await b.close()
asyncio.run(main())
