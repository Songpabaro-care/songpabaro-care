# 💊 처방 스캐너 실제 화면 회귀 테스트: 받은 인투벳 캡처 3장 × (원본 두 모니터 · 한 모니터 · 화면 공유 영상처럼 압축) → SOAP 패널 찾기·읽은 줄·용량·체중·판정
# 준비: /tmp/tt 에서  npm i tesseract.js@5.1.1 @tesseract.js-data/eng  · 샘플은 환자 정보가 있어 저장소에 넣지 않음 → RXS_SAMPLES 폴더(기본 /tmp/tt/samples)에 s1.png ~ s4.png
#   s4 = Cephalexin 등 5줄 + 주사 1줄(처방 총량 5.33kg 기준)
#   s1 = Pimobendan 등 12줄(4.65kg) · s2 = Sildenafil 등 11줄(2.63kg) · s3 = Famotidine 등 4줄(3.2kg, SOAP에 사진이 길게 있고 Rx가 아래쪽 · 예전엔 Laboratory 패널을 잡던 화면)
import re,asyncio,os,sys,io,base64,json
sys.argv=[sys.argv[0]]
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'rxscan_auto_t.py'),encoding='utf-8').read().split('\nasync def main():')[0]
src=src.replace("os.path.join(os.path.dirname(__file__),'rxscan_t.py')",repr(os.path.join(os.path.dirname(os.path.abspath(__file__)),'rxscan_t.py')))
exec(src)
from PIL import Image
D=os.environ.get('RXS_SAMPLES','/tmp/tt/samples')
# 정답 (화면에서 직접 읽은 값) · 이름: 용량 mg/kg
TRUTH={'s1':(4.65,{'SAMe':10,'피모벤단':.25,'테오필린':10,'레보티록신':.02,'실리마린':7,'우루소데옥시콜산':10,'enav':.02,'트릴로스탄':1,'가바펜틴':5,'파모티딘':.5,'메토클로프라마이드':.2,'distase':2.5}),
       's2':(2.63,{'실데나필':3,'피모벤단':.35,'스피로노락톤':1.85,'테오필린':15,'토르세미드':1.9,'암로디핀':.2,'베나제프릴':.25,'파모티딘':.5,'메토클로프라마이드':.2,'distase':2.5,'세벨라머':30}),
       's3':(3.2,{'파모티딘':.5,'트라마돌':2,'펜톡시필린':10,'세팔렉신':20}),
       # s4: 차트 체중은 5.05kg이지만 처방 총량은 5.33kg 기준으로 계산돼 있음(표의 총량 칸이 정답) · 마지막 줄은 주사(총량 0, SC)
       's4':(5.33,{'세팔렉신':30,'파모티딘':.5,'프레드니솔론':.5,'클로르페니라민':.2,'케토코나졸':10})}
def variants(f):
    im=Image.open(f).convert('RGB');W,H=im.size;out=[('원본',im)]
    if W>=3000: im=im.crop((W-1920,H-1080,W,H));out.append(('한 모니터',im))
    b=io.BytesIO();im.save(b,'JPEG',quality=85,subsampling=2);out.append(('영상 압축',Image.open(io.BytesIO(b.getvalue())).convert('RGB')))
    return out
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{}}}})
    rows_out=[]
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium');errs=[]
        ctx=await b.new_context(viewport={"width":1280,"height":760});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await ctx.route(re.compile(r'^https://cdn\.jsdelivr\.net/'),cdn)
        await pg.route(re.compile(r'^https://(?!cdn\.jsdelivr)'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("()=>{qls('fchat','1');qls('fcmin','0');qls('rxsSel',null);fcShow();document.getElementById('fcRx').click()}");await pg.wait_for_timeout(300)
        for k,(bw,want) in TRUTH.items():
            f=os.path.join(D,k+'.png')
            if not os.path.exists(f): LOG.append('SKIP '+f);continue
            for vn,im in variants(f):
                tmp=f'/tmp/rxs_{k}_{len(rows_out)}.png';im.save(tmp)
                await pg.evaluate("()=>{rxsReset();const c=document.getElementById('rxsCrop');if(c)c.remove()}")
                await pg.set_input_files('#fcRxP input[type=file]',tmp)
                for i in range(120):
                    await pg.wait_for_timeout(1000)
                    st=await pg.evaluate("()=>({n:RXSC.rows.length,crop:!!document.getElementById('rxsCrop'),m:(rxsPanel().querySelector('.rxs-m')||{}).textContent})")
                    if st['n'] or st['crop'] or '못 찾' in (st['m'] or ''): break
                r=await pg.evaluate("""()=>({soap:RXSC.soap,W:RXSC.img?0:0,bw:RXSC.auto,crop:!!document.getElementById('rxsCrop'),
                   rows:RXSC.rows.map(r=>{const j=rxsJudge(r,RXSC.bw,RXSC.cat);return {name:j.name,d:r.d,tot:r.tot,days:r.days,fq:r.fq,lv:j.lv,amb:!!r.ambD,fix:r.fixD||''}})})""")
                os.remove(tmp)
                got={};bad=[]
                for w,v in want.items():
                    m=[x for x in r['rows'] if re.search(w,x['name'],re.I)]
                    if not m: bad.append(w+' 없음');continue
                    x=m[0]
                    if abs(x['d']-v)>1e-6 and not (x['amb']): bad.append(f"{w} {x['d']}≠{v}")
                sp=r['soap'] or {}
                okp=bool(sp) and sp['w']>=700*(im.size[0]/1920 if im.size[0]<3000 else 1)
                nrow={'s4':6}.get(k,len(want))
                ok(f"{k} {vn}: SOAP 패널·{nrow}줄·체중 {bw}",okp and not bad and abs((r['bw'] or 0)-bw)<.06 and len(r['rows'])==nrow,{'soap':sp,'bw':r['bw'],'n':len(r['rows']),'bad':bad})
                rows_out.append((k,vn,r))
        print('\n'.join(LOG));print('errors',errs)
        for k,vn,r in rows_out:
            print(f"\n## {k} · {vn} · SOAP {r['soap']} · 체중 {r['bw']}")
            for x in r['rows']: print(f"  {x['name'][:18]:<18} 용량 {x['d']:<6} 총량 {x['tot']:<7} {x['days']}일×{x['fq']} 판정 {x['lv']}{' (점 위치 둘 다 가능)' if x['amb'] else ''}{' 보정 '+x['fix'] if x['fix'] else ''}")
        await b.close()
try:
    asyncio.run(main())
except Exception as e:
    print('\n'.join(LOG));print('CRASH',str(e).split(chr(10))[0][:300])
