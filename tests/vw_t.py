# 🎤 눈·피부 말로 쓰기: 말·글을 알아듣고, 확인한 뒤에만 검진 칸에 넣는지 / 👁 눈 그림 복사·저장 그림 만들기
# python3 -m http.server 8123 (index.html 있는 폴더) 후 실행
import re,asyncio,json
from playwright.async_api import async_playwright
bad=[]
def chk(l,c):
    print('OK ' if c else 'BAD',l)
    if not c: bad.append(l)
async def parse(pg,kind,t):
    r=await pg.evaluate("([k,t])=>{const r=vwParse(find('checkup','v1'),k,t);return {i:r.items.map(x=>x.k+'='+x.v).sort(),w:r.warn}}",[kind,t])
    return r
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1180,'height':1000});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://'),lambda r:r.abort())
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(1500)
        await pg.evaluate("""()=>{S.p.checkup=[{id:'v1',name:'말이',chartNo:'51',species:'dog',category:'검진'}];S.live={checkup:true};S.cached={};const g=document.getElementById('gate');if(g)g.classList.remove('open')}""")
        E=[("왼눈 각막궤양 있음, 결막충혈 중등도, 안압 15",["conj_a=moderate","iop_a=15","ulcer_a=+"]),
           ("오른눈 궤양 없음",["ulcer_b=-"]),
           ("안압 왼눈 15 오른눈 18",["iop_a=15","iop_b=18"]),
           ("왼눈 안압 15, 오른눈 18",["iop_a=15","iop_b=18"]),
           ("OD 위협반응 없음 동공반사 있음",["menace_b=-","plr_b=+"]),
           ("왼눈 형광염색 양성",["fluo_a=+"]),
           ("왼눈 궤양 표층 중앙 2시 3밀리",["ulcclk_a=2시","ulcdp_a=superficial","ulcer_a=+","ulcloc_a=central","ulcsz_a=3mm"]),
           ("왼눈 궤양 두 시 방향",["ulcclk_a=2시","ulcer_a=+"]),
           ("왼눈 궤양 열한 시 방향 삼 밀리",["ulcclk_a=11시","ulcer_a=+","ulcsz_a=3mm"]),
           ("안압 왼눈 십오 오른눈 십팔",["iop_a=15","iop_b=18"]),
           ("원눈 궤얀 있슴 충헐 중등도",["conj_a=moderate","ulcer_a=+"]),
           ("오른 눈 안암 십팔",["iop_b=18"]),
           ("왼눈 위험반응 없슴",["menace_a=-"]),
           ("오른눈 형강염색 양성",["fluo_b=+"]),
           ("왼눈 백네장 미성숙",["cat_a=immature"]),
           ("왼눈 각먁궤양 있어요",["ulcer_a=+"]),
           ("왼눈 백내장 미성숙",["cat_a=immature"]),
           ("왼눈 백내장 과성숙",["cat_a=hypermature"]),
           ("양쪽 눈 동공 정상",["pupil_a=NRF","pupil_b=NRF"]),
           ("오른눈 부동",["pupil_b=anisocoria"]),
           ("왼눈 눈물검사 12",["schir_a=12"]),
           ("왼눈 결막충혈 약간, 공막충혈 심함",["conj_a=mild","scl_a=severe"]),
           ("왼눈 각막궤양 3센티",["ulcer_a=+","ulcsz_a=30mm"]),
           ("왼눈 각막궤양 있음, 오른눈 정상",["ulcer_a=+","ulcer_b=-"]),
           ("왼눈 각막궤양 있음, 오른눈 결막충혈 약간",["conj_b=mild","ulcer_a=+"]),
           ("각막궤양 오른눈 있음",["ulcer_b=+"]),
           ("왼눈 위협반응 있음, 오른눈 없음",["menace_a=+","menace_b=-"])]
        for t,exp in E:
            r=await parse(pg,'eye',t);chk(f'눈 {t!r} → {exp}',r['i']==sorted(exp) and not r['w'])
        r=await parse(pg,'eye','각막궤양 있음');chk('눈: 어느 눈인지 없으면 거절',not r['i'] and any('왼눈인지' in w for w in r['w']))
        r=await parse(pg,'eye','오른눈 결막충혈');chk('눈: 정도 없으면 묻기',not r['i'] and any('정도' in w for w in r['w']))
        r=await parse(pg,'eye','왼눈 안압 500');chk('눈: 이상한 안압은 거절',not r['i'] and any('이상한' in w for w in r['w']))
        r=await parse(pg,'eye','안녕하세요');chk('눈: 알아듣지 못함',not r['i'] and len(r['w'])==1)
        S=[("홍반, 각질, 국소 탈모, 가려움 심함",["alop=focal","prur=severe","skin=erythema","skin=scaly / dandruff"]),
           ("하악 림프절 커짐",["lnmd_a=enlarged","lnmd_b=enlarged"]),
           ("오른쪽 액와 림프절 정상",["lnax_b=NRF"]),
           ("종괴 옆구리 2센티",["smass=옆구리 2cm"]),
           ("병변 위치 얼굴",["lesion=얼굴"]),
           ("피부 정상",["skin=NRF"]),
           ("탈모 없음",["alop=none"]),
           ("털 윤기 없음",["coat=dull"]),
           ("가려움 없음",["prur=none"]),
           ("벼룩과 진드기",["skin=ectoparasite"]),
           ("왼쪽 슬와 림프절 커짐, 오른쪽 서혜 림프절 정상",["lnin_b=NRF","lnpo_a=enlarged"]),
           ("가려움",[])]
        for t,exp in S:
            r=await parse(pg,'skin',t);chk(f'피부 {t!r} → {exp}',r['i']==sorted(exp) and (bool(r['w']) if not exp else not r['w']))
        # 화면: 눈 탭에서 쓰고 → 알아듣기 → 확인 전에는 안 들어감 → 넣기
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(300)
        await pg.evaluate("S.sel.checkup='v1';S.oCat='Eye';S.pqOpen=null;find('checkup','v1').pq=['Eye','Skin/LN'];render();const g=document.getElementById('gate');if(g)g.classList.remove('open')");await pg.wait_for_timeout(500)
        chk('눈 탭에 말로 쓰기 칸이 있음',await pg.evaluate("!!document.querySelector('#vwIn[data-k=eye]')"))
        await pg.fill('#vwIn','왼눈 각막궤양 있음, 오른눈 결막충혈 약간')
        await pg.evaluate("document.querySelector('[data-act=vwgo]').click()");await pg.wait_for_timeout(400)
        chk('확인 화면에 이해한 내용이 보임',await pg.evaluate("(()=>{const t=document.querySelector('.dvsum').textContent;return t.includes('각막 궤양')&&t.includes('결막 충혈')})()"))
        chk('확인 전에는 차트에 안 들어감',await pg.evaluate("!find('checkup','v1').pe||!find('checkup','v1').pe.ulcer_a"))
        await pg.evaluate("document.querySelector('[data-act=vwok]').click()");await pg.wait_for_timeout(400)
        chk('차트에 들어감',await pg.evaluate("(()=>{const e=find('checkup','v1').pe;return e.ulcer_a==='+'&&e.conj_b==='mild'})()"))
        await pg.evaluate("S.oCat='Skin/LN';render()");await pg.wait_for_timeout(400)
        chk('피부 탭에도 말로 쓰기 칸이 있음',await pg.evaluate("!!document.querySelector('#vwIn[data-k=skin]')"))
        await pg.fill('#vwIn','홍반, 각질, 가려움 심함');await pg.evaluate("document.querySelector('[data-act=vwgo]').click()");await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('[data-act=vwok]').click()");await pg.wait_for_timeout(300)
        await pg.fill('#vwIn','구진');await pg.evaluate("document.querySelector('[data-act=vwgo]').click()");await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('[data-act=vwok]').click()");await pg.wait_for_timeout(300)
        chk('피부: 여러 소견이 이어서 더해짐',await pg.evaluate("(()=>{const e=find('checkup','v1').pe;return e.skin==='erythema, scaly / dandruff, papule'&&e.prur==='severe'})()"))
        await pg.fill('#vwIn','피부 정상');await pg.evaluate("document.querySelector('[data-act=vwgo]').click()");await pg.wait_for_timeout(300);await pg.evaluate("document.querySelector('[data-act=vwok]').click()");await pg.wait_for_timeout(300)
        chk('피부 정상을 넣으면 다른 소견은 빠지고 NRF만',await pg.evaluate("find('checkup','v1').pe.skin==='NRF'"))
        # 눈 그림 복사·저장: 그림 만들기
        await pg.evaluate("S.oCat='Eye';const p=find('checkup','v1');p.pe.eyd_a='60,30 66,26 72,28 76,36 74,46 68,50 62,44';p.pe.ulcloc_a='paracentral';p.pe.ulcclk_a='2시';p.pe.ulcpc_a='~21% × 32%';p.pe.ulcdp_a='stromal';render()");await pg.wait_for_timeout(400)
        chk('그림을 그리면 복사·저장 단추가 보임',await pg.evaluate("!!document.querySelector('[data-act=eyepngc]')&&!!document.querySelector('[data-act=eyepng]')"))
        await pg.evaluate("window.svgOut=(svg,W,H,name,copy)=>{window.__o={svg,W,H,name,copy}};eyePng(find('checkup','v1'),1)")
        o=await pg.evaluate("window.__o")
        chk('복사용 그림이 만들어짐(eye.png, 복사)',bool(o) and o['name']=='eye.png' and o['copy']==1)
        ok=await pg.evaluate("(s)=>{const d=new DOMParser().parseFromString(s,'image/svg+xml');return !d.querySelector('parsererror')}",o['svg'])
        chk('그림이 올바른 SVG',ok)
        chk('그림에 도형·위치·크기·깊이 글이 들어감','<polygon' in o['svg'] and '위치: paracentral · 2시' in o['svg'] and '~21% × 32%' in o['svg'] and '깊이: stromal' in o['svg'] and '귀쪽' in o['svg'])
        await pg.evaluate("window.__o=null;eyePng(find('checkup','v1'))");o=await pg.evaluate("window.__o")
        chk('저장용 그림(복사 아님)',bool(o) and not o['copy'])
        await pg.evaluate("window.__o=null;const q=find('checkup','v1');delete q.pe.eyd_a;delete q.pe.ulcer_a;eyePng(q,1)")
        chk('그림이 없으면 만들지 않음',await pg.evaluate("!window.__o"))
        r=await pg.evaluate("(()=>{const r=vwParse(find('checkup','v1'),'skin','홍방, 각찔, 하약 림프젤 커짐');return r.items.map(x=>x.k+'='+x.v).sort().join('|')+'#'+r.fix.map(x=>x[0]+'>'+x[1]).join(',')})()")
        chk('피부: 잘못 들린 말도 맞춰 알아들음 '+r,'erythema' in r and 'scaly' in r and 'lnmd' in r and '홍방>홍반' in r)
        await pg.evaluate("S.sel.checkup='v1';S.oCat='Eye';S.pqOpen=null;find('checkup','v1').pq=['Eye'];render()");await pg.wait_for_timeout(400)
        await pg.fill('#vwIn[data-k=eye]','왼눈 궤얀 있슴');await pg.evaluate("document.querySelector('[data-act=vwgo]').click()");await pg.wait_for_timeout(300)
        chk('고쳐 들은 말을 화면에 알려줌',await pg.evaluate("document.body.innerText.includes('이렇게 고쳐 들었어요')"))
        # 눈·피부 칸이 한 화면에 같이 있을 때 각자 자기 글을 읽는지
        await pg.evaluate("qls('ckCats',JSON.stringify(['Eye','Skin/LN']));S.ckMode=true;S.ckPid='v1';S.sel.checkup=null;S.room='checkup';render()");await pg.wait_for_timeout(500)
        n=await pg.evaluate("document.querySelectorAll('#vwIn').length");chk('눈·피부 말하기 칸이 둘 다 있음 (%d)'%n,n==2)
        if n==2:
            await pg.evaluate("document.querySelector('#vwIn[data-k=skin]').value='홍반, 각질'")
            await pg.evaluate("document.querySelector('[data-act=vwgo][data-k=skin]').click()");await pg.wait_for_timeout(300)
            r=await pg.evaluate("S.vw&&S.vw.k+'|'+JSON.stringify(S.vw.r&&S.vw.r.items.map(x=>x.k))")
            chk('피부 알아듣기는 피부 글을 읽음 '+str(r),bool(r) and r.startswith('skin|') and 'ulcer' not in r)
        print('errors',errs,'bad',len(bad));await b.close()
asyncio.run(main())
