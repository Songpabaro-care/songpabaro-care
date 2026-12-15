# 📏 VHS·VLAS 수동 측정(vhs.html): 점 찍기 → 척추 칸 수로 환산, 값 복사·저장(파일 내려받기), 자르기 기억
import asyncio,json,sys,os,base64
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','vhs.html'))
async def main():
    errs=[];bad=[]
    async with async_playwright() as p:
        import glob;ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0];b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);ctx=await b.new_context(viewport={'width':1300,'height':900},accept_downloads=True,permissions=['clipboard-read','clipboard-write'])
        pg=await ctx.new_page();pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()));pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await pg.goto(URL)
        # 가짜 영상 (회색 800x600)
        png=await pg.evaluate("""()=>{const c=document.createElement('canvas');c.width=800;c.height=600;const x=c.getContext('2d');x.fillStyle='#667';x.fillRect(0,0,800,600);return c.toDataURL('image/png').split(',')[1]}""")
        open('/tmp/vhs_fake.png','wb').write(base64.b64decode(png))
        await pg.set_input_files('#file','/tmp/vhs_fake.png');await pg.wait_for_timeout(300)
        # 자르기: 영상 전체 가까이 드래그 (화면 좌표)
        box=await pg.locator('#cv').bounding_box()
        await pg.mouse.move(box['x']+5,box['y']+5);await pg.mouse.down();await pg.mouse.move(box['x']+box['width']-5,box['y']+box['height']-5,steps=4);await pg.mouse.up()
        await pg.wait_for_timeout(200)
        mode=await pg.evaluate('__vhs.mode')
        if mode!='measure': bad.append('자르기 뒤 측정 모드 아님 '+mode)
        z=await pg.evaluate('__vhs.z');box=await pg.locator('#cv').bounding_box()
        async def click(x,y):await pg.mouse.click(box['x']+x*z,box['y']+y*z)
        await pg.click('#bModeP')   # 정밀 방식(척추 경계점) 먼저 확인
        # 척추 경계 9점: 간격 40px
        for i in range(8): await click(60,50+40*i)
        await pg.keyboard.press('Enter')
        await click(200,100);await click(200,300)   # 긴 축 200px = 5.0칸
        await click(120,200);await click(280,200)   # 짧은 축 160px = 4.0칸 (x 방향)
        await click(300,60);await click(300,144)    # VLAS 84px = 2.1칸
        await pg.wait_for_timeout(200)
        v=await pg.inner_text('#oV');l=await pg.inner_text('#oL')
        if v!='9.0': bad.append('VHS '+v+' (기대 9.0)')
        if l!='2.1': bad.append('VLAS '+l+' (기대 2.1)')
        # 점 끌어서 고치기: 짧은 축 끝점을 40px 늘림 → 200px = 5.0 → VHS 10.0
        await pg.mouse.move(box['x']+280*z,box['y']+200*z);await pg.mouse.down();await pg.mouse.move(box['x']+320*z,box['y']+200*z,steps=3);await pg.mouse.up()
        v=await pg.inner_text('#oV')
        if v!='10.0': bad.append('끌어서 고친 뒤 VHS '+v+' (기대 10.0)')
        # 확정: 복사 + 파일 내려받기
        async with pg.expect_download() as d: await pg.click('#bOk')
        dn=await d.value;path=await dn.path();m=json.load(open(path))
        clip=await pg.evaluate('navigator.clipboard.readText()')
        if 'VHS 10.0' not in clip or 'VLAS 2.1' not in clip: bad.append('복사 내용 '+clip)
        if m['vhs']!=10.0 or m['vlas']!=2.1 or not m.get('imageDataUrl','').startswith('data:image/jpeg'): bad.append('저장 내용 이상 '+str({k:m[k] for k in('vhs','vlas')}))
        if any(k in m for k in('name','owner','patient')): bad.append('환자 정보 키 있음')
        if len(m['points']['spine'])!=8: bad.append('척추 점 수 '+str(len(m['points']['spine'])))
        # 척추 점 부족 경고
        await pg.evaluate("document.getElementById('bClear').click()")  # 🗑은 '더 보기' 안에 있어요
        for i in range(3): await click(60,50+40*i)
        await pg.keyboard.press('Enter');await click(200,100);await click(200,300);await click(120,200);await click(280,200)
        w=await pg.inner_text('#wn')
        if '추정' not in w: bad.append('점 부족 경고 없음: '+w)
        # 빠른 방식: T4 앞 끝 + 방향 → 겹침선, 척추 수는 사람이 입력
        await pg.click('#bModeQ')
        await click(60,50);await click(60,250)
        await click(200,100);await click(200,300);await click(120,200);await click(280,200);await click(300,60);await click(300,144)
        await pg.fill('#nA','5.2');await pg.fill('#nB','4.9');await pg.fill('#nL','1.5');await pg.wait_for_timeout(200)
        v=await pg.inner_text('#oV');l=await pg.inner_text('#oL')
        if v!='10.1' or l!='1.5': bad.append('빠른 방식 값 '+v+' '+l)
        # 케어 노트로 보내기: 승인 정보·방 코드는 케어 노트가 저장해 둔 것을 씀 (가짜 서버)
        sent=[]
        CORS={"access-control-allow-origin":"*","access-control-allow-headers":"*","access-control-allow-methods":"*"}
        async def fb(route):
            u=route.request.url;m=route.request.method
            if 'securetoken' in u or 'firebasedatabase' in u:
                if m=='OPTIONS': return await route.fulfill(status=204,headers=CORS)
                if 'securetoken' in u: return await route.fulfill(headers=CORS,json={"user_id":"U1","id_token":"TOK","refresh_token":"R2","expires_in":"3600"})
                sent.append((m,u,route.request.post_data));return await route.fulfill(headers=CORS,json={})
            return await route.continue_()
        await pg.route('**/*',fb)
        await pg.evaluate("localStorage.setItem('sbauth',JSON.stringify({uid:'U1',rt:'R1'}));localStorage.setItem('roomCode','songpa-baro-care')")
        await pg.fill('#no','0077')
        async with pg.expect_download() as d: await pg.click('#bOk')
        dn=await d.value;m=json.load(open(await dn.path()))
        if m.get('mode')!='t4count' or m['counts']!={'long':5.2,'short':4.9,'vlas':1.5} or len(m['points']['t4'])!=2: bad.append('빠른 방식 저장 내용 이상')
        await pg.wait_for_timeout(600)
        sent=[x for x in sent if '/vin/' in x[1]]   # 서버 PC로 가는 측정 자료(vhsu)는 vhsserver_t 에서 따로 확인
        if len(sent)!=1 or sent[0][0]!='PUT' or '/rooms/songpa-baro-care/vin/' not in sent[0][1] or 'auth=TOK' not in sent[0][1]: bad.append('케어 노트 전송 이상 '+str(sent))
        else:
            body=json.loads(sent[0][2])
            if body.get('no')!='77' or body.get('vhs')!=10.1 or body.get('vlas')!=1.5: bad.append('전송 내용 '+str(body))
            if set(body)-{'t','no','vhs','vlas','src'}: bad.append('불필요한 키 전송 '+str(body))
        # 점 없이 숫자만 입력하면 확정 불가
        await pg.fill('#nA','9');await pg.fill('#nB','');await pg.wait_for_timeout(100)
        if not await pg.is_disabled('#bOk'): bad.append('점 없이 숫자만으로 확정됨')
        # 새 영상: 저장한 자르기가 기억돼 바로 측정 모드
        await pg.set_input_files('#file','/tmp/vhs_fake.png');await pg.wait_for_timeout(300)
        if await pg.evaluate('__vhs.mode')!='measure': bad.append('저장한 자르기 영역이 안 쓰임')
        await b.close()
    print('bad',bad);print('errors',errs)
    sys.exit(1 if bad or errs else 0)
asyncio.run(main())
