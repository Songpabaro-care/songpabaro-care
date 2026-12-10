# 💧 들어간 양·나온 양: 환축 카드 상자(24시간 · 수액 속도 추정 + 먹인 양 / 소변 패드 무게 → mL/kg/h) · 1 미만 빨강 · 현황판 이름 칸 띠 · 체중 입원 대비 % (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/io_t.py [--shots]
import json,re,asyncio,time,sys
exec(open('tests/vitalert_t.py',encoding='utf-8').read().split('now=int(time.time()*1000)')[0].split('\n',2)[2])
now=int(time.time()*1000);H=3600000
DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"처치실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
 "h1":{"id":"h1","name":"초코","chartNo":"1","species":"dog","bw":"5","bw0":"5.3","category":"입원","logs":[],"tasks":[
   {"id":"f1","name":"💧 수액 확인 · 하트만 500 mL 10mL/h","every":2,"due":now+H,"c":now-6*H,"fl":{"bag":500,"mlh":10,"st":now-6*H,"left":500}}],
   "io":[{"id":"i0","t":now-4*H,"k":"uo","ml":40,"h":4,"src":"패드","by":"김"}]}}}}})
ok=True
def check(n,c,info=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
SHOTS='--shots' in sys.argv
R='/rooms/songpa-baro-care/care_patients/h1/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1180,'height':820},device_scale_factor=2 if SHOTS else 1)
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("S.sel.care='h1';render()");await pg.wait_for_timeout(400)
        c=await pg.evaluate("(document.querySelector('.ioc')||{}).innerText||''")
        check('카드 상자: 들어감 60 (수액 10mL/h × 6시간 추정)', '60 mL' in c and '수액 60' in c, c.replace('\n',' | '))
        check('최근 소변 40mL/5kg/4h = 2 mL/kg/h', '2 mL/kg/h' in c, '')
        check('체중 입원 대비 -5.7% 빨강', '-5.7%' in c and await pg.evaluate("!!document.querySelector('.iog .r')"))
        await pg.evaluate("document.querySelector('.ioc [data-act=ioopen][data-v=uo]').click()");await pg.wait_for_timeout(300)
        h=await pg.evaluate("document.getElementById('ioH').value")
        check('몇 시간: 지난 기록부터 자동 (4)', h=='4', h)
        await pg.fill('#ioA','30');await pg.fill('#ioB','45');await pg.wait_for_timeout(200)
        pv=await pg.evaluate("[document.getElementById('ioPv').textContent,document.getElementById('ioPv').className]")
        check('패드 30g→45g = 15mL · 0.8 mL/kg/h 빨강 미리보기', '15 mL' in pv[0] and '0.8 mL/kg/h' in pv[0] and 'r' in pv[1].split(), pv)
        await pg.evaluate("document.querySelector('#ioS [data-act=iosave]').click()");await pg.wait_for_timeout(1200)
        io=get(R+'io') or []
        check('저장 (다른 기기도)', len(io)==2 and io[-1]['ml']==15 and io[-1]['h']==4 and io[-1]['src']=='패드', io[-1] if io else None)
        lg=(get(R+'logs') or [{}])[0].get('text','')
        check('케어 기록 한 줄', lg.startswith('💧 소변 15mL / 4시간 = 0.8 mL/kg/h'), lg)
        c=await pg.evaluate("(document.querySelector('.ioc')||{}).innerText||''")
        check('카드: 나옴 55 mL · 최근 0.8 · 핍뇨 의심', '55 mL' in c and '0.8 mL/kg/h' in c and '핍뇨' in c, c.replace('\n',' | '))
        await pg.evaluate("document.querySelector('.ioc [data-act=ioopen][data-v=in]').click()");await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('#ioS [data-act=ioik][data-v=유동식]').click()");await pg.wait_for_timeout(200)
        await pg.fill('#ioV','20');await pg.evaluate("document.querySelector('#ioS [data-act=iosave]').click()");await pg.wait_for_timeout(1000)
        c=await pg.evaluate("(document.querySelector('.ioc')||{}).innerText||''")
        check('들어간 양 유동식 20 → 합 80', '80 mL' in c and '먹임·기타 20' in c, c.replace('\n',' | '))
        if SHOTS: await pg.screenshot(path='/tmp/io_1.png')
        band=await pg.evaluate("ioBand(find('care','h1'))")
        check('현황판·타일 띠: 💧 소변 0.8 빨강', 'iob r' in band and '0.8' in band, band)
        await pg.evaluate("scrOpen('tx')");await pg.wait_for_timeout(800)
        check('처치 현황판 이름 칸에 띠', await pg.evaluate("!!document.querySelector('.iob')"))
        if SHOTS: await pg.screenshot(path='/tmp/io_2.png')
        check('errors []', not errs, errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED')
asyncio.run(main())
