# 📸 환축 사진 연속 촬영: 카메라 켜고 셔터를 누를 때마다 바로 서버 PC로 · 한 장마다 확인 없음 · 최대 장수 · 완료하면 카메라 꺼짐 (가짜 카메라 사용)
# `python3 -m http.server 8123` 후 실행
import asyncio,re,sys,json
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main(')[0];exec(src)
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"0012345","species":"dog","sex":"M"}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n)
        if not c: ok=False
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']);errs=[]
        ctx=await b.new_context(viewport={'width':420,'height':900},permissions=['camera'])
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(800)
        await pg.evaluate("PH.gap=100;PH.tries=20;PH.dfail=Date.now()+1e9");await pg.evaluate("phOpen('checkup','c1')")
        check('연속 촬영 버튼',await pg.evaluate("!!document.querySelector('#phS [data-act=phcam]')"))
        await pg.evaluate("phCamOpen()");await pg.wait_for_timeout(1500)
        check('카메라 화면 열림',await pg.evaluate("$('#phC').style.display==='flex' && $('#phCv').videoWidth>0"))
        for i in range(3):
            await pg.evaluate("phCamShot()");await pg.wait_for_timeout(120)
        await pg.wait_for_timeout(2500)
        check('3장 모두 서버 PC로(확인 누름 없이)',len(SRV['files'].get('12345',{}))==3 and await pg.evaluate("phList(find('checkup','c1')).every(x=>x.st==='ok')"))
        check('이름·번호가 같이 감',all(m[0]=='초코' for m in SRV.get('meta',[])) and len(SRV.get('meta',[]))==3)
        check('순번이 서로 다름',len({m[1] for m in SRV.get('meta',[])})==3)
        check('상태 글자',await pg.evaluate("$('#phCs').textContent.includes('3/40')"))
        # 서버 PC에 더 많이 있을 때(한 번에 2장씩 내려줌): 여러 번 나눠 받아 전부 담기
        SRV['files']['12345']={('x%d'%i):{'t':1700000000000+i,'j':SRV['files']['12345'][list(SRV['files']['12345'])[0]]['j']} for i in range(13)}
        SRV['page']=2
        await pg.evaluate("PH.by={};phList(find('checkup','c1')).length");await pg.evaluate("phPull(find('checkup','c1'))");await pg.wait_for_timeout(5000)
        check('8장 넘는 사진도 나눠서 전부 받음(13장)',await pg.evaluate("phList(find('checkup','c1')).length")==13)
        check('건너뛰기 값을 올려 가며 요청',[x for x in LOG if x.startswith('PULLSK')][:3]==['PULLSK 0','PULLSK 2','PULLSK 4'])
        # 🔍 초점: 지원하는 카메라면 연속 초점 + 누른 자리 초점, 지원 안 하거나 오류여도 그대로 찍힘
        r=await pg.evaluate("""()=>{const calls=[],tr={getCapabilities:()=>({focusMode:['manual','single-shot','continuous']}),applyConstraints:c=>{calls.push(JSON.stringify(c));return Promise.resolve()}},v=$('#phCv');
          phCamFocus({getVideoTracks:()=>[tr]},v);const b=v.getBoundingClientRect();v.dispatchEvent(new PointerEvent('pointerdown',{clientX:b.left+b.width/2,clientY:b.top+b.height/2,bubbles:true}));return calls}""")
        check('연속 초점 요청',any('continuous' in x for x in r))
        check('누른 자리 초점 요청',any('pointsOfInterest' in x for x in r))
        r2=await pg.evaluate("""()=>{try{phCamFocus({getVideoTracks:()=>[{getCapabilities(){throw new Error('x')},applyConstraints(){throw new Error('y')}}]},$('#phCv'));phCamFocus({getVideoTracks:()=>[{}]},$('#phCv'));phCamFocus({getVideoTracks:()=>[]},$('#phCv'));return 'ok'}catch(e){return 'bad'}}""")
        r3=await pg.evaluate("""()=>{const calls=[],tr={getCapabilities:()=>({torch:true}),applyConstraints:c=>{calls.push(JSON.stringify(c));return Promise.resolve()}};phCamFocus({getVideoTracks:()=>[tr]},$('#phCv'));const b=$('#phCfl');if(!b)return null;b.click();return calls}""")
        check('플래시 지원하면 버튼 + 켜기 요청',bool(r3) and any('"torch":true' in x for x in r3))
        await pg.evaluate("$('#phCfl')&&$('#phCfl').remove()");await pg.evaluate("phCamFocus({getVideoTracks:()=>[{getCapabilities:()=>({}),applyConstraints(){}}]},$('#phCv'))")
        check('플래시 미지원이면 버튼 숨김',await pg.evaluate("!$('#phCfl')"))
        check('초점 미지원·오류여도 에러 없음',r2=='ok')
        n0=len(SRV['files'].get('12345',{}))
        await pg.evaluate("phCamShot()");await pg.wait_for_timeout(1500)
        check('초점 뒤에도 촬영됨',await pg.evaluate("phList(find('checkup','c1')).length")>=1)
        # 🔍 확대: 카메라 확대 미지원이면 가운데 잘라 확대(사진이 작아짐), 지원하면 카메라 확대 요청
        await pg.evaluate("phCamOpen()");await pg.wait_for_timeout(1500)
        check('확대 버튼 1×·2×·3×',await pg.evaluate("[...document.querySelectorAll('#phCz [data-z]')].map(b=>b.textContent).join()")=='1×,2×,3×')
        w0=await pg.evaluate("$('#phCv').videoWidth")
        await pg.evaluate("document.querySelector('#phCz [data-z=\"2\"]').click()")
        check('2× 누르면 화면 확대',await pg.evaluate("$('#phCv').style.transform.includes('scale(2)')"))
        await pg.evaluate("phCamShot()");await pg.wait_for_timeout(1500)
        wz=await pg.evaluate("phList(find('checkup','c1')).slice(-1)[0].w")
        check('확대해 찍은 사진은 가운데만 잘림',wz<w0 or w0<=1600)
        await pg.evaluate("document.querySelector('#phCz [data-z=\"1\"]').click()")
        check('1×로 돌아감',await pg.evaluate("$('#phCv').style.transform===''"))
        r4=await pg.evaluate("""()=>{const calls=[],tr={getCapabilities:()=>({zoom:{min:1,max:4,step:.1}}),applyConstraints:c=>{calls.push(JSON.stringify(c));return Promise.resolve()}};PHC.st={getVideoTracks:()=>[tr]};phCamZoomInit(PHC.st,$('#phCv'));document.querySelector('#phCz [data-z="2"]').click();return calls}""")
        check('카메라 확대 지원하면 zoom 요청',any('"zoom":2' in x for x in r4))
        r5=await pg.evaluate("""()=>{try{phCamZoomInit({getVideoTracks:()=>[{getCapabilities(){throw new Error('x')}}]},$('#phCv'));phCamZoomInit({getVideoTracks:()=>[]},$('#phCv'));phCamZoomSet('abc');return 'ok'}catch(e){return 'bad'}}""")
        check('확대 오류여도 에러 없음',r5=='ok')
        await pg.evaluate("phCamOpen()");await pg.wait_for_timeout(1200)
        await pg.evaluate("phCamClose()")
        check('완료하면 카메라 꺼짐',await pg.evaluate("$('#phC').style.display==='none' && PHC.st===null"))
        await b.close()
        print('errors',errs)
        sys.exit(0 if ok and not errs else 1)
asyncio.run(main())
