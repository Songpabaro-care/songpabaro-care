# 🗄 지난 요검사 불러오기: 서버 PC 보관소 답(가짜)에서 옛 요검사 결과만 골라 목록에 합치는지 (http.server 8123 후 실행)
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
        st={'reply':None,'req':None}
        async def h(route):
            r=route.request;u=r.url
            if '/labreq/' in u:
                if r.method=='PUT': st['req']=json.loads(r.post_data or '{}');return await route.fulfill(status=200,content_type='application/json',body='{}')
                return await route.fulfill(status=200,body='null')
            if '/labx/' in u:
                if r.method=='DELETE': return await route.fulfill(status=200,body='null')
                return await route.fulfill(status=200,content_type='application/json',body=json.dumps(st['reply']))
            await route.abort()
        await pg.route(re.compile(r'^https://.*firebasedatabase.*'),h)
        await pg.goto('http://localhost:8123/index.html');await pg.wait_for_timeout(800)
        now=await pg.evaluate("Date.now()")
        st['reply']={'t':now,'n':3,'h':{
          'URINE@%d'%(now-9*86400000):{'t':now-9*86400000,'u':'fluidlab · 2026-12-03','items':{'USG':'1.030','U-RBC':'8'}},
          'URINE@%d'%(now-30*86400000):{'t':now-30*86400000,'u':'fluidlab · 2026-11-12','items':{'USG':'1.025'}},
          'NX700@%d'%(now-5*86400000):{'t':now-5*86400000,'u':'NX700','items':{'ALT':'40'}}}}
        await pg.evaluate("""()=>{S.code='uatest';S.p.checkup=[{id:'u1',name:'콩이',chartNo:'0777',species:'dog',category:'검진'}];S.live={checkup:true};ST.config={v:{lab:{mode:'use'}},got:true};ST.labv={v:{},got:true}}""")
        chk('처음엔 지난 결과가 없음',await pg.evaluate("uaList(find('checkup','u1')).length===0"))
        chk('요검사 칸에 불러오기 단추가 있음',await pg.evaluate("uaInline(find('checkup','u1')).includes('data-act=\"uaold\"')"))
        await pg.evaluate("uaOldLoad('u1')");await pg.wait_for_timeout(2800)
        chk('번호로 요청을 보냄',bool(st['req']) and st['req'].get('by')=='지난 요검사')
        n=await pg.evaluate("uaList(find('checkup','u1')).length")
        chk('요검사 2건만 합쳐짐(혈액 수치는 제외) %d'%n,n==2)
        chk('최신순으로 정렬',await pg.evaluate("(()=>{const L=uaList(find('checkup','u1'));return L[0].t>L[1].t&&L[0].items.USG==='1.030'})()"))
        chk('이제 화면에 지난 결과가 보임',await pg.evaluate("uaInline(find('checkup','u1')).includes('모두 2건')"))
        await pg.evaluate("ST.labv.v={'777':{'URINE':{t:%d,u:'fluidlab · 오늘',items:{USG:'1.040'}}}}"%now)
        chk('방의 새 결과와 합쳐져 3건',await pg.evaluate("uaList(find('checkup','u1')).length===3"))
        print('errors',errs,'bad',len(bad));await b.close()
        sys.exit(0 if not bad and not errs else 1)
asyncio.run(main())
