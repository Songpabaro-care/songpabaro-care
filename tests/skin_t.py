# 🐾 피부 위치 그림: 몸 그림 누르면 번호 점 + 창 · 점 있는 숫자판으로 크기 · 고른 항목 → Skin mass/Lesion location/Skin condition/Alopecia 글 · 림프절 한 번 누르면 커짐 · 고양이 그림 · 그림 복사(PNG)
import asyncio,re,sys
src=open('tests/ckrep_t.py',encoding='utf-8').read().split('async def main(')[0];exec(src)
SHOT='--shot' in sys.argv
async def main():
    bad=[]
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"1","species":"dog","sex":"M","pe":{"lesion":"face, 직접 씀"}},
        "c2":{"id":"c2","name":"나비","chartNo":"2","species":"cat","sex":"F","pe":{}}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        for W,H in [(1280,1000),(390,844)]:
            ctx=await b.new_context(viewport={'width':W,'height':H},permissions=['clipboard-read','clipboard-write'],device_scale_factor=2 if SHOT else 1)
            pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
            await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
            await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(1000)
            await pg.evaluate("S.sel.checkup='c1';S.oCat='Skin/LN';render()");await pg.wait_for_timeout(400)
            await pg.evaluate("(document.querySelector('[data-act=pqall]')||{click(){}}).click()");await pg.wait_for_timeout(300)  # 빠른검진 파트 고르기 화면(#69) 건너뛰기
            if SHOT: await pg.add_style_tag(content='header,.topbar,.tabs,.soapbar,[class*=sticky]{position:static!important}');await pg.evaluate("document.querySelectorAll('*').forEach(e=>{const c=getComputedStyle(e).position;if((c==='sticky'||c==='fixed')&&!e.classList.contains('mask'))e.style.position='static'})")
            n=await pg.locator('.skwrap').count();print(W,'skwrap',n)
            if n<1: bad.append('nochart');continue
            # 문서 폭 넘침 없음
            ov=await pg.evaluate("document.documentElement.scrollWidth-innerWidth");print('overflow',ov)
            if ov>2: bad.append(f'overflow{W}')
            if W==390:
                await pg.locator('.skwrap').first.scroll_into_view_if_needed()
                if SHOT: await pg.locator('.skwrap').first.screenshot(path='/tmp/sk_phone.png')
                continue
            # 종괴: 등쪽 왼쪽 흉벽 누르기
            sv=pg.locator('.sksvg[data-v="d"]').first;await sv.scroll_into_view_if_needed();bb=await sv.bounding_box();sc=bb['width']/200
            await pg.mouse.click(bb['x']+66*sc,bb['y']+186*sc);await pg.wait_for_timeout(400)
            op=await pg.evaluate("$('#skM')&&$('#skM').classList.contains('open')");print('sheet open',op)
            if not op: bad.append('sheet')
            for k in ['1','.','5']: await pg.click(f'#skS [data-sk="kd"][data-v="{k}"]')
            await pg.click('#skS [data-sk="kent"]')
            await pg.keyboard.type('1');await pg.click('#skS [data-sk="set"][data-v="caudal"]');await pg.click('#skS [data-sk="set"][data-v="soft"]');await pg.click('#skS [data-sk="set"][data-v="mobile"]')
            if SHOT: await pg.locator('#skS').screenshot(path='/tmp/sk_sheet.png')
            await pg.click('#skS [data-sk="set"][data-v="suspected lipoma"]')
            # 위치 직접 쓰기 열고 쓴 다음 칩 눌러도 글이 남는지
            await pg.click('#skS details.skdt summary');await pg.fill('#skLoc','LT lateral thorax');await pg.click('#skS [data-sk="set"][data-v="FNA done"]')
            v=await pg.input_value('#skLoc');print('loc kept',v)
            if v!='LT lateral thorax': bad.append('lockeep')
            if SHOT: await pg.locator('#skS').screenshot(path='/tmp/sk_sheet2.png')
            await pg.click('#skS [data-sk="save"]');await pg.wait_for_timeout(300)
            # 병변: 배쪽 배
            await pg.click('[data-sk="mode"][data-m="l"]');await pg.wait_for_timeout(500);sv=pg.locator('.sksvg[data-v="v"]').first;await sv.scroll_into_view_if_needed();bb=await sv.bounding_box();sc=bb['width']/200
            await pg.mouse.click(bb['x']+100*sc,bb['y']+252*sc);await pg.wait_for_timeout(300)
            v=await pg.input_value('#skLoc');print('new sheet loc',repr(v))
            if v!='': bad.append('locleak')
            await pg.click('#skS [data-sk="ty"][data-v="m"]');await pg.click('#skS [data-sk="ty"][data-v="l"]')
            await pg.click('#skS [data-sk="set"][data-v="erythema"]');await pg.click('#skS [data-sk="set"][data-v="papule"]');await pg.click('#skS [data-sk="save"]');await pg.wait_for_timeout(300)
            # 탈모: 등쪽 오른쪽 엉덩이, 바깥 눌러 닫아도 저장
            await pg.click('[data-sk="mode"][data-m="a"]');sv=pg.locator('.sksvg[data-v="d"]').first;await sv.scroll_into_view_if_needed();bb=await sv.bounding_box();sc=bb['width']/200
            await pg.mouse.click(bb['x']+128*sc,bb['y']+288*sc);await pg.wait_for_timeout(300)
            await pg.click('#skS [data-sk="set"][data-v="symmetric"]');await pg.mouse.click(5,5);await pg.wait_for_timeout(300)
            # 림프절: 등쪽 왼쪽 견갑전 한 번
            await pg.locator('.sksvg[data-v="d"] [data-q="lnps_a"]').first.click();await pg.wait_for_timeout(300)
            pe=await pg.evaluate("find('checkup','c1').pe");print({k:pe.get(k) for k in ['smass','lesion','skin','alop','lnps_a']})
            if pe.get('smass')!='#1 LT lateral thorax, caudal, 1.5 x 1 cm, soft, mobile, suspected lipoma, FNA done': bad.append('smass')
            if not (pe.get('lesion','').startswith('face, 직접 씀; #2 ventral abdomen: erythema, papule; #3 alopecia RT gluteal') and 'bilateral symmetric' in pe['lesion']): bad.append('lesion')
            if pe.get('skin')!='erythema, papule' or pe.get('alop')!='symmetric' or pe.get('lnps_a')!='enlarged': bad.append('fields')
            pv=await pg.evaluate("oText(find('checkup','c1'))");print(pv)
            if 'Skin mass #1: LT lateral thorax' not in pv: bad.append('otext')  # 차트 글은 병변마다 한 줄(#143)
            # 탈모 범위(타원)를 눌러도 그 점이 열림
            sv=pg.locator('.sksvg[data-v="d"]').first;await sv.scroll_into_view_if_needed();bb=await sv.bounding_box();sc=bb['width']/200
            await pg.mouse.click(bb['x']+(200-128)*sc,bb['y']+288*sc);await pg.wait_for_timeout(300)
            n3=await pg.evaluate("S.skx&&S.skx.o.n");print('mirror tap opens',n3)
            if n3!=3: bad.append('mirror')
            # 자리 옮기기: 3번을 배쪽 서혜부로
            await pg.click('#skS [data-sk="mv"]');await pg.wait_for_timeout(300)
            if SHOT: await pg.locator('.skwrap').first.screenshot(path='/tmp/sk_move.png')
            sv=pg.locator('.sksvg[data-v="v"]').first;await sv.scroll_into_view_if_needed();bb=await sv.bounding_box();sc=bb['width']/200
            await pg.mouse.click(bb['x']+66*sc,bb['y']+286*sc);await pg.wait_for_timeout(300)
            m3=await pg.evaluate("skList(find('checkup','c1')).find(m=>m.n===3)");print('moved',m3['v'],m3['en'])
            if m3['v']!='v' or m3['en']!='RT inguinal' or m3.get('pat')!='symmetric': bad.append('move')
            cnt=await pg.evaluate("skList(find('checkup','c1')).length");print('count',cnt)
            if cnt!=3: bad.append('movecount')
            # 다시 눌러 지우기
            await pg.locator('.skli[data-n="2"]').first.click();await pg.wait_for_timeout(200);await pg.click('#skS [data-sk="del"]');await pg.wait_for_timeout(300)
            pe=await pg.evaluate("find('checkup','c1').pe");print('after del',pe.get('lesion'))
            if '#2' in pe.get('lesion','') or not pe.get('lesion','').startswith('face, 직접 씀; #3'): bad.append('del')
            if SHOT: await pg.locator('.skwrap').first.screenshot(path='/tmp/sk_tab.png')
            await pg.evaluate("navigator.clipboard.writeText('x')");await pg.click('[data-sk="png"][data-c="1"]');await pg.wait_for_timeout(1500)
            r=await pg.evaluate("""(async()=>{const it=await navigator.clipboard.read();const b=await it[0].getType('image/png');return [it[0].types,b.size]})()""");print('clip',r)
            if not(r[0]==['image/png'] and r[1]>20000): bad.append('clip')
            if SHOT:
                await pg.evaluate("""(async()=>{const it=await navigator.clipboard.read();const b=await it[0].getType('image/png');const fr=new FileReader();window._d=await new Promise(r=>{fr.onload=()=>r(fr.result);fr.readAsDataURL(b)})})()""")
                import base64;open('/tmp/sk_png.png','wb').write(base64.b64decode((await pg.evaluate("window._d")).split(',')[1]))
            # 고양이
            await pg.evaluate("S.sel.checkup='c2';S.oCat='Skin/LN';render()");await pg.wait_for_timeout(300)
            await pg.evaluate("(document.querySelector('[data-act=pqall]')||{click(){}}).click()");await pg.wait_for_timeout(300)  # 빠른검진 파트 고르기 화면(#69) 건너뛰기
            ears=await pg.evaluate("[skZone('cat','d',70,45),skZone('cat','d',130,45),skZone('cat','v',72,25),document.querySelector('.sksvg[data-v=d] .skink').getAttribute('d')===SKART.catd.i]");print('cat ears',ears)
            mam=await pg.evaluate("document.querySelectorAll('.sksvg[data-v=v] circle[r=\"2.4\"]').length");print('cat mammary',mam)
            # 고양이: 선 귀(세모, Q 곡선) · 유선 4쌍 / 강아지: 늘어진 귀(둥근 끝, A 호) · 유선 5쌍
            if ears!=['ear-1','ear1','ear-1',True] or mam!=8: bad.append('cat')
            if SHOT: await pg.locator('.skwrap').first.screenshot(path='/tmp/sk_cat.png')
        print('errs',errs);print('ALL OK' if not bad and not errs else 'FAIL '+str(bad))
asyncio.run(main())
