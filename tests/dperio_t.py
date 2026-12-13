# 🦷 치주 모드: 위에서 본 그림에서 잇몸을 누를 때마다 분지부(F1→F2→F3→지움)·치아 사이 뼈 소실 3단계 · 말풍선 · 되돌리기 — `python3 -m http.server 8123` 후 실행
import asyncio,re,sys,json
src=open('tests/ckrep_t.py',encoding='utf-8').read().split('async def main(')[0];exec(src)
async def main():
    bad=[]
    def check(n,c):
        print(("PASS " if c else "FAIL ")+n)
        if not c: bad.append(n)
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"0012345","species":"dog","sex":"M","pe":{"tfx":"204"}}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1180,'height':820})
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(1200)
        await pg.evaluate("S.sel.checkup='c1';S.oCat='Dent';render()");await pg.wait_for_timeout(2500)
        PT="""((n,m)=>{const s=document.querySelector('.dsvg'),M=s.getScreenCTM(),P=occPos('dog'),t=P.find(o=>o.n===n),u=m?P.find(o=>o.n===m):null,X=u?(t.X*.45+u.X*.55):t.X,Y=u?(t.Y*.45+u.Y*.55):t.Y,[cx,cy]=DJC(t.up);let dx=X-cx,dy=Y-cy;if(u){const ax=u.X-t.X,ay=u.Y-t.Y,A=Math.hypot(ax,ay);let nx=-ay/A,ny=ax/A;if(nx*dx+ny*dy<0){nx=-nx;ny=-ny}dx=nx;dy=ny}const L=Math.hypot(dx,dy),d=u?12:t.r+8,q=s.createSVGPoint();q.x=X+dx/L*d;q.y=Y+dy/L*d;const r=q.matrixTransform(M);return {x:r.x,y:r.y}})"""
        async def tap(n,m=0):
            pt=await pg.evaluate(PT+f"({n},{m})");await pg.mouse.click(pt['x'],pt['y']);await pg.wait_for_timeout(150)
        check('toggle exists', await pg.evaluate("!!document.querySelector('[data-act=dgm][data-v=perio]')"))
        await pg.click('[data-act="dgm"][data-v="perio"]');await pg.wait_for_timeout(150)
        check('perio mode on + guide lines', await pg.evaluate("S.dGm==='perio' && !!document.querySelector('.dsvg .oguide')"))
        # 분지부 108 (뿌리 3개)
        for i,(want,txt) in enumerate([(1,'절반 미만'),(2,'절반 이상'),(3,'끝까지 관통')]):
            await tap(108)
            fu=await pg.evaluate("((find('checkup','c1').pe.perio||{})['108']||{}).fu")
            check(f'108 tap{i+1} -> F{want}',fu==want)
            check(f'bubble wording {txt}', txt in await pg.evaluate("(document.getElementById('dgb')||{}).textContent||''"))
        check('chart text has criterion', 'furcation F3 (probe through-and-through)' in await pg.evaluate("find('checkup','c1').pe.dperio"))
        check('marker drawn (occ + strip)', await pg.evaluate("!!document.querySelector('.dsvg .pdb') && !!document.querySelector('.lsvg .pfu, .lsvg .pfu3, .lsvg g')"))
        await tap(108)
        check('108 4th tap clears', await pg.evaluate("!((find('checkup','c1').pe.perio||{})['108']) && !find('checkup','c1').pe.dperio"))
        # 되돌리기
        await pg.click('#dgb [data-act="dgundo"]');await pg.wait_for_timeout(200)
        check('undo restores F3', await pg.evaluate("find('checkup','c1').pe.perio['108'].fu===3"))
        # 뿌리 1개 치아
        await tap(101)
        check('single root: no change + message', await pg.evaluate("!(find('checkup','c1').pe.perio||{})['101'] && (document.getElementById('dgb')||{}).textContent.includes('뿌리 1개')"))
        # 치아 사이
        await tap(102,103)
        pe=await pg.evaluate("find('checkup','c1').pe")
        check('interdental tap1 <25%', pe.get('perioI',{}).get('102-103')==1 and '102-103 interdental bone loss <25% (PD2)' in pe.get('dperioI',''))
        await tap(102,103);await tap(102,103)
        check('interdental tap3 >50%', await pg.evaluate("find('checkup','c1').pe.perioI['102-103']")==3)
        check('interdental marker occ+strip', await pg.evaluate("!!document.querySelector('.dsvg .pib') && !!document.querySelector('.lsvg .pib')"))
        check('no mass created', await pg.evaluate("!(find('checkup','c1').pe.oms||[]).length"))
        await tap(102,103)
        check('4th tap clears interdental', await pg.evaluate("!find('checkup','c1').pe.perioI['102-103'] && !find('checkup','c1').pe.dperioI"))
        await pg.click('#dgb [data-act="dgundo"]');await pg.wait_for_timeout(200)
        check('undo interdental', await pg.evaluate("find('checkup','c1').pe.perioI['102-103']")==3)
        # 말풍선 밖을 누르면 바로 사라짐 (빈 곳), 말풍선 안 버튼은 그대로 동작
        await tap(108)
        check('bubble visible after tap', await pg.evaluate("!!document.getElementById('dgb')"))
        await pg.mouse.click(5,5);await pg.wait_for_timeout(100)
        check('outside tap hides bubble', await pg.evaluate("!document.getElementById('dgb')"))
        # 누른 채로 움직이기: 108 → 102-103 사이로 옮겨 떼면 마지막 자리가 눌림, 확대 말풍선이 따라감
        p1=await pg.evaluate(PT+"(108,0)");p2=await pg.evaluate(PT+"(104,105)")
        await pg.mouse.move(p1['x'],p1['y']);await pg.mouse.down();await pg.wait_for_timeout(80)
        check('loupe shows 108 while pressing', '108' in await pg.evaluate("(document.getElementById('dgl')||{}).textContent||''"))
        await pg.mouse.move(p2['x'],p2['y'],steps=6);await pg.wait_for_timeout(80)
        check('loupe follows to 104–105', '104–105' in await pg.evaluate("(document.getElementById('dgl')||{}).textContent||''"))
        check('nothing saved before release', await pg.evaluate("!(find('checkup','c1').pe.perioI||{})['104-105']"))
        await pg.mouse.up();await pg.wait_for_timeout(200)
        check('release commits last spot', await pg.evaluate("find('checkup','c1').pe.perioI['104-105']")==1 and await pg.evaluate("!document.getElementById('dgl')"))
        # 말풍선의 ⬆ 한 단계 올리기 (정확히 다시 누르지 않아도 됨) + 설명
        check('up button has explanation', '25–50%' in await pg.evaluate("(document.querySelector('#dgb [data-act=dgup] small')||{}).textContent||''"))
        await pg.click('#dgb [data-act="dgup"]');await pg.wait_for_timeout(200)
        check('up button raises one step', await pg.evaluate("find('checkup','c1').pe.perioI['104-105']")==2)
        await pg.click('#dgb [data-act="dgundo"]');await pg.wait_for_timeout(200)
        check('undo after up', await pg.evaluate("find('checkup','c1').pe.perioI['104-105']")==1)
        # 그림 밖에서 떼면 취소
        before=await pg.evaluate("JSON.stringify(find('checkup','c1').pe)")
        await pg.mouse.move(p1['x'],p1['y']);await pg.mouse.down();await pg.mouse.move(5,5,steps=4);await pg.wait_for_timeout(80)
        check('cancel hint outside', '취소' in await pg.evaluate("(document.getElementById('dgl')||{}).textContent||''"))
        await pg.mouse.up();await pg.wait_for_timeout(200)
        check('release outside cancels', await pg.evaluate("JSON.stringify(find('checkup','c1').pe)")==before)
        # 종괴 모드는 그대로
        await pg.click('[data-act="dgm"][data-v="mass"]');await pg.wait_for_timeout(150)
        await tap(108)
        check('mass mode still opens mass sheet', await pg.evaluate("S.dGm==='mass' && !!document.querySelector('#dmM.open')"))
        print('errors',errs)
        if errs: bad.append('errors')
        await b.close()
    print('FAILED' if bad else 'ALL PASS',bad)
    sys.exit(1 if bad else 0)
asyncio.run(main())
