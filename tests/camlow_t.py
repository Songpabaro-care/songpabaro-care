# 📸 케어 사진(cam.html): 찍은 사진은 처음부터 모두 골라져 있어 환축만 누르면 감(전 사진·앞 묶음·돌아온 사진은 빼고 · 두 번 눌려도 안 감) + 카메라가 낮은 화질로 굳지 않음 · 저장 화질(200KB)
# `python3 -m http.server 8123` 후 실행 · 가짜 폰(lens_t.py)이라 실제 폰 화질은 확인하지 못해요
import asyncio,re,sys,json,base64
src=open('tests/lens_t.py',encoding='utf-8').read().split('\nasync def main():')[0];exec(src)
MAIN=[cam('main',0,AF)];R='songpa-baro-care'
def card(i,n,no): return {"id":i,"name":n,"chartNo":no,"species":"dog","category":"입원"}
async def main():
    DB.update({"rooms":{R:{"checkup_patients":{},"care_patients":{"h1":card("h1","보리","0012345"),"h2":card("h2","콩이","0088"),"h3":card("h3","초코","0777")}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n)
        if not c: ok=False
    F=lambda no:len(SRV['files'].get(no,{}))
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        async def go(ini='',**k):
            c=await b.new_context(viewport={'width':390,'height':800},has_touch=True,is_mobile=True);c.set_default_timeout(9000)
            await c.add_init_script(LOGIN+phone(MAIN,**k)+";addEventListener('DOMContentLoaded',()=>{CFG.gap=60;CFG.tries=20;CFG.openMs=500;CAM.sharp=false});"+ini);await c.route(re.compile(r'https://.*(googleapis|firebasedatabase|photo\.baroah)'),handle2)
            g=await c.new_page();g.on('pageerror',lambda e:errs.append(str(e)));g.on('dialog',lambda d:asyncio.ensure_future(d.accept()));await g.goto('http://127.0.0.1:8123/cam.html');return c,g
        ready=lambda g:g.wait_for_function("!!CAM.st&&$('#v').videoWidth>0&&$('#msg').style.display==='none'")
        async def shot(g,k=1):
            for _ in range(k): n=await g.evaluate("Q.length");await g.click('#shot');await g.wait_for_function(f"Q.length==={n+1}&&!CAM.busy")
        use=lambda g:g.evaluate("Q.map(x=>+x.use).join('')")
        W="PHONE.calls.map(x=>x.width?x.width.ideal:0).join()"
        toast=lambda g:g.evaluate("$('#toast').textContent")
        # ---- 처음부터 골라 두기
        c,g=await go();await ready(g);await shot(g,2);await g.click('#done');await g.wait_for_function("PT.st==='ok'")
        check('찍은 사진이 모두 골라져 있음',await use(g)=='11');await g.wait_for_function("Date.now()>LOCK");await g.click('[data-k^="보리"]');await g.wait_for_function("SENT[0]&&SENT[0].st==='ok'");check('환축만 누르면 바로 감',F('12345')==2)
        # 두 번 눌림: 고르기 화면이 막 열린 때 · 방금 보낸 때
        await g.click('[data-a=cam]');await ready(g);await shot(g,3);q=await g.evaluate("(()=>{showPick();const b=document.querySelector('[data-k^=\"콩이\"]');b.click();return[!!b,b.disabled,ASG,SENT.length,Q.length]})()");await g.wait_for_timeout(300)
        check('화면이 막 열렸을 때 눌린 환축 버튼은 안 받음(두 번 눌림)',q==[True,False,False,1,3] and await g.evaluate("SENT.length===1&&Q.length===3") and F('88')==0)
        await g.wait_for_function("Date.now()>LOCK");await g.click('[data-use="1"]');await g.click('[data-k^="콩이"]');await g.wait_for_function("SENT.length===2");k=await g.evaluate("(()=>{document.querySelector('[data-k^=\"초코\"]').click();return[Q.length,Q[0].use,ASG]})()")
        check('방금 보낸 뒤 또 눌려도 남은 사진은 안 감 · 남은 사진은 다시 골라져 있음',k==[1,True,False]);await g.wait_for_function("SENT[0].st==='ok'");check('고른 2장만 감',F('88')==2 and F('777')==0)
        await g.wait_for_function("Date.now()>LOCK");await g.click('[data-k^="초코"]');await g.wait_for_function("SENT.length===3&&SENT[0].st==='ok'");check('남은 1장은 다음 아이에게',F('777')==1)
        # 손으로 바꾼 것은 사진을 더 넣어도 그대로
        await g.click('[data-a=cam]');await ready(g);await shot(g,3);await g.click('#done');await g.click('[data-use="1"]')
        png=base64.b64decode(await g.evaluate("(()=>{const k=document.createElement('canvas');k.width=k.height=60;return k.toDataURL().split(',')[1]})()"))
        await g.set_input_files('#pk input[data-add]',{'name':'a.png','mimeType':'image/png','buffer':png});await g.wait_for_function("Q.length===4");check('뺀 사진은 앨범에서 더 가져와도 빠진 채 · 새 사진은 골라짐',await use(g)=='1011')
        await g.click('[data-a=all]');await g.click('[data-a=all]');check('전체 선택 ↔ 선택 해제',await use(g)=='0000' and await g.evaluate("[...document.querySelectorAll('[data-to]')].every(b=>b.disabled)"))
        # 앞 묶음(3분 넘게 벌어짐)·전에 찍어 둔 사진은 다른 아이일 수 있어서 안 고름
        await g.evaluate("(async()=>{for(const x of Q){x.t-=6e5;x.by=false;await keep(x)}})()");await g.click('[data-a=cam]');await ready(g);await shot(g,2);await g.click('#done');check('3분 넘게 벌어진 앞 묶음은 안 고름',await use(g)=='000011')
        await g.reload();await ready(g);await g.click('#done');check('다시 열었을 때 전에 찍어 둔 사진은 안 고름',await use(g)=='000000')
        await g.click('[data-a=cam]');await ready(g);await shot(g,1);await g.click('#done');check('바로 이어 찍어도 방금 찍은 것만 고름',await use(g)=='0000001');await c.close()
        # 사진이 많으면 환축 목록까지 내려 줌
        c,g=await go();await ready(g);await shot(g,9);await g.click('#done');await g.wait_for_function("PT.st==='ok'");await g.wait_for_timeout(100)
        T="$('#who').getBoundingClientRect().top";r=await g.evaluate(f"[{T},document.querySelector('[data-to]').getBoundingClientRect().bottom<innerHeight,document.querySelectorAll('.mini img').length]")
        check('사진이 많으면(9장) 환축 목록이 바로 보이게 내려감 · 고른 사진이 작게 보임',r[0]<400 and r[1] and r[2]==9);await g.click('.mini');await g.wait_for_function("scrollY===0");check('작은 사진을 누르면 위로 · 다시 끌려 내려가지 않음',await g.evaluate("(draw(),scrollY===0)"));await c.close()
        # ---- 카메라 화질
        c,g=await go(busy=1);await ready(g);check('잠깐 바쁜 카메라는 같은 높은 화질로 한 번 더',await g.evaluate(W)=='2560,2560' and await g.evaluate("CAM.lv===0&&!localStorage.camHi"));await c.close()
        c,g=await go(busy=4,small=True);await ready(g);check('계속 바쁘면 낮은 화질로라도 켬',await g.evaluate(W)=='2560,2560,1920,1920,0' and await g.evaluate("CAM.lv===2&&$('#v').videoWidth===480&&localStorage.camHi.startsWith('1 ')"))
        await shot(g,1);check('작게 찍히면 알리고','낮은 화질(480×640)' in await toast(g));await g.wait_for_function("CAM.lv===0&&!!CAM.st&&$('#v').videoWidth===960");await ready(g);await shot(g,1)
        r=await g.evaluate("(async()=>{const a=[];for(const x of Q){const m=await createImageBitmap(x.b);a.push(m.width)}return a})()");check('높은 화질로 다시 켜서 다음 장은 크게',r==[480,960] and await g.evaluate("!localStorage.camHi"));await c.close()
        c,g=await go(busy=4,small=True);await ready(g);V="Object.defineProperty(document,'hidden',{value:%s,configurable:true});document.dispatchEvent(new Event('visibilitychange'))"
        await g.evaluate(V%'true');await g.wait_for_timeout(100);await g.evaluate(V%'false');await g.wait_for_function("CAM.lv===0&&$('#v').videoWidth===960");check('한 번 낮게 켜졌어도 앱에 돌아오면 높은 화질부터(예전엔 닫을 때까지 낮은 화질)',True)
        await g.evaluate("PHONE.busy=4");await g.click('#done');await g.click('[data-a=cam]');await g.wait_for_function("CAM.lv===2&&$('#v').videoWidth===480");await g.click('#done');await g.click('[data-a=cam]');await g.wait_for_function("CAM.lv===0&&$('#v').videoWidth===960");check('더 찍기로 다시 켤 때도',True);await c.close()
        # 정말로 높은 화질이 안 되는 폰
        c,g=await go(noSize=True,small=True);await ready(g);n=await g.evaluate("PHONE.calls.length");await shot(g,1);await g.wait_for_function(f"PHONE.calls.length==={n+5}&&!!CAM.st");await ready(g);await shot(g,1);await g.wait_for_timeout(300)
        check('다시 켜 봐도 안 되는 폰은 찍을 때마다 껐다 켜지 않음',await g.evaluate("PHONE.calls.length")==n+5);await g.reload();await ready(g);check('두 번 잇달아 안 된 폰은 다음부터 1920부터(열 때 덜 기다림)',await g.evaluate(W)=='1920,1920,0')
        await g.evaluate("localStorage.camHi='2 '+(Date.now()-7*864e5-1)");await g.reload();await ready(g);check('7일이 지나면 가장 높은 화질을 다시 해 봄',(await g.evaluate(W)).startswith('2560'));await c.close()
        # 켜졌는데 화면이 안 들어옴
        c,g=await go(nofr=1);await ready(g);check('켜졌는데 화면이 안 나오면 다음 화질로',await g.evaluate(W)=='2560,1920' and await g.evaluate("CAM.lv===1"));await shot(g,1);check('그때도 사진이 찍힘',await g.evaluate("Q[0].b.size>9000"));await c.close()
        c,g=await go(nofr=9);await g.wait_for_function("$('#msg').textContent.includes('나오지 않아요')");check('모두 안 나오면 안내와 버튼',await g.evaluate("!!$('#msg [data-a=retry]')&&!!$('#msg input')&&CAM.st===null"));await g.evaluate("PHONE.nofr=0");await g.click('[data-a=retry]');await ready(g);check('다시 켜기',await g.evaluate("CAM.lv")==0);await c.close()
        # ---- 저장 화질: 결이 적은 사진(부드러운 바탕 + 센서 잡음)은 .82로 200KB가 안 돼요
        c,g=await go(noic=True);await ready(g)
        r=await g.evaluate("""(async()=>{const mk=(w,h,n)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d'),q=x.createLinearGradient(0,0,w,h);q.addColorStop(0,'#a98');q.addColorStop(1,'#345');x.fillStyle=q;x.fillRect(0,0,w,h);const d=x.getImageData(0,0,w,h);for(let i=0;i<d.data.length;i+=4){const v=(Math.random()-.5)*n;d.data[i]+=v;d.data[i+1]+=v;d.data[i+2]+=v}x.putImageData(d,0,0);return c},
          raw=c=>new Promise(r=>c.toBlob(b=>r(b.size/1024),'image/jpeg',.82)),o=[];for(const a of [[1600,1200,7],[1600,1200,60],[640,480,7]]){const c=mk(...a);o.push([await raw(c),(await LENS.jpg(c)).size/1024])}return o})()""")
        print('   KB(.82 → 저장):',[[round(y) for y in x] for x in r])
        check('200KB가 안 되던 사진은 화질을 올려 200KB 넘게',r[0][0]<200<=r[0][1]<600);check('이미 200KB가 넘는 사진은 그대로(괜히 커지지 않음)',r[1][0]>200 and abs(r[1][0]-r[1][1])<1);check('작게 찍힌 사진도 가장 좋은 화질까지만 올리고 저장은 됨',r[2][0]*2<r[2][1]<400)
        # 확대 안내 · 카메라 정보
        await g.click('[data-z="1"]');a=await g.evaluate("$('#tip').textContent.includes('확대하면')");await g.click('[data-z="2"]');check('화면만 키우는 확대면 화질이 떨어진다고 알림(1×에서는 안 알림)',not a and await g.evaluate("$('#tip').style.display==='block'&&$('#tip').textContent.includes('확대하면')"))
        await g.click('[data-z="1"]');await shot(g,1);await g.click('#done');await g.click('[data-a=info]');t=await g.evaluate("$('#pk').textContent");check('카메라 정보에 마지막 사진 크기·용량',bool(re.search(r'마지막 사진: 빠른 촬영 · 960×1280 · \d+KB',t)));await c.close()
        await b.close()
    print('errors',errs)
    print('ALL PASS' if ok and not errs else 'SOME FAILED');sys.exit(0 if ok and not errs else 1)
asyncio.run(main())
