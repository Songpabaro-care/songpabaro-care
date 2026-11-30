import re,asyncio,json,time
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},"rooms":{"songpa-baro-care":{}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':900,'height':900})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/repo/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        h=await pg.evaluate("""(()=>{const T=(id,n,ev,m)=>({id,name:n,every:ev,due:Date.now()+m*6e4,h:[]});S.p.care=[
          {id:'h1',name:'초코',species:'dog',breed:'토이푸들 (Toy Poodle)',sex:'Female, Spayed',bw:'3.4',category:'입원',tasks:[T('a',rxName({n:'세파졸린',d:22,c:100,f:'BID',r:'IV',i:0},{ml:0.7}),12,20)]},
          {id:'h2',name:'나비',species:'cat',breed:'코리안 숏헤어',sex:'Male(중성화)',bw:'4.8',category:'입원',tasks:[T('b','경구약 PO · 식후 (SID)',24,-30)]},
          {id:'h3',name:'두부',species:'dog',breed:'비숑 프리제',sex:'Male',bw:'6.1',category:'호텔',tasks:[T('c','경구약 PO · 식전 (BID)',12,90)]},
          {id:'h4',name:'아주긴이름의강아지',species:'dog',breed:'아메리칸 스태퍼드셔 테리어',sex:'Female',bw:'25.5',category:'호텔',tasks:[T('d','식이 급여',6,200)]}];return txBoard()})()""")
        print(re.findall(r'class="txs"[^>]*>([^<]*)',h)); print(re.findall(r'>(🏥 입원 \d+|🏨 호텔 \d+)<',h))
        await pg.set_content('<html><head>'+await pg.evaluate("document.head.innerHTML")+'</head><body style="padding:10px;width:860px">'+h+'</body></html>');await pg.screenshot(path='/home/claude/board2.png')
        print('errors',errs);await b.close()
asyncio.run(main())
