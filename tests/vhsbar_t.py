# 📏 측정 창 버튼 정리: 📥 영상 가져오기 메뉴 하나(화면 공유·사진 파일), 📸 지금 찍기는 공유 중일 때만, 🗑 점 모두 지우기는 '더 보기' 안 (vhs.html)
import asyncio,os,base64
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','vhs.html'))
FAKE="""navigator.mediaDevices.getDisplayMedia=async()=>{const c=document.createElement('canvas');c.width=640;c.height=480;const x=c.getContext('2d');x.fillStyle='#778';x.fillRect(0,0,640,480);
 setInterval(()=>{x.fillStyle='#77'+(Date.now()%9);x.fillRect(0,0,4,4)},50);return c.captureStream(10)};"""
async def main():
    errs=[];bad=[]
    async with async_playwright() as p:
        import glob;ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0];b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':1300,'height':900});await ctx.add_init_script(FAKE)
        pg=await ctx.new_page();pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()));pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await pg.goto(URL)
        vis=lambda i:pg.is_visible('#'+i)
        # 처음: 가져오기 버튼 하나만 보이고, 메뉴·찍기·🗑은 안 보임
        st={i:await vis(i) for i in ('bGet','getM','bScreen','bFile','bSnap','bClear','bUndo')}
        print('처음',st)
        if st!={'bGet':True,'getM':False,'bScreen':False,'bFile':False,'bSnap':False,'bClear':False,'bUndo':True}: bad.append('처음 보이는 버튼 '+str(st))
        # 메뉴 열기 → 바깥 누르면 닫힘, Esc로도 닫힘
        await pg.click('#bGet')
        if not (await vis('bScreen') and await vis('bFile')): bad.append('메뉴에 화면 공유·사진 파일 없음')
        if await pg.get_attribute('#bGet','aria-expanded')!='true': bad.append('aria-expanded 안 바뀜')
        await pg.mouse.click(1200,20)
        if await vis('getM'): bad.append('바깥 눌러도 메뉴가 안 닫힘')
        await pg.click('#bGet');await pg.keyboard.press('Escape')
        if await vis('getM'): bad.append('Esc로 메뉴가 안 닫힘')
        # 사진 파일 열기 → 파일 고르기 창 → 영상이 들어옴
        png=await pg.evaluate("""()=>{const c=document.createElement('canvas');c.width=400;c.height=300;const x=c.getContext('2d');x.fillStyle='#667';x.fillRect(0,0,400,300);return c.toDataURL('image/png').split(',')[1]}""")
        open('/tmp/vhsbar.png','wb').write(base64.b64decode(png))
        w0=await pg.evaluate("document.getElementById('cv').width")
        await pg.click('#bGet')
        async with pg.expect_file_chooser() as fc: await pg.click('#bFile')
        await (await fc.value).set_files('/tmp/vhsbar.png');await pg.wait_for_timeout(300)
        if await vis('getM'): bad.append('파일 고른 뒤 메뉴가 열려 있음')
        w1=await pg.evaluate("document.getElementById('cv').width");print('파일 전/뒤 캔버스 폭',w0,w1)
        if w1==w0 or w1<300: bad.append('파일이 안 들어옴')
        # 화면 공유 시작 → 📸 지금 찍기가 보이고, 누르면 그 화면이 들어옴
        await pg.click('#bGet');await pg.click('#bScreen');await pg.wait_for_timeout(500)
        if not await vis('bSnap'): bad.append('공유 중인데 지금 찍기가 안 보임')
        await pg.click('#bGet')
        t=await pg.inner_text('#bScreen');print('공유 중 메뉴',t)
        if '다른 창' not in t: bad.append('공유 중 메뉴 글자 '+t)
        await pg.keyboard.press('Escape')
        await pg.click('#bSnap');await pg.wait_for_timeout(300)
        w=await pg.evaluate("document.getElementById('cv').width");print('찍은 뒤 캔버스 폭',w)
        if w<600: bad.append('찍은 화면이 안 들어옴 '+str(w))
        # 공유를 끝내면 지금 찍기가 다시 숨음
        await pg.evaluate("window._v.srcObject.getVideoTracks()[0].stop();window._v.srcObject.getVideoTracks()[0].dispatchEvent(new Event('ended'))");await pg.wait_for_timeout(200)
        if await vis('bSnap'): bad.append('공유 끝난 뒤에도 지금 찍기가 보임')
        # 🗑은 '더 보기'를 열면 보이고, 누르면 점이 지워짐
        await pg.click('details.more summary')
        if not await vis('bClear'): bad.append("더 보기 안에 🗑 없음")
        await pg.mouse.click(5,5)
        # 폰(터치): 메뉴 없이 바로 사진 고르기
        tc=await b.new_context(viewport={'width':400,'height':800},has_touch=True,is_mobile=True)
        tp=await tc.new_page();tp.on('pageerror',lambda e:errs.append(str(e)));await tp.goto(URL)
        async with tp.expect_file_chooser() as fc2: await tp.tap('#bGet')
        await fc2.value
        if await tp.is_visible('#getM'): bad.append('폰에서 메뉴가 열림(바로 파일 고르기여야 함)')
        await b.close()
    print('bad',bad);print('errors',errs)
asyncio.run(main())
