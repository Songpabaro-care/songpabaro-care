# 💊 처방 스캐너 자동 영역: 저장한 SOAP 영역을 자동으로 읽고 RX 줄 아래 처방 표만 상자로 표시 (진짜 글자 인식 · tesseract.js는 로컬 파일로 대신 받음)
# 준비: /tmp/tt 에서  npm i tesseract.js@5.1.1 @tesseract.js-data/eng  · 샘플 화면은 SAMPLE 환경변수(기본 /tmp/tt/sample.png)
import json,re,asyncio,os,sys,glob
sys.argv=[sys.argv[0]]
src=open(os.path.join(os.path.dirname(__file__),'rxscan_t.py'),encoding='utf-8').read().split('\nasync def main():')[0]
exec(src)
NM='/tmp/tt/node_modules';SAMPLE=os.environ.get('SAMPLE','/tmp/tt/sample.png')
def local(u):
    b=u.split('?')[0].split('/')[-1]
    for pat in [NM+'/tesseract.js/dist/'+b,NM+'/tesseract.js-core/'+b,NM+'/@tesseract.js-data/eng/4.0.0_best_int/'+b]:
        if os.path.exists(pat): return pat
async def cdn(route):
    u=route.request.url;f=local(u)
    if not f: return await route.abort()
    ct='application/javascript' if f.endswith('.js') else 'application/wasm' if f.endswith('.wasm') else 'application/octet-stream'
    await route.fulfill(path=f,content_type=ct,headers={'Access-Control-Allow-Origin':'*'})
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium');errs=[]
        ctx=await b.new_context(viewport={"width":1280,"height":760})
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await ctx.route(re.compile(r'^https://cdn\.jsdelivr\.net/'),cdn)
        await pg.route(re.compile(r'^https://(?!cdn\.jsdelivr)'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("()=>{qls('fchat','1');qls('fcmin','0');qls('rxsSel',null);fcShow();document.getElementById('fcRx').click()}");await pg.wait_for_timeout(300)
        # 0) 인투벳 모양이 아닌 큰 그림(색으로 SOAP 패널을 못 찾음)은 아무것도 안 읽고 드래그 화면
        await pg.evaluate("()=>{const c=document.createElement('canvas');c.width=2000;c.height=1000;const g=c.getContext('2d');g.fillStyle='#ddd';g.fillRect(0,0,2000,1000);rxsEntry(c)}");await pg.wait_for_timeout(800)
        ok('색으로 못 찾으면 드래그 화면(읽지 않음)',await pg.evaluate("()=>!!document.getElementById('rxsCrop')&&!RXSC.soap"))
        await pg.evaluate("()=>document.getElementById('rxsCrop').remove()")
        # 1) 샘플: 저장·드래그 없이 SOAP 패널(제목줄·환자 정보 줄 아래)을 색으로 찾아 자동
        await pg.set_input_files('#fcRxP input[type=file]',SAMPLE)
        for i in range(90):
            await pg.wait_for_timeout(1000)
            n=await pg.evaluate("()=>RXSC.rows.length")
            if n: break
        r=await pg.evaluate("()=>({soap:RXSC.soap,n:RXSC.rows.length,bw:RXSC.auto,box:RXSC.box,names:RXSC.rows.map(r=>r.name),th:!!RXSC.thumb,crop:!!document.getElementById('rxsCrop')})")
        LOG.append(str(r))
        sp=r['soap'] or {}
        ok('SOAP 패널 위치(환자 정보 줄·제목줄 아래, 오른쪽 패널 제외)',bool(sp) and 1900<=sp['x']<=2000 and sp['y']>=665 and sp['x']+sp['w']<=2700 and sp['y']+sp['h']<=1430,sp)
        ok('드래그 없이 자동으로 읽음',r['n']>=10 and not r['crop'],r['n'])
        ok('체중 4.65 계산',abs((r['bw'] or 0)-4.65)<.06,r['bw'])
        ok('RX 줄을 찾아 처방 표 상자 표시',bool(r['box']) and r['box']['a'] and r['th'])
        if os.path.exists(os.environ.get('SAMPLE2','/tmp/tt/sample2.png')): pass
        ok('Tx 줄(위쪽)은 안 읽음',not any('Chemistry' in n or '진찰' in n for n in r['names']))
        h=await pg.evaluate("()=>document.querySelector('#fcRxP .rxs-o').innerText")
        ok('결과 화면에 영역 다시 고르기',('영역 다시 고르기' in h) and ('안 읽었어요' in h))
        await pg.evaluate("()=>{const x=document.getElementById('fcRxP');x.scrollTop=0}");await pg.wait_for_timeout(300);await pg.screenshot(path='/tmp/rxs_auto.png',scale='device')
        await pg.evaluate("()=>document.querySelector('#fcRxP [data-r=resel]').click()");await pg.wait_for_timeout(200)
        ok('영역 다시 고르기 → 저장 지움',await pg.evaluate("()=>!qls('rxsSel')"))
        print('\n'.join(LOG));print('errors',errs);await b.close()
try:
    asyncio.run(main())
except Exception as e:
    print('\n'.join(LOG));print('CRASH',str(e).split(chr(10))[0][:300])
