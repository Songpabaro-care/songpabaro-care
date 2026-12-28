# 📸 연속 촬영 카메라 검은 화면 방지(화면이 검으면 낮은 단계로 내려감 · 동시 열기 한 번만 · 앱 나갔다 오면 다시 켜짐 · 셔터가 안 먹을 때 안내) · 화질이 낮게 굳지 않음(다시 켜면 높은 화질부터 · 렌즈를 가린 것은 카메라 탓이 아님 · 화면이 안 들어와도 멈추지 않음 · 저장 200KB) + 상단 ⏰ 현황 버튼 → 처치 현황판 칸 보기
# `python3 -m http.server 8123` 후 실행
import asyncio,re,sys,json
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main(')[0];exec(src)
BLACK="""()=>{window.__gum=[];const real=navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
 navigator.mediaDevices.getUserMedia=async c=>{window.__gum.push(JSON.stringify(c));
  if(window.__nofrN>0){window.__nofrN--;const k=document.createElement('canvas');k.width=640;k.height=480;k.getContext('2d');return k.captureStream(0)}
  if(window.__blackN>0){window.__blackN--;const k=document.createElement('canvas');k.width=640;k.height=480;const g=k.getContext('2d');g.fillStyle='#000';g.fillRect(0,0,640,480);setInterval(()=>g.fillRect(0,0,640,480),100);return k.captureStream(10)}
  return real(c)}}"""
SMOOTH="""async()=>{const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d'),q=x.createLinearGradient(0,0,w,h);q.addColorStop(0,'#a98');q.addColorStop(1,'#345');x.fillStyle=q;x.fillRect(0,0,w,h);const d=x.getImageData(0,0,w,h);for(let i=0;i<d.data.length;i+=4){const v=(Math.random()-.5)*7;d.data[i]+=v;d.data[i+1]+=v;d.data[i+2]+=v}x.putImageData(d,0,0);return c},
 b=await new Promise(r=>mk(1920,1440).toBlob(r,'image/jpeg',.9)),s=await phShrink(b);return [s.w,s.h,s.kb]}"""
async def low(b,check,errs):
    # 화질이 낮게 굳지 않는지: 위 시험과 같이 돌아요(기다리는 시간이 길어서)
    ctx=await b.new_context(viewport={'width':360,'height':800},permissions=['camera']);pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2);await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded')
    await pg.wait_for_function("typeof OKD!=='undefined'&&OKD&&!!find('care','h1')",timeout=20000);await pg.evaluate(BLACK);await pg.evaluate("PH.dfail=Date.now()+1e9;phOpen('care','h1')");W="window.__gum.map(x=>(/2560|1920/.exec(x)||['0'])[0]).join()"
    # 렌즈를 가렸거나 폰을 엎어 둠: 계속 새까맘
    await pg.evaluate("window.__gum=[];window.__blackN=9;phCamOpen()");await pg.wait_for_function("$('#toast').textContent.includes('검게 나와요')",timeout=12000)
    check('계속 새까매도 1920×1080까지만 내려감 · 카메라는 켜 둔 채 렌즈가 가려졌는지 물어봄',await pg.evaluate(W)=='2560,1920' and await pg.evaluate("PHC.lv===1&&PHC.st!==null"))
    check('렌즈를 가린 것을 이 폰이 안 되는 것으로 적지 않음',await pg.evaluate("!localStorage.camHi"));await pg.evaluate("phCamClose();window.__blackN=0;window.__gum=[];phCamOpen()")
    await pg.wait_for_function("PHC.st&&$('#phCv').videoWidth>0");check('다시 켜면 높은 화질부터(예전엔 닫을 때까지 낮은 화질)',await pg.evaluate(W)=='2560' and await pg.evaluate("PHC.lv")==0);await pg.evaluate("phCamClose()")
    # 켜졌는데 화면이 한 장도 안 들어옴(예전엔 여기서 영영 멈춰 다시 켤 수도 없었음)
    await pg.evaluate("window.__gum=[];window.__nofrN=1;phCamOpen()");await pg.wait_for_function("PHC.lv===1&&PHC.st&&$('#phCv').videoWidth>0",timeout=12000)
    check('화면이 안 들어오면 다음 화질로 · 안 된 것을 적어 둠',await pg.evaluate(W)=='2560,1920' and await pg.evaluate("(localStorage.camHi||'').startsWith('1 ')"));await pg.evaluate("phCamClose();phCamOpen()")
    await pg.wait_for_function("PHC.lv===0&&!localStorage.camHi",timeout=6000);check('다음에 높은 화질이 되면 적어 둔 것을 지움',True);await pg.evaluate("phCamClose()")
    r=await pg.evaluate(SMOOTH);check('카드 사진도 200KB가 안 되면 화질을 올려 저장 · 2048보다 작은 사진은 크기 그대로(%s)'%r,r[:2]==[1920,1440] and 200<=r[2]<600);await ctx.close()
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
        LOW=asyncio.ensure_future(low(b,check,errs));ctx=await b.new_context(viewport={'width':360,'height':800},permissions=['camera'])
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
        check('돌아올 때는 다시 높은 화질부터',await pg.evaluate("PHC.lv===0&&window.__gum[window.__gum.length-1].includes('2560')"));check('돌아오면 다시 켜져 화면이 나옴',await pg.evaluate("PHC.st!==null && $('#phCv').videoWidth>0 && !phCamBlack($('#phCv'))"))
        # 셔터는 켜진 뒤 정상
        n0=len(SRV['files'].get('12345',{}))
        await pg.evaluate("phCamShot()");await pg.wait_for_timeout(2500)
        check('셔터 → 서버 PC로 1장',len(SRV['files'].get('12345',{}))==n0+1)
        await pg.evaluate("phCamClose()")
        # 열려 있다가 닫은 뒤 앱에 돌아와도 카메라가 다시 켜지지 않음
        await pg.evaluate("Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'));Object.defineProperty(document,'hidden',{value:false,configurable:true});document.dispatchEvent(new Event('visibilitychange'))");await pg.wait_for_timeout(800)
        check('완료한 뒤에는 돌아와도 안 켜짐',await pg.evaluate("PHC.st===null"))
        await LOW;await b.close()
        print('errors',errs)
        sys.exit(0 if ok and not errs else 1)
asyncio.run(main())
