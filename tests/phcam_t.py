# 📸 환축 사진 연속 촬영: 카메라 켜고 셔터를 누를 때마다 바로 서버 PC로 · 한 장마다 확인 없음 · 최대 장수 · 완료하면 카메라 꺼짐 (가짜 카메라 사용)
# `python3 -m http.server 8123` 후 실행
import asyncio,re,sys,json
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main(')[0];exec(src)
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"0012345","species":"dog","sex":"M"}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n)
        if not c: ok=False
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']);errs=[]
        ctx=await b.new_context(viewport={'width':420,'height':900},permissions=['camera'])
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(800)
        await pg.evaluate("PH.gap=100;PH.tries=20;PH.dfail=Date.now()+1e9");await pg.evaluate("phOpen('checkup','c1')")
        check('연속 촬영 버튼',await pg.evaluate("!!document.querySelector('#phS [data-act=phcam]')"))
        await pg.evaluate("phCamOpen()");await pg.wait_for_timeout(1500)
        check('카메라 화면 열림',await pg.evaluate("$('#phC').style.display==='flex' && $('#phCv').videoWidth>0"))
        for i in range(3):
            await pg.evaluate("phCamShot()");await pg.wait_for_timeout(120)
        await pg.wait_for_timeout(2500)
        check('3장 모두 서버 PC로(확인 누름 없이)',len(SRV['files'].get('12345',{}))==3 and await pg.evaluate("phList(find('checkup','c1')).every(x=>x.st==='ok')"))
        check('이름·번호가 같이 감',all(m[0]=='초코' for m in SRV.get('meta',[])) and len(SRV.get('meta',[]))==3)
        check('순번이 서로 다름',len({m[1] for m in SRV.get('meta',[])})==3)
        check('상태 글자',await pg.evaluate("$('#phCs').textContent.includes('3/40')"))
        # 서버 PC에 더 많이 있을 때(한 번에 2장씩 내려줌): 여러 번 나눠 받아 전부 담기
        SRV['files']['12345']={('x%d'%i):{'t':1700000000000+i,'j':SRV['files']['12345'][list(SRV['files']['12345'])[0]]['j']} for i in range(13)}
        SRV['page']=2
        await pg.evaluate("PH.by={};phList(find('checkup','c1')).length");await pg.evaluate("phPull(find('checkup','c1'))");await pg.wait_for_timeout(5000)
        check('8장 넘는 사진도 나눠서 전부 받음(13장)',await pg.evaluate("phList(find('checkup','c1')).length")==13)
        check('건너뛰기 값을 올려 가며 요청',[x for x in LOG if x.startswith('PULLSK')][:3]==['PULLSK 0','PULLSK 2','PULLSK 4'])
        await pg.evaluate("phCamClose()")
        check('완료하면 카메라 꺼짐',await pg.evaluate("$('#phC').style.display==='none' && PHC.st===null"))
        await b.close()
        print('errors',errs)
        sys.exit(0 if ok and not errs else 1)
asyncio.run(main())
