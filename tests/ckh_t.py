# 지난 검진 요약(ckh)을 방에서 빼기: 카드 열면 서버 PC 보관소에서 미리 받아 📂 지난 검진 · 방에 ckh 안 씀 · 재검 작은 목록(rcl) · 옛 ckh는 보관소에 없을 때만 대신 — `python3 -m http.server 8123` 후 실행
import asyncio,re,sys,json,time
src=open('tests/ckrep_t.py',encoding='utf-8').read().split('async def main(')[0];exec(src)
async def main():
    bad=[]
    td=time.strftime('%Y-%m-%d')
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{
        "c1":{"id":"c1","name":"초코","chartNo":"12345","species":"dog","sex":"M","pe":{"wt":"5.6"},"soap":{"s":"","o":"","a":"Dx x","p":"Recheck in 1 month"}},
        "c2":{"id":"c2","name":"나비","chartNo":"777","species":"cat","sex":"F","pe":{},"soap":{"s":"","o":"","a":"","p":""}}},
        "ckh":{"777":{"d":"2026-01-02","t":1,"nm":"나비","wt":"3.1","a":"Old A","p":"Old P","rc":td}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1280,'height':1100})
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(800)
        # 1) 카드를 열면 서버 PC 보관소에 한 번 요청(ck:1) → 📂 지난 검진 (보관소 요약: 체중·A·P)
        n0=len(REQ);await pg.evaluate("S.sel.checkup='c1';render()");await pg.wait_for_timeout(6500)
        print('req',REQ[n0:]);bad+=[] if len(REQ)==n0+1 and REQ[n0].get('ck')==1 else ['one request']
        html=await pg.evaluate("(document.querySelector('.cklast')||{}).innerText||''");print('last',html)
        bad+=[] if '2026-01-05' in html and '5.4' in html else ['cklast from server']
        # 같은 카드 다시 그려도 다시 요청 안 함
        await pg.evaluate("render()");await pg.wait_for_timeout(500);bad+=[] if len(REQ)==n0+1 else ['no re-request']
        # 2) ckSave: 방 ckh에 안 쓰고(옛 것도 안 건드림) rcl 에 번호·이름·재검일, 보관소로 보내는 ckq 에 A·재검일 포함
        await pg.evaluate("ckSave(find('checkup','c1'))");await pg.wait_for_timeout(600)
        R=DB['rooms']['songpa-baro-care']
        print('rcl',R.get('rcl'));bad+=[] if R.get('rcl',{}).get('12345',{}).get('nm')=='초코' and R['rcl']['12345']['rc']>td else ['rcl put']
        bad+=[] if '12345' not in R.get('ckh',{}) else ['no ckh write']
        q=[v for k,v in R.get('ckq',{}).items() if k.startswith('12345_')]
        bad+=[] if q and q[0]['sum'].get('a')=='Dx x' and q[0]['sum'].get('rc')==R['rcl']['12345']['rc'] else ['ckq sum a/rc']
        # 3) 재검 기간이 사라지면 rcl 에서도 지움
        await pg.evaluate("find('checkup','c1').soap.p='';ckSave(find('checkup','c1'))");await pg.wait_for_timeout(500)
        bad+=[] if '12345' not in R.get('rcl',{}) else ['rcl delete']
        # 4) 재검 예정: rcl + 옛 ckh 둘 다 보임
        await pg.evaluate("find('checkup','c1').soap.p='Recheck in 1 month';ckSave(find('checkup','c1'))");await pg.wait_for_timeout(500)
        await pg.evaluate("ST.rcl.v['12345'].rc=new Date(Date.now()+5*864e5).toISOString().slice(0,10);render()");await pg.wait_for_timeout(500)
        rc=await pg.evaluate("[...document.querySelectorAll('.rci')].map(x=>x.textContent)");print('rc',rc)
        bad+=[] if len(rc)==2 and any('초코' in x for x in rc) and any('나비' in x for x in rc) else ['rc list']
        # 5) 보관소에 없는 환축은 방에 남은 옛 ckh 로 대신 (이전 방식)
        await pg.evaluate("S.ckHist['777']={};S.sel.checkup='c2';render()");await pg.wait_for_timeout(500)
        h=await pg.evaluate("(document.querySelector('.cklast')||{}).innerText||''");print('legacy',h);bad+=[] if 'Old A' in h and '3.1' in h else ['legacy fallback']
        # 6) 서버 PC 응답 없음이면 조용히 (오류 없음)
        print('errs',errs);bad+=[] if not errs else ['errs']
        await b.close()
    print('FAIL' if bad else 'ALL OK',bad)
asyncio.run(main())
