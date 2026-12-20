# 🗂 사진 폴더 한꺼번에 열기(vhs.html): 폴더를 고르면 사진을 이름 순서로 차례로 열고, 확정하면 다음 사진으로 넘어가며, 끝낸 사진은 다시 열어도 건너뛰는지
import asyncio,glob,os,tempfile
from playwright.async_api import async_playwright
from PIL import Image
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','vhs.html'))
async def main():
    bad=[];errs=[];d=tempfile.mkdtemp()
    for n in ['a10','a2','a1']:Image.new('RGB',(120,90),(50,60,70)).save(os.path.join(d,n+'.jpg'))
    open(os.path.join(d,'메모.txt'),'w').write('x')
    def chk(n,c,x=''):
        print(('PASS ' if c else 'FAIL ')+n,x if not c else '')
        if not c:bad.append(n)
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);pg=await (await b.new_context(viewport={'width':1300,'height':900})).new_page()
        pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda x:asyncio.ensure_future(x.accept()))
        await pg.goto(URL);await pg.wait_for_timeout(300)
        chk('처음엔 폴더 막대 숨김',await pg.evaluate("document.getElementById('batchBar').hidden"))
        await pg.set_input_files('#bfolder',d);await pg.wait_for_timeout(600)
        t=await pg.evaluate("[document.getElementById('batchBar').hidden,document.getElementById('batchTxt').textContent,__vhs.BAT.L.map(f=>f.name)]")
        chk('사진 3장만 이름 순서로(글자 파일 제외)',t[0]is False and t[2]==['a1.jpg','a2.jpg','a10.jpg'],t)
        chk('1/3번째로 시작',t[1].startswith('🗂 1/3'),t)
        chk('첫 사진이 실제로 열림(화면에 그려짐)',await pg.evaluate("!!document.getElementById('empty')&&document.getElementById('empty').style.display==='none'"))
        await pg.click('#bBSkip');await pg.wait_for_timeout(400)
        chk('건너뛰기 → 2/3',(await pg.evaluate("document.getElementById('batchTxt').textContent")).startswith('🗂 2/3'))
        await pg.click('#bBPrev');await pg.wait_for_timeout(400)
        chk('이전 → 1/3',(await pg.evaluate("document.getElementById('batchTxt').textContent")).startswith('🗂 1/3'))
        r=await pg.evaluate("__vhs.batAfterConfirm('VHS 10.0')");await pg.wait_for_timeout(400)
        t=await pg.evaluate("[document.getElementById('batchTxt').textContent,document.getElementById('msg').textContent]")
        chk('확정하면 다음(2/3)으로 · 끝낸 1장',r and t[0].startswith('🗂 2/3') and '끝낸 것 1장' in t[0],t)
        await pg.evaluate("__vhs.batAfterConfirm('VHS 10.5')");await pg.wait_for_timeout(400)
        await pg.evaluate("__vhs.batAfterConfirm('VHS 11.0')");await pg.wait_for_timeout(400)
        t=await pg.evaluate("[document.getElementById('batchTxt').textContent,document.getElementById('msg').textContent]")
        chk('마지막까지 끝내면 안내',('모두 끝냈어요' in t[1]) and '끝낸 것 3장' in t[0],t)
        await pg.evaluate("document.getElementById('bBEnd').click()")
        chk('끝내기 → 막대 숨김',await pg.evaluate("document.getElementById('batchBar').hidden"))
        # 같은 폴더를 다시 고르면: 모두 끝낸 상태 안내
        await pg.set_input_files('#bfolder',d);await pg.wait_for_timeout(1500)
        chk('다시 열면 이미 끝냈다고 알려 줌','이미 모두 끝냈어요' in await pg.evaluate("document.getElementById('msg').textContent"),await pg.evaluate("document.getElementById('msg').textContent+document.getElementById('batchTxt').textContent"))
        # 일부만 끝낸 상태 다시 열기: 끝낸 것 건너뛰고 시작
        await pg.evaluate("localStorage.setItem('sb_vhs_bdone',JSON.stringify([__vhs.BAT.L[0].webkitRelativePath+'|'+__vhs.BAT.L[0].size]))")
        await pg.set_input_files('#bfolder',d);await pg.wait_for_timeout(600)
        t=await pg.evaluate("document.getElementById('batchTxt').textContent")
        chk('일부 끝낸 폴더는 첫 안 끝낸 사진(2/3)부터',t.startswith('🗂 2/3') and '끝낸 것 1장' in t,t)
        await b.close()
    print('errors',errs)
    print('ALL OK' if not bad and not errs else 'SOME FAILED %s'%bad)
asyncio.run(main())
