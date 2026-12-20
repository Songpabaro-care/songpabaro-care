# 🎥 사진 창 개편: 📸 찍기 → 카메라 화면 안에서 📷 사진 ↔ 🎥 동영상 전환 · 동영상은 이 기기에 파일 저장 · 간소해진 사진 창 (가짜 카메라 사용)
# `python3 -m http.server 8123` 후 실행
import asyncio,re,sys,json
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main(')[0];exec(src)
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"0012345","species":"dog","sex":"M"}}}}})
    ok=True
    def check(n,c,i=''):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n+(' · '+str(i) if i!='' else ''))
        if not c: ok=False
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']);errs=[]
        ctx=await b.new_context(viewport={'width':412,'height':900},permissions=['camera','microphone'],accept_downloads=True,device_scale_factor=1)
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(800)
        await pg.evaluate("PH.gap=100;PH.tries=20;PH.dfail=Date.now()+1e9");await pg.evaluate("phOpen('checkup','c1')")
        await pg.wait_for_timeout(1500)
        n1=len([x for x in LOG if x.startswith('PULL ')])
        check('PC에서 열면 서버 사진을 한 번 자동으로 요청(최대 한 번에 한 묶음)',n1==1 and len([x for x in LOG if x.startswith('PULLSK')])<=1,[n1,LOG[-4:]])
        await pg.evaluate("PH.by={};phOpen('checkup','c1')");await pg.wait_for_timeout(1200)
        check('같은 환축은 10분 안에 다시 자동 요청 안 함',len([x for x in LOG if x.startswith('PULL ')])==n1)
        t=await pg.evaluate("$('#phS').innerText")
        check('사진이 없을 때: 찍기·서버에서 받기가 맨 위',('찍기' in t) and ('서버에서 받기' in t) and await pg.evaluate("!!document.querySelector('#phS [data-act=phcam]')&&!!document.querySelector('#phS [data-act=phpull]')"),t.replace('\n',' / ')[:120])
        await pg.evaluate("phCamOpen()");await pg.wait_for_timeout(1500)
        check('카메라 화면에 사진/동영상 전환',await pg.evaluate("document.querySelectorAll('#phC [data-act=phcmode]').length===2"))
        await pg.evaluate("phCamShot()");await pg.wait_for_timeout(300)
        check('기본은 사진 모드: 찰칵 → 사진 1장',await pg.evaluate("phList(find('checkup','c1')).length")==1)
        await pg.evaluate("document.querySelector('#phC [data-act=phcmode][data-v=video]').click()")
        check('🎥 누르면 동영상 모드',await pg.evaluate("PHC.mode==='video'"))
        await pg.evaluate("phCamShot()");await pg.wait_for_timeout(2300)
        check('녹화 중 표시',await pg.evaluate("!!PHC.rec && $('#phCrec').style.display==='block' && $('#phCrec').textContent.includes('녹화 중')"))
        check('녹화 중에는 전환 못 함',await pg.evaluate("document.querySelector('#phC [data-act=phcmode]').disabled"))
        await pg.screenshot(path='/tmp/claude-0/s/067309906118/scratchpad/vid_cam.png')
        async with pg.expect_download(timeout=8000) as d:
            await pg.evaluate("phCamShot()")
        dl=await d.value
        check('끝내면 이 기기에 파일로 저장 (이름_번호_날짜시각)',re.match(r'초코_12345_\d{8}_\d{6}\.(mp4|webm)$',dl.suggested_filename) is not None,dl.suggested_filename)
        await pg.wait_for_timeout(300)
        check('동영상은 사진 목록·서버에 안 들어감',await pg.evaluate("phList(find('checkup','c1')).length")==1)
        check('저장한 동영상 수가 상태에 보임',await pg.evaluate("$('#phCs').textContent.includes('🎥 1개 저장')"))
        await pg.evaluate("document.querySelector('#phC [data-act=phcmode][data-v=photo]').click();phCamShot()");await pg.wait_for_timeout(300)
        check('다시 사진 모드로 돌아와 찍힘',await pg.evaluate("phList(find('checkup','c1')).length")==2)
        await pg.evaluate("phCamClose()");await pg.wait_for_timeout(500)
        t=await pg.evaluate("$('#phS').innerText")
        check('완료 후 화면: 사진 2장 · 복사/저장 줄 · 더 보기로 접힌 설명',('2장' in t) and await pg.evaluate("!!document.querySelector('#phS [data-act=phnext]')&&!!document.querySelector('#phS [data-act=phsavedl]')&&document.querySelector('#phS details.phmore')&&!document.querySelector('#phS details.phmore').open"),t.replace('\n',' / ')[:200])
        await pg.screenshot(path='/tmp/claude-0/s/067309906118/scratchpad/vid_sheet.png')
        print('errors',errs);check('errors 없음',not errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED')
    sys.exit(0 if ok and not errs else 1)
asyncio.run(main())
