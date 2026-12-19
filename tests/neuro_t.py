# 🧭 신경 그림: 척추 4구간(통증·병변 위치) · 발 누르면 자세 반응 0→1→2 (빈 발은 검사 칸 값 점선) · W/P 반사 배지 · 국소화 추정 → 병변 위치 한 번에 · Neuro 칸 글 · ✓ 정상 확인은 반사를 안 채움 · MFS 그래프 · 그림 복사(PNG) · 고양이 · 폰 폭
import asyncio,re,sys
src=open('tests/ckrep_t.py',encoding='utf-8').read().split('async def main(')[0];exec(src)
SHOT='--shot' in sys.argv
async def main():
    bad=[]
    side={k+s:"0" for k in ["knuck","wb","hop","plv","plt","ept","hemi"] for s in ["_a","_b"]}
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"1","species":"dog","sex":"M","pe":dict(side)},
        "c2":{"id":"c2","name":"나비","chartNo":"2","species":"cat","sex":"F","pe":{}},"c3":{"id":"c3","name":"보리","chartNo":"3","species":"dog","sex":"F","pe":{}}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        for W,H in [(1280,1000),(390,844)]:
            ctx=await b.new_context(viewport={'width':W,'height':H},permissions=['clipboard-read','clipboard-write'],device_scale_factor=2 if SHOT else 1)
            pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
            await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
            await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(1000)
            await pg.evaluate("S.sel.checkup='c1';S.oCat='Neuro';render()");await pg.wait_for_timeout(400)
            await pg.evaluate("(document.querySelector('[data-act=pqall]')||{click(){}}).click()");await pg.wait_for_timeout(300)  # 빠른검진 파트 고르기 화면(#69) 건너뛰기
            n=await pg.locator('.nvwrap').count();print(W,'nvwrap',n)
            if n<1: bad.append('nochart');continue
            ov=await pg.evaluate("document.documentElement.scrollWidth-innerWidth");print('overflow',ov)
            if ov>2: bad.append(f'overflow{W}')
            if W==390:
                if SHOT:
                    await pg.evaluate("document.querySelectorAll('*').forEach(e=>{const c=getComputedStyle(e).position;if((c==='sticky'||c==='fixed')&&!e.classList.contains('mask'))e.style.position='static'})")
                    await pg.locator('.nvwrap').first.screenshot(path='/tmp/nv_phone.png')
                continue
            # 빈 발 = 검사 칸 값(0) 점선
            d=await pg.evaluate("[...document.querySelectorAll('.nvsvg [data-nv=paw] text')].map(t=>t.textContent).join('')");print('paws derived',d)
            if d!='✓✓✓✓': bad.append('derived')  # 예전 기록 0(정상) → normal 단어로 자동 변환
            async def tap(sel):
                await pg.evaluate("s=>document.querySelector(s).scrollIntoView({block:'center'})",sel);await pg.wait_for_timeout(80)
                bb=await pg.locator(sel).first.bounding_box()
                # 그룹 가운데가 아니라 실제로 보이는 표시(사각형·원)를 누름
                inner=pg.locator(sel+' rect, '+sel+' circle').first if await pg.locator(sel+' rect, '+sel+' circle').count() else pg.locator(sel).first
                ib=await inner.bounding_box() if inner else None
                if ib and 'data-nv="seg"' in sel: await pg.mouse.click(ib['x']+12,ib['y']+ib['height']/2)
                else: await pg.locator(sel).first.click()
                await pg.wait_for_timeout(250)
            # 왼쪽 뒷발 두 번(normal→delayed→absent), 오른쪽 뒷발 한 번(0→1)
            await tap('.nvsvg [data-k="nvprp_a"]');await tap('.nvsvg [data-k="nvprp_a"]');await tap('.nvsvg [data-k="nvprp_b"]')
            # 무릎 반사 왼쪽 두 번(정상→항진), 굴곡 반사 앞다리 왼쪽 한 번(정상)
            await tap('.nvsvg [data-k="nvpat_a"]');await tap('.nvsvg [data-k="nvpat_a"]');await tap('.nvsvg [data-k="nvwt_a"]')
            sg=await pg.evaluate("(document.querySelector('.nvsug')||{}).innerText||''");print('suggest',sg.replace(chr(10),' | '))
            if 'T3–L3' not in sg: bad.append('suggest')
            await tap('[data-nv="sug"]')
            # 척추 통증: 뼈 하나씩 · T12 두 번 누르면 다시 none, T12·T13·L1 → T12-L1
            await tap('.nvsvg [data-nv="vt"][data-i="18"]');await tap('.nvsvg [data-nv="vt"][data-i="18"]')
            v=await pg.evaluate("find('checkup','c1').pe.nvpain");print('pain toggled',v)
            if v!='none': bad.append('paintoggle')
            await tap('.nvsvg [data-nv="vt"][data-i="18"]');await tap('.nvsvg [data-nv="vt"][data-i="19"]');await tap('.nvsvg [data-nv="vt"][data-i="20"]')
            # 병변 위치(척수 분절) 괄호 누르기 · 뼈 C2도 같은 칸(척추 통증)에 합쳐짐
            await tap('.nvsvg [data-nv="vt"][data-i="1"]');await tap('.nvsvg [data-nv="cs"][data-s="C1-C5"]')
            pe=await pg.evaluate("find('checkup','c1').pe");got={k:pe.get(k) for k in ['nvprp_a','nvprp_b','nvpat_a','nvwt_a','nvpain','nvloc']};print(got)
            if got!={'nvprp_a':'absent','nvprp_b':'delayed','nvpat_a':'hyper ↑','nvwt_a':'normal','nvpain':'C2, T12-L1','nvloc':'C1-C5, T3-L3'}: bad.append('values')
            ot=await pg.evaluate("oText(find('checkup','c1'))");print(ot.split('[Neuro]')[1][:600] if '[Neuro]' in ot else ot[:300])
            for line in ['Postural reactions · pelvic limbs: LT absent / RT delayed','Patellar: LT hyper ↑','Spinal pain: C2, T12-L1','Neurolocalization: C1-C5, T3-L3']:
                if line not in ot: bad.append('otext:'+line)
            ab=await pg.evaluate("peAbn(OSC.find(c=>c.t==='Neuro'),find('checkup','c1'))");print('abn count',ab)
            if ab<4: bad.append('abn')
            if SHOT:
                await pg.evaluate("document.querySelectorAll('*').forEach(e=>{const c=getComputedStyle(e).position;if((c==='sticky'||c==='fixed')&&!e.classList.contains('mask'))e.style.position='static'})")
                await pg.locator('.nvwrap').first.screenshot(path='/tmp/nv_tab.png')
            # 그림 복사 · 오른쪽 기록 칸은 영어 밑에 작은 한글
            await pg.evaluate("""(()=>{const p=find('checkup','c1');Object.assign(p.pe,{nvmfs:'3',nvdpp_a:'present',nvdpp_b:'present',nvbl:'UMN (firm, hard to express)',nvctr:'L1'});const o=svgOut;svgOut=(...a)=>{window._nvsvg=a[0];return o(...a)};render()})()""")
            await pg.evaluate("navigator.clipboard.writeText('x')");await tap('[data-nv="png"][data-c="1"]');await pg.wait_for_timeout(1500)
            r=await pg.evaluate("""(async()=>{const it=await navigator.clipboard.read();const b=await it[0].getType('image/png');return [it[0].types,b.size]})()""");print('clip',r)
            if not(r[0]==['image/png'] and r[1]>20000): bad.append('clip')
            ko=await pg.evaluate("['왼쪽 없음 · 오른쪽 느림','걸을 수 있는 마비','단단하고 짜기 어려움 (UMN)','왼쪽 있음 · 오른쪽 있음'].map(t=>(window._nvsvg||'').includes(t))");print('png ko',ko)
            if not all(ko): bad.append('pngko')
            if SHOT:
                await pg.evaluate("""(async()=>{const it=await navigator.clipboard.read();const b=await it[0].getType('image/png');const fr=new FileReader();window._d=await new Promise(r=>{fr.onload=()=>r(fr.result);fr.readAsDataURL(b)})})()""")
                import base64;open('/tmp/nv_png.png','wb').write(base64.b64decode((await pg.evaluate("window._d")).split(',')[1]))
            # ✓ 정상 확인: 통증 none·걸음 normal·검사 칸 0은 채우고, 반사·발 요약·심부 통각은 안 채움
            await pg.evaluate("S.sel.checkup='c3';S.oCat='Neuro';render()");await pg.wait_for_timeout(300)
            await pg.evaluate("(document.querySelector('[data-act=pqall]')||{click(){}}).click()");await pg.wait_for_timeout(300)  # 빠른검진 파트 고르기 화면(#69) 건너뛰기
            await tap('[data-act="penorm"][data-c="Neuro"]')
            pe=await pg.evaluate("find('checkup','c3').pe");print('penorm',{k:pe.get(k) for k in ['nvpain','knuck_a','nvwt_a','nvprp_a','nvdpp_a']})
            if pe.get('nvpain')!='none' or pe.get('knuck_a')!='normal' or pe.get('nvwt_a') or pe.get('nvprp_a') or pe.get('nvdpp_a'): bad.append('penorm')
            # MFS 그래프 항목 · 어제와 비교 핵심
            g=await pg.evaluate("[GR.some(g=>g.id==='mfs'&&g.c==='Neuro'),CORE.Neuro.includes('nvmfs'),PEHK.includes('nvmfs'),PEHK.includes('nvdpp_a')]");print('graph/core',g)
            if g!=[True,True,True,True]: bad.append('core')
            # 고양이
            await pg.evaluate("S.sel.checkup='c2';S.oCat='Neuro';render()");await pg.wait_for_timeout(300)
            await pg.evaluate("(document.querySelector('[data-act=pqall]')||{click(){}}).click()");await pg.wait_for_timeout(300)  # 빠른검진 파트 고르기 화면(#69) 건너뛰기
            c=await pg.evaluate("document.querySelectorAll('.nvsvg [data-nv=paw]').length");print('cat paws',c)
            if c!=4: bad.append('cat')
        print('errs',errs);print('ALL OK' if not bad and not errs else 'FAIL '+str(bad))
asyncio.run(main())
