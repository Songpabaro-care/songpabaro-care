# 치과 말로 쓰기: 말·글을 치아 번호 + 소견으로 알아듣고, 확인한 뒤에만 차트에 넣는지
# python3 -m http.server 8123 (index.html 있는 폴더) 후 실행
import re,asyncio,json
from playwright.async_api import async_playwright
bad=[]
def chk(l,c):
    print('OK ' if c else 'BAD',l)
    if not c: bad.append(l)
P="find('checkup','%s')"
async def parse(pg,pid,t):
    return await pg.evaluate("([id,t])=>{const r=dvParse(find('checkup',id),t);return {i:r.items.map(x=>x.m+':'+x.n).sort(),w:r.warn}}",[pid,t])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1180,'height':1000});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://'),lambda r:r.abort())
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(1500)
        await pg.evaluate("""()=>{S.p.checkup=[{id:'d1',name:'강아지',chartNo:'21',species:'dog',category:'검진'},{id:'k1',name:'고양이',chartNo:'22',species:'cat',category:'검진'}];S.live={checkup:true};S.cached={}}""")
        T=[("208 뿌리 잇몸퇴축","d1",["grec:208"]),("이백팔 뿌리 잇몸퇴축","d1",["grec:208"]),("이영팔 결손","d1",["miss:208"]),
           ("107 파절, 흔들림","d1",["tfx:107","tmob:107"]),("108과 208 흔들림","d1",["tmob:108","tmob:208"]),
           ("골절 109 110","d1",["tfx:109","tfx:110"]),("유치 잔존 204","d1",["rdec:604"]),("발치 권장 408","d1",["text:408"]),("발치함 408","d1",["ext:408"]),
           ("백칠 변색","d1",["tdis:107"]),("이백십 마모","d1",["twear:210"]),("207 치주낭 207 치주낭","d1",["ppk:207"])]
        for t,pid,exp in T:
            r=await parse(pg,pid,t);chk(f'{t!r} → {exp}',r['i']==sorted(exp) and not r['w'])
        for t,pid,exp,wn in [("108 3",'d1',["tmob:108"],0),("108 109 1",'d1',["tfx:108","tfx:109"],0),("208 5, 108 2",'d1',["grec:208","miss:108"],0),
            ("108 삼",'d1',["tmob:108"],0),("일공팔 삼번",'d1',["tmob:108"],0),("이백팔 오",'d1',["grec:208"],0),("1083",'d1',["tmob:108"],0),("10811",'d1',["ext:108"],0),
            ("108, 109, 4",'d1',["ppk:108","ppk:109"],0),("108 십",'d1',["text:108"],0),("108 1 3",'d1',["tfx:108","tmob:108"],0),("107 9",'k1',["forl:107"],0),
            ("108 3, 109",'d1',["tmob:108","tmob:109"],0)]:
            r=await parse(pg,pid,t);chk(f'번호 {t!r} → {exp}',r['i']==sorted(exp) and len(r['w'])==wn)
        r=await parse(pg,'d1','108 9');chk('강아지 9번(흡수)은 거절',not r['i'] and 'FORL' in r['w'][0])
        r=await parse(pg,'d1','108 12');chk('없는 소견 번호 안내',not r['i'] and any('소견 번호' in w for w in r['w']))
        r=await parse(pg,'d1','108, 109');chk('번호만 끝나면 소견 못 알아들음',not r['i'] and len(r['w'])==1)
        r=await parse(pg,'d1','208');chk('번호만: 소견 못 알아들음',not r['i'] and len(r['w'])==1)
        r=await parse(pg,'d1','잇몸퇴축');chk('소견만: 번호 못 알아들음',not r['i'] and len(r['w'])==1)
        r=await parse(pg,'d1','112 파절');chk('없는 번호는 거절',not r['i'] and '없는 치아' in r['w'][0])
        r=await parse(pg,'d1','107 흡수');chk('강아지 흡수(FORL)는 거절',not r['i'] and 'FORL' in r['w'][0])
        r=await parse(pg,'k1','107 흡수');chk('고양이 흡수(FORL)는 됨',r['i']==['forl:107'])
        r=await parse(pg,'k1','105 파절');chk('고양이는 105 없음(작은어금니 5번)',not r['i'])
        # 화면: 쓰고 → 알아듣기 → 확인 화면 → 차트에 넣기
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(400)
        await pg.evaluate("S.sel.checkup='d1';S.oCat='Dent';S.pqOpen=null;find('checkup','d1').pq=['Dent'];render()");await pg.wait_for_timeout(500)
        chk('번호표가 화면에 보임',await pg.evaluate("document.querySelector('.dvnum')&&document.querySelector('.dvnum').textContent.includes('골절')&&document.querySelector('.dvnum').textContent.includes('발치함')"))
        chk('치과 탭에 말로 쓰기 칸이 있음',await pg.evaluate("!!document.querySelector('#dvIn')"))
        await pg.fill('#dvIn','208 뿌리 잇몸퇴축, 107 파절')
        await pg.evaluate("document.querySelector('[data-act=dvgo]').click()");await pg.wait_for_timeout(400)
        chk('확인 화면에 이해한 내용이 보임',await pg.evaluate("document.querySelector('.dvsum').textContent.includes('208')&&document.querySelector('.dvsum').textContent.includes('107')"))
        chk('확인 전에는 차트에 안 들어감',await pg.evaluate("!find('checkup','d1').pe||!find('checkup','d1').pe.grec"))
        await pg.evaluate("document.querySelector('[data-act=dvok]').click()");await pg.wait_for_timeout(400)
        chk('차트에 들어감(grec 208, tfx 107)',await pg.evaluate("(()=>{const e=find('checkup','d1').pe;return e.grec==='208'&&e.tfx==='107'})()"))
        await pg.fill('#dvIn','209 잇몸퇴축');await pg.evaluate("document.querySelector('[data-act=dvgo]').click()");await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('[data-act=dvok]').click()");await pg.wait_for_timeout(300)
        chk('기존 값에 더해짐(208, 209)',await pg.evaluate("find('checkup','d1').pe.grec")=='208, 209')
        await pg.fill('#dvIn','208 퇴축');await pg.evaluate("document.querySelector('[data-act=dvgo]').click()");await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('[data-act=dvx]').click()");await pg.wait_for_timeout(300)
        chk('취소하면 그대로',await pg.evaluate("find('checkup','d1').pe.grec")=='208, 209')
        print('bad',len(bad),'errors',errs)
        await b.close()
asyncio.run(main())
