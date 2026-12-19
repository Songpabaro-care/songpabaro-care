# 🖥 서버 PC 사진 보관 점검 화면: 점검 요청을 보내고, 서버 PC 답(가짜)을 보기 쉽게 보여주는지 (http.server 8123 후 실행)
import asyncio,sys,json,re
from playwright.async_api import async_playwright
bad=[]
def chk(l,c):
    print('OK ' if c else 'BAD',l)
    if not c: bad.append(l)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':900,'height':1200});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        st={'reply':None,'req':None,'del':0}
        async def h(route):
            r=route.request;u=r.url
            if '/labreq/st-' in u:
                if r.method=='PUT': st['req']=u;return await route.fulfill(status=200,content_type='application/json',body='{}')
                st['del']+=1;return await route.fulfill(status=200,body='null')
            if '/labx/' in u and '/st-' in u:
                if r.method=='DELETE': st['del']+=1;return await route.fulfill(status=200,body='null')
                return await route.fulfill(status=200,content_type='application/json',body=json.dumps(st['reply']))
            await route.abort()
        await pg.route(re.compile(r'^https://.*firebasedatabase.*'),h)
        await pg.goto('http://localhost:8123/index.html');await pg.wait_for_timeout(800)
        await pg.evaluate("S.code='svtest'")
        st['reply']={'t':1700000000000,'n':12,'mb':3,'newest':'12-12 09:10','last':'12-12 09:10','lerr':'','share':'ok','shp':'\\\\\\\\pc\\\\Public','free':80,'watch':'ok','up':125,'ver':'12-12 08:00','hrs':24,'vn':0,'vmb':0,'py':'Python 3.11'}
        await pg.evaluate("svRun()");await pg.wait_for_timeout(2800)
        t=await pg.inner_text('#sv')
        chk('점검 요청을 방에 보냄',bool(st['req']) and '/rooms/svtest/labreq/st-' in st['req'])
        chk('사진 장수·마지막 저장·공용 폴더·자동 재시작이 보임','12장' in t and '12-12 09:10' in t and '공용 폴더에 쓸 수 있어요' in t and '등록돼 있어요' in t)
        chk('다 정상이면 ⚠ 없음','⚠' not in t)
        chk('받은 답과 요청은 지움',st['del']>=1)
        st['reply']={'t':1700000000000,'n':0,'mb':0,'newest':'','last':'','lerr':'12-12 09:11 접근 거부','share':'fail: 네트워크 경로를 찾을 수 없음','shp':'x','free':1,'watch':'fail: 액세스가 거부되었습니다','up':3,'ver':'','hrs':24}
        await pg.evaluate("svRun()");await pg.wait_for_timeout(2800)
        t=await pg.inner_text('#sv')
        chk('문제는 ⚠ 로 이유와 함께 보임','⚠' in t and '마지막 저장 실패' in t and '공용 폴더에 쓸 수 없어요' in t and '디스크 여유 1GB' in t and 'install.bat' in t)
        print('errors',errs,'bad',len(bad));await b.close()
        sys.exit(0 if not bad and not errs else 1)
asyncio.run(main())
