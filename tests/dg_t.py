# 🩺 동기화 진단 화면: 이 기기와 서버의 처치·오늘 완료 수를 나란히 보여주고, 다르면 ⚠ 표시 (가짜 서버, http.server 8123 후 실행)
import asyncio,sys,json,re
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':900,'height':1200});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        srv={}
        async def h(route):
            u=route.request.url
            m=re.search(r'/care_patients/([^/]+)/(tasks|logs)\.json',u)
            if m: return await route.fulfill(status=200,content_type='application/json',body=json.dumps(srv.get(m.group(2))))
            await route.abort()
        await pg.route(re.compile(r'^https://.*firebasedatabase.*'),h)
        await pg.goto('http://localhost:8123/index.html');await pg.wait_for_timeout(800)
        await pg.evaluate("""()=>{S.code='dgtest';S.p.care=[{id:'c1',name:'쿠키',chartNo:'9',tasks:[{id:'a',name:'x',every:4,due:1},{id:'b',name:'y',every:4,due:1}],logs:[{id:'l',d:todayStr(),time:'1',text:'✓ x'}]}];dgRun()}""")
        srv['tasks']=None;srv['logs']=None
        await pg.wait_for_timeout(1500)
        t=await pg.inner_text('#dg')
        print(t.replace('\n',' | ')[:400])
        ok1='⚠ 다름' in t and '2 / 0' in t
        print('서버에 없으면 다름 표시',ok1)
        srv['tasks']=[{'id':'a'},{'id':'b'}];srv['logs']=[{'id':'l','d':await pg.evaluate('todayStr()'),'text':'✓ x'}]
        await pg.evaluate("dgRun()");await pg.wait_for_timeout(1500)
        t=await pg.inner_text('#dg');ok2='모두 서버와 같아요' in t
        print('같으면 같다고 표시',ok2,'errors',errs);await b.close()
        sys.exit(0 if ok1 and ok2 and not errs else 1)
asyncio.run(main())
