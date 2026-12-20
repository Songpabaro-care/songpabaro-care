# 📸 연속 촬영 카메라 검은 화면 방지(화면이 검으면 낮은 단계로 내려감 · 동시 열기 한 번만 · 앱 나갔다 오면 다시 켜짐 · 셔터가 안 먹을 때 안내) + 상단 ⏰ 현황 버튼 → 처치 현황판 칸 보기
# `python3 -m http.server 8123` 후 실행
import asyncio,re,sys,json
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main(')[0];exec(src)
BLACK="""()=>{window.__gum=[];const real=navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
 navigator.mediaDevices.getUserMedia=async c=>{window.__gum.push(JSON.stringify(c));
  if(window.__blackN>0){window.__blackN--;const k=document.createElement('canvas');k.width=640;k.height=480;const g=k.getContext('2d');g.fillStyle='#000';g.fillRect(0,0,640,480);setInterval(()=>g.fillRect(0,0,640,480),100);return k.captureStream(10)}
  return real(c)}}"""
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"0012345","species":"dog","sex":"M"}},
      "care_patients":{"h1":{"id":"h1","name":"보리","chartNo":"0012346","species":"dog","cat":"입원"}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n)
        if not c: ok=False
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']);errs=[]
        ctx=await b.new_context(viewport={'width':360,'height':800},permissions=['camera'])
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        # ---- 현황 버튼
        check('상단 줄에 현황 버튼',await pg.evaluate("!!document.querySelector('#txBtn')"))
        r=await pg.evaluate("(()=>{const q=[...document.querySelectorAll('header .hd > *')].map(e=>e.getBoundingClientRect());return Math.max(...q.map(x=>x.right))})()")
        check('360px 폭에서 줄이 화면 밖으로 안 나감(%d)'%r,r<=361)
        await pg.evaluate("localStorage.removeItem('txgrid')");await pg.click('#txBtn');await pg.wait_for_timeout(900)
        check('누르면 처치 현황판이 열림',await pg.evaluate("Q.view==='tx' && $('#scr').classList.contains('open')"))
        check('처음엔 칸 보기로',await pg.evaluate("localStorage.getItem('txgrid')==='1'"))
        await pg.evaluate("scrClose()");await pg.evaluate("localStorage.setItem('txgrid','0')");await pg.click('#txBtn');await pg.wait_for_timeout(500)
        check('이미 정해 둔 보기 방식은 그대로 둠',await pg.evaluate("localStorage.getItem('txgrid')==='0'"))
        await pg.evaluate("scrClose()")
        # ---- 카메라
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(600)
        await pg.evaluate(BLACK);await pg.evaluate("window.__blackN=0")
        await pg.evaluate("PH.dfail=Date.now()+1e9;phOpen('checkup','c1')");await pg.wait_for_timeout(800)
        await pg.evaluate("Promise.all([phCamOpen(),phCamOpen(),phCamOpen()])");await pg.wait_for_timeout(1200)
        check('동시에 여러 번 눌러도 카메라 요청은 1번',await pg.evaluate("window.__gum.length")==1)
        await pg.evaluate("phCamClose()");await pg.wait_for_timeout(200)
        await pg.evaluate("window.__gum=[];window.__blackN=1;phCamOpen()");await pg.wait_for_timeout(1000)
        check('처음엔 검은 화면',await pg.evaluate("phCamBlack($('#phCv'))"))
        await pg.wait_for_timeout(5500)
        check('검으면 다음 단계로 내려감(요청 2번·단계 1)',await pg.evaluate("window.__gum.length")==2 and await pg.evaluate("PHC.lv")==1)
        check('내려간 뒤에는 화면이 나옴',await pg.evaluate("$('#phCv').videoWidth>0 && !phCamBlack($('#phCv'))"))
        # 앱 나갔다 오기
        await pg.evaluate("Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))");await pg.wait_for_timeout(300)
        check('앱을 나가면 카메라 꺼짐',await pg.evaluate("PHC.st===null"))
        await pg.evaluate("Object.defineProperty(document,'hidden',{value:false,configurable:true});document.dispatchEvent(new Event('visibilitychange'))");await pg.wait_for_timeout(1500)
        check('돌아오면 다시 켜져 화면이 나옴',await pg.evaluate("PHC.st!==null && $('#phCv').videoWidth>0 && !phCamBlack($('#phCv'))"))
        # 셔터는 켜진 뒤 정상
        n0=len(SRV['files'].get('12345',{}))
        await pg.evaluate("phCamShot()");await pg.wait_for_timeout(2500)
        check('셔터 → 서버 PC로 1장',len(SRV['files'].get('12345',{}))==n0+1)
        await pg.evaluate("phCamClose()")
        # 열려 있다가 닫은 뒤 앱에 돌아와도 카메라가 다시 켜지지 않음
        await pg.evaluate("Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'));Object.defineProperty(document,'hidden',{value:false,configurable:true});document.dispatchEvent(new Event('visibilitychange'))");await pg.wait_for_timeout(800)
        check('완료한 뒤에는 돌아와도 안 켜짐',await pg.evaluate("PHC.st===null"))
        await b.close()
        print('errors',errs)
        sys.exit(0 if ok and not errs else 1)
asyncio.run(main())
