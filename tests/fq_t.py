import re,asyncio,json,time
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
HTML=open('index.html',encoding='utf-8').read()
async def page(route):
    if route.request.method=="HEAD": return await route.fulfill(status=200,headers={"etag":'"a"'},body="")
    await route.fulfill(status=200,headers={"content-type":"text/html; charset=utf-8"},body=HTML)
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"1진료실 PC","ok":True}},"rooms":{"songpa-baro-care":{"quick":{"q1":{"text":"다음 약 해서 가면 돼요","t":1}},"care_patients":{
      "a":{"id":"a","name":"용꾸","species":"dog","category":"입원","logs":[]},"b":{"id":"b","name":"두부","species":"dog","category":"호텔","logs":[]},"c":{"id":"c","name":"나비","species":"cat","category":"외래","logs":[]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1280,'height':800},service_workers='block')
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)+' @ '+str(e.stack)[:300]))
        await pg.route(re.compile(r'^https://songpabaro-care\.github\.io/songpabaro-care/(index\.html)?(\?.*)?$'),page)
        await pg.route(re.compile(r'^https?://(?!songpabaro-care\.github\.io)'),handle)
        await pg.goto('https://songpabaro-care.github.io/songpabaro-care/',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("qls('fchat','1');qls('fcmin','0');fcShow()");await pg.wait_for_timeout(300)
        await pg.click('#fcQB');await pg.wait_for_timeout(200)
        print('환축 칩',await pg.evaluate("[...document.querySelectorAll('#fcQ [data-fq=pat]')].map(b=>b.textContent.trim())"))
        await pg.click('#fcQ [data-fq=pat][data-v=a]');await pg.wait_for_timeout(150);await pg.screenshot(path='/home/claude/fq0.png');await pg.click('#fcQ [data-fq=edit]')
        await pg.fill('#fcQ [data-fqt]','보호자분 면회 오셨어요');await pg.click('#fcQ [data-fq=sc][data-v=all]');await pg.click('#fcQ [data-fq=save]');await pg.wait_for_timeout(500)
        print('저장(모든 기기)',[v['text'] for v in DB['rooms']['songpa-baro-care']['quick'].values()])
        await pg.screenshot(path='/home/claude/fq1.png')
        await pg.click('#fcQ [data-fq=edit]');await pg.click('#fcQ [data-fq=use] >> nth=1');await pg.wait_for_timeout(200)
        print('입력칸',await pg.evaluate("$('#fcT').value"),'패널 닫힘',await pg.evaluate("$('#fcQ').hidden"))
        # 채팅 화면
        await pg.evaluate("$('#fcT').value='';scrOpen('chat',true)");await pg.wait_for_timeout(600)
        await pg.click('#scr [data-act=fqopen]');await pg.wait_for_timeout(200)
        await pg.click('#qQ [data-fq=pat][data-v=b]');await pg.evaluate("qRender()");await pg.wait_for_timeout(200)
        await pg.screenshot(path='/home/claude/fq3.png');print('다시 그려도 열림',await pg.evaluate("!$('#qQ').hidden"))
        await pg.click('#qQ [data-fq=use] >> nth=0');await pg.wait_for_timeout(200)
        print('채팅 화면 입력칸',await pg.evaluate("$('#qtxt').value"))
        await pg.screenshot(path='/home/claude/fq2.png')
        # 항상 위 창(PIP)
        await pg.evaluate("$('#scr').classList.remove('open');Q.view=null;fcShow()");await pg.wait_for_timeout(300)
        await pg.click('#fcPip',force=True);await pg.wait_for_timeout(800)
        pips=[x for x in ctx.pages if x!=pg];print('PIP 창',len(pips))
        if pips:
            w=pips[0];await w.click('#fcQB');await w.wait_for_timeout(200);await w.click('#fcQ [data-fq=pat][data-v=c]');await w.click('#fcQ [data-fq=use] >> nth=0');await w.wait_for_timeout(200)
            print('PIP 입력칸',await w.evaluate("document.getElementById('fcT').value"))
        print('errors',errs);await b.close()
asyncio.run(main())
