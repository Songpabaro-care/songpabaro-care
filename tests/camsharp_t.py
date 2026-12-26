# ✨ 선명(케어 사진 cam.html): 버튼이 사라지지 않음 · 여러 장면 중 또렷한 것 · 폰 사진 기능이 멈추거나 흐리거나 어두우면 장면으로 · 멈춘 화면을 또 찍지 않음 · 두 번 안 되면 장면만
# `python3 -m http.server 8123` 후 실행 · 가짜 폰(lens_t.py)이라 실제 폰에서 얼마나 선명해지는지는 확인하지 못해요
import asyncio,re,sys,json
src=open('tests/lens_t.py',encoding='utf-8').read().split('\nasync def main():')[0];exec(src)
MAIN=[cam('main',0,AF,caps={'focusMode':AF,'torch':True})]
async def main():
    DB.update({"rooms":{"songpa-baro-care":{"checkup_patients":{},"care_patients":{"h1":{"id":"h1","name":"보리","chartNo":"0012346","species":"dog","cat":"입원"}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n)
        if not c: ok=False
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        async def go(ini='',**k):
            c=await b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);c.set_default_timeout(9000)
            await c.add_init_script(LOGIN+phone(MAIN,**k)+';'+ini);await c.route(re.compile(r'https://.*(googleapis|firebasedatabase|photo\.baroah)'),handle2)
            g=await c.new_page();g.on('pageerror',lambda e:errs.append(str(e)));await g.goto('http://127.0.0.1:8123/cam.html')
            await g.wait_for_function("!!CAM.st&&$('#v').videoWidth>0");await g.wait_for_timeout(200);return c,g
        async def shot(g,n): await g.click('#shot');await g.wait_for_function(f"Q.length==={n}&&!CAM.busy",timeout=12000)
        # 사진 크기와 또렷한 정도, 가짜 폰 화면의 바탕색 [r,g,b]가 차지하는 정도
        see=lambda g,i,c=(0,0,0):g.evaluate("""async([i,c])=>{const m=await createImageBitmap(Q[i].b),k=fit(m,m.width,m.height,1),q=look(k),d=k.getContext('2d').getImageData(0,0,k.width,k.height).data;let n=0,a=0;for(let j=0;j<d.length;j+=400){a++;if(c.every((v,x)=>Math.abs(d[j+x]-v)<24))n++}return{w:m.width,h:m.height,s:q.s,m:q.m,c:n/a>.3}}""",[i,list(c)])
        btn="(b=>!!b&&b.getAttribute('aria-pressed')==='true'&&b.classList.contains('on'))($('[data-a=sharp]'))"
        # 잘 되는 폰
        c,g=await go();check('처음부터 ✨ 켜짐',await g.evaluate(btn))
        await g.click('#shot');await g.wait_for_timeout(40);check('찍는 동안 "잠깐 그대로" 안내',await g.evaluate("$('#ing').style.display==='block'&&$('#shot').classList.contains('w')"))
        await g.wait_for_function("Q.length===1&&!CAM.busy");r=await see(g,0);REF=r['s']
        check('폰 사진 기능으로 찍음(3000×4000 → 1200×1600)',[r['w'],r['h']]==[1200,1600] and await g.evaluate("PHONE.shots===1&&CAM.inf.how==='✨ 사진 기능'"))
        check('사진 크기를 정해 주지 않음(정하면 잘리는 폰이 있음)',await g.evaluate("PHONE.opt===undefined"))
        check('끝나면 안내가 사라짐',await g.evaluate("$('#ing').style.display==='none'&&!$('#shot').classList.contains('w')"))
        # 사진 기능이 흐리거나 어두우면 화면에서 고른 장면
        for m,n in (('blurry','흐리면'),('dark','어두우면')):
            await g.evaluate(f"PHONE.mode='{m}'");k=await g.evaluate("Q.length");await shot(g,k+1);r=await see(g,k)
            check(f'사진 기능 결과가 {n} 화면 장면을 씀',[r['w'],r['h']]==[960,1280] and r['s']>REF*.3 and r['m']>40)
        check('이런 때도 카메라는 다시 켜지 않고 ✨도 그대로',await g.evaluate("PHONE.calls.length===1&&CAM.fail===0&&"+btn));await c.close()
        # 사진이 나온 뒤에도 화면이 잠깐 멈춰 있는 폰: 새 화면이 들어올 때까지 다음 장을 안 찍음(앞 장면이 또 찍히지 않게)
        c,g=await go(thaw=700);await g.click('#shot');await g.wait_for_function("Q.length===1");await g.evaluate("PHONE.tint='#f22';CAM.sharp=false");w=await g.evaluate("CAM.busy&&PHONE.frozen")
        await g.wait_for_function("!CAM.busy");await shot(g,2);r=await see(g,1,(255,34,34));check('사진이 나온 뒤 화면이 풀릴 때까지 기다림 · 다음 장은 새 화면',w and r['c'] and await g.evaluate("PHONE.calls.length===1"));await c.close()
        # 사진 기능이 멈춤 → 사진은 담기고, 버튼은 남고, 카메라를 다시 켬
        c,g=await go("addEventListener('DOMContentLoaded',()=>{CFG.sharpMs=300})",mode='hang');await g.evaluate("PHONE.tint='#28f'");await g.wait_for_timeout(150)
        w=await g.evaluate("(async()=>{const t=performance.now();$('#shot').click();while(PHONE.calls.length<2&&performance.now()-t<6000)await sleep(20);return performance.now()-t})()");check('안 되면 기다리지 않고 바로 카메라를 다시 켬(%d ms)'%w,w<2300)
        await g.wait_for_function("Q.length===1&&!CAM.busy");r=await see(g,0,(34,136,255));check('사진 기능이 멈춰도 사진은 담김(장면)',[r['w'],r['h'],r['c']]==[960,1280,True])
        check('멈춘 뒤에도 ✨ 버튼이 그대로 켜져 있음',await g.evaluate("CAM.sharp===true&&"+btn) and await g.evaluate("localStorage.camSharp===undefined"))
        await g.wait_for_function("PHONE.calls.length===2&&!!CAM.st&&!PHONE.frozen");check('멈춘 화면은 카메라를 다시 켜서 풀어 줌 · 이유 알림',await g.evaluate("$('#toast').textContent.includes('다시 켤게요')"))
        await g.evaluate("PHONE.mode='ok';PHONE.tint='#f22'");await g.wait_for_timeout(300);await shot(g,2);r=await see(g,1,(255,34,34))
        check('다음 장은 ✨를 다시 써 봄 · 새 화면이 찍힘',r['c'] and [r['w'],r['h']]==[1200,1600] and await g.evaluate("PHONE.shots===2&&CAM.fail===0"));await c.close()
        # 두 번 잇달아 안 되면 이번에는 장면만(매번 기다리지 않게), ✨를 껐다 켜면 다시 시도
        c,g=await go(mode='reject');await shot(g,1);await g.wait_for_function("PHONE.calls.length===2&&!!CAM.st");await g.wait_for_timeout(250);await shot(g,2);await g.wait_for_function("PHONE.calls.length===3&&!!CAM.st");await g.wait_for_timeout(250)
        check('두 번 안 되면 알림',await g.evaluate("$('#toast').textContent.includes('가장 또렷한')"));await shot(g,3)
        check('세 번째부터 사진 기능을 안 쓰고 카메라도 안 껐다 켬 · ✨는 그대로',await g.evaluate("PHONE.shots===2&&PHONE.calls.length===3&&CAM.inf.how==='✨ 장면 고르기(이 폰은 사진 기능이 안 돼서)'&&"+btn))
        re_=lambda n:g.wait_for_function(f"!!CAM.st&&$('#v').videoWidth>0&&Q.length==={n}")
        await g.reload();await re_(3);await g.wait_for_timeout(200);await shot(g,4);check('앱을 다시 열어도 기억해서 첫 장부터 안 기다림 · ✨는 그대로',await g.evaluate("PHONE.shots===0&&PHONE.calls.length===1&&CAM.inf.how.includes('이 폰은')&&"+btn))
        await g.click('[data-a=sharp]');await g.click('[data-a=sharp]');await g.evaluate("PHONE.mode='ok'");await shot(g,5);check('✨를 껐다 켜면 사진 기능을 다시 써 봄',await g.evaluate("PHONE.shots===1&&CAM.inf.how==='✨ 사진 기능'&&!+localStorage.camPic"))
        await g.evaluate("localStorage.camPic=Date.now()-7*864e5+6e4");await g.reload();await re_(5);await g.wait_for_timeout(200);await shot(g,6);w=await g.evaluate("PHONE.shots")
        await g.evaluate("localStorage.camPic=Date.now()-7*864e5-1");await g.reload();await re_(6);await g.wait_for_timeout(200);await shot(g,7);check('기억은 7일 · 지나면 다시 써 봄',[w,await g.evaluate("PHONE.shots")]==[0,1]);await c.close()
        # 사진 기능이 없는 폰: 버튼은 있고, 누른 순간 흔들렸어도 또렷한 장면을 고름
        c,g=await go(noic=True);check('사진 기능이 없는 폰에도 ✨ 버튼',await g.evaluate("!window.ImageCapture&&"+btn))
        SHAKE="(()=>{PHONE.blur=70;return new Promise(r=>setTimeout(()=>{setTimeout(()=>{PHONE.blur=0},90);$('#shot').click();r()},250))})()"
        await g.evaluate(SHAKE);await g.wait_for_function("Q.length===1&&!CAM.busy");r=await see(g,0)
        await g.click('[data-a=sharp]');await g.evaluate(SHAKE);await g.wait_for_function("Q.length===2&&!CAM.busy");q=await see(g,1);await g.wait_for_timeout(300);await shot(g,3);z=await see(g,2)
        print('   또렷한 정도: ✨ %.3f · ✨ 끔(흔들림) %.3f · 안 흔들림 %.3f'%(r['s'],q['s'],z['s']))
        check('누른 순간 흔들려도 ✨는 또렷한 장면을 고름',r['s']>z['s']*.8 and q['s']<z['s']*.5)
        check('✨를 끄면 기억',await g.evaluate("localStorage.camSharp==='0'"));await g.reload();await g.wait_for_function("!!CAM.st&&$('#v').videoWidth>0");check('다음에 열어도 버튼은 있고 꺼진 채',await g.evaluate("$('[data-a=sharp]').getAttribute('aria-pressed')==='false'"));await c.close()
        # ✨ 끔 = 누른 순간 한 장면만 · 플래시를 켠 채로는 사진 기능을 안 씀
        c,g=await go();await g.click('[data-a=sharp]');t=await g.evaluate("(async()=>{const t=performance.now();await shot();return performance.now()-t})()");check('✨ 끄면 기다림 없이 한 장(%d ms)'%t,t<250 and await g.evaluate("PHONE.shots===0&&CAM.inf.how==='빠른 촬영'"))
        await g.click('[data-a=sharp]');await g.click('[data-a=torch]');await shot(g,2);check('🔦 켠 채로는 장면 고르기만',await g.evaluate("PHONE.shots===0&&CAM.inf.how==='✨ 장면 고르기'&&CAM.torch"));await c.close()
        # 다시 켜도 확대가 그대로
        c,g=await go("addEventListener('DOMContentLoaded',()=>{CFG.sharpMs=200})",mode='hang');await g.click('[data-z="2"]');await shot(g,1);await g.wait_for_function("PHONE.calls.length===2&&!!CAM.st&&$('#msg').style.display==='none'")
        check('카메라를 다시 켜도 2× 그대로',await g.evaluate("CAM.z===2&&$('[data-z=\"2\"]').classList.contains('on')&&$('#v').style.transform.includes('2')"));r=await see(g,0);check('2× 사진은 가운데만',[r['w'],r['h']]==[480,640]);await c.close()
        # 찍는 도중에 화면을 떠나도 그 사진은 남음
        c,g=await go(mode='hang');await g.click('#shot');await g.wait_for_timeout(500);await g.click('#done');await g.wait_for_function("Q.length===1&&!CAM.busy",timeout=2500)
        check('찍는 도중에 환축 고르기를 눌러도 사진이 목록에 나타남 · 카메라는 꺼진 채',await g.evaluate("document.querySelectorAll('[data-use]').length===1&&CAM.st===null&&CAM.fail===0"));await c.close()
        await b.close()
    print('errors',errs)
    print('ALL PASS' if ok and not errs else 'SOME FAILED');sys.exit(0 if ok and not errs else 1)
asyncio.run(main())
