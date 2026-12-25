# 🌙 자정 넘긴 처치: 어제 예정 → 자정 뒤 완료한 것이 '오늘' 복사와 처치 창 복사에 날짜를 달고 나옴 (자정 전에 끝낸 어제 것·그저께 것은 안 나옴)
import asyncio,re,json,time,os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lis_t.py'),encoding='utf-8').read()
exec(src[:src.index('async def main():')])
from playwright.async_api import async_playwright
errs=[]
def ck(n,c,x=''):
    print(('PASS ' if c else 'FAIL ')+n+('' if c else f'  ← {x}'))
    if not c: errs.append(n)
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# 기록 4줄: 오늘 것, 어제 예정·자정 뒤 완료, 어제 예정·자정 전 완료, 그저께
MK="""()=>{const p=find('care','h1'),m=new Date().setHours(0,0,0,0),day=n=>dStr(new Date(m-n*864e5+36e5*12)),mk=(ts,d,time,n)=>({id:'l'+ts+n[0],d,time,at:ts,text:`✓ ${n} · 처치: 처치실 PC`});
p.tasks=[];p.logs=[mk(Date.now(),day(0),'00:00','오늘약'),mk(m+1,day(1),'23:44','밤약'),mk(m-6e4,day(1),'22:00','어제약'),mk(m+2,day(2),'21:00','그저께약')];
return [careChart(p,careRows(p,'today','all'),'all'),tkChartTxt(p,tkToday(p)),tkToday(p).length,fmtD(day(1))]}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else '/opt/pw-browsers/chromium')
        DB.clear();DB.update({"admins":{},"devices":{"UIDtest99ZZ":{"name":"처치실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"구름","species":"cat","category":"입원","chartNo":"8985","bw":"4.2","logs":[],"tasks":[]}}}}})
        ctx=await b.new_context(locale='ko-KR',timezone_id='Asia/Seoul');pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file://'+ROOT+'/index.html?screen=clinic',wait_until='domcontentloaded');await pg.wait_for_timeout(2300)
        chart,tk,n,yd=await pg.evaluate(MK)
        for nm,t in (('차트 오늘 복사',chart),('처치 창 복사',tk)):
            ck(nm+': 오늘 것 + 자정 뒤 완료한 어제 것','오늘약' in t and '밤약' in t,t)
            ck(nm+': 자정 전에 끝낸 어제 것·그저께 것은 없음','어제약' not in t and '그저께약' not in t,t)
        ck('어제 것에는 어제 날짜가 붙음',f'[{yd}]' in chart and f'{yd} 23:44' in tk,(yd,chart,tk))
        ck('오늘 완료 개수에도 포함',n==2,n)
        await b.close()
    print('errors',errs)
    if errs: raise SystemExit(1)
    print('ALL OK')
asyncio.run(main())
